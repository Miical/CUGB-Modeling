"""Audit displayed RGB after limited-range BT.709 H.264 compression.
This compares frame-wide averages. Unlike the optical pass, video compression,
chroma subsampling and the title cards can change individual pixels freely.
"""
import argparse,subprocess,json,csv,itertools,hashlib
from pathlib import Path
import numpy as np,cv2
cv2.setNumThreads(1)
ROOT=Path(__file__).resolve().parents[2]
def digest(p):
    h=hashlib.sha256()
    with p.open('rb')as stream:
        for a in iter(lambda:stream.read(1048576),b''):h.update(a)
    return h.hexdigest()
def probe(file):
    cmd=['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'stream=width,height,pix_fmt,codec_name,color_range,color_space,color_transfer,color_primaries,nb_frames',
        '-of','json',str(file)]
    s=json.loads(subprocess.check_output(cmd))['streams'][0]
    if (s['width'],s['height'],s['pix_fmt'],s['codec_name'])!=(1920,1080,'yuv420p','h264'):
        raise ValueError('Expected 1080p AVC 4:2:0')
    if s['color_range']!='tv' or {s['color_'+v]for v in ('space','primaries','transfer')}!={'bt709'}:
        raise ValueError('Different colour space')
    return s

def screen(file):
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-err_detect','explode',
         '-threads','5','-i',str(file),'-map','0:v:0','-an','-filter_threads','3',
         '-vf','scale=1920:1080:flags=bicubic+full_chroma_int+accurate_rnd:in_range=tv:out_range=full:in_color_matrix=bt709',
         '-pix_fmt','rgb24','-vsync','0','-f','rawvideo','-']
    size=1080*1920*3
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as job:
        while True:
            frame=job.stdout.read(size)
            if not frame:break
            if len(frame)!=size:raise ValueError('Incomplete picture')
            r,g,b=cv2.split(np.frombuffer(frame,np.uint8).reshape(1080,1920,3))
            y=.2126*cv2.mean(r)[0]+.7152*cv2.mean(g)[0]+.0722*cv2.mean(b)[0]
            lo=cv2.min(r,cv2.min(g,b));hi=cv2.max(r,cv2.max(g,b))
            spread=cv2.mean(hi-lo)[0]
            yield (round(y,6),round(spread,6),int((hi==0).sum()),int((lo==255).sum()))
        job.stdout.close()
        if job.wait():raise RuntimeError('Decode failed')

def inspect(file,table,out):
    data=probe(file)
    print('DISPLAY',file,data,flush=True)
    n=int(data['nb_frames'])
    if table.suffix=='.json':
        rows=json.loads(table.read_text())['weather']
    else:
        with table.open(encoding='utf8')as fp:rows=list(csv.reader(fp,delimiter='\t'))[1:]
    if len(rows)!=n:raise ValueError('Frame count')
    a=[]
    for j,(raw,display) in enumerate(itertools.zip_longest(rows,screen(file)),1):
        if not raw or not display:raise ValueError('Mismatched number of decoded pictures')
        f,y0,y1,c0,c1,_=map(float,raw)
        a.append([int(f),*display,round(display[0]-y1,6),round(display[1]-c1,6)])
        if j%1000==0:print(j,flush=True)
    with out.with_suffix('.tsv').open('w',encoding='utf8',newline='') as fp:
        wr=csv.writer(fp,delimiter='\t',lineterminator='\n')
        wr.writerow('帧 解码亮度 解码RGB极差 纯黑像素 纯白像素 亮度差 极差差值'.split())
        wr.writerows(a)
    s=np.array(a);t=np.array(rows,dtype='f8')
    def m(c):return [round(float(v),6) for v in c.mean(axis=0)]
    result=dict(sha256=digest(file),source_table=digest(table),stream=data,frames=n,
        columns=['Mean Rec.709 luma, 0 to 255','Mean absolute RGB range, 0 to 255'],
        original=m(t[:,[1,3]]),pre_encode=m(t[:,[2,4]]),decoded=m(s[:,[1,2]]),
        max_abs_mean_difference=np.abs(s[:,5:]).max(axis=0).round(6).tolist(),
        all_channels_zero=int(s[:,3].sum()),all_channels_full=int(s[:,4].sum()),
        total_pixels=1920*1080*n)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(result,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('film',type=Path)
    p.add_argument('dest',type=Path)
    p.add_argument('--weather',type=Path,default=ROOT/'docs/verification/weather.tsv')
    a=p.parse_args()
    inspect(a.film,a.weather,a.dest)
