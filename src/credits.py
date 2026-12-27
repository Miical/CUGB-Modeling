"""Optional generation of the film's two original transparent overlays.
Uses only the fonts supplied in the data directory and Pillow. No footage.
"""
from pathlib import Path
from cugb_meta import AUTHOR
from math import exp,cos,sin,pi
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=Path(__file__).resolve().parents[1]/'data'
K=2
W=1920*K;H=1080*K
def canvas():
    return Image.new('RGBA',(W,H))
def ink(target,pos,body,size,tint,font='NotoSansCJKsc-Medium.otf',spacing=0):
    x,y=[v*K for v in pos]
    f=ImageFont.truetype(str(ROOT/'fonts'/font),round(size*K))
    parts=list(body) if spacing else [body]
    d=ImageDraw.Draw(target)
    for g in parts:
        d.text((round(x),round(y)),g,tint,font=f,anchor='ls')
        x+=d.textlength(g,font=f)+spacing*K
    return x/K
def stroke(target,pts,tint,width=1):
    ImageDraw.Draw(target).line([(round(x*K),round(y*K)) for x,y in pts],
                                 tint,width=round(width*K),joint='curve')
def signature(layer,x,baseline,tint,rule):
    # The byline is a smaller continuation of the campus line. Noto's
    # Latin cap height is shorter than its CJK em. Align the visible ink.
    ink(layer,(x,baseline-1.5),'作者',25,tint,spacing=4)
    stroke(layer,[(x+76,baseline-21),(x+76,baseline)],rule,2)
    return ink(layer,(x+98,baseline),AUTHOR,28,tint,spacing=1.2)

def title():
    layer=canvas()
    ivory='#fff8e1';red='#a12f0e'
    # Use the same brush as the heading in the field book. The written
    # baseline and ink size vary slightly from character to character.
    for g,x,y,w in zip('去往山河的路',(91,211,315,429,559,648),
                            (165,151,164,161,152,168),(114,99,121,134,82,131)):
        ink(layer,(x,y),g,w,ivory,'MaShanZheng.ttf')
    # Small red two-character field stamp.
    d=ImageDraw.Draw(layer)
    d.rounded_rectangle((795*K,73*K,841*K,161*K),radius=4*K,fill=red)
    d.rounded_rectangle((798*K,76*K,838*K,158*K),radius=3*K,outline='#e3875e',width=K)
    for y,g in ((109,'北'),(147,'地')):
        ink(layer,(800,y),g,36,'#fff3d8','MaShanZheng.ttf')
    ink(layer,(107,223),'中国地质大学（北京）',30,'#fffeeb',spacing=4.)
    stroke(layer,[(482,198),(482,224)],'#ffc569',2.)
    ink(layer,(522,222),'学院路二十九号',28,'#fffeeb',spacing=10.)
    signature(layer,107,279,'#fffeeb','#ffc569')
    # Burn down a broad area of sky, feathering past the calligraphy.
    alpha=layer.getchannel('A')
    mask=Image.new('L',layer.size)
    d=ImageDraw.Draw(mask)
    d.rounded_rectangle((-290*K,-290*K,945*K,317*K),radius=162*K,fill=226)
    # Feather the name into the existing shade over the skyline.
    d.rounded_rectangle((-135*K,66*K,519*K,373*K),radius=91*K,fill=238)
    soft=mask.filter(ImageFilter.GaussianBlur(115*K))
    contour=alpha.filter(ImageFilter.GaussianBlur(5*K)).point(lambda x:min(138,round(x*1.245)))
    def plate(channel):
        z=Image.new('RGBA',layer.size,(12,27,44))
        z.putalpha(channel)
        return z
    back=Image.alpha_composite(plate(soft),plate(contour))
    Image.alpha_composite(back,layer).save(ROOT/'title.png',optimize=True)
def credits():
    bg=canvas()
    # Full-width feather. The city remains visible through the lower field.
    d=ImageDraw.Draw(bg)
    for y in range(679*K,H):
        a=min(1,(y/K-679)/350)
        d.line((0,y,W,y),fill=(3,9,19,round(201*a*a*(3-2*a))))
    layer=canvas()
    gold='#fcb957';white='#fffcf6';cool='#e1ebf6'
    stroke(layer,[(98,860),(136,860)],gold,4)
    ink(layer,(150,870),'去往山河的路',37,white,'MaShanZheng.ttf',1.24)
    ink(layer,(442,868),'中国地质大学（北京）学院路校区三维重建',21,cool,spacing=.52)
    # Right-align the outer edge with the opposite 98 px margin.
    signature(layer,1640,868,cool,gold)
    for i,line in enumerate([
        '© OpenStreetMap contributors    ·    ODbL 1.0    ·    openstreetmap.org/copyright',
        '3D-GloBFP    ·    Che et al.    ·    CC BY 4.0    ·    简化与估高    ·    doi.org/10.5194/essd-16-5357-2024',
        'Mapzen Terrain Tiles / Skadi    ·    SRTM data courtesy of the U.S. Geological Survey.'
        ]):
        ink(layer,(99,915+35*i),line,22,cool)
    Image.alpha_composite(bg,layer).save(ROOT/'credits.png',optimize=True)
if __name__=='__main__':
    title();credits()
