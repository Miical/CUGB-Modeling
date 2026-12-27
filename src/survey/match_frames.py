"""Check each decoded video frame and save a compact per-shot audit trail.

To check from the two delivered MP4s, with no render cache:
  python3 -B src/survey/match_frames.py CUGB-Tour.mp4 --check docs/verification/main.tsv
  python3 -B src/survey/match_frames.py CUGB-Tour-Clean.mp4 --check docs/verification/clean.tsv
--clips compares against all accepted individual shots (001.mp4 etc).
A shot hash is SHA-256 of its concatenated lowercase ASCII frame digests,
no separators. Audio, timestamps and subtitles have separate checks.
"""
from pathlib import Path
from hashlib import sha256
import argparse,csv,subprocess
ROOT=Path(__file__).resolve().parents[2]
def digest_file(p):
    h=sha256()
    with p.open('rb')as f:
        for part in iter(lambda:f.read(2097152),b''):h.update(part)
    return h.hexdigest()
def digest(seq):return sha256(''.join(seq).encode('ascii')).hexdigest()
def read_pictures(movie):
    lines=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-err_detect','explode',
         '-threads','5','-i',str(movie),'-map','0:v:0','-an','-sn','-dn','-vsync','0',
         '-pix_fmt','yuv420p','-threads','2','-f','framehash','-hash','sha256','-'],text=True)
    items=[line.split(',')for line in lines.splitlines()if line and not line.startswith('#')]
    if not items or len(set(int(r[4]) for r in items))!=1:raise ValueError(movie)
    return [r[5].strip() for r in items],int(items[0][4])
def read_rows(path):
    with path.open(encoding='utf-8',newline='')as f:return list(csv.reader(f,delimiter='\t'))
def verify(d):
    movie,size=read_pictures(d.movie)
    shots=read_rows(d.table)[1:]
    rows=[['镜号','首帧','末帧','帧数','单帧YUV字节数','全片区间解码SHA256','独立分镜解码SHA256','独立分镜文件SHA256']]
    if d.check:expect=read_rows(d.check)
    end=0
    for i,(span,key,*_)in enumerate(shots,1):
        a,b=map(int,span.split('–'))
        portion=movie[a-1:b]
        if int(key)!=i or len(portion)!=b-a+1 or b<a or a!=end+1:raise ValueError((key,span))
        end=b
        brief=[key,str(a),str(b),str(b-a+1),str(size),digest(portion)]
        if d.check:
            known=expect[i]
            if known[:6]!=brief or known[6]!=brief[5]:raise ValueError(f'Unmatched interval {key} {span}')
        if d.clips:
            source=d.clips/f'{i:03}.mp4'
            single,length=read_pictures(source)
            if size!=length or portion!=single:raise ValueError(f'Unmatched decoded frames, {source} {span}')
            brief.extend([digest(single),digest_file(source)])
            if d.check and known!=brief:raise ValueError(f'Unmatched shot file {key}')
        rows.append(brief)
    if len(movie)!=end or (d.check and len(expect)!=len(rows)):raise ValueError('Length differs')
    if d.write:
        d.write.parent.mkdir(parents=True,exist_ok=True)
        with d.write.open('w',newline='',encoding='utf-8')as f:
            csv.writer(f,delimiter='\t',lineterminator='\n').writerows(rows)
    print(d.movie.name,'decoded yuv420p',len(movie),'pictures',len(shots),'shots',
          'sha256',digest(movie),'against clips',bool(d.clips),'against report',bool(d.check),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('movie',type=Path)
    p.add_argument('--table',type=Path,default=ROOT/'docs/shots.tsv')
    p.add_argument('--clips',type=Path)
    p.add_argument('--check',type=Path)
    p.add_argument('--write',type=Path)
    cfg=p.parse_args()
    if not (cfg.clips or cfg.check) or (cfg.write and not cfg.clips):p.error('Need --clips for --write or an existing --check table')
    if cfg.write and cfg.write.exists():p.error('Please choose a new output file')
    verify(cfg)
