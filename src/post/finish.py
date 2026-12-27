"""Location-lettered film with sample-accurate original audio.

--raw consumes the per-shot RGB renders (mastering). --clean allows revising a
caption or the mix from the distributed clean film. Both count from frame one.
Use --range A B to make a review copy of consecutive shots without retiming.
"""
import argparse,json,subprocess,sys,os,hashlib,csv
from pathlib import Path
from PIL import Image
from lettering import burn,load,ROOT,DATA
sys.path.insert(0,str(ROOT/'src'))
from itinerary import takes

def read_decoded(path,w,h,first,last):
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-xerror','-nostdin',
         '-threads','5','-ss',f'{(first-1)/24:.9f}','-i',str(path),
         '-frames:v',str(last-first+1),'-vf','scale=in_range=tv:in_color_matrix=bt709:out_range=full:flags=accurate_rnd+full_chroma_int',
         '-an','-f','rawvideo','-pix_fmt','rgb24','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as src:
        for f in range(first,last+1):
            data=src.stdout.read(w*h*3)
            if len(data)!=w*h*3:raise IOError(f'Truncated input at {f}')
            yield f,Image.frombytes('RGB',(w,h),data)
        if src.wait():raise RuntimeError(path)

def read_raw(path,w,h,selected):
    for j in selected:
        p=path/f'{j:03}'
        t=takes[j-1]
        record=json.loads(p.with_suffix('.json').read_text())
        assert (record['first'],record['last'])==(t.start,t.end)
        for f in range(t.start,t.end+1):
            file=p/f'{f:04}.png'
            if hashlib.sha256(file.read_bytes()).hexdigest()!=record['frame_hashes'][file.name]:
                raise IOError('Input has changed: '+str(file))
            with Image.open(file)as img:
                assert img.size==(w,h) and img.mode=='RGB',file
                img.load()
                yield f,img

def proc():
    p=argparse.ArgumentParser()
    source=p.add_mutually_exclusive_group(required=True)
    source.add_argument('--raw',type=Path)
    source.add_argument('--clean',type=Path)
    p.add_argument('--mix',type=Path,default=ROOT/'sound/Mix.wav')
    p.add_argument('--places',type=Path,default=DATA)
    p.add_argument('--range',type=int,nargs=2,default=[1,len(takes)])
    p.add_argument('--width',type=int,choices=(960,1920),default=1920)
    p.add_argument('--preset',default='slow')
    p.add_argument('--crf',type=int,default=13)
    p.add_argument('--mute',action='store_true')
    p.add_argument('--stills',type=Path,help='save captioned RGB stills for visual checking')
    p.add_argument('--threads',type=int,default=12)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    a,b=args.range
    assert 1<=a<=b<=len(takes)
    first,last=takes[a-1].start,takes[b-1].end
    w=args.width;h=w*9//16
    selected=range(a,b+1)
    keys=','.join(f'{(takes[j-1].start-first)/24:.9f}'for j in selected)
    dest=args.output;dest.parent.mkdir(exist_ok=True,parents=True)
    for name in (args.raw,args.clean,args.mix,args.places):
        if name and name.resolve()==dest.resolve():raise ValueError('Source = output')
    tmp=dest.with_suffix('.part.mp4')
    rows=load(args.places)
    frames=read_raw(args.raw,w,h,selected)if args.raw else read_decoded(args.clean,w,h,first,last)
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-xerror','-nostdin','-y','-f','rawvideo',
         '-pixel_format','rgb24','-video_size',f'{w}x{h}','-framerate','24','-i','pipe:0']
    if args.mute:cmd+=['-map','0:v:0','-an']
    else:
        # Trim at exact PCM sample indices. AAC priming uses the normal MP4 edit list.
        cmd+=['-i',str(args.mix),'-map','0:v:0','-map','1:a:0',
              '-af',f'atrim=start_sample={(first-1)*2000}:end_sample={last*2000},asetpts=PTS-STARTPTS',
              '-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-metadata:s:a:0','language=zxx']
    cmd+=['-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p',
          '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
          '-c:v','libx264','-threads',str(args.threads),'-preset',args.preset,'-crf',str(args.crf),
          '-g','48','-video_track_timescale','24000','-force_key_frames',keys,
          '-metadata','title=去往山河的路 | 中国地质大学（北京）学院路校区',
          '-movflags','+faststart',str(tmp)]
    chosen=set()
    if args.stills:
        args.stills.mkdir(exist_ok=True,parents=True)
        for n in rows:
            for j in selected:
                t=takes[j-1];lo=max(t.start,n.first);hi=min(t.end,n.last)
                if hi-lo>=9:
                    chosen.update([min(lo+10,(lo+hi)//2),(lo+hi)//2,max(hi-10,(lo+hi)//2)])
    with subprocess.Popen(cmd,stdin=subprocess.PIPE)as sink:
        for i,(f,im)in enumerate(frames,first):
            if f!=i:raise ValueError((i,f))
            img=burn(im,rows,f)
            if i in chosen:img.save(args.stills/f'{f:04}.jpg',quality=95,subsampling=0)
            sink.stdin.write(img.tobytes())
            if (i+1-first)%120==0 or i==last:print('FINISH',i,last,flush=True)
        sink.stdin.close()
        if sink.wait() or f!=last:raise RuntimeError('incomplete render')
    count=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-of','csv=p=0','-show_entries','stream=nb_frames',str(tmp)])
    if int(count)!=last-first+1:raise ValueError(count)
    tmp.replace(dest)
    print(dest,dest.stat().st_size,first,last,flush=True)
if __name__=='__main__':proc()
