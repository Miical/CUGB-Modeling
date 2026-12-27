"""Stereo edit engine for the CUGB film. 24 frames/s, 2000 samples/frame.

No calls to a generator on reconstruction. The original Sound recordings
and their provenance are part of the source distribution. Assemble in float,
write the three buses with the same master automation so they stay additive.
"""
from pathlib import Path
from functools import lru_cache
import argparse,json,hashlib,subprocess,sys,csv
import numpy as np
from scipy.io import wavfile
from scipy.signal import sosfilt,butter,lfilter,oaconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'src'))
from itinerary import takes
fs=48000
step=2000
duration=takes[-1].end*step
starts={t.code:t.start for t in takes}
ends={t.code:t.end for t in takes}
def sec(frame):return (frame-1)/24.
def stamp(t):return round(t*fs)
def amp(x):return 10**(x*.05)
def db(x):return 20*np.log10(np.maximum(x,1e-10))
def filt(s,hp=0,lp=0):
    for freq,role in [(hp,'highpass'), (lp,'lowpass')]:
        if freq>0:
            bank=butter(2,freq,btype=role,fs=fs,output='sos')
            s=sosfilt(bank,s,axis=0).astype('f')
    return s
@lru_cache(maxsize=22)
def source(name):
    rate,s=wavfile.read(root/'data/audio'/(name+'.wav'))
    assert (s.shape[1],rate,s.dtype)==(2,fs,np.int16)
    return s.astype('f')/32768.
def envelope(n,points):
    # Step through the knots in seconds. Use short scalar ramps for repeated cues.
    x,y=zip(*points)
    assert np.all(np.diff(x)>0),points
    return np.interp(np.arange(n)/fs,x,y).astype('f')
@lru_cache(maxsize=10)
def room(name):
    # Early bounces followed by a short spectrally darker diffuse tail, with
    # different delays at the left and right ear. DRR is set on each cue.
    tail,delays,bw={
        'avenue':(.57,[.047,.079,.098,.134],4300.),
        'tile':(.44,[.009,.018,.039,.056],6100.),
        'laboratory':(.56,[.012,.023,.036,.043],6300.),
        'atrium':(1.39,[.028,.037,.061,.079],6700.),
        'court':(.88,[.061,.098,.117,.172],5400.),
        'air':(1.68,[.073,.135,.17,.26],4700.),
    }[name]
    rng=np.random.default_rng(923+ord(name[0])+len(delays))
    n=stamp(tail)
    t=np.arange(n)/fs
    ir=rng.normal(0,1,(n,2))*amp(-62*t[:,None]/tail)
    ir[:stamp(delays[0]*1.5)]=0
    ir=filt(ir,250,bw)
    ir*=.38/np.sqrt((ir**2).sum(axis=0))
    for j,d in enumerate(delays):
        for c in [0,1]:
            when=d+.0032*(j%2==c)
            ir[stamp(when),c]+=(1-.16*j)*(.59 if j%2!=c else .28)
    ir=filt(ir,115,bw*1.25)
    return (.61*ir/np.sqrt((ir**2).sum(axis=0))).astype('f')
class Session:
    def __init__(self):
        self.bus={role:np.zeros((duration,2),'f')for role in ['Music','Ambience','Foley']}
        self.events=[]
    def place(self,bus,time,name,trim,end,gain,fade=(.02,.06),*,pan=0,width=1,
              hp=24,lp=0,level=None,peak=None,roomname=None,send=-15,shape=None,
              speed=1.,note='',point=None):
        seg=source(name)[stamp(trim):stamp(end)]
        assert len(seg)>10 and end<=len(source(name))/fs+.002,(name,trim,end)
        if speed!=1.:
            at=np.arange(0,len(seg)-1,speed)
            ind=np.arange(len(seg))
            seg=np.stack([np.interp(at,ind,x) for x in seg.T],axis=1).astype('f')
        sig=filt(seg,hp,lp).copy()
        n=len(sig)
        if width!=1.:
            mid=sig.mean(axis=1)
            side=(sig[:,0]-sig[:,1])*(.5*width)
            sig[:,0]=mid+side;sig[:,1]=mid-side
        if level is not None:gain+=level-db(sig.std())
        if peak is not None:gain+=peak-db(abs(sig).max())
        if shape is not None:sig*=amp(envelope(n,shape))[:,None]
        if isinstance(pan,(list,tuple)):pan=envelope(n,pan)
        sig[:,0]*=np.sqrt(1.-pan);sig[:,1]*=np.sqrt(1.+pan)
        for m,v in zip(fade,(sig,sig[::-1])):
            count=min(n,stamp(m))
            if count:v[:count]*=(.5-.5*np.cos(np.linspace(0,np.pi,count)))[:,None]
        sig*=amp(gain)
        def add(q):
            loc=stamp(time)
            start=max(0,loc);stop=min(duration,loc+len(q))
            if start<stop:self.bus[bus][start:stop]+=q[start-loc:stop-loc]
        add(sig)
        if roomname:
            ir=room(roomname)
            wet=oaconvolve(sig.mean(axis=1,keepdims=True),ir,axes=0)
            add(wet*amp(send))
        touch='' if point is None else round(float(point),4)
        self.events.append([bus,name,note,round(time,6),round(time+n/fs,6),round(trim,7),round(end,7),round(gain,3),speed,hp,lp,roomname or '',touch,
                         '' if point is None else stamp(sec(point))])
    def music(self,time,name,a,b,gain,fade,shape,note):
        self.place('Music',time,name,a,b,gain,fade,shape=shape,note=note)
    def placebed(self,t,u,name,offset,target,fade=(1.,1.),**k):
        self.place('Ambience',t,name,offset,offset+u-t,0.,fade,level=target,**k)
    def hit(self,frame,name,peak_at,left,right,dbfs,*,speed=1.,**kw):
        # Align the marked source transient with the first sample of the visual frame.
        self.place('Foley',sec(frame)-left/speed,name,peak_at-left,peak_at+right,0.,
                   peak=dbfs,speed=speed,point=frame,**kw)
    def shape_spaces(self):
        # A few up-close foliage or incidental chatter transients are
        # distracting in the beds. Dip those bursts only, protecting foley.
        a=self.bus['Ambience']
        a*=amp(-.81*reduction(a,0.,-21.6))[:,None]
    def log(self,dest):
        with dest.open('w',encoding='utf-8') as out:
            w=csv.writer(out,delimiter='\t',lineterminator='\n')
            w.writerow('分轨 素材 事件 入秒 出秒 源入秒 源出秒 增益dB 速度 高通Hz 低通Hz 声场 同步帧 同步采样位'.split())
            w.writerows(sorted(self.events,key=lambda r:r[3]))

def energy(x):
    # Gated loudness in LUFS at 48 kHz. Cross-check exported files with FFmpeg.
    s=np.array([[1.53512485958697,-2.69169618940638,1.19839281085285,1.,-1.69065929318241,.73248077421585],
                [1.,-2.,1.,1.,-1.99004745483398,.99007225036621]])
    # Process in short blocks, retaining the state of both biquads.
    q=fs//10
    z=np.zeros((2,2,2))
    a=[]
    for i in range(0,len(x)-q+1,20*fs):
        v=x[i:i+20*fs]
        b,z=sosfilt(s,v[:(len(v)//q)*q],axis=0,zi=z)
        a.extend((b**2).reshape(-1,q*2).sum(1)/q)
    p=np.convolve(a,[.25]*4,'valid')
    l=-.691+.5*db(p)
    threshold=max(-70.,-.691+.5*db(p[l>-70].mean())-10.)
    return float(-.691+.5*db(p[l>threshold].mean())),float(l.max())
def reduction(master,boost,ceiling):
    # Compute gain on 1 ms peak blocks for both channels together. A pre-echo
    # of gain reduction, not of audio, anticipates sharp hand/ball impacts.
    m=48;n=len(master)
    pk=abs(master).max(axis=1)
    pk=np.pad(pk,(0,-n%m)).reshape(-1,m).max(axis=-1)
    v=np.maximum(0.,db(pk)+boost-ceiling)
    v=maximum_filter1d(v,size=21,mode='nearest')
    # Three dB of recovery per 55 ms. A short, symmetric edge rounds the gain.
    offset=np.arange(len(v))*3./55.
    hold=np.maximum.accumulate(v+offset)-offset
    g=uniform_filter1d(hold,13,mode='nearest')
    return np.interp(np.arange(n),np.arange(len(g))*m+(m-1)*.5,g).astype('f')
def master(buses,target=-16.,ceiling=-2.45):
    raw=sum(buses.values())
    src,short=energy(raw)
    # Hold the approved full-film trim while editing ambience over the
    # stands. Outside that region all stems must remain sample identical.
    # A different target or a substantial remix meters the gain again.
    same_trim=target==-16. and ceiling==-2.45
    boost=3.1007619357896044 if same_trim else target-src
    for i in range(3):
        red=reduction(raw,boost,ceiling)
        fader=amp(boost-red)
        result=raw*fader[:,None]
        value,hot=energy(result)
        if abs(value-target)<(.075 if same_trim and i==0 else .016) or i==2:break
        boost+=target-value
    for buf in buses.values():buf*=fader[:,None]
    report={'input_lufs':src,'input_max_400ms':short,'gain_db':boost,'control_peak_dbfs':ceiling,
            'limiter_max_db':float(red.max()),'over_1db_s':float((red>1.).sum()/fs),
            'result_lufs':value,'result_max_400ms':hot,'peak_dbfs':float(db(abs(result).max()))}
    return result,report
def export(name,sig):
    # Deterministic triangular PDF dither for each 24-bit PCM file.
    cmd=['ffmpeg','-v','error','-nostdin','-y','-f','f32le','-ar',str(fs),'-ac','2','-i','pipe:0',
         '-af','aresample=osf=s32:output_sample_bits=24:dither_method=triangular','-c:a','pcm_s24le',str(name)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as w:
        for i in range(0,len(sig),fs*4):w.stdin.write(sig[i:i+fs*4].astype('<f').tobytes())
        w.stdin.close()
        if w.wait():raise RuntimeError(name)
def render():
    from soundtrack import score,landscape,actions
    p=argparse.ArgumentParser()
    p.add_argument('target',type=Path)
    p.add_argument('--stereo-only',action='store_true')
    p.add_argument('--lu',type=float,default=-16.)
    p.add_argument('--peak',type=float,default=-2.45)
    d=p.parse_args();out=d.target;out.mkdir(exist_ok=True,parents=True)
    s=Session()
    for f in [score,landscape,actions]:
        f(s)
        print('Cues:',f.__name__,len(s.events),flush=True)
    s.log(out/'cues.tsv')
    s.shape_spaces()
    sig,report=master(s.bus,d.lu,d.peak)
    report.update(samples=duration,rate_hz=fs,frame_samples=step,frames=takes[-1].end,entries=len(s.events))
    sums=np.zeros_like(sig)
    for name,buf in s.bus.items():
        sums+=buf
        lu,m=energy(buf)
        peak=float(db(abs(buf).max()))
        report[name]={'lufs':lu,'max_400ms':m,'peak_dbfs':peak}
        assert peak<0.,(name,peak)
        if not d.stereo_only:export(out/(name+'.wav'),buf)
    report['stem_sum_residual_db']=float(db(abs(sums-sig).max()))
    assert report['stem_sum_residual_db']<-118 and report['peak_dbfs']<-.9
    export(out/'Mix.wav',sig)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    (out/'levels.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':render()
