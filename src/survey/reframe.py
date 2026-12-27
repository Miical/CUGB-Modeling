"""Compare seven independent still renders after relocation with the animation.

The PNG comparison uses the exact sequence before video encoding. The
additional decoder check compares to the same still with the weather pass,
using docs/verification/developed as a portable reference.
The independent stills used the animated scene, all light curves enabled.
Mean errors are 8-bit values. The Y plane is computed with BT.709 weights.
"""
import argparse,csv,json,sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'src/post')]
from produce import itinerary,digest,check
from finish import read_decoded

def scores(ref,image):
    d=ref.astype(np.float32)-image.astype(np.float32)
    y=np.abs(d@np.float32([.2126,.7152,.0722]))
    a=np.abs(d)
    return dict(rgb_mae=round(float(a.mean()),6),rgb_max=int(a.max()),luma_mae=round(float(y.mean()),6),
                luma_p95_p99_p999=[round(float(q),4) for q in np.percentile(y,[95,99,99.9])])

def main(o):
    known=json.loads((ROOT/'docs/verification/rebuild.json').read_text(encoding='utf8'))['relocated_frames']
    shots=itinerary(ROOT/'docs/shots.tsv')
    results={}
    for key,sha in known.items():
        if not key[:4].isdigit():continue
        f=int(key[:4])
        if o.frames and f not in o.frames:continue
        k=next(k for k,a,b in shots if a<=f<=b)
        still=o.stills/key
        check(sha==digest(still),key,'Reference still differs')
        r=results[key]=dict(shot=k,still_sha256=sha)
        ref=np.asarray(Image.open(still).convert('RGB'))
        check(ref.shape==(1080,1920,3),key)
        if o.raw:
            png=o.raw/f'{k:03}'/key
            raw=np.asarray(Image.open(png).convert('RGB'))
            r['animation_sha256']=digest(png)
            meta=json.loads((o.raw/f'{k:03}.json').read_text())
            check(meta['frame_hashes'][key]==r['animation_sha256'],key,'Animation PNG differs')
            r['animation']=scores(ref,raw)
            check(r['animation']['luma_mae']<2.0,key,r)
        if o.clean:
            published=ROOT/'docs/verification/developed'/key
            ref=np.asarray(Image.open(published).convert('RGB'))
            check(ref.shape==(1080,1920,3),key)
            r['weather_sha256']=digest(published)
            # Read up to two neighbouring frames on each side for comparison.
            start=max(shots[k-1][1],f-2)
            end=min(shots[k-1][2],f+2)
            for j,img in read_decoded(o.clean,1920,1080,start,end):
                r.setdefault('decoded',{})[str(j)]=scores(ref,np.asarray(img))
            ranked=sorted((s['luma_mae'],int(i))for i,s in r['decoded'].items())
            check(ranked[0][1]==f and ranked[0][0]<4.0,key,ranked)
        print(key,round(r.get('animation',{}).get('rgb_mae',0),3),
              r.get('decoded',{}).get(str(f),{}).get('luma_mae',''))
    check(len(results)==len(o.frames or range(7)),'Missing frames')
    data={'comparison':results}
    if o.clean:data['clean_sha256']=digest(o.clean)
    o.output.parent.mkdir(exist_ok=True,parents=True)
    o.output.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--stills',type=Path,default=ROOT/'stills')
    p.add_argument('--raw',type=Path)
    p.add_argument('--clean',type=Path)
    p.add_argument('--frames',type=int,nargs='+')
    opts=p.parse_args()
    if not (opts.raw or opts.clean):p.error('Provide --raw and/or --clean')
    main(opts)
