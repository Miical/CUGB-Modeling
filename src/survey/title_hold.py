"""Measure title and credit lettering through the full-opacity portions.

This complements caption_check.py. The camera compositor burns these two
graphics into both editions, including the clean version. Fixed graphics
and coordinates refer to the released cut. Luma is in 8-bit TV codes.
Run: python3 -B src/survey/title_hold.py CUGB-Tour.mp4 build/ink.tsv
"""
import argparse,csv,subprocess
from pathlib import Path
import cv2
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
W,H=1920,1080
LAYOUT={
 'title':(4,207,280,[
    ('片名',70,26,781,187),('校名与地址',79,189,830,245),
    ('片头作者',84,247,320,302)]),
 'credits':(67,5762,5874,[
    ('署名',126,817,945,887),('地图',81,888,1168,925),
    ('建筑',81,926,1168,960),('高程',81,961,1168,1004),
    ('片尾作者',1612,817,1841,897)])}

def masks(name,layout):
    rgba=cv2.imread(str(ROOT/'data'/(name+'.png')),cv2.IMREAD_UNCHANGED)
    c=cv2.resize(rgba,(W,H),interpolation=cv2.INTER_AREA)
    ink=(c[:,:,:3].min(axis=2)>176)&(c[:,:,3]>205)
    outline=(c[:,:,:3].mean(axis=2)>65)
    def expand(z,sz):return cv2.dilate(z.astype(np.uint8),np.ones((sz,sz),np.uint8)).astype(bool)
    air=expand(ink,19)&~expand(outline,5)
    for desc,x,y,r,b in layout:
        box=np.s_[y:b,x:r]
        assert min(ink[box].sum(),air[box].sum())>40,desc
        yield desc,box,ink[box],air[box]

def frames(source,s,start,end):
    if source.is_dir():
        for f in range(start,end+1):
            file=source/f'{s:03}'/f'{f:04}.png'
            if not file.exists():raise ValueError(file)
            bgr=cv2.imread(str(file))
            if bgr.shape!=(H,W,3):raise ValueError(file)
            y=np.dot(bgr.astype(np.float32),np.float32([.0722,.7152,.2126]))
            yield f,16.+(219./255.)*y
        return
    cmd=['ffmpeg','-v','error','-xerror','-nostdin','-threads','3','-ss',str((start-1)/24),'-i',str(source),
         '-frames:v',str(end-start+1),'-map','0:v:0','-an','-filter_threads','1','-vf','extractplanes=y',
         '-pix_fmt','gray','-vsync','0','-f','rawvideo','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE)as proc:
        for f in range(start,end+1):
            y=np.frombuffer(proc.stdout.read(W*H),np.uint8).reshape(H,W)
            yield f,y
        if proc.stdout.read(1)or proc.wait():raise ValueError('decode')

def run(source,dst,test=None):
    cv2.setNumThreads(1)
    rows=[]
    for name,(s,start,end,parts)in LAYOUT.items():
        if test:end=min(test,end)
        if end<start:continue
        samples=list(masks(name,parts))
        for f,y in frames(source,s,start,end):
            for desc,box,ink,air in samples:
                a=y[box][ink];b=y[box][air]
                values=a.mean(),b.mean(),a.mean()-b.mean(),np.percentile(a,10)-np.percentile(b,90)
                rows.append([f,desc,*(round(float(v),3)for v in values)])
        for desc,*_ in parts:
            candidates=[row for row in rows if row[1]==desc]
            print(desc,len(candidates),'min p10-p90',min(candidates,key=lambda r:r[-1]))
    if not rows:raise ValueError('missing frames')
    with dst.open('w',newline='',encoding='utf-8')as fp:
        w=csv.writer(fp,delimiter='\t',lineterminator='\n')
        w.writerow('帧 区域 字面均值 邻近均值 平均差 字面P10减邻近P90'.split())
        w.writerows(rows)
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path,help='Complete MP4 or directory of shot/PNG originals')
    p.add_argument('table',type=Path)
    p.add_argument('--until',type=int,help='Last frame for partial tests')
    o=p.parse_args()
    run(o.source,o.table,o.until)
