"""East and west athletic fields. Coordinates in metres, Z up."""
from craft import *
from materials import mat,grid,new
from botany import tree
from understory import hedge,shrub
from lighting import practical

assets={}
def init():
    if '田径场' in mats:return
    for name,c in [('田径场','b96350'),('跑直道','b66252'),('跑弯道','bd6552'),('区外','bb6350'),('塑胶红','9c5345'),
            ('球场绿','5a8275'),('西场','67854f'),('西场浅','6a8752'),('东场','53804c'),('东场深','497545'),('绒面','59834c'),
            ('练习蓝','598fca'),('训练浅蓝','78bbdf'),('罩布红','9f3742'),('跑道线','dec8b3'),('踏点','cca44c'),
            ('土坑','c6ae7e'),('球场漆','dfdfcf')]:
        matte=name in ('跑直道','跑弯道','西场','西场浅','东场','东场深','绒面')
        mat(name,c,.843 if matte else .73,grain=(28,.287,.009),spec=.163 if matte else .36)
    import stadiumlight
    for j in range(3):
        bright=mat(stadiumlight.label(j),'e6e4da',.221,.154,.013)
        bright.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1.,.928,.842,1.)
    for name,c in [('框绿','294a3d'),('值班绿','26958f'),('网片','263736'),('篮柱','1e4590'),('护套蓝','195eb0'),('东标蓝','3686b8'),('篮圈','e04a26'),('网白','cccdc5'),
            ('网杆蓝','4887b1'),('椅红','b53d33'),('椅蓝','36618b'),('椅黄','e2ac39'),('屋盖','e3dfd1'),('展开膜','f3edda')]:
        mat(name,c,.423,.21,coat=.122)
    # Semi-reflective acrylic board using a transparent mix for visibility.
    m=mat('树脂篮板','86b1bf',.139,.233)
    nt=m.node_tree
    t=new(nt,'BsdfTransparent',340,-82);mixer=new(nt,'MixShader',653,248)
    mixer.inputs[0].default_value=.615
    nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],mixer.inputs[1])
    nt.links.new(t.outputs[0],mixer.inputs[2])
    output=nt.nodes.get('Material Output');output.location=(871,135)
    nt.links.new(mixer.outputs[0],output.inputs[0]);m.diffuse_color=(*m.diffuse_color[:3],.457)

def wire(x,y,X,Y,z,h,spacing=.133,gauge=.0052,m='网片',cross=True):
    # Diamond mesh cut cleanly to all four edges. Flat twine keeps memory low,
    # and avoids any alpha texture or a runtime geometry-node dependency.
    dist=hypot(X-x,Y-y);A=(X-x)/dist;B=(Y-y)/dist
    v=[];f=[]
    def pt(s,t):return (x+s*A,y+s*B,z+t)
    def beam(p,q,r,s):
        i=len(v)
        v.extend((pt(p-gauge,q),pt(p+gauge,q),pt(r+gauge,s),pt(r-gauge,s)))
        f.append((i,i+1,i+2,i+3))
    if cross:
        for s in range(ceil((dist+h)/spacing)):
            a=s*spacing
            i=max(0,a-h);j=min(a,dist)
            if i>=j:continue
            beam(i,a-i,j,a-j);beam(i,h-a+i,j,h-a+j)
    else:
        for i in range(1,round(dist/spacing)):beam(i*spacing,0,i*spacing,h)
        for j in range(1,round(h/spacing)):
            t=j*spacing;i=len(v)
            v.extend((pt(0,t-gauge),pt(dist,t-gauge),pt(dist,t+gauge),pt(0,t+gauge)))
            f.append((i,i+1,i+2,i+3))
    mesh(v,f,m)
def fence(x,y,X,Y,h=3.345,start=.123,m='框绿',size=3.2,spacing=.141,concrete=.0):
    length=hypot(X-x,Y-y)
    n=ceil(length/size);d=length/n;a=atan2(Y-y,X-x)
    key=(round(h,3),m,spacing,concrete)
    if key not in assets:
        flush('体育场 · 构件')
        pole(0,0,0,h+.117,.044,m,8)
        pole(0,0,h+.08,.075,.053,m,8)
        if concrete:box(1.6,0,.5*concrete,3.2,.222,concrete,'石板')
        box(1.6,0,concrete+.074,3.201,.056,.046,m)
        box(1.6,0,h,3.201,.057,.061,m)
        wire(.042,0,3.16,0,concrete+.074,h-.074-concrete,spacing,.0031,m)
        assets[key]=flush('菱格围网 · %.1fm'%h,True)
    for i in range(n):
        put(assets[key],(*off(x,y,a,d*i,0),start),a,(d/3.2,1,1))
    pole(X,Y,start,h+.131,.043,m,8)
def goals():
    for w,h,d in [(7.32,2.44,1.88),(3,2,1.524),(5,2,1.704)]:
        for s in [-1,1]:
            x=s*w*.5
            pole(x,0,0,h,.057,'白铝',10)
            rod((x,0,h),(x,-d*.63,h),.038,'白铝')
            rod((x,0,.043),(x,-d,.043),.038,'白铝')
            rod((x,-d*.63,h),(x,-d,.043),.038,'白铝')
            wire(x,0,x,-d*.74,0,h,.152,.0056,'网白',False)
        for y,z,r in [(0,h,.059),(-d*.63,h,.037),(-d,.043,.04)]:
            rod((-w*.5,y,z),(w*.5,y,z),r,'白铝')
        for j in range(1,18):
            z=h*j/18;y=-d*(1-.37*j/18)
            strip(-w*.5,y,w*.5,y,z,.008,.009,'网白')
        for i in range(1,int(w/.145)):
            x=w*.5-i*.145
            bar((x,-d,.046),(x,-d*.63,h),.009,.008,'网白')
            strip(x,0,x,-d*.63,h,.009,.008,'网白')
        assets[w]=flush('球门 · '+str(w)+'m',True)
def cone(x,y,z):
    box(x,y,z+.021,.295,.29,.064,'橙红')
    pole(x,y,z+.043,.37,.128,'橙红',9,.039)
    pole(x,y,z+.24,.086,.088,'白字',9,.066)
def rectangle(x,y,z,w,d,t=.107,m='球场漆'):
    for k in [-1,1]:
        box(x,y+k*d*.5,z,w+t,t,.002,m)
        box(x+k*w*.5,y,z,t,d-t,.002,m)

def soccer(x,y,z,w,d,b,c=1):
    full=b>5;pw=40.32 if full else w*.648
    dist=16.5 if full else 6.176;th=.121 if full else .089
    depth=5.5 if full else 2.643
    r=9.15 if full else 4.5
    rectangle(x,y,z,w,d,th)
    box(x,y,z,w,th,.002,'球场漆')
    arc(x,y,z+.005,r,th,'球场漆',n=100)
    pole(x,y,z,.005,.171,'球场漆',14)
    for s in (-1,1):
        Y=y+s*d/2;spot=11 if full else 5
        for td,tw in [(dist,pw),(depth,b+depth*2)]:
            box(x,Y-s*td,z,tw+th,th,.003,'球场漆')
            for i in [-1,1]:box(x+i*tw*.5,Y-s*td/2,z,th,td-th,.003,'球场漆')
        pole(x,Y-s*spot,z,.005,.171,'球场漆',14)
        a=acos((dist-spot)/r)
        arc(x,Y-s*spot,z+.003,r,th,'球场漆',-s*pi/2-a,-s*pi/2+a,52)
        put(assets[b],(x,Y,z),pi if s>0 else 0)
        for i in [-1,1]:
            a=atan2(-s,-i)-pi/4
            arc(x+i*w/2,Y,z+.004,1,.107,'球场漆',a,a+pi*.5,13)
    flush('足球 · 罚球区与中圈')

def run_surface(x,y,R0,L,W,D):
    m='跑道线'
    slab(93.19,-147.51,.147,124.54,208.32,.196,'区外')
    slab(x,y,.154,D*2,L,.036,'跑直道')
    for s in (-1,1):
        Y=y+s*L*.5
        pole(x,Y,.14,.013,D,'跑弯道',186)
    for s in (-1,1):
        # Straight sprint extensions, plus separate stagger and relay marks.
        c=x+s*(R0+4*W)
        slab(c,y,.157,8*W,136.494,.018,'跑直道')
        start=0 if s==1 else pi
        Y=y+s*L*.5
        for i in range(9):
            r=R0+W*i;px=x+s*r
            box(px,y,.159,.049,136.493,.005,m)
            arc(x,Y,.162,r,.051,m,start,start+pi,168)
            if i==8:continue
            X=px+s*W*.5
            da=(i*tau*W-.628 if i else 0)/(r+W*.5)
            a=start+da
            strip(*circ(x,Y,r,a),*circ(x,Y,r+W,a),.164,.053,.005,m)
            b=start+pi-.339+.49*da
            strip(*circ(x,Y,r,b),*circ(x,Y,r+W,b),.164,.053,.005,m)
            for j in range(5):
                t=y+s*(L*.5-19.993*j)
                box(X,t,.165,.25,.047,.002,'踏点')
                box(X+.302*s,t,.165,.193,.047,.002,'踏点')
            for u in (-22.19,17.782):
                t=y+s*u
                face([(px+s*.046,t,.165),(px+s*.188,t,.165),(px+s*.046,t+s*.392,.165)],'踏点')
                face([(px+s*.296,t-.224*s,.165),(px+s*.395,t-.224*s,.165),(px+s*.296,t+.261*s,.165)],'篮柱')
            text(str(i+1),X,y+s*41.261,.159,.662,.927,m,pi if s==-1 else 0,.0016,tilt=-pi/2,bevel=.0001)
        for t in (-64.18,-42.195,42.195,57.805,64.18):
            box(c,y+t*s,.163,9.806,.052,.004,m)
        # Gaps in the inside drain at 1 m centres in P117, P118, R159_007.
        for j in range(85):
            slab(x+s*(R0-.305),y+j-42,.158,.071,.456,.018,'玄')
        for j in range(114):
            a=(j+.5)*pi/114+start
            slab(*circ(x,Y,R0-.309,a),.158,.534,.071,.018,'玄',a+pi/2)
    flush('西操场 · 400m 环形道与排水口')

def infield(x,y,L):
    # Rectangular pitch with clipped turf corners. R158_007: red apron
    # continues past the football net. Leave the drains and lane one clear.
    r=36.017;w=35.955
    def end(u):
        return min(54.126,L*.5+sqrt(max(0,r*r-u*u)))
    for i in range(18):
        u0=w*(i/9-1);u1=w*((i+1)/9-1)
        n=10 if i in (0,17) else 1
        p=[(x+u,y+k*end(u)) for k in (-1,1) for j in range(n+1)
           for u in [mix(u0,u1,j/n if k==-1 else 1-j/n)]]
        extrude(p,.14,.034,'西场' if i%2 else '西场浅')
    flush('西操场 · 草场沿弯道内侧收边')
    soccer(x,y,.177,65.82,103.77,7.32)

def throws():
    # R158_007, P118f and P118r. Separate concrete throws with tapered
    # kick boards pointing obliquely toward the field centre.
    for k in (-1,1):
        x=103.54+k*25.39;y=-207.46
        pole(x,y,.132,.037,1.069,'门石',44)
        arc(x,y,.17,1.066,.035,'铅灰',n=51)
        a=pi if k>0 else 0
        a+=.476*k
        for i in range(7):
            aa=a-.524+1.048*i/7
            bar((*circ(x,y,1.061,aa),.202),(*circ(x,y,1.061,aa+1.048/7),.202),.112,.094,'白线')
        for s in (-1,1):
            b=a+s*pi/2
            strip(*circ(x,y,1.056,b),*circ(x,y,1.944,b),.16,.046,.014,'球场漆')
        pole(x-k*1.846,y+2.301,.137,.019,.319,'跑弯道',17)
        arc(x-k*1.846,y+2.301,.157,.315,.012,'烟',n=24)
    flush('西操场 · 投掷圈')

def east_jump():
    # The sand pit runs along the east fence in R158_007, beyond lane 8.
    x=152.917;y=-95.76
    slab(x,y,.164,3.156,7.627,.098,'门石')
    slab(x,y,.169,2.977,7.494,.096,'土坑')
    slab(x,-118.476,.151,1.311,37.988,.021,'跑直道')
    for s in (-1,1):
        slab(x+s*.61,-118.476,.155,.05,37.991,.016,'跑道线')
    slab(x,-101.524,.157,1.227,.211,.017,'白线')
    # A pair of goals parked against the side net beyond the pit.
    for y in (-106.228,-115.882):put(assets[5],(153.72,y,.147),pi/2)
    flush('西操场 · 东侧沙坑与球门')
    # Red wheeled cover visible in R158_007 and R159_007.
    x=123.264;y=-89.411
    for i in (-1,0,1):
        X=x+i*2.892
        for j in (-1,1):
            Y=y+j*1.74
            rod((X-.057,Y,.226),(X+.057,Y,.226),.075,'烟',9)
            box(X,Y,.299,.181,.084,.139,'铅灰')
            bar((X,Y,.319),(X,Y,1.124+.228*(1-abs(i))),.053,.051,'银灰')
    slab(x,y,.392,5.839,3.658,.085,'铝窗')
    for s in (-1,1):
        base(x+1.442*s,y,.376,2.875,3.539,.716,'罩布红')
        bar((x,y,1.332),(x+s*2.892,y,1.076),3.633,.069,'罩布红')
        for j in (-1,1):
            Y=y+j*1.782
            face([(x,Y,1.316),(x+s*2.88,Y,1.054),(x,Y,1.051)],'罩布红')
            bar((x,Y,1.339),(x+s*2.891,Y,1.079),.068,.066,'银灰')
            box(x+1.446*s,Y,.742,2.917,.069,.03,'棕')
    flush('西操场 · 北端器材防护罩')

def track():
    # Two semicircular bends with 1.22 m lanes. The measurement line runs
    # 0.30 m outside the inside curb on lane one. Same centre as life.stadium.
    x=103.621;y=-149.9;R0=36.50;L=84.39;W=1.22;D=R0+W*8
    run_surface(x,y,R0,L,W,D)
    infield(x,y,L)
    for i in range(4):cone(54.486,-116.42+1.98*i,.15)
    throws();east_jump()

def hoop():
    # P069f, P071l, P073f. Curved elbow, bolted plate over the red border,
    # blue sleeve and slim stays above the transparent board.
    base(0,0,-.039,.429,.437,.071,'深蓝')
    pole(0,0,0,2.927,.117,'篮柱',14)
    pole(0,0,.023,2.046,.174,'护套蓝',14)
    pole(0,0,2.047,.053,.179,'深蓝',14,.116)
    for s in (-1,1):
        for j in (-1,1):pole(s*.169,j*.169,.021,.031,.019,'银灰',6)
        box(s*.027,.172,1.049,.017,.023,1.958,'篮柱')
    pts=[(0,.578*(1-cos(t*pi/16)),2.911+.578*sin(t*pi/16))for t in range(9)]
    path(pts,.119,'篮柱',10)
    rod(pts[-1],(0,2.24,3.488),.108,'篮柱',12)
    for s in [-1,1]:
        rod((0,1.21,3.461),(s*.684,2.199,3.121),.042,'篮柱',8)
        bar((.055*s,.782,3.502),(.489*s,1.542,3.945),.039,.039,'深铝')
        bar((.489*s,1.542,3.945),(.713*s,2.226,3.945),.033,.036,'深铝')
        box(s*.89,2.24,3.462,.036,.11,1.109,'铝边')
        box(s*.898,2.302,3.021,.064,.136,.281,'篮柱')
        box(s*.295,2.291,3.311,.047,.039,.47,'白字')
    box(0,2.255,3.437,1.807,.036,1.061,'树脂篮板')
    for z in (2.917,3.958):box(0,2.253,z,1.83,.105,.042,'白铝')
    for z in (3.072,3.542):box(0,2.291,z,.618,.04,.046,'白字')
    # Steel base plate, paired braces and captive clips. The cord mesh
    # stays independent so its twelve attachments are fixed during play.
    box(0,2.288,3.005,.212,.026,.171,'篮圈')
    box(0,2.365,3.038,.155,.169,.038,'篮圈')
    for s in (-1,1):
        bar((.058*s,2.293,2.945),(.058*s,2.436,3.031),.018,.024,'篮圈')
        for h in (2.947,3.065):
            a=s*.082
            rod((a,2.297,h),(a,2.306,h),.014,'深铝',14)
            rod((a,2.306,h),(a,2.318,h),.0106,'银灰',6,soft=False)
    toroid(0,2.663,3.051,.225,.014,'篮圈',n=64,k=10)
    for i in range(12):
        t=i*pi/6
        bend=[(*circ(0,2.663,.223,t+.046*cos(k*pi/6)),3.042-.013*sin(k*pi/6)) for k in range(7)]
        path(bend,.0033,'篮圈',6)
        for s in (-1,1):
            p0=(*circ(0,2.663,.223,i*pi/6),3.046)
            for j in range(1,5):
                p=(*circ(0,2.663,.14+.084*(1-j/4)**2,(i+j*.5*s)*pi/6),3.046-.117*j)
                rod(p0,p,.0037,'网白',4,caps=False)
                p0=p
    return flush('篮球架 · 弯臂玻璃板与球网',True)

def basket(x,y,z,w=15,d=28,blue=False):
    t=.057
    slab(x,y,z,w+.15,d+.14,.033,'球场绿' if not blue else '练习蓝')
    m='球场漆'
    rectangle(x,y,z+.005,w,d,t,m)
    if not blue:pole(x,y,z,.006,1.833,'塑胶红',46)
    box(x,y,z+.008,w,.063,.005,m)
    arc(x,y,z+.01,1.823,.064,m,n=51)
    for s in (-1,1):
        Y=y+s*d*.5;T=Y-5.777*s
        slab(x,Y-s*2.903,z+.003,4.894,5.772,.007,'训练浅蓝' if blue else '塑胶红')
        box(x,T,z+.009,4.965,t,.004,m)
        for k in (-1,1):
            box(x+k*2.46,Y-s*2.895,z+.009,t,5.806,.004,m)
            box(x+k*6.611,Y-s*1.467,z+.009,t,2.934,.004,m)
            for i in range(6):box(x+k*2.501,T+s*(i*.73+.149),z+.009,.15,t,.004,m)
        arc(x,T,z+.012,1.8,t,m,n=56)
        alfa=acos(6.611/6.75)
        arc(x,Y-1.599*s,z+.01,6.75,t,m,pi+alfa if s>0 else alfa,tau-alfa if s>0 else pi-alfa,64)
        arc(x,Y-1.599*s,z+.01,1.25,t,m,pi if s>0 else 0,tau if s>0 else pi,32)
        put(assets['hoop'],(x,Y+1.081*s,z),pi if s==1 else 0)
    flush('篮球场 · 边线和禁区')
from stadiumlight import beams
def floodlight(x,y,h=13.68,a=0,double=False):
    pole(x,y,.103,h,.168,'银灰',12,.084)
    pole(x,y,.107,.662,.277,'铅灰')
    box(x,y,.582,.31,.39,.797,'灰粉刷',a)
    for k in range(2 if double else 1):
        b=a+k*pi
        for p,q,watts,spread,span in beams(x,y,h,b):
            import stadiumlight
            group=stadiumlight.bank(h)
            aim=practical("操场 · 场灯",p,watts*(.67 if group==0 else .788),
                          (1.,.914,.809),.529,q,61.88 if span==143 else spread,span)
            aim.data['操场分路']=group
            aim.data.specular_factor=.31
            aim.data.spot_blend=.883
        for f in (0,1,2):
            box(x,y,h-.663*f,1.767,.074,.093,'拉丝钢',b)
            for i in [-1,1]:
                X,Y=off(x,y,b,i*.497,-.199)
                box(X,Y,h-.663*f,.812,.341,.564,'深铝',b)
                box(*off(X,Y,b,0,-.175),h-.663*f,.73,.072,.517,'银灰',b)
                box(*off(X,Y,b,0,-.221),h-.663*f,.706,.051,.476,stadiumlight.label(group),b)
def net(x,y,z,w,h):
    for i in (-1,1):
        pole(x+i*w/2,y,z,h+.089,.051,'网杆蓝',10)
        pole(x+i*w/2,y,z,.291,.113,'不锈钢')
    strip(x-w/2,y,x+w/2,y,z+h,.041,.059,'白线')
    wire(x-w/2,y,x+w/2,y,z+h-.89,.882,.104,.005,'铁艺',False)
def tennis(x,y,z):
    slab(x,y,z,15.36,35.833,.09,'球场绿')
    rectangle(x,y,z+.005,10.97,23.77,.055)
    rectangle(x,y,z+.007,8.23,23.77,.055)
    rectangle(x,y,z+.009,8.23,12.8,.055)
    box(x,y,z+.011,.062,12.809,.003,'白线')
    net(x,y,z,12.741,1.026)
def volley(x,y,z):
    slab(x,y,z,9.09,18.14,.081,'漆橘')
    rectangle(x,y,z+.006,9,18,.05)
    for i in (-1,0,1):box(x,y+i*3,z+.009,8.98,.055,.004,'白线')
    net(x,y,z,10.337,2.41)
def hoop_light(x,y):
    # P071l & R598_007. A cylindrical lower pole, the thinner green curved
    # strut and a tapered LED head, distinct from the large field floodlights.
    z=8.863
    pole(x,y,.105,4.877,.134,'灰白',14,.103)
    pole(x,y,4.981,z-4.836,.103,'框绿',12,.054)
    for t in (-.765,-.096):
        pole(x,y,4.941+t,.111,.116,'框绿')
    for r in [.618,.768]:
        pts=[(x,y+r*sin(t*pi/20),z-t*.146)for t in range(21)]
        path(pts,.029,'框绿',7)
    for f in [.148,.378,.898]:
        rod((x,y,z-2.92*f),(x,y+.768*sin(f*pi),z-2.92*f),.032,'框绿',7)
    rod((x,y+.153,z-.074),(x,y-1.494,z+.306),.053,'框绿',9)
    rod((x,y-1.373,z+.242),(x,y-2.061,z+.362),.114,'灰白',11,.027)
    box(x,y-1.66,z+.188,.177,.483,.042,'冷灯')
    practical('篮球场 · 弧形灯',(x,y-1.698,z+.162),1296,(.947,.966,1),.298,(x,y-11.755,.268),98,24)
def mast(x,y,h):
    # Small equipment box and downward-facing lamp visible against the sky
    # from the path. P069f, P075f, P076f, R158_007.
    pole(x,y,.104,h,.062,'框绿',9)
    box(x,y-.02,h-.927,.374,.312,.571,'灰面')
    box(x,y+.115,h-.941,.326,.087,.489,'灰白')
    bar((x,y,h-.317),(x,y-.396,h-.317),.054,.05,'铝窗')
    bar((x,y-.306,h-.293),(x,y-.543,h-.372),.105,.103,'白铝')
    box(x,y-.294,h-.332,.144,.176,.098,'白铝')
    pole(x,y,h-.007,.071,.078,'铅灰')

def main_hoops_gate():
    # P073f sees the closed double gate, a slender wicket beside the
    # meeting stile, a pair of wheels, and no concrete sill on the path.
    left,right=203.194,209.605;y=-43.159;h=3.622
    fence(156,y,left,y,h,concrete=.127,spacing=.118)
    fence(right,y,251.33,y,h,concrete=.127,spacing=.118)
    for x in (left,right):
        pole(x,y,.117,h+.124,.084,'框绿',10)
        for z in (.629,2.883):pole(x,y,z,.156,.112,'铅灰',10)
    mid=(left+right)*.5
    netdoor(right-.072,y,mid+.054,y,h+.119,.318,True)
    netdoor(left+.075,y,mid-1.051,y,h+.119,.318)
    netdoor(mid-.054,y,mid-.997,y,2.553,.318,True)
    netdoor(mid-.054,y,mid-.997,y,h+.119,2.657)
    for t in (2.336,.525):pole(mid-1.02,y,t,.101,.077,'银灰')
    box(mid-.143,y+.041,1.197,.07,.084,.149,'深铝')
    flush('篮球场 · 金石坪双扇网门与小门')

def east_edge():
    # R158_007: red groups along the fence and a white cabin against
    # the eastern end, with a short bank of seats immediately to its south.
    for x in (171.311,187.718,223.957,237.345):hoop_light(x,-43.692)
    for x in (156.012,179.682,191.761,221.299,234.271):mast(x,-43.393,4.799)
    for x in (169.697,178.481,184.781,189.822,200.169,213.761,219.293,225.526,235.412,241.583):
        y=-44.075
        for k in (-1,0,1):
            t=x+k*.678
            box(t,y,.594,.616,.454,.134,'椅红')
            bar((t,y+.187,.606),(t,y+.289,1.012),.614,.072,'椅红')
        for t in (.685,-.685):
            base(x+t,y,.124,.103,.411,.423,'不锈钢')
        box(x,y,.503,1.961,.081,.057,'铅灰')
    x=248.847;y=-45.84
    base(x,y,.109,3.344,3.953,2.853,'白涂层')
    base(x,y,.137,3.403,3.982,.328,'铅灰')
    slab(x,y,3.029,3.629,4.174,.189,'深铝')
    for j in (-1,1):
        window(x+j*.466,y-1.983,2.164,.771,.507,0,'plain','白铝','玻4')
    door(x-1.663,y,.192,.981,2.18,-pi/2,1)
    for j in range(4):
        base(250.946-.313*j,-58.289,.129,.331,18.612,1.211-.254*j,'白钢顶')
        box(250.946-.313*j,-58.289,1.344-.254*j,.388,18.617,.06,'铝边')
    for y in (-49.106,-67.313):
        for x in (249.961,250.956):pole(x,y,.14,1.872,.033,'银灰')
        box(250.438,y,1.983,1.135,.041,.063,'银灰')
    for x in (159,201.23,247):floodlight(x,-107.45,10.29,pi,True)
    flush("东篮球场 · 灯具、红色座椅及东端场地房")

def east_fields():
    with place('篮球场 · 东区北端',way=230) as item:
        item['参考']='P069–076、R598_007 与 R158_007，五列两排篮架，北门、灯杆与网栏约形。'
        slab(203.728,-75.57,.151,94.856,64.452,.18,'塑胶红')
        for y in (-60.102,-90.943):
            for x in (173.544,193.862,210.683,226.533,242.071):
                basket(x,y,.172,d=28.21)
        fitness()
        main_hoops_gate()
        fence(251.33,-43.154,251.33,-108.169,4.33,concrete=.198)
        fence(156.004,-43.154,156.004,-107.3,4.33)
        east_edge()
    with place('东操场 · 交错草带及七人球门',way=890):
        x=217.8;y=-163.75
        slab(x,y,.162,66.813,110.95,.216,'东场')
        for i in range(13):
            for j in range(18):
                if (i+j)%2==0:
                    slab(x+(i-6)*5.121,y+(j-8.5)*6.136,.164,5.123,6.137,.017,'东场深')
        soccer(x,y,.169,62.727,103.536,7.32)
        for s in [-1,1]:
            cy=y+s*25.856
            rectangle(x,cy,.174,62.629,50.936,.088)
            arc(x,cy,.176,6.5,.102,'球场漆')
            for i in [-1,1]:
                X=x+i*31.314
                put(assets[5],(X,cy,.176),i*pi/2)
                for j in [-1,1]:
                    box(X-5.56*i,cy+j*12.84,.176,11.06,.093,.002,'球场漆')
                box(X-11.1*i,cy,.176,.096,25.76,.002,'球场漆')
        for s in [-1,1]:
            floodlight(x+s*33,y,15.911,-pi/2*s)
            floodlight(x+s*32.66,y-54.11,14.347,pi-.43*s)
        fence(251.314,-108.13,251.314,-219.777,5.775,spacing=.208)
        fence(251.314,-219.716,184.3,-219.716,5.775,spacing=.208)
    with place('小足球场 · 五人制',way=891):
        fence(182.862,-108.14,251.329,-108.14,4.36,spacing=.162)
        slab(170.148,-130.725,.158,27.676,45.13,.174,'绒面')
        soccer(170.128,-130.579,.164,24.466,39.924,3)
        fence(156.06,-108.14,182.862,-108.14,4.36)
        fence(156.06,-153.34,184.1,-153.34,4.36)
    with place('排球场 · 校内联赛场地',way=892):
        slab(170.312,-189.651,.163,27.791,72.049,.199,'球场绿')
        flush("四片横向排球场地面")
        for i in range(4):
            with place("横向场地",170.09,-162.043-18.243*i,pi/2):volley(0,0,.193)
        for t in (-159.14,-195,-221.6):
            floodlight(155.747,t,11.429,pi/2)
    with place('网球场 · 南端',way=705):
        slab(179.674,-245.6,.147,47.106,39.466,.225,'塑胶红')
        for i in [-1,0,1]:tennis(179.68+15.565*i,-245.689,.175)
        for s in [-1,1]:
            fence(156.31,-245.6+s*19.642,203.25,-245.6+s*19.642,3.41)
            fence(179.786+s*23.56,-265.24,179.786+s*23.56,-226,3.41)
        for v in [171.59,187.665]:
            for j in [-1,1]:floodlight(v,-245.61+j*18.7,10.33,pi/2*(1-j))
def netdoor(x,y,X,Y,h=3.261,z=.213,wheel=False):
    m='框绿'
    for t in (z,h):strip(x,y,X,Y,t,.081,.073,m)
    for p,q in ((x,y),(X,Y)):pole(p,q,z-.035,h-z+.085,.041,m,8)
    wire(x,y,X,Y,z,h-z,.112,.0036,m)
    if wheel:
        pole(X,Y,.237,.147,.073,'烟',9)
        rod((X-.043,Y,.219),(X+.043,Y,.219),.078,'深铝',9)

def desk():
    # P119f. White cabin, dark trim and green aluminium notices.
    x=33.721;y=-62.318;w=3.361;d=2.858;Y=y-d/2
    slab(x,y,.247,w+.104,d+.102,.131,'铅灰')
    base(x,y,.239,w,d,2.716,'白涂层')
    slab(x,y,2.989,w+.348,d+.319,.125,'铅灰')
    for s in (-1,1):
        for k in (-1,1):
            box(x+s*w*.5,y+k*d*.5,1.581,.061,.061,2.726,'铅灰')
        base(x+s*w*.49,y,.239,.106,d,.383,'铅灰')
        base(x,y+s*d*.49,.239,w,.096,.383,'铅灰')
    for X,label in ((x-.667,'失物招领处'),(x+.652,'值班室')):
        box(X,Y-.027,2.593,.937,.063,.306,'值班绿')
        text(label,X,Y-.062,2.593,.781 if X<x else .651,.164,'白字',0,.004,spacing=1.116,bevel=.0003)
    X=x-.667
    window(X,Y,1.786,.992,.981,0,'plain','白铝','玻5')
    box(X,Y-.113,1.718,.948,.129,.093,'白铝')
    box(X,Y-.111,1.478,.064,.119,.405,'白铝')
    box(X-.77,Y-.042,2.041,.223,.113,.312,'灰白')
    box(X-.77,Y-.104,2.062,.138,.025,.133,'玄')
    X=x+.652
    base(X,Y-.077,.237,.851,.114,2.115,'白铝')
    window(X,Y-.128,1.752,.637,.992,0,'plain','白铝','玻3')
    for k in (-1,1):base(X+.348*k,Y-.138,1.108,.053,.08,.211,'铅灰')
    box(X-.317,Y-.168,1.199,.031,.071,.128,'亮钢')
    X=x+w/2
    window(X,y+.086,1.752,1.145,.943,pi/2,'plain','白铝','玻3')
    box(X+.109,y+.086,1.75,.119,.048,.941,'白铝')
    X+=.38
    slab(X,y-.66,1.041,.619,1.356,.063,'水泥')
    for s in (-1,1):
        box(X+.279*s,y-.66,.929,.048,1.253,.169,'灰白')
        for k in (-1,1):base(X+.279*s,y-.66+k*.579,.139,.047,.049,.883,'灰白')
    box(X,y-.66,.93,.581,.062,.155,'灰白')
    pole(X,y+.432,.144,.371,.183,'红漆',13)
    pole(X,y+.432,.209,.21,.188,'白铝',13)
    flush('西操场 · 值班室与失物招领处')

def west_gate():
    # P119 looking west, P120 from the street. The small pair below the
    # notice stays closed. Main gate leaves open in opposite directions.
    x=30.81
    fence(x,-43.461,x,-61.871,3.473,concrete=.161)
    fence(x,-65.11,x,-66.112,3.473)
    fence(x,-71.438,x,-73.244,3.473)
    fence(x,-73.244,34.804,-73.244,3.473)
    for y in (-61.871,-65.11,-66.112,-71.438):
        pole(x,y,.133,3.616,.073,'框绿',9)
        for t in (.468,2.284):pole(x,y,t,.163,.097,'铅灰')
    netdoor(x,-65.042,x,-63.547,2.735)
    netdoor(x,-61.925,x,-63.438,2.735)
    strip(x,-61.894,x,-65.134,2.915,.094,.085,'框绿')
    strip(x,-61.894,x,-65.134,3.622,.094,.085,'框绿')
    box(x,-63.492,3.292,.091,2.781,.614,'深铝')
    box(x+.037,-63.492,3.292,.047,2.633,.509,'玄')
    text('场内禁止吸烟',x+.066,-63.492,3.293,2.018,.271,'红漆',pi/2,.005,bevel=.0005)
    netdoor(x,-66.112,x+2.593,-66.852,3.581,.328,True)
    netdoor(x,-71.438,x-2.541,-70.686,3.581,.328,True)
    slab(32.874,-68.756,.151,4.251,8.698,.157,'塑胶红')
    flush('西操场 · 西北敞门与告示板')
    desk()
    # Orange locker with a shallow sloping shade, against the old bay end.
    x=39.821;y=-61.094
    base(x,y,.135,2.553,.677,2.162,'橙')
    for i in range(5):
        X=x+(i-2)*.48
        for j in range(6):
            box(X,y-.334,.364+j*.351,.456,.042,.331,'白涂层')
            box(X+.144,y-.36,.44+j*.351,.105,.019,.029,'深铝')
        bar((X,y-.61,2.491),(X,y+.268,2.388),.032,.064,'铅灰')
    for s in (-1,1):pole(x+1.208*s,y-.046,.126,2.31,.038,'橙')
    bar((x,y-.651,2.527),(x,y+.306,2.408),2.732,.079,'橙')
    box(x+.48,y-.358,1.776,.284,.048,.112,'深铝')
    flush('西操场 · 橙色储物柜')
    slab(29.024,-52.706,.139,3.467,18.092,.23,'草坪')
    slab(27.259,-52.706,.181,.09,18.106,.214,'门石')
    slab(29.024,-61.774,.181,3.567,.112,.214,'门石')
    flush('入口绿带与矮缘石')
    state=R.getstate()
    hedge(27.531,-44.186,27.531,-61.438,.356,.416,.136,'green')
    hedge(27.591,-61.447,30.621,-61.447,.344,.426,.136,'green')
    R.setstate(state)

def north_practice():
    # As of R158_007 (Oct 2026): three transverse blue courts, no poster
    # fence between the painted margin and the northern bend. A white
    # abstract compass stands in for the distant centre markings.
    top=-43.544;bottom=-59.483
    slab(88.426,(top+bottom)*.5,.163,104.13,top-bottom,.047,'训练浅蓝')
    extrude([(118.76,bottom),(140.49,-69.447),(140.49,bottom)],.119,.044,'训练浅蓝')
    flush('北侧篮球场 · 外踏色带')
    for i,x in enumerate((55.671,88.718,121.432)):
        with place('北侧篮球场 %d'%(i+1),x,-51.524,pi/2):
            basket(0,0,.174,w=14.815,d=28.414,blue=True)
            arc(0,0,.193,1.987,.091,'白线',-pi/2,pi/2,39)
            for s in (-1,1):
                box(-.922,1.943*s,.188,1.889,.08,.009,'白线')
                strip(-1.835,1.938*s,-1.385,.982*s,.19,.084,.008,'白线')
                strip(-1.389,.981*s,-1.519,.216*s,.19,.081,.008,'白线')
                face([(.218,0,.193),(0,1.121*s,.193),(-.218,0,.193)],'白线')
                face([(0,.188,.195),(1.091*s,0,.195),(0,-.188,.195)],'白线')
            arc(0,0,.191,1.418,.115,'白线')
            arc(0,0,.191,1.213,.043,'白线')
            flush('场心 · 简化经纬线与罗盘')
    fence(140.623,-73.883,140.623,-43.475,3.233,concrete=.174)
    x=148.885;y=-58.302
    slab(x,y,.173,14.126,28.977,.066,'球场绿')
    rectangle(x,y,.181,13.344,26.899,.051,'球场漆')
    put(assets['hoop'],(x,-44.778,.173),pi)
    box(x,-47.892,.179,4.628,5.877,.007,'塑胶红')
    for s in (-1,1):box(x+2.326*s,-47.925,.186,.064,5.799,.007,'球场漆')
    box(x,-50.803,.186,4.622,.062,.007,'球场漆')
    arc(x,-50.81,.187,1.789,.052,'球场漆',pi,tau,34)
    court_bin(139.867,-73.733)
    flush('西操场 · 东北练习投篮区')

def equipment_room():
    # R159_007 and R158_007 agree on the white roof, four panel widths
    # and one narrow window. The small sign cannot be read reliably.
    x=148.416;y=-76.788;w=13.133;d=6.609;Y=y-d/2
    base(x,y,.116,w,d,3.259,'白钢顶')
    slab(x,y,3.397,w+.237,d+.214,.159,'铝边')
    for i in range(5):
        X=x+(i-2)*w/4
        slab(X,y,3.471,.095,d+.148,.103,'铝窗')
        for s in (-1,1):
            base(X,y+s*d/2,.152,.107,.107,3.136,'铝窗')
            for z in (.299,3.209):box(X,y+s*(d/2+.05),z,.121,.103,.136,'铅灰')
    for s in (-1,1):
        base(x+s*w/2,y,.152,.107,.082,3.136,'铝窗')
        slab(x,y+s*d/2,.201,w+.101,.166,.071,'铝窗')
    X=x+w*.127
    box(X,Y-.023,1.322,1.866,.081,2.212,'深铝')
    for s in (-1,1):
        box(X+s*.448,Y-.079,1.312,.887,.068,2.196,'白铝')
        box(X+s*.059,Y-.123,1.335,.026,.037,.162,'拉丝钢')
    box(X,Y-.044,2.788,1.868,.123,.441,'深蓝漆')
    X=x+w*.412
    window(X,Y,1.657,1.115,1.117,0,'plain','白铝','玻2')
    for i in range(5):box(X+(i-2)*.192,Y-.11,1.657,.037,.107,1.107,'白铝')
    flush('西操场 · 东北部白色板房')

def west_assets():
    west_gate()
    north_practice()
    equipment_room()

def court_bin(x,y):
    box(x,y,.616,1.254,.462,.962,'银灰')
    box(x,y,.951,1.157,.478,.252,'死黑')
    box(x,y,1.117,1.36,.544,.047,'铅灰')
    for i in [-1,0,1]:box(x+i*.56,y,.904,.056,.506,.403,'铅灰')
    for s in [-1,1]:
        for j in [-1,1]:box(x+s*.291,y+.235*j,.601,.187,.011,.207,'深蓝' if s==1 else '框绿')
def fitness():
    for y in (-46.028,-49.225,-54.239):
        for x in [158.44,160.644]:
            w=1.416;h=2.381+(x-158.44)*.071
            for s in (-1,1):
                for q in (-1,1):
                    pole(x+s*w*.5,y+q*1.061,.148,h,.056,'深蓝漆')
                    blob(x+s*w*.5,y+q*1.061,.171+h,.062,.062,.062,'金黄',9,5)
                strip(x+s*w*.5,y-1.063,x+s*w*.5,y+1.066,h+.116,.05,.042,'橙')
            for j in range(8):
                t=y-1.061+j*.303
                rod((x-w*.5,t,h+.119),(x+w*.5,t,h+.119),.022,'金黄')
    for x in [164.355,244.672]:
        y=-44.319
        base(x,y,.131,1.391,.817,2.064,'橘')
        box(x,y-.419,1.335,1.216,.074,1.507,'深铝')
        for i in range(5):
            for j in range(6):
                pole(x+(i-2)*.203,y-.467,.74+.196*j,.168,.039,['红漆','金黄','天蓝漆','绿松'][(9*i+j)%4],7)
        box(x,y,2.279,1.461,.993,.189,'橙')
    court_bin(216.047,-43.791)
    court_bin(159.755,-43.737)
    court_bin(141.931,-44.118)
    flush('场边平梯、分类桶及橙色售卖机')
def south_return():
    # P118r and P118b. The low service room and trees are partly concealed
    # behind an internal return in the corner net. Approximate footprint.
    x=42.328;y=-233.792;w=8.239;d=7.363
    slab(39.679,-236.993,.159,17.301,19.986,.102,'灰面')
    slab(51.409,-243.231,.158,8.248,7.785,.094,'灰面')
    slab(x,y,.243,w+.391,d+.299,.112,'水泥')
    base(x,y,.198,w,d,2.834,'白涂层')
    X=x+w/2
    for k in (-1,1):
        window(X,y+2.138*k,1.778,1.314,1.313,pi/2,'plain','铝窗','玻2')
        box(X+.09,y+2.138*k,1.78,.112,.061,1.331,'铝窗')
    door(X,y,.243,1.148,2.205,pi/2,1)
    for k in (-1,1):
        window(x+k*1.919,y-d/2,1.803,1.452,1.211,0,'slit','铝窗','玻3')
        for t in (-1,1):
            box(x+k*1.919+.381*t,y-d/2-.095,1.806,.031,.087,1.219,'铝窗')
    for s in (-1,1):
        X=x+s*w/2
        face([(X,y+d/2,3.011),(X,y-d/2,3.011),(X,y,3.693)],'米粉刷')
        bar((x,y,3.666),(x,y+s*(d/2+.271),3.026),w+.532,.128,'铅灰')
        rod((X-.196,y,3.344),(X+.073,y,3.344),.187,'烟',11)
        box(x,y+s*(d/2+.204),2.994,w+.541,.112,.146,'深铝')
    flush('西操场 · 西南小院矮房')
    fence(48.274,-227.446,48.274,-239.668,3.154)
    fence(48.274,-239.668,52.307,-239.668,3.154)
    fence(55.529,-239.668,55.529,-247.314,3.154)
    for a,b in ((52.307,53.868),(55.529,53.968)):
        netdoor(a,-239.668,b,-239.668,3.267,.347,True)
    flush('西操场 · 西南回折围网与内门')
    state=R.getstate()
    for x,y,h,w in [(42.104,-242.463,13.729,.973),(50.144,-243.517,14.452,.943),(34.075,-238.716,13.606,.878)]:
        slab(x,y,.182,1.836,1.781,.079,'种植土')
        flush('西南角 · 露土树池')
        tree('垂柳',x,y,h,w,.163)
    R.setstate(state)

def sidelines():
    fence(30.81,-43.461,155.911,-43.461,3.104,concrete=.197)
    fence(155.735,-107.252,155.735,-225.153,2.883)
    fence(31,-225,31,-247.314,3.1)
    fence(31,-247.314,155.839,-247.314,3.1)
    fence(155.839,-247.314,155.839,-225.153,3.1)
    # P064–070: keep the outer mesh open visually. The displays face the track.
    for s in range(4):
        words=['享受乐趣','增强体质','健全人格','锤炼意志'][s]
        for i,k in enumerate(words):
            y=-131.197-s*21.47-3.871*i
            box(155.508,y,1.563,.148,3.148,2.423,'东标蓝')
            for t in (-1,1):pole(155.602,y+t*1.412,.129,2.583,.041,'框绿')
            text(k,155.419,y,1.563,1.687,1.734,'白字',-pi/2)
    # R173_009 and R158_006 supersede the older panels in P118r.
    for i,k in enumerate('无攀登不地大'):
        x=[128.431,123.338,118.266,91.264,86.417,81.582][i]
        box(x,-247.149,1.588,2.056,.074,2.814,'地大蓝')
        for t in (-1,1):pole(x+t*.908,-247.21,.117,2.821,.048,'框绿')
        text(k,x,-247.097,1.638,1.496,1.735,'白字',pi)
    # Small lamp bar in R158_012; keep clear of the sign faces.
    pole(79.261,-247.295,.134,3.951,.07,'拉丝钢')
    box(79.261,-247.272,3.846,3.229,.121,.114,'银灰')
    for k in (-1,1):
        box(79.261+1.457*k,-247.202,3.871,.433,.214,.167,'白铝')
        box(79.261+1.457*k,-247.097,3.871,.364,.041,.117,'冷灯')
    for x,y in [(54.1,-79),(54.172,-221),(153,-89.28),(153.679,-218.49)]:
        floodlight(x,y,18.841,atan2(104-x,y+152))
    flush('围网及校训')
    west_assets();south_return()
    for x in [41,145]:
        for i in range(4):
            if x==41:X=x+i*5.8
            else:X=x-i*5.43
            tree(choice(['垂柳','国槐','白蜡']),X,-252+u(-.937,.19),u(10,14.133),.918,.081)
    for j in range(6):
        tree(choice(['垂柳','国槐','雪松']),36+8.93*j,-258.268+u(-1.887,2.015),u(7.593,12.41),1,.032)
    tree('垂柳',89.857,-250.742,12.561,.582,.109)
def build():
    init();seed('体育场')
    collection('04 · 体育运动/西操场')
    goals();assets['hoop']=hoop()
    with place('田径场 · 400 米',way=30) as item:
        item['参考']='P117、118，R158_007、R159_007、R630_006。中线、弯道半径和各设施尺寸按照片和通用球场尺度近似。'
        track()
    collection('04 · 体育运动/东操场')
    east_fields()
    collection('04 · 体育运动/围网、灯杆与训练区')
    with place('体育场 · 附属场地') as item:
        item['参考']='P064–076、P118–120，R158_007、R173_009。北端蓝场和板房从新，岗亭保留全景可辨细节，西南矮房位置和跨度按遮挡处近似。'
        sidelines()
