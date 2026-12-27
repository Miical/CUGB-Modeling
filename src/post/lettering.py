"""地名字幕。文本表使用 Blender 的帧号，首尾均包含。Pillow + NumPy。
The film itself uses raster lettering on the image before RGB→BT.709.
The accompanying SRT is a plain text alternative without placement.
"""
from dataclasses import dataclass
from pathlib import Path
import csv
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
FACE=ROOT/'data/fonts/NotoSansCJKsc-Medium.otf'
DATA=ROOT/'docs/post/places.tsv'
FPS=24
@dataclass(frozen=True)
class Note:
    first:int
    last:int
    anchor:str
    title:str
    body:str
    ids:str
    sources:str
    def opacity(self,f):
        if not self.first<=f<=self.last:return 0.
        fade=min(10,(self.last-self.first+1)//7)
        u=min(1.,(f-self.first+.5)/fade,(self.last-f+.5)/fade)
        return u*u*(3.-2.*u)
    @property
    def phrase(self):
        return self.title+('\n'+self.body if self.body else '')
def load(path=DATA):
    with Path(path).open(encoding='utf-8') as f:
        r=csv.reader(f,delimiter='\t');next(r)
        rows=[Note(int(a),int(b),*other) for a,b,*other in r]
    for i,o in enumerate(rows):
        assert o.anchor in ['LB','RB','LT','RT'] and o.title and o.sources,o
        assert o.last-o.first+1>=36,(o,'short title')
        assert i==0 or rows[i-1].first<=o.first
        for other in rows[:i]:
            assert o.first>other.last or other.anchor!=o.anchor,(other,o)
    return rows
def srt(rows,dest):
    def tc(n):
        ms=round(n*1000/FPS)
        sec,m=divmod(ms,1000);mins,s=divmod(sec,60);h,mn=divmod(mins,60)
        return f'{h:02d}:{mn:02d}:{s:02d},{m:03d}'
    points=sorted(set([k for o in rows for k in (o.first-1,o.last)]))
    blocks=[]
    for a,b in zip(points,points[1:]):
        phrases=[o.phrase.replace('\n','  ') for o in rows if o.first-1<=a<o.last]
        if phrases:blocks.append(str(len(blocks)+1)+'\n'+tc(a)+' --> '+tc(b)+'\n'+'\n'.join(phrases))
    Path(dest).write_text('\n\n'.join(blocks)+'\n',encoding='utf-8')
@lru_cache(maxsize=8)
def font(size):return ImageFont.truetype(str(FACE),size*3)
def advances(s,size,tracking):
    f=font(size)
    return [f.getlength(c)/3.+tracking for c in s]
def ink(d,s,x,y,size,tracking,color):
    for c,a in zip(s,advances(s,size,tracking)):
        d.text((round(x*3),round(y*3)),c,font=font(size),fill=color,anchor='lm')
        x+=a

@lru_cache(maxsize=12)
def plate(note,width=1920):
    """Local density and contact shadow stay fixed through an exposure change.
    Both title and body are aligned to the inner edge of one crystal facet.
    """
    right=note.anchor[0]=='R'
    top=note.anchor[1]=='T'
    a,b=note.title,note.body
    main,second=(43,30)
    w1=sum(advances(a,main,2.25))
    w2=sum(advances(b,second,1.3))
    length=int(np.ceil(max(w1,w2)))
    assert length<696,note
    # One tight alpha tile, rendered at 3x then reduced once.
    lead=120;left=lead+38
    W=left+length+255
    H=352
    y=130 if top else (214 if b else 254)
    text=Image.new('RGBA',(3*W,3*H))
    d=ImageDraw.Draw(text)
    warm=(255,251,239,255)
    detail=(255,249,234,255)
    x=W-left-length if right else left
    def path(xy,w,col):
        d.line([(round(px*3),round(py*3)) for px,py in xy],fill=col,width=round(3*w),joint='curve')
    side=W-lead-11 if right else lead+11
    gold=(255,214,143,255)
    path([(side,y-21),(side+10,y-6),(side,y+12),(side-10,y-6),(side,y-21)],2.2,gold)
    path([(side-10,y-6),(side+10,y-6)],1.6,gold)
    path([(side,y-21),(side+3,y-6),(side,y+11)],1.5,gold)
    if b:path([(side,y+19),(side,y+57)],1.9,gold)
    ink(d,a,x+(length-w1 if right else 0),y-4,main,2.25,warm)
    if b:ink(d,b,x+(length-w2 if right else 0),y+52,second,1.3,detail)
    ref=text.resize((W,H),Image.Resampling.LANCZOS if hasattr(Image,'Resampling') else Image.LANCZOS)
    # The graduated field reaches the nearest margins. The outer edge on
    # the picture side should terminate smoothly even on a white wall.
    yy,xx=np.ogrid[:H,:W];xx=W-1-xx if right else xx
    def soften(r):
        q=np.clip(r,0.,1.)
        return 1.-q*q*(3.-2.*q)
    density=.616*soften((xx-(left+length-14))/260.)*soften(np.maximum((y-24-yy)/(220. if top else y-25.),(yy-y-(65 if b else 19))/(H-y-(67 if b else 21) if top else 200.)))
    film=Image.new('RGBA',(W,H),(5,13,22,0))
    film.putalpha(Image.fromarray(np.rint(density*255).astype('uint8')))
    shadow=Image.new('RGBA',(W,H),(8,6,4,0))
    shadow.putalpha(ref.getchannel('A').filter(ImageFilter.GaussianBlur(2.6)).point(lambda v:int(.78*v)))
    film.alpha_composite(shadow,(0,2))
    film.alpha_composite(ref)
    if width!=1920:film=film.resize((round(W*width/1920),round(H*width/1920)),Image.LANCZOS)
    return film,(width-film.width if right else 0,0 if top else width*9//16-film.height)
def burn(img,rows,f):
    for note in rows:
        alpha=note.opacity(f)
        if alpha>0.:
            tile,xy=plate(note,img.width)
            mask=tile.getchannel('A')
            if alpha<1:mask=mask.point(lambda v:round(v*alpha))
            img.paste(tile,xy,mask)
    return img
