"""Check displayed chroma separately from exposure using pairs of clean AVC shots.

For a desktop comparison we map limited-range 709 Y'CbCr to R'G'B' and use
the sRGB transfer function with a D65 white point. C*ab is chroma and does
not model a viewer's adaptation or the display's actual viewing conditions.
"""
from pathlib import Path
import argparse,csv,json,hashlib,subprocess
from concurrent.futures import ThreadPoolExecutor
import cv2,numpy as np
from display import probe

ROOT=Path(__file__).resolve().parents[2]
WIDTH,HEIGHT=480,270
cv2.setNumThreads(1)

def view(rgb):
    l,a,b=cv2.split(cv2.cvtColor(rgb*np.float32(1/255),cv2.COLOR_RGB2Lab))
    c=cv2.magnitude(a,b)
    return [l.mean(),c.mean(),np.percentile(c,98),100.*(c>50).mean()]

def tables(folder,k,length):
    p=folder/f'{k:03d}.mp4'
    meta=json.loads(p.with_suffix('.json').read_bytes())
    fmt=probe(p)
    if (int(fmt['nb_frames'])!=length or meta['frames']!=length
            or hashlib.sha256(p.read_bytes()).hexdigest()!=meta['sha256']
            or meta.get('lettered')):
        raise ValueError('Expected original clean AVC shot',p)
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-err_detect','explode','-threads','3',
         '-i',str(p),'-an','-map','0:v:0','-filter_threads','2','-vf',
         f'scale={WIDTH}:{HEIGHT}:flags=area+full_chroma_int+accurate_rnd:in_range=tv:out_range=full:in_color_matrix=bt709',
         '-pix_fmt','rgb24','-vsync','0','-f','rawvideo','-']
    seq=[]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE)as f:
        while frame:=f.stdout.read(WIDTH*HEIGHT*3):
            seq.append(view(np.frombuffer(frame,dtype=np.uint8).reshape(HEIGHT,WIDTH,3)))
        if f.wait() or len(seq)!=length:
            raise ValueError('Video decode',p)
    return np.array(seq,dtype=np.float64),meta

def compare(args,item):
    left,right=map(int,item[0].split('–'))
    k=int(item[1])
    length=right-left+1
    raw,original=tables(args.raw,k,length)
    new,receipt=tables(args.developed,k,length)
    if (receipt['inputs']['original']!=original['sha256'] or
            (receipt['first'],receipt['last'])!=(left,right)):
        raise ValueError('Input records do not match',k)
    diff=new[:,1]-raw[:,1]
    i=int(np.argmax(diff))
    return [k,left,right,*[f'{v:.6f}'for v in (*raw.mean(0),*new.mean(0),diff[i])],i+left]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('raw',type=Path)
    p.add_argument('developed',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--workers',type=int,default=1)
    p.add_argument('--shots',type=int,nargs='+')
    args=p.parse_args()
    with (ROOT/'docs/shots.tsv').open(encoding='utf8')as file:
        rows=list(csv.reader(file,delimiter='\t'))[1:]
    if args.shots:
        rows=[r for r in rows if int(r[1])in args.shots]
        if len(rows)!=len(set(args.shots)):raise ValueError(args.shots)
    if args.out.exists():raise FileExistsError(args.out)
    with ThreadPoolExecutor(args.workers)as pool:
        result=list(pool.map(lambda r:compare(args,r),rows))
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('x',encoding='utf8',newline='')as file:
        t=csv.writer(file,delimiter='\t',lineterminator='\n')
        names=['L','C','C98','C_gt50_pct']
        t.writerow(['shot','first','last']+[a+b for a in ('raw_','new_')for b in names]+['max_mean_delta_C','frame'])
        t.writerows(result)
    x=np.array(result,dtype='f8')
    stats=np.average(x[:,3:11],axis=0,weights=x[:,2]-x[:,1]+1)
    print(len(result),'shots',names,'raw',stats[:4].round(4),'developed',stats[4:].round(4))

if __name__=='__main__':
    main()
