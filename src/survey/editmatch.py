"""Check the VSE evidence exported by editcheck.py against the picture and PCM masters.

Run in regular Python with Pillow, NumPy, SciPy and FFmpeg available. The
production VSE uses 1920x1080 pictures, Standard display and sRGB sequencer.
Seeking errors are tested against the adjacent frames, not just by eye. The
VSE produces a ready-to-edit preview; the final mux uses pre-YUV lettering
and the original PCM. The samples and colour tolerances below are diagnostics.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src/post'))
from audio_check import read_pcm,clocktest,S,check,digest
from lettering import burn,load

def pictures(file,frames):
    size=1920*1080*3
    # Use presentation frame indices and the same full-width chroma
    # interpolation as finish.read_decoded and display.screen. The fast
    # 4:2:0 path in swscale 4.4 can bias this comparison by two luma codes.
    expression='+'.join('eq(n\\,%d)'%(k-1)for k in frames)
    command=['ffmpeg','-v','error','-nostdin','-xerror','-err_detect','explode','-threads','5',
             '-i',str(file),'-map','0:v:0','-filter_threads','2','-vf',
             'select='+expression+',scale=1920:1080:flags=bicubic+full_chroma_int+accurate_rnd:in_color_matrix=bt709:in_range=tv:out_range=full',
             '-pix_fmt','rgb24','-vsync','0','-f','rawvideo','-']
    with subprocess.Popen(command,stdout=subprocess.PIPE) as proc:
        for k in frames:
            data=proc.stdout.read(size)
            check(len(data)==size,'missing frame',k)
            yield k,Image.frombytes('RGB',(1920,1080),data)
        check(not proc.stdout.read(1) and not proc.wait(),'unexpected frames or failure')


def mono(im):
    return np.asarray(im.convert('L').resize((480,270),Image.Resampling.BOX if hasattr(Image,'Resampling') else Image.BOX),
                      dtype=np.float32)


def validate(root,folder):
    summary=json.loads((folder/'edit.json').read_text(encoding='utf-8'))
    files=summary['preview_frames']
    check(summary['mixdown'] and files,'Run editcheck.py --mixdown --stills ... first')
    n=summary['frames']
    movie=root/'CUGB-Tour-Clean.mp4'
    mix=root/'sound/Mix.wav'
    source=read_pcm(mix)
    recorded=read_pcm(folder/'replay.wav')
    check(len(source)==n*S and 0<=len(recorded)-len(source)<2048,'length mismatch')
    effective=recorded[:len(source)]
    error=np.abs(effective-source)
    sync=[]
    for k in sorted(set([1,n]+[f for f in files])):
        lag,ratio=clocktest(effective,source,(k-1)*S)
        check(lag==0 and ratio>.9999,'VSE audio',k,lag,ratio)
        sync.append([k,lag,round(ratio,9)])
    check(float(error.max())<2e-6,'VSE gain drift',error.max())
    sound={'valid_samples':len(source),'extra_samples':len(recorded)-len(source),
           'peak_abs_error':float(error.max()),'mean_abs_error':float(error.mean()),
           'frame_lag_correlation':sync}
    del source,recorded,effective,error
    cards=load(root/'docs/post/places.tsv')
    picked=sorted({k+d for k in files for d in (-1,0,1) if 1<=k+d<=n})
    rows={}
    refs={};native={}
    for k,pic in pictures(movie,picked):
        original=mono(pic)
        frame=burn(pic,cards,k)
        refs[k]=mono(frame)
        native[k]=np.asarray(frame.convert('L'))
        if k not in files:
            continue
        im=Image.open(folder/f'{k:04}.png').convert('RGB')
        a,b=map(lambda x:np.asarray(x,dtype=np.int16),[im,frame])
        delta=abs(a-b)
        observed=mono(im)
        rows[k]=dict(labels=[o.title for o in cards if o.opacity(k)>0.],stored=observed,full=np.asarray(im.convert('L')),
                     rgb_mean=round(float(delta.mean()),6),rgb_p99=round(float(np.percentile(delta,99)),4),
                     rgb_peak=int(delta.max()))
        region=abs(original-refs[k])>28
        if region.sum()>24:
            value=float(np.mean(abs(observed-refs[k])[region]))
            rows[k].update(large_change_pixels=int(region.sum()),label_luma_mae=round(value,5))
    for k,row in rows.items():
        signal=row.pop('stored')
        full=row.pop('full').astype(np.int16)
        err={d:round(float(np.mean(abs(refs[k+d]-signal))),6)for d in (-1,0,1)if k+d in refs}
        error={d:round(float(np.mean(abs(native[k+d]-full))),6)for d in err}
        row.update(luma_mae=err[0],previous_mae=err.get(-1),next_mae=err.get(1),
                   nearest_offset=min(err,key=err.get),native_mae_by_offset=error,
                   native_nearest_offset=min(error,key=error.get))
        print(k,err,row['labels'],row['rgb_mean'],row.get('label_luma_mae'),flush=True)
    result=dict(movie_sha256=digest(movie),mix_sha256=digest(mix),audio=sound,frames=rows,proxy=summary['proxy'])
    (folder/'compare.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for k,row in rows.items():
        check(row['rgb_mean']<6.0 and row['luma_mae']<3.0 and row.get('label_luma_mae',0.)<8.,
              'VSE picture',k,row)
        check(all(x is None or x>=row['luma_mae']-.015 for x in (row['previous_mae'],row['next_mae'])),
              'VSE seeking',k,row)
        check(row['native_nearest_offset']==0 and row['native_mae_by_offset'][0]<3.,
              'VSE native seeking',k,row)
    print('EDIT COMPARISON PASS',len(files),'visual,',len(sync),'audio, tail',sound['extra_samples'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('evidence',type=Path)
    p.add_argument('--root',type=Path,default=ROOT)
    args=p.parse_args()
    validate(args.root,args.evidence)
