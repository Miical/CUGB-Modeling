"""Develop an entire shot from the 1080p RGB negatives retained with produce.py --keep.

Two sibling H.264 encodes share the exact same developed RGB frames. Text is put
on after the grade. No resampling in time, interpolation or compressed video
input. When reusing a shot, frame numbers are read from its original receipt.
See docs/REBUILD.md for the air pass, shared library and assembly steps.
"""
import argparse,sys,os,time,json,hashlib,subprocess,shutil,zipfile,contextlib
from pathlib import Path
from dataclasses import asdict
import numpy as np
from PIL import Image
import grade
from grade import takes
from lettering import load,burn,DATA,FACE
from produce import read,write,check,probe,decode,digest,budget
from master import assemble
HERE=Path(__file__).resolve().parent
SIZE=(1920,1080)
PREFIX=['ffmpeg','-nostdin','-hide_banner','-xerror','-loglevel','error']
def source(first,n,d,meta,archived):
    hashes=[meta['frame_hashes'][f'{f:04}.png']for f in range(first,first+n)]
    if not archived or not (d/'linked-to.txt').exists():
        for f,h in enumerate(hashes,first):
            path=d/f'{f:04}.png'
            check(digest(path)==h,'Source hash',path)
            with Image.open(path) as img:
                check(img.size==SIZE and img.mode=='RGB',path)
                yield np.ascontiguousarray(img)
        return
    # Optional disk-saving work archive previously verified by reconstituting
    # every original PNG byte. Only used for an existing production archive.
    base=Path((d/'linked-to.txt').read_text().strip())
    with zipfile.ZipFile(base/'source.zip') as archive:
        index=json.loads(archive.read('index.json'))
    check(digest(base/'pixels.mkv')==index['sha256'] and tuple(index['dimensions'])==SIZE,
          'Lossless RGB archive',base)
    check([r['sha256']for r in index['files']]==hashes,'Archived PNG indices',base)
    args=PREFIX+['-threads','3','-i',str(base/'pixels.mkv'),'-threads','1','-map','0:v:0',
        '-c:v','rawvideo','-pix_fmt','rgb24','-f','rawvideo','-']
    with subprocess.Popen(args,stdout=subprocess.PIPE)as proc:
        try:
            for _ in hashes:
                yield np.frombuffer(proc.stdout.read(1920*1080*3),np.uint8).reshape(1080,1920,3)
            check(not proc.stdout.read(1) and proc.wait()==0,'Archive stream',base)
        finally:
            proc.stdout.close()
def pipe(path,d):
    args=PREFIX+['-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080',
        '-framerate','24','-i','-','-an','-filter_threads','2',
        '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
        '-c:v','libx264','-threads',str(d.threads),'-preset',d.preset,'-crf',str(d.crf),'-g','48',
        '-video_track_timescale','24000',str(path)]
    return subprocess.Popen(args,stdin=subprocess.PIPE)
def link(src,dst):
    if dst.exists():dst.unlink()
    try:os.link(src,dst)
    except OSError:shutil.copyfile(src,dst)
def identity(d,i,meta,rows):
    info=dict(grade=grade.palette[i].title,original=meta['sha256'],source_first=meta['first'],
        source_last=meta['last'],titles=[asdict(n) for n in rows],font=digest(FACE),
        crf=d.crf,preset=d.preset,threads=d.threads,
        tools={k:digest(HERE/k)for k in ['develop.py','lettering.py','grade.py','printlight.cpp','airpass.py','aerial.cpp']},
        library=digest(d.library))
    if i not in grade.OMIT:
        info['air']=digest(d.air/f'{i:03}.json')
        info['rays']=digest(d.air/f'{i:03}-rays.json')
    return info
def shot(d,i,titles):
    name=f'{i:03}'
    t=takes[i-1]
    begin=time.monotonic()
    meta=read(d.raw/(name+'.json'))
    check((meta['width'],meta['height'])==SIZE and meta['frames']==t.length and
          meta['last']-meta['first']+1==t.length,'Negative length',name)
    check(meta['first']==t.start or d.renumber,'Time base',name,t.start,meta['first'])
    rows=[a for a in titles if t.start<=a.last and a.first<=t.end]
    stamp=identity(d,i,meta,rows)
    final=[p/(name+'.mp4')for p in (d.clean,d.directory)]
    tmp=[p.with_suffix('.part.mp4') for p in final]
    records=[p.with_suffix('.json')for p in final]
    if all(p.is_file() for p in records+final):
        receipts=[read(p)for p in records]
        if all(r['inputs']==stamp and r['sha256']==digest(p) and r['first']==t.start and r['last']==t.end
               for r,p in zip(receipts,final)):
            print('Kept',i,flush=True)
            return receipts[1]
        check(d.redo,'Use fresh output directories or --redo',name)
    budget(d.clean,4.35)
    before=hashlib.sha256()
    after=hashlib.sha256()
    stream=source(meta['first'],t.length,d.raw/name,meta,d.lossless)
    black=white=0
    light=[]
    with contextlib.ExitStack()as stack:
        stack.callback(stream.close)
        enc=[stack.enter_context(pipe(path,d)) for path in tmp[:(2 if rows else 1)]]
        for f,rgb in enumerate(stream,t.start):
            before.update(rgb)
            img=grade.expose(rgb,d.air,i,f,d.library)
            after.update(img)
            # Account for every pixel of the two RGB frames before type or
            # chroma subsampling. Absolute RGB spread is bounded even after
            # rounding, since the transform contracts all chroma equally.
            def measure(a):
                import cv2
                r,g,b=cv2.split(a)
                l=.2126*cv2.mean(r)[0]+.7152*cv2.mean(g)[0]+.0722*cv2.mean(b)[0]
                spread=np.maximum(r,np.maximum(g,b))-np.minimum(r,np.minimum(g,b))
                return round(l,6),round(cv2.mean(spread)[0],6),spread
            y0,c0,s0=measure(rgb)
            y1,c1,s1=measure(img)
            overflow=int(np.count_nonzero(s1>s0))
            check(overflow==0,'Increased RGB spread',i,f,overflow)
            light.append([f,y0,y1,c0,c1,overflow])
            enc[0].stdin.write(img)
            sub=img[::8,::8]
            black+=int(np.all(sub<=6,axis=2).sum())
            white+=int(np.all(sub>=249,axis=2).sum())
            if rows:
                if any(a.first<=f<=a.last for a in rows):
                    labelled=burn(Image.fromarray(img),rows,f)
                    enc[1].stdin.write(labelled.tobytes())
                else:enc[1].stdin.write(img)
            if d.stills and (f in (t.start,t.end,(t.start+t.end)//2) or
                             any(f in [a.first+12,a.last-12,(a.first+a.last)//2]for a in rows)):
                pic=burn(Image.fromarray(img),rows,f)
                pic.resize((960,540),getattr(Image,'Resampling',Image).LANCZOS).save(d.stills/f'{f:04}.jpg',quality=95,subsampling=0)
            if (f-t.start+1)%72==0:
                print('At',i,f,'of',t.end,flush=True)
                budget(d.clean,4.18)
        check(f==t.end,'End frame',name)
        for p in enc:p.stdin.close()
        for p in enc:check(p.wait()==0,'Encoder',name)
    if not rows:link(tmp[0],tmp[1])
    verified=[]
    for temp in tmp:
        r=probe(temp,SIZE,t.length)
        decode(temp)
        count=t.length*sub.shape[0]*sub.shape[1]
        r.update(first=t.start,last=t.end,inputs=stamp,source_rgb=before.hexdigest(),
                 graded_rgb=after.hexdigest(),full_decode=True,weather=light,near_black=black/count,
                 near_white=white/count,lettered=bool(verified and rows))
        verified.append(r)
    for a,b in zip(tmp,final):a.replace(b)
    for record,info in zip(records,verified):write(record,info)
    print('OK',i,t.start,t.end,stamp['grade'],len(rows),'s',round(time.monotonic()-begin,2),
          *[r['sha256'][:14]for r in verified],flush=True)
    return verified[1]
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('raw','air','library','clean','directory'):
        p.add_argument(name,type=Path)
    p.add_argument('--only',nargs='+',type=int)
    p.add_argument('--places',type=Path,default=DATA)
    p.add_argument('--threads',type=int,default=8)
    p.add_argument('--preset',default='slow')
    p.add_argument('--crf',type=int,default=13)
    p.add_argument('--stills',type=Path)
    p.add_argument('--lossless',action='store_true',help='Allow a verified lossless archive')
    p.add_argument('--renumber',action='store_true',help='Allow reused shots with a new first frame')
    p.add_argument('--redo',action='store_true')
    p.add_argument('--output',type=Path,help='Mux with --mix when all shots are available')
    p.add_argument('--mix',type=Path)
    d=p.parse_args()
    d.width=SIZE[0]
    check(len({v.resolve() for v in (d.raw,d.directory,d.clean)})==3,'Separate directories required')
    for path in (d.clean,d.directory,d.stills):
        if path:path.mkdir(parents=True,exist_ok=True)
    titles=load(d.places)
    take_numbers=d.only or list(range(1,len(takes)+1))
    results=[shot(d,i,titles)for i in take_numbers]
    if d.output:
        check(d.mix and take_numbers==list(range(take_numbers[0],take_numbers[-1]+1)),'Specify contiguous shots and a PCM mix')
        assemble(d,take_numbers,results)
if __name__=='__main__':main()
