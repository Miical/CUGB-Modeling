"""Measure the three stem levels at action marks in sound/cues.tsv.

One-based frames, zero-based stereo sample indices. Each RMS window is
two frames long. The peak around a mark is the largest absolute L/R
sample within that same window. Neither overlap nor masking is removed.
"""
import csv, subprocess, argparse
from pathlib import Path
from bisect import bisect_right
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
FS=48000
S=FS//24

def read_stereo(p,count):
    cmd=['ffmpeg','-v','error','-nostdin','-xerror','-i',str(p),'-map','0:a:0','-ar','48000','-ac','2','-f','f32le','-']
    data=np.frombuffer(subprocess.check_output(cmd),'<f4').reshape(-1,2)
    if data.shape!=(count,2) or not np.isfinite(data).all():
        raise ValueError((p,data.shape,count))
    return data

def db(x):return round(float(20*np.log10(max(float(x),1e-8))),2)
def rms(x):return db(np.sqrt(np.square(x,dtype=np.float64).mean()))
def at_mark(cue,stems,edges,marks):
    track,source,tag,*_,frm,index=cue
    k=int(index)
    mark=(float(frm)-1)*S
    if abs(k-mark)>.501 or k<S or k+S>len(stems[0]):
        raise ValueError((k,frm))
    window=slice(k-S,k+S)
    f,a,m,mix=[z[window]for z in stems]
    peak=np.abs(f).max(axis=1)
    pi=int(peak.argmax())
    close=sum(bool(k-S<=s<k+S)for s in marks)
    return [1+bisect_right(edges,mark),frm,source,tag,k,close,pi-S,db(peak[pi]),rms(f),rms(a),rms(m),rms(mix),rms(f[:,0]),rms(f[:,1])]

def main(folder,out):
    with (ROOT/'docs/shots.tsv').open(encoding='utf-8')as fp:
        edges=[int(row[0].split('–')[1])*S for row in list(csv.reader(fp,delimiter='\t'))[1:]]
    with (folder/'cues.tsv').open(encoding='utf-8')as fp:
        rows=[row for row in list(csv.reader(fp,delimiter='\t'))[1:]if row[-1] and row[0]=='Foley']
    stems=[read_stereo(folder/(t+'.wav'),edges[-1]) for t in ['Foley','Ambience','Music','Mix']]
    rows.sort(key=lambda row: int(row[-1]))
    marks=[int(row[-1])for row in rows]
    stats=[at_mark(row,stems,edges,marks)for row in rows]
    with out.open('w',encoding='utf-8',newline='')as fp:
        w=csv.writer(fp,delimiter='\t',lineterminator='\n')
        w.writerow('镜号 对点帧 来源 动作 采样位 窗内触点数 拟音峰值相对采样位 拟音峰值dBFS 拟音RMS 环境RMS 音乐RMS 总混RMS 拟音左RMS 拟音右RMS'.split())
        w.writerows(stats)
    print('Measured',len(stats),'Foley marks within',edges[-1],'stereo samples')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--sound',type=Path,default=ROOT/'sound')
    a=p.parse_args()
    main(a.sound,a.output)
