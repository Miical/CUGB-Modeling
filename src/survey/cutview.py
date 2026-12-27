"""Build an offline review page for a continuous film using flow.py's data.

python3 -B src/survey/cutview.py build/flow --html docs/cuts.html --table docs/verification/pace.tsv
The HTML goes one directory below the master, next to the other documentation.
"""
from pathlib import Path
import base64,csv,json,sys,argparse
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src/post'))
from audio_check import read_pcm,S
SOURCES=('Music','Ambience','Foley')
METRICS=('p50','p90','x','y','centreX','centreY')
HEADERS='速度中值 高速区 全幅水平 全幅垂直 中心水平 中心垂直 音乐 环境 拟音'.split()

def db(r):return np.round(10*np.log10(np.maximum(np.mean(r,axis=0),1e-12)),2).tolist()

def film_data(folder,sound):
    with (ROOT/'docs/shots.tsv').open(encoding='utf8')as stream:
        shots=[dict(no=int(k),title=name,first=int(span.split('–')[0]),last=int(span.split('–')[1]),
                    tc=tc,move=move)for span,k,tc,seconds,name,code,mm,m,light,move in list(csv.reader(stream,delimiter='\t'))[1:]]
    n=shots[-1]['last']
    # Energy for each editorial frame. Treat the two channels with equal weight.
    energies=[]
    for source in SOURCES:
        pcm=read_pcm(sound/(source+'.wav'),0,n*S)
        energy=np.square(pcm.reshape(n,-1),dtype=np.float64).mean(axis=1)
        energies.append(energy)
    energy=np.array(energies).T
    with (folder/'flow.tsv').open(encoding='utf8') as stream:
        velocity={int(row['frame']):[float(row[key])for key in METRICS]for row in csv.DictReader(stream,delimiter='\t')}
    assert len(velocity)==n-len(shots)+3
    for s in shots:
        assert s['last']-s['first']>=11
        assert all(f in velocity for f in range(s['first']+1,s['last']+1))
    def side(first):
        # Exactly 12 displayed frames, hence 11 within-side pairs.
        features=[velocity[q]for q in range(first+1,first+12)]
        motion=np.median(features,axis=0).round(2).tolist()
        return motion+db(energy[first-1:first+11])
    visual=[]
    for k in range(1,len(shots),6):
        f=folder/f'cut{k:02}.jpg'
        h=min(6,len(shots)-k)
        with Image.open(f)as im:assert im.size==(1212,114*h)
        visual.append('data:image/jpeg;base64,'+base64.b64encode(f.read_bytes()).decode())
    cuts=[];table=[]
    for i,(p,q)in enumerate(zip(shots,shots[1:])):
        centre=q['first']
        assert centre==p['last']+1 and i+2==q['no']
        l,r=side(centre-12),side(centre)
        marks=np.round(10*np.log10(np.maximum(1e-12,energy[centre-13:centre+11])),1)
        assert marks.shape==(24,3)
        pre=0 if i<3 else 1
        cuts.append(dict(values=[l,r],sound=marks.T.tolist(),cut=pre))
        table.append([i+1,i+2,centre,q['tc'],'切景'if pre else '连续',*l,*r])
    cols=['出镜','入镜','后段首帧','时间码','类型']+[s+h for s in ('前','后')for h in HEADERS]
    return (cols,table),dict(shots=shots,cuts=cuts,grids=visual,n=n)

def build(flow,table,html,sound):
    (cols,records),data=film_data(flow,sound)
    template=Path(__file__).with_name('cutview.tmpl').read_text(encoding='utf8')
    assert template.count('@@SHOW@@')==1
    content=json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    for f in table,html:f.parent.mkdir(parents=True,exist_ok=True)
    with table.open('w',encoding='utf8',newline='')as fp:
        w=csv.writer(fp,delimiter='\t',lineterminator='\n')
        w.writerow(cols);w.writerows(records)
    html.write_text(template.replace('@@SHOW@@',content),encoding='utf8')
    print(len(records),'connections,',len(data['grids']),'sheets,',html.stat().st_size,'bytes')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('flow',type=Path)
    ap.add_argument('--table',type=Path,default=ROOT/'docs/verification/pace.tsv')
    ap.add_argument('--html',type=Path,default=ROOT/'docs/cuts.html')
    ap.add_argument('--sound',type=Path,default=ROOT/'sound')
    o=ap.parse_args()
    build(o.flow,o.table,o.html,o.sound)
