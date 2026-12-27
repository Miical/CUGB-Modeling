"""Produce independently verified location-lettered shots and join without a second video encode.

The corresponding unlettered MP4 and manifest must have passed produce.py.
Render with --keep so the first generation is made directly from RGB. Use a
new directory for each revision. Unaffected shots may be used again in place.
The explicitly requested film range is muxed from a single continuous mix.
"""
from pathlib import Path
from dataclasses import asdict
import argparse,subprocess,sys,os,shutil
from lettering import load,ROOT,DATA,FACE
sys.path.insert(0,str(ROOT/'src'))
from produce import digest,read,write,check,probe,decode,budget
from itinerary import takes
from cugb_meta import mp4_tags
here=Path(__file__).resolve().parent

def needed(path):
    return path.is_file() and path.stat().st_size>0

def prepare(d,j,rows):
    t=takes[j-1]
    path=d.directory
    size=(d.width,d.width*9//16)
    dst=path/f'{j:03}.mp4'
    record=dst.with_suffix('.json')
    clean=d.raw/dst.name
    meta=read(clean.with_suffix('.json'))
    check((meta['first'],meta['last'])==(t.start,t.end) and meta['sha256']==digest(clean),clean)
    check((meta['width'],meta['height'])==size,clean,size)
    names=[asdict(o) for o in rows if t.start<=o.last and t.end>=o.first]
    desc={'clean_sha256':meta['sha256'],'titles':names,'source_digest':digest(clean.with_suffix('.json'))}
    if names:
        desc.update(lettering=digest(here/'lettering.py'),finishing=digest(here/'finish.py'),
            face=digest(FACE),crf=d.crf,preset=d.preset,threads=d.threads)
    if needed(dst) and needed(record):
        old=read(record)
        if old.get('inputs')==desc and old.get('sha256')==digest(dst):
            print('Kept',j,flush=True)
            return old
    budget(path,4.25)
    if names:
        cmd=[sys.executable,'-B',str(here/'finish.py'),'--raw',str(d.raw),'--places',str(d.places),
             '--width',str(d.width),'--mute','--range',str(j),str(j),'--threads',str(d.threads),
             '--crf',str(d.crf),'--preset',d.preset]
        if d.stills:cmd+=['--stills',str(d.stills)]
        subprocess.run(cmd+[str(dst)],check=True)
    else:
        tmp=dst.with_suffix('.tmp')
        if tmp.exists():tmp.unlink()
        try:os.link(clean,tmp)
        except OSError:shutil.copyfile(clean,tmp)
        tmp.replace(dst)
    result=probe(dst,size,t.end+1-t.start)
    decode(dst)
    result.update(first=t.start,last=t.end,inputs=desc,full_decode=True)
    write(record,result)
    print('Ready',j,len(names),result['sha256'][:12],flush=True)
    return result

def assemble(d,indices,items):
    import audio_check
    path=d.directory
    start,end=takes[indices[0]-1].start,takes[indices[-1]-1].end
    dest=d.output;dest.parent.mkdir(exist_ok=True,parents=True)
    tmp=dest.with_suffix('.part.mp4')
    budget(dest.parent,4.25+sum(row['bytes']for row in items)/2**30)
    manifest=path/('list-%03d-%03d.txt'%(indices[0],indices[-1]))
    # concat uses integer microseconds. Round the absolute cut boundaries
    # once, then difference them. Independent truncation loses a 24 kHz
    # tick on long sequences containing many fractional-second shots.
    def us(f):return (f*1000000+12)//24
    lengths=[us(takes[n-1].end+1-start)-us(takes[n-1].start-start) for n in indices]
    manifest.write_text(''.join(f'file {n:03d}.mp4\nduration {u//1000000}.{u%1000000:06}\n'
                                for n,u in zip(indices,lengths)),encoding='ascii')
    cmd=['ffmpeg','-hide_banner','-xerror','-loglevel','error','-nostdin','-y',
        '-f','concat','-safe','1','-i',str(manifest),'-i',str(d.mix),
        '-map','0:v:0','-map','1:a:0','-c:v','copy','-video_track_timescale','24000',
        '-af',f'atrim=start_sample={(start-1)*2000}:end_sample={end*2000},asetpts=PTS-STARTPTS',
        '-c:a','aac','-ar','48000','-ac','2','-b:a','320k','-metadata:s:a:0','language=zxx',
        *mp4_tags(),'-movflags','+faststart+use_metadata_tags',str(tmp)]
    subprocess.run(cmd,check=True)
    info=audio_check.streams(tmp,end-start+1,d.width,[takes[k-1].start-start for k in indices])
    tmp.replace(dest)
    info.update(sha256=digest(dest),mix=digest(d.mix),first=start,last=end,files=[x['sha256']for x in items])
    write(manifest.with_suffix('.json'),info)
    print('Muxed',dest,start,end,info['sha256'],flush=True)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path,help='Verified single-shot outputs with location lettering')
    p.add_argument('--raw',required=True,type=Path,help='produce.py directory of clean shots + PNG sequences')
    p.add_argument('--places',type=Path,default=DATA)
    p.add_argument('--stills',type=Path)
    p.add_argument('--width',type=int,choices=(960,1920),default=1920)
    p.add_argument('--threads',type=int,default=9)
    p.add_argument('--preset',default='slow')
    p.add_argument('--crf',type=int,default=13)
    group=p.add_mutually_exclusive_group()
    group.add_argument('--range',nargs=2,type=int,default=[1,len(takes)])
    group.add_argument('--only',nargs='+',type=int)
    p.add_argument('--output',type=Path,help='Also mux the selected shot range with sound')
    p.add_argument('--mix',type=Path,default=ROOT/'sound/Mix.wav')
    d=p.parse_args()
    check(d.raw.resolve()!=d.directory.resolve(),'Keep clean files separate')
    check(not(d.output and d.only),'A film requires a continuous range')
    if d.output:check(d.output.resolve().parent not in (d.raw.resolve(),d.directory.resolve()) and d.output.suffix=='.mp4','Output must be outside both source folders')
    d.directory.mkdir(exist_ok=True,parents=True)
    numbers=d.only or list(range(d.range[0],d.range[1]+1))
    check(numbers and min(numbers)>0 and max(numbers)<=len(takes) and len(numbers)==len(set(numbers)),'Bad shot selection')
    rows=load(d.places)
    results=[prepare(d,i,rows)for i in numbers]
    if d.output:assemble(d,numbers,results)
if __name__=='__main__':main()
