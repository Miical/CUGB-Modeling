"""Read an assembled film in order and prepare cut-by-cut comparison sheets.

The reports measure tone and inter-shot contrast for manual review. They do
not prescribe cuts or mark a deliberately large change as an error. Decoding
parameters and the 960-wide inspection reference are shared with motion.py.
"""
from pathlib import Path
import sys,csv,argparse
import numpy as np
import cv2
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from produce import itinerary
from survey.motion import decoder,save,tile,luma

def analyse(movie,table,dest):
    dest.mkdir(exist_ok=True,parents=True)
    rows=[];strips=[]
    frames=iter(decoder(movie))
    previous=None;count=0
    for index,start,end in itinerary(table):
        assert start==count+1
        picks=set(np.rint(np.linspace(start,end,5)).astype(int))
        vectors=[]
        row=[]
        for i in range(start,end+1):
            pic=next(frames)
            small=cv2.resize(pic,(240,135),interpolation=cv2.INTER_AREA)
            y=luma(small)
            if i==start:
                cut=None if previous is None else [y.mean()-previous.mean(),cv2.absdiff(y,previous).mean()]
            previous=y
            b,g,r,_=cv2.mean(small)
            vectors.append([y.mean(),y.std(),r-b,r,g,b])
            if i in picks:row.append(tile(pic,i,224))
            count+=1
        if len(row)!=5:raise ValueError('Expected >= 5 frames per shot')
        d=np.array(vectors)
        rows.append([index,start,end,round(len(vectors)/24,4),*np.round(d.mean(axis=0),3),
                     *np.round(d[[0,-1],0],3),*(['',''] if cut is None else np.round(cut,3))])
        strips.append(np.hstack(row))
    assert next(frames,None) is None
    for i in range(0,len(rows),10):
        save(dest/f'sequence-{i+1:03d}.jpg',np.vstack(strips[i:i+10]))
    with (dest/'cuts.tsv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow('shot first last seconds y contrast r_minus_b r g b y_in y_out cut_delta_y cut_abs_y'.split())
        w.writerows(rows)
    jump=sorted(rows[1:],key=lambda r:-abs(r[-2]))[:7]
    print('Frames',count,'shots',len(rows),'largest brightness changes into',[(r[0],float(r[-2]))for r in jump])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ['movie','table','dest']:p.add_argument(key,type=Path)
    a=p.parse_args()
    analyse(a.movie,a.table,a.dest)
