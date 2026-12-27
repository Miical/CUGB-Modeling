"""学十七楼 · 两单体围绕方院。

建设处 R057 与校园风光 R113 的层数、最高点、入口及内庭形式为基准。
正投影比较 P024、P027、P028、P041，长面都是六组双拼大凸窗，短面
各四组半。P025、P029 可见两座灰塔的两段透空格和转角窗。西南楼梯与
东北楼梯的玻璃门、台阶也参考 R616、R687。内院降板、屋面和侧部尺寸
由外部图像推定，未建地下室。车位按 P024–029 的停放方向避开道路。
"""
from dormkit import *
import lots

# The 15-storey south and east wings have 14 rows of windows above a plinth.
# P024 and P026 show one fewer row at each of the raised corner bays.
W,E=-59.686,-4.791
S,N=120.044,169.072
XS,XN=-49.451,-15.026
YW,YE=131.236,157.88
IX,IY,JX,JY=-44.618,134.615,-19.695,154.366
G=4.023
PITCH=2.837
H=47.16
L=H-2*PITCH
WALL='十七赭墙'
ROSE='十七水刷石'
LIP='十七浅饰带'
LINE='十七暗饰带'
STONE='十七深干挂'
BASALT='十七井筒砖'
CHAR='十七暗铝'
VENT='十七青绿格'
PANE='十七烟蓝玻'

def palette():
    mat(WALL,'bc7749',.718,grain=(10.48,.156,.006))
    mat(ROSE,'c88962',.643,grain=(21.7,.346,.009))
    mat(LIP,'e6c8a2',.587,grain=(26.37,.222,.003))
    mat(LINE,'864d36',.637,grain=(19.1,.198,.003))
    mat(VENT,'507272',.374,.46)
    mat(CHAR,'373939',.332,.484)
    mat(PANE,'516c7b',.092,.676,coat=.473)
    mat('十七廊玻','6b8995',.071,.529,coat=.328)
    mat('十七格板','e1dac1',.435,.253)
    grid(STONE,'665e59','5d5857','474440',.713,1.32,.017,.337,vertical=True)
    mat('十七门玻','72959d',.091,.712,coat=.519)
    grid(BASALT,'787279','726d75','656268',.817,1.047,.014,.526,vertical=True)
    grid('十七深铺','9e8e87','a79f99','7c6d66',.417,.859,.011,.613,.5)
    mat('十七木道','ac6558',.506,grain=(16.221,.291,.007))
    grid('十七井底','909381','969584','626058',.487,.489,.012,.724)

def projecting(k,short=False):
    """Full-width and half-width glazed bays, side returns included."""
    w=2.856 if short else 5.638
    box(0,-.532,1.413,w-.132,1.217,PITCH+.006,WALL)
    box(0,-.612,.545,w+.009,1.329,1.069,ROSE)
    box(0,-.623,.039,w-.082,1.376,.125,'浅米')
    for z in (.311,1.103):
        box(0,-.625,z,w+.05,1.415,.069,LIP)
    for j in range(3):
        z=.487+.2*j
        span=w*(.846 if short else .718)
        side=-1 if k%2 else 1
        box(side*(w-span)*.5,-1.316,z,span,.084,.062,LINE)
        box(side*w*.5,-.709,z,.082,1.264,.062,LINE)
    box(0,-.625,2.788,w+.054,1.389,.101,'浅米')
    glass=choice([PANE,'蓝玻','翠玻','十七廊玻','隔光玻璃','玻2','玻4','烟灰玻璃']) if k<8 else choice(['亮0','亮2'])
    # A single louvre stack belongs between the two large windows. It is
    # absent from the narrower return against the end wall.
    box(0,-1.143,1.937,w-.077,.119,1.644,CHAR)
    for j,(t,b) in enumerate([(0,w)] if short else [(-w*.306,w*.377),(w*.306,w*.377)]):
        box(t,-1.216,1.935,b-.044,.036,1.561,glass)
        offset=.443 if j==0 else -.443
        box(t+offset,-1.269,1.931,.051,.088,1.591,CHAR)
        box(t+offset*1.689,-1.251,2.552,.621,.079,.058,CHAR)
        if k in (3,5,6) and not j:
            box(t+offset*1.676,-1.24,1.822,.536,.014,1.341,'灰影' if k==5 else '烟')
    if not short:
        grille(0,-1.216,1.936,1.214,1.626,18,'铅灰')
        for t in [-.635,0,.635]:box(t,-1.262,1.935,.057,.082,1.664,CHAR)
    for s in [-1,1]:
        box(s*(w*.5-.032),-1.201,1.929,.073,.179,1.704,CHAR)
        window(s*(w*.5-.068),-.611,1.931,1.166,1.663,s*pi/2,'plain',CHAR,
               '玻3' if k in (3,7,8) else glass)
    return flush('学十七 · '+('端窗' if short else '双拼转角窗')+' %02d'%k,True)

def shelf(k):
    # The narrower opening behind the cantilevers holds pairs of windows,
    # the condensers and a vertical white drain. Do not duplicate a party wall.
    w=2.264
    box(0,-.437,.064,w+.126,1.026,.143,'浅米')
    for s in [-1,1]:
        window(s*.681,-.036,1.483,.678,2.169,0,'plain',CHAR,choice([PANE,'玻2','玻4','玻5']))
        box(s*.681,-.119,2.63,.779,.263,.073,LIP)
    for z in (.287,.524,.771):box(0,-.919,z,w+.063,.033,.033,CHAR)
    for s in [-1,0,1]:box(s*1.08,-.918,.463,.034,.038,.656,CHAR)
    pole(0,-.193,0,PITCH+.009,.039,'白铝',8)
    pole(0,-.193,1.843,.112,.059,'铝窗')
    if k in (2,4):
        path([(-.364,-.202,.991),(-.049,-.194,1.122),(0,-.194,1.378)],.024,'灰白',6)
    return flush('学十七 · 外机凹台 %02d'%k,True)

def assets():
    return ([projecting(k) for k in range(10)],[projecting(k,True) for k in range(8)],
            [shelf(k) for k in range(5)])

def elevation(banks,X,Y,a,w,short=False):
    p,B=frames(X,Y,a)
    count=5 if short else 6
    gap=2.186
    # The half-width end is in place of half a full window, not half
    # of the ventilation gap. Solve its true projected width directly.
    width=(w-gap*(count-1))/(count-.5 if short else count)
    t0=-w/2
    where=[]
    for i in range(count):
        half=short and not i
        b=width*(.5 if half else 1)
        t=t0+b*.5
        raised=(a==0 and not i) or (a==-pi/2 and i==4)
        levels=12 if a==pi or (a==-pi/2 and i==0) else 14
        for j in range(int(raised),levels):
            z=G+PITCH*j
            subset=banks[1 if half else 0]
            k=R.randrange(8) if half or R.random()<.854 else R.choice((8,9))
            put(subset[k],(*p(t,0),z),a,(b/(2.856 if half else 5.638),1,1))
        # A solid warm parapet recurs in the aerial R302_001. Keep the
        # cream coping and the red edge trim separate from the glazing.
        e=G+levels*PITCH
        B(t,.631,e+.096,b+.097,1.448,.191,LIP)
        B(t,1.301,e+.185,b+.125,.132,.082,ROSE)
        where.append(t)
        if i<count-1:
            mid=t+b*.5+gap*.5
            first=1 if (a==0 and not i) or (a==-pi/2 and i==3) else 0
            for j in range(first,levels):
                z=G+PITCH*j
                put(choice(banks[2]),(*p(mid,0),z),a,(gap/2.264,1,1))
                for s in (-1,1):
                    if R.random()<(.81 if j<2 else .24):
                        put(units['small'],(*p(mid+s*.511,.501),z+.455),a,(.932,.96,.952))
                        if j<2 and R.random()<.27:
                            B(mid+s*.511,.298,z+.766,.953,.879,.066,CHAR)
                            put(units['small'],(*p(mid+s*.511,.502),z+1.103),a,(.927,.96,.929))
            B(mid,.455,e+.099,gap+.099,.966,.193,LIP)
        t0+=b+gap
    if a==-pi/2:
        # Recessed transition from the lower northern half bay to the
        # taller west wing. Support the drain above the step in the roof.
        t=where[0]+width*.25+gap*.46
        B(t,.084,(L+H)*.5,gap+.356,.247,H-L,WALL)
    flush('学十七 · '+('东西四组半' if short else '南北六组')+'挑台封边')
    entrance=where[4] if a==pi else None
    ground(X,Y,a,w,entrance)
    return entrance

def low_vent(p,B,start,end,a,extra=False):
    w=end-start
    if w<.3:return
    t=(start+end)*.5
    d=1.281 if extra else 1.056
    B(t,d*.47,.488,w,d,.838,STONE)
    B(t,d-.022,.721,w,.129,.44,VENT)
    B(t,d+.054,.724,w,.073,.316,'玄')
    for k in range(5):
        B(t,d+.095,.606+k*.063,w-.044,.084,.027,'铅灰')
    for i in range(ceil(w/1.04)+1):
        B(start+.021+(w-.042)*i/ceil(w/1.04),d+.087,.724,.047,.118,.424,VENT)
    B(t,d*.491,.943,w+.034,d+.188,.07,'雨棚玻璃' if extra else '铅灰')
    if extra:
        B(t,d*.51,.897,w,d-.106,.054,VENT)
        path([(*p(start,d*.49),1.039),(*p(end-.028,d*.49),1.039),
              (*p(end+.118,d*.49),.893),(*p(end+.118,d*.49),.281),
              (*p(end+.225,d*.49),.181),(*p(end+.395,d*.49),.181)],.056,'灰白')
        for i in range(ceil(w/3.798)):
            k=start+.721+i*3.798
            rod((*p(k,d*.48),1.039),(*p(k,.104),1.049),.045,'灰白')
        for i in range(ceil(w/1.04)+1):
            B(start+.021+(w-.042)*i/ceil(w/1.04),d*.5,.963,.046,d,.06,VENT)

def ground(X,Y,a,w,entrance):
    p,B=frames(X,Y,a)
    n=18 if abs(a)==pi/2 else 24
    pitch=w/n
    left=a==0
    right=a==-pi/2
    stretch=pitch*4
    blocks=[(-w*.5,w*.5)]
    if entrance is not None:
        blocks=[(-w*.5,entrance-4.199),(entrance+4.199,w*.5)]
    for lo,hi in blocks:
        B((lo+hi)*.5,.073,G*.51,hi-lo,.203,G-.017,WALL)
    jambs={}
    for i in range(n):
        t=(i+.5)*pitch-w*.5
        if entrance is not None and abs(t-entrance)<4.112:continue
        lifted=(left and i<4) or (right and i>=n-4)
        dark=(left and i<8) or (right and i>=n-8)
        high=G+(PITCH if lifted else 0)
        b=1.323 if not dark else 1.076
        top=high-(.327 if lifted else .594)
        B(t,.183,(high+.112)*.5,pitch+.008,.156,high-.112,STONE if dark else WALL)
        width=pitch*(.457 if lifted else .593)
        g=choice([PANE,'烟灰玻璃','蓝玻','隔光玻璃']) if lifted else choice(['玻2','玻4',PANE,'烟灰玻璃'])
        window(*p(t,.272),(top+b)/2,width,top-b,a,'plain',CHAR,g,embed=.014)
        if lifted:
            for z in (2.438,3.926,5.935):B(t,.456,z,width,.061,.069,CHAR)
        else:
            B(t,.445,top-.412,width,.065,.071,CHAR)
            if i%3==0:B(t+.189,.448,(top+b)*.5,.059,.059,top-b,CHAR)
        for k in (i,i+1):
            jambs[k]=max(jambs.get(k,0),high)
    for k,high in jambs.items():
        B(k*pitch-w*.5,.214,high*.5,pitch*(.407 if high>G else .292),.489,high-.006,STONE)
    if left or right:
        s=-1 if left else 1
        width=stretch+.304
        t=s*(w*.5-width*.5)
        B(t,.578,G+PITCH-.094,width,1.169,.264,'浅米')
        for j in [-1,1]:
            B(t+j*width*.168,.283,G+PITCH-.183,.581,.863,.456,STONE)
    for lo,hi in blocks:
        if left:
            low_vent(p,B,lo+4.384,hi,a,True)
            B(lo+2.169,.862,.866,4.428,1.746,1.584,STONE)
            grille(*p(lo+1.889,1.759),.752,2.642,.633,9,'铅灰',a)
            B(lo+2.169,.867,1.635,4.466,1.826,.097,'深石')
            rod((*p(lo+.316,1.36),1.811),(*p(lo+4.092,1.36),1.811),.041,'灰白')
            for k in (0,1):pole(*p(lo+.312+3.774*k,1.36),1.622,.184,.045,'灰白')
        else:
            low_vent(p,B,lo,hi,a)
    flush('学十七 · 镜窗石柱与通长低百叶')
    if entrance is not None:north_entry(X,Y,entrance)

def north_entry(x,y,t):
    p,B=frames(x,y,pi)
    # In P028 the entrance is under the second pair from the western end.
    B(t,.052,2.132,8.653,.359,4.106,STONE)
    for s in [-1,1]:
        B(t+4.139*s,.776,2.074,.621,1.603,4.039,STONE)
        B(t+2.997*s,.295,2.436,.105,.153,.353,'冷灯')
    B(t,.683,3.791,8.874,1.825,.533,STONE)
    B(t,.883,3.504,8.051,1.327,.082,'深铝')
    for a in [-1,0,1]:B(t+a*2.221,.861,3.457,.291,.226,.031,'冷灯')
    door(*p(t,.278),.711,3.331,2.711,pi,4,CHAR)
    B(t+2.616,.282,1.928,.623,.125,.863,'银灰')
    for j in range(9):B(t+2.614,.349,1.654+.069*j,.478,.021,.021,'灰影')
    platform(*p(t,.357),pi,7.712,4,1.166,False,z=.127,dz=.146)
    for s in [-1,1]:
        b=t+s*3.953
        B(b,1.376,.477,.216,2.907,.754,STONE)
        rod((*p(b,1.243),.962),(*p(b,2.808),.893),.033,'亮钢')
        for d in [1.351,2.718]:pole(*p(b,d),.722,.222,.023,'铝边')
    practical('学十七 · 北门灯',(*p(t,.977),3.408),126)
    flush('学十七 · 北面偏西门厅与台阶')

def number(x,y,z,a):
    p,B=frames(x,y,a)
    B(0,-.096,z,1.508,.164,.356,CHAR)
    B(0,0,z,1.68,.086,.492,'白铝')
    B(-.214,.051,z,1.214,.064,.468,'深蓝漆')
    text('学17楼',*p(-.282,.094),z+.041,.754,.206,'白字',a,.011)
    text('17',*p(.612,.056),z,.316,.309,'深蓝',a,.013)
    B(-.21,.088,z-.125,.875,.025,.017,'铝窗')

def tower_face(a,s):
    p,B=frames(0,0,a)
    for bottom,top,n in [(6.913,12.211,1),(16.087,27.131,3),(31.007,42.185,3)]:
        width=4.593
        B(s*4.247,.086,(bottom+top)/2,width,.257,top-bottom,BASALT)
        B(s*.913,.096,(bottom+top)/2,2.132,.299,top-bottom,'烟')
        for k in range(n):
            z=mix(bottom,top,(k+.5)/n)
            for i in range(3):
                t=s*(2.742+1.449*i)
                window(*p(t,.245),z,.467,1.708,a,'plain',CHAR,'烟灰玻璃',embed=.035)
                B(t,.338,z-.879,.523,.162,.115,'灰白')
                B(t,.362,z+.898,.567,.228,.184,'浅米')
            B(s*.894,.188,z,2.183,.26,2.012,CHAR)
            for i in range(3):
                B(s*(.138+i*.677),.348,z,.632,.079,1.71,PANE)
            for dz in (-1.036,-1.31,-1.584,1.036,1.31,1.584):
                B(s*.906,.273,z+dz,2.314,.134,.083,'深铝')
        B(s*.919,.162,bottom+.037,2.283,.433,.116,'十七格板')
    for z in (12.211,27.131):
        B(s*3.113,-.316,z+1.937,6.587,.511,3.899,'烟灰玻璃')
        B(s*3.209,.009,z+1.928,1.099,.313,3.915,STONE)
        for start in (0,3.732):
            for i in range(17):
                B(s*(start+.113+i*.156),.161,z+1.925,.023,.024,3.911,'银灰')
            for h in (.052,1.323,2.594,3.847):
                B(s*(start+1.375),.158,z+h,2.833,.039,.041,'铝窗')

def lobby_face(a,s):
    p,B=frames(0,0,a)
    # Main doors on the two adjacent faces. A pair of piers carries the
    # upper corner and shields the roofed entrance behind the glass.
    B(s*3.235,-.08,3.464,1.143,1.171,6.917,STONE)
    B(s*3.798,-1.003,3.751,5.507,.377,6.236,CHAR)
    # High return glazing and the two leaves below a fixed transom.
    # Keep the vertical mullions aligned with the door posts.
    B(s*3.761,-.784,3.764,5.478,.092,6.111,'十七门玻')
    for x in (1.047,2.121,3.81,5.03,6.243,6.482):
        B(s*x,-.709,3.756,.094,.093,6.129,CHAR)
    for z in (.791,3.093,4.142,5.211,6.282):
        B(s*3.758,-.704,z,5.491,.111,.082,CHAR)
    for j in (-1,1):
        t=s*(5.029+j*.603)
        B(t,-.679,1.726,1.152,.021,.052,'铝窗')
        B(t,-.677,.791,1.146,.02,.179,'拉丝钢')
        b=s*(5.029+j*.112)
        B(b,-.523,1.976,.034,.047,1.294,'亮钢')
        for z in (1.407,2.554):B(b,-.631,z,.043,.245,.047,'亮钢')
    B(s*3.258,-.31,6.686,6.827,1.683,.383,STONE)
    B(s*3.143,-.236,6.477,6.793,1.511,.071,'十七格板')
    for i in range(16):
        B(s*(.144+i*.408),-.257,6.429,.041,1.427,.029,'银灰')
    B(s*4.981,-.047,6.401,.374,.322,.034,'冷灯')
    practical('学十七 · 转角门廊',(*p(s*4.881,.624),6.305),131)
    # The warm return walls end just above the dark granite-clad plinth.
    # Narrow light granite pipe clipped along the outer edge, as in P025.
    wing=3.712 if s>0 else 4.662
    R=6.528
    B(-s*wing*.5,-R+.059,3.614,wing+.139,.248,7.17,STONE)
    B(-s*1.017,-R+.053,3.42,3.698,.353,5.941,STONE)
    window(*p(-s*1.021,-R+.23),3.381,1.772,5.321,a,'plain',CHAR,PANE)
    B(-s*1.021,-R+.425,3.355,1.827,.071,.065,CHAR)
    B(-s*1.022,-R+.414,3.385,.063,.072,5.338,CHAR)
    if s>0:
        number(*p(-2.625,-R+.163),7.862,a)
    else:
        path([(*p(4.211,-R+.233),41.862),(*p(.37,-R+.235),41.862),
              (*p(.29,-R+.233),7.519),(*p(-.123,-R+.23),7.391),
              (*p(wing-.178,-R+.23),7.391),(*p(wing-.178,-R+.254),.448)],.059,'白铝',8)

def corner(x,y,a,label):
    with place('学十七 · '+label+'转角与入口',x,y,a):
        # The two stair towers are rotated half a turn from one another.
        for lo,hi in [(6.913,12.211),(16.087,27.131),(31.007,42.185)]:
            base(3.261,3.261,lo,6.515,6.526,hi-lo,BASALT)
            slab(3.152,3.152,hi+.025,6.908,6.921,.095,'烟')
        for z in (12.191,27.114):
            base(3.52,3.52,z,5.821,5.826,3.923,'烟')
        rail(-.057,-.133,6.432,-.133,42.187,.823,1.653,'铅灰',6)
        rail(-.133,-.057,-.133,6.432,42.189,.823,1.653,'铅灰',6)
        for s,r in [(1,0),(-1,-pi/2)]:
            tower_face(r,s)
        flush('学十七 · 三窄窗、透空格和转角窗')
        for s,r in [(1,0),(-1,-pi/2)]:
            lobby_face(r,s)
        slab(3.051,3.051,6.956,6.911,6.91,.398,STONE)
        box(.371,.364,6.485,1.715,1.702,.152,'十七格板')
        for j in range(9):
            box(-.4+j*.184,.343,6.402,.019,1.689,.025,'铅灰')
            box(.334,-.42+j*.185,6.407,1.662,.019,.026,'铅灰')
        box(3.723,3.726,3.624,5.737,5.741,6.143,CHAR)
        flush('学十七 · 角厅石柱与双向玻璃门')
        # Three exposed edges with the landing cut diagonally at the corner.
        for j in range(4):
            low=-1.759+.313*j
            high=6.492
            cut=1.475-.162*j
            shape=[(low,low+cut),(low+cut,low),(high,low),(high,high),(low,high)]
            extrude(shape,.116,.142*(j+1)+.01,'花岗灰')
            strip(low+.027,low+cut,low+.027,high,.265+j*.142,.026,.008,'檐口')
            strip(low+cut,low+.026,high,low+.026,.266+j*.142,.026,.007,'檐口')
            strip(low+.021,low+cut,low+cut,low+.021,.266+j*.142,.026,.007,'檐口')
        flush('学十七 · 斜角四步台阶')

def volume(x0,y0,x1,y1,top):
    x=(x0+x1)*.5;y=(y0+y1)*.5;w=x1-x0;d=y1-y0
    base(x,y,.031,w,d,top-.713,WALL)
    slab(x,y,top-.539,w,d,.197,'天台砖')
    for i in range(1,ceil(w/7.118)):
        box(x0+i*7.118,y,top-.532,.076,d,.093,'檐口')
    for i in range(1,ceil(d/8.429)):
        box(x,y0+i*8.429,top-.535,w,.071,.091,'檐口')
    parapet(axis_rect(x,y,w-.212,d-.261),top-.638,WALL,.556)
    flush('学十七 · '+('高翼' if top==H else '北翼')+'及女儿墙')

def penthouse(x,y,w,d,z,h):
    base(x,y,z-.594,w,d,h-z+.459,WALL)
    slab(x,y,h-.048,w+.176,d+.162,.201,'石板')
    slab(x,y,h,w-.089,d-.112,.057,'防水')
    for s in (-1,1):
        louvred_vent(x+s*.232*w,y-.5*d-.054,h-.961,min(2.032,w*.391),.879,12,'铅灰',0,.067)
    box(x+w*.5+.014,y,h-1.114,.103,1.106,1.836,CHAR)
    box(x+w*.5+.036,y,h-.212,.214,1.283,.095,'银灰')
    flush('学十七 · 屋面机房')

def massing():
    # South, west, east, north. Split the northwest return at the low step.
    for rec in [(XS,S,JX,IY,H),(W,YW,XS,IY,H),(W,IY,IX,161.817,H),
                (JX,S,E,YE,H),(W,161.817,IX,N,L),(IX,JY,JX,N,L),
                (JX,YE,XN,N,L)]:
        volume(*rec)
    for x,y,w,d,z,h in [(-29.904,128.398,11.142,5.439,H,49.949),
                         (-52.184,139.892,6.907,8.386,H,49.077),
                         (-12.256,145.734,6.713,8.261,H,48.892),
                         (-30.039,160.739,8.139,6.081,L,44.323)]:
        penthouse(x,y,w,d,z,h)
    for j in range(5):
        put(units['hvac1'],(-39.166+j*3.672,123.138,H-.547))
        put(units['hvac1'],(-37.761+j*3.536,165.962,L-.547),pi)
    for x,y,z in [(-53.217,150.131,H),(-52.498,165.223,L),(-12.578,126.191,H),
                  (-45.239,125.677,H),(-26.479,132.881,H),(-19.083,162.227,L)]:
        put(units['vent1'],(x,y,z-.538))
    for y,z in [(123.91,H),(165.089,L)]:
        box(-30.361,y,z-.261,20.828,.345,.219,'铅灰')
        for i in range(9):box(-40.452+i*2.498,y,z-.398,.096,.39,.298,'银灰')
    flush('学十七 · 屋顶风管')

def end_face(x,y,a,depth):
    p,B=frames(x,y,a)
    B(0,.073,2.124,depth,.283,4.167,STONE)
    B(0,.147,4.133,depth+.056,.218,.07,'檐口')
    for z in (.384,1.386,2.388,3.39):
        B(0,.226,z,depth,.017,.018,'烟')
    number(*p(-1.148,.084),7.923,a)
    B(-1.168,.024,5.031,1.339,.123,.978,'烟')
    pole(*p(depth*.457,.294),.228,40.791 if a<0 else 42.629,.061,'白铝',8)
    for i in range(15):
        pole(*p(depth*.457,.295),.687+2.828*i,.071,.084,'铝窗')
        B(depth*.457,.146,.718+2.828*i,.051,.318,.052,'铅灰')
    B(-.701,.235,1.511,.526,.049,.281,'深蓝')
    B(-.702,.269,1.513,.331,.033,.067,'白字')
    flush('学十七 · 端墙楼号与竖管')

def courtwall(x,y,a,w,n,levels):
    p,B=frames(x,y,a)
    pitch=w/n
    B(0,.033,2.136,w,.161,4.111,STONE)
    for j in range(levels+1):
        z=2.214 if not j else G+1.55+(j-1)*PITCH
        for i in range(n):
            t=(i+.5-n*.5)*pitch
            if not j and i==n//2:
                door(*p(t,.201),.795,2.529,2.867,a,2,CHAR)
                practical('学十七 · 内庭',(*p(t,.64),3.676),119)
                continue
            window(*p(t,.126),z,pitch*.692,1.781 if j else 2.369,a,'band',CHAR)
            if j:
                B(t,.138,z-1.128,pitch-.18,.413,.377,ROSE)
                if (i+j)%4==1:
                    put(units['small'],(*p(t-.269*pitch,.534),z-.935),a,(.772,.822,.777))
        B(0,.19,G+j*PITCH,w+.04,.517,.166,LIP)
    top=L if levels==12 else H
    for i in range(n+1):
        B((i-n*.5)*pitch,.147,(top-1.196)*.5,.271,.364,top-1.271,LINE)
    flush('学十七 · 天井内侧开窗')

def court():
    cx=(IX+JX)/2;cy=(IY+JY)/2
    w=JX-IX;d=JY-IY
    courtwall(IX,cy,pi/2,d,6,14)
    courtwall(JX,cy,-pi/2,d,6,14)
    courtwall(cx,IY,pi,w,7,14)
    courtwall(cx,JY,0,w,7,12)
    # R113 specifies a sunken courtyard, but gives no depth. The model
    # steps down within the building footprint, above the common site mesh.
    slab(cx,cy,.094,w+.017,d+.051,.139,'十七井底')
    inner=15.236
    for s in (-1,1):
        slab(cx+s*(w+inner)*.25,cy,.792,(w-inner)*.5,d,.841,'十七深铺')
        slab(cx,cy+s*(d+inner)*.25,.792,inner,(d-inner)*.5,.83,'十七深铺')
        steps(cx,cy+s*inner*.5,.094,4.116,5,.324,.1395,0 if s>0 else pi)
        rail(cx+s*inner*.504,cy-inner*.5,cx+s*inner*.504,cy+inner*.5,
             .788,.897,1.588,'铅灰',6)
        for t in [-1,1]:
            rail(cx+t*inner*.5,cy+s*inner*.5,cx+t*2.077,cy+s*inner*.5,
                 .788,.897,1.532,'铅灰',6)
    for z,size,m in [(.266,9.252,'石板'),(.279,8.904,'短草')]:
        slab(cx,cy,z,size,size,.229,m)
    flush('学十七 · 内庭踏步、降板及护栏')
    for dx,dy,h in [(-2.842,.74,5.729),(.21,-1.323,6.067),(2.647,1.993,4.816)]:
        tree('海棠',cx+dx,cy+dy,h,.747,.247)
    for j in range(3):shrub(cx-2.906+2.878*j,cy+2.338,.761,1.003,.266)

def grounds(entrance):
    # The smaller service lane facing 学二 is shared with its bicycle row.
    slab(-31.711,116.304,.122,59.754,7.581,.151,'石径')
    slab(-60.097,122.356,.124,20.886,18.178,.161,'十七深铺')
    slab(-65.182,150.336,.127,10.947,38.555,.161,'院铺')
    slab(-32.113,172.757,.126,77.092,7.535,.176,'石径')
    slab(-3.784,163.523,.125,22.541,12.279,.158,'石径')
    slab(.347,138.663,.123,10.986,38.762,.15,'通砖')
    # R562_007-008. Transverse red boards over a dark subframe, a
    # white utility pipe following the top of the cellar grilles, short
    # lawn lights, inspection covers and a yellow line by the gullies.
    slab(-61.847,150.105,.236,1.991,37.335,.135,'旧铁')
    for j in range(207):
        box(-61.846,131.438+(j+.5)*.18,.245,2.02,.174,.044,'十七木道')
    path([(-60.244,131.515,.336),(-60.245,131.519,.967),
          (-60.244,131.622,1.049),(-60.243,164.387,1.049),
          (-60.243,164.463,.943),(-60.247,164.461,.323)],.054,'白铝',8)
    for j in range(8):
        y=132.773+j*4.259
        rod((-60.247,y,.936),(-60.247,y,1.058),.032,'白铝')
        rod((-60.247,y-.073,1.049),(-60.247,y+.071,1.049),.066,'灰白')
        if j in (1,5,6):
            rod((-60.247,y,1.062),(-60.247,y,1.163),.031,'灰白')
    box(-67.278,150.196,.133,.097,37.431,.008,'道黄')
    for y in (136.073,145.525,154.517,164.412):
        x=-67.524
        box(x,y,.139,.342,.672,.026,'旧铁')
        for i in range(10):
            box(x,y-.279+.062*i,.153,.276,.042,.006,'玄')
        box(x,y,.156,.028,.657,.014,'铁盖')
    for x,y in [(-68.361,138.716),(-69.31,141.846),(-68.437,148.718),
                (-68.861,158.514),(-68.962,161.671),(-64.271,144.758),(-64.634,149.072)]:
        z=.21 if x>-67.17 else .132
        pole(x,y,z-.023,.025,.353,'铁盖',20)
        arc(x,y,z+.003,.296,.014,'旧铁',n=20)
        for s in (-1,1):box(x,y+.279*s,z+.005,.073,.037,.011,'铅灰')
    for x,y,w,d in [(-.225,137.028,4.987,32.573),(-65.038,150.201,4.34,37.566),
                    (-56.892,172.08,5.263,3.427),(-30.27,171.959,27.733,3.299)]:
        slab(x,y,.19,w,d,.172,'石板')
        slab(x,y,.203,w-.211,d-.226,.142,'草坪')
    # Clear view and passage to the northern entrance under the fifth bay.
    for x in [entrance-2.201,entrance+2.296]:
        pole(x,174.439,.124,.008,.376,'铅灰',24)
        pole(x,174.439,.131,.008,.329,'烟',24)
        arc(x,174.439,.143,.26,.024,'中灰',n=24)
    for y in [132.352,144.568,158.319,166.323]:
        x=-66.453
        pole(x,y,.181,.516,.098,'银灰')
        pole(x,y,.694,.161,.093,'冷灯')
        pole(x,y,.854,.036,.107,'铝窗')
        pole(x,y,.887,.038,.105,'银灰',10,.021)
        for k in range(4):
            pole(*circ(x,y,.093,k*pi*.5),.695,.16,.009,'银灰',5)
    for j in range(6):
        x=5.045;y=119.718+j*2.064
        pole(x,y,.114,.596,.076,'铁艺')
        for k in (0,1):pole(x,y,.296+.203*k,.077,.078,'金黄')
    # Low galvanized protection at the southwest service intake.
    for j in range(4):
        t=-52.791+j*1.704
        for k in (-1,1):
            x=t+.757*k
            pole(x,118.314,.112,.673,.024,'铝窗')
            pole(x,118.313,.266,.207,.027,'金黄')
            rod((x,118.314,.781),(x-k*.174,118.314,.962),.024,'铝窗')
        rod((t-.584,118.314,.962),(t+.584,118.314,.962),.028,'铝窗')
        rod((t-.519,118.314,.963),(t-.121,118.314,.963),.03,'金黄')
    for x,y in [(-44.063,116.194),(-31.568,116.194),(-18.558,116.194),(-7.524,116.196)]:
        box(x,y,.129,.622,.342,.02,'深铝')
        for i in range(10):box(x-.27+i*.061,y,.142,.022,.334,.014,'铅灰')
    # R708_014 predates the paving renewal. P027 shows two stripes under
    # the bikes along the retained ventilation grille and white pipework.
    slab(-25.937,117.262,.128,38.926,2.391,.074,'十七深铺')
    box(-25.937,116.048,.132,38.93,.072,.009,'白线')
    for y in (116.132,118.354):box(-25.936,y,.132,38.912,.094,.009,'道黄')
    for s in [-1,1]:box(-25.937+19.462*s,117.212,.132,.077,2.394,.011,'白线')
    lots.cycles(-25.937,117.304,56,0,step=.675,z=.13,ratio=.554,density=.92)
    lots.cycles(-63.384,123.688,16,-pi/2,z=.127,ratio=.62,density=.979)
    lots.cycles(-60.884,122.609,13,pi/2,z=.127,ratio=.648,density=.862)
    # Parallel parking to the south of 626. Transverse parking remains
    # in the northeast notch, where P029 shows the two separate groups.
    for x in [-41.728,-35.836,-29.948,-24.073,-18.167]:
        lots.parking(x,174.921,1,pi/2,z=.129,p=.878,lines=False)
    lots.parking(-4.473,169.229,4,pi,z=.129,p=.969,lines=False)
    lots.parking(1.76,160.852,3,-pi/2,z=.128,p=.928,lines=False)
    flush('学十七 · 公寓外场、泊位与西南角')
    collection('06 · 植物/学十七楼 · 东侧小乔木')
    for i in range(9):
        tree('红枫',-.782,122.181+i*3.597,u(2.481,3.061),.795,.197)

def build():
    factory();seed('学十七');palette()
    collection('07 · 学生公寓/学十七楼')
    with place('学十七 · 下沉内庭院型公寓',way=378) as ob:
        ob['校准']='R057 最高49.95米，R113 地上13至15层，下沉内院。P024–029、P041 双拼凸窗与两向灰塔，P028 北门偏西，R302 女儿墙。内院及屋顶设备估计。'
        banks=assets()
        massing()
        elevation(banks,(XS+E)/2,S,0,E-XS)
        t=elevation(banks,(W+XN)/2,N,pi,XN-W)
        entrance=(W+XN)/2-t
        depth=4.416
        for x,y,a in [(W,YW,-pi/2),(E,S,pi/2)]:
            v=y if a<0 else y+depth
            e=N-depth if a<0 else YE
            elevation(banks,x,(v+e)*.5,a,e-v,True)
            end_face(x,N-depth*.5 if a<0 else S+depth*.5,a,depth)
        corner(XS-6.528,YW-6.528,0,'西南')
        corner(XN+6.528,YE+6.528,pi,'东北')
        court()
    grounds(entrance)
