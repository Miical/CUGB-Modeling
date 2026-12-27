"""Decode a titled film with audio, measure motion and make cut sheets.

Usage: python3 -B src/survey/flow.py MP4 DIRECTORY TABLE [--live] [--range FIRST LAST]
A range is valid only for a movie trimmed to those complete shots.
Numbers are approximate pixels per frame at 1920x1080. Positive axes point
right and down. The main field excludes the bottom fifth for most captions.
Rows are the destination frames of pairs, including within the continuous
flight across camera changes. Deliberate cuts have no flow across the cut.
Use the sheets to inspect subject position and visual attention manually.
"""
import csv,cv2,numpy as np,sys,subprocess,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from survey.motion import tile,save
cv2.setNumThreads(1)
movie,path,table=sys.argv[1:4]
path=Path(path);path.mkdir(exist_ok=True,parents=True)
with open(table,encoding='utf-8')as f:shots=[(int(k),*map(int,span.split('–')))for span,k,*_ in list(csv.reader(f,delimiter='\t'))[1:]]
if '--range' in sys.argv:
 i=sys.argv.index('--range')
 a,b=map(int,sys.argv[i+1:i+3])
 shots=shots[a-1:b]
offset=shots[0][1]-1
cmd=['ffmpeg','-v','error','-xerror','-nostdin','-threads','3']
if '--live'in sys.argv:cmd+=['-re']
cmd+=['-i',str(movie),'-map','0:v','-filter_threads','1','-vf','scale=480:270:flags=lanczos','-pix_fmt','bgr24','-vsync','0','-f','rawvideo','pipe:1','-map','0:a','-f','null','-']
proc=subprocess.Popen(cmd,stdout=subprocess.PIPE)
t0=time.monotonic()
def value(x):
 return np.round(np.asarray(x,dtype=float),2).tolist()
out=open(path/'flow.tsv','w')
print('shot frame Y x y p50 p90 centreX centreY right left bottom top'.replace(' ','\t'),file=out)
last=[];sheet=[]
for k,l,r in shots:
 first=[];end=[];line=[]
 preview=[]
 for f in range(l,r+1):
    im=np.frombuffer(proc.stdout.read(480*270*3),np.uint8).reshape(270,480,3)
    if f in [l,l+5,l+11]:first.append(tile(im,f,202))
    if f in [r-11,r-5,r]:end.append(tile(im,f,202))
    if f in set(np.rint(np.linspace(l,r,7)).astype(int)):preview.append(tile(im,f,190))
    b=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    if f>l or (f>offset+1 and k in (2,3,4)):
        flow=cv2.calcOpticalFlowFarneback(a,b,None,.52,4,19,3,5,1.2,0)[9:-9:5,16:-16:5,:]*4
        # Mask text near the bottom corners.
        u=flow[:41].reshape(-1,2)
        v=flow[13:38,23:67].reshape(-1,2)
        line.append([k,f,round(b.mean(),1),*value(np.median(u,axis=0)),*value(np.percentile(np.linalg.norm(u,axis=1),[50,90])),
             *value(np.median(v,axis=0)),*value([np.median(flow[:,66:,0]),np.median(flow[:,:24,0]),np.median(flow[29:42,:,1]),np.median(flow[:15,:,1])])])
    a=b
 for v in line:print(*v,sep='\t',file=out)
 out.flush()
 if last:
    sheet.append(np.hstack(last+first))
    if len(sheet)==6 or k==shots[-1][0]:
        save(path/f'cut{k-len(sheet):02d}.jpg',np.vstack(sheet));sheet=[]
 last=end
 save(path/f'shot{k:02}.jpg',np.hstack(preview))
 print(k,r,round(time.monotonic()-t0,2),round((r-offset)/24,2),flush=True)
assert not proc.stdout.read(1)and proc.wait()==0
out.close()
print('PASS',r-offset,time.monotonic()-t0)
