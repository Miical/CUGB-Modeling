"""学院路主辅路与成府路。

Widths are modelling assumptions. Public transport nodes and road centre
lines come from the OSM extract. R302_001 fixes some of the planted islands,
the mast and pairs of white lamps. P057b/r covers the front of the East Gate.
"""
from craft import *
from materials import mat
from school import frames
from lighting import practical
from botany import tree
from understory import hedge,shrub
import roadkit,streets,lots,understory
import campus as ca
from campus import hatch,crosswalk
import core as C

nodes={int(k):v for k,v in json.loads((DATA/'street_nodes.json').read_text()).items()}
assets={}
def palette():
    if '交通白' not in mats:roadkit.palette()
    if '站牌红' in mats:return
    for name,color,rough,metal,light in [
        ('铝灯臂','d5d6d2',.35,.343,0),('城市栏杆','dfdfd6',.411,.256,0),
        ('侧石','9f9e98',.744,0,0),('灯箱铝','91999a',.34,.458,0),
        ('站牌红','b22a28',.401,.119,.128),('站牌蓝','1d6099',.371,.138,.114),
        ('灯布','efefea',.436,.073,.258),('灯文字','50514f',.568,.031,0),
        ('屏橙','ffb647',.273,.09,2.776),('通行','24efaf',.232,.091,4.15),
        ('停车红','ff3415',.272,.047,3.691),('灯暗','27302c',.247,.198,0),
        ('护栏蓝','2e5891',.449,.201,0),('黄道砖','c6994c',.685,0,0),
        ('路名蓝','16548f',.332,.188,0),('围栏绿','3a564b',.388,.201,0)]:
        mat(name,color,rough,metal,light)
def at(j,c,r=0):
    # Distance r is positive to the right of travel, not world +X.
    x,y,a=ca.along(j,c)
    return (*off(x,y,a,0,-r),a)
def track(j,start,end,r):
    pts=ca.roads[j][1]
    dim=int(abs(pts[0][0]-pts[-1][0])<abs(pts[0][1]-pts[-1][1]))
    t=[start]+sorted(p[dim]for p in pts if start<p[dim]<end)+[end]
    return [at(j,c,r)[:2]for c in t]
def line(p,z,d,h,m):
    for a,b in zip(p,p[1:]):
        if hypot(b[1]-a[1],b[0]-a[0])>.018:strip(*a,*b,z,d,h,m)
def clear(c,spans,p=0):return not any(a-p<c<b+p for a,b in spans)
def panel(name,length,high=False):
    # The low rail has loop returns, the divider has blue reflective strips.
    n=round(length/.178)
    h=1.082 if high else .554
    z=.099
    x=-length*.5
    for k in range(n):
        t=x+(k+.5)*length/n
        w=length*.446/n
        if high:box(t,0,h*.514+.073,.024,.032,h-.117,'城市栏杆')
        else:
            for s in (-1,1):pole(t+s*w,0,z,h-z-w,.014,'城市栏杆',5)
            loop(t,0,h-w,w,.014,'城市栏杆',6,'y',0,pi)
    for a in ([.129,.893,1.055] if high else [.134,.393]):
        box(0,0,a,length,.038,.039,'城市栏杆')
    box(x,0,.5*h+.03,.059,.059,h+.058,'城市栏杆')
    box(x,0,.035,.168,.411,.059,'铅灰')
    if high:
        for k in [0,1]:
            box(x,0,.754+.147*k,.069,.067,.082,'护栏蓝')
        blob(x,0,h+.07,.053,.053,.064,'城市栏杆',9,4)
    assets[name]=flush(name,True)
def rail_run(x,y,X,Y,z=.023,high=False):
    length=hypot(X-x,Y-y);a=atan2(Y-y,X-x)
    n=max(1,round(length/2.74))
    for i in range(n):
        put(assets['中央分隔栏' if high else '白色街栏'],(mix(x,X,(i+.5)/n),mix(y,Y,(i+.5)/n),z),a,(length/n/2.74,1,1))

def lantern(double):
    lathe(0,0,[(0,.278),(.113,.236),(.128,.202),(.439,.2),(.482,.162),(.995,.142),(1.188,.114)],'铝灯臂',12)
    pole(0,0,1.182,7.638,.114,'铝灯臂',12,.078)
    box(0,-.111,.76,.148,.078,.294,'灯箱铝')
    for s in [1,-1] if double else [1]:
        start=8.692
        t=1 if s==1 else .932
        pts=[(0,0,start)]+[(s*(1-cos(i*pi/20))*2.943*t,0,start+2.81*sin(i*pi/20)*t)for i in range(1,10)]
        for j,(A,B) in enumerate(zip(pts,pts[1:])):
            rod(A,B,.076-.003*j,'铝灯臂',8,.073-.003*j)
        x,y,z=pts[-1]
        rod((x,y,z),(x+.644*s,y,z+.059),.054,'铝灯臂')
        x+=.552*s
        blob(x,0,z+.094,.493,.197,.098,'铝灯臂',16,7)
        blob(x+.023*s,0,z+.031,.411,.142,.058,'灯布',16,6)
    assets[double]=flush('大街 · 双挑路灯' if double else '大街 · 单挑路灯',True)
def lightpoint(x,y,a,z=.119,double=True,lit=True):
    put(assets[double],(x,y,z),a)
    if lit:
        for s in [1,-1] if double else [1]:
            X,Y=off(x,y,a,s*3.118,0)
            practical('道路灯具',(X,Y,11.334),3150,(1,.797,.579),.627,(X,Y,0),121,19)

def xwest(y):
    return at(184 if y>=-225.21 else 1102,y)[0]
def xeast(y):
    return at(199 if y>=-67.30 else 1284,y)[0]
def rim(y,channel):
    a=xwest(y);b=xeast(y)
    if channel==0:return at(1838,y)[0]+4.172,a-6.227
    if channel==1:return a+6.226,b-6.227
    if channel==2:return b+6.227,at(198,y)[0]-4.177
    if channel==3:return 399.776,at(1838,y)[0]-7.259
    raise ValueError(channel)
def mid(y,ch):
    a,b=rim(y,ch);return (a+b)*.5,max(.018,b-a)
def island(i,y0,y1,green=True):
    # Keep light wells between the taller avenue trees and the main avenue.
    n=max(1,ceil((y1-y0)/5.0))
    left=[];right=[]
    for j in range(n+1):
        y=mix(y0,y1,j/n);L,right_x=rim(y,i)
        left.append((L,y));right.append((right_x,y))
    path=left+right[::-1]
    extrude(path,.028,.126,'地被' if green else '通砖')
    line(path+path[:1],.114,.156,.119,'侧石')
    if not green:
        line([(x+(.387 if i==2 else -.387),y)for x,y in (left if i==2 else right)],.155,.305,.005,'黄道砖')
    flush('学院路 · '+('分隔带与路缘' if green else '候车站台'))
    if not green:return
    # Distribute a second layer in the wider strips.
    # In R302 the centre strip is a low hedge. Both service-road
    # dividers carry full-grown crowns all the way to the stations.
    if i!=1:
        n=max(1,round((y1-y0)/u(5.952,7.048)))
        for index in range(n):
            y=mix(y0,y1,(index+.5)/n)+u(-.628,.621)
            x,d=mid(y,i)
            if d<.93:continue
            if i==3 and (y<-233. or -176<y<-121 or -110<y<-62):continue
            if i==0 and -158.43<y<-141.12:continue
            if i in (0,2):
                offset=-211.76 if i==0 else -243.58
                delta=remainder(y-offset,33.897)
                if abs(delta)<1.746:y+=copysign(1.746,delta)-delta
                if not y0+.714<y<y1-.714:continue
                x,d=mid(y,i)
            r=choice(['悬铃木','悬铃木','白蜡','国槐','国槐'])
            lod=int(y>60. or (y>1 and i==2))
            tree(r,x+u(-.148,.167),y,u(12.081,17.34)*(.742 if i==0 and y<-227 else .781 if i==3 and y<-202 else 1),u(1.094,1.315),.151,lod)
    for y in np.arange(y0+1.151,y1-1.212,3.396):
        x,d=mid(y,i)
        if d<.9:continue
        if (i==1 or i==2 and R.random()<.45)and y<172:
            w=min(2.476,d-.238)
            hedge(x,y-1.697,x,y+1.697,.873 if i==1 else .692,w,.151,'green')
        elif R.random()<.422:
            for j in range(R.randint(1,3)):
                k=min(d*.333,u(.462,1.002))
                shrub(x+u(-.183,.217),y+u(-.532,.532),k,u(.672,1.218),.159,choice(['green','green','pine','gold']))
def xueyuan():
    collection('00 · 地形与街道/学院路 · 树池与站台')
    with place('学院路 · 主路、辅路之间')as root:
        root['说明']='R302、P057 和 OSM。分隔带植被、护栏、机动车及路灯按照片的节奏生成。'
        for a,b in [(-245.078,-130.793),(-124.885,-106.864),(-58.16,45.169),(52.41,156.185),(166.305,182.765)]:
            island(0,a,b)
        for a,b in [(-261.21,-251.141),(-245.366,156.184),(166.306,183.21)]:island(1,a,b)
        for a,b in [(-261.217,-251.34),(-245.28,-110.28),(-54.264,19.385),(65.109,156.185),(166.305,179.26)]:island(2,a,b)
        for a,b in [(-262.534,-224.36),(-221.782,-189.129),(-113.419,-37.018),(-23.943,43.182),(53.863,151.667)]:island(3,a,b)
        island(0,-106.817,-58.237,False);island(2,-110.211,-54.322,False)
    collection('10 · 街景/学院路 · 灯杆与标线')
    with place('分车带白色双挑灯'):
        for i,yp in [(0,-211.76),(2,-243.58)]:
            for y in np.arange(yp,179,33.897):
                if not clear(y,[(-111,-53),(154,169)])or i==2 and 18<y<66:continue
                X,d=mid(y,i)
                if d>1.135:lightpoint(X,y,0,.167,True)
        # P057b low white guard rail, and R302 the taller traffic separator.
        for y0,y1 in [(-219.314,-175.176),(-167.941,-164.348),(-135.621,-132.23),(-124.04,-111.37),(61.34,112.97)]:
            ypts=track(1838,y0,y1,4.346)
            for p,q in zip(ypts,ypts[1:]):rail_run(*p,*q,.129)
        # WMC09 + P057b. A short straight-bar divider faces the gate.
        # Unlike the loop-topped rail along the road, the blue strips
        # cover the lower parts of the vertical bars on the two faces.
        # Bases on the light grey apron. The entrance is set back 7.92 m.
        z=.083
        pitch=2.064
        for j in range(-7,8):
            x,y=405.388-.016*j,-150.073+pitch*j
            box(x,y,z+.027,.326,.253,.054,'铅灰')
            box(x,y,z+.069,.237,.159,.053,'铅灰')
            box(x,y,z+.141,.14,.112,.135,'碳黑')
            box(x,y,z+.313,.093,.079,.401,'城市栏杆')
            for t in (-1,1):
                box(x+t*.051,y,z+.438,.018,.048,.083,'黄道砖')
            box(x,y,z+.516,.1,.087,.026,'银灰')
            blob(x,y,z+.534,.045,.044,.024,'站牌红' if j%3!=0 else '城市栏杆',10,5)
            if j==7:break
            for h in (.173,.461):
                strip(x,y,x-.016,y+pitch,z+h,.031,.028,'城市栏杆')
            for k in range(1,13):
                t=k/13
                X=x-.016*t;Y=y+pitch*t
                box(X,Y,z+.316,.024,.022,.289,'城市栏杆')
                box(X,Y,z+.283,.026,.023,.186,'护栏蓝')
        for k in range(-10,11):
            # Short worn bars against the much paler pavement of the apron.
            hatch(404.428-.008*k,-150+k*.993,pi/2+.008,.361,1.918,'斑马线白',.0856)
        flush('东门外沿 · 护栏反光条与白线')
        for y0,y1 in [(-251.451,-241.39),(-205.129,-125.238),(-59.91,22.317),(65.378,145.734)]:
            # Main carriageway edge.
            rail_run(xwest(y0)+6.156,y0,xwest(y1)+6.156,y1,.052,True)
    with place('学院路 · 过街斑马线'):
        for y in [-248.263,-127.854,48.467,161.381]:
            loc=[1838,184,199,198] if y>150 else [1838]
            if y<-245:loc=[1838,1102,1284,198]
            for j in loc:
                x,_,a=at(j,y)
                width=ca.roads[j][0]-.271
                crosswalk(x,y,a,width,4.396 if y<0 else 5.812,stop=0)
                hatch(*off(x,y,a, -4.63,0),a,.318,width,'斑马线白',.0285)
                if y<-240:continue
                for sign in [-1,1]:
                    k=width*sign*.264
                    q=[(*off(x,y,a,b,c+k),.029)for b,c in [(-11.8,0),(-13.11,.54),(-14.42,0),(-13.11,-.54)]]
                    for A,B in zip(q,q[1:]+q[:1]):strip(*A[:2],*B[:2],.029,.142,.003,'白线')
        # White outer lane lines with breaks at the auxiliary-road junctions.
        for j,b,e in [(184,-220.659,149.7),(199,-59.973,151.524),(1284,-241,-71.344),(1838,-261.615,151)]:
            for s in [-1,1]:
                line(track(j,b,e,s*(ca.roads[j][0]/2-.332)),.02815,.129,.002,'停车线')
        flush('菱形地面标志、斑马线与车道实线')
    rack=[(-191,9),(-119,6),(-43,2),(61,4),(129,17)]
    for y,n in rack:
        if n>0:
            x,y,a=at(1838,y,5.53)
            lots.cycles(x,y,n,a,.672,.119,ratio=.14,density=.83)
def utility():
    # P057b. An older line with visible overhead service wires.
    collection('10 · 街景/学院路 · 路侧设施')
    towers=[]
    with place('东门外 · 立杆和架空线')as ob:
        ob['说明']='形态据全景，线位为局部环境示意。'
        for Y in [-264,-221.8,-179.895,-133.355,-86.53,-37.819,3.58,42.123,87.552,128.746,167.62]:
            x,y,a=at(1838,Y,5.602)
            if -176<y<-127:x-=.469
            pole(x,y,.094,12.645,.24,'灰白',14,.132)
            for k in [0,1,2]:
                pole(x,y,.327+k*.172,.134,.239,'黄道砖' if k%2 else '玄',12)
            for z in (7.434,10.73,12.76):
                box(x,y,z,1.964,.1,.139,'深铝')
                for t in [-.872,-.462,.462,.872]:
                    pole(x+t,y,z+.067,.284,.039,'铁艺')
                    for k in range(4):pole(x+t,y,z+.124+.053*k,.026,.067,'灯暗')
                for s in (-1,1):bar((x,y,z-.475),(x+.836*s,y,z),.048,.052,'深铝')
            towers.append((x,y))
        for i,((x,y),(X,Y))in enumerate(zip(towers,towers[1:])):
            for t,z in [(-.872,7.792),(.463,7.792),(-.872,11.073),(.872,11.073),
                        (-.872,13.104),(.872,13.104),(-.463,13.104),(.463,13.104)]:
                pts=[(mix(x,X,k)+t,mix(y,Y,k),z-u0*4*k*(1-k))for u0 in [u(.591,.975)]for k in np.linspace(0,1,11)]
                path(pts,.015 if z>9 else .024,'铅灰',5)
        flush('混凝土立杆与垂弧线')

def build():
    seed('学院路与成府路')
    palette();understory.prep()
    panel('中央分隔栏',2.74,True);panel('白色街栏',2.74,False)
    lantern(True);lantern(False)
    xueyuan()
    utility()
    chengfu()
    signals()

def cy(x):return (ca.along(207,x)[1]+ca.along(208,x)[1])/2
def chengfu():
    # Westbound carriageway is on the northern side. The two centre lines
    # converge east of Zhongbei. Taper the median to a divider as needed.
    collection('00 · 地形与街道/成府路 · 路缘、标线与树穴')
    cut=[(-417.715,-391.93),(6.707,28.232),(220.2,237.8)]
    skip={208:[(-250.23,-208.9),(185.715,211.22)],207:[(-314.214,-274.87),(164.76,191.02)]}
    glare=[(-647,-642),(-418.513,-391.442),(5.313,30.2),(219.212,239.151),(390.467,403)]
    with place('成府路 · 车道和步道'):
        for x0,x1 in [(-643.26,-415.447),(-392.875,5.336),(29.128,219.647),(238.217,389.16)]:
            n=ceil((x1-x0)/11.3)
            lim=[]
            left=[];right=[]
            for x in np.linspace(x0,x1,n+1):
                y=cy(x)
                g=max(.204,y-ca.along(208,x)[1]-4.093)
                lim.append((x,y))
                left.append((x,y+g));right.append((x,y-g))
            extrude(left+right[::-1],.017,.119,'水泥')
            for sign in [-1,1]:
                line([(x,y+.012*sign)for x,y in (left if sign>0 else right)],.047,.112,.057,'道黄')
            for p,q in zip(lim,lim[1:]):rail_run(*p,*q,.136,True)
            # Provide continuous paving on the narrower campus side.
            c=[max(x0,-636.213) if x0<-600 else x0,x1]
            if x0<238:
                start,end=c
                if x1<6 and x1>0:end=6.617
                if 20<x0<40:start=27.441
                if x0>220:start=238.918
                y=185.719 if x0>=29 else 186.885 if x0>-390 else 185.094
                for j in range(ceil((end-start)/20)):
                    k=min(start+j*20,end);l=min(k+20,end)
                    A=at(208,k,7.41);B=at(208,l,7.41)
                    extrude([(k,y),(l,y),B[:2],A[:2]],.039,.061,'通砖')
            flush('分隔线与石路')
        for x in [-413.13,-394.019,7.491,26.09,223.924,392.384]:
            for j in [208,207]:
                x1,y,a=at(j,x)
                w=abs(y-cy(x))+3.923
                crosswalk(x1,y,a,min(w,8.069),3.428,stop=0)
        for j in (207,208):
            for x0,x1 in [(-641,-416.5),(-391.7,5.391),(29,220.42),(238.25,389.447)]:
                # Textured yellow strip for the blind, on the back of the walk.
                line(track(j,x0,x1,6.824),.1014,.352,.005,'黄道砖')
                if -391.71<x0<239 and j==208:
                    line(track(j,x0,x1,6.731),.105,.019,.005,'道黄')
                    line(track(j,x0,x1,6.916),.105,.019,.005,'道黄')
                line(track(j,x0,x1,3.828),.0284,.146,.002,'停车线')
    collection('10 · 街景/成府路 · 行道树与慢行')
    spots=[];lit=[]
    for j,first in [(208,-634.21),(207,-639.67)]:
        with place('成府路 · '+('南侧' if j==208 else '北侧')):
            for i,c in enumerate(np.arange(first,391.4,7.53)):
                if not clear(c,skip[j]+glare,1.32):continue
                # Keep the R936_001 sightline to the shopfront clear.
                # The lamp location is interpolated rather than surveyed.
                if j==208 and i==131:c=355.376
                x,y,a=at(j,c,5.416)
                if i%5==1:
                    lit.append((x,y,a-pi/2+pi))
                    continue
                if i%4==3:
                    lots.cycles(x,y,7,a,.735,.112,.036,.854)
                else:
                    slab(x,y,.113,1.708,1.486,.125,'侧石',a)
                    slab(x,y,.12,1.49,1.319,.132,'种植土',a)
                    spots.append((j,x,y,i))
            flush('人行带树池')
    for j,x,y,i in spots:
        kind='悬铃木' if i//9%3 else ('国槐' if j==208 else '毛白杨')
        tree(kind,x,y,u(10.36,15.853),u(.829,.958),.119,int(j==207 or abs(x)>275))
    for x,y,a in lit:lightpoint(x,y,a,.093,False)
    for j in (208,207):
        for x0,x1 in skip[j]:
            for x in np.arange(x0-1.86,x1+1.81,7.697):
                x,y,a=at(j,x,8.621)
                tree(choice(['国槐','白蜡','悬铃木']),x,y,u(12.63,16.388),.897,.089,int(j==207))
    for x,y,a in [(34.38,187.934,0),(-6.021,189.086,0),(40.554,189.286,0)]:
        tree('国槐',x,y,u(11.62,14.733),.911,.083)
    for x in [36.407,51.314,65.147,84.169,-29.121,-45.591]:
        lots.cycles(x,at(208,x,8.646)[1],12,pi,.682,.103,.133,.861)

def signal_box(x,z,go,long=False):
    # Horizontal 3-aspect signals. Body in x,z with lens hoods facing -Y.
    box(x,0,z,1.52,.208,.617,'灯暗')
    box(x,-.137,z,1.523,.064,.62,'深铝')
    box(x,-.178,z,1.446,.053,.559,'碳黑')
    for i in [-1,0,1]:
        X=x+i*.446
        rod((X,-.218,z),(X,-.272,z),.187,'铅灰',16)
        rod((X,-.269,z),(X,-.295,z),.162,('通行' if go else '停车红') if i==(1 if go else -1) else '灯暗',18)
        for j in range(12):
            def P(k,b):
                a=pi*k/12
                return (X+.203*cos(a),-.208-b*(.087+.181*sin(a)),z+.203*sin(a))
            quad(P(j,0),P(j+1,0),P(j+1,1),P(j,1),'黑钢')
def signal(x,y,a,n=2,green=True):
    with place('城市道路信号灯',x,y,a-pi/2,.1):
        lathe(0,0,[(0,.226),(.19,.209),(.359,.178),(1.084,.171),(1.118,.147)],'铝灯臂',12)
        pole(0,0,1.071,5.865,.133,'灯杆',14,.087)
        w=-n*3.509
        for z in [5.904,6.382]:
            rod((0,0,z),(w,0,z),.062,'灯杆')
        for j in range(n*3):
            x0=w*(j+1)/n/3
            rod((x0,.01,5.904),(x0-w/n/3,.01,6.382),.035,'灯杆',6)
        for k in range(n):signal_box((k+.589)*w/n,6.141,green)
        box(0,-.133,2.728,.488,.184,.928,'灯暗')
        for i in range(2):
            z=2.929-.405*i
            m=('停车红' if green else '通行') if i==int(not green) else '灯暗'
            rod((0,-.208,z),(0,-.258,z),.163,'碳黑',16)
            rod((0,-.268,z+.091),(0,-.266,z+.091),.029,m,10)
            if i:
                for p in [[(.01,.066),(-.027,-.021),(-.079,-.113)],[(.012,.019),(.069,-.026),(.074,-.101)],[(-.083,.011),(-.025,.066),(.07,.008)]]:
                    path([(t,-.266,z+h) for t,h in p],.014,m,5)
            else:
                box(0,-.268,z+.009,.096,.012,.088,m)
                for t in [-.03,.03]:box(t,-.268,z-.078,.024,.014,.104,m)
        box(-.184,-.031,1.189,.264,.278,.586,'灯箱铝')
        box(-.184,-.174,1.366,.182,.023,.047,'道黄')
def nameplate(x,y,a,ch,lat,dirs):
    with place(ch+' · 路名牌',x,y,a,.093):
        pole(0,0,0,2.118,.081,'铝灯臂',12,.06)
        box(0,0,2.441,1.716,.135,.637,'交通白')
        for s in [-1,1]:
            b=0 if s==1 else pi
            first,last=dirs if s==1 else dirs[::-1]
            box(0,-.079*s,2.442,1.652,.029,.573,'路名蓝')
            text(ch,0,-.101*s,2.535,.875,.235,'灯布',b,.003,spacing=1.58,bevel=.00051)
            text(lat,0,-.101*s,2.291,.869,.092,'灯布',b,.004,bevel=.00042)
            for d,j in [(first,-1),(last,1)]:
                text(d,.663*j*s,-.101*s,2.456,.123,.131,'灯布',b,.002,bevel=.00041)
        box(0,0,1.238,.118,.143,.298,'铝窗')
def signals():
    collection('10 · 街景/十字路口与蓝底路牌')
    # Crossing nodes are in the roadways. Masts stand behind the curb.
    for key,j,n,green in [(9911317520,208,2,True),(9911317519,207,2,True),
            (9911317522,208,2,True),(9911317521,207,2,True),
            (9911253509,208,2,False),(9911253507,199,3,True),
            (9911253505,205,2,False),(9911253512,198,2,True),
            (9285406284,207,2,False),(9285406281,132,2,True)]:
        data,x,y=nodes[key]
        coord=y if j in (132,199,198) else x
        if j==208 and x<30:coord-=5.468
        elif j==207 and x<30:coord+=5.482
        elif j==208:coord-=6.027
        if j==199:coord=177.013
        if j==198:coord=170.819
        signal(*at(j,coord,ca.roads[j][0]*.5+.474),n,green)
    for x,y,a in [(24.374,190.931,pi/2),(-397.26,191.116,pi/2),(7.275,216.663,-pi/2)]:
        signal(x,y,a,1,False)
    for x in [34.128,383.277,-422.178,-630.532,-3.457]:
        y=at(208,x,5.756)[1]
        nameplate(x,y,pi,'成府路','CHENGFU LU','东西')
    for y in [-232.04,-116.45,151.628]:
        x=at(1838,y,5.372)[0]
        nameplate(x,y,pi/2,'学院路','XUEYUAN LU','南北')
    nameplate(394.644,-273.308,0,'地大南路','DIDA NANLU','西东')
