"""Reopen an editable Blender tour and render one restartable clip per shot.

Run with a normal Python 3.10+ interpreter outside Blender. Uses the standard
library, blender, ffmpeg and ffprobe. See README.md for the release command.
Each process loads one GPU and a private, read-only copy of the scene in RAM.
"""
import argparse
import concurrent.futures as futures
import hashlib
import json
import os
import queue
import shutil
import struct
import subprocess
import sys
import threading
import time
import zlib
from datetime import datetime
from fractions import Fraction
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
from cugb_meta import mp4_tags
RENDERER=ROOT/'src/render.py'
FPS=24
LOCK=threading.Lock()
GIB=1024**3


def note(*values):
    with LOCK:
        print(datetime.now().astimezone().isoformat(timespec='seconds'),*values,flush=True)


def check(ok,*why):
    if not ok:
        raise RuntimeError(' '.join(map(str,why)))


def digest(file):
    h=hashlib.sha256()
    with file.open('rb') as src:
        for data in iter(lambda:src.read(2**20),b''):
            h.update(data)
    return h.hexdigest()


def write(file,report):
    temp=file.with_name('.'+file.name+'.part')
    temp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    temp.replace(file)


def read(file):
    return json.loads(file.read_text(encoding='utf8'))


def itinerary(table):
    shots=[]
    for i,row in enumerate(table.read_text(encoding='utf8').splitlines()[1:],1):
        span,number,*fields=row.split('\t')
        start,end=map(int,span.split('–'))
        check(int(number)==i and start==(shots[-1][2]+1 if shots else 1)
              and end>=start,'Bad shot or gap',row)
        shots.append((i,start,end))
    check(shots,'Empty table')
    return shots


def good_png(file,size):
    """Validate signature, dimensions, bit depth and all chunk CRCs."""
    if not file.is_file():
        return False
    with file.open('rb') as src:
        if src.read(8)!=b'\x89PNG\r\n\x1a\n':
            return False
        image=False
        first=True
        while True:
            head=src.read(8)
            if len(head)!=8:
                return False
            n,kind=struct.unpack('>I4s',head)
            if n>64*2**20:
                return False
            payload=src.read(n)
            check_sum=src.read(4)
            if len(payload)!=n or len(check_sum)!=4:
                return False
            crc=zlib.crc32(payload,zlib.crc32(kind))
            if int.from_bytes(check_sum,'big')!=crc:
                return False
            if first:
                if kind!=b'IHDR' or n!=13 or struct.unpack('>IIBB',payload[:10])!=(*size,8,2):
                    return False
                first=False
            if kind==b'IDAT' and n>0:
                image=True
            if kind==b'IEND':
                return n==0 and image and not src.read(1)


def probe(file,size,count,keys=()):
    expected=dict(codec_name='h264',pix_fmt='yuv420p',width=size[0],height=size[1],
                  avg_frame_rate='24/1',r_frame_rate='24/1',color_range='tv',color_space='bt709',
                  color_transfer='bt709',color_primaries='bt709',nb_read_frames=str(count))
    # count_frames makes ffprobe walk the decoder. Inspect presentation
    # and decoding timestamps separately so reordered B-frames are valid.
    result=json.loads(subprocess.check_output([
        'ffprobe','-v','error','-count_frames','-show_streams','-show_packets',
        '-show_entries','stream='+','.join(expected)+',time_base,duration_ts,start_pts,codec_type:packet=pts,dts,duration,flags',
        '-of','json',str(file)]))
    check(len(result['streams'])==1,file,'Expected a single silent video stream')
    v=result['streams'][0]
    for k,value in expected.items():
        check(v.get(k)==value,file,k,v.get(k),'expected',value)
    tick=Fraction(v['time_base'])
    packets=result['packets']
    check(v['codec_type']=='video' and v['start_pts']==0 and v['duration_ts']*tick==Fraction(count,FPS),
          file,'Duration or start time')
    check(len(packets)==count,file,'Packet count',len(packets))
    ordered=sorted(packets,key=lambda packet:packet['pts'])
    for i,(shown,decoded) in enumerate(zip(ordered,packets)):
        check(shown['pts']*tick*FPS==i and shown['duration']*tick*FPS==1,file,'Timing',i+1,shown)
        if i:
            check((decoded['dts']-packets[i-1]['dts'])*tick*FPS==1,file,'DTS gap',i+1)
    for f in [1,*keys]:
        check('K' in ordered[f-1]['flags'],file,'Expected keyframe',f)
    return {**{k:v[k] for k in ['codec_name','width','height','pix_fmt','avg_frame_rate',
                                'color_space','color_range','color_transfer','color_primaries','time_base']},
            'streams':1,'frames':count,'seconds':count/FPS,'constant_pts':True,
            'keyframes':sum('K' in frame['flags'] for frame in ordered),
            'bytes':file.stat().st_size,'sha256':digest(file)}


def decode(file):
    subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror',
                    '-err_detect','explode','-threads','8','-i',str(file),
                    '-map','0:v:0','-f','null','-'],check=True)


def budget(path,gib):
    check(shutil.disk_usage(path).free>=gib*GIB,'Free space below reserve',gib,'GiB',path)


def render_frames(opts,i,start,end,gpu,size,threads):
    path=opts.dest
    directory=path/f'{i:03d}'
    directory.mkdir(exist_ok=True)
    frames={f:directory/f'{f:04d}.png' for f in range(start,end+1)}
    todo=[str(f) for f,png in frames.items() if not good_png(png,size)]
    note(gpu,f'shot {i:02d}',start,end,len(todo),'frames to render')
    if todo:
        # Allow for uncompressed RGB and a generous encoding buffer, even
        # with one shot in flight on every card.
        budget(path,opts.reserve+max(2,len(opts.cards)*len(todo)*size[0]*size[1]*4/GIB))
        args=['blender','-b','--factory-startup','--disable-autoexec','-t',str(threads),str(opts.blend),
              '--python-exit-code','1','-P',str(RENDERER),'--',str(directory),str(opts.samples),str(opts.scale),
              *todo,'--device',opts.device]
        if not opts.live_lights:
            args+=['--hold']
        if opts.batch:
            args+=['--batch']
        if opts.adaptive:
            args+=['--adaptive',str(opts.adaptive)]
        env=dict(os.environ,CUDA_VISIBLE_DEVICES=gpu if opts.device!='CPU' else '',
                 OPENBLAS_NUM_THREADS='1',MALLOC_CONF='thp:never,metadata_thp:disabled')
        t0=time.monotonic()
        with (path/f'{i:03d}.log').open('a',encoding='utf8') as log:
            with subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                  text=True,encoding='utf8',errors='replace',env=env) as proc:
                done=0
                try:
                    for line in proc.stdout:
                        # Keep the Blender and render messages, drop per-object chatter.
                        if not line.startswith('Fra:') and line.strip():
                            log.write(line)
                        if line.startswith('TOUR DONE '):
                            log.flush()
                            done+=1
                            if done==1 or done%12==0 or done==len(todo):
                                budget(path,opts.reserve+1)
                                note(gpu,i,'frame',line.split()[2],f'{done}/{len(todo)}',
                                     round((time.monotonic()-t0)/done,2),'s/f')
                    check(proc.wait()==0,'Blender failed, see',log.name)
                except BaseException:
                    if proc.poll() is None:
                        proc.terminate()
                    raise
    for png in frames.values():
        check(good_png(png,size),'Bad frame',png)
    return frames


def encode(opts,size,i,first,last,frames,threads):
    directory=opts.dest
    dst=directory/f'{i:03d}.mp4'
    temp=dst.with_suffix('.part.mp4')
    count=last-first+1
    args=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror','-y',
          '-threads','3','-framerate',str(FPS),'-start_number',str(first),
          '-i',str(directory/f'{i:03d}'/'%04d.png'),'-frames:v',str(count),'-an',
          '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p',
          '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
          '-c:v','libx264','-threads',str(min(9,threads)),'-preset',opts.preset,
          '-crf',str(opts.crf),'-g','48','-video_track_timescale','24000',str(temp)]
    subprocess.run(args,check=True)
    report=probe(temp,size,count)
    report.update(first=first,last=last,frame_hashes={p.name:digest(p) for p in frames.values()})
    temp.replace(dst)
    write(directory/f'{i:03d}.json',report)
    return report


def one(opts,shot,gpu,size,threads):
    i,first,last=shot
    clip=opts.dest/f'{i:03d}.mp4'
    record=opts.dest/f'{i:03d}.json'
    if clip.is_file() and record.is_file():
        try:
            report=read(record)
            if digest(clip)==report['sha256'] and (first,last)==(report['first'],report['last']):
                probe(clip,size,last-first+1)
                note(gpu,i,'verified existing clip')
                return
        except (OSError,ValueError,RuntimeError,KeyError,subprocess.SubprocessError) as err:
            note(gpu,i,'clip requires repair',str(err)[:256])
    for attempt in range(opts.retries+1):
        t=time.monotonic()
        try:
            frames=render_frames(opts,i,first,last,gpu,size,threads)
            report=encode(opts,size,i,first,last,frames,threads)
            if not opts.keep:
                for png in frames.values():
                    png.unlink()
            note(gpu,i,'encoded',report['bytes'],'bytes',round(time.monotonic()-t,2),'seconds')
            return
        except (OSError,RuntimeError,subprocess.SubprocessError) as err:
            note(gpu,i,'attempt',attempt+1,str(err)[:260])
            if attempt==opts.retries:
                raise


def make(opts,shots,size):
    pending=queue.Queue()
    # A shared queue lets machines with different card speeds finish together.
    for shot in (shots if opts.in_order else sorted(shots,key=lambda x:x[1]-x[2])):
        pending.put(shot)
    threads=opts.threads or max(2,min(12,(os.cpu_count() or 8)//len(opts.cards)))
    def worker(card):
        while True:
            try:
                shot=pending.get_nowait()
            except queue.Empty:
                break
            one(opts,shot,card,size,threads)
    with futures.ThreadPoolExecutor(len(opts.cards)) as pool:
        list(pool.map(worker,opts.cards))


def assemble(opts,shots,size):
    path=opts.dest
    temp=path/'CUGB-Tour.part.mp4'
    name=path/'CUGB-Tour.mp4'
    manifest=path/'concat.txt'
    budget(path,opts.reserve+1)
    # FFmpeg concat adds integer microseconds. Difference rounded absolute
    # boundaries, so fractional frames never accumulate a drift over 90 cuts.
    def us(f):return (f*1000000+FPS//2)//FPS
    lengths=[us(b)-us(a-1) for n,a,b in shots]
    manifest.write_text(''.join(f'file {n:03d}.mp4\nduration {u//1000000}.{u%1000000:06}\n'
                                for (n,a,b),u in zip(shots,lengths)),encoding='ascii')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-y','-f','concat','-safe','1',
                    '-i',str(manifest),'-map','0:v:0','-an','-c:v','copy','-video_track_timescale','24000',
                    *mp4_tags(clean=True),'-movflags','+faststart+use_metadata_tags',str(temp)],check=True)
    report=probe(temp,size,shots[-1][-1],[a for _,a,_ in shots])
    decode(temp)
    report.update(full_decode=True,shot_count=len(shots),shot_in_points=[a for _,a,_ in shots])
    temp.replace(name)
    write(path/'video.json',report)
    note('PASS',report['frames'],name,report['bytes'])


def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path,help='New or matching restart directory')
    p.add_argument('--blend',type=Path,default=ROOT/'CUGB-Campus.blend')
    p.add_argument('--table',type=Path,default=ROOT/'docs/shots.tsv')
    p.add_argument('--gpus',default='0,1,2,3')
    p.add_argument('--threads',type=int,default=0)
    p.add_argument('--device',choices=['CPU','CUDA','OPTIX'],default='OPTIX')
    p.add_argument('--samples',type=int,default=240)
    p.add_argument('--scale',type=int,choices=[25,40,50,60,75,100],default=100)
    p.add_argument('--crf',type=int,default=14)
    p.add_argument('--preset',default='slow')
    p.add_argument('--in-order',action='store_true',help='Queue shots in editorial order, e.g. for dailies')
    p.add_argument('--batch',action='store_true',help='Reuse an animation render context inside a single shot')
    p.add_argument('--adaptive',type=float,default=0.,help='Noise threshold (zero gives a fixed sample count)')
    p.add_argument('--workers',type=int,choices=(1,2),default=1,help='Use two workers only with sufficient VRAM and RAM')
    p.add_argument('--only',type=int,nargs='+',help='Render individual shots without joining')
    p.add_argument('--live-lights',action='store_true',help='Leave even constant light keys active')
    p.add_argument('--retries',type=int,default=1)
    p.add_argument('--reserve',type=float,default=6.,help='Keep at least this many GiB free')
    p.add_argument('--keep',action='store_true',help='Retain the verified PNG files as well as the clips')
    opts=p.parse_args()
    opts.dest=opts.dest.resolve()
    opts.blend=opts.blend.resolve()
    opts.cards=['CPU'] if opts.device=='CPU' else [k.strip() for k in opts.gpus.split(',')]
    check(opts.samples>0 and opts.reserve>=4 and opts.retries>=0 and opts.threads>=0 and 0<=opts.adaptive<1,'Bad settings')
    check(opts.cards and all(opts.cards) and len(set(opts.cards))==len(opts.cards),'Select distinct cards')
    opts.cards*=opts.workers
    shots=itinerary(opts.table)
    path=opts.dest
    path.mkdir(parents=True,exist_ok=True)
    size=(1920*opts.scale//100,1080*opts.scale//100)
    stamp=path/'version.json'
    config=dict(blend=digest(opts.blend),table=digest(opts.table),renderer=digest(RENDERER),
                producer=digest(Path(__file__)),samples=opts.samples,scale=opts.scale,crf=opts.crf,
                preset=opts.preset,device=opts.device,hold=not opts.live_lights,
                batch=opts.batch,adaptive=opts.adaptive)
    if stamp.exists():
        check(read(stamp)==config,'Inputs changed. Use a fresh destination.',path)
    else:
        check(not any(path.iterdir()),'Use a new directory for this render',path)
        write(stamp,config)
    note('TOUR',size,config,len(shots))
    if opts.only:
        check(set(opts.only)<=set(range(1,len(shots)+1)),'Invalid shot number')
        shots=[s for s in shots if s[0] in opts.only]
    make(opts,shots,size)
    if not opts.only:
        assemble(opts,shots,size)


if __name__=='__main__':
    run()
