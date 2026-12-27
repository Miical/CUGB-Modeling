"""Find local one-frame changes added by the optical pass.

Compare the original and developed 1080p AVC clips in the same frame
order. Measure decoded TV-range Y on 6x6 cells. On cells where the
original changes by no more than 3 codes either side, flag excursions
of the difference beyond its two neighbours. Report the strongest
coherent 42x42 region with partial support. Moving shade, disocclusion
and H.264 residuals all contribute; inspect the frames before interpreting.
"""
import argparse,csv,itertools,sys
from pathlib import Path
import cv2,numpy as np
from flashes import stream,itinerary
cv2.setNumThreads(1)
H,W=180,320
BOX=7
def cells(a,b):
    def reduce(v):
        # Accumulate integers exactly, including at the frame boundary.
        return cv2.boxFilter(v,cv2.CV_32F,(6,6),anchor=(0,0),normalize=False,
                             borderType=cv2.BORDER_CONSTANT)[::6,::6].copy()/36
    aa=reduce(a)
    return aa,reduce(b)-aa
def pulse(a,b,c):
    x,u=a;y,v=b;z,w=c
    ok=(np.abs(x-y)<=3)&(np.abs(z-y)<=3)
    mask=ok.astype('f')
    # A gradual change contributes nothing when the centre lies
    # between the values in the adjacent frames.
    value=(v-np.clip(v,np.minimum(u,w),np.maximum(u,w)))*mask
    def local(q):
        return cv2.boxFilter(q,cv2.CV_32F,(BOX,BOX),anchor=(0,0),normalize=False,
                             borderType=cv2.BORDER_CONSTANT)[:H-BOX+1,:W-BOX+1]
    covered=local(mask)
    signed=local(value)/(BOX*BOX)
    absmean=abs(signed)
    absmean[covered<BOX*BOX*.62]=0.
    _,top,_,(xx,yy)=cv2.minMaxLoc(absmean)
    if not top:xx=yy=0
    return [round(float(mask.mean()),6),round(float(v.mean()),6),
            round(float(abs(value).sum()/max(1,mask.sum())),6),
            round(float(np.sign(signed[yy,xx])*top),5),6*xx+BOX*3,6*yy+BOX*3,
            int(covered[yy,xx]) if top else 0]
def test():
    rgb=np.zeros((1080,1920),np.uint8)+80
    p=np.zeros_like(rgb);p[-42:,-42:]=10
    a=cells(rgb,rgb);b=cells(rgb,rgb+p)
    assert pulse(a,a,b)[3]==0 and pulse(a,b,cells(rgb,rgb+2*p))[3]==0
    assert pulse(a,b,a)[3:]==[10,1899,1059,49]
    assert pulse(b,a,b)[3:]==[-10,1899,1059,49]
    assert pulse(a,cells(rgb+p,rgb+p*2),a)[3]==0
    print('Passed constant, ramp, source motion and both impulse polarities.')
def scan(d):
    with d.out.open('x',encoding='utf-8',newline='') as fo:
        wr=csv.writer(fo,delimiter='\t',lineterminator='\n')
        wr.writerow('shot frame stable_fraction change_mean pulse_mean strongest_signed x y stable_cells'.split())
        carry=[];last=0
        for i,first,end in itinerary(d.table):
            if d.shots and i not in d.shots:continue
            if i>4 or last+1!=i:carry=[]
            key=f'{i:03}.mp4'
            old=stream(d.original/key)
            new=stream(d.clean/key)
            count=0;rows=[]
            for left,right in itertools.zip_longest(old,new):
                if left is None or right is None:raise ValueError('Clip lengths differ '+key)
                carry.append(cells(left,right))
                if len(carry)==3:
                    # The first four shots form a single continuous move.
                    f=first+count-1
                    rows.append([i-(f<first),f]+pulse(*carry))
                    carry=carry[1:]
                count+=1
            if count!=end-first+1:raise ValueError(key)
            wr.writerows(rows);fo.flush();last=i
            print(i,count,'peak',max(rows,key=lambda a:abs(a[5])),flush=True)
if __name__=='__main__':
    if sys.argv[1:]==['--test']:test()
    else:
        p=argparse.ArgumentParser(description=__doc__)
        p.add_argument('original',type=Path)
        p.add_argument('clean',type=Path)
        p.add_argument('out',type=Path)
        p.add_argument('--table',type=Path,default=Path(__file__).resolve().parents[2]/'docs/shots.tsv')
        p.add_argument('--shots',nargs='+',type=int)
        scan(p.parse_args())
