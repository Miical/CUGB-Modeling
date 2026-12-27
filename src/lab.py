"""The white laboratory tucked between the research building and 学19.

The OSM building layer omits it. P045f,r and P046l locate the face,
R433_005 clarifies both tiers of windows, the rhythm of the panel joints,
the safety mesh and lettering. See also R229, R443 and R445.
"""
from civic import *
from sport import wire
import park
def front():
    # Three registers of light, two storeys. The workshop is double-height.
    base(0,12.016,.084,16.784,24.031,10.734,'白楼粉刷')
    base(0,11.992,.014,16.888,24.163,.734,'石灰')
    for x in [-5.148,5.148]:box(x,-.089,5.448,.393,.262,9.977,'白楼粉刷')
    for z in [3.934,7.775,9.742]:box(0,-.111,z,14.31,.238,.342,'白楼粉刷')
    for z in [1.993,5.719,8.841]:
        height=3.262 if z<4 else (3.289 if z<7 else 1.394)
        for q,n,w in [(-4.734,2,1.321),(0,7,7.131),(4.734,2,1.321)]:
            if z==5.719 and not q:continue
            box(q,-.101,z,w+.064,.219,height+.1,'深铝')
            for j in range(n):
                x=q+w*((j+.5)/n-.5)
                box(x,-.209,z,w/n-.036,.047,height-.09,'玻1' if z<7 else '玻4')
                box(x-.5*w/n,-.233,z,.052,.083,height+.114,'铝边')
                if z<7:
                    for dz in [-.002,.726]:
                        box(x,-.267,z+dz,w/n,.086,.051,'铝边')
            if z<4 or z>8:
                wire(q-w*.5,-.318,q+w*.5,-.318,z-height*.5,height,.125,.006,'铝边')
            box(q+w/2,-.25,z,.046,.082,height+.056,'铝边')
            for s in [-1,1]:
                box(q,-.239,z+s*height/2,w+.17,.21,.081,'铝边')
    base(0,-.085,4.103,7.602,.227,3.339,'白楼乳白')
    box(0,-.242,7.425,7.677,.254,.261,'灰白')
    text('地质超深钻探技术',0,-.244,6.201,6.878,.602,'门铜',depth=.067,spacing=1.147,bevel=.008)
    text('国家专业实验室',0,-.249,5.176,5.955,.59,'门铜',depth=.067,spacing=1.241,bevel=.008)
    for x in [-7.142,7.147]:
        pole(x,-.153,.166,10.588,.081,'银灰')
        box(x,-.157,9.461,.283,.246,.238,'铅灰')
        for z in [1.091,3.845,6.552,8.985]:
            box(x,-.121,z,.219,.268,.09,'深铝')
    for s in (-1,1):
        curve('小白楼 · 檐下缆线',[(s*7.161,-.278,9.447),(s*7.824,-.759,7.544),(s*8.126,-.423,6.748),
                                     (s*8.413,-.212,6.439),(s*8.459,1.784,6.061)],.019,'铁艺')
    flush('小白楼 · 防护网、横向高窗与旧金字')
    for s in (-1,1):
        p,B=frames(8.398*s,12.021,s*pi/2)
        for r in range(6):
            t=(r-2.5)*3.915
            for f in range(2):
                if r==5 and not f:
                    door(*p(t,.034),.187,2.643,3.009,s*pi/2,4,'铅灰')
                    B(t,.741,3.472,3.689,1.488,.287,'水泥')
                elif r not in (0,1) or s<0:
                    window(*p(t,.044),2.263+4.105*f,2.61,2.413,s*pi/2,'guard' if not f else 'band','白铝',detail=1,embed=0.123)
                if not f and r in [2,3,4]:window(*p(t,.051),8.811,3.277,1.385,s*pi/2,detail=1,embed=0.123)
            if r%2==1:
                put(units['small'],(*p(t-1.413,.287),4.337),s*pi/2)
                pole(*p(t+1.771,.119),.126,10.627,.064,'灰白')
    door(0,24.046,.188,4.853,3.587,pi,4,'灰白')
    for i in range(-2,3):
        for f in range(3):
            if not f and not i:continue
            window(i*3.242,24.051,2.104+3.437*f,2.479,1.864,pi,'guard' if not f else 'normal',embed=0.123)
    roof(0,12.021,10.812,16.782,24.058,0)
    for i in [-1,1]:
        put(units['hvac1'],(i*4.694,21.027,10.867))
        for j in range(6):
            y=3.24+3.398*j
            box(i*3.651,y,10.922,3.446,1.138,.273,'铝窗')
            box(i*3.651,y,11.068,3.289,1.016,.057,'玻1')
    flush('小白楼 · 推定侧背立面和采光屋面')
def build():
    init();park.init()
    seed('小白楼')
    grid('白楼粉刷','f0eede','e8e8e1','a7a499',2.072,2.579,.016,.529,vertical=True)
    mat('白楼乳白','f4f1e6',.511,grain=(9,.071,.001))
    collection('02 · 教学与科研/小白楼')
    with place('小白楼 · 地质超深钻探技术国家专业实验室',131.456,135.937,-.008)as ob:
        ob['依据']='R433_005、P045–046。学十九东、科研楼西。楼层据 R229，层高和背面推定。'
        ob['题字']='按照片保留旧铭牌，全名见 R443、R445。牌名与现机构名称各有年代。'
        front()
    collection('06 · 植物/求真路小白楼')
    with place('实习室南侧 · 柳树及绿篱'):
        slab(131.514,132.128,.183,17.194,7.135,.195,'水泥')
        slab(131.514,132.128,.189,16.931,6.831,.114,'草坪')
        slab(131.488,135.631,.213,16.943,.732,.167,'旧道')
        flush('柳下草坪')
        tree('垂柳',124.771,131.418,14.708,.938,.187)
        for x in [124.736,130.441,135.649]:
            for j in range(4):shrub(x+u(-1.221,1.133),133.952+u(-.435,.42),u(.292,.511),u(.464,.822),.179)
        hedge(123.417,129.216,139.481,129.216,.981,.877,.19)
        hedge(139.522,129.232,139.522,135.287,.935,.871,.19)
        park.beacon(123.018,128.997)
        lots.cycles(123.822,124.413,8,0,z=.123)
