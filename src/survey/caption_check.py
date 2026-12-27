"""Compare the two decoded editions, one frame at a time.

The card and clean edition predict the final video luma under each caption.
The two streams were encoded separately. Error below is in 8-bit Y codes,
before any monitor gamma. Text vs local surround is descriptive and is used
only to identify the difficult frames. This is not a screen contrast standard.
"""
from pathlib import Path
from functools import lru_cache
import numpy as np
import cv2
import argparse,sys,json,subprocess,csv
from itertools import zip_longest

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'src/post'),str(ROOT/'src')]
from lettering import load,plate,FACE,DATA
from itinerary import takes
from produce import digest

def decode(file,w,h):
    args=['ffmpeg','-nostdin','-loglevel','error','-xerror','-err_detect','explode',
          '-threads','4','-i',str(file),'-map','0:v:0','-an','-filter_threads','1',
          '-vf','extractplanes=y','-pix_fmt','gray','-vsync','0','-f','rawvideo','-']
    with subprocess.Popen(args,stdout=subprocess.PIPE) as job:
        while True:
            block=job.stdout.read(w*h)
            if not block:break
            yield np.frombuffer(block,np.uint8).reshape(h,w)
        if job.wait():raise OSError('decode failed')

@lru_cache(maxsize=5)
def reference(row,w):
    im,(x,y)=plate(row,w)
    rgba=np.asarray(im).astype(np.float32)
    # Limited-range codes, explicitly matching the export colour matrix.
    Y=16.+(rgba[:,:,:3]@np.float32([.2126,.7152,.0722]))*(219./255.)
    a=rgba[:,:,3]/255.
    writing=(Y>200)&(a>.9)
    gy,gx=np.nonzero(writing)
    h=w*9//16
    bounds=[int(t)for t in (gx.min()+x,gy.min()+y,w-(gx.max()+x+1),h-(gy.max()+y+1))]
    assert min(bounds[::2])>=w*.05 and min(bounds[1::2])>=h*.05,(row,bounds)
    dilate=lambda m,n:cv2.dilate(m.astype(np.uint8),np.ones((n,n),np.uint8)).astype(bool)
    # Sample dark patch 3 to 9 pixels around the letters at 1080p.
    nearby=dilate(writing,19 if w==1920 else 11)
    surround=nearby & ~dilate(Y>60,5 if w==1920 else 3)
    assert min(writing.sum(),surround.sum())>12
    return (slice(y,y+im.height),slice(x,x+im.width)),Y,a,writing,surround,bounds

def measure(clean,main,note,w,f):
    crop,Y,a,ink,air,b=reference(note,w)
    old=clean[crop].astype(np.float32)
    new=main[crop].astype(np.float32)
    expected=a*(Y-old)
    change=new-old
    level=note.opacity(f)
    residual=np.abs(change-level*expected)
    weight=float(np.sum(expected*expected))
    coefficient=float(np.sum(expected*change))/max(1.,weight)
    letters=new[ink]
    bg=new[air]
    return [f,level,coefficient,abs(level-coefficient),float(residual.mean()),
            float(residual[ink].mean()),float(letters.mean()-bg.mean()),
            float(np.percentile(letters,10)-np.percentile(bg,90))]

def probe(file,w,h,n):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_streams','-of','json',str(file)]))['streams'][0]
    assert (data['width'],data['height'],int(data['nb_frames']))==(w,h,n)
    assert data['pix_fmt']=='yuv420p' and data['color_range']=='tv' and data['color_space']=='bt709'

def check(d):
    cv2.setNumThreads(1)
    w=d.width
    h=w*9//16
    a,b=d.range
    assert 1<=a<=b<=len(takes)
    lo,hi=takes[a-1].start,takes[b-1].end
    for file in (d.clean,d.main):probe(file,w,h,hi-lo+1)
    titles=load(d.places)
    found=[[]for _ in titles]
    evidence=[]
    count=0
    for f,pair in enumerate(zip_longest(decode(d.clean,w,h),decode(d.main,w,h)),lo):
        clean,main=pair
        assert clean is not None and main is not None
        for i,note in enumerate(titles):
            if note.first<=f<=note.last:
                line=measure(clean,main,note,w,f)
                found[i].append(line)
                evidence.append([i+1,f]+[round(t,5) for t in line[1:]])
        count+=1
    assert count==hi-lo+1
    cards=[]
    for k,(row,lines) in enumerate(zip(titles,found),1):
        first,last=max(lo,row.first),min(hi,row.last)
        if last<first:continue
        assert len(lines)==last-first+1
        raw=np.asarray(lines)
        full=raw[raw[:,1]>=.9999]
        def peak(col,small=False):
            pts=full if small else raw
            if not len(pts):return None
            i=(np.argmin if small else np.argmax)(pts[:,col])
            return [round(float(pts[i,col]),4),int(pts[i,0])]
        s=dict(id=k,title=row.title,first=first,last=last,full=len(full),
               margins_LTRB=reference(row,w)[-1],opacity_error=peak(3),field_mae=peak(4),
               ink_mae=peak(5),min_gap=peak(6,True),min_tail_gap=peak(7,True))
        cards.append(s)
    flags=[s for s in cards if s['opacity_error'][0]>.06 or s['ink_mae'][0]>9 or
           (s['min_gap'] is not None and s['min_gap'][0]<65)]
    result=dict(first=lo,last=hi,width=w,height=h,main_sha256=digest(d.main),clean_sha256=digest(d.clean),
                locations_sha256=digest(d.places),font_sha256=digest(FACE),count=len(cards),
                exposures=len(evidence),full=sum(x['full']for x in cards),flagged=[x['id']for x in flags],
                metrics='[value, frame] extrema. Y in limited-range codes. Gaps exclude fades.',
                cards=cards)
    d.out.parent.mkdir(parents=True,exist_ok=True)
    d.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with d.out.with_suffix('.tsv').open('w',encoding='utf-8',newline='')as f:
        writer=csv.writer(f,delimiter='\t',lineterminator='\n')
        writer.writerow('标注号 帧 设定不透明度 解码拟合值 绝对偏差 全卡平均误差 字芯平均误差 字芯与周围均差 字芯P10减周围P90'.split())
        writer.writerows(evidence)
    print('Read',count,'frames per edition,',len(cards),'cards,',len(evidence),'caption frames. Inspect',result['flagged'])
    for col in ['opacity_error','ink_mae','min_gap','min_tail_gap']:
        seq=[(x[col],x['title'])for x in cards if x[col]]
        if seq:print(col,(min if col.startswith('min')else max)(seq))
    if flags and d.strict:raise RuntimeError('Inspect flagged cards')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('main',type=Path)
    p.add_argument('clean',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--range',type=int,nargs=2,default=[1,len(takes)])
    p.add_argument('--places',type=Path,default=DATA)
    p.add_argument('--width',type=int,choices=[960,1920],default=1920)
    p.add_argument('--strict',action='store_true')
    check(p.parse_args())
