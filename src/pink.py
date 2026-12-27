"""学十四、十五、十六。Compare R242 bg22–24 with P015, 034 and 037.
The formerly open loggias now have long ribbons of white-framed sashes.
R803_008、009 与 P015b、P015r 互证学十四楼西院两侧封廊、树池座椅及弧棚。
学十六楼按 P001、P032、P034、R638、R661 及 R302 航拍修正。
"""
from dormkit import *
from residence12 import drain
import park

ribbons={}
H=3.236
def init_rose():
    if ribbons:return
    factory();park.init();seed('桃红')
    grid('桃红饰面','ce7d6c','d58172','b7715e',.067,.215,.004,.72,0,True)
    grid('桃红阳台','dc8f78','da8874','bd795e',.073,.231,.005,.62,0,True)
    mat('赭踢脚','a44e43',.602,grain=(4.615,.21,.007))
    for panes,k in [(panes,k) for panes in (5,4) for k in range(11)]:
        pitch=panes*.754
        # One window bay and the next solid breast underneath it.
        base(0,-.497,0,pitch+.046,1.026,1.052,'桃红阳台')
        box(0,-.433,H-.056,pitch+.047,1.111,.135,'桃粉')
        box(0,-1.026,1.068,pitch+.056,.102,.081,'白铝')
        for i in range(panes):
            t=(i-(panes-1)*.5)*.754
            g=choice(['玻0','玻1','玻2','玻3','玻4','玻6','玻5','玻5','亮1','亮2'])
            if k in (1,3):g='玻6'
            if k==8:g='亮3'
            box(t,-.951,2.139,.763,.051,2.138,g)
            box(t,-1.041,2.754,.765,.083,.045,'白铝')
            if i in (0,1,3) and R.random()<.471:
                clr=choice(['烟','深铝','铝窗','灰蓝','厚纸','木隔片'])
                w=u(.122,.36)
                box(t+.33-w*.5,-.984,1.928,w,.014,1.64,clr)
                for j in range(3):
                    box(t+.301-j*w/3,-.994,1.923,.018,.012,1.619,'灰影')
        for j in range(1+panes):box((j-panes*.5)*.754,-1.02,2.114,.049,.096,2.183,'白铝')
        if k==0 or k==9:
            box(.754*(1-(panes-1)*.5),-.986,1.927,.686,.038,1.666,'玄')
            box(.754*(1-(panes-1)*.5),-1.022,2.602,.771,.064,.036,'铝窗')
            clothing(.754*(1-(panes-1)*.5),-1.021,2.404,.403,.625,'灰蓝' if not k else '浅红')
        if k==10:
            for j in range(5*panes+1):box((j-2.5*panes)*.144,-1.091,2.106,.018,.028,2.113,'铝窗')
            for j in range(2):box(0,-1.094,1.821+j*.426,pitch+.038,.031,.029,'铝窗')
        ribbons[panes,k]=flush('学十四至十六 · %d扇封廊 %02d'%(panes,k),True)

def band(x,y,a,w,n,f,low=True,ends='lr',length=1.129,panes=5,ac=None,skip=()):
    p,B=frames(x,y,a)
    L=w/n
    h=1 if low else 0
    st=.316+H*(1-h)
    if low and not skip:B(0,length*.469,.139,w+.015,length*1.026,.369,'赭踢脚')
    for i in range(n):
        t=(i-(n-1)*.5)*L
        if low and skip and i not in skip:
            B(t,length*.469,.139,L+.015,length*1.026,.369,'赭踢脚')
        for j in range(1-h,f):
            if not j and i in skip:continue
            z=.316+j*H
            k=10 if j==0 else R.randrange(10)
            put(ribbons[panes,k],(*p(t,0),z),a,(L/(panes*.754+.041),length,1))
            if ac is None and i%2 and not (j==0 and R.random()<.181):
                for s in (-1,1):
                    if R.random()<.926:
                        put(units['small'],(*p(t-.497*L+s*.522,length+.233),z+.541),a)
        if i%4==1 and ac is None:
            b=t-.496*L
            pole(*p(b,length+.166),st,H*f+.825-st,.04,'银灰')
            for j in range(f):
                if j==0 and not low:continue
                B(b,length+.082,.906+j*H,.112,.226,.037,'白铝')
    if ac:
        for j in range(1-h,f):
            for c in ac:
                if isinstance(c,tuple):
                    offset,start=c
                    if j<start:continue
                else:offset=c
                put(units['small'],(*p(offset,length+.229),.793+j*H),a)
    for s in [-1,1]:
        t=(w*.5-.057)*s
        for j in range(1-h,f):
            z=.316+H*j
            if (not j and ((0 if s<0 else n-1) in skip)):continue
            if ('l' if s==-1 else 'r') in ends:
                B(t,length*.478,z+.532,.133,length*.998,1.062,'桃红阳台')
                window(*p(t+.032*s,length*.496),z+2.129,length*.888,2.067,a+s*pi/2,'band','白铝',detail=1)
            else:B(t,length*.38,z+H*.49,.182,length*1.152,H,'桃红阳台')
    B(0,length*.46,H*f+.512,w+.193,length*1.354,.501,'桃红阳台')
    B(0,length*.49,H*f+.819,w+.235,length*1.424,.121,'檐口')
    if not low:B(0,length*.476,H+.32,w+.012,length*1.031,.229,'桃粉')

def vol(x,y,X,Y,f,style=0):
    w=X-x;d=Y-y;xc=(x+X)*.5;yc=(y+Y)*.5;h=.389+f*H
    base(xc,yc,.006,w,d,h,'桃红饰面')
    base(xc,yc,-.037,w+.069,d+.063,.461,'赭踢脚')
    roof(xc,yc,h+.031,w,d,style)
    for s in [-1,1]:
        box(xc,yc+(d-.091)*s*.5,h+.243,w+.092,.163,.503,'桃红阳台')
        box(xc+(w-.091)*s*.5,yc,h+.237,.153,d-.013,.489,'桃红阳台')
        box(xc,yc+(d-.11)*s*.5,h+.522,w+.153,.224,.087,'石板')
        box(xc+(w-.108)*s*.5,yc,h+.521,.209,d+.079,.087,'石板')
def stair(x,y,a,f,cols=1):
    p,B=frames(x,y,a)
    for j in range(f):
        z=.358+H*j
        for i in range(cols):
            t=(i+.5-cols*.5)*3.379
            window(*p(t,.045),z+1.644,1.612,1.481,a,'band','白铝',detail=2,embed=.115)
    drain(*p(cols*1.587+.471,.011),a,H*f+.542,out=None)

def drape(x,y,a,w,h,m):
    # A soft U-fold sits on the upper rail, with a stitched lower stripe.
    verts=[];faces=[]
    slices=11
    for j,(s,t) in enumerate([(-1,1),(-1,.871),(-1,.816),(-1,.404),(-1,.086),
                              (-.91,.017),(-.37,.003),(.32,0),(.91,.021),(1,.086),
                              (1,.369),(1,.723),(1,.771),(1,.922)]):
        for i in range(slices+1):
            r=i/slices
            p=w*(r-.493+t*.021*sin(8*r+2.873*t))
            d=s*(.063+.043*t+t*.054*cos(19*r+1.867*t))
            z=2.093-t*(h+.058*cos(r*5.744)+.044*r)
            verts.append((*off(x,y,a,p,d),z))
            k=len(verts)-1
            if i and j:faces.append((k-slices-2,k-slices-1,k,k-1))
    mesh(verts,faces,m,True)
    # The coloured hem consists of two rows of the cloth's own faces.
    from core import slots,indices
    for ix in (1,11):
        start=len(slots)-len(faces)+ix*slices
        slots[start:start+slices]=[indices.setdefault('灰蓝',len(indices))]*slices

def rack(x,y,n,a):
    for j in range(n):
        X,Y=off(x,y,a,(j-n*.5)*2.714,0)
        for s in (-1,1):
            x1,y1=off(X,Y,a,1.286*s,0)
            bar((*off(x1,y1,a,0,-.471),.158),(*off(x1,y1,a,0,.471),.158),.077,.069,'铁艺')
            pole(x1,y1,.137,1.969,.047,'铅灰')
        rod((*off(X,Y,a,1.286,0),2.062),(*off(X,Y,a,-1.286,0),2.062),.041,'拉丝钢')
        for t in (-.613,.63):
            if R.random()>.18:
                # Quilts are parallel to the movable rails.
                A=off(X,Y,a,t,0)
                m=choice(['白铝','粉砖','灰蓝','厚纸','绣球','银灰'])
                drape(*A,a,1.124,u(1.211,1.536),m)

# The central wall of 学十四 faces the west courtyard. The left and
# right arms of the U have enclosed galleries, with an overhang above
# each gable. P015b/r, R803_008/009, R612_007 and R242_bg22 (before glazing).
def screen14(p,t,z):
    # Folded metal sunshades. The narrow rails below carry a few items
    # of laundry as on P015. The last stairwell bay has no awning.
    def q(w,a):return (*p(t+w,.071+.776*sin(a)),z+.96-.548*(1-cos(a)))
    ang=1.347
    for j in range(6):
        a=ang*j/6;b=ang*(j+1)/6
        quad(q(-.993,a),q(-.993,b),q(.993,b),q(.993,a),'铝窗' if j%2 else '银灰')
        rod(q(-.994,a),q(.994,a),.017,'铅灰',5)
        for s in [-.988,.988]:rod(q(s,a),q(s,b),.021,'白钢网',5)
    for s in [-.984,.984]:
        rod(q(s,0),(*p(t+s,-.031),z+.96),.024,'铝窗',6)
        rod(q(s,ang),(*p(t+s,-.031),z+.248),.019,'拉丝钢',5)
        rod(q(s,0),q(s,ang),.019,'拉丝钢',5)
    for s in [-.892,.892]:
        rod((*p(t+s,-.027),z-.32),(*p(t+s,.54),z-.671),.019,'铅灰',6)
    rod((*p(t-.963,.543),z-.67),(*p(t+.963,.543),z-.67),.016,'拉丝钢',6)
    if R.random()<.223:
        for i in range(2):
            c=t-.224+.475*i
            e=z-u(1.115,1.344)
            def pt(dx,r):return (*p(c+dx,.565+u(-.06,.04)),r)
            # Keep both shoulders attached to the wire even on a breezy day.
            l,r=(pt(k,z-.836) for k in [-.154,.154])
            for q0 in (l,r):rod(q0,(*p(c,.541),z-.668),.009,'铝窗',5)
            bl,br,tr,tl=pt(-.162,e),pt(.184,e),pt(.172,z-.794),pt(-.163,z-.795)
            for q0,q1 in ((l,tl),(r,tr)):rod(q0,q1,.007,'铝窗',5)
            quad(bl,br,tr,tl,choice(['白铝','烟','天蓝漆','浅红']))

def hall14(x,y,a):
    p,B=frames(x,y,a)
    for i,t in enumerate([-11.486,-8.443,-5.41,-2.38,.651,3.682,6.715,9.742]):
        for j in range(5):
            if i==4 and not j:continue
            z=2.096+j*H
            window(*p(t,.037),z,1.554 if i==7 else 1.67,1.363,a,
                   'guard' if not j else 'plain','铝窗',detail=2,embed=.057)
            if j:
                for u0 in [-.513,.333] if i==7 else [0]:B(t+u0,.153,z,.059,.042,1.317,'铝窗')
                if i<7:screen14(p,t,z)
    for t in [-10.342,-6.91,8.296,12.172]:
        pole(*p(t,.122),.268,16.322,.053,'白钢网')
        for j in range(6):B(t,.081,.52+3.118*j,.14,.219,.048,'银灰')
    for i,t in enumerate([-12.646,-6.96,-.849,5.199,12.578]):
        pole(*p(t+.32,.116),.231,15.147,.026,'银灰')
        for j in range(5):B(t+.32,.063,.917+H*j,.073,.202,.041,'铝窗')
        for j in range(5):
            if i in (0,4):
                if not j:continue
                put(units['pipe'],(*p(t,.198),2.57+j*H),a,(.824,.923,.95))
                continue
            if i==2 and not j:continue
            k=3 if i==2 and j==1 else 2
            for l in range(k):
                z=2.311+(.682 if not j else .192)+j*H-l*.656
                put(units['pipe'],(*p(t,.201),z),a,(.871,.928,.944))
    # A short glass vestibule with a central leaf left open.
    t=.761
    B(t,.864,.204,4.438,1.763,.143,'石板')
    B(t,.029,1.847,4.14,.142,3.203,'楼道')
    door(*p(t,.047),.263,1.644,2.583,a,2,'铝窗')
    B(t,.837,3.876,4.612,1.802,.127,'铅灰')
    B(t,.976,3.779,1.317,.149,.082,'冷灯')
    B(t,1.562,3.195,4.122,.077,1.109,'玻5')
    for z in (2.613,3.25,3.785):B(t,1.615,z,4.192,.099,.068,'白钢网')
    for s in (-1,1):
        for dt in (.821,2.057):B(t+dt*s,1.614,2.028,.077,.139,3.577,'白钢网')
        c=t+1.438*s
        B(c,1.578,.776,1.211,.119,1.053,'银灰')
        B(c,1.572,1.977,1.202,.071,1.261,'玻4')
        B(c,1.644,1.338,1.233,.107,.074,'白钢网')
        B(t+2.051*s,.812,.77,.09,1.566,1.02,'银灰')
        B(t+2.051*s,.826,2.528,.077,1.613,2.51,'玻5')
        for z in [1.337,2.606,3.23]:B(t+2.056*s,.813,z,.112,1.657,.071,'白钢网')
    B(t,1.673,.28,.659,.172,.022,'金黄')
    B(t+.65,.889,1.438,.068,1.222,2.236,'雨棚玻璃')
    for z in [.347,2.55]:B(t+.653,.909,z,.092,1.262,.073,'铝窗')
    for q in [.291,1.538]:B(t+.65,q,1.44,.075,.069,2.258,'铝窗')
    B(t+.651,.474,1.376,.186,.04,.684,'亮钢')
    practical('学十四 · 入口',(*p(t,.851),3.629),89)

def returns14():
    # Two service cabinets under the NW overhang. Avoid transcribing
    # unreadable lettering on the machines or the wall.
    p,B=frames(-113.657,74.892,-pi/2)
    for s in [-1,1]:
        t=-1.706+s*.587
        B(t,.422,1.186,1.142,.794,2.011,'天蓝漆' if s<0 else '银灰')
        B(t,.836,1.361,.929,.075,1.306,'玻2')
        for j in range(5):B(t,.888,.858+j*.239,.789,.043,.033,'铝窗')
        B(t,.857,.451,.726,.087,.185,'烟')
        B(t+.49,.892,1.132,.088,.061,.204,'黑漆')
    door(*p(2.56,.032),.291,1.091,2.544,-pi/2,1,'深铝')
    B(2.56,.469,.224,1.671,.936,.213,'花岗灰')
    p,B=frames(-113.643,27.02,-pi/2)
    B(0,.989,.215,4.061,2.196,.176,'花岗灰')
    B(0,1.033,3.321,3.83,2.145,.166,'铝窗')
    door(*p(0,1.703),.311,3.511,2.927,-pi/2,4,'白钢网')
    B(0,1.991,1.454,3.531,.077,.183,'深蓝漆')
    for s in [-1,1]:
        window(*p(1.751*s,.941),1.763,1.718,2.901,-pi/2+s*pi/2,'band','铝窗')
        B(1.951*s,.9,1.458,.083,1.891,.177,'深蓝漆')

def side14(x,y,a,n=4,dx=7.107):
    # P014, P021–023. The white boxes below the grilles line up with
    # the pairs of outdoor units mounted between floors.
    p,B=frames(x,y,a)
    offsets=[]
    for i in range(n):
        t=(i+.5-n*.5)*dx
        offsets.extend([(t-.511,1),(t+.511,1)])
        B(t,1.779,.776,2.021,.467,1.245,'白钢网')
        B(t,2.019,.779,1.91,.061,1.122,'铝窗')
        for j in range(15):B(t,2.069,.261+.074*j,1.929,.084,.041,'白钢网')
        B(t,2.097,.77,.052,.061,1.135,'白铝')
        pole(*p(t,1.591),1.197,15.147,.04,'银灰')
    band(x,y,a,29.32,8,5,length=1.479,ac=offsets)

def tree_seat14(x,y):
    # R803_009, P015r. The four-sided seat is set on a square stone plinth.
    # Register the same four sitting directions as the other campus benches.
    for s in (-1,1):
        park.seats.append((park.C.parent,x+1.012*s,y,.171,s*pi/2,2.437,True))
        park.seats.append((park.C.parent,x,y+1.012*s,.171,pi if s>0 else 0,1.49,True))
    def ring(r,d,z,h,m):
        for s in (-1,1):
            box(x+s*r,y,z,d,2*r+d,h,m)
            box(x,y+s*r,z,2*r-d-.002,d,h,m)
    slab(x,y,.481,1.445,1.445,.331,'种植土')
    ring(.928,.484,.337,.378,'花岗灰')
    ring(.973,.556,.548,.064,'石板')
    # Wood deck and five horizontal courses on a slightly inclined frame.
    top=.171+park.seat_height[True]
    for s in (-1,1):
        for j in range(4):
            d=s*(.797+.122*j)
            box(x+d,y,top-.023,.114,2.438,.046,'柚木')
            box(x,y+d,top-.023,1.477,.114,.046,'柚木')
        for t in (-.47,.47):
            bar((x+.79*s,y+t,.539),(x+.675*s,y+t,top+.37),.036,.041,'铁艺')
            bar((x+t,y+.79*s,.539),(x+t,y+.675*s,top+.37),.036,.041,'铁艺')
    for j in range(5):ring(.797-.021*j,.046,top+.032+j*.081,.064,'柚木')

def east14():
    mat('十四杆','2f7253',.33,.4)
    collection('07 · 学生公寓/学十四楼')
    seed('学十四')
    with place('学十四楼 · 夏日广场侧',way=298) as ob:
        ob['校准']='P015、P021–023，R612、R646、R803_008、009。五层。院中七列弧棚、一列素窗，西端架空。东面及屋面缺少近照的部分推定。'
        vol(-98.229,36.278,-84.302,66.757,5,1)
        vol(-113.637,22.396,-84.293,36.287,5)
        vol(-113.648,66.749,-84.313,80.977,5)
        flush('学十四 · 退进的粉色墙面')
        hall14(-98.241,51.507,-pi/2)
        flush('学十四 · 弧形晒衣棚与门厅')
        for s in (-1,1):
            y=29.327 if s<0 else 73.837
            band(-113.658,y,-pi/2,13.783,4,5,False,'lr',1.479,ac=[])
            band(-105.982,36.295 if s<0 else 66.738,pi/2*(1-s),15.355,4,5)
            side14(-98.964,80.969 if s>0 else 22.383,pi if s>0 else 0)
            band(-84.278,y,pi/2,13.861,4,5)
            box(-113.693,81.684 if s>0 else 21.672,7.308,.144,1.384,.348,'铝窗')
            plaque(14,-113.774,81.684 if s>0 else 21.672,7.308,-pi/2)
        band(-84.237,51.478,pi/2,21.716,6,5)
        for y in (38.495,64.521):stair(-84.246,y,pi/2,5)
        returns14()
        flush('学十四楼 · 四面封廊与两端出入口')
    with place('学十四 · 西院及周边'):
        slab(-107.313,51.471,.169,18.374,30.539,.157,'通砖')
        slab(-115.071,51.521,.168,2.915,61.641,.138,'通砖')
        slab(-98.464,85.814,.129,38.121,9.69,.156,'凝灰铺地')
        slab(-97.937,18.96,.132,40.29,5.672,.123,'通砖')
        for y in [33.61,66.698]:
            box(-116.531,y,.155,.128,24.218,.122,'石板')
            box(-116.871,y,.144,.273,.54,.026,'铅灰')
            for i in range(9):box(-116.868,y+.053*i-.211,.155,.217,.028,.011,'烟')
        for y in [46.866,56.656]:box(-108.831,y,.171,14.914,.072,.011,'白线')
        for y in [45.03,58.525]:
            box(-114.058,y,.179,1.796,1.024,.024,'石板')
            for i in range(6):box(-114.023,y-.401+.156*i,.197,1.607,.036,.018,'铝窗')
        # The seat surrounds the single large tree on the north side.
        tree_seat14(-111.445,59.033)
        rack(-104.932,44.584,3,0)
        rack(-104.536,57.614,2,0)
        # Taller fixed green rail beside the removable racks.
        for X in [-110.027,-106.045,-102.064]:
            pole(X,56.997,.161,2.129,.039,'十四杆')
            box(X,56.996,.188,.112,.36,.041,'铁艺')
        rod((-110.041,56.999,2.264),(-102.053,56.999,2.264),.022,'十四杆')
        lots.parking(-101.071,87.773,4,0,z=.144,p=.74,lines=False)
        slab(-81.433,51.691,.157,2.894,57.181,.113,'短草')
        for j in range(9):
            x=-85.221-3.479*j;y=84.526
            slab(x,y,.158,1.211,1.241,.086,'石板')
            slab(x,y,.165,1.086,1.111,.044,'种植土')
        flush('学十四 · 晾被架、树池坐凳与排水沟')
    collection('06 · 植物/学十四楼')
    tree('国槐',-111.445,59.033,11.321,.943,.472)
    for y in (63.208,39.831):
        for j in range(4):tree('垂柳',-110.932+j*2.823,y,u(3.421,3.989),.913,.159)
    for j in range(9):
        tree('龙柏',-85.221-j*3.479,84.526,u(9.155,13.329),.734,.149)
    hedge(-81.147,23.628,-81.147,79.546,.974,1.735,.157)
    for j in range(9):tree('龙柏',-81.284,24.703+j*6.665,u(6.411,9.836),.782,.157)

def east15():
    # P035–037. A narrow gate among three rows of plain windows divides
    # the two sections of the glazed east front. The end under the high
    # vertical slit on the north face is mostly a blank wall.
    band(-7.835,38.749,pi/2,10.923,3,6,ac=[-3.044,.617,1.62])
    band(-7.829,18.717,pi/2,8.311,2,6,ac=[-.518,.518])
    p,B=frames(-7.877,27.897,pi/2)
    for t in [-3.406,.027,3.281]:
        for j in range(6):
            if t>3 and not j:continue
            window(*p(t,.031),1.973+j*H,1.797,1.393,pi/2,'band','白铝',detail=2,embed=.048)
    t=3.282
    door(*p(t,.026),.209,1.523,2.297,pi/2,2,'铝窗')
    B(t,.667,.165,2.212,1.366,.094,'石板')
    B(t,.614,2.827,2.345,1.297,.277,'白钢网')
    B(t,.721,2.969,2.378,1.361,.052,'铅灰')
    B(t,.521,2.677,.821,.152,.048,'冷灯')
    for b in (2.006,15.22):
        pole(*p(b,.117),.178,19.799,.061,'白铝')
        for j in range(7):B(b,.104,.856+j*3.095,.163,.237,.04,'灰白')
    B(1.716,.133,3.241,13.01,.09,.081,'白钢网')
    p,B=frames(-14.599,44.261,pi)
    for j in range(1,6):
        z=1.464+j*H
        window(*p(.111,.012),z,.433,1.628,pi,'plain','赭踢脚')
        B(.109,.161,z+.082,.419,.038,.046,'赭踢脚')
    B(.079,.081,1.576,1.537,.197,2.939,'藏红门')
    B(.077,.185,1.554,.043,.056,2.814,'赤陶')
    B(.088,.192,2.513,1.494,.063,.047,'赤陶')
    B(.164,.232,1.321,.057,.066,.416,'拉丝钢')
    for h in (1.151,1.491):B(.164,.192,h,.041,.072,.039,'拉丝钢')
    B(1.97,.816,3.366,4.31,1.684,.143,'白钢网')
    for v in (.041,3.884):
        rod((*p(v,.12),3.814),(*p(v,1.477),3.369),.026,'铅灰')
    drain(*p(-4.318,.02),pi,H*6+.494,out=None)

def lattice(x,y,X,Y):
    # Paired rails and the sparse diamond ornament seen through the
    # trees in the older courtyard photograph, retained as an estimate.
    L=hypot(X-x,Y-y)
    k=max(1,round(L/2.335))
    rail(x,y,X,Y,.125,1.684,L/k+.016,'铁艺',12)
    for i in range(k):
        def pt(a,z):return (mix(x,X,(i+.5+a)/k),mix(y,Y,(i+.5+a)/k),z)
        for j in [-1,1]:
            path([pt(-.423,1.41),pt(-.198,1.41+.204*j),pt(0,1.41),
                 pt(.198,1.41+.204*j),pt(.423,1.41)],.013,'铁艺',5)

def mid15():
    seed('学十五');mat('藏红门','792a29',.471,.19)
    collection('07 · 学生公寓/学十五楼')
    with place('学十五楼 · 中北路西',way=393) as ob:
        ob['校准']='P035–037 东墙封窗、侧门与北端窄窗。R639_006 学九和十五之间的大门、小门。院内按 R242 bg23 的旧阳台与花格栏杆推定改造后外观。'
        vol(-62.476,14.531,-7.887,30.414,6,1)
        vol(-62.458,30.411,-45.891,44.157,6)
        vol(-21.314,30.396,-7.894,44.264,6)
        band(-35.188,14.503,0,54.272,14,6,skip=(11,),ac=[(i*7.683+s*.516,1 if i==2 else 0) for i in range(-3,4) for s in [-1,1]])
        # The small door on R639_006 is an approximate location.
        x=-35.188+4.5*54.272/14
        door(x,14.469,.171,1.721,2.79,0,2,'铝窗')
        box(x,13.816,.151,3.823,1.478,.096,'花岗灰')
        box(x,13.914,3.51,3.873,1.242,.223,'桃粉')
        for q in [-1,1]:box(x+q*1.916,13.961,1.806,.121,1.251,3.358,'桃红阳台')
        band(-62.484,29.319,-pi/2,29.501,8,6)
        # R363_016 and P014r. West-facing sign, between glazing bands.
        box(-63.601,16.353,7.271,.128,1.624,.494,'铝窗')
        plaque(15,-63.669,16.353,7.271,-pi/2)
        east15()
        band(-54.219,44.163,pi,16.467,4,6,False)
        band(-45.863,37.422,pi/2,13.528,4,6)
        band(-21.343,37.377,-pi/2,13.556,4,6)
        band(-33.589,30.423,pi,24.362,7,6,skip=(3,),ac=[(j*7.077+s*.492,1 if j==0 else 0) for j in (-1,0,1) for s in [-1,1]])
        door(-33.589,30.469,.163,2.784,2.913,pi,4,'铝窗')
        box(-33.589,31.213,3.511,3.719,1.657,.217,'桃粉')
        for q in [-1,1]:box(-33.589+q*1.703,30.96,1.797,.153,1.239,3.418,'桃红阳台')
        flush('学十五 · 封廊、北墙与三侧入口')
    with place('学十五 · 北院和东侧山墙'):
        slab(-33.991,38.46,.124,24.072,16.196,.147,'通砖')
        slab(-2.524,29.424,.135,8.349,29.769,.163,'短草')
        slab(-1.509,31.18,.153,12.764,2.319,.161,'石径')
        slab(-15.028,44.878,.166,4.193,1.438,.171,'石径')
        for y in (16.279,23.412,35.009,43.562):
            pole(.257,y,.127,.522,.098,'铅灰')
            pole(.257,y,.647,.145,.085,'冷灯')
            pole(.257,y,.791,.049,.104,'铁艺')
        lattice(-44.786,44.272,-35.39,44.272)
        lattice(-31.938,44.272,-22.743,44.272)
        rack(-25.866,38.649,2,0);rack(-38.714,36.923,2,0)
        # Two short lines stay clear of the central pedestrian opening.
        for x in (-40.067,-27.084):lots.cycles(x,42.814,12,pi,z=.127,ratio=.194)
        trees=[(-42.382,40.841),(-24.514,40.955)]
        for x,y in trees:
            slab(x,y,.165,1.542,1.541,.104,'石板')
            slab(x,y,.177,1.352,1.351,.078,'种植土')
        # The main gate of the passage is shown open for circulation.
        lattice(-6.854,-1.472,-6.854,3.701)
        lattice(-6.854,8.151,-6.854,13.662)
        for y in (3.699,8.146):
            box(-6.854,y,1.121,.311,.272,2.035,'铅灰')
            lattice(-8.841,y,-6.814,y)
        slab(-66.354,29.246,.133,4.501,29.294,.151,'短草')
        flush('学十五 · 围栏、树池、晒架与通道灯')
    collection('06 · 植物/学十五楼东侧')
    for y in (16.072,21.427,26.648,34.31,39.304,43.718):
        tree('红枫',-3.676,y,u(2.914,3.397),.799,.117)
    for y in (16.311,33.823,41.811):
        tree('银杏',1.217,y,u(10.731,12.314),.861,.131)
    for x,y in trees:tree('海棠',x,y,4.567,.764,.165)
    for j in range(5):tree('国槐',-66.418,16.119+j*6.578,u(7.776,10.757),.799,.112)
    hedge(-67.622,15.017,-67.622,43.486,.696,.955,.119)
    border(-68.112,15.044,-68.112,43.169,.663,.136,'红',1.44)

# 学十六楼。P001 shows a six-bay main wing, two stairwell windows per
# floor and a four-bay southern return. White frames divide each bay in four.
W16=-20.358
NW16=-27.485
E16=-4.847
N16=-42.231
J16=-62.906
S16=-103.831
DZ16=1.284
WEST16=-78.894
STEP16=.149
TREAD16=.317
LEVEL16=.147+9*STEP16-DZ16

def raised_flight(x,y,a,w):
    """Open sides beneath the first few steps, as on the 2024 exercise photos."""
    p,B=frames(x,y,a)
    def point(t,j,h=0):
        return (*p(t,(j+.311)*TREAD16),LEVEL16-j*STEP16+h)
    for i in range(9):
        loc=(i+.5)*TREAD16
        z=LEVEL16-i*STEP16
        B(0,loc,z-.101,w,TREAD16+.012,.202,'花岗灰')
        B(0,loc+.131,z-.022,w+.021,.087,.054,'石板')
        B(0,loc+.11,z+.002,w-.12,.029,.008,'铅灰')
    for s in (-1,1):
        t=(w*.5-.193)*s
        for j in (0,3,6,8):
            rod(point(t,j,-.037),point(t,j,.917),.037,'白铝')
            rod(point(t,j,-.021),point(t,j,.068),.057,'铝窗')
        for h in (.55,.923):
            rod(point(t,-.384,h),point(t,8.542,h),.041,'白铝')
        bar(point(t,-.45,-.264),point(t,8.633,-.264),.295,.196,'花岗灰')
    bar(point(0,-.45,-.264),point(0,8.633,-.264),w-.392,.148,'花岗灰')

def west_door():
    # P001 and R638_007-009. The right opening contains the paired door.
    # The left one is a guarded service window, with two air conditioners.
    p,B=frames(W16,WEST16,-pi/2)
    v=LEVEL16
    B(0,1.186,v-.13,7.667,2.501,.263,'花岗灰')
    B(0,1.157,3.263,7.664,2.53,.489,'灰白')
    B(0,2.364,3.646,7.367,.323,1.322,'灰白')
    B(0,2.407,4.364,7.443,.291,.114,'白铝')
    for s in (-1,1):
        t=3.671*s
        pole(*p(t,2.204),-1.217,5.485,.221,'灰白',16)
        pole(*p(t,2.204),2.766,.417,.25,'灰粉刷',16)
        B(t,2.24,3.762,.486,.545,1.691,'灰白')
        B(t,1.12,3.056,.332,2.332,.493,'灰白')
        # The two wings of the top railing flank the landing.
        t=3.469*s
        for d in (.174,1.193,2.288):pole(*p(t,d),v,.932,.031,'白铝')
        for h in (.545,.927):rod((*p(t,.098),v+h),(*p(t,2.497),v+h),.042,'白铝')
        for j in range(18):
            pole(*p(t,.192+.121*j),v+.056,.497,.011,'白铝',6)
        B(t,.84,v-.639,.348,1.645,1.279,'花岗灰')
    for k in range(7):pole(*p((k-3)*1.169,2.41),4.38,.436,.027,'拉丝钢')
    for h in (4.55,4.805):
        rod((*p(-3.564,2.41),h),(*p(3.564,2.41),h),.033,'拉丝钢')
    for j in (-1,1):
        B(1.584*j,1.356,2.997,1.209,.264,.062,'冷灯')
    light=practical('学十六 · 西门檐灯',(*p(1.293,1.664),2.896),118,range_m=7.044)
    light.data['常亮瓦']=21
    # Framed double leaves, transom and protective grille seen in R638_008.
    door(*p(1.713,.065),v,1.991,2.402,-pi/2,2,'深铝')
    for j in range(19):B(.789+j*.102,.36,2.379,.013,.031,.476,'铁艺')
    for s in (-1,1):
        for j in range(4):B(1.701+s*(.16+.202*j),.376,1.18,.016,.029,1.627,'铁艺')
    for h in (.639,1.795):B(1.696,.378,h,1.901,.027,.021,'铁艺')
    window(*p(-1.82,.056),1.796,2.086,1.597,-pi/2,'guard','铝窗','十六守窗',2)
    for s in (-1,1):
        put(units['small'],(*p(-1.851+s*.484,.218),.72),-pi/2,(.933,.967,.893))
    pole(*p(3.343,.215),-.952,3.699,.069,'白铝')
    # Only the large, permanent signs are transcribed.
    for n,t,z,w,d,u in [('入口',-.066,1.78,.583,.351,.088),('出入请登记',-.26,1.073,.667,.251,.392)]:
        mount=.046 if n=='入口' else 0
        B(t,u-.5*mount,z,w+.032,.119+mount,d+.025,'银灰')
        B(t,u+.066,z,w,.023,d,'深蓝漆')
        text(n,*p(t,u+.087),z,w*.924,.136 if len(n)>2 else .174,'白字',-pi/2,.009)
    pole(*p(-.26,.379),v,.847,.021,'白铝')
    pole(*p(-.26,.379),v,.035,.137,'铅灰')
    B(.302,.092,1.047,.355,.214,.591,'银灰')
    B(-3.731,1.362,-.732,.381,.397,.871,'红漆')
    B(-3.731,1.36,-.286,.424,.429,.071,'绛红')
    raised_flight(*p(0,2.424),-pi/2,7.322)
    flush('学十六 · 西门雨篷、圆柱与九级悬挑踏步')

def north_door():
    # At the north end the stair turns left off the secondary landing. Its
    # upper tread and the small cantilever are visible behind the LED screen.
    x=-12.488
    y=N16
    v=LEVEL16
    door(x,y+.071,v,2.213,2.578,pi,2,'深铝')
    slab(x,y+1.069,v,3.292,2.371,.263,'花岗灰')
    slab(x,y+1.024,3.348,3.739,2.312,.247,'白铝')
    box(x,y+1.172,3.091,.269,1.114,.044,'冷灯')
    for k in (-1,1):
        pole(x+1.487*k,y+1.841,-1.186,1.304,.119,'灰白')
        bar((x+k*1.603,y+.102,2.661),(x+k*1.603,y+1.877,3.123),.056,.076,'白铝')
    rail(x-1.516,y+.061,x-1.516,y+2.144,v,.93,1.487,'白铝',9)
    rail(x-1.496,y+2.139,x+1.561,y+2.139,v,.928,1.484,'白铝',9)
    raised_flight(x+1.607,y+1.131,pi/2,2.072)
    for j in range(1,6):
        for s in (-1,1):
            window(x+s*1.615,y+.045,.358+j*H+1.644,1.469,1.526,pi,'band','白铝',detail=2,embed=.051)
    pole(x,y+.14,3.346,16.833,.061,'白铝')
    for k in range(6):box(x,y+.1,3.66+k*3.206,.154,.21,.041,'银灰')
    # A tall blank portion of the north wall carries the building number.
    plaque(16,-7.122,y+.027,5.789,pi)
    flush('学十六 · 北侧小门及向东台阶')

def roof16(x0,y0,x1,y1):
    # R302 shows a dark shallow roof and a line of small ventilation stacks,
    # including two pale risers at the south end.
    x=(x0+x1)*.5
    y=(y0+y1)*.5
    w=x1-x0
    d=y1-y0
    h=.389+6*H
    base(x,y,.006,w,d,h,'桃红饰面')
    base(x,y,-DZ16-.029,w+.071,d+.053,DZ16+.468,'赭踢脚')
    slab(x,y,h+.052,w+.034,d+.022,.146,'屋面')
    parapet(axis_rect(x,y,w-.241,d-.239),h-.024,'桃红阳台',.447)
    for s in (-1,1):
        e=x+(w*.5-.148)*s
        for j in range(1+int(d/.481)):
            t=y0+.206+.481*j
            if t>=y1-.154:continue
            strip(x,t,e,t,h+.223,.031,.047,'烟')
        slab((x+e)*.5,y,h+.202,abs(e-x),d-.287,.178,'十六深板')
    box(x,y,h+.266,.41,d-.181,.136,'防水')
    for j in range(1+int((d-1)/5.8)):
        for s in (-1,1):
            t=y0+.667+5.8*j
            put(units['vent1'],(x+s*.341*w,t,h+.191),scale=.604)
    if y0==S16:
        for s in (-1,1):
            t=x+s*w*.249
            base(t,y0+1.21,h+.105,1.076,1.159,2.189,'灰白')
            slab(t,y0+1.21,h+2.321,1.137,1.277,.111,'白铝')
    else:
        base(x+1.717,y-.846,h+.127,4.858,6.062,1.828,'灰粉刷')
        slab(x+1.717,y-.846,h+2.031,5.366,6.463,.183,'白铝')
        for k in (-1,1):louvred_vent(x+1.717+k*1.121,y-3.919,h+1.184,1.327,.681,9,'铝窗',0,.057)
    flush('学十六 · 屋面、风井与白色立管')

def basement(x,y,a,w,barrier=False):
    p,B=frames(x,y,a)
    B(0,.417,.032,w,1.046,.417,'赭踢脚')
    B(0,.048,-.518,w,.147,1.297,'楼道')
    for j in range(ceil(w/3.619)):
        t=(j+.5-ceil(w/3.619)*.5)*w/ceil(w/3.619)
        B(t,.149,-.611,2.792,.029,.931,'十六守窗')
        for s in (-1,1):B(t+.929*s,.182,-.595,.039,.062,.916,'深铝')
    if barrier:
        rail(*p(-w*.5,.873),*p(w*.5,.873),-1.172,1.143,1.77,'铅灰',10)
    else:
        B(0,.761,-.067,w,.737,.103,'赭踢脚')
        for j in range(1+int(w/5.879)):
            B(-w*.485+5.879*j,.564,-.601,.333,1.034,1.141,'赭踢脚')

def mass16():
    roof16(NW16,J16,E16,N16)
    roof16(W16,S16,E16,J16)
    # The east loggia has a slim expansion break. The two bands share
    # only the rear wall and have distinct white corner windows at each end.
    for y0,y1,panels,ends in [(S16,-80.971,6,'l'),(-80.396,N16,10,'r')]:
        band(E16+.014,(y0+y1)*.5,pi/2,y1-y0,panels,6,True,ends)
        basement(E16,(y0+y1)*.5,pi/2,y1-y0,True)
    box(E16+.564,-80.681,10.103,1.161,.585,19.952,'桃红阳台')
    # Single slit on the unglazed south gable, visible on R302_001.
    x=(W16+E16)*.5
    for j in range(6):
        z=.358+j*H+1.637
        window(x,S16-.048,z,.746,1.504,0,'plain','白铝','十六守窗',embed=.054)
        box(x,S16-.18,z+.831,.861,.236,.164,'浅米')
    for k in (-1,1):
        drain(x+k*7.163,S16-.041,0,H*6+.693,out=None)
    # Predominantly solid west end, with a narrow stack of slit windows.
    for j in range(6):
        window(NW16-.036,-52.419,.351+j*H+1.649,.814,1.536,-pi/2,'band','白铝',embed=.043)
    drain(NW16-.062,-46.708,-pi/2,6*H+.473,out=None)
    band(-21.574,N16+.019,pi,11.771,3,6)
    basement(-21.574,N16,pi,11.771,True)
    # The stepped recess behind the two trees of P001 turns the loggia
    # ninety degrees. One shallow opening between the wings remains clear.
    band(-24.493,J16-.032,0,5.848,2,6,True,'l',1.336,4,[-2.533,1.518,2.444])
    basement(-24.484,J16,0,5.845,True)
    box(-20.943,J16-.627,9.947,1.19,1.313,19.891,'桃红饰面')
    y0=-64.201
    y1=-82.723
    y2=-89.608
    # Main wing, raised first floor above the landing. Paired condensers
    # stay clear of the portal parapet and continue to both corners.
    w=y0-y1
    courses=[-7.966,-7.051,-3.991,-3.067,(1.778,2),(2.721,2),(8.658,2)]
    band(W16-.025,(y1+y0)*.5,-pi/2,w,6,6,True,'r',1.127,4,courses,(3,4,5))
    # The entrance cuts across the lower bay grid.
    p,B=frames(W16,-74.249,-pi/2)
    B(0,.532,.802,1.514,1.142,1.139,'桃红阳台')
    window(*p(0,1.094),2.386,1.432,2.071,-pi/2,'band','白铝')
    for i in range(11):B((i-5)*.138,1.226,2.384,.022,.031,2.047,'铝窗')
    basement(W16,-69.583,-pi/2,10.598)
    basement(W16,(S16+y2)*.5,-pi/2,y2-S16)
    band(W16-.025,(S16+y2)*.5,-pi/2,y2-S16,4,6,True,'lr',1.127,4,[-6.529,-.478,.478,6.529])
    for j in range(6):
        for s in (-1,1):
            window(W16-.036,(y1+y2)*.5+s*1.584,.358+j*H+1.612,1.714,1.55,-pi/2,'band','白铝',detail=2,embed=.043)
    # One dark basement reveal shared by the protected stairwell bays.
    for t in [-84.899,-88.114]:
        window(W16-.043,t,-.496,1.676,.885,-pi/2,'guard','深铝','十六守窗',2)
    flush('学十六 · 转角封窗、半地下通气口与南端山墙')
    west_door()
    north_door()

def garden_light(x,y):
    pole(x,y,.088,3.247,.046,'黑漆',10,.037)
    pole(x,y,.127,.519,.069,'黑漆')
    box(x,y,.166,.294,.296,.068,'黑漆')
    for s in (-1,1):
        path([(x,y,2.871),(x,y+.273*s,2.842),(x,y+.483*s,2.981),(x,y+.526*s,3.063)],.024,'黑漆')
        pole(x,y+.526*s,3.035,.109,.07,'黑漆')
        blob(x,y+.526*s,3.293,.177,.177,.183,'冷灯',14,8)
    practical('学十六 · 双球庭灯',(x,y,3.302),84,(1,.792,.571),.267)

def redroof():
    # P001 and R638_006 distinguish the steep front gable and lower
    # southern return. The far rear wall remains an estimate.
    with place('磊园东沿 · 陡红顶小屋',-39.912,-88.263,pi/2) as ob:
        ob['校准']='P001r 及 R638_006 陡山墙、红瓦、白框扇形窗。后墙及围网内侧为估。'
        base(0,0,.06,7.948,5.486,3.321,'米粉刷')
        base(0,0,.058,8.072,5.553,.828,'水泥')
        for s in (-1,1):
            y=3.227*s
            A=(-4.381,y,3.197);B=(4.381,y,3.197)
            E=(4.381,0,4.912);D=(-4.381,0,4.912)
            quad(A,B,E,D,'绛红')
            face([(3.963*s,-2.74,3.365),(3.963*s,2.74,3.365),(3.963*s,0,4.94)],'米粉刷')
            rod(A,B,.062,'锈钢',6)
            for i in range(45):
                x=-4.355+i*.197
                rod((x,y,3.209),(x,0,4.928),.026,'红漆',5)
        for s in (-1,1):
            for i in range(6):
                box(3.815*s,-2.762,.667+.407*i,.372,.172,.229,'白石')
        # Southern gable projects toward the enclosed drying area.
        base(-4.681,.178,.061,2.258,4.068,2.866,'米粉刷')
        for s in (-1,1):
            y=.178+s*2.349
            quad((-6.12,y,2.813),(-3.453,y,2.813),(-3.453,.178,4.696),(-6.12,.178,4.696),'绛红')
            for i in range(15):
                t=-6.091+i*.187
                rod((t,y,2.827),(t,.178,4.715),.023,'红漆',5)
            rod((-6.111,y,2.822),(-6.111,.178,4.704),.061,'红座')
        face([(-5.807,-1.864,2.912),(-5.807,2.222,2.912),(-5.807,.178,4.611)],'米粉刷')
        # Deep eastern entrance, arched fanlight and slim vent in the gable.
        base(0,-3.061,.061,3.282,1.35,3.311,'米粉刷')
        for y in (-3.744,-.081):
            face([(-1.681,y,3.319),(1.681,y,3.319),(0,y,6.959)],'米粉刷')
        for s in (-1,1):
            x=s*1.938
            A=(x,-4.169,3.062);B=(x,.108,3.062)
            D=(0,-4.169,7.264);E=(0,.108,7.264)
            quad(A,D,E,B,'绛红')
            rod(A,D,.077,'红座');rod(A,B,.084,'红座')
            for k in range(22):
                y=.088-.199*k
                rod((x,y,3.077),(0,y,7.283),.027,'红漆',5)
            for z in range(6):box(s*1.512,-3.739,.634+.436*z,.329,.217,.19,'白石')
        box(0,-3.783,1.309,1.511,.106,2.324,'灰白')
        box(0,-3.861,1.313,.04,.059,2.316,'铝窗')
        for s in (-1,1):
            window(s*.351,-3.859,1.951,.66,.899,0,'plain','白铝','十六守窗')
            box(.087*s,-3.934,1.286,.031,.074,.262,'拉丝钢')
            for z in (1.184,1.386):box(.087*s,-3.871,z,.029,.109,.034,'拉丝钢')
        slab(0,-4.066,.201,1.897,.809,.154,'石板')
        for x,y,a,w in [(0,-3.881,0,.747),(-2.828,-2.769,0,.69),(2.832,-2.769,0,.69),
                        (-5.835,-.771,-pi/2,.691),(-5.834,1.121,-pi/2,.691),(4.013,-1,pi/2,.697),(4.013,1,pi/2,.697)]:
            p,B=frames(x,y,a)
            h=2.412 if x==0 else 2.146
            if x:
                window(x,y,1.456,w*2,1.389,a,'plain','白铝',embed=.037)
                B(0,.104,1.464,.055,.066,1.463,'白铝')
                B(0,.107,.761,2*w+.167,.234,.136,'白石')
            top=[(*p(w*cos(pi*k/16),.123),h+w*sin(pi*k/16)) for k in range(17)]
            face(top,'玻1');path(top,.062,'白铝')
            for q in (0,4,8,12,16):rod((*p(0,.123),h),top[q],.022,'白铝',6)
        box(0,-3.794,3.827,2.824,.217,.694,'灰白')
        grille(0,-3.801,4.841,.827,1.369,13,'白铝')
        flush('磊园 · 红顶、半圆券及侧山墙')

def postbox():
    # R231 and R284 locate the box only "near 学16楼". The exact point,
    # finish and cylindrical design are an interpretation, not a surveyed sign.
    with place('学十六楼附近 · 绿邮筒（位置、外形示意）',2.616,-42.326,pi/2,.118) as ob:
        ob['校准']='R231、R284 文本仅证实学16楼附近有邮筒，按常见圆柱式及人行道退让示意，未核实当前点位。'
        key='十六筒绿'
        slab(0,0,.033,.739,.742,.063,'石板')
        profile=[(.03,.285),(.079,.286),(.117,.251),(.193,.221),(.289,.239),(.314,.256),
                 (.343,.247),(.345,.232),(1.312,.232),(1.333,.255),(1.391,.255),
                 (1.413,.292),(1.462,.292),(1.493,.257),(1.539,.212),(1.566,.128),(1.576,.024)]
        lathe(0,0,profile,key,32)
        pole(0,0,1.561,.041,.047,key,16)
        for z in (.312,1.343):
            pole(0,0,z,.016,.258,'金黄',28)
        box(0,-.213,1.129,.344,.123,.156,key)
        box(0,-.273,1.176,.401,.148,.042,key)
        box(0,-.276,1.128,.302,.017,.056,'玄')
        box(0,-.216,.926,.22,.063,.119,'浅米')
        for j in range(3):box(0,-.252,.901+j*.026,.154,.013,.01,key)
        box(0,-.226,.614,.216,.065,.135,key)
        for s in (-1,1):
            rod((0,-.258,.619),(.091*s,-.258,.672),.008,'金黄',6)
            box(.095*s,-.258,.614,.011,.02,.108,'金黄')
        for z in (.565,.667):box(0,-.258,z,.195,.023,.009,'金黄')
        flush('邮筒 · 弧顶、投递口和封套')

def yellow_seat(x,y):
    w=2.174
    z=.152
    park.seats.append((park.C.parent,x,y,z,pi/2,w,True))
    for t in (-.741,.741):
        bar((x+.186,y+t,z),(x+.186,y+t,z+.454),.056,.054,'铁艺')
        bar((x-.182,y+t,z),(x-.211,y+t,z+.429),.056,.054,'铁艺')
        bar((x-.209,y+t,z+.391),(x-.289,y+t,z+.876),.037,.049,'铁艺')
        bar((x-.231,y+t,z+.372),(x+.238,y+t,z+.372),.053,.052,'铁艺')
    for j in range(5):
        box(x-.201+.097*j,y,z+.414,.084,w,.057,'十六黄椅')
    for j in range(4):
        box(x-.204-j*.019,y,z+.511+.104*j,.058,w,.091,'十六黄椅')
        for s in (-1,1):
            rod((x-.181-j*.019,y+s*.741,z+.511+.104*j),(x-.163-j*.019,y+s*.741,z+.511+.104*j),.011,'铝窗',6)

def west_court():
    # Keep the open central service lane. P001 and the 2022/2024 exercise
    # photos show red paving bands, two separate bicycle groups, small trees
    # in the inner corner and a wire fence toward the drying area.
    slab(-28.465,-84.082,.152,16.432,42.202,.184,'十六西铺')
    slab(-32.046,-49.874,.151,9.249,26.541,.18,'十六西铺')
    slab(-39.861,-87.883,.13,8.986,11.214,.181,'十六西铺')
    for y in (-64.727,-72.625,-80.537,-88.402,-96.29,-104.143):
        box(-28.817,y,.154,15.58,.346,.009,'院砖')
    for x in (-35.189,-27.781):
        box(x,-84.202,.154,.339,41.779,.008,'院砖')
    for y in (-44.255,-52.22,-60.183):
        box(-32.079,y,.153,9.021,.352,.009,'院砖')
    for y in (-68.039,-89.338):garden_light(-27.43,y)
    for y in (-60.283,-68.867,-80.836):yellow_seat(-35.988,y)
    for x,y in [(-26.633,-77.138),(-31.852,-87.948),(-29.812,-55.116)]:
        pole(x,y,.147,.013,.347,'铅灰',24)
        pole(x,y,.159,.007,.303,'烟',24)
        loop(x,y,.165,.219,.007,'中灰',24)
    # Compact parking boxes use the red circles seen on R638_006.
    for x,y,w,d,n in [(-22.779,-69.616,2.257,9.688,13),(-26.071,-69.961,2.631,9.01,13),
                       (-22.975,-93.614,2.479,20.828,30)]:
        for s in (-1,1):
            box(x+s*w*.5,y,.157,.067,d,.009,'白线')
            box(x,y+s*d*.5,.157,w,.071,.009,'白线')
        lots.cycles(x,y,n,pi/2,z=.158,step=.665,density=.876,ratio=.247)
    for k in range(2):pole(-26.557+k*.826,-74.889,.146,.015,.342,'红漆',19)
    rack(-25.96,-91.119,4,-pi/2)
    rack(-33.999,-95.735,3,-pi/2)
    for k in range(15):
        y=-90.716-k*.983
        pole(-36.152,y,.123,1.899,.031,'青')
        if not k:continue
        for h in (.16,1.091,1.982):
            box(-36.154,y+.493,h,.055,1.017,.042,'青')
        for j in range(8):
            box(-36.149,y+.061+j*.123,1.082,.018,.017,1.828,'铁艺')
    for j in range(83):pole(-22.517-j*.167,-105.071,.089,1.864,.021,'青')
    for h in (.353,1.215,1.921):box(-29.349,-105.071,h,13.711,.047,.041,'青')
    fore=[(-24.383,-67.328),(-24.414,-71.603)]
    for x,y in fore:
        slab(x,y,.208,.964,1.11,.102,'灰白')
        slab(x,y,.224,.818,.951,.104,'种植土')
    flush('学十六 · 磊园方砖、树池和晾晒小院')
    for x,y in fore:tree('白蜡',x,y,u(5.721,6.477),.689,.207)
    for x,y in [(-35.152,-94.275),(-36.94,-68.042),(-38.261,-81.213)]:
        tree('悬铃木',x,y,u(10.374,12.371),.792,.114)

def east_lawn():
    # Parking along the east road is separated from the basement by the
    # low white pickets and the second row of shrubs in P032 and P034.
    slab(-.265,-73.037,.132,6.48,61.581,.149,'草坪')
    slab(5.732,-72.566,.121,5.571,63.37,.142,'通砖')
    slab(-15.418,-39.338,.139,26.408,5.342,.166,'草坪')
    slab(-7.521,-40.406,.145,12.519,2.641,.191,'防滑砖')
    slab(-4.951,-38.811,.148,2.621,4.586,.189,'防滑砖')
    slab(-12.626,-105.687,.143,15.381,3.432,.189,'草坪')
    slab(-13.452,-108.128,.141,17.933,1.461,.169,'十六西铺')
    for x,y in [(-.379,-44.968),(-.391,-49.194)]:
        slab(x,y,.473,3.044,3.784,.414,'石板')
        slab(x,y,.491,2.767,3.506,.313,'草坪')
    for y in (-54.811,-71.823,-89.338):
        lots.parking(5.713,y,6,pi/2,z=.126,p=.935)
    for j in range(94):
        y=-43.192-j*.635
        for k in (0,.201,.401):
            box(2.963,y-k,.318,.044,.138,.426,'白涂层')
        box(2.954,y-.2,.303,.053,.664,.066,'白涂层')
    flush('学十六 · 北门支路、花池与东侧车位')
    for y in [-43.633,-49.141]:
        border(-1.494,y,.612,y,.643,.502,'白',.724)
    # In the autumn study the lilac patch of R428 is shown out of bloom.
    for j in range(7):
        shrub(-19.04+2.103*j,-105.841,u(.732,.973),u(1.337,1.778),.141)
    for k in range(7):
        y=-46.333-8.843*k
        tree(choice(['国槐','悬铃木']),1.682,y,u(10,13.24),.793,.132)
        if k:shrub(.119,y+1.011,.833,.966,.141)
    for y in [-70.42,-91.446]:hedge(-1.462,y,-1.463,y+18.055,.561,.712,.133)
    for x in (-22.789,-17.485):
        tree('白蜡',x,-38.608,u(6.157,7.113),.532,.132)
    for x,y in [(-33.987,-93.887),(-33.986,-89.444)]:
        shrub(x,y,.563,.977,.139)

def south16():
    seed('学十六')
    mat('十六黄椅','e3b431',.473,.085,grain=(18,.158,.002))
    mat('十六筒绿','106043',.361,.281)
    mat('十六守窗','58575a',.131,.596)
    mat('十六深板','5a636e',.471,.25)
    grid('十六西铺','d1c7b8','c9bcae','a6988c',.337,.668,.01,.687,.5)
    collection('07 · 学生公寓/学十六楼')
    with place('学十六楼 · 磊园东',z=DZ16,way=395) as ob:
        ob['校准']='P001、R638、R661 西门及院落，P032 与 P034 北侧小门、东墙及门牌，R302 航拍单列南窗。转角进深、半地下层及屋面细节为估算。'
        mass16()
    with place('学十六 · 磊园与宿舍间') as ob:
        west_court()
    redroof()
    with place('学十六 · 北侧支路至东南角') as ob:
        east_lawn()
    postbox()

def build():
    init_rose();seed('三座公寓')
    east14();mid15();south16()
