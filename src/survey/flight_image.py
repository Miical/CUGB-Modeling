"""Check the opening camera changes or the unbroken South Gate flight at native resolution.

Read the first four shots of the actual feature without transcoding. Keep the
triplets straddling the camera change, which flashes.py omits at regular cuts.
Track visible points forwards and backwards in the local neighbourhood. Ignore
points with a large round-trip error, retaining the count. The diagnostics can
miss smoke, defocus and regions without corners. Always review the pictures.

With --south, inspect every interior frame of shot 58. The six landmarks
mark the transition from the original trajectory into the extended curve,
then five render-batch boundaries. None are editorial cuts.
"""
from pathlib import Path
import sys,subprocess,csv,argparse
from collections import deque
import cv2,numpy as np
cv2.setNumThreads(2)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from flashes import measure,W,H
from produce import itinerary
ROOT=Path(__file__).resolve().parents[2]

def pictures(source,groups):
    def one(movie,n,start=1):
        # Select by decoded frame index, including in the combined feature.
        trim=['-vf','trim=start_frame='+str(start-1)] if start>1 else []
        cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror','-err_detect','explode',
             '-threads','3','-i',str(movie),'-map','0:v:0',*trim,'-frames:v',str(n),'-pix_fmt','yuv420p','-vsync','0','-f','rawvideo','-']
        with subprocess.Popen(cmd,stdout=subprocess.PIPE)as proc:
            pixels=W*H
            for z in range(n):
                chunk=proc.stdout.read(pixels*3//2)
                if len(chunk)!=pixels*3//2:raise ValueError(('missing frame',z+1))
                y,u,v=np.split(np.frombuffer(chunk,np.uint8),[pixels,pixels*5//4])
                yield y.reshape((H,W)),np.array([y.mean(),u.mean(),v.mean()])
            if proc.stdout.read(1)or proc.wait():raise RuntimeError('unexpected movie length or decoder error')
    if source.is_dir():
        for j,l,r in groups:yield from one(source/f'{j:03}.mp4',r-l+1)
    else:
        start=groups[0][1]
        yield from one(source,groups[-1][-1]-start+1,start)

def movement(a,b,c):
    flags=dict(winSize=(25,25),maxLevel=3,criteria=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,25,.01))
    p=cv2.goodFeaturesToTrack(b,maxCorners=720,qualityLevel=.011,minDistance=24,blockSize=7)
    if p is None:return [0,0,*(['']*7)]
    def follow(x):
        q,pass1,_=cv2.calcOpticalFlowPyrLK(b,x,p,None,**flags)
        rev,pass2,_=cv2.calcOpticalFlowPyrLK(x,b,q,None,**flags)
        ok=pass1[:,0].astype(bool)&pass2[:,0].astype(bool)
        return q[:,0]-p[:,0],ok&(np.linalg.norm(rev[:,0]-p[:,0],axis=1)<.75)
    before,left=follow(a)
    after,right=follow(c)
    ix=left&right
    if not ix.any():return [len(p),0,*(['']*7)]
    x=-before[ix];y=after[ix]
    v=np.median(y,axis=0)
    def norm(t):return np.linalg.norm(t,axis=1)
    u,w,acc=norm(x),norm(y),norm(y-x)
    return [len(p),int(ix.sum()),*[round(float(q),4)for q in (*v,np.median(u),np.median(w),
            np.percentile(w,90),np.median(acc),np.percentile(acc,90))]]

def review(source,dst,last,south=False):
    table=itinerary(ROOT/'docs/shots.tsv')
    if south:
        groups=table[57:58]
        assert list(map(tuple,groups))==[(58,4383,4844)]
        cuts=[4427,4469,4554,4626,4693,4765]
    else:
        groups=table[:last]
        assert [k[-1]for k in groups]==[72,140,169,332][:last]
        cuts=[t[-1]for t in groups[:-1]]
    rows=[];queue=deque(maxlen=3)
    for n,item in enumerate(pictures(source,groups),groups[0][1]):
        queue.append(item)
        if len(queue)<3:continue
        f=n-1
        near=min(cuts,key=lambda z:abs(f-.5-z))
        if not south and not near-11<=f<=near+12:continue
        (a,_),(b,pm),(c,cm)=queue
        delta=[round(v,4) for v in cm-pm]
        data=[near,f,int(f in (near,near+1)),*delta,*measure(a,b,c),*movement(a,b,c)]
        rows.append(data)
        if data[2]:print(near,f,'next ΔYUV',delta,'peak',data[8],'tracks',data[13],'speed, accel',data[-5:])
    assert len(rows)==(460 if south else len(cuts)*24)
    assert [a[1]for a in rows if a[2]]==[i for j in cuts for i in (j,j+1)]
    dst.parent.mkdir(parents=True,exist_ok=True)
    with dst.open('w',encoding='utf8',newline='')as fp:
        wr=csv.writer(fp,delimiter='\t',lineterminator='\n')
        wr.writerow(['landmark_after' if south else 'switch_after']+'centre straddle next_dY next_dU next_dV mean_outside px_gt18 patch12 x y sign corners tracked dx dy prior_px next_px next90_px accel accel90'.split())
        wr.writerows(rows)
    print("PASS",len(cuts),"landmarks" if south else "joins",len(rows),"triplets")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('movie',type=Path)
    p.add_argument('table',type=Path)
    modes=p.add_mutually_exclusive_group()
    modes.add_argument('--through',type=int,choices=(2,3,4),default=4)
    modes.add_argument('--south',action='store_true')
    a=p.parse_args()
    review(a.movie,a.table,a.through,a.south)
