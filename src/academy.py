"""北侧教学组团。编号采用学校全景可读门牌及现行考点图。
12 (探工楼) and 14 (地调楼) are distinct buildings.
"""
from civic import *
from school import enamel,plate
from park import beacon
import park
import campus as ca

def make_palette():
    init()
    if '阶梯墙' in mats:return
    grid('阶梯墙','e3e3da','dadbd9','a8a6a3',.141,.138,.004,.56,vertical=True)
    grid('探工砖','e5e7e6','ededeb','a7abae',.133,.136,.004,.48,vertical=True)
    grid('浅蓝砖','c3cddd','b8c7d1','8d9da3',.132,.139,.0037,.524,vertical=True)
    grid('粉花岗岩','b19685','bda293','8f7975',.584,1.176,.011,.471,vertical=True)

def geo_roof(x,y,pitch):
    # R302_001 east parapet, R941_001 silhouette. Inclined equipment is
    # documented as such, without inferring its use or surface details.
    slab(x,y,25.617,20.187,59.516,.13,'防水')
    for i in range(-6,7):box(x,y+4.505*i,25.621,19.641,.058,.014,'铅灰')
    for i in range(-2,3):box(x+3.707*i,y,25.621,.052,58.985,.015,'铅灰')
    for X,Y,a,w,n in [(87.61,y,pi/2,59.36,36),(67.58,y,-pi/2,59.36,36),
                        (x,53.85,0,20.02,12),(x,113.20,pi,20.02,12)]:
        p,B=frames(X,Y,a)
        for j in range(n+1):
            t=w*(j/n-.5)
            B(t,0,26.154,.117,.117,.106,'银灰')
            B(t,0,26.624,.049,.049,.998,'白铝')
        for j in range(4):
            B(0,.038,26.345+.253*j,w+.08,.053,.046 if j<3 else .067,'白铝')
    # F017 and P113f. Open spans over two pairs of bays, then a
    # solid panel with two pairs of much narrower vertical slots.
    p,B=frames(87.763,56.205+7*pitch,pi/2)
    B(6*pitch,.025,27.722,6*pitch+.44,.599,.351,'灰白')
    for i in (3,5,7,9):B(i*pitch,.024,26.805,.301,.577,1.648,'灰白')
    B(8*pitch,.029,27.42,2*pitch,.574,.441,'灰白')
    slots=[q*pitch for q in [7.26,7.59,8.41,8.74]]
    for left,right in zip([7*pitch]+[s+.195 for s in slots],[s-.195 for s in slots]+[9*pitch]):
        B((left+right)/2,.021,26.599,right-left,.566,1.214,'灰白')
    # Single visible service volume. The side facing the west yard
    # and the portion behind the north screen are approximate.
    X,Y=76.92,94.656
    base(X,Y,25.601,9.34,9.88,4.096,'行政铝板')
    slab(X,Y,29.83,9.7,10.24,.164,'女儿墙')
    grille(X+1.32,Y-4.984,27.74,2.336,1.269,11,'白铝')
    door(X-2.95,Y-4.993,25.714,1.264,2.399,0,2)
    for side in [-1,1]:pole(X+4.512*side,Y-5.036,25.615,4.13,.063,'铝窗')
    flush('地调楼 · 屋面、机房与框景')
    mat('地调屋面板','716967',.43,.25)
    for j in range(4):
        Y=61.43+6.524*j
        X=79.21
        def pt(t,q,z=0):
            return X+t,Y+q*2.575,26.556+q*2.113+z
        for k in [-1,0,1]:
            t=k*2.368
            for q in (.076,.924):
                U,V,Z=pt(t,q)
                base(U,V,25.61,.41,.364,.24,'石灰')
                base(U,V,25.845,.103,.094,Z-25.901,'铝窗')
            bar(pt(t,.003,-.087),pt(t,1.047,-.087),.094,.11,'银灰')
            bar(pt(t,.069,-.676),pt(t,.924,-.268),.072,.061,'银灰')
        for t in (-2.41,2.41):
            bar(pt(t,0),pt(t,1),.079,.107,'白铝')
        for q in (0,.51,1):
            bar(pt(-2.432,q),pt(2.432,q),.067,.077,'铝窗')
        for i in range(6):
            t=(i-2.5)*.794
            bar(pt(t,0),pt(t,1),.783,.067,'地调屋面板')
        flush(f'地调楼 · 斜板及支架 {j+1}')

def geo_boards():
    # P044f. A roof over each pair of aluminium cases. Graphic fields
    # merely indicate the layout. No notice text is transcribed.
    for j,x in enumerate([81.89,74.44]):
        p,B=frames(x,114.19,pi)
        for i in (-1,0,1):
            B(1.897*i,0,1.684,.145,.213,3.241,'拉丝钢')
            B(1.897*i,0,.152,.214,.292,.16,'银灰')
        B(0,.124,3.314,4.402,1.124,.106,'铝边')
        B(0,.122,3.238,4.31,1.063,.06,'深铝')
        for i,t in enumerate([-.947,.947]):
            for k in [0,1]:
                z=1.251+1.214*k
                B(t,0,z,1.818,.176,1.189,'拉丝钢')
                B(t,.096,z,1.67,.058,1.042,('绛红' if (i+j)%2 else '青') if not k else '暗黄')
                B(t,.126,z+.239,1.365,.009,.11,'金石' if k else '厚纸')
                for q in range(6):
                    B(t-.105,.134,z+.061-q*.075,u(1.036,1.342),.012,.031,'亚麻')
                for r in (-1,1):B(t+r*.847,.149,z,.041,.07,1.103,'铝窗')
    pole(86.771,114.285,.096,.512,.198,'铅灰',12,.074)
    pole(86.771,114.285,.59,2.712,.064,'拉丝钢')
    box(86.485,114.285,3.29,.717,.208,.09,'铝窗')
    box(86.421,114.285,3.242,.504,.172,.024,'园灯')
    flush('地调楼 · 北端双层展板')

def geo_access(p,B,t,pitch,a):
    # P114b six doors and entrance marker, a slim glazed canopy
    # and the ramp along the wall. P114r shows a pair of tube lights.
    w=2*pitch-.398
    h=platform(*p(t,.149),a,w+.926,5)
    door(*p(t,.126),h,w-.159,3.196,a,6,'拉丝钢')
    for k in [-1,1]:
        B(t+(w/2+.138)*k,.132,2.34,.276,.533,4.65,'办公基墙')
        U=t+k*(pitch+.237)
        B(U,.232,2.851,.083,.21,1.053,'铅灰')
        pole(*p(U,.361),2.375,.942,.033,'园灯',8)
        for Z in (2.365,3.328):pole(*p(U,.364),Z,.057,.047,'拉丝钢',8)
    B(t,.389,3.571,.534,.051,.344,'天蓝漆')
    text('入口',*p(t,.424),3.57,.341,.163,'白字',a,.006)
    visor(*p(t,.12),4.312,w+.93,2.879,a,6,True)
    practical('地调楼 · 入口',(*p(t,1.19),3.731),204)
    for k in range(3):
        U=t-pitch-2.765+.974*k
        for l in (0,1):
            Z=2.358+.612*l
            if k==1 and l:plate('珠宝学院',*p(U,.197),Z,.805,'拉丝钢',a)
            else:B(U,.208,Z,.806,.09,.448,'灰白' if k==1 else '拉丝钢')
    for l in (0,1):B(t+pitch+.701,.209,3.009-.599*l,.666,.098,.455,'拉丝钢')
    def point(q,d,b=0):return (*p(t+w/2+.439+7.16*q,d),mix(h,.128,q)+b)
    for d in (.327,1.527):
        quad(point(0,d,.004-h),point(0,d),point(1,d),point(1,d,-.124),'花岗灰')
        for b in [.524,.946]:rod(point(0,d,b),point(1,d,b),.037,'不锈钢')
        for j in range(7):rod(point(j/6,d),point(j/6,d,.944),.029,'拉丝钢')
    quad(point(0,.327),point(0,1.527),point(1,1.527),point(1,.327),'防滑砖')

def geo_inset(p,B,a,t,z,pitch,j):
    # P113f. The large light tiles and the dark granite base are
    # suspended in front of the sashes. Lower vents sit separately.
    h=1.82 if j else 2.123
    w=pitch*(.595 if j else .376)
    z0=z if j else 2.544
    e=.026 if j else .145
    lower=z-1.741 if j else .016
    upper=z+1.741 if j else 4.504
    if j==1:lower=4.503
    if j==6:upper=25.549
    matname='行政铝板' if j else '办公基墙'
    def field(U,L,R,Z):
        d=.294+e
        B(U,e-.5*d,(L+Z)/2,R,d,Z-L,matname)
    for k in (-1,1):field(t+k*(w+pitch)/4,lower,(pitch-w)/2,upper)
    field(t,lower,w,z0-h/2)
    field(t,z0+h/2,w,upper if j else 3.879)
    if not j:
        field(t,4.317,w,upper)
        B(t,-.069,4.098,w,.153,.441,'铝窗')
        B(t,.012,4.098,w-.054,.018,.375,'灰影')
        for l in (-1,0,1):B(t+l*w*.24,.046,4.098,.024,.061,.381,'铝边')
    window(*p(t,e-.174),z0,w-.036,h,a,'band','铝边',detail=2,embed=.115)
    if not j:
        for j in range(8):B(t+(j-3.5)*.145,.097,z0,.017,.026,h,'白铝')
        for j in [-.823,0,.823]:B(t,.102,z0+j,w,.037,.023,'白铝')

def geo_west():
    # P061l along the west side. Recessed ground pair and the small
    # door, followed by the long bank of screened condensers and the
    # northern stair. The middle of the visor is occluded by parked cars.
    a=-pi/2
    p,B=frames(67.448,0,a)
    B(-82.979,.085,4.525,60.811,.334,.084,'石灰')
    B(-82.979,.049,25.728,60.811,.464,.688,'行政铝板')
    B(-82.979,.075,26.104,60.811,.531,.081,'铝窗')
    banks=[56.74+7.116*i for i in range(5)]+[108.09]
    for j in range(1,7):
        z=6.464+(j-1)*3.482
        for i,c in enumerate(banks):
            condensing(p,B,-c,a,z-.498,True)
            if j==6:
                for k in [-1,1]:pole(*p(-c+.399*k,.106),4.524,20.99,.026,'银灰',7)
            if (j*7+i*3)%4==0:put(units['pipe'],(*p(-c,.303),z+.424),a)
            for k in [-1,1]:
                window(*p(-c+k*1.773,.026),z,2.161,1.784,a,'band','铝边',detail=2,embed=.19)
        window(*p(-94.464,.018),z+.192,2.882,1.126,a,'band','铝边',detail=2,embed=.187)
        B(-99.698,.031,z,.537,.105,1.941,'铅灰')
        B(-99.698,.099,z,.442,.051,1.858,'玻2')
        B(-99.698,.136,z+.216,.473,.065,.042,'铝边')
        B(-99.698,.122,z-.88,.604,.207,.067,'铝边')
        if j==6:B(-97.472,.031,25.732,11.452,.338,1.198,'行政铝板')
    for c in (58.53,62.34,65.58,69.17,72.13,76.66,79.83,83.906,86.744,106.191,109.746):
        window(*p(-c,.173),2.539,1.218,2.091,a,'band','铝边',detail=2,embed=.239)
        B(-c,.201,4.038,1.219,.091,.533,'灰影')
        for i in [-1,0,1]:B(-c+i*.301,.269,4.038,.036,.071,.533,'铝窗')
    # Two different openings, not two full-width public lobbies.
    B(-55.284,.234,1.766,1.686,.19,2.465,'铝窗')
    B(-55.284,.351,1.766,1.548,.079,2.323,'白铝')
    B(-54.64,.404,1.543,.076,.058,.211,'铅灰')
    grille(*p(-55.279,.163),3.801,2.785,.987,11,'铝窗',a)
    steps(*p(-55.284,.329),.107,2.379,4,.283,.139,a,hand=False)
    platform(*p(-95.024,.177),a,5.195,3,.963)
    door(*p(-95.024,.241),.588,4.651,3.037,a,4,'铝窗')
    visor(*p(-95.024,.104),3.936,7.964,2.658,a,6)
    flush('地调楼 · 西立面、北段门廊与南段小门')

def geo_north(x):
    a=pi;p,B=frames(x,113.309,a)
    recess=.817
    for l,r in [(-9.831,recess-1.135),(recess+1.135,10.135)]:
        B((l+r)/2,-.584,15.026,r-l,1.169,21.044,'行政铝板')
    B(0,.095,4.536,20.68,.329,.102,'石灰')
    B(0,.049,25.728,20.671,.464,.688,'行政铝板')
    B(0,.075,26.104,20.728,.531,.081,'铝窗')
    for j in range(6):
        z=6.464+j*3.482
        B(recess,-.561,z-1.465,2.288,1.181,.967,'行政铝板')
        window(*p(recess,-1.076),z+.082,1.518,2.45,a,'band','铝边','玻1',embed=.08)
        window(*p(recess+2.996,.041),z+.19,.816,2.387,a,'plain','铝边',embed=.19)
        B(recess+2.996,.133,z-.432,.803,.051,.041,'白铝')
        for k in range(4):B(recess,-.134,z-.899+.304*k,2.283,.043,.048,'锈钢')
        B(recess,-.131,z-.479,.044,.052,.996,'铁艺')
        B(0,.018,z-1.663,20.327,.086,.095,'灰白')
    enamel(14,*p(-8.74,.143),6.399,a)
    flush('地调楼 · 北山墙和凹廊')

def geo():
    with place('教十四 · 地调楼',way=1280) as ob:
        ob['依据']='R452_023、F017、R242_bg19、P044f、P061l、P112l、P113f/l、P114r/b。连同南边过街门洞将东立面拟合为九组双开间。'
        ob['估计']='R302_001、R941_001 对照斜板和框架。屋面设备用途、机房尺寸、西门进深和公告栏西段长度未核。仅刻已核实的学院名。'
        x=77.596;y=83.527;a=pi/2
        # P061f and P112l show the same underpass from opposite ends.
        # The southernmost dark glazed bay over the passage belongs to
        # the connection built in civic.admin(), not an extra window.
        base(x-.227,83.113,.022,20.117,60.884,4.482,'办公基墙')
        base(x-.152,82.426,4.503,19.967,59.527,21.045,'行政铝板')
        flush('地调楼 · 银灰铝板和深灰裙墙')
        geo_west()
        geo_north(x)
        p,B=frames(87.753,y,a)
        B(-.486,.081,4.536,60.815,.327,.099,'石灰')
        B(-.486,.049,25.728,60.815,.464,.688,'行政铝板')
        B(-.486,.075,26.104,60.815,.531,.081,'铝窗')
        pitch=3.547
        first=56.205-y
        t0=first+11*pitch
        end=first+16*pitch
        # One half-bay at the northern jamb of the passage.
        extra=113.324-y-end
        B(end+.5*extra,-.162,15.016,extra,.376,21.029,'行政铝板')
        B(end+.5*extra,-.094,2.264,extra,.478,4.481,'办公基墙')
        for j in range(7):
            z=2.666 if not j else 6.464+(j-1)*3.482
            for i in range(17):
                t=first+(i-.5)*pitch
                if ((i in (11,12) and j<4) or (i>=13 and j==3)
                    or (not j and i in (4,9,10))):
                    if not j:B(t,-.085,2.262,pitch,.461,4.484,'办公基墙')
                    else:B(t,-.151,z+.026,pitch,.354,3.585,'行政铝板')
                    continue
                geo_inset(p,B,a,t,z,pitch,j)
                if i>=13 and j in (1,2):
                    for k in {(13,1):(-.565,.565),(13,2):(-.576,),(15,2):(-.551,),
                              (16,1):(.592,),(16,2):(.565,)}.get((i,j),()):
                        put(units['pipe'],(*p(t+k,.351),z-1.058),a)
            if j:
                for i in range(8):
                    if i>=6 and j<4:continue
                    t=first+2*i*pitch
                    condensing(p,B,t,a,z-.533,True)
                    if j==6:
                        bottom=4.512 if i<6 else 14.992
                        for k in (-1,1):pole(*p(t+k*.424,.145),bottom,25.516-bottom,.034,'银灰',7)
                    if (j*7+i*3)%5==1:
                        put(units['pipe'],(*p(t,.318),z+.424),a)
        geo_access(p,B,t0,pitch,a)
        curtain(*p(t0,.131),4.418,2*pitch-.628,10.448,6,6,a,.048)
        curtain(*p(t0+3*pitch,.063),11.829,4*pitch-.609,2.816,12,2,a,.027)
        for t in (first+pitch,t0+4*pitch):
            enamel(14,*p(t,.14),6.419,a)
        # P112l. One small condenser and a two-fan cabinet on a low pad.
        slab(88.454,55.34,.261,1.156,3.519,.173,'石板')
        put(units['small'],(88.48,54.492,.627),a)
        for z in (.764,1.482):put(units['small'],(88.444,56.217,z),a,(1.135,1.509,1.208))
        flush('地调楼 · 东立面、玻璃门厅与坡道')
        geo_roof(x,y,pitch)
        geo_boards()
    seed('探工楼与阶梯教室')

def drilling():
    with place('教十二 · 探工楼',way=376) as ob:
        ob['编号校正']='P045b 门牌 12；导览图标注探工楼（教12楼），已修正底图名称。'
        x=144.522;y=92.267
        # Setbacks at all four corners match the two northern return windows.
        base(x,y,.018,29.174,33.145,25.349,'探工砖')
        base(x+.012,y,.019,35.276,27.661,25.322,'探工砖')
        for X,Y,a,w,n in [(x,75.674,0,29.192,6),(x,108.854,pi,29.192,7),
                        (126.869,y,-pi/2,27.695,6),(162.173,y,pi/2,27.695,6)]:
            south=a==0
            p,B=frames(X,Y,a)
            B(0,.105,.733,w+.217,.239,1.414,'浅米')
            B(0,.091,25.424,w+.129,.422,.926,'探工砖')
            B(0,.139,25.919,w+.121,.446,.136,'灰白')
            pitch=(w-.948)/n
            for j in range(7):
                z=2.701+j*3.527
                B(0,.009,z-1.352,w+.138,.312,.227,'浅蓝砖')
                for i in range(n):
                    t=(i+.5-n/2)*pitch
                    if south and j==0 and i in (1,2,3,4):continue
                    ww=.618*pitch
                    if south and j==1 and i in (2,3):
                        if i==2:window(*p(0,.197),z,pitch*1.813,2.331,a,'band','铝边',detail=2,embed=0.226)
                        continue
                    if not south and i==3 and j==0:
                        door(*p(t,.247),.243,2.674,3.021,a,2);continue
                    window(*p(t,.154),z,ww,2.116,a,'guard' if not j else 'band','铝边',detail=2,embed=0.226)
                    if south and j==6:
                        B(t,.244,z+.191,ww,.072,.166,'铅灰')
                    if j and (j>1 or not south) and R.random()<(.58 if not south else .367):
                        put(units['pipe'],(*p(t+u(-.99,.878),.379),z-1.554),a)
                    if not j and i%3==1:pole(*p(t+pitch*.417,.329),.127,25.332,.074,'银灰',8)
            if south:
                access(*p(0,.165),0,'探工楼',10.476,4.291,4)
                for s in (-1,1):
                    B(s*14.274,.717,13.491,.666,1.527,24.898,'探工砖')
                    window(*p(s*9.296,.196),2.735,2.614,2.122,0,'guard','铝边',detail=2,embed=0.226)
                B(0,.657,25.242,w,1.39,.394,'探工砖')
                plate('工程技术学院',*p(6.785,.163),2.764,1.423,'门铜')
            flush('探工楼 · '+{0:'主入口',pi:'求真路面',pi/2:'东面',-pi/2:'阶梯教室侧'}[a])
        for s in (-1,1):
            for r in (-1,1):
                # Inset return, two faces.
                for a,X,Y in [(s*pi/2,x+s*14.613,y+r*15.251),
                              (0 if r==-1 else pi,x+s*16.101,y+r*13.875)]:
                    p,B=frames(X,Y,a)
                    for j in range(7):
                        z=2.647+j*3.527
                        if not j and s==-1 and r==1 and a<0:
                            B(0,.18,1.952,1.715,.286,2.685,'白铝')
                            B(0,.52,3.368,2.365,1.279,.174,'灰白')
                            steps(*p(0,.393),.11,2.116,4,.287,.129,a,hand=False)
                            enamel(12,*p(.126,.042),4.381,a)
                            continue
                        if j==0 and s<0 and r>0:continue
                        window(*p(0,.121),z,1.741,2.127,a,'band' if j else 'guard','铝边',detail=1,embed=0.226)
                    B(0,.068,25.47,3.134,.157,.93,'探工砖')
                    if not(s==-1 and r==1 and a<0):B(0,.097,.752,2.805,.216,1.411,'浅米')
        roof(x,y,25.379,28.992,33.068)
        for s in (-1,1):slab(x+s*16.135,y,25.396,3.243,27.512,.151,'屋面')
        for dx,dy,w,d,h in [(1.282,-7.594,9.282,9.689,3.873),(-12.526,3.014,3.995,5.328,2.517)]:
            base(x+dx,y+dy,25.328,w,d,h,'探工砖')
            slab(x+dx,y+dy,25.386+h,w+.426,d+.372,.151,'铅灰')
        for s in [-1,1]:
            for j in range(5):put(units['hvac1'],(x+12.348*s,y-9.123+j*4.261,25.439))
        for j in range(2):
            put(units['hvac1'],(132.813+j*1.792,109.847,.253),pi)
            box(132.815+j*1.792,109.944,.186,1.832,1.866,.163,'深石')
        flush('探工楼 · 凹角与设备')
def auditorium():
    # P044l and P045l look along the same north wall from opposite
    # corners. P114f/l shows the blank tiled west wall and cycle row.
    # The less visible southern door positions remain approximate.
    with place('阶一、阶二教室',way=377) as ob:
        ob['校准']='P044l、P045l、P113r、P114f/l。阶梯教室北侧一排高窗，西面浅色方砖、通风口与空调，南侧门位和屋面高度估计。'
        base(109.742,95.126,.052,24.981,18.496,5.145,'阶梯墙')
        base(109.742,95.129,.061,25.232,18.746,.689,'灰面')
        slab(109.742,95.126,5.229,24.838,18.372,.119,'防水')
        for x,y,w,a,n in [(109.74,85.863,25.019,0,8),(109.741,104.395,25.023,pi,8),
                           (97.234,95.123,18.517,-pi/2,0),(122.25,95.123,18.518,pi/2,0)]:
            p,B=frames(x,y,a)
            B(0,.048,4.676,w+.124,.229,.117,'檐口')
            B(0,.024,5.327,w+.133,.353,.569,'阶梯墙')
            B(0,.025,5.633,w+.298,.448,.078,'石板')
            for side in [-1,1]:
                pole(*p(side*(w*.5-.347),.082),.116,5.34,.044,'铝窗',8)
            if not n:
                if a<0:
                    put(units['pipe'],(*p(1.55,.253),3.386),a)
                    for t in (-6.828,6.816):
                        B(t,.073,3.247,.611,.129,.482,'白铝')
                        grille(*p(t,.148),3.248,.492,.367,5,'银灰',a)
                    B(0,.069,4.141,w-.541,.062,.049,'银灰')
                    for j in range(7):B((j-3)*2.44,.089,4.141,.035,.052,.096,'铅灰')
                continue
            pitch=(w-1.339)/n
            for i in range(n):
                t=pitch*(i+.5-n/2)
                if i%2==0:
                    B(t-.5*pitch,.118,2.949,.331,.331,5.208,'阶梯墙')
                if not a and i in (1,n-2):
                    door(*p(t,.112),.431,2.213,2.893,a,2)
                    platform(*p(t,.151),a,2.804,2,.753)
                    visor(*p(t,.043),3.594,3.148,1.577,a,3,False)
                    continue
                # Upper lights stand over a short tiled beam. Low
                # protective lattice is seen in front of the lower pair.
                window(*p(t,.011),3.789,2.326,.821,a,'plain','铝窗',embed=.189)
                B(t,.127,3.792,.052,.114,.821,'白铝')
                window(*p(t,.012),2.157,2.347,1.997,a,'band','铝窗',detail=1,embed=.185)
                B(t,.109,1.115,2.422,.271,.112,'石板')
                for k in range(17):B(t+(k-8)*.13,.191,1.857,.016,.016,1.242,'银灰')
                for k in range(7):B(t,.193,1.275+.192*k,2.296,.016,.016,'银灰')
        for y in [88.914,91.747,94.58,97.413,100.246]:
            box(109.742,y,5.232,24.427,.043,.014,'铅灰')
        flush('阶梯教室 · 南门、北侧高窗与西面方砖')
    seed('综合教学楼')

# P047, P048 and R158_007. The classroom bays have white muntins, narrow
# opening panes, and a darker course running just below the outdoor units.
# The paired verticals and shadows in R252_004 are not semicircular lights.
def lecture_sash(p,B,a,t,z,w,h,lights=4,side=False,unit=False):
    depth=.052
    window(*p(t,depth),z,w,h,a,'plain','白铝',detail=1,embed=.143)
    for k in range(1,lights):
        u=t+w*(k/lights-.5)
        B(u,.163,z,.074 if k*2==lights else .055,.089,h-.025,'白铝')
    for v in (-.262,.258):
        B(t,.169,z+v*h,w-.064,.092,.068,'白铝')
    for k in (0,lights-1):
        dx=t+((k+.5)/lights-.5)*w
        B(dx,.209,z+.233*h,w/lights-.055,.033,.024,'铝窗')
        if R.random()<.21:
            B(dx,.127,z+.002*h,w/lights-.081,.022,.477*h,choice(['灰影','烟灰玻璃','玻4']))
    B(t,.111,z-h*.5-.046,w+.118,.229,.097,'浅蓝砖')
    if unit:
        B(t,.136,z-1.473,.822,.323,.157,'浅蓝砖')
        put(units['pipe'],(*p(t,.34),z-1.393),a)
        rod((*p(t+.51,.109),z-.644),(*p(t+.51,.046),z-.644),.022,'石灰',7)
    if side:
        for q in (-1,1):
            B(t+q*(w/2+.032),.064,z,.081,.182,h+.14,'探工砖')

def round_light(p,B,a,t,b,z,r):
    # 3 by 3 glazing of the circular light. R498_023, R823_014.
    axis='y' if abs(sin(a))<.1 else 'x'
    rod((*p(t,b-.093),z),(*p(t,b+.037),z),r+.057,'灰白',48)
    rod((*p(t,b+.031),z),(*p(t,b+.093),z),r,'玻4',48)
    loop(*p(t,b+.081),z,r+.014,.065,'白铝',48,axis)
    for q in (-1,1):
        k=q*r*.358
        span=sqrt(r*r-k*k)*2+.037
        B(t+k,b+.122,z,.075,.074,span,'白铝')
        B(t,b+.124,z+k,span,.077,.073,'白铝')

def hall_entry(p,B,a):
    # P047: five banks of glass doors, a dark lintel and eight risers.
    B(0,.167,2.893,18.732,.491,5.761,'深石')
    B(0,.392,5.739,19.957,.123,1.217,'深石')
    B(0,.457,5.313,11.24,.169,1.006,'碳黑')
    z=platform(*p(0,.194),a,22.686,8,1.883,False,.124,.137,.306)
    for i in range(-2,3):
        t=3.551*i
        door(*p(t,.419),z-.011,2.709,3.388,a,4,'亮钢')
        B(t,.652,z+2.203,2.765,.098,.067,'亮钢')
        for sign in (-1,1):
            B(t+sign*1.455,.665,z+1.722,.083,.224,3.525,'不锈钢')
        if i!=-2:
            B(t+1.782,.506,2.811,.638,.541,4.011,'深石')
            B(t+1.802,.774,2.464,.313,.077,.334,'拉丝钢')
    # Only the canopy and floor beams project above these side windows.
    for s in (-1,1):
        lecture_sash(p,B,a,s*10.302,3.414,2.032,2.236)
        window(*p(11.586*s,.039),.58,1.184,.401,a,'band','铝窗',embed=.124)
    for v in [-11.204,-5.417,-1.835,1.835,5.417,11.204]:
        for d0 in (.754,2.117):
            pole(*p(v,d0),z-.01,.985,.031,'亮钢',7)
        for k in range(8):
            d=2.17+.306*k
            pole(*p(v,d),z-.137*k-.013,.972,.021,'亮钢',6)
        for h in [.645,.958]:
            rod((*p(v,.671),z+h),(*p(v,2.115),z+h),.029,'不锈钢')
            rod((*p(v,2.115),z+h),(*p(v,4.441),z+h-1.035),.032,'不锈钢')
        pole(*p(v,4.442),.122,1.03,.032,'不锈钢',7)
    B(0,1.716,6.126,19.938,3.651,.287,'铅灰')
    B(0,1.746,5.965,19.864,3.509,.073,'银灰')
    B(0,3.479,6.208,19.961,.173,.237,'铝窗')
    for i in range(-5,6):
        for b in (1.224,2.756):
            pole(*p(i*1.796,b),5.884,.068,.111,'铝边',16)
            pole(*p(i*1.796,b),5.877,.039,.086,'冷灯',16)
        if i%2==0:practical('综合楼雨棚',(*p(i*1.796,2.42),5.714),71)
    for i in range(-3,4):
        t=i*2.995
        B(t,.249,7.349,.161,.19,.274,'铝边')
        rod((*p(t,.299),7.307),(*p(t,3.414),6.23),.033,'铝窗')
        B(t,3.357,6.271,.127,.105,.179,'白铝')
    for s in (-1,1):
        enamel(13,*p(s*14.213,.317),6.55,a)
    B(-14.175,.094,5.923,1.047,.223,.716,'银灰')
    for j in range(3):B(-14.213,.207,6.08-.139*j,.633,.015,.029,'烟')

def gallery_entry(p,B,a,s):
    # East door P055, west ramp P046. The heights of the risers and landing
    # are interpolated from the street views.
    z=platform(*p(0,-.021),a,5.837,8,1.688,True,.123,.137,.306)
    door(*p(0,.141),z,3.184,3.453,a,4,'亮钢')
    for j in (-1,1):
        B(j*2.272,.146,3.17,.379,.439,6.315,'粉花岗岩')
    B(0,.389,z+2.243,3.17,.151,.08,'亮钢')
    B(0,1.627,6.097,5.18,3.579,.275,'探工砖')
    for j in range(4):
        for k in range(2):
            B((j-1.5)*1.262,.879+k*1.649,5.958,1.248,1.633,.044,'灰白')
    for t in (-1.269,1.269):
        pole(*p(t,1.806),5.91,.054,.1,'冷灯',16)
    if s<0:
        # Ramp descends northwards.
        def pt(t,b,h):return (*p(-2.84-t,b),h)
        for b in [.139,1.583]:
            quad(pt(0,b,.048),pt(0,b,z),pt(9.43,b,.128),pt(9.43,b,.048),'花岗灰')
            for k in range(10):
                t=k*9.43/9
                pole(*p(-2.84-t,b),mix(z,.128,k/9)-.023,1.028,.032,'亮钢',7)
            for h in (.411,.94):rod(pt(0,b,z+h),pt(9.43,b,.128+h),.035,'亮钢')
        quad(pt(0,.138,z),pt(0,1.584,z),pt(9.43,1.584,.128),pt(9.43,.138,.128),'防滑砖')

def lecture():
    # The OSM footprint includes the galleries. Let the shorter recessed
    # classroom wall set the pitch of its seven columns. P047 and R302_001
    # independently constrain the height to approximately 45–46 m.
    with place('教十三 · 综合教学楼',way=294) as head:
        head['尺寸估计']='北立面骨架宽约30.6米，两侧挑廊后约35.5米。P047 高宽比约1.5，层高、进深与屋顶为估计。'
        head['依据']='P046–048、P054–055，R452_024 底层流线，R678_008、R678_012。南窗 R158_007、R498_023，侧廊 R823_014，屋檐 R302_001。'
        X=204.107;Y=89.28
        W=30.608;D=30.482
        z0=6.395;step=4.236;top=z0+step*8
        base(X,Y,.027,W+.064,D+.086,z0-.023,'粉花岗岩')
        base(X,Y,z0,W,D,top-z0+.226,'探工砖')
        flush('综合楼 · 地上九层')
        for x,y,a,north in [(X,Y+D/2,pi,True),(X,Y-D/2,0,False)]:
            p,B=frames(x,y,a)
            for s in (-1,1):
                B(s*13.505,.079,23.785,3.58,.267,34.919,'探工砖')
            for i in range(6):
                B((i-2.5)*3.521,.072,23.681,.761,.227,34.598,'阶梯墙')
            for j in range(8):
                z=8.521+j*step
                B(0,.136,z0+j*step+.071,W+.068,.269,.25,'浅蓝砖')
                for i in range(7):
                    # The column without condensers is the one at the east
                    # end of BOTH facades. Keep the north canopy clear.
                    t=(i-3)*3.52 if 0<i<6 else (i-3)*3.421
                    has_ac=(i!=0 and j>0) if north else i!=6
                    lecture_sash(p,B,a,t,z,2.037 if i in (0,6) else 2.766,2.185,unit=has_ac)
                if not north:
                    window(*p(14.066,.235),z+.383,.971,.487,a,'band','白铝',embed=.174)
            B(0,.084,top+.68,W+.062,.466,1.61,'探工砖')
            B(0,.182,top+1.457,W+.165,.633,.112,'灰白')
            B(0,.221,top+.082,W+.079,.188,.274,'浅蓝砖')
            rail(*p(-11.846,.033),*p(11.846,.033),top+1.441,1.004,1.612,'铝边',11)
            for s in (-1,1):
                t=13.438*s
                B(t,-.505,top+2.355,3.804,1.816,4.843,'探工砖')
                B(t,-.512,top+4.769,3.955,1.956,.181,'灰白')
                round_light(p,B,a,t,.411,top+2.495,1.106)
            flush('综合楼 · '+('北' if north else '南')+'立面七列格窗、空调与圆窗')
            if north:
                hall_entry(p,B,a)
                flush('综合楼 · 求真路北门与雨棚')
            else:
                # R452_024 shows a classroom at grade on the south. The
                # east end has high-level lights. No south entrance.
                for i in range(-3,4):
                    t=i*3.453
                    lecture_sash(p,B,a,t,3.449,2.137 if abs(i)==3 else 2.716,2.264)
                    window(*p(t,.068),.601,1.946,.396,a,'band','铝窗',embed=.135)
                window(*p(14.066,.068),4.822,1.013,.503,a,'band','白铝',embed=.151)
                enamel(13,*p(13.882,.242),6.508,a)
                flush('综合楼 · 南侧教室、半地下小窗')
        for s in (-1,1):
            x=X+s*W/2;a=s*pi/2
            p,B=frames(x,Y,a)
            for j in range(8):
                z=z0+j*step
                for k,t in enumerate((-10.215,-6.783,0,6.785,10.222)):
                    if k in (0,4):
                        door(*p(t,.117),z+.058,1.461,2.716,a,2,'白铝')
                    else:
                        lecture_sash(p,B,a,t,z+2.082,3.041 if k==2 else 2.317,2.123,4 if k==2 else 3,True)
                B(0,1.158,z-.066,23.909,2.564,.239,'灰面')
                B(0,2.352,z+.334,23.933,.188,.926,'探工砖')
                for k in (-1,1):
                    B(k*11.896,1.202,z+.358,.177,2.439,.899,'探工砖')
                    rail(*p(k*11.872,.086),*p(k*11.872,2.343),z+.739,.619,1.13,'铝边',7)
                rail(*p(-11.872,2.342),*p(11.872,2.342),z+.754,.611,1.357,'白铝',9)
                if s==-1:
                    window(*p(-13.814,.038),z+2.716,.983,.442,a,'band','白铝',embed=.143)
                B(0,-.012,z+.041,D+.111,.232,.221,'浅蓝砖')
            gallery_entry(p,B,a,s)
            for k in (-2,-1,1,2):
                lecture_sash(p,B,a,4.841*k,3.442,2.31,2.027)
            for k in (-1,1):
                window(*p(k*13.752,.072),.618,1.366,.427,a,'band','铝窗',embed=.154)
                window(*p(k*13.752,.064),4.341,.913,.464,a,'band','白铝',embed=.187)
            B(0,.861,top+.076,24.318,1.958,.288,'阶梯墙')
            B(0,.284,top+1.927,23.708,.719,3.819,'探工砖')
            B(0,.28,top+3.846,23.802,.947,.163,'灰白')
            for t,w in [(-9.137,2.189),(0,3.19),(9.137,2.189)]:
                window(*p(t,.611),top+2.476,w,1.451,a,'plain','白铝',glass='玻5',detail=1,embed=.126)
                B(t,.769,top+2.39,.083,.14,1.343,'铝窗')
                B(t,.782,top+2.555,w-.081,.092,.066,'铝窗')
            for r in (-1,1):
                B(13.39*r,-.325,top+2.287,3.822,2.098,4.921,'探工砖')
                round_light(p,B,a,13.39*r,.761,top+2.484,1.092)
                B(13.39*r,-.331,top+4.763,3.955,2.206,.165,'灰白')
            for j in range(9):
                for k in range(-2,3):
                    z=z0+j*step-(.115 if j==8 else .221)
                    pole(*p(k*4.751,1.289),z-.022,.081,.164,'白铝',16)
                    pole(*p(k*4.751,1.289),z-.029,.017,.141,'冷灯',16)
            flush('综合楼 · '+('西侧挑廊与坡道' if s<0 else '东侧挑廊与雨棚'))
        slab(X,Y,top+.281,W-.281,D-.376,.134,'防水')
        for sign in (-1,1):
            base(X+sign*13.607,Y,top+.071,3.34,20.743,2.381,'探工砖')
            slab(X+sign*13.608,Y,top+2.488,3.583,20.941,.168,'灰白')
            for q in (-1,1):
                base(X+sign*13.981,Y+q*14.251,top+.041,1.438,1.425,5.651,'探工砖')
            for j in range(3):
                put(units['vent0'],(X+sign*13.671,Y-5.94+5.934*j,top+2.517),scale=.736)
            rail(X+sign*11.807,Y-12.957,X+sign*11.807,Y+12.957,top+.244,.991,1.576,'铝边',8)
        flush('综合楼 · 防水、两侧机房和护栏')

def lanes():
    collection('00 · 地形与街道/求真路南 · 教学组团')
    for x,y,w,d,z,m in [(94.04,108.37,13.156,14.883,.12,'石径'),
                        (66.278,85.077,2.679,57.634,.115,'通砖'),
                        (181.394,110.253,91.996,10.887,.117,'院铺'),
                        (203.485,105.338,45.342,8.863,.122,'院铺'),
                        (184.588,91.46,5.314,28.28,.124,'院铺'),
                        (225.847,86.968,7.819,37.997,.123,'院铺'),
                        (205.927,69.058,43.961,9.821,.118,'院铺'),
                        (108.913,109.372,26.341,9.792,.121,'通砖'),
                        (94.431,95.293,5.674,21.084,.124,'石径'),
                        (110.384,83.486,26.358,5.338,.113,'通砖'),
                        (125.224,94.161,6.648,43.239,.126,'通砖'),
                        (151.779,111.537,48.296,6.824,.124,'通砖'),
                        (126.147,74.213,54.816,3.977,.119,'防滑砖'),
                        (144.947,74.516,20.173,4.053,.124,'防滑砖'),
                        (166.447,92.883,7.778,36.184,.121,'通砖')]:
        slab(x,y,z,w,d,.171,m)
    for x,y,w,d in [(90.152,71.129,3.765,34.308),(89.831,110.145,2.922,4.985),
                    (149.969,110.414,24.249,2.047),(164.137,98.783,2.728,19.398)]:
        slab(x,y,.217,w,d,.166,'水泥')
        slab(x,y,.253,w-.273,d-.254,.134,'草坪')
    for x,y in [(97.35,113.518),(93.671,113.532),(182.612,113.66),(186.489,113.672),(224.871,113.669),(228.833,113.67)]:
        pole(x,y,.113,.217,.287,'石板',16,.214)
        blob(x,y,.503,.332,.33,.35,'花岗灰',16,10)
    # Courtyard queue lines, as in P047f and P048b.
    for x in [195.112,203.76,212.466]:
        for s in [-1,1]:box(x+s*4.078,110.89,.128,.052,4.001,.007,'天蓝漆')
        box(x,112.859,.13,8.774,.052,.007,'天蓝漆')
    for x,y in [(168.124,111.609),(189.863,111.079),(218.443,110.541),(225.227,84.779),(167.292,96.382),(99.621,107.132)]:beacon(x,y)
    # P114f/l, P044l and P045l. A cycle row turns the corner.
    # Keep a straight clear lane in front of the ramp and west of it.
    lots.cycles(95.541,92.218,19,-pi/2,z=.125)
    lots.cycles(95.442,102.685,7,-pi/2,z=.125)
    lots.cycles(99.365,111.596,9,0,z=.127,density=.83)
    for x in (94.476,96.678):
        box(x,95.237,.129,.055,18.636,.009,'白线')
    for x,y in ((95.948,99.168),(96.112,105.895),(101.487,109.651)):
        slab(x,y,.147,1.564,1.539,.138,'水泥')
        slab(x,y,.162,1.46,1.438,.099,'种植土')
    slab(111.562,107.785,.156,20.281,6.357,.125,'短草')
    for x in [101.465,121.653]:
        box(x,107.741,.186,.124,6.386,.144,'水泥')
    box(111.562,110.924,.186,20.345,.126,.144,'水泥')
    for i in range(93):
        x=101.479+.219*i
        box(x,111.032,.379,.047,.053,.442,'柚木')
    for z in (.269,.481):box(111.558,111.016,z,20.275,.058,.042,'柚木')
    for x in (111.365,111.677):
        pole(x,113.507,.092,3.124,.046,'拉丝钢',8)
    box(111.521,113.507,3.196,.682,.22,.132,'银灰')
    box(111.521,113.507,3.124,.603,.181,.019,'园灯')
    lots.cycles(154.554,112.913,22,pi,z=.126)
    lots.cycles(166.938,98.474,35,pi/2,z=.125)
    lots.cycles(125.817,92.287,21,-pi/2,z=.13)
    lots.cycles(223.728,72.175,11,0,z=.123)
    lots.parking(224.671,79.64,4,-pi/2,z=.126,p=.728)
    # Wayfinding board, simplified current directory.
    box(218.529,113.185,2.173,1.932,.254,4.111,'白铝')
    box(219.49,113.188,2.181,.223,.399,4.306,'深蓝漆')
    text('综合教学楼',218.469,113.338,3.598,1.59,.297,'深蓝',pi,.019)
    for j in range(9):
        box(218.568,113.322,3.143-.266*j,1.373,.037,.034,'银灰')
        box(219.11,113.327,3.022-.265*j,.249,.043,.087,'蓝灰')
    flush('阶梯教室 · 街角与铺地')
    collection('06 · 植物/求真路南 · 绿篱')
    hedge(141.767,110.467,160.883,110.424,.879,1.424,.238)
    hedge(164.271,92.173,164.203,108.024,.853,1.371,.22)
    hedge(101.459,79.961,121.41,79.922,.807,1.422)
    hedge(101.908,110.15,121.136,110.11,.933,1.202,.152)
    for x,y,h in ((95.948,99.168,11.713),(96.112,105.895,12.153),(101.487,109.651,12.94),
                  (106.373,107.548,10.53),(115.687,106.499,10.247),(119.913,109.145,11.558)):
        tree('悬铃木',x,y,h,.848,.152)
    for x,y,w,h in [(106.421,109.008,2.083,1.265),(108.921,107.263,2.604,1.441),
                    (112.464,109.171,1.989,1.077),(118.676,108.663,2.871,1.591)]:
        shrub(x,y,h,w,.158)
    for x,y in [(123.553,76.338),(104.028,78.891),(107.561,77.868),(112.59,78.131),
                (165.965,108.668),(166.382,101.438),(166.061,92.569),
                (168.867,86.223),(171.822,77.016),(173.571,103.427),(173.846,94.648),(149.126,112.775),
                (185.906,70.241),(196.311,67.973),(219.788,66.411),(226.412,99.573),(225.738,105.436)]:
        tree(choice(['国槐','白蜡','悬铃木'] if x>126 else ['紫叶李','国槐']),x,y,u(9.315,15.23) if x>126 else u(5.48,9.83),.934,.11)
    for x,y in [(113.351,80.213),(119.128,81.913),(100.131,81.924),(118.764,111.859),(173.116,95.792),(174.411,88.337)]:
        for i in range(5):shrub(x+u(-1.864,1.864),y+u(-1.372,1.372),u(.69,1.032),u(.782,1.55),.087)

def build():
    seed('教学组团');make_palette();park.init()
    collection('02 · 教学与科研/地调楼')
    geo()
    collection('02 · 教学与科研/探工楼和阶梯教室')
    drilling();auditorium()
    collection('02 · 教学与科研/综合教学楼')
    lecture()
    lanes()
    south_grove()

def south_grove():
    # R428_020, R499_043 and R678_013. Relative position inferred from
    # window units and the magnolia. The garden edge is an approximation.
    import fieldstone
    saved=R.getstate()
    collection('05 · 四季广场与六园/综合教学楼南 · 玉兰')
    with place('综合教学楼南 · 花木与棕色地质工作者像'):
        box(202.2,72.025,.082,22.315,3.699,.152,'短草')
        for sign in (-1,1):
            box(202.2,72.025+1.811*sign,.106,22.403,.149,.214,'石板')
            box(202.2+11.114*sign,72.025,.106,.128,3.496,.205,'石板')
        flush('教十三 · 绿地')
        fieldstone.build(200.412,71.29,True)
    collection('06 · 植物/综合楼南 · 海棠、玉兰与紫叶李')
    for name,x,y,h,w in [('海棠',198.194,72.065,4.478,.57),('紫叶李',201.79,72.452,4.793,.619),
                         ('玉兰',203.087,71.689,5.021,.613),('玉兰',211.852,71.979,5.911,.778)]:
        tree(name,x,y,h,w,.143)
    R.setstate(saved)
