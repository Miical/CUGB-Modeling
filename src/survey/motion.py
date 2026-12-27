"""Inspect decoded consecutive pictures within each take. This standalone test
uses NumPy and headless OpenCV, and needs the system ffmpeg binary on PATH.
Every pair contributes to the report. Flow residuals are for finding candidate
frames to review; occlusion, disocclusion and parallax also produce residuals.
No optical flow or retiming is applied to the film.
"""
from pathlib import Path
import argparse,csv,json,subprocess,sys,hashlib
import numpy as np
import cv2
cv2.setNumThreads(2)
W,H=960,540
w,h=W//2,H//2
Y,X=np.indices((H,W),np.float32)
def decoder(path):
    # Same range and colour matrix as the encoder. Analyse both editions
    # at a common 960x540. Reading the file also checks for decoding errors.
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-err_detect','explode',
         '-threads','3','-i',str(path),'-map','0:v:0','-filter_threads','2',
         '-vf','scale=960:540:flags=lanczos+accurate_rnd:in_range=tv:out_range=full:in_color_matrix=bt709',
         '-pix_fmt','bgr24','-vsync','0','-f','rawvideo','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as p:
        while True:
            buf=p.stdout.read(W*H*3)
            if not buf:break
            yield np.frombuffer(buf,np.uint8).reshape((H,W,3))
        if p.wait():raise ValueError(f'Decode failed for {path}')

def luma(bgr):
    # BGR to 709 luma
    return cv2.transform(bgr,np.float32([[.0722,.7152,.2126]]))

def pair(old,now,sm,small):
    d=cv2.calcOpticalFlowFarneback(sm,small,None,.5,4,17,3,5,1.23,0)
    motion=cv2.resize(d,(W,H),interpolation=cv2.INTER_LINEAR)*2
    match=cv2.remap(now,X+motion[:,:,0],Y+motion[:,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT101)
    delta=cv2.absdiff(old,now)
    res=cv2.absdiff(old,match)
    calm=cv2.morphologyEx(old,cv2.MORPH_GRADIENT,np.ones((5,5),np.uint8))<12
    # Ignore extreme edge strips where the previous picture has no match.
    calm[:5]=calm[-5:]=False
    calm[:,:5]=calm[:,-5:]=False
    quiet=res[calm]
    # strongest interior 24 x 24 block, in diagnostic coordinates
    val=cv2.boxFilter(res,cv2.CV_32F,(24,24))
    _,peak,_,(x,y)=cv2.minMaxLoc(val[23:H-23,23:W-23])
    speed=cv2.magnitude(d[:,:,0],d[:,:,1])
    return [cv2.mean(delta)[0],cv2.mean(res)[0],np.mean(quiet) if quiet.size else 0,
            np.mean(res>22),np.median(speed)*4,np.percentile(speed,95)*4,
            peak,x+23,y+23,cv2.countNonZero(delta)/(H*W)]

fields='frame mean_y white black mae warp_mae flat_mae gt22 median_px p95_px peak x y changed'.split()
def tile(pic,k,width):
    im=cv2.resize(pic,(width,round(width*pic.shape[0]/pic.shape[1])),interpolation=cv2.INTER_AREA)
    for color,t in [((0,0,0),3),((255,255,255),1)]:
        cv2.putText(im,str(k),(4,14),cv2.FONT_HERSHEY_SIMPLEX,.407,color,t,cv2.LINE_AA)
    return im
def save(path,im):
    if not cv2.imwrite(str(path),im,[cv2.IMWRITE_JPEG_QUALITY,95]):raise OSError(path)

def inspect(path,first,last,out,code=''):
    out.mkdir(exist_ok=True,parents=True)
    stem=path.stem if not code else code
    cache=out/(stem+'.json')
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    rows=[];views=[];regions=[];prev=None
    n=last-first+1
    shots=np.round(np.linspace(first,last,12)).astype(int)
    for k,frame in enumerate(decoder(path),first):
        if k>last:raise ValueError('Excess frames')
        now=luma(frame)
        small=cv2.resize(now,(w,h),interpolation=cv2.INTER_AREA)
        rows.append([k,cv2.mean(now)[0],np.mean(now>=250),np.mean(now<=4)]+(
            pair(old,now,sm,small) if prev is not None else [0]*10))
        for _ in range(np.count_nonzero(shots==k)):views.append(tile(frame,k,320))
        if prev is not None:
            peak,x,y=rows[-1][-4:-1]
            if len(regions)<12 or peak>regions[-1][0]:
                u=max(0,min(x-76,W-152));v=max(0,min(y-60,H-120))
                strip=np.concatenate([pic[v:v+120,u:u+152] for pic in (prev,frame)],axis=1).copy()
                regions.append((peak,k,x,y,strip))
                regions.sort(key=lambda z:-z[0]);del regions[12:]
        old=now;sm=small;prev=frame
    if len(rows)!=n or n<2:raise ValueError((stem,len(rows),n))
    a=np.asarray(rows,np.float64)
    save(out/(stem+'.jpg'),np.vstack([np.hstack(views[i:i+3]) for i in range(0,12,3)]))
    strips=[];picked=[]
    for peak,k,x,y,strip in regions:
        if any(abs(k-kk)<4 for kk in picked):continue
        picked.append(k)
        strips.append(tile(strip,k,320)[:135])
        if len(strips)==4:break
    save(out/(stem+'-peaks.jpg'),np.vstack(strips))
    np.savetxt(str(out/(stem+'.csv')),a,fmt=['%d']+['%.7f']*(a.shape[1]-1),delimiter=',',header=','.join(fields),comments='')
    ds=np.abs(np.diff(a[:,1]))
    def describe(col):
        z=a[1:,fields.index(col)]
        return [round(float(x),6) for x in [z.min(),z.mean(),np.percentile(z,95),z.max()]]+[int(first+z.argmax()+1)]
    report=dict(sha256=digest,first=first,last=last,frames=n,mean_y=round(a[:,1].mean(),3),
                max_abs_dy=round(float(ds.max()),4),max_dy_frame=int(first+ds.argmax()+1),
                duplicate_pairs=[int(k) for k in a[1:,0][a[1:,-1]==0]],attention_frames=picked,
                columns='min, mean, p95, max, frame_at_max',
                measures={col:describe(col) for col in fields if col not in ('x','y','frame')})
    tmp=cache.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    tmp.replace(cache)
    print(stem,first,last,'Y',report['mean_y'],'max_dY',report['max_abs_dy'],'raw/comp/flat',
          *(report['measures'][c][1] for c in ['mae','warp_mae','flat_mae']),'peaks',picked,'duplicate',report['duplicate_pairs'],flush=True)
    return report

def compare(movie,folder,table):
    # Compare decoded full-resolution YUV exactly, including every cut.
    def hashes(f):
        s=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-err_detect','explode',
            '-threads','4','-i',str(f),'-an','-f','framehash','-hash','sha256','-'],text=True)
        return [k.split(',')[-1].strip() for k in s.splitlines() if k and k[0]!='#']
    total=hashes(movie);done=0
    for i,first,last in table:
        clip=folder/f'{i:03d}.mp4'
        frames=hashes(clip)
        if len(frames)!=last-first+1 or total[first-1:last]!=frames or first!=done+1:
            raise ValueError(f'{movie} differs from {clip}')
        done=last
    if len(total)!=done:raise ValueError('Unexpected duration')
    print('Decoded studio-range YUV 4:2:0 equality at all',done,'frames in',len(table),'shots, aggregate',
          hashlib.sha256(''.join(total).encode('ascii')).hexdigest(),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--table',type=Path,default=Path(__file__).resolve().parents[2]/'docs/shots.tsv')
    p.add_argument('--only',nargs='+',type=int)
    p.add_argument('--compare',action='store_true')
    args=p.parse_args()
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from produce import itinerary
    table=itinerary(args.table)
    for i,first,last in table:
        if args.only and i not in args.only:continue
        r=inspect(args.directory/f'{i:03d}.mp4',first,last,args.out)
        if r['duplicate_pairs']:raise ValueError(r)
    if args.compare:compare(args.directory/'CUGB-Tour.mp4',args.directory,table)
if __name__=='__main__':main()
