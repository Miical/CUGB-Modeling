
"""Assess channel order, stereo width and the centred sound after AAC playback.

The time base is the finished film. Windows are 6 video frames or 250 ms.
RMS level is unweighted dB relative to sample full scale, not LUFS.
Also check the mono sum after a modest 150 Hz high-pass for the small-speaker
listening test. This only measures a signal; it cannot predict a device.
"""
from pathlib import Path
import csv,sys,math,argparse,json
import numpy as np
from scipy.signal import butter,sosfilt
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src/post'))
from audio_check import digest,read_pcm,takes,FS,S,check
EPS=1.e-16
def db(power):
    return 10*np.log10(np.maximum(power,EPS))
def corr(x,y):
    return float(np.sum(x*y,dtype=np.float64)/math.sqrt(
        max(EPS,np.sum(x*x,dtype=np.float64)*np.sum(y*y,dtype=np.float64))))
def scores(x):
    a=x.reshape(-1,6*S,2)
    l,r=(a*a).mean(axis=1,dtype=np.float64).T
    shared=(a[:,:,0]*a[:,:,1]).mean(axis=1,dtype=np.float64)
    mean=.5*(l+r)
    mono=.5*(mean+shared)
    width=.5*(mean-shared)
    return np.stack([db(l),db(r),db(mean),db(mono),db(width),db(mono)-db(mean),
                     shared/np.sqrt(np.maximum(l*r,EPS**2))],axis=1)
def test():
    x=np.zeros((12*S,2))
    x[:,0]=1
    x[:6*S,1]=1
    x[6*S:,1]=-1
    a,b=scores(x)
    assert a[3]==0 and b[3]==-160 and a[4]==-160 and b[4]==0 and (a[6],b[6])==(1,-1)
    x[:,1]=0
    assert abs(scores(x)[0,5]+3.010299957)<1e-6
    print('Passed mono, two-channel opposition and left-only controls')
def check_movie(movie,ref,report):
    frames=takes[-1].end
    check(frames%6==0,'requires six-frame groups')
    n=frames*S
    a=read_pcm(ref)
    x=read_pcm(movie)
    check(len(a)==n and n<=len(x)<n+1024,'length mismatch')
    x=x[:n]
    check(np.isfinite(x).all() and np.isfinite(a).all(),'invalid sound')
    left,right=(corr(a[:,j],x[:,j])for j in (0,1))
    other=[corr(a[:,j],x[:,1-j])for j in (0,1)]
    check(min(left,right)>.97 and left>other[0] and right>other[1],'channel correspondence')
    aa=scores(a);xx=scores(x)
    filtered=scores(sosfilt(butter(2,150,fs=FS,btype='high',output='sos'),x,axis=0))
    energetic=(xx[:,2]>-50)
    check(energetic.any(),'silent output')
    with report.with_suffix('.tsv').open('w',encoding='utf8',newline='')as file:
        w=csv.writer(file,delimiter='\t',lineterminator='\n')
        w.writerow('首帧 末帧 起秒 左dB 右dB 双声道均值dB 合为单声道dB 差分dB 合并变化dB 左右相关 高通后合并dB 高通后合并变化dB 母带合并变化dB'.split())
        for j,vals in enumerate(xx):
            w.writerow([6*j+1,6*j+6,j/4,*[round(v,5)for v in (*vals,filtered[j,3],filtered[j,5],aa[j,5])]])
    i=int(np.argmin(np.where(energetic,xx[:,5],np.inf)))
    data=dict(movie=digest(movie),pcm=digest(ref),rate=FS,step_frames=6,windows=len(xx),
          pcm_to_aac_lr=[left,right],pcm_to_aac_opposite=other,
          decoded_correlation=corr(x[:,0],x[:,1]),reference_correlation=corr(a[:,0],a[:,1]),
          rms_floor_db=-50,active_windows=int(energetic.sum()),
          active_median_mono_change_db=float(np.median(xx[energetic,5])),
          strongest_cancellation_first=i*6+1,strongest_cancellation_db=float(xx[i,5]),
          active_max_mono_level_error_db=float(abs(aa[energetic,3]-xx[energetic,3]).max()),
          active_min_filtered_mono_change_db=float(filtered[energetic,5].min()))
    report.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(data),flush=True)
if __name__=='__main__':
    test()
    if sys.argv[1:]!=['--test']:
        p=argparse.ArgumentParser(description=__doc__)
        p.add_argument('movie',type=Path)
        p.add_argument('report',type=Path)
        p.add_argument('--mix',type=Path,default=ROOT/'sound/Mix.wav')
        args=p.parse_args()
        check_movie(args.movie,args.mix,args.report)
