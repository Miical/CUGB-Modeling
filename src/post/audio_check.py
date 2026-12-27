"""Check the film's video and audio presentation clocks and compare decoded AAC to PCM.

Run on the finished MP4 or a contiguous review clip. One-based shot/frame
labels; sample and packet times start at zero. The lag measurement tests
encoding and muxing. It does not replace viewing and listening to the cues.
"""
from pathlib import Path
from fractions import Fraction as Q
import csv,sys,json,subprocess,argparse,re
import numpy as np
from scipy.signal import correlate
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from itinerary import takes
from produce import check,digest
FS=48000
S=FS//24

def ff(*args):
    return subprocess.check_output(['ffmpeg','-nostdin','-loglevel','error','-hide_banner',
             '-xerror','-err_detect','explode',*map(str,args)])

def streams(file,n,w,starts):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_packets',
        '-of','json',str(file)]))
    v,a=data['streams']
    expect={'codec_type':'video','codec_name':'h264','width':w,'height':w*9//16,'pix_fmt':'yuv420p','color_space':'bt709',
            'color_transfer':'bt709','color_range':'tv','color_primaries':'bt709','avg_frame_rate':'24/1','r_frame_rate':'24/1',
            'start_pts':0,'nb_frames':str(n)}
    for k,x in expect.items():check(v.get(k)==x,k,v.get(k),x)
    check(a['codec_type']=='audio' and a['codec_name']=='aac' and a['channels']==2 and int(a['sample_rate'])==FS and a['start_pts']==0,a)
    vt,at=Q(v['time_base']),Q(a['time_base'])
    check(v['duration_ts']*vt==Q(n,24) and at==Q(1,FS),'duration or timescale')
    # FFmpeg 4 writes the movie's edit list in ms. Range exports can differ
    # by a fraction of a ms. The full 5874-frame film is an exact ms length.
    delta=a['duration_ts']-n*S
    check(abs(delta)<=(0 if n*S%48==0 else 48),'edit-list rounding',delta)
    video=[p for p in data['packets'] if p['stream_index']==v['index']]
    audio=[p for p in data['packets'] if p['stream_index']==a['index']]
    check(len(video)==n and len(audio)>1,'packet counts')
    keys=set()
    for i,p in enumerate(sorted(video,key=lambda r:r['pts'])):
        check(vt*p['pts']==Q(i,24) and vt*p['duration']==Q(1,24),'video PTS',i,p)
        if i:check((video[i]['dts']-video[i-1]['dts'])*vt==Q(1,24),'video DTS',i)
        if 'K'in p['flags']:keys.add(i)
    check(not set(starts)-keys,'missing shot keyframes',set(starts)-keys)
    priming=sum(s.get('skip_samples',0)for s in audio[0].get('side_data_list',[]))
    previous=-priming
    for i,p in enumerate(audio):
        check(p['pts']==previous and p['pts']==p['dts'] and p['duration']>0,'audio PTS',i,p,previous)
        previous+=p['duration']
    check(previous==a['duration_ts'],'audio end',previous)
    return {'video':v,'audio':a,'keyframes':len(keys),'shot_keys':len(starts),'audio_priming':priming,
            'end_offset_samples':delta,'continuous_timestamps':True}

def read_pcm(path,start=0,end=None):
    args=[]if end is None else ['-af',f'atrim=start_sample={start}:end_sample={end}']
    return np.frombuffer(ff('-i',path,'-map','0:a:0',*args,'-ar',FS,'-ac',2,'-f','f32le','-'),'<f4').reshape(-1,2)

def ebu(file):
    log=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-xerror','-i',str(file),
        '-map','0:a:0','-af','ebur128=peak=true','-f','null','-'],stderr=subprocess.PIPE,check=True,text=True).stderr
    part=log.rsplit('Summary:',1)[-1]
    out={k:float(re.search(r'(?m)^\s*'+s+r':\s*([-\d.]+)',part)[1])
         for k,s in zip(['integrated_lufs','range_lu','true_peak_dbtp'],['I','LRA','Peak'])}
    return out

def clocktest(target,ref,at):
    # Absolute timecode in samples, within this clip. Compare a 0.6 s local
    # window at each in-point and each marked sound. Allow ±2 video frames.
    lim=2*S
    count=min(int(.6*FS),len(ref)-2*lim)
    loc=max(lim,min(len(ref)-lim-count,at-count//2))
    x=ref[loc:loc+count].mean(axis=1,dtype='float64')
    y=target[loc-lim:loc+count+lim].mean(axis=1,dtype='float64')
    x-=x.mean()
    energy=np.cumsum(np.r_[0.,y*y])
    corr=correlate(y,x,'valid',method='fft')/np.sqrt(np.maximum((energy[count:]-energy[:-count])*np.dot(x,x),1e-16))
    i=int(np.argmax(corr))
    return i-lim,float(corr[i])

def checkfilm(movie,reference,out,first,last,w,cues,stems):
    a=takes[first-1].start;b=takes[last-1].end;n=b-a+1
    starts={t.start-a:k for k,t in enumerate(takes,1)if first<=k<=last}
    meta=streams(movie,n,w,starts)
    ff('-threads','8','-i',movie,'-map','0:v:0','-map','0:a:0','-f','null','-')
    original=read_pcm(reference,(a-1)*S,b*S)
    pcm=read_pcm(movie)
    check(len(original)==n*S and -48<=len(pcm)-n*S<1024,'AAC tail',len(pcm),n*S)
    meta.update(filename=movie.name,sha256=digest(movie),bytes=movie.stat().st_size,
        full_decode=True,first_frame=a,last_frame=b,seconds=n/24,pcm_sha256=digest(reference),
        pcm_samples=len(original),decoded_samples_before_edit_end_trim=len(pcm))
    if stems:
        check(a==1 and b==takes[-1].end,'Need full film to test stems')
        total=np.zeros_like(original,dtype='float64')
        for key in ('Music','Ambience','Foley'):
            x=read_pcm(reference.with_name(key+'.wav'))
            check(len(x)==len(original) and abs(x).max()<1.,key)
            total+=x
        peak=float(abs(total-original).max())
        check(peak<1.e-6,'Stem sum difference',peak)
        meta['decoded_stem_sum_peak_error']=peak
    pcm=pcm[:n*S]
    check(np.isfinite(pcm).all() and abs(pcm).max()<1.,'invalid or clipped samples')
    target=original[:len(pcm)]
    norm=lambda r:float(np.linalg.norm(r.astype(np.float64)))
    meta['decoded_match_snr_db']=round(float(20*np.log10(norm(target)/max(1.e-12,norm(target-pcm)))),3)
    meta['sample_peak_dbfs']=float(20*np.log10(abs(pcm).max()))
    meta['ebu']=ebu(movie)
    check(meta['ebu']['true_peak_dbtp']<-1.,meta['ebu'])
    if a==1 and b==takes[-1].end:check(-16.7<=meta['ebu']['integrated_lufs']<=-15.3,meta['ebu'])
    tests=[(off*S,'镜头 %02d'%j)for off,j in starts.items()]+[(n*S-1,'片段末端')]
    if cues:
        for line in list(csv.reader(cues.open(encoding='utf-8'),delimiter='\t'))[1:]:
            if not line[-1]:continue
            time=int(line[-1]);frame=float(line[-2])
            check(abs(time-round((frame-1)*S))<=1,'Foley spot',line)
            if (a-1)*S<=time<b*S:tests.append((time-(a-1)*S,line[2]))
    checks=[]
    for pos,label in sorted(tests):
        error,ncc=clocktest(pcm,target,pos)
        checks.append([label,round(a+pos/S,4),pos,error,round(ncc,6)])
    meta['sync_points']=len(checks)
    meta['max_abs_lag_samples']=max(abs(q[3])for q in checks)
    meta['min_correlation']=min(q[4]for q in checks)
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.with_suffix('.tsv').open('w',encoding='utf-8')as o:
        writer=csv.writer(o,delimiter='\t',lineterminator='\n')
        writer.writerow(['检查点','工程帧','片内采样位','延迟采样数','窗口相关系数'])
        writer.writerows(checks)
    check(meta['max_abs_lag_samples']<=1 and meta['min_correlation']>.94,meta)
    out.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(movie,meta['seconds'],meta['sync_points'],'lag',meta['max_abs_lag_samples'],'ncc',meta['min_correlation'],meta['ebu'])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('movie',type=Path)
    p.add_argument('report',type=Path,help='Output JSON. Matching .tsv lists lag by cue.')
    p.add_argument('--mix',type=Path,default=ROOT/'sound/Mix.wav')
    p.add_argument('--range',nargs=2,type=int,default=(1,len(takes)))
    p.add_argument('--width',type=int,choices=(960,1920),default=1920)
    p.add_argument('--stems',action='store_true')
    d=p.parse_args()
    check(d.report.suffix=='.json' and 1<=d.range[0]<=d.range[1]<=len(takes),'range/report')
    checkfilm(d.movie,d.mix,d.report,*d.range,d.width,d.mix.with_name('cues.tsv'),d.stems)
