"""Check the places shown during each caption against a static mesh ID pass.

The render and visual review are authoritative. Areas are relative to the full
picture, estimated from camera rays at the sampled frames only. Rebuilding the
table requires the sight output, the text plan, footprints and the source index.
"""
import json,csv,sys
from argparse import ArgumentParser
from pathlib import Path
from collections import defaultdict,Counter
from statistics import mean
from lettering import load,ROOT,srt,DATA
sys.path.insert(0,str(ROOT/'src'))
from itinerary import takes
# A full outline or a clear entrance can be more informative than the frame
# with the most pixels. Keys are (group, caption in-point) so that revisits
# stay independent. Frame choice never changes the mean over the title.
PORTRAITS={
    ('门01',340):368,('229',685):776,('301',798):899,
    ('233',1117):1184,('293',1556):1558,
    ('补02',2261):2352,('补03',2261):2352,('392',2362):2389,
    ('300',2746):2812,('876',3606):3676,
    ('759',3692):3720,('876',3692):3720,('688',3863):3905,
    ('门06',4385):4387,('1035',4468):4469,('300',4468):4542,('补12',4890):4980,('1035',5085):5120,
}
def table(p):
    with Path(p).open(encoding='utf-8') as f:
        return list(csv.reader(f,delimiter='\t'))[1:]
def output(p,names,rows):
    with Path(p).open('w',encoding='utf-8') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(names.split());w.writerows(rows)
def tc(f):
    m,r=divmod(f-1,1440);s,j=divmod(r,24)
    return f'{m:02}:{s:02}:{j:02}'
def compact(ns):
    out=[]
    for k in sorted(set(ns)):
        if out and out[-1][-1]==k-1:out[-1].append(k)
        else:out.append([k])
    return '、'.join(f'{a[0]:02}'if len(a)==1 else f'{a[0]:02}–{a[-1]:02}'for a in out)
def check(d):
    notes=load(d.titles)
    d.out.mkdir(exist_ok=True,parents=True)
    headers=json.loads((d.input/'labels.json').read_text())
    h,w=headers['shape']
    shots={t.code:i for i,t in enumerate(takes,1)}
    order={j:t for t,j in shots.items()}
    counts=defaultdict(set)
    view=defaultdict(dict)
    for code,q,k,*raw in table(d.input/'shots.tsv'):
        f=int(q)
        assert 1<=f<=takes[-1].end
        n=shots[code]
        assert takes[n-1].start<=f<=takes[n-1].end
        counts[n].add(f)
        view[k][f]=[n]+[float(x) for x in raw]
    catalog={r[0]:r for r in table(d.footprints) if r[2] not in ('南邻背景','校外背景')}
    assert sorted(catalog)==sorted(headers['groups'][1:])
    refs={'OSM'}|{r[0]for name in ('images','sources','checks','panoramas')for r in table(d.refs/(name+'.tsv'))}
    for note in notes:
        assert not(set(note.sources.split())-refs),note.sources
        assert not(set(note.ids.split())-set(catalog)-{'-'}),note.ids
    srt(notes,d.out/'places.srt')
    evidence=defaultdict(list)
    def percent(g):return round(g*.1,3)
    def at(k,f):return view[k].get(f,[0]*9)
    def score(row):return row[1]*.35+row[2]*.65
    def metrics(k,F,prefer=None):
        if not F or not any(f in view[k]for f in F):
            return [0,0,0,0,0,'','']
        f=max(F,key=lambda f:score(at(k,f)))
        if prefer is not None:
            assert min(F)-8<=prefer<=max(F)+8,(k,prefer)
            f=min((q for q in F if at(k,q)[1]),key=lambda q:(abs(q-prefer),q))
        best=at(k,f)
        return [f,percent(best[1]),percent(best[2]),percent(mean(at(k,q)[1]for q in F)),
               percent(mean(at(k,q)[2]for q in F)),round(best[7]*100/w,1),round(best[8]*100/h,1)]
    for k in catalog:
        for j,F in sorted(counts.items()):
            a=metrics(k,sorted(F))
            if a[0]:evidence[k].append([j,order[j],*a])
    output(d.out/'visibility.tsv','组号 镜号 机位 代表帧 该帧占画面% 该帧近竖面% 镜内平均% 镜内平均近竖面% 代表帧横向中心% 代表帧纵向中心%',
        ([k,*r] for k in catalog for r in evidence[k]))
    review={r[0]:r[1:]for r in table(d.reviews)} if d.reviews and d.reviews.exists()else {}
    context={r[0]:r[1:]for r in table(d.context)}
    assert set(context)==set(catalog)-{k for o in notes for k in o.ids.split()}
    rows=[];lo=[]
    for k,r in catalog.items():
        subtitles=[o for o in notes if k in o.ids.split()]
        key=sorted(evidence[k],key=lambda row:-(.33*row[5]+.67*row[6]))
        if not subtitles:subtitles=[None]
        for o in subtitles:
            if o:
                ns=[i for i,t in enumerate(takes,1)if t.start<=o.last and t.end>=o.first]
                F=[f for j in ns for f in sorted(counts[j])if o.first<=f<=o.last]
                a=metrics(k,F,PORTRAITS.get((k,o.first)))
                ref=o.sources
                title=[compact(ns),tc(o.first),tc(o.last),o.first,o.last,o.title,o.body]
                # Interior sets belong to their building for identification
                # but are outside the scope of exterior mesh-area estimates.
                if all(takes[j-1].code in ('room','ocular','stage','fossil')for j in ns):
                    a=['']*7
                elif a[3]<1 or a[4]<.35:lo.append((k,compact(ns),*a[:5]))
            else:
                a=['']*7
                ref,scene,fr=context[k]
                assert not(set(ref.split())-refs),ref
                title=['']*7
                if scene:
                    assert fr and int(fr) in counts[int(scene)],(k,scene,fr)
                    a=metrics(k,sorted(counts[int(scene)]),int(fr))
                    assert a[0]==int(fr) and a[1]>0,(k,a)
            top=' '.join(f'{j:02}({tot:g}/{wall:g})' for j,_,_,_,_,tot,wall,*etc in key[:4])
            distinct=compact(q[0]for q in key if q[5]>=.1)
            finding=review.get(f'{k}@{title[3]}',review.get(k,['待复看','']))
            rows.append([k,r[2],r[3],r[10],*title,ref,*a,top,distinct,*finding])
    rows.sort(key=lambda row:(int(row[7]or 1e6),row[0]))
    output(d.out/'coverage.tsv','组号 范围 类别 对象 字幕镜号 入时码 出时码 含首帧 含末帧 地名 简介 依据 代表帧 该帧画面% 该帧近竖面% 标注段或所在镜头平均% 标注段或所在镜头平均近竖面% 横向中心% 纵向中心% 另查镜号(均面积%/均近竖面%) 镜均面积至少千分之一的镜号 展示方式 复核说明',rows)
    print(len(catalog),'groups',len(notes),'titles',len(rows),'assignments',sum(map(len,evidence.values())),'observations')
    print('Check labels against small or foreshortened areas in the following scenes')
    for r in lo:print(*r)
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('input',type=Path)
    p.add_argument('--titles',type=Path,default=DATA)
    p.add_argument('--out',type=Path,default=ROOT/'docs/post')
    p.add_argument('--footprints',type=Path,default=ROOT/'docs/footprints.tsv')
    p.add_argument('--refs',type=Path,default=ROOT/'docs/references')
    p.add_argument('--reviews',type=Path,default=ROOT/'docs/post/remarks.tsv')
    p.add_argument('--context',type=Path,default=ROOT/'docs/post/context.tsv')
    check(p.parse_args())
