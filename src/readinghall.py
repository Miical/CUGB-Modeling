"""图书馆二层大厅，可见范围内的展陈与借阅设施。

图像依据 R908_006、R909_007。平面示意 R815_002–005，功能 R762，
木字 R914。所有坐标均为书台轴线相对二层地坪的米数，向东为 +X。
两张照片无法给出绝对尺度，用建筑外宽、层高和书架层距校准。
陈设、配色、不可见的西南两侧和上部细节均有推定。书页图形简化。
独立的化石与岩座落在顶板上，由总装调用。
"""
from craft import *
from lighting import practical,fixtures
from materials import mat,grid
from school import frames

# The datums meet the existing atrium, exterior glass and roof grid.
BACK=9.553
RAIL=6.836
UPPER=4.147
HALF=10.343
CAP=1.852
PILE=.012
DAY='阅览厅 · 日光灯'
WARM='阅览厅 · 门廊'
ASH='馆内 · 白色饰面'
WOOD='馆内 · 深木作'
PIER='馆内 · 米黄干挂'
CREAM='馆内 · 白墙'
SIGN='馆内 · 藏蓝标牌'
GLASS='馆内 · 深色内窗'
SIDE='馆内 · 内窗半影'
TEXTILE='馆内 · 蓝灰短绒'
CLAY='馆内 · 陶红地面'
CUSHION='馆内 · 朱红布'
HIDE='馆内 · 橙皮面'
BIRCH='馆内 · 浅木椅背'
EMBOSS='馆内 · 桐色题字'
BRASS='馆内 · 钟圈'
PAD='馆内 · 暗蓝地垫'
WIRE='馆内 · 黑色灯罩'
rng=random.Random(2026)

def palette():
    mat(ASH,'f3f1ec',.345,.029,grain=(83,.078,.00021),coat=.105)
    mat(CREAM,'e6e4df',.725,spec=.251)
    mat(PIER,'e1d7c2',.397,.056,grain=(2.84,.118,.00073),coat=.095)
    mat(WOOD,'372823',.427,.081,grain=(8.76,.256,.0016))
    mat(SIGN,'244071',.377,.083)
    mat(GLASS,'181818',.319,.162,spec=.168,coat=.053)
    mat(SIDE,'2b2520',.362,.191,spec=.154,coat=.048)
    mat(TEXTILE,'425e79',.919,grain=(154.1,.302,.00064),spec=.213)
    grid(CLAY,'a4725c','bc896c','825c49',.837,.844,.0045,.418)
    mat('馆内 · 天井漫射','ecf4fc',.581,.019,.423)
    mat(CUSHION,'d44736',.711,grain=(131,.268,.00046),spec=.197)
    mat(HIDE,'eb6843',.476,grain=(83,.146,.00044),spec=.276)
    mat(BIRCH,'e3b382',.468,.031,grain=(5.71,.148,.00057))
    mat(EMBOSS,'311f17',.483,.078,grain=(9.02,.241,.00054))
    mat(BRASS,'9f5d1c',.338,.372,coat=.239)
    mat(PAD,'3b495a',.884,grain=(75.3,.208,.00118))
    mat(WIRE,'262424',.302,.426)

def area(name,pos,aim,w,d,day,night,col,cut=24.):
    # The diffuse daylight panels match the footprint of the roof well.
    # Share the time of day controls with the rest of the campus fixtures.
    key='图书馆 · '+name
    spec=(key,'AREA',night,col,w,d,cut,day)
    if spec not in fixtures:
        data=DB.lights.new(key,'AREA')
        data.shape='RECTANGLE';data.size=w;data.size_y=d
        data.color=col;data.energy=0.
        data.use_custom_distance=True;data.cutoff_distance=cut
        data['常亮瓦']=float(day)
        fixtures[spec]=data
    lamp=obj(key,fixtures[spec]);lamp.parent=C.parent
    lamp.location=pos
    # Only the daylight panel is a single large physical source. The
    # other strips represent groups of small lights or bounced light.
    lamp.visible_glossy=name=='采光井漫射'
    lamp.rotation_euler=(V(aim)-V(pos)).to_track_quat('-Z','Y').to_euler()

def spill(name,pos,aim,day,night,col=(1.,.792,.586),size=.45,spread=108,cut=6.):
    lamp=practical('图书馆 · '+name,pos,night,col,size,aim,spread,cut)
    lamp.data['常亮瓦']=float(day)
    lamp.visible_glossy=False

def floorbox(x,y,X,Y,z,Z,m):
    box((x+X)*.5,(y+Y)*.5,(z+Z)*.5,X-x,Y-y,Z-z,m)

def label(body,x,y,z,w,h,m='瓷白',a=0,style='印',space=1.):
    # Plane coordinates are those of the support surface.
    dx=.00168 if h<.2 else .009
    x,y=off(x,y,a,0,-dx*.815)
    return text(body,x,y,z,w,h,m,a,dx,style,spacing=space,
                bevel=min(.0013,h*.008))

def rosette(x,y,z,r=.083):
    pole(x,y,z-.011,.023,r,WIRE,12)

def hall():
    # R815 plans place the open entrance directly under three offices,
    # between the cafe and the self-study room. The tall void is beyond.
    floorbox(-10.48,-19.324,10.48,9.701,-.195,0,CLAY)
    floorbox(-10.478,-8.773,10.478,-4.754,12.119,12.578,CREAM)
    floorbox(-10.478,9.37,10.478,9.717,12.111,12.453,CREAM)
    floorbox(-7.262,-6.717,7.232,-4.681,12.187,16.075,CREAM)
    # R815_003/004 show two small semicircular bays. Set the south
    # bridge back far enough for the inscription sightline in R908_007.
    box(0,-12.036,3.417,20.883,.287,.338,CREAM)
    for h in (UPPER,8.298):south_gallery(h)
    # R908_006. The lending desk sits below this shallow north gallery.
    floorbox(-10.511,6.724,10.511,9.721,3.637,UPPER,CREAM)
    box(0,6.857,4.342,20.894,.311,1.117,CREAM)
    for x in (-9.693,-3.817,3.817,9.693):
        box(x,8.174,3.566,.364,2.875,.218,CREAM)
    rod((-10.405,6.847,5.075),(10.405,6.847,5.075),.031,'铅灰',10)
    for i in range(21):pole((i-10)*1.001,6.847,4.887,.195,.016,'铝窗',8)
    # Jointed cream facing below, pale upper wall and service access.
    floorbox(-10.455,BACK,10.455,9.743,-.053,3.833,PIER)
    floorbox(-10.457,BACK+.006,10.457,9.741,3.799,12.347,CREAM)
    for j in range(1,15):
        box((j-7.5)*1.322,BACK-.001,1.806,.005,.006,3.651,'白石')
    for h in (.084,.84,1.666,2.492,3.318):
        box(0,BACK-.002,h,20.78,.004,.006,'白石')
    box(0,BACK-.02,.057,20.727,.065,.12,'楼道')
    box(0,BACK-.007,UPPER+.053,20.747,.042,.119,'女儿墙')
    # Upper landing, glimpsed over the clocksill.
    box(-.627,BACK-.049,5.307,1.518,.119,2.367,'石板')
    for k in (-1,1):
        box(-.627+k*.359,BACK-.101,5.272,.712,.081,2.247,'素石')
        box(-.627+k*.342,BACK-.145,5.79,.383,.019,.09,'烟')
        box(-.627+k*.11,BACK-.159,5.214,.042,.06,.272,'铅灰')
    for k in (-1,1):
        for x in (2.837,8.081):
            rod((k*x,BACK+.014,6.138),(k*x,BACK-.15,6.138),.122,'铅灰',14,.076)
            blob(k*x,BACK-.134,6.124,.081,.068,.074,'黑漆',10,6)
    flush('大厅 · 挑空、南北走廊与浅石色北墙')
    for k in (-1,1):
        glazed_side(k)
        return_stair(k)
    lightwell()

def south_gallery(h):
    y=-8.487
    floorbox(-10.483,-12.115,10.483,y,h-.541,h,CREAM)
    pts=[(-7.191,y)]
    for x in (-3.433,3.433):
        pts.extend([(x-1.362*cos(i*pi/24),y+1.362*sin(i*pi/24)) for i in range(25)])
    pts.append((7.191,y))
    if h>5:pts=[(-10.383,y)]+pts+[(10.383,y)]
    for x in (-3.433,3.433):
        arc0=[(x-1.362*cos(i*pi/24),y-.003+1.362*sin(i*pi/24)) for i in range(25)]
        extrude(arc0,h-.536,.53,CREAM)
    for i,((x0,b),(x1,B)) in enumerate(zip(pts,pts[1:])):
        bar((x0,b,h+.121),(x1,B,h+.121),.177,.263,CREAM)
        for z in (.348,.705,1.042):rod((x0,b,h+z),(x1,B,h+z),.025,'铝窗',8)
        if i%4==0 or x1-x0>.8:
            for q in range(max(1,ceil((x1-x0)/1.141))):
                t=q/max(1,ceil((x1-x0)/1.141))
                pole(mix(x0,x1,t),mix(b,B,t),h+.241,.804,.024,'铅灰',8)
    for x,b in (pts[0],pts[-1]):pole(x,b,h+.238,.818,.031,'拉丝钢',8)
    # Three office bays per floor in R815_003 and R815_004. The small
    # vestibule details are inferred and carry no room-specific wording.
    for x in (-6.608,-1.271,5.473):
        box(x,-12.029,h+1.237,1.331,.136,2.531,'铝窗')
        box(x,-11.978,h+1.129,1.195,.104,2.256,'门石')
        box(x,-11.937,h+2.367,1.195,.048,.174,'玻2')
        box(x,-11.924,h+1.653,.667,.027,.837,'灰白')
        box(x,-11.908,h+1.653,.598,.021,.759,'玻0')
        box(x+.454,-11.902,h+.983,.096,.063,.259,'银灰')
        box(x+.419,-11.855,h+1.013,.191,.048,.044,'铅灰')
        box(x-.817,-12.019,h+1.678,.258,.139,.147,SIGN)
        box(x-.818,-11.946,h+1.674,.151,.016,.021,ASH)
        if h<5:continue
        for d in (0,1.68):
            box(x+d,-10.371,h-.562,.947,.361,.064,'灰白')
            box(x+d,-10.371,h-.592,.878,.294,.023,DAY)

def glazed_side(k):
    # R908_006 looks along the east partition. The west side is seen only
    # in part and uses the same system of reveals and dark frames.
    X=HALF*k
    y0,y1=-12.106,9.576
    width=(y1-y0)/17
    zlist=(0,1.637,3.641,4.153,6.249,7.824,9.529,11.884,12.241)
    for j,(z,Z) in enumerate(zip(zlist,zlist[1:])):
        for i in range(17):
            y=y0+width*(i+.5)
            m=WOOD if j in (2,7) or i<4 else (GLASS if (i*7+j*5)%11<7 else SIDE)
            box(X+k*.084,y,(z+Z)/2,.158,width-.012,Z-z,m)
        box(X-.013*k,(y0+y1)/2,z,.127,y1-y0,.074 if j!=4 else .143,
            CREAM if j in (2,5) else WOOD)
    for i in range(18):
        box(X,y0+width*i,6.071,.114,.06,12.273,WOOD)
    box(X-k*.074,(y0+y1)/2,4.039,.269,y1-y0,.184,CREAM)
    box(X-.051*k,(y0+y1)/2,.109,.135,y1-y0,.229,WOOD)
    for y in (-2.256,4.166):
        # Cream-clad pier with a dark geometric screen above the handrail.
        x=k*9.92
        box(x,y,6.165,1.024,.622,12.403,PIER)
        box(x,y,3.806,1.092,.669,.076,'白石')
        box(x,y,.166,1.056,.668,.345,WOOD)
        box(x,y-.329,3.155,.243,.054,.118,'灰白')
        for n in (-1,0,1):
            box(x+.063*n,y-.351,3.158,.039,.017,.064,'铅灰')
        xx=k*9.388
        box(xx,y,7.908,.057,.574,8.211,WOOD)
        for r in range(25):
            z=4.026+.316*r
            for t in (-1,1):
                box(xx-.046*k,y+t*.164,z,.077,.036,.239,EMBOSS)
                box(xx-.046*k,y,z+t*.101,.077,.36,.037,EMBOSS)
            box(xx-.046*k,y-.036,z,.078,.118,.044,EMBOSS)
    flush('大厅 · '+('东' if k==1 else '西')+'侧深色内窗与隔扇')

def return_stair(k):
    # Opposed flights in each of the lightwell's two south corners.
    dz=UPPER/24
    dy=4.265/12
    y=-8.486
    for i in range(12):
        a=y+(i+.5)*dy
        h=dz*(i+1)
        for x,z in ((9.527,h),(7.989,UPPER-i*dz)):
            slab(k*x,a,z,1.526,dy+.002,.249,'水磨石')
            box(k*x,a+(1 if x<9 else -1)*(dy/2-.029),z,1.502,.026,.007,'石板')
    for x0,z,Z in ((9.491,.008,UPPER/2),(7.978,UPPER,UPPER/2)):
        x=k*x0
        bar((x,y,z-.108),(x,y+4.285,Z-.107),1.491,.256,'门石')
        for side in (-1,1):
            t=x+.681*side
            rod((t,y,z+.989),(t,y+4.295,Z+.989),.04,WOOD,9)
            rod((t,y,z+.554),(t,y+4.295,Z+.554),.018,'亮钢',8)
            for j in range(9):
                pole(t,y+.536*j,mix(z,Z,j/8)-.154,1.151,.023,'不锈钢',7)
    slab(k*8.793,-3.484,UPPER/2,3.217,1.474,.252,'白石')
    box(k*8.869,-2.86,1.395,3.019,.278,2.894,CREAM)
    rail(k*7.386,-2.864,k*10.217,-2.864,2.826,.319,1.223,'不锈钢')
    rail(k*8.799,-8.532,k*10.254,-8.532,UPPER-.012,.996,1.246,'不锈钢')
    for x in (7.287,10.182):
        rail(k*x,-4.231,k*x,-2.865,UPPER/2-.018,1.003,1.432,'不锈钢')
    flush('大厅 · '+('东南' if k>0 else '西南')+'折返梯')

def lightwell():
    # R815_005. The same eight by eight roof grid as stacks.attic().
    # Internal diffusers and light transfer through the well are estimated.
    x,y=-.136,2.411
    for k in (-1,1):
        box(x+k*7.048,y,14.133,.231,14.614,4.009,CREAM)
        box(x+k*8.831,1.437,12.271,3.861,16.351,.402,CREAM)
        box(x+k*7.056,y,12.171,.327,14.271,.311,CREAM)
    box(x,y,15.975,14.097,14.364,.162,'灰白')
    for i in range(9):
        X=x+(i-4)*1.726
        Y=y+(i-4)*1.769
        box(X,y,15.841,.126,14.216,.256,'铝边')
        box(x,Y,15.845,14.026,.127,.251,'铝边')
        if i==8:continue
        for j in range(8):
            Y=y+(j-4)*1.769
            box(X+.863,Y+.8845,15.902,1.68,1.732,.078,'馆内 · 天井漫射')
            for b in (0,1):
                strip(X,Y+b*1.769,X+1.726,Y+(1-b)*1.769,15.814,.044,.109,'铅灰')
    flush('大厅 · 天井、内侧扩散板与方格')
    area('采光井漫射',(0,1.934,15.473),(0,1.74,0),11.89,11.738,3326,416,
         (.867,.92,1.),27.133)
    area('天井南侧反射',(-2.721,-4.62,8.052),(-1.241,2.712,1.782),
         6.513,4.23,438,182,(1,.846,.736),17.927)
    area('东侧内窗反射',(8.873,1.523,6.433),(0,1.295,2.247),
         4.477,3.681,255,96,(.83,.908,1.),14.797)

def leaves(x,y,z,w):
    # A small schematic open book in place of a copied graphic emblem.
    for k in (-1,1):
        for j in (0,1):
            def p(u,v,d=0):
                return (x+k*w*u,y-w*d,z+w*(v-j*.152))
            pts=[p(.015,.092),p(.263,.197),p(.5,.219),p(.5,.091),p(.25,.062),p(.015,-.056)]
            mesh(pts+[(a,b-w*.033,c) for a,b,c in pts],
                 [tuple(range(6)),tuple(range(11,5,-1))]+bridge(6),SIGN)

def clock():
    # R908_006. Fixed dial, hands and individual minute markers.
    Y=6.696
    h=4.329
    rod((0,Y+.023,h),(0,Y-.075,h),.414,EMBOSS,56)
    rod((0,Y-.071,h),(0,Y-.088,h),.373,ASH,56)
    toroid(0,Y-.077,h,.389,.036,BRASS,'y',56,10)
    toroid(0,Y-.089,h,.359,.007,'棕','y',52,6)
    def mark(i,r,y):
        return sin(i*tau/60)*r,Y-y,h+cos(i*tau/60)*r
    for i in range(60):
        bar(mark(i,.314 if i%5==0 else .334,.0885),
            mark(i,.349,.0885),.008 if i%5==0 else .003,.004,WIRE)
    for i in range(1,13):
        x,y,z=mark(i*5,.274,.088)
        label(str(i),x,y,z,.091 if i>9 else .041,.078,WIRE,style='衬')
    for i,(t,r,m) in enumerate(((49.795,.197,WIRE),(57.536,.287,WIRE),(28.31,.303,'赭红'))):
        y=.091+i*.009
        bar(mark(t,-.044,y),mark(t,r,y),(.026,.018,.006)[i],.008,m)
    rod((0,Y-.087,h),(0,Y-.119,h),.021,WIRE,15)
    rod((0,Y-.113,h),(0,Y-.124,h),.012,BRASS,14)
    flush('借阅台 · 木圈挂钟')

def service_marker(x,y,z,w,h,words):
    box(x,y,z,w,.036,h,SIGN)
    box(x,y-.017,z+h*.352,w-.006,.009,h*.297,ASH)
    rod((x-w*.457,y-.021,z+h*.346),(x-w*.457,y-.026,z+h*.346),h*.096,SIGN,12)
    label('中国地质图书馆',x-w*.361,y-.0215,z+h*.355,w*.135,h*.131,SIGN)
    if words=='借阅台':
        label(words,x-w*.176,y-.018,z-h*.148,w*.277,h*.376,ASH,space=1.271)
        label('Lending Desk',x+w*.182,y-.018,z-h*.186,w*.339,h*.198,ASH)
    else:
        label(words,x,y-.018,z-h*.143,w*.457,h*.41,ASH,space=1.177)

def pendants():
    # Ten suspended lamps and the smaller cylindrical lights further out.
    # The dark shades in both references suggest no bright visible bulbs.
    for i in range(10):
        x=(i-4.5)*.866
        z=3.125
        rosette(x,RAIL,3.788,.053)
        pole(x,RAIL,z+.05,.617,.0068,WIRE,8)
        pole(x,RAIL,z+.043,.077,.019,WIRE,10)
        lathe(x,RAIL,[(z-.048,.052),(z-.048,.066),(z-.021,.071),
              (z+.014,.071),(z+.037,.061),(z+.057,.031),(z+.057,.012)],WIRE,20)
        pole(x,RAIL,z-.05,.012,.058,'门石',16)
    for k in (-1,1):
        for i in range(6):
            x=k*(4.967+i*.958)
            pole(x,6.826,3.621,.166,.048,'铝窗',12)
            pole(x,6.826,3.602,.056,.063,ASH,12)
            pole(x,6.826,3.596,.013,.051,DAY,12)
        for x in (1.526,4.851,7.984):
            box(k*x,8.154,3.621,.464,.467,.055,'铝窗')
            box(k*x,8.154,3.587,.399,.401,.029,DAY)
    service_marker(0,7.787,2.632,1.741,.337,'借阅台')
    for k in (-1,1):pole(.591*k,7.787,2.786,.88,.005,'铅灰',6)
    # Small ceiling-mounted dome in R909_007.
    box(0,BACK-.057,3.021,.146,.165,.073,'灰白')
    blob(0,BACK-.109,2.969,.063,.079,.086,'瓷白',13,7)
    blob(0,BACK-.178,2.952,.028,.026,.031,'黑钢',10,5)
    flush('借阅台 · 十盏吊灯与悬牌')
    for x in (-6.707,-2.432,1.987,6.742):
        spill('北侧嵌灯',(x,8.094,3.471),(x+.383,7.789,.245),42,55,
              (.938,.946,1.),.393,132,5.824)
    area('借阅区灯列',(0,6.113,3.71),(0,7.27,.907),7.213,.736,129,236,(1,.94,.837),7.414)

def north():
    # R908_006, R908_007, R914. The paired inscriptions use licensed
    # editable type. Spacing follows the east half visible in the photo.
    for k,words in [(-1,'有馆尤贵有书'),(1,'有书尤贵有用')]:
        label(words,k*4.53,BACK+.006,7.535,7.477,.819,EMBOSS,style='书',space=1.514)
    leaves(0,BACK+.017,7.492,1.22)
    for x,w in [(-.457,1.657),(7.136,1.016)]:
        box(x,BACK-.056,1.131,w+.126,.148,2.311,WOOD)
        n=2 if x<0 else 1
        for i in range(n):
            t=x+(i+.5-n/2)*w/n
            box(t,BACK-.136,1.098,w/n-.009,.082,2.203,'室内')
            a=t+(.5*i-.25)*(-1. if x<0 else 1.)
            box(a,BACK-.182,.923,.049,.062,.232,'门铜')
            box(a+.067,BACK-.221,.97,.189,.039,.032,'铝边')
            if x>0:box(t,BACK-.182,1.455,.295,.039,.355,'玻0')
        if x>0:
            box(x,BACK-.136,2.188,w+.036,.122,.319,CREAM)
            service_marker(x,BACK-.209,2.198,w+.041,.337,'复印室')
    for x in (-1.437,.642,3.054,7.911):
        box(x,BACK-.027,1.416,.076,.061,.154,'银灰')
        box(x,BACK-.067,1.45,.069,.021,.078,SIGN)
    box(.931,BACK-.026,1.752,.294,.058,.202,SIGN)
    for i in range(3):
        box(.936,BACK-.057,1.807-i*.059,.217,.009,.014,'白铝')
    for x in (-4.592,4.695):
        box(x,BACK-.016,1.373,.517,.046,.421,'铅灰')
        box(x,BACK-.041,1.369,.449,.024,.368,'银灰')
    for x in (-5.038,-3.372,1.578,2.558,3.551,5.911,8.377,9.439):
        box(x,BACK-.099,.479,.887,.067,.578,'烟')
        for dx in (-.299,.299):box(x+dx,BACK-.053,.454,.045,.132,.481,'铅灰')
        for j in range(18):
            box(x+(j-8.5)*.049,BACK-.142,.479,.042,.122,.604,'白铝')
        for z in (.191,.765):
            rod((x-.463,BACK-.166,z),(x+.472,BACK-.166,z),.03,'铝边',9)
    flush('借阅台 · 入口、暖气和馆训')
    clock()
    pendants()

def binding(p,t,depth,z,w,h,d,colour,band,lean=0):
    # A rounded spine with one or two coloured bands. The top is paper.
    # Shelves in focus have call number strips but no invented book titles.
    x=w*.5
    e=min(.0027,.113*w)
    section=((-x+e,0),(x-e,0),(x,e),(x,d),(-x,d),(-x,e))
    def at(x,y,r):
        return (*p(t+x+lean*r,-depth-y),z+r*h)
    v=[at(x,y,r) for r in (0,1) for x,y in section]
    faces=[(0,5,4,3,2,1),(6,7,8,9,10,11),(2,3,9,8),(3,4,10,9),(4,5,11,10)]
    cols=[colour,'厚纸',colour,colour,colour]
    if band==0:
        faces.extend([(0,1,7,6),(1,2,8,7),(5,0,6,11)])
        cols.extend([colour]*3)
    else:
        marks=[.114,.206] if band==1 else [.111,.167,.783,.847]
        for r in marks:v.extend([at(-x+e,0,r),at(x-e,0,r)])
        K=len(v)
        faces.extend([[5,0,*range(12,K,2),6,11],[2,8,7,*range(K-1,11,-2),1]])
        cols.extend([colour]*2)
        idx=[0,*range(12,K,2),6]
        ink='玉白' if colour not in ('灰白','浅米','白铝','厚纸','玉白') else '烟'
        for i,(a,b) in enumerate(zip(idx,idx[1:])):
            faces.append((a,a+1,b+1,b))
            cols.append((ink if i==1 else '金石') if i%2 else colour)
    mesh(v,faces,colour)
    for k,m in enumerate(cols):slots[k-len(cols)]=indices.setdefault(m,len(indices))

def row(x,y,z,w,a,level,loose=False,bookend=False,shallow=False):
    p,B=frames(x,y,a)
    colours=('藏青','灰蓝','天蓝漆','淡黄','白铝','浅米','厚纸','厚纸','亚麻','银灰',
             '灰白','玉白','浅米','银灰','烟','深蓝','花岗红','海蓝','深石','白铝')
    space=rng.uniform(.35,.82) if loose else rng.uniform(.728,.994)
    length=w*space
    left=-w*.5+(.022 if bookend else 0)+rng.uniform(0,w-length-(.044 if bookend else 0))
    right=left+length
    if bookend:
        # Blue sheet-metal book stops visible on the upper ring.
        for s in (-1,1):
            t=left-.004 if s<0 else right+.004
            B(t,-.112,z+.112,.004,.171,.224,SIGN)
            B(t+s*.041,-.112,z+.006,.087,.171,.009,SIGN)
    side=rng.choice([-1,0,0,0,1])
    while right-left>.016:
        c=rng.choice(colours if level else colours[2:14])
        width=rng.uniform(.021,.049)
        h=rng.uniform(.222,.292)
        d=rng.uniform(.143,.173) if shallow else rng.uniform(.158,.207)
        band=rng.choice((0,0,1,1,1,2,2))
        count=rng.choice((1,1,2,2,4,6,7,8))
        if c in ('花岗红','天蓝漆','海蓝'):count=min(3,count)
        for i in range(count):
            actual=min(width+rng.uniform(-.003,.003),right-left)
            if actual<.012:break
            offset=rng.uniform(-.009,.006 if shallow else .017)
            skew=0
            if not bookend and side==1 and left+actual>right-.023:
                skew=min(.045,w*.5-right)
            binding(p,left+actual*.5,offset,z-.002,actual-.0019,h+rng.uniform(-.003,.007),d,c,band,skew)
            left+=actual

def disc(z,r):
    n=72
    profile=[(r-.007,z-.044),(r-.001,z-.04),(r,z-.035),
             (r,z-.008),(r-.002,z-.003),(r-.007,z)]
    pts=[(q*x,q*y,h) for q,h in profile for x,y in circle(n)]
    Q=len(pts)
    faces=[tuple(reversed(range(n))),tuple(range(Q-n,Q))]
    for j in range(len(profile)-1):faces.extend(bridge(n,True,j*n))
    mesh(pts,faces,ASH)

def booktree():
    # Circle fitting against R908_006 and R909_007 gives the upper shelf
    # radius, the first three steps and a pitch just under 36 cm. The
    # lowest two levels are extrapolated below the edge of the photograph.
    levels=(.906,1.03,1.287,1.52,1.52,1.52)
    pole(0,0,PILE-.003,.028,1.441,'楼道',56)
    for j,r in enumerate(levels):
        z=CAP-.3584*j
        disc(z,r)
        if j==5:
            flush('环形书台 · 踢脚与底盘')
            break
        n=(8,10,12,14,14)[j]
        z0=z-.3584
        front=(r-.009)*cos(pi/n)
        inner=front-.251
        pole(0,0,z0-.004,.329,inner,ASH,48)
        for i in range(n):
            a=tau*(i+.5)/n
            x,y=off(0,0,a,0,-(inner+r-.026)/2)
            box(x,y,z0+.155,.027,r-inner+.012,.327,ASH,a)
            b=tau*i/n
            x,y=off(0,0,b,0,-front)
            w=2*(front-.226)*tan(pi/n)-.061
            row(x,y,z0,w,b,j,j==0 or (i*3+j)%13 in (4,9),j==0 and i in (0,1,4,7))
        flush('环形书台 · 第%d层 · 木隔板和书列'%(5-j))

def case(x,y,z,a,w=1.312,h=1.134,d=.374,n=3,inside=True,words=False):
    # Straight freestanding white cabinets. The outer line faces inward.
    p,B=frames(x,y,a)
    B(0,0,z+.047,w-.039,d-.034,.102,'石灰')
    B(0,0 if inside else -d/2+.011,z+h/2,w,.016,h-.002,ASH)
    for t in (-1,0,1):
        B(t*(w-.023)/2,0,z+h/2,.023,d,h,ASH)
    head=.061 if words else .049
    pitch=(h-head-.126)/n
    for k in range(n):
        q=z+.131+k*pitch
        B(0,0,q-.014,w,d,.03,ASH)
        for t in (-1,1):
            b=t*w/4
            if rng.random()<(.03 if inside else .12):continue
            for side in ([1,-1] if inside else [1]):
                X,Y=p(b,side*(d*.5-(.032 if inside else .054)))
                row(X,Y,q,w*.5-.057,a+(pi if side==-1 else 0),k,
                    not inside and k==1,shallow=inside)
    B(0,0,z+h-head*.5,w+.022,d+.027,head,ASH)
    if words:
        i,j=p(.04,d/2+.0135)
        label('此处书刊不外借',i,j,z+h-head*.497,.307,.036,SIGN,a,'印',1.13)
        i,j=p(-.151,d/2+.0135)
        rod((i,j,z+h-head*.5),(*p(-.151,d/2+.0164),z+h-head*.5),.018,SIGN,14)
    return z+h

def circles():
    pole(0,0,-.003,.015,4.854,TEXTILE,96)
    toroid(0,0,.009,4.842,.008,PAD,'z',96,5)
    flush('大厅 · 蓝灰色圆毯')
    booktree()
    # Furniture between the door and the borrowing area can move. Match
    # the visible shelves in R908_006, inferring the unseen southern arc.
    inner=[(.146,2.981,.006),(-2.531,.717,-pi*.5),(2.712,.327,-pi*.5),(-.122,-2.841,0.)]
    for i,(x,y,a) in enumerate(inner):
        case(x,y,PILE,a,1.341,1.177,.447,words=True)
        flush('书台近环 · 分架 %02d'%(i+1))
    for i in (0,1,2,4,5,7,8,9,11,12,13,15,16,17,19):
        a=-(i-.34)*pi/10
        x,y=off(0,0,a,0,4.485)
        case(x,y,PILE,a,1.377,1.112,.316,inside=False,words=i in (0,1,4,9,12,17))
    flush('书台外圈 · 开放书架')

def cushion(x,y,z,w,d,h,r,a,m):
    # Upholstery on the loose stools. The upper surface is slightly
    # wider than the base and meets a raised seam around the top.
    v=[]
    for b,t in ((.012,0),(.003,.043),(0,.117),(.001,.839),(.006,.967),(.014,1)):
        for j in range(4):
            u=(w/2-r)*(1 if j in (0,3) else -1)
            q=(d/2-r)*(1 if j<2 else -1)
            for i in range(4):
                T=(j+i/3)*pi/2
                v.append((*off(x,y,a,u+(r-b)*cos(T),q+(r-b)*sin(T)),z+t*h))
    faces=[tuple(reversed(range(16))),tuple(range(80,96))]
    for j in range(5):faces.extend(bridge(16,True,j*16))
    mesh(v,faces,m,True)

def volume(x,y,z,a,m,w=.174,d=.238,h=.032):
    for t in (.002,h-.002):box(x,y,z+t,w,d,.005,m,a)
    box(*off(x,y,a,.003,0),z+h/2,w-.011,d-.006,h-.005,'厚纸',a)
    box(*off(x,y,a,-w*.492,0),z+h/2,.009,d,h,m,a)
    box(*off(x,y,a,0,d*.291),z+h,w*.594,.007,.002,'金石',a)

def flowering(variant):
    # Small glazed pots and red bracts, visible along the upper edges
    # of the white bookshelves. All foliage is generated as local mesh.
    sample=random.Random(512+variant)
    lathe(0,0,[(-.002,.033),(.004,.044),(.091,.06),(.108,.06),
               (.114,.056),(.114,.052),(.073,.051)],'瓷白',17)
    pole(0,0,.089,.011,.052,'种植土',16)
    for j in range(24):
        bloom=j>=19
        a=j*2.39996+.537*variant
        h=sample.uniform(.211,.31) if bloom else .169+j*.004+sample.uniform(-.01,.02)
        reach=sample.uniform(.022,.079) if bloom else sample.uniform(.035,.096)
        r=sample.uniform(.067,.098) if bloom else sample.uniform(.063,.136)
        w=r*.313
        A=V((cos(a),sin(a),0))
        B=V((-sin(a),cos(a),0))
        c=V((0,0,h))+A*reach
        rod((.027*cos(a),.027*sin(a),.096),c+A*.003+V((0,0,.004)),.0022,'茎',5)
        v=[];f=[]
        for k in range(6):
            t=k/5
            g=c+A*r*t+V((0,0,r*(.693*t-(.934 if bloom else 1.113)*t*t)))
            q=w*(.043+sin(t*pi)**.7)
            v.extend([g-B*q,g+V((0,0,.008*sin(t*pi))),g+B*q])
            if k:
                i=k*3
                f.extend([(i-3,i,i+1,i-2),(i-2,i+1,i+2,i-1)])
        mesh(v,f,sample.choice(('花红','橙红','伞红') if bloom else ('深草','国槐','松针','杉叶')),True)
        if bloom:rod(c-V((0,0,.004)),c+A*.021+V((0,0,.028)),.003,'花黄',6)
    return finish('馆内 · 红花盆栽 '+str(variant+1),True)

def fern():
    local=random.Random(971)
    lathe(0,0,[(-.003,.161),(.034,.176),(.391,.221),(.414,.234),
               (.455,.235),(.469,.225),(.462,.204),(.375,.194)],'门石',24)
    pole(0,0,.397,.029,.202,'种植土',22)
    for j in range(19):
        m=local.choice(('深草','国槐','杉叶','松针'))
        a=j*2.39996
        height=local.uniform(.716,1.624)
        r=1.338-height*.319
        A=V((cos(a),sin(a),0));B=V((-sin(a),cos(a),0))
        def at(t):
            return A*(.065+r*t**1.36)+V((0,0,.408+height*t*(2.847-1.863*t)))
        v=[];faces=[]
        rod(at(0),at(.163),.015,m,6,.01)
        for i in range(29):
            t=.152+i*.848/28
            g=at(t)
            w=.012-.009*t
            for side in (-1,1):v.append(g+B*side*w)
            if i:
                q=i*2
                faces.append((q-2,q,q+1,q-1))
        for i in range(28):
            t=.152+i*.848/28
            for k in (-1,1):
                q=i*2+int(k==1)
                length=local.uniform(.157,.209)*(1-.918*t**3)
                direction=B*k*length
                mid=at(t+.043)+direction*.573-V((0,0,length*.281))
                tip=at(t+.056)+direction-V((0,0,length*.672))
                u=(at(t+.03)-at(t)).normalized()*(.021-.009*t)
                v.extend([mid-u,mid+u,tip])
                faces.extend([(q,len(v)-3,len(v)-2),(len(v)-3,len(v)-1,len(v)-2)])
        mesh(v,faces,m,True)
    return finish('馆内 · 长叶盆栽',True)

def lounge():
    # R908_006. A few detached stools and books occupy the carpet. Leave
    # the aisles between outer shelf groups open to the approaches.
    seats=[(-.064,2.23,.139),(1.571,3.313,.183),(-1.28,3.553,-.114),
           (-2.42,3.083,.347),(-1.943,.833,.051),(-3.406,1.378,-.283),
           (-3.863,-.241,.047),(-3.421,-1.746,-.214),(-2.101,-.735,.064),
           (.338,-2.093,.114),(-1.68,-3.19,-.199),(-.613,-3.675,-.105),
           (1.609,-3.32,-.227),(2.012,.173,-.081),(3.517,1.052,.263),
           (3.164,-1.98,.139)]
    for i,(x,y,a) in enumerate(seats):
        box(x,y,PILE+.031,.441,.439,.067,'棕',a)
        cushion(x,y,PILE+.027,.527,.489,.363,.033,a,CUSHION)
        cushion(x,y,PILE+.363,.558,.518,.065,.043,a,HIDE)
        if i in (0,2,14):
            volume(x+.041,y+.027,PILE+.427,a+.161,'蓝灰',.187,.273,.053)
            volume(x+.024,y+.015,PILE+.48,a-.027,'浅米')
    flush('蓝毯 · 活动方凳与摊放图书')
    pots=[flowering(i) for i in range(3)]
    # Near and outer shelves, the two sides of the borrowing counter.
    for j,(x,y,a,q) in enumerate([(-2.531,.72,1.391,1),(.431,2.984,.446,.89)]):
        put(pots[j],(x,y,PILE+1.176),a,q)
    for j,i in enumerate([0,3.91,8.11,13.18,15.99,18.93]):
        a=-(i-.34)*pi/10
        x,y=off(0,0,a,0,4.493)
        put(pots[j%3],(x,y,PILE+1.111),a,.872+j*.041)
    tall=fern()
    for j in (-1,1):
        put(tall,(4.167*j,6.167,.001),j*.447,1 if j==1 else .918)
        put(tall,(8.697*j,8.017,UPPER+.001),j*1.579,.857)
    return pots

def chair(x,y,a=0,timber=False):
    # The ventilated bent-ply chairs and the cantilevered black seats
    # alternate along the counter in R908_006.
    p,B=frames(x,y,a)
    if timber:
        B(0,0,.436,.448,.454,.044,BIRCH)
        B(0,.164,.477,.405,.069,.107,BIRCH)
        for k in (-1,1):
            for j in (-1,1):
                rod((*p(k*.209,j*.22),-.003),(*p(k*.16,j*.152),.433),.014,
                    '不锈钢',7,.021)
            bar((*p(k*.17,.173),.445),
                (*p(k*.17,.235),.822),.029,.018,'亮钢')
        B(0,.223,.576,.408,.037,.216,BIRCH)
        B(0,.224,.84,.402,.038,.055,BIRCH)
        for k in (-1,1):B(k*.153,.223,.754,.103,.037,.152,BIRCH)
        for z in (.719,.769):B(0,.224,z,.217,.037,.029,BIRCH)
    else:
        cushion(x,y,.411,.491,.47,.072,.028,a,WIRE)
        B(0,.208,.672,.462,.071,.473,WIRE)
        B(0,.245,.665,.418,.032,.431,'黑漆')
        for k in (-1,1):
            t=k*.231
            for (q,z),(Q,Z) in [((.258,.014),(-.182,.014)),((-.182,.014),(-.169,.413)),
                    ((-.169,.413),(.206,.413)),((.206,.413),(.212,.633)),
                    ((.212,.633),(-.115,.633)),((-.115,.633),(-.169,.413))]:
                rod((*p(t,q),z),(*p(t,Q),Z),.016,'不锈钢',7)
            B(t,.058,.635,.051,.324,.048,WIRE)
        rod((*p(-.231,.258),.014),(*p(.231,.258),.014),.016,'不锈钢',8)

def terminal(x,y,z,a=0,small=False):
    p,B=frames(x,y,a)
    w,h=(.26,.187) if small else (.448,.275)
    B(0,0,z+.009,w*.626,.174,.019,WIRE)
    B(0,-.022,z+.084,.077,.057,.138,'铅灰')
    B(0,.017,z+.118+h*.5,w,.051,h,'黑漆')
    B(0,.042,z+.124+h*.5,w-.028,.012,h-.043,'玻4')
    B(0,-.016,z+.116+h*.5,w*.681,.043,h*.677,WIRE)
    B(.393*w,.043,z+.129,.013,.005,.005,'灰白')
    for i in range(5):
        B(0,-.039,z+.113+.55*h+i*.012,w*.394,.006,.003,'铅灰')
    if not small:
        B(0,.248,z+.012,.349,.112,.023,WIRE)
        for i in range(4):B(0,.203+.023*i,z+.026,.329,.015,.007,'深铝')
        blob(*p(.229,.249),z+.018,.026,.043,.021,'黑漆',8,5)
        path([(*p(-.018,-.033),z+.212),(*p(-.019,-.118),z+.061),
              (*p(-.121,-.128),z+.003)],.004,'黑钢',5)

def table(x,y,w,d):
    box(x,y,.755,w,d,.05,ASH)
    for k in (-1,1):
        for j in (-1,1):
            box(x+k*(w/2-.076),y+j*(d/2-.062),.371,.051,.052,.749,'白铝')
        box(x,y+k*(d/2-.062),.708,w-.113,.041,.08,'白铝')
    box(x,y,.516,w-.119,.043,.506,'素石')

def offices():
    # R762. Catalogue lookup is west of the desk. The side corridor
    # and equipment layout beyond the photograph remain indicative.
    for side in (-1,1):
        x=7.316*side
        table(x,7.111,3.748,1.047)
        for i in (-1,0,1):
            xx=x+i*1.176
            chair(xx,6.346+.123*cos(i),.107*i,side>0 and i!=1)
            if side>0 and i!=0:chair(xx,7.823+.071*i,pi-.167*i,i<0)
            if side<0:terminal(xx,7.149,.778,.045*i)
            else:
                volume(xx+.227,6.83,.779,.197+.417*i,'深蓝' if i else '亚麻')
                box(xx-.116,6.916,.785,.215,.284,.012,'灰白',-.201)
        table(x,5.367,3.834,.949)
        for j in range(4):
            xx=x+(j-1.5)*.872
            chair(xx,4.604+.067*(j%3),rng.uniform(-.181,.234),j!=1)
            if j in (0,3):
                volume(xx,5.362,.78,rng.uniform(-.36,.25),'灰蓝')
            elif j==1:terminal(xx,5.274,.778,.093,True)
        flush('大厅 · '+('西侧目录检索' if side<0 else '东侧阅览桌'))
    for k in (-1,1):
        for i in (2.672,4.624):
            case(k*i,8.97,UPPER,0,1.931,.978,.383,n=2,inside=False)
        for i in (1.106,6.391):
            box(k*i,9.082,UPPER+.418,.697,.514,.85,BIRCH)
            box(k*i,9.073,UPPER+.871,.733,.562,.067,'浅米')
    flush('大厅 · 北廊报刊柜')

def appliances():
    # Pale copy equipment and dispenser against the radiator wall.
    for x,y,w,h in [(2.935,8.753,.734,.919),(4.791,8.826,.617,1.436)]:
        t=y-.287
        box(x,y,h/2-.011,w,.577,h,'白铝')
        box(x,t,h*.307,w-.104,.037,h*.511,CREAM)
        for j in range(4):box(x,t-.023,.174+j*.11,w-.125,.012,.009,'石灰')
        box(x,t,h-.262,w-.113,.053,.207,WIRE)
        box(x,t-.047,h-.371,w-.109,.135,.046,'铝窗')
        box(x,y,h-.031,w+.035,.603,.094,'瓷白')
        box(x+.198,t-.013,h-.093,.133,.028,.059,'黑钢')
        if h>1:
            for i in (-1,1):box(x+.104*i,t-.057,h-.212,.036,.069,.113,'银灰')
        else:
            box(x-.032,y,h+.024,.471,.404,.057,ASH)
    flush('大厅 · 北墙设备')

def marker(x,y,z,a):
    p,B=frames(x,y,a)
    for i in (-1,1):
        t=i*.245
        B(t,.0,z+.691,.026,.024,1.389,'铝窗')
        B(t,0,z+.021,.042,.453,.042,'铝窗')
    B(0,.0,z+1.119,.578,.073,.907,ASH)
    B(0,.036,z+1.085,.545,.024,.794,SIGN)
    for i in range(16):
        b=.419 if i<1 else .449-.037*((i*3)%4)
        B((.43-b)*-.5,.051,z+1.429-.044*i,b,.008,.016 if not i else .006,'白铝')

def counter(pots):
    # R908_006, R815_002. Leave room behind the desk for the book stack
    # access, and a clear run to the eastern service room.
    edge=[(-3.367,6.876),(-1.681,6.876),(-.874,6.682),
          (.914,6.682),(1.714,6.876),(3.367,6.876)]
    extrude(edge+[(3.367,7.729),(-3.367,7.729)],.733,.058,ASH)
    for x in (-3.277,-1.697,1.697,3.277):
        box(x,7.26,.371,.068,.731,.753,'门石')
    box(0,7.121,.494,6.591,.033,.531,'素石')
    box(0,7.709,.684,6.691,.039,.122,'银灰')
    for j,x in enumerate([-2.761,-1.312,-.062,1.273,2.731]):
        y=6.368-.132*(abs(x)<1.4)
        chair(x,y,rng.uniform(-.073,.073),j in (0,1,3))
        if j in (1,2,3):
            terminal(x,7.278,.789,pi+rng.uniform(-.079,.082))
            chair(x,8.083+rng.uniform(-.057,.102),pi+.047*j,False)
        else:
            terminal(x,7.024,.789,rng.uniform(-.139,.076),True)
            volume(x+.352,7.123,.791,.137,'蓝灰')
        if j in (0,2,4):
            box(x+.313,6.95,.853,.173,.048,.127,SIGN)
            for z in (.832,.889):box(x+.313,6.921,z,.116,.012,.011,ASH)
    for k in (-1,1):
        put(pots[int(k+1)],(k*3.137,7.488,.79),k*.618,1.197)
        box(k*2.514,5.599,.002,1.476,.047,.006,'黄砂')
    marker(3.438,5.316,.0,-.175)
    flush('北侧 · 借阅台、终端与候借座椅')
    offices()
    appliances()

def specimen(x,y,z):
    # R908_007. The separate display stone in front of the glazed screen
    # has a low west lip and an arched top. These profiles approximate
    # its silhouette from one photograph. The back and texture are inferred.
    def lobe(rows,seed):
        n=28
        profiles=[]
        for j,(p,q) in enumerate(zip(rows,rows[1:])):
            for step in range(3):
                t=step/3
                profiles.append(tuple(mix(a,b,t) for a,b in zip(p,q)))
        profiles.append(rows[-1])
        v=[];f=[]
        for j,(height,u,b,rx,ry) in enumerate(profiles):
            for i in range(n):
                a=i*tau/n+.131*sin(j*.469)
                grain=.046*sin(3*a+seed+.57*j)+.035*cos(7*a+.558*j)
                grain+=.03*sin(12*a+2.467*j+seed)+.021*cos(4.2*j-5*a)
                q=1+grain
                z0=height+.0058*cos(i*1.96+.711*j)
                v.append((x+u+rx*cos(a)*q,y+b+ry*sin(a)*(1+grain*.707),z+z0))
            if j:f.extend(bridge(n,True,(j-1)*n))
        f.extend((tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))))
        mesh(v,f,'馆内 · 观赏石',True)
    lobe([(-.019,.312,.038,.156,.177),(.041,.296,.041,.204,.191),(.083,.135,.033,.321,.187),
          (.324,.259,.037,.311,.22),(.473,.314,.046,.238,.189),
          (.631,.356,.052,.195,.211),(.842,.269,.039,.147,.153),
          (1.013,.115,-.005,.216,.127),(1.099,-.013,-.028,.213,.124),
          (1.138,-.078,-.053,.211,.112),(1.186,-.078,-.044,.178,.096),
          (1.249,-.142,-.063,.099,.061),(1.261,-.162,-.074,.025,.017)],.39)
    lobe([(-.017,-.181,-.017,.088,.141),(.117,-.074,-.028,.271,.174),
          (.347,-.123,-.056,.322,.156),(.491,-.189,-.036,.323,.152),(.571,-.241,-.036,.288,.149),
          (.627,-.321,-.061,.196,.135),(.714,-.403,-.058,.115,.079),
          (.757,-.436,-.056,.071,.049),(.771,-.43,-.058,.022,.021)],2.43)

def foyer():
    # The inscription behind the glass identifies the line of sight.
    # The screen depth between the vestibule and the void is inferred.
    mat('馆内 · 观赏石','3a4641',.516,.024,grain=(8.46,.683,.022),coat=.047)
    y=-10.978
    box(0,y,.251,4.329,.255,.517,CREAM)
    slab(0,y,.512,4.351,.306,.024,'白石')
    for x in (-2.103,-.874,.874,2.103):
        box(x,y+.009,1.577,.009,.026,2.211,'铝窗')
    for x,X in ((-2.097,-.874),(-.874,.874),(.874,2.097)):
        quad((x,y,.498),(X,y,.498),(X,y,2.721),(x,y,2.721),'阅览厅玻璃3')
    box(0,y,.532,4.227,.053,.041,'铝窗')
    for h in (.641,.689,.737):
        box(0,y-.01,h,4.198,.023,.021,'灰白')
    label('中国地质图书馆',-.022,y,1.758,2.564,.405,SIGN,style='书',space=1.148)
    label('National Geological Library of China',0,y,1.388,2.278,.119,SIGN,style='衬')
    leaves(0,y+.003,2.293,.608)
    y0=y-.694
    box(.061,y0,.193,1.283,.661,.393,ASH)
    slab(.061,y0,.407,1.301,.686,.034,'门石')
    specimen(.046,y0,.407)
    box(.119,y0-.303,.441,.229,.081,.081,'铝边')
    for j in range(3):
        box(.118,y0-.342,.418+j*.019,.136+j*.017,.013,.007,'铅灰')
    box(0,y-.767,3.154,5.416,1.826,.948,CREAM)
    box(0,y-.802,2.691,5.383,1.809,.033,'白涂层')
    box(-.431,y-1.131,2.667,.578,.462,.035,'铝窗')
    box(-.431,y-1.131,2.653,.496,.396,.026,WIRE)
    for j in range(13):
        box(-.431,y-1.311+.03*j,2.641,.514,.013,.019,'铅灰')
    for x in (-1.476,.339,1.612):
        pole(x,y-.553,2.65,.032,.093,'铝边',14)
        pole(x,y-.553,2.638,.016,.074,DAY,14)
    pole(.119,y-1.132,2.622,.064,.055,'淡黄',12)
    for j,x in enumerate((-1.187,-.816,-.431,.031,.421,.618,1.296)):
        steps=(9,6,3,4,4,5,8)[j]
        X=x
        for i in range(steps):
            X1=X+.029*sin(j+3.1*i)
            h=2.706-.089*i
            rod((X,y+.057,h),(X1,y+.057,h-.096),.003,'茎',5)
            k=(-1)**i
            quad((X1,y+.061,h-.087),(X1+k*.031,y+.026,h-.098),
                 (X1+k*.043,y+.039,h-.159),(X1+k*.001,y+.052,h-.128),'国槐')
            X=X1
    flush('门厅 · 馆名玻璃屏和陈列石')
    area('门厅陈列灯',(0,y-1.248,2.58),(0,y-.39,1.131),1.119,.232,
         49,64,(.894,.955,1.),4.067)
    # Rows of small ceiling spots follow the approaches to the stairs.
    for s in (-1,1):
        for d in (4.585,6.155):
            for Y in (-11.47,-10.214,-8.958):
                pole(s*d,Y,3.556,.057,.116,'铝边',14)
                pole(s*d,Y,3.548,.019,.096,DAY,12)
        spill('入馆通道',(s*4.965,-9.272,3.089),(s*5.177,-9.433,.387),97,132,
              (.932,.965,1.),.441,133,6.563)
    flush('门厅内侧通道 · 灯列')

def build():
    palette()
    rng.seed(2026)
    with place('图书馆 · 二层大厅与借阅台',0,22.50,0,4.540) as room:
        room['标定']='R908_006、R909_007 挑空北侧和书台，R815_002–005 校方平面示意，馆内陈设与层距为估计。'
        room['书台顶相对高度']=CAP
        room['书台顶半径']=.906
        hall()
        north()
        circles()
        pots=lounge()
        counter(pots)
        foyer()
