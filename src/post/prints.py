"""Save the approved full-resolution RGB at selected moments before type and AVC.

Run after develop.py, using the same source renders and air fields. Both
of the entire shot's RGB digests must match the companion receipt before
we save any pictures. Frame numbers refer to the finished timeline.
"""
import argparse,csv,hashlib,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from develop import takes,grade,read,source,digest,check
from functools import partial

SELECTED=(25,237,502,586,899,989,1737,1930,2179,2677,
          2996,3210,3850,4197,4703,5038,5123,5280,5478,5720)

def take(opt,chosen):
    number,keep=chosen
    key=f'{number:03}'
    cam=takes[number-1]
    raw=opt.raw/key
    meta=read(raw.with_suffix('.json'))
    record=read(opt.clean/(key+'.json'))
    check(record['inputs']['original']==meta['sha256'],'Source mismatch',key)
    check((record['first'],record['last'])==(cam.start,cam.end),'Timeline mismatch',key)
    h0,h1=hashlib.sha256(),hashlib.sha256()
    store={}
    for f,img in enumerate(source(meta['first'],cam.length,raw,meta,opt.lossless),cam.start):
        h0.update(img)
        developed=grade.expose(img,opt.air,number,f,opt.library)
        h1.update(developed)
        if f in keep:store[f]=developed.copy()
    check(f==cam.end and h0.hexdigest()==record['source_rgb'] and
          h1.hexdigest()==record['graded_rgb'],'RGB mismatch',number)
    rows=[]
    for f in keep:
        p=opt.output/f'{f:04}.png'
        pic=store[f]
        if not p.exists():
            with p.open('xb') as fp:
                Image.fromarray(pic).save(fp,format='PNG',compress_level=6)
        with Image.open(p) as frame:
            check(frame.mode=='RGB' and frame.size==(1920,1080) and
                  frame.tobytes()==pic.tobytes(),'Printed image',p)
        rows.append([f,number,meta['first']+f-cam.start,record['inputs']['grade'],p.name,
                     digest(p),hashlib.sha256(pic).hexdigest(),h1.hexdigest()])
    print('Verified',number,cam.length,'frames',keep,flush=True)
    return rows

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('raw','air','library','clean','output'):p.add_argument(k,type=Path)
    p.add_argument('--frames',nargs='+',type=int,default=SELECTED)
    p.add_argument('--workers',type=int,default=1)
    p.add_argument('--lossless',action='store_true',help=argparse.SUPPRESS)
    opt=p.parse_args()
    groups=[]
    for n,t in enumerate(takes,1):
        keep=sorted(set(f for f in opt.frames if t.start<=f<=t.end))
        if keep:groups.append((n,keep))
    check(sum(len(k)for _,k in groups)==len(opt.frames),'Bad or duplicate frame numbers')
    opt.output.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(opt.workers)as workers:
        rows=[r for g in workers.map(partial(take,opt),groups)for r in g]
    with (opt.output/'index.tsv').open('w',newline='',encoding='utf8')as fp:
        table=csv.writer(fp,delimiter='\t',lineterminator='\n')
        table.writerow('定剪帧 镜号 原渲染帧 光线 文件 PNG摘要 本帧RGB摘要 整镜RGB摘要'.split())
        table.writerows(rows)
    print('Completed',len(rows),'pictures from',len(groups),'shots')
if __name__=='__main__':main()
