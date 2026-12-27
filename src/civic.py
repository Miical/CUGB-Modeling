"""Administration court and the university history gallery.

The facades around the court are different on each side. Each frame uses
t increasing to the right when looking towards a facade, depth outwards.
"""
from craft import *
from school import frames
from library import curtain,initialize
from lighting import practical
from materials import mat,grid
from botany import tree
from understory import border,hedge,meadow,shrub
import lots
from math import pi
def init():
    initialize()
    if '行政铝板' in mats:return
    grid('行政铝板','eae8e3','edeae4','aaa9a6',1.356,1.166,.017,.421,vertical=True)
    grid('档案幕墙','e9e2d7','e2dcd0','818083',1.11,1.05,.017,.468,vertical=True)
    grid('办公基墙','64666a','5b5f61','4a494b',.744,1.238,.011,.386,vertical=True)
    mat('木隔片','bf9255',.424,grain=(5,.212,.004))
    mat('白钢网','c4c3ba',.437,.28)
    mat('银灰板缝','7d8183',.483,.22)
    mat('银灰板收口','b2b7ba',.344,.36)
    mat('雨棚玻璃','99b2a7',.117,.21,coat=.27)
    bs=mats['雨棚玻璃'].node_tree.nodes.get('Principled BSDF')
    bs.inputs['Transmission Weight'].default_value=.817
    bs.inputs['IOR'].default_value=1.482

def visor(x,y,z,w,d,a=0,n=None,stays=True,lamp=True):
    # Laminated glazing, edge channels and hanging ties.
    p,B=frames(x,y,a)
    n=n or ceil(w/1.361)
    for i in range(n+1):
        t=w*(i/n-.5)
        if i!=n:
            B(t+.5*w/n,d*.51,z+.018,w/n-.026,d-.095,.027,'雨棚玻璃')
        B(t,d*.49,z-.077,.083,d+.115,.174,'铅灰')
        B(t,d*.491,z-.147,.115,d+.126,.031,'拉丝钢')
        if stays and i%2==0:
            rod((*p(t,d*.862),z+.03),(*p(t,.032),z+1.217),.024,'拉丝钢')
            B(t,.028,z+1.217,.127,.094,.202,'银灰')
            B(t,d*.862,z+.049,.167,.145,.083,'银灰')
        if lamp and i%2:B(t,d*.62,z-.173,.091,.247,.041,'冷灯')
    for k in [0,.5,1]:B(0,d*k,z-.032,w+.139,.046,.087,'拉丝钢')

def platform(x,y,a,w,N,depth=1.358,hand=False,z=.12,dz=.156,dy=.334):
    p,B=frames(x,y,a)
    h=z+N*dz
    B(0,depth*.5-.044,(h+min(0,z))*.5,w,depth+.151,h-min(0,z),'花岗灰')
    steps(*p(0,depth),z,w,N,dy,dz,a,hand=hand)
    if hand:
        for s in [-1,1]:rail(*p(s*(w/2-.21),.143),*p(s*(w/2-.21),depth),h,.927)
    return h

def access(x,y,a,building,w=7.5,h=4.295,rise=4,side=0):
    p,B=frames(x,y,a)
    zw=platform(x,y,a,w+.91,rise)
    door(*p(0,.129),zw,w-.224,h-zw-.157,a,max(4,2*round(w/2.58)),'拉丝钢')
    for s in [-1,1]:
        B((w*.5+.2)*s,.181,2.365,.358,.751,4.725,'办公基墙')
        if building=='行政楼':
            # R431_009, P111b. Cylindrical lights flank the east vestibule.
            t=s*(w*.5+.733)
            B(t,.021,3.583,.127,.182,.228,'银灰')
            pole(*p(t,.124),3.433,.313,.071,'白铝',14)
            if s<0:
                from cliff import insignia
                B(t,.018,2.233,.537,.169,1.983,'黄砂')
                insignia(*p(t,.103),2.871,a,.168,False)
                for i,g in enumerate('综合办公楼'):
                    text(g,*p(t,.114),2.494-.248*i,.201,.209,'黑钢',a,.009)
    visor(*p(0,.052),h,w+1.064,2.817,a,6,True)
    practical(building+' · 入口',(*p(0,1.02),h-.553),204)
    if side:
        # Ramp on the same level as the top stair.
        def Pt(t,d,z):return (*p(side*(t+w*.5+.3),d),z)
        length=7.269
        for d in [.144,1.411]:
            quad(Pt(0,d,.101),Pt(0,d,zw),Pt(length,d,.127),Pt(length,d,.101),'花岗灰')
            for m in [.52,.92]:
                rod(Pt(0,d,zw+m),Pt(length,d,.12+m),.042,'不锈钢')
            for j in range(6):
                z=mix(zw,.124,j/5)
                rod(Pt(length*j/5,d,z),Pt(length*j/5,d,z+.924),.033,'拉丝钢')
        quad(Pt(0,.144,zw),Pt(0,1.411,zw),Pt(length,1.411,.127),Pt(length,.144,.127),'防滑砖')

def condensing(p,B,t,a,z,panel=False):
    # Extruded perforated screen around a wall-mounted condenser.
    B(t,.373,z-.441,1.227,.852,.097,'灰白')
    put(units['small'],(*p(t,.429),z-.064),a)
    for k in [-1,1]:
        B(t+k*.56,.394,z+.071,.046,.769,1.015,'白钢网')
        B(t,.778,z+.074+.489*k,1.151,.041,.041,'白钢网')
    if panel:
        for j in range(10):B(t-.494+j*.11,.773,z+.071,.059,.026,.976,'白钢网')
        for j in range(8):B(t,.777,z-.413+j*.135,1.117,.021,.047,'白钢网')
    else:
        for j in range(13):B(t,.775,z-.376+j*.077,1.124,.041,.043,'白钢网')

def address(s,x,y,z,a,w=1.612):
    box(*off(x,y,a,0,.047),z,w,.155,.467,'深蓝漆',a)
    box(*off(x,y,a,.477*w,-.035),z,.071,.018,.452,'白铝',a)
    text(s,*off(x,y,a,-.022,-.037),z+.02,w*.834,.223,'白字',a,.008)

def admin_wall(X,Y,a,w,n,side):
    p,B=frames(X,Y,a)
    z0=4.417
    # Rounded panel joints wrap the two forward faces. Recesses are modeled,
    # with separate frames, shaded returns and a horizontal safety guard.
    pitch=(w-.754)/n
    back=side in ('后','庭')
    for j in range(6):
        z=z0+j*3.46+1.645
        B(0,.182,z+1.497,w+.202,.676,.837,'行政铝板')
        B(0,.184,z-1.318,w+.22,.674,.675,'行政铝板')
        B(0,.506,z+1.207,w+.187,.031,.084,'银灰')
    for i in range(n):
        t=(i+.5-.5*n)*pitch
        for j in range(6):
            z=z0+j*3.46+1.693
            if side=='西':
                if i==3:window(*p(t,.621),z,1.363,1.381,a,'band','铝边',detail=1,embed=0.103)
                continue
            window(*p(t,.02),z,pitch*(.677 if back else .628),2.156,a,'band','铝边',detail=2,embed=0.103)
            B(t,.27,z-1.065,pitch*.711,.552,.106,'石灰')
            # P061f, P062r. Boxes are carried on brackets at the piers
            # facing the cycle court. Keep the tint sequence independent
            # of whether a bay faces the road or the rear yard.
            awning=R.random()<.181
            if back:
                if i%2==0 and i<n-1:
                    condensing(p,B,t+pitch*.5,a,z-.252,True)
                    for x in (-.011,.089):
                        pole(*p(t+pitch*.5+.522+x,.593),z-1.651,3.468,.033,'白铝',8)
            else:
                for s in [-1,1]:B(t+s*.301*pitch,.471,z-.628,.031,.058,.878,'铝边')
                for k in range(5):B(t,.471,z-.968+k*.167,pitch*.662,.041,.032,'铝边')
                B(t,.469,z-.217,pitch*.671,.062,.057,'白铝')
                if awning:
                    B(t+pitch*.117,.405,z-.704,.63,.347,.527,'灰白')
                    grille(*p(t+pitch*.117,.59),z-.702,.603,.46,7,'铝边',a)
        if side=='东' and i in (4,5) or side=='西':continue
        if side=='北' and i==2:
            door(*p(t,.211),.338,2.49,2.891,a,2)
            steps(*p(t,.431),.098,2.75,2,.327,.12,a,hand=False)
            continue
        window(*p(t,.233),2.622,pitch*(.46 if not back else .414),2.334,a,'guard' if back else 'band','铝边',detail=2,embed=0.103)
    for i in range(n+1):
        t=(i-.5*n)*pitch
        ww=pitch*(.303 if back else .369)
        B(t,.217,14.56,ww,.676,20.918,'行政铝板')
        if i in [0,n]:B(copysign(w*.5-.021,t),.164,14.5,.872,.854,20.991,'行政铝板')
    for z,h,d,m in [(4.351,.123,.612,'银灰'),(25.142,.557,.499,'行政铝板'),(25.413,.093,.583,'银灰')]:
        B(0,.52*d,z,w+.731,d,h,m)
    if side=='东':
        # Eastern doors are a third of the way up the frontage.
        t=(5-n*.5)*pitch
        access(*p(t,.231),a,'行政楼',pitch*2-.135,4.236,4,1)
    if side=='西':
        B(0,.513,14.68,w+.012,.193,20.679,'行政铝板')
        # P063f. Folded metal spandrels with a deeper horizontal joint
        # at each slab, and a single narrow run of stairwell windows.
        for j in range(7):
            z=z0+j*3.46
            B(0,.613,z,w+.242,.035,.169,'银灰板收口')
            B(0,.631,z-.017,w+.228,.023,.043,'银灰板缝')
            if j==6:continue
            for s in (-1,1):
                B(pitch*.5+s*.763,.671,z+1.693,.134,.169,1.617,'银灰板收口')
                B(pitch*.5,.693,z+1.693+s*.748,1.521,.186,.097,'银灰板收口')
                B(pitch*.5,.726,z+1.693+s*.772,1.676,.161,.034,'银灰板缝')
        for j in range(1,18):
            t=w*(j/18-.5)
            if abs(t-pitch*.5)>.81:
                B(t,.612,14.797,.018,.022,20.601,'银灰板缝')
        # Silver gable has a narrow line of high openings and a separate door.
        curtain(*p(-.071,.253),.212,w-.193,4.062,16,2,a,0)
        door(*p(w*.5-3.055,.43),.225,4.351,3.672,a,4)
        visor(*p(w*.5-3.032,.193),4.166,5.36,1.864,a,4,False)
    flush('行政楼 · '+side+'立面')

def covered_lane():
    # P061f/l looks from the courtyard, P112l/b and P113l from the
    # library. The walls meet over the east-west lane. Approximate
    # opening follows common jambs in photographs and way 1746.
    south,north=48.613,52.671
    X=77.732;Y=(north+south)*.5
    base(77.96,43.693,.019,20.13,9.84,4.436,'办公基墙')
    base(X,49.338,4.207,20.039,6.807,21.219,'行政铝板')
    base(X,49.811,25.421,20.094,8.046,.121,'防水')
    box(X,Y,4.107,20.174,north-south+.019,.213,'灰白')
    for side,b in ((1,south),(-1,north)):
        box(X,b-.073*side,2.018,20.148,.151,4.123,'白涂层')
        box(X,b-.024*side,.251,20.176,.078,.228,'铅灰')
    for i,x in enumerate([67.947,72.632,77.475,82.745,87.386]):
        box(x,Y,3.945,.284,4.12,.231,'灰白')
        if i==4:continue
        count=2 if i in (0,3) else 1
        for j in range(count):
            y=Y+(j-.5*(count-1))*1.731
            pole(x+2.417,y,3.898,.103,.143,'铅灰',12)
            pole(x+2.417,y,3.876,.043,.116,'冷灯',12)
    slab(X,Y,.129,20.978,4.103,.125,'石径')
    for a,x in ((pi/2,87.769),(-pi/2,67.682)):
        p,B=frames(x,Y,a)
        B(-.916 if a>0 else .916,.063,4.359,7.103,.405,.668,'行政铝板')
        B(-.916 if a>0 else .916,.077,25.728,7.095,.463,.688,'行政铝板')
        B(-.916 if a>0 else .916,.105,26.104,7.147,.531,.079,'铝窗')
        if a>0:
            curtain(*p(.129,.048),4.681,2.995,20.677,3,11,a,.021)
        for j in range(6):
            z=6.464+3.482*j
            if a<0:
                window(*p(-.032,.122),z,2.339,1.862,a,'band','铝边',detail=2,embed=.217)
            condensing(p,B,(-1 if a>0 else 1)*2.887,a,z-.53,True)
        for side in (-1,1):
            pole(*p((-1 if a>0 else 1)*2.887+.433*side,.17),4.561,20.768,.033,'银灰',7)
        # The blue name shows above the last two office window stacks.
        address('综合办公楼',*p(42.027-Y if a>0 else Y-43.012,.631),6.504,a,1.355)
    flush('办公楼与地调楼 · 架空通道、白色梁底和东侧竖窗')

def admin():
    with place('综合办公楼 · 行政楼',way=375) as ob:
        ob['核对']='P061f/l、P112b/l、P113l。按东侧玻璃竖窗和西侧常规横窗做连体过街门洞。孔宽、梁底高、两栋立面接缝为照片估计。'
        base(77.961,15.455,4.208,19.744,60.98,20.598,'白涂层')
        base(61.684,-4.016,4.209,12.906,21.971,20.593,'白涂层')
        base(77.96,11.766,.018,20.131,54.029,4.436,'办公基墙')
        base(61.661,-4.015,.019,13.265,22.394,4.45,'办公基墙')
        flush('行政楼 · 裙墙与转角')
        covered_lane()
        for t in [(87.833,15.455,pi/2,60.98,17,'东'),(71.529,-15.036,0,32.606,9,'南'),
                  (55.239,-4.018,-pi/2,21.983,6,'西'),(61.671,6.983,pi,12.884,4,'庭'),
                  (68.089,26.423,-pi/2,39.048,11,'后')]:
            admin_wall(*t)
        address('综合办公楼',54.604,-13.311,5.435,-pi/2,2.054)
        roof(77.992,15.445,24.884,19.678,60.773)
        roof(61.725,-4.017,24.892,12.771,21.933)
        base(77.639,41.062,24.743,7.624,7.437,3.021,'瓷砖')
        slab(77.649,41.059,27.912,8.416,7.937,.174,'防水')
        grille(77.634,37.336,26.064,3.626,1.014,12,'铅灰')
        for y in (-14.951,-9.467):
            base(52.588,y,.111,1.142,2.342,.531,'办公基墙')
            slab(52.586,y,.674,1.247,2.577,.088,'深石')
        flush('行政楼 · 楼梯间、雨棚与机房')

def museum():
    with place('校史馆 · 2022 年新馆',way=877):
        west=25.717;east=45.125
        # Expansion joint and strongly offset western gallery wall.
        base(35.415,28.661,.056,19.404,36.008,13.459,'档案幕墙')
        roof(35.412,28.664,13.588,19.273,35.796,0)
        for X,Y,a,w in [(west,28.662,-pi/2,35.995),(east,28.661,pi/2,35.996),
                         (35.416,46.667,pi,19.44),(35.411,10.654,0,19.449)]:
            p,B=frames(X,Y,a)
            for z,h,d,m in [(8.863,.161,.062,'蓝灰'),(4.371,.162,.079,'蓝灰'),(13.685,.594,.061,'档案幕墙'),(13.996,.078,.081,'铅灰')]:
                B(0,.37*d,z,w+.097,d,h,m)
        p,B=frames(west,28.662,-pi/2)
        B(7.081,.184,8.992,21.894,.452,10.118,'档案幕墙')
        B(7.129,.441,8.873,21.842,.082,.186,'蓝灰')
        B(7.083,.412,13.947,21.934,.089,.127,'铅灰')
        B(-3.991,.252,9.142,.198,.422,9.414,'深铝')
        for i,s in enumerate('校史馆'):
            text(s,*p(-2.258,.512),12.817-1.423*i,1.135,1.068,'锈钢',-pi/2,.076,'书',bevel=.008)
        curtain(*p(-6.937,.127),.223,21.971,3.998,21,2,-pi/2,.009)
        curtain(*p(10.989,.172),1.494,13.975,2.459,14,2,-pi/2,0)
        B(-6.238,.299,2.054,4.074,.291,3.841,'棕')
        door(*p(-6.239,.337),.267,3.543,3.394,-pi/2,4,'木板',True)
        visor(*p(-5.723,.322),4.217,14.011,1.627,-pi/2,12,False)
        steps(*p(-5.812,.99),.122,7.993,1,.419,.145,-pi/2,hand=False)
        B(-5.814,.563,.135,7.966,.91,.265,'花岗灰')
        for sy in [28.915,39.916]:
            rail(west-1.427,sy,west-.319,sy,.134,.904,1.628,'拉丝钢')
            rail(west-1.427,sy,west-1.427,sy-.998,.135,.904,1.628,'拉丝钢')
        practical('新馆 · 门灯',(24.652,34.886,3.702),149)
        curtain(29.621,46.805,2.129,7.391,1.293,7,1,pi,0)
        curtain(33.063,10.519,1.182,14.524,2.653,13,2,0,0)
        # Eastern elevation has narrow glazing strips on the upper levels.
        curtain(45.268,24.646,.247,23.845,3.903,23,2,pi/2,0)
        for y,w,z in [(14.045,2.164,3.93),(35.991,2.531,.474),(40.19,1.059,4.244)]:
            curtain(45.239,y,z,w,13.966-z,max(1,round(w/1.112)),9,pi/2,.006)
        door(45.409,34.16,.207,3.142,3.299,pi/2)
        visor(45.431,34.969,3.845,5.294,1.79,pi/2,5,False)
        for x in (31.166,39.213):
            put(units['hvac1'],(x,42.284,13.573))
        flush('校史馆 · 挂板、采光缝与门厅')
def publicity(x,y,n,a):
    p,B=frames(x,y,a)
    pitch=5.521
    for j in range(n):
        t=(j+.5-n/2)*pitch
        B(t,.231,1.767,5.098,.381,3.297,'铅灰')
        B(t,.415,1.709,4.876,.094,2.661,'灰粉刷')
        B(t,.465,1.657,4.728,.079,2.498,'绛红')
        B(t,.546,2.637,4.421,.019,.047,'门铜')
        text('宣传栏',*p(t,.454),3.205,1.311,.255,'白铝',a,.022,spacing=1.346)
        # Purely geometric poster placeholders. No actual document reproduced.
        for k in range(4):
            q=t+(k-1.5)*1.041
            B(q,.516,1.781,.923,.033,1.293,choice(['缎红','厚纸']))
            B(q,.544,2.259,.711,.029,.098,'金石')
            for r in range(8):B(q,.54,2.096-.11*r,u(.584,.812),.023,.039,choice(['亚麻','粉砖','厚纸']))
        for k in [-1,1]:B(t,.528,1.663+1.246*k,4.84,.081,.064,'拉丝钢')
    for j in range(n+1):
        t=(j-.5*n)*pitch
        B(t,0,1.929,.194,.356,3.833,'锈钢')
        B(t,.476,3.831,.248,1.756,.196,'锈钢')
        B(t+.043,.143,3.557,.168,.322,.716,'木板')
    B(0,.452,3.898,pitch*n+.673,1.658,.119,'灰白')
    for i in range(n*4+1):B((i/4-n/2)*pitch,.481,3.843,.127,1.738,.153,'棕')
def kiosk():
    with place('中北路东侧平房与宣传栏'):
        base(34.819,-3.798,.011,16.948,14.264,4.128,'白涂层')
        base(34.839,-3.774,.022,17.161,14.532,.714,'石板')
        roof(34.822,-3.817,4.174,17.551,14.946,0,True)
        for i in range(3):
            window(26.318,-7.884+4.238*i,2.396,1.818,1.63,-pi/2,'guard','铝边',detail=2,embed=0.103)
            window(30.157+4.729*i,3.395,2.35,2.093,1.751,pi,'guard','铝边',detail=2,embed=0.103)
            if i!=2:window(43.311,-7.898+4.273*i,2.393,2.148,1.784,pi/2,'guard','铝边',detail=2,embed=0.103)
        door(43.338,.644,.17,1.849,2.771,pi/2,2)
        publicity(34.111,-16.642,4,0)
        publicity(25.512,-9.756,2,-pi/2)
        for j in range(3):put(units['pipe'],(31+4*j,3.719,.987),pi)
        flush('宣传栏 · 灰框折角与红色底板')
def landscape():
    collection('00 · 地形与街道/秋时广场西 · 各院落')
    slab(35.107,-6.295,.108,22.626,30.876,.217,'通砖')
    slab(48.386,14.471,.12,7.806,67.624,.214,'石径')
    slab(57.494,27.764,.128,22.871,39.598,.198,'防滑砖')
    slab(36.675,28.747,.117,26.191,39.826,.238,'防滑砖')
    slab(54.572,2.417,.125,5.432,45.252,.229,'通砖')
    slab(39.429,51.038,.112,32.818,8.473,.213,'通砖')
    slab(60.713,51.346,.113,10.067,8.723,.204,'防滑砖')
    slab(67.859,50.509,.125,29.639,6.801,.201,'石径')
    # The lane to the west of the library is paved up to the doors.
    slab(95.173,14.62,.12,16.118,61.281,.178,'石径')
    slab(93.211,76.18,.119,12.137,62.124,.182,'石径')
    for x,y,w,d in [(47.391,22.584,3.203,16.714),(47.298,41.659,2.983,7.236),
                    (90.269,27.486,3.339,20.632),(90.227,-8.791,3.275,10.57)]:
        slab(x,y,.244,w,d,.172,'水泥')
        slab(x,y,.253,w-.234,d-.228,.082,'草坪')
    for x,y in [(51.177,31.648),(51.181,38.483),(51.173,21.382)]:
        pole(x,y,.108,3.319,.167,'铅灰')
        pole(x,y,3.381,1.237,.164,'冷灯')
        pole(x,y,4.609,.187,.195,'铁艺')
    for j in range(5):
        x=57.469+1.761*j
        box(x,39.143,.135,1.959,.081,.013,'白线')
    lots.cycles(65.644,21.21,35,pi/2,z=.131)
    # P061f. The northernmost bicycle enclosure stops short of the lane.
    lots.cycles(65.731,42.468,12,pi/2,z=.131,density=.76)
    for x in (64.649,66.852):
        box(x,42.482,.134,.068,8.453,.011,'白线')
    box(65.747,46.629,.133,2.218,.067,.011,'白线')
    pole(66.83,47.817,.122,.186,.264,'石板',16,.211)
    blob(66.83,47.817,.493,.297,.297,.314,'石板',16,10)
    lots.cycles(58.799,9.301,13,0,z=.133)
    lots.cycles(61.91,37.177,14,pi,z=.132)
    lots.cycles(92.667,-10.538,11,pi/2,z=.122)
    lots.parking(54.09,23.694,6,-pi/2,z=.128,p=.44,lines=False)
    flush('北侧庭院 · 地坪和车位')
    collection('06 · 植物/行政楼内院')
    for x,y in [(63.612,15.933),(63.595,25.479),(64.219,33.742)]:
        tree('悬铃木',x,y,u(12.347,14.894),.912,.13)
    for x,y in [(90.111,-8.82),(89.829,21.656),(90.097,32.087)]:
        tree('白蜡',x,y,u(6.354,8.718),.82,.239)
    for y in (-14.95,-9.468):border(52.602,y-.941,52.605,y+.954,.866,.69,'红',1.343)
    for y in [16.3,18.7,41.438]:
        shrub(47.026,y,.857,.83,.251,'green')
    meadow(90.35,-8.578,2.884,9.827,.331,.256,'麦冬',.483)
def build():
    init();seed('校史与行政')
    collection('03 · 图书与文化/校史馆')
    museum()
    collection('03 · 图书与文化/宣传栏')
    kiosk()
    collection('02 · 教学与科研/综合办公楼')
    admin()
    landscape()
