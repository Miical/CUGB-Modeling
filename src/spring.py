"""春晖广场. Modelled from the 2022 place-name photo, 009/010 and hotel views.
Dimensions estimated from railing modules and the alignment of the portico.
"""
from craft import *
import park, sport, lots
from materials import mat
from botany import tree
from understory import hedge,shrub,meadow,border

Y=6.165
def init():
    park.init();sport.init()
    if '旗红' not in mats:
        mat('旗红','e8211d',.661,grain=(16,.08,.002));mat('旗黄','ffdf17',.51)
        mat('池石','5b584e',.26,grain=(14,.27,.01))

def cloth(x,y,z,k):
    # Upright hoist. The cloth is a single folded sheet, so the reverse is
    # the mirror image. The five stars follow the 30 by 20 construction grid.
    unit=.084 if k==0 else .076
    def p(t,h,r=0):
        b=t/30;d=h/20
        wave=.0098*t*sin(t*.365-h*.251+k*.33)+.12*b*cos(h*.72+t*.04)
        return (x+wave+.016*t+r,y+.092+(t*.648-.003*t*t-.009*t*h)*unit,
                z-(h*.891+t*.625-.0027*h*t)*unit+.077*sin(t*.41+d)*b)
    n,m=72,44
    v=[p(30*i/n,20*j/m) for j in range(m+1) for i in range(n+1)]
    mesh(v,[(i,i+n+1,i+n+2,i+1) for j in range(m) for i in range(j*(n+1),j*(n+1)+n)],'旗红' if not k else '白线',True)
    def motif(pts,ctr,col):
        for s in (-1,1):
            for a,b in zip(pts,pts[1:]+pts[:1]):
                for j in range(8):
                    def f(a,j):return (mix(ctr[0],a[0],j/8),mix(ctr[1],a[1],j/8))
                    corners=[f(a,j),f(a,j+1),f(b,j+1),f(b,j)] if j else [ctr,f(a,1),f(b,1)]
                    face([p(*q,.007*s) for q in corners],col)
    if not k:
        for A,B in [(5,5),(10,2),(12,4),(12,7),(10,9)]:
            r=3 if A==5 else 1
            a=-pi/2 if A==5 else atan2(5-B,5-A)
            pts=[circ(A,B,r*(1 if i%2==0 else .381966),a+pi*i/5) for i in range(10)]
            motif(pts,(A,B),'旗黄')
    else:
        # A small, original compass device in lieu of a printed logo.
        c='校名红' if k==1 else '地大蓝'
        motif([circ(13,10,3.22 if i%2 else 5.13,pi*i/8) for i in range(16)],(13,10),c)
    for z1 in (z,z-unit*17.76):rod((x,y,z1),(x,y+.141,z1),.018,'白铝')
    flush(['国旗 · 折面','会务旗 · 南','会务旗 · 北'][k])
def flags():
    x=-319.197
    for j,(l,d) in enumerate([(3.53,10.91),(3.274,10.674),(2.991,10.382),(2.72,10.017)]):
        slab(x,Y,.367+.162*j,l,d,.194,'深花岗岩')
    slab(x,Y,.93,1.95,9.175,.108,'池石')
    for k,dt in enumerate([0,-2.978,2.978]):
        y=Y+dt;h=12.7 if not k else 11.864
        lathe(x,y,[(.898,.285),(.97,.298),(1.12,.149),(1.57,.112),(h,.063)],'亮钢',20)
        blob(x,y,h,.101,.101,.11,'亮钢',12)
        pole(x,y-.145,1.845,h-1.93,.009,'铅灰',6)
        bar((x,y-.082,1.79),(x,y-.156,1.938),.025,.024,'铅灰')
        flush('旗座与旗杆')
        cloth(x,y,h-.188,k)
def bowpanel(length,n,height=.884,m='瓷白'):
    for h in (.164,height-.154):box(0,0,h,length,.027,.023,m)
    pitch=(length-.149)/n
    for j in range(n):
        t=(j-(n-1)/2)*pitch
        r=pitch*.458
        for s in [-1,1]:pole(t+s*r,0,.142,height-.142-r,.0095,m,5)
        loop(t,0,height-r,r,.0095,m,7,axis='y',end=pi)
    return flush('白色连拱护栏',True)
def pool():
    x=-305.493;y=Y
    # White removable guard on four sides. Two water channels and central cluster.
    panel=bowpanel(2.8,12,1.021)
    for s in (-1,1):
        for j in range(4):
            t=2.8*(j-1.5)
            put(panel,(x+t,y+s*5.6,.37))
            put(panel,(x+s*5.6,y+t,.37),pi/2)
        for j in range(4):
            t=s*2.8*(j-2)
            for x0,y0 in [(x+t,y+5.6*s),(x+5.6*s,y-t)]:
                slab(x0,y0,.43,.316,.323,.077,'铁艺')
                pole(x0,y0,.406,.945,.053,'白铝')
                pole(x0,y0,1.357,.082,.067,'瓷白',8,.026)
    flush('水池 · 四边护栏')
    for s in [-1,1]:
        for x1,y1,dx,dy in [(x+4.291*s,y,1.55,10.543),(x,y+s*4.362,7.042,1.813)]:
            slab(x1,y1,.382,dx+.136,dy+.141,.079,'池石')
            slab(x1,y1,.386,dx,dy,.033,'淼园 · 浅水')
    slab(x,y,.394,6.941,6.832,.054,'凝灰铺地')
    pole(x,y,.378,.039,2.381,'深石',72)
    pole(x,y,.406,.016,2.172,'淼园 · 浅水',72)
    seed('春晖花岗岩')
    for j in range(16):
        a=j*tau/16;X,B=circ(x,y,1.817,a)
        h=u(.391,1.024)
        v=[(X+r*cos(a+i*tau/7),B+r*sin(a+i*tau/7),.398+(h+u(-.116,.107))*k) for k,r in [(0,.313),(1,.281)] for i in range(7)]
        mesh(v,bridge(7)+[tuple(range(7,14))],'池石')
        pole(X,B,.415,h+.118,.029,'亮钢',8)
        pole(X,B,.485+h,.042,.037,'门铜',10)
    flush('静水 · 环池与石柱喷嘴')
    for s in [-1,1]:
        for x1 in [-296.122,-310.751]:
            pole(x1,y+s*4.35,.36,.018,.197,'铅灰',24)
            for i in range(-3,4):
                box(x1+i*.044,y+s*4.35,.38,.022,.285-.012*i*i,.006,'玄')
def square():
    collection('05 · 四季广场与六园/春晖广场')
    with place('春晖广场 · 会议中心西') as o:
        o['依据']='R000_022、P009b、P010l、R283_bg00。水池平面和旗帜图案为近似，静水状态。'
        for j,(w,d) in enumerate([(31.665,31.993),(30.75,31.094)]):
            slab(-306.927,Y,.208+j*.159,w,d,.213,'石板' if not j else '院铺')
        for s in (-1,1):
            for t in (12.995,14.662):
                slab(-306.927,Y+t*s,.369,30.334,.272,.026,'石板')
                slab(-306.927+t*s,Y,.37,.308,30.488,.028,'石板')
        flush('春晖 · 两级台地')
        with place('环池 · 喷泉',x=-305.493*.095,y=Y*.095) as pool_ob:
            pool_ob.scale=(.905,.905,1)
            pool()
        flags()
    with place('西庭 · 停车与坐凳'):
        slab(-310.646,47.14,.126,32.227,29.291,.148,'防滑砖')
        for x,a in [(-323.379,-pi/2),(-311.149,pi/2),(-305.673,-pi/2),(-295.928,pi/2)]:
            lots.parking(x,47.652,9,a,z=.127)
        lots.cycles(-300.155,-18.718,10,pi)
        for s in (-1,1):
            for x in (-312.381,-300.125):
                park.seat(x,Y+s*14.696,.367,0 if s==1 else pi,2.19,True)
        for y in (26.993,-14.903):
            park.shortlamp(-296.57,y,.124)
        for s in [-1,1]:
            slab(-306.462,Y+18.994*s,.136,29.761,5.37,.134,'地被')
        for y in (-12.114,23.803):
            slab(-323.942,y,.139,3.344,10.935,.142,'林阴')
        for j in range(5):
            x=-318+j*5.873
            slab(x,-19.467,.118,4.13,.755,.065,'石板')
    collection('06 · 植物/春晖广场')
    with place('旱柳与杨树'):
        for s in (-1,1):
            for i,x in enumerate([-317.38,-308.66,-300.659,-295.108]):
                tree('垂柳' if i<3 or s>0 else '国槐',x,Y+s*u(17.5,19.22),u(10.884,14.603),u(.88,1.066),.14)
                shrub(x-1,Y+18*s,1.095,.811,.13)
            hedge(-320.3,Y+s*20.444,-296.016,Y+s*20.444,.783,.896,.133)
            meadow(-308,Y+17.31*s,24.647,1.23,.902,.133,'草')
        for x in (-324.327,-314.672,-306.317,-299.157):
            tree('白蜡',x,29.447+u(-.41,.52),u(7,9.23),.913,.074)
        for y in np.arange(-10,30,6.424):tree('毛白杨',-324.74+u(-.543,.555),y,u(17.36,22.6),z=.114)
        hedge(-324,-18.73,-324,31,.821,.862,.1)
        border(-323.4,-6.114,-323.4,18.313,.561,.09,'白',.81)

def west_kiosk():
    # P010 in front of the portico. Pale folded stainless-steel cabin with
    # full-height corner glass. Keep an open lane beside the retractable gate.
    from east import accordion
    collection('08 · 会务与后勤/国际会议中心')
    with place('摇篮路 · 西门岗亭与导向牌'):
        x,y=-292.156,-10.343
        slab(x,y,.192,2.837,2.923,.219,'花岗灰')
        base(x,y,.185,2.231,2.192,.944,'不锈钢')
        base(x,y,1.114,2.124,2.177,1.278,'玻4')
        for i in [-1,1]:
            for j in [-1,1]:
                box(x+1.021*i,y+1.053*j,1.474,.172,.155,2.413,'拉丝钢')
            for o in [-1,0,1]:
                box(x+1.087*i,y+o*.665,1.763,.086,.047,1.386,'深铝')
                box(x+o*.658,y+1.094*i,1.763,.053,.043,1.386,'深铝')
        for k in [.32,1.143,2.327]:box(x,y,k,2.296,2.293,.096,'深铝')
        box(x,y,2.539,2.447,2.394,.351,'不锈钢')
        box(x,y,2.764,2.713,2.627,.128,'银灰')
        box(x,y,2.841,2.728,2.647,.055,'深铝')
        door(x,y+1.133,.187,.864,2.11,pi,1)
        box(x+1.112,y-.224,.734,.047,1.163,.069,'白线')
        x0=-290.765
        box(x0,y-.274,.149,.604,.933,.251,'水泥')
        accordion(x0,y-.274,0,2.248,.329)
        for w,b,z,h,k in [(.742,.471,1.968,3.881,'锈钢'),(.731,.094,2.217,3.383,'花岗红'),
                          (.767,.484,.219,.278,'深花岗岩')]:
            box(-294.384,-17.119-(.231 if b<.1 else 0),z,w,b,h,k,-.258)
        for j,c in enumerate('地大国际会议中心'):
            text(c,*off(-294.384,-17.119,-.258,0,-.299),3.175-j*.278,.193,.196,'门铜',-.258,.011,'印')
        for s in [-1,1]:
            bar((*off(-294.384,-17.119,-.258,.134,-.304),.704),
                (*off(-294.384,-17.119,-.258,-.013,-.304),.704+.131*s),.034,.029,'白字')
        box(*off(-294.384,-17.119,-.258,-.052,-.304),.704,.332,.028,.031,'白字',-.258)
        for i in range(90):
            x1=-294.992-i*.245
            box(x1,-17.153,.311,.128,.066,.418,'木隔片')
            tip=(x1,-17.153,.556)
            for s in [-1,1]:
                face([(x1+s*.064,-17.153+s*.033,.512),tip,(x1-s*.064,-17.153+s*.033,.512)],'木隔片')
        box(-305.909,-17.108,.326,22.038,.047,.044,'柚木')
        flush('岗亭 · 玻璃转角与不锈钢板')

def build():
    init();seed('春晖')
    square()
    west_kiosk()
