"""Find one-frame luminance outliers in a decoded 1080p movie or its individual clips.

Work on the native TV-range Y plane, within shots only. A sample is compared
with the entire brightness range within +/-10 pixels in BOTH neighbours taken
together. The peak is a 12 x 12 patch mean, excluding no edge of the image.
This is a detector for review, not a quality grade. Real moving highlights,
fast features and occlusions can give high responses. A changed colour of the
same brightness, or several bad frames in a row, can be missed.
"""
from pathlib import Path
import argparse,csv,subprocess,sys
import cv2,numpy as np
cv2.setNumThreads(2)
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from produce import itinerary
W,H=1920,1080
SIZE=12
BOX=np.ones((21,21),np.uint8)

def measure(a,b,c):
    upper=cv2.dilate(cv2.max(a,c),BOX)
    lower=cv2.erode(cv2.min(a,c),BOX)
    # Saturating arithmetic. Only one difference can be positive.
    light=cv2.subtract(b,upper)
    dark=cv2.subtract(lower,b)
    outside=cv2.add(light,dark)
    patches=cv2.boxFilter(outside,cv2.CV_32F,(SIZE,SIZE),anchor=(0,0),
        normalize=False,borderType=cv2.BORDER_CONSTANT)
    _,value,_,(x,y)=cv2.minMaxLoc(patches[:H-SIZE+1,:W-SIZE+1])
    count=int(cv2.countNonZero(cv2.threshold(outside,18,255,cv2.THRESH_BINARY)[1]))
    total=cv2.sumElems(outside)[0]
    bright=cv2.sumElems(light[y:y+SIZE,x:x+SIZE])[0]
    return [round(total/(W*H),6),count,round(value/(SIZE*SIZE),4),
        x+SIZE//2,y+SIZE//2,'+'if bright*2>value else '-'if value else '0']

def test():
    a=np.full((H,W),104,np.uint8)
    assert measure(a,a,a)[2]==0
    for y,x,lum in [(0,0,15),(H-SIZE,W-SIZE,224),(600,500,140)]:
        b=a.copy()
        b[y:y+SIZE,x:x+SIZE]=lum
        out=measure(a,b,a)
        assert out[1:5]==[144,abs(lum-104),x+6,y+6],out
        assert out[5]==('+'if lum>104 else '-')
    # A moving bright feature, moving 8 px per frame.
    assert not measure(np.roll(b,8,1),b,np.roll(b,-8,1))[2]
    print('OK native Y patch and boundary controls')

def stream(movie):
    probe=['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'stream=width,height,pix_fmt','-of','csv=p=0',str(movie)]
    if subprocess.check_output(probe,text=True).strip()!='1920,1080,yuv420p':
        raise ValueError(str(movie))
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-err_detect','explode','-threads','3',
        '-i',str(movie),'-map','0:v:0','-filter_threads','1','-vf','extractplanes=y',
        '-pix_fmt','gray','-vsync','0','-f','rawvideo','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE)as process:
        while True:
            buf=process.stdout.read(W*H)
            if not buf:break
            if len(buf)!=W*H:raise RuntimeError('partial frame')
            yield np.frombuffer(buf,np.uint8).reshape(H,W)
        if process.wait():raise RuntimeError(str(movie))

def scan(source,table,out,interval):
    clips=source.is_dir()
    order=itinerary(table)
    out.parent.mkdir(exist_ok=True,parents=True)
    if not clips:
        it=iter(stream(source))
        if interval is not None:raise ValueError('Range applies to a directory of clips')
    with out.open('w',encoding='utf8',newline='')as fp:
        writer=csv.writer(fp,delimiter='\t',lineterminator='\n')
        writer.writerow('shot frame mean_outside px_gt18 patch12 x y sign'.split())
        n=0
        for k,l,r in order:
            if interval and not interval[0]<=k<=interval[1]:continue
            if clips:it=iter(stream(source/f'{k:03}.mp4'))
            a,b=next(it),next(it)
            rows=[]
            for f in range(l+1,r):
                c=next(it)
                row=[k,f]+measure(a,b,c)
                rows.append(row)
                a,b=b,c
            if clips and next(it,None)is not None:raise ValueError(k)
            writer.writerows(rows)
            fp.flush()
            n+=len(rows)
            print(k,len(rows),'peak',max(rows,key=lambda rec:rec[4])[1:],'max area',
                max(rows,key=lambda rec:rec[3])[1:4],flush=True)
        if not clips and next(it,None)is not None:raise ValueError('length')
        if n==0:raise ValueError('no frames')
        print('Centres',n)

if __name__=='__main__':
    if sys.argv[1:]==['--test']:
        test()
    else:
        p=argparse.ArgumentParser(description=__doc__)
        p.add_argument('source',type=Path)
        p.add_argument('report',type=Path)
        p.add_argument('--table',type=Path,default=Path(__file__).resolve().parents[2]/'docs/shots.tsv')
        p.add_argument('--range',dest='interval',nargs=2,type=int)
        args=p.parse_args()
        scan(args.source,args.table,args.report,args.interval)
