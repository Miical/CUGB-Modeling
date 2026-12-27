"""Optional rebuild for two original wayfinding graphics. Run with Pillow outside Blender."""
from pathlib import Path
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFont
here=Path(__file__).resolve().parent.parent/'data'
font=str(here/'fonts/NotoSansCJKsc-Medium.otf')
def heart(x,y,w,h):
    return [(x+.5*w*sin(a)**3,y-.035*h*(13*cos(a)-5*cos(a*2)-2*cos(a*3)-cos(a*4)+2)) for a in (k*pi/100 for k in range(201))]
def line(s,x,y,w,h,color):
    f=ImageFont.truetype(font,430)
    buff=Image.new('L',(len(s)*model,730))
    ImageDraw.Draw(buff).text((28,-41),s,255,font=f)
    buff=buff.crop(buff.getbbox()).resize((w,h),Image.LANCZOS)
    img.paste(color,(x,y,x+w,y+h),buff)
model=523
for year in [0,2022]:
    img=Image.new('RGB',(4096,896),'#edc79c')
    d=ImageDraw.Draw(img)
    red='#b51d17';deep='#971810'
    for j in [0,1]:
        for k,color in enumerate(['#faac55','#d94d2d',red,deep]):
            pts=[]
            for i in range(121):
                x=i*8
                h=244+76*k+66*sin(x*.009+k*.49)-186*sin(x*.0051+.1)-x*.363
                pts.append((x,896-h) if not j else (4096-x,h))
            d.polygon(pts+([(0,896)] if not j else [(4096,0)]),color)
    line('我爱你北地',1096,66,1796,278,red)
    line('I',1264,502,54,309,deep)
    for yy in [502,785]:d.rectangle((1198,yy,1383,yy+25),fill=deep)
    line('C U G B',1879,502,1096,311,deep)
    d.polygon(heart(1609,666,358,337),red)
    for n,col in enumerate(['#dd7029','#e2a51a','#952858']):
        x=584+n*49
        d.polygon([(x,349),(x+173,83),(x+312,277),(x+259,250),(x+165,162),(x+51,356)],col)
    if year:
        line('1952 – 2022',2958,292,527,84,deep)
    img.save(here/('steps%d.png'%year),optimize=True)
