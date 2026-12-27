
"""Verify and assemble the reviewed, weather-treated shots without video re-encoding.

Use separate clean and lettered shot directories written by develop.py.
A range writes just the sound preview. A complete run emits both full masters.
Output files must be new. Receipts from the two assembled streams are written
next to the respective shots. Original RGB is not needed at the join stage.
"""
from pathlib import Path
from dataclasses import asdict
import argparse,os,shutil
from lettering import ROOT,load,DATA,FACE
from master import assemble,takes
from produce import check,digest,read,budget,itinerary,assemble as picture

def finish_file(path,receipt):
    """Release unused extents beyond EOF on fast-start muxes (e.g. on XFS)."""
    mark=read(receipt)
    check(not path.is_symlink() and path.is_file(),'Invalid new output',path)
    with path.open('r+b') as fp:
        os.fsync(fp.fileno())
        stat=os.fstat(fp.fileno())
        check(stat.st_size>0 and stat.st_size==int(mark.get('bytes',stat.st_size)),'Changed output size',path)
        if getattr(stat,'st_blocks',0)*512>stat.st_size+2**20:
            # Request the existing EOF on the open file. No picture, sound
            # or container byte is outside it. Verify the complete hash.
            fp.truncate(stat.st_size)
            os.fsync(fp.fileno())
    check(digest(path)==mark['sha256'],'Output digest',path)

def verify(opt,numbers):
    rows=load(opt.places)
    tools={k:digest(Path(__file__).with_name(k)) for k in
          ('develop.py','lettering.py','grade.py','printlight.cpp','airpass.py','aerial.cpp')}
    font=digest(FACE)
    approved=[]
    size=0
    for i in numbers:
        t=takes[i-1]
        wanted=[asdict(row)for row in rows if t.start<=row.last and row.first<=t.end]
        name=f'{i:03}.mp4'
        pair=[]
        for folder,has_type in ((opt.clean,False),(opt.directory,bool(wanted))):
            path=folder/name
            r=read(path.with_suffix('.json'))
            check(r['sha256']==digest(path) and r['bytes']==path.stat().st_size,'Clip has changed',path)
            check(r['full_decode'] and r['constant_pts'] and r['lettered']==has_type,'Clip status',path)
            check([r['first'],r['last'],r['frames']]==[t.start,t.end,t.length],'Time range',path)
            check((r['width'],r['height'],r['pix_fmt'],r['avg_frame_rate'])==(1920,1080,'yuv420p','24/1'),'Format',path)
            pair.append(r)
        clean,captioned=pair
        for k in ('source_rgb','graded_rgb','weather','inputs'):
            check(clean[k]==captioned[k],'Source mismatch',i,k)
        meta=clean['inputs']
        check(meta['titles']==wanted and meta['font']==font,'Lettering',name)
        check(meta['tools']==tools,'Processor has changed. Check the shots and develop them again.',name)
        check(wanted or clean['sha256']==captioned['sha256'],'Unlettered copy mismatch',name)
        size+=clean['bytes']
        approved.append(captioned)
    return size,approved

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('clean',type=Path,help='Clean SHOTS from develop.py')
    p.add_argument('directory',type=Path,help='Location-lettered SHOTS from develop.py')
    p.add_argument('out',type=Path,help='Destination folder for new movies')
    p.add_argument('--mix',type=Path,default=ROOT/'sound/Mix.wav')
    p.add_argument('--places',type=Path,default=DATA)
    p.add_argument('--range',type=int,nargs=2,metavar=('FIRST','LAST'),help='Contiguous range by shot number')
    p.add_argument('--check',action='store_true',help='Verify the source clips without muxing')
    d=p.parse_args()
    d.width=1920
    a,b=d.range or (1,len(takes))
    check(1<=a<=b<=len(takes),'Bad range',a,b)
    check(len({k.resolve()for k in (d.clean,d.directory,d.out)})==3,'Three separate directories required')
    table=itinerary(ROOT/'docs/shots.tsv')
    check(table==[(i,t.start,t.end)for i,t in enumerate(takes,1)],'Shot table does not agree with itinerary')
    ids=list(range(a,b+1))
    size,items=verify(d,ids)
    print('Verified',len(ids),'shot pairs,',sum(i['frames']for i in items),'frames',flush=True)
    if d.check:return
    d.out.mkdir(exist_ok=True,parents=True)
    d.output=d.out/(f'Shots-{a:03}-{b:03}.mp4' if d.range else 'CUGB-Tour.mp4')
    check(not d.output.exists(),'Use a new output',d.output)
    if not d.range:
        target=d.out/'CUGB-Tour-Clean.mp4'
        check(not target.exists(),'Use a new output',target)
        d.dest=d.clean
        d.reserve=4
        budget(d.dest,4.25+size/2**30)
        picture(d,table,(1920,1080))
        pic=d.dest/'CUGB-Tour.mp4'
        finish_file(pic,d.dest/'video.json')
        try:os.link(pic,target)
        except OSError:
            budget(d.out,4.25+size/2**30)
            with pic.open('rb')as src,target.open('xb')as dst:shutil.copyfileobj(src,dst,2097152)
        check(digest(target)==read(d.dest/'video.json')['sha256'],'Clean master copy')
    assemble(d,ids,items)
    finish_file(d.output,d.directory/f'list-{a:03}-{b:03}.json')
if __name__=='__main__':main()
