"""Produce the local R302 comparison page from checked observations. No photos copied."""
from pathlib import Path
import argparse,csv,json,math,sys,statistics
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from calibration import report,project,location,basis,lens,W,H

def rows(file):
    with file.open(encoding='utf-8',newline='')as f:return list(csv.reader(f,delimiter='\t'))[1:]
def make(args):
    measured=rows(args.points)
    refs=rows(ROOT/'data/aerial.tsv')
    photo=next(r for r in rows(ROOT/'docs/references/images.tsv')if r[0]=='R302_001')
    assert [int(v)for v in photo[16:18]]==[W,H] and len(photo[18])==64
    page=next(r[11]for r in rows(ROOT/'docs/references/sources.tsv')if r[0]==photo[1])
    assert page.startswith('https://xinwen.bjd.com.cn/')
    groups={}
    for r in rows(ROOT/'docs/post/coverage.tsv'):
        if r[7]:groups.setdefault(r[0],r[0]+'-'+r[7])
    out=[];d=report()
    assert len(measured)==len(refs)==len(d)==39
    for i,(r,v,(land,early,late))in enumerate(zip(measured,refs,d),1):
        assert int(r[0])==int(v[0])==i and r[1]==v[1]==land
        def pair(start):return [float(x)for x in r[start:start+2]]
        u,init,now,near=pair(3),pair(5),pair(7),pair(16)
        assert math.dist(u,list(map(float,v[2:4])))<.001
        assert abs(early-math.dist(u,init))<.01 and abs(late-math.dist(u,now))<.01
        point=list(map(float,v[7:10]))
        assert math.dist(project(point),now)<.01
        asset=r[2]
        out.append(dict(n=i,title=land,pick=u,early=init,late=now,surface=near,coords=point,
                  dx=round(early,3),dy=round(late,3),node=r[11],gap=float(r[10]),
                  group=asset,card=groups.get(asset,'')))
    def stats(k):
        v=[row[k]for row in out]
        return [round(statistics.median(v),1),round(max(v),1)]
    data=dict(width=W,height=H,sha=photo[18],page=page,landmarks=out,before=stats('dx'),after=stats('dy'),
              lens=round(lens,3),location=[round(n,3)for n in location],
              closer=sum(1 for r in out if r['dy']<r['dx']-.01),farther=sum(1 for r in out if r['dy']>r['dx']+.01))
    template=Path(__file__).with_suffix('.html').read_text(encoding='utf8')
    text=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    assert template.count('/* data */')==1
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(template.replace('/* data */',text),encoding='utf8')
    print('R302 projection',len(out),data['before'],data['after'],data['closer'],data['farther'])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--points',type=Path,default=ROOT/'docs/verification/control.tsv')
    p.add_argument('--out',type=Path,default=ROOT/'docs/projection/index.html')
    make(p.parse_args())
