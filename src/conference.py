"""地大国际会议中心。Two-storey podium, perforated western frame, conference wing.

The old OSM level count conflates the tower and the south wing. Compare the
west entrance on the hotel's own banner, east facing rooms P012/P017 and
the court-side sight line R292 bg02. Unobserved roof equipment is inferred.
"""
from civic import *
import park

storey=3.071
Z=10.284
T=Z+storey*11
white='会议石'
def init_centre():
    init();park.init()
    grid(white,'eae8df','dedbd2','adaba5',.913,1.152,.015,.489,0,True)
    grid('柱网饰面','b4b3a9','aaa99e','818182',.721,1.071,.014,.473,0,True)
    mat('香槟板','b8a38c',.312,.487)
    mat('钛黑','43403c',.35,.463)
    mat('茶玻','525457',.097,.502,coat=.265)
    mat('会议蓝','365870',.107,.442,coat=.317)
    mat('会务蓝铝','3a5266',.368,.573,coat=.238)
    mat('竖玻','698496',.104,.487,coat=.362)
    mat('石柱','dedbd2',.424,grain=(5.258,.226,.004))
    mat('晶光','fff8da',.273,0,2.901)
def column(x,y,z=.944,h=9.431,r=.645):
    lathe(x,y,[(z-.031,r*1.427),(z+.139,r*1.427),(z+.198,r*1.373),
               (z+.279,r*1.188),(z+.388,r*1.184),(z+.474,r),(z+h-.281,r),
               (z+h-.212,r*1.116),(z+h,r*1.116)],'石柱',32)
    for j in range(1,6):pole(x,y,z+h*j/6,.012,r+.003,'檐口',30)
def rooms(x,y,a,w,n,near=False):
    p,B=frames(x,y,a)
    d=w/n
    mat='柱网饰面' if near else white
    # 11 guest storeys with paired vertical ribs, balcony glazing and
    # a split strip of slab edges. Vary curtain draw room by room.
    B(0,.069,Z+(T-Z)/2,w,.164,T-Z,'茶玻')
    for i in range(n+1):
        t=d*(i-n*.5)
        B(t,.747,Z+(T-Z)*.5,.382,1.544,T-Z+.461,mat)
        B(t,1.527,Z+(T-Z)*.5,.109,.107,T-Z+.009,'钛黑' if near else '烟')
        if i==n:continue
        t+=d*.5
        for j in range(11):
            h=Z+storey*j
            m=choice(['茶玻','玻0','会议蓝','玻5','玻3','玻4','亮2','亮1'])
            for k in [-1,1]:
                B(t+k*(d*.5-.482),.201,h+1.511,.583,.236,2.661,'灰影' if near else '石灰')
                B(t+k*(d*.5-.788),.257,h+1.528,.11,.318,2.745,'钛黑')
                if R.random()<.748:
                    c=u(.121,.534)
                    B(t+k*(d*.5-.848-.5*c),.277,h+1.554,c,.025,2.513,choice(['铝窗','灰影','石灰','灰蓝']))
            B(t,.231,h+1.574,d-1.472,.038,2.601,m)
            B(t,.326,h+1.532,.057,.18,2.663,'钛黑')
            B(t,.913,h+2.896,d,1.253,.193,'深铝')
            if near:
                B(t,1.418,h+.684,d-.188,.077,1.056,'烟灰玻璃')
                for k in range(8):B(t+(k-3.5)*d/8,1.491,h+.724,.024,.053,.978,'深铝')
            else:
                B(t,1.383,h+.69,d-.148,.059,1.047,'雨棚玻璃')
                B(t,1.399,h+1.194,d-.248,.052,.033,'银灰')
            B(t,1.469,h+.728,.044,.051,1.031,'铁艺')
    for j in range(12):
        h=Z+storey*j
        B(0,.842,h,w,1.504,.237,mat)
        B(0,1.397,h-.223,w,.227,.171,'钛黑' if near else '烟')
        if j<11:B(0,1.465,h+1.241,w,.062,.076,'钛黑')
    B(0,.677,T+.851,w+.252,2.014,1.932,white)
    if near:
        for i in range(n):B(d*(i+.5-n/2),1.719,T+.81,1.718,.081,1.138,'竖玻')
    flush('客房 · 挑板、立柱与前窗')
def edge(x,y,a,w,n,entry=False):
    # Stone columns at the two-storey east base.
    p,B=frames(x,y,a)
    d=w/n
    B(0,.063,4.414,w,.136,9.263,white)
    B(0,.898,Z-.681,w+.042,2.107,1.461,white)
    for i in range(n+1):
        t=(i-n*.5)*d
        B(t,.317,4.632,.796,.782,9.356,white)
        if i==n:continue
        t+=d*.5
        for j in (0,1):
            h=2.966+j*4.233
            B(t,.416,h,d-.643,.738,3.117,'深铝')
            B(t,.808,h,d-.864,.161,2.836,'玻1')
            B(t,.905,h,d-.837,.094,2.694,'烟灰玻璃')
            for k in (-1,1):
                B(t+k*d*.258,.972,h,.118,.093,2.796,'铅灰')
            B(t,.985,h+.981,d-.786,.128,.093,'铅灰')
        if entry and i in (3,8):
            platform(*p(t,.863),a,3.558,6,1.212,True)
            door(*p(t,.923),1.061,3.021,3.335,a,2,'拉丝钢')
            visor(*p(t,.856),4.729,4.159,2.216,a)
        elif i%4==1:
            B(t,1.473,1.896,d+.465,1.149,.209,'石板')
            for k in range(7):B(t,2.013,2.029+.144*k,d+.384,.081,.089,'白铝')
            for q in [-1,0,1]:B(t+q*d*.471,2.036,2.462,.057,.134,.954,'铅灰')
    flush('地面裙房 · 东侧疏散口与百叶')
def frame():
    # Main volume. The arch has an actual clear opening, and a back wall
    # with projecting rooms facing west, as seen from 春晖广场.
    base(-257.192,52.86,-.017,53.844,46.821,Z+.119,white)
    base(-248.361,52.839,Z-.103,36.518,46.747,T-Z+.511,'会议石')
    base(-274.716,37.789,Z-.215,18.761,16.745,T-Z+1.983,white)
    base(-281.117,73.257,Z-.137,6.136,6.141,T-Z+1.964,white)
    base(-281.077,56.171,T-2.106,6.221,38.527,3.928,white)
    slab(-281.062,56.664,T-2.097,6.271,32.014,.144,'钛黑')
    # Window strip, set just inside the two solid piers on the western front.
    for x,y,a in [(-277.116,29.398,0),(-284.105,35.837,-pi/2),(-232.162,29.398,0),(-230.09,30.262,pi/2)]:
        for j in range(13):
            h=3.071+4.453*j if j<2 else Z+.039+storey*(j-1.5)
            window(x,y,h,.548,2.201,a,'plain','香槟板','茶玻',1,embed=.131)
    curtain(-284.149,41.378,.991,9.364,T-2.873,12,13,-pi/2,.071)
    for j in range(12):
        z=Z+storey*j
        box(-284.424,41.398,z-.345,.511,9.431,.545,'钛黑')
        box(-284.657,41.398,z-.043,.116,9.38,.099,'香槟板')
    curtain(-284.239,58.09,.883,23.851,Z-.651,22,2,-pi/2)
    curtain(-281.114,70.141,1.001,5.977,T-3.093,6,13,0)
    curtain(-277.991,73.202,Z,5.92,T-Z,4,11,pi/2)
    # R864_020 (upper right on the 2025 group photograph) and P009l.
    # Recessed, dark anodised fins on a short return between the stone piers.
    for i in range(56):
        y=46.468+i*.424
        box(-284.513,y,5.432,.492,.087,9.637,'会务蓝铝')
        box(-284.756,y,5.434,.066,.099,9.672,'铅灰')
    for z in (.817,5.259,10.173):
        box(-284.622,58.115,z,.593,23.963,.143,'会务蓝铝')
    box(-284.518,58.106,10.34,.78,24.174,.123,'灰白')
    for j in range(4):
        X=-277.881+j*3.891
        box(X,60.911,T-.69,.338,30.839,1.413,'钛黑')
    box(-271.593,74.709,T-.126,13.846,3.072,3.817,white)
    box(-271.658,75.117,T-2.184,13.902,1.247,.791,'竖玻')
    for i in range(10):
        y=46.281+2.649*i
        box(-275.6,y,T-.324,18.539,.178,.692,'白钢网')
        if i<9:box(-270.771,y+1.326,T-.135,9.441,2.502,.062,'雨棚玻璃')
    slab(-275.472,58.501,Z+.332,16.387,24.361,.397,'天台砖')
    # Corner returns to the south window grid.
    for x,d in [(-279.606,9.025),(-232.397,7.615)]:
        base(x,28.639,.018,d,1.604,T+1.778,white)
        for j in range(11):
            window(x+(-1.808 if d>8 else .934),27.82,Z+storey*(j+.482),.568,1.996,0,'plain','香槟板','茶玻',embed=.119)
    flush('西立面 · 巨构方框与通透横梁')
    rooms(-255.689,29.379,0,38.861,9,True)
    rooms(-230.091,53.358,pi/2,44.944,12)
    rooms(-248.361,76.188,pi,36.467,10)
    rooms(-266.679,60.531,-pi/2,28.678,8,True)
    edge(-230.091,53.381,pi/2,44.828,12,True)
    edge(-251.812,76.214,pi,44.504,12)
    for x,y,w,d in [(-229.459,29.689,1.614,3.698),(-229.32,75.744,1.72,4.299),
                    (-265.853,76.966,2.071,2.097)]:
        base(x,y,0,w,d,T+1.817,white)
    for x,y,w,d in [(-231.013,53.402,2.603,47.891),(-266.249,60.925,2.321,32.579),
                    (-248.272,30.112,36.762,2.931),(-248.01,75.947,37.01,2.376)]:
        base(x,y,T-.016,w,d,1.831,white)
        slab(x,y,T+1.901,w+.14,d+.212,.112,'女儿墙')
    roof(-248.178,53.259,T+.449,34.744,42.566,2)
    for y in (40.615,61.488):
        base(-247.658,y,T+.362,9.166,10.463,2.656,'灰粉刷')
        slab(-247.658,y,T+3.178,9.392,10.819,.234,'石板')
        grille(-247.681,y-5.238,T+2.088,6.344,1.31,11,'铝窗')
        for j in range(4):put(units['vent0'],(-250.02+1.651*j,y-1.363,T+3.181))
    for j in range(6):put(units['hvac2'],(-239.461,40.62+4.137*j,T+.483),pi/2)
    flush('屋面 · 机房与检修道')

def theatre():
    # East curtain enclosing the two-level conference rooms curves in
    # plan, in contrast with the rectangular, louvered ends.
    base(-252.018,6.139,0,36.11,43.63,10.686,white)
    base(-235.436,6.364,.018,6.928,43.976,11.136,white)
    for s in (-1,1):
        y=5.823+s*16.769
        base(-231.71,y,0,4.904,10.641,10.986,white)
        window(-229.236,y-s*.789,7.928,3.692,1.665,pi/2,'band','深铝',detail=1,embed=.093)
        for j in range(3):window(-229.206,y-s*2.692+j*1.837,2.946,1.333,2.857,pi/2,'plain','深铝',embed=.091)
    arcstart=-.371;step=.742/18
    X=-258.964;Y=5.821;r=31.961
    for i in range(18):
        t=arcstart+step*(i+.5)
        x,y=circ(X,Y,r,t)
        a=pi/2+t;p,B=frames(x,y,a)
        w=r*2*sin(step/2)+.028
        B(0,-1.981,5.568,w,3.612,10.832,white)
        for z,d in [(1.222,2.287),(5.535,2.916),(9.915,2.232)]:
            B(0,.026,z,w,.566,d,white)
        for z in [3.223,7.847]:
            B(0,-.093,z,w,.13,1.866,'茶玻' if i%2 else '烟灰玻璃')
            B(-w*.495,-.027,z,.061,.124,1.833,'深铝')
            B(0,.143,z-.912,w,.311,.098,'白铝')
    window(-229.219,19.072,5.438,1.047,7.432,pi/2,'slit','深铝','蓝玻',embed=.106)
    for h in (3.821,6.952):grille(-229.118,19.052,h,1.066,1.397,14,'铅灰',pi/2)
    # Slatted screen, seen through the poplars on 摇篮路.
    curtain(-251.832,-15.768,.821,35.76,9.721,20,3)
    for i in range(55):
        z=3.132+i*.216
        if i<34 or i>44:
            box(-251.581,-16.251,z,34.772,.62,.077,'铅灰')
    for i in range(7):
        x=-269.535+5.922*i
        box(x,-16.099,7.518,.285,.918,14.746,'铝窗')
        box(x,-12.081,14.107,.284,9.169,.293,'铝窗')
    box(-251.759,-16.423,14.153,36.301,.316,.327,'灰白')
    for j in range(36):box(-251.778,-16.592+j*.231,14.169,36.12,.072,.145,'铝边')
    base(-254.13,8.703,10.481,27.837,29.781,1.933,white)
    roof(-254.29,8.707,12.462,27.348,29.513,2)
    for j in range(8):
        x=-264.556+j*2.974
        grille(x,-6.201,11.592,2.684,1.382,14)
    for j in range(2):
        for i in range(4):put(units['hvac2'],(-242.22-4.828*j,-7.91+3.944*i,12.582 if i else 10.79),pi/2)
    flush('附楼 · 弧窗与遮阳檐')

def foyer():
    # Western drop-off and the projecting silver canopy. P009f and P010f.
    y=6.198;X=-270.106
    slab(-260.512,y,.948,44.987,45.157,.956,'深石')
    steps(-283.064,y,.127,45.153,5,.356,.164,-pi/2,stone='深石',hand=False,marks=True)
    steps(-276.71,-16.395,.127,12.546,5,.34,.164,0,stone='深石',hand=False)
    curtain(X,y,.913,44.194,9.776,27,2,-pi/2,.118)
    for i in range(22):
        box(X-.421,y+(i-10.5)*1.987,5.671,.58,.091,9.644,'香槟板')
    for xx in [-272.675,-278.342]:
        for yy in [-14.661,-6.521,2.042,10.384,18.788,27.175]:
            if xx==-272.675 and 0<yy<14:continue
            column(xx,yy,.949,9.462,.613)
    for yy in [-14.671,-6.511,2.012,10.341,18.819,27.145]:
        column(-281.49,yy,.949,9.477,.678)
    for side in (-1,1):
        yy=y+side*5.514
        column(-271.909,yy,.956,9.522,.919)
        box(-271.367,yy+.75*side,5.553,1.758,1.153,9.244,white)
        box(-270.923,y+side*2.751,2.948,.586,4.966,3.77,'茶玻')
    # Revolving entry, with cylindrical bent-glass wings and an axial drum.
    cx=-271.654;r=1.984
    for side in (-1,1):
        door(-271.412,y+side*3.507,.975,2.385,3.929,-pi/2,2,'门铜',True)
        for i in range(12):
            a=side*pi/2+(i-5.5)*.127
            x,y1=circ(cx,y,r,a)
            box(x,y1,2.893,.261,.053,3.806,'雨棚玻璃',a+pi/2)
            if i%4==0:pole(x,y1,.971,3.902,.037,'门铜')
    pole(cx,y,.951,3.827,.094,'门铜')
    pole(cx,y,4.712,.226,2.013,'门铜',40)
    for i in range(4):
        a=pi*.11+i*pi/2
        x,y1=circ(cx,y,.95,a)
        box(x,y1,2.849,1.803,.044,3.641,'雨棚玻璃',a)
        box(x,y1,1.182,1.833,.072,.291,'门铜',a)
        pole(*circ(cx,y,1.844,a),.965,3.783,.046,'香槟板')
    box(-271.193,y,5.684,2.223,10.298,1.957,'柱网饰面')
    text('地大国际会议中心',-272.336,y,6.014,6.789,.562,'鎏金',-pi/2,.057,spacing=1.23)
    text('Geosciences International Conference Centre',-272.351,y,5.461,6.411,.181,'金色外墙字',-pi/2,.027,bevel=.0009)
    # Coffered skylights along the north side of the entrance.
    box(-281.621,6.007,11.282,3.565,46.35,1.797,white)
    # Rectangular soffit joints and flush fittings, visible on P009f/l.
    for j in range(25):
        y1=-16.827+1.857*j
        box(-281.604,y1,10.382,3.492,.016,.007,'檐口')
    for p0 in (-282.411,-280.772):
        box(p0,6.041,10.381,.016,45.723,.009,'檐口')
    box(-275.631,-8.097,11.282,8.533,17.88,1.797,white)
    box(-275.633,24.577,11.282,8.529,9.341,1.797,white)
    box(-270.953,-16.278,11.353,24.757,1.921,1.962,white)
    box(-271.489,-12.092,10.802,22.282,9.04,.836,'香槟板')
    box(-271.11,6.15,11.008,2.74,46.155,1.349,white)
    # Cut back the central solid canopy beneath the roof lights in local bays.
    flush('旋转门 · 雨棚与门庭石柱')
    for i in range(13):
        y1=-14.212+i*3.214
        if 4<i<11:
            box(-275.836,y1,11.735,8.273,3.231,.056,'雨棚玻璃')
            for j in range(3):
                box(-278.979+j*2.487,y1,11.684,.081,3.192,.115,'铝窗')
        for x in (-281.467,-278.411,-273.082):
            if i<5 or i>10 or x<-280:pole(x,y1,10.28,.121,.133,'冷灯')
            if i%3==1 and x==-278.411:
                practical('国会 · 门廊点灯',(x,y1,10.094),658,(1,.737,.461),.558,(x,y1,.978),114,14)
        box(-275.902,y1-1.603,11.014 if 4<i<12 else 10.309,8.181,.238,1.62 if 4<i<12 else .174,'铝窗')
    # Annular lounge protrudes into the southern end of the porch.
    for j in range(24):
        a=pi/2+(j+.5)*pi/24
        x,y1=circ(-269.411,-8.874,4.143,a)
        box(x,y1,5.673,.565,.128,9.368,'茶玻' if j%4 else '玻1',a+pi/2)
        pole(*circ(-269.411,-8.874,4.22,a-.0654),.964,9.459,.046,'门铜')
        for z in (1,4.775,9.211):
            box(x,y1,z,.562,.153,.128,'香槟板',a+pi/2)
    flush('落客门廊 · 夹胶玻璃、曲面休息厅')
def ground():
    slab(-257.712,83.067,.128,56.822,10.56,.148,'通砖')
    slab(-225.509,51.977,.129,5.933,53.671,.138,'院铺')
    slab(-252.821,-19.691,.124,52.639,5.891,.149,'院铺')
    for y in (41.657,62.388,73.105):
        slab(-226.431,y,.207,3.503,7.226,.213,'短草')
        for j in range(41):box(-224.68,y-3.413+j*.171,.313,.036,.108,.341,'木隔片')
        box(-224.677,y,.32,.051,7.068,.039,'柚木')
    for x in [-232.312,-257.97,-281.131]:
        for k in range(2):blob(x+k*1.086,88.284,.471,.71,.709,.684,'石板',16,10)
    lots.parking(-256.073,83.521,12,0,z=.135,p=.561)
    lots.parking(-223.667,1.246,4,pi/2,z=.033,p=.55,lines=False)
    lots.cycles(-274.873,-19.572,10,pi,z=.124)
    flush('会务 · 小径与草坪')
    collection('06 · 植物/会议中心')
    for x in (-265.649,-259.27,-245.814,-236.012):
        tree('国槐',x,-19.351,u(10.115,14.662),.714,.097)
    for y in (42.284,61.287,72.173):shrub(-226.612,y,.78,1.132,.229)
    for y in (-6.692,4.381,20.451,39.632,63.713):
        tree('红枫',-226.612 if y>6 else -225.057,y,u(3.23,4.061),.811,.18 if y>25 else .084)['记载']='R363 会议中心东侧增植五棵红枫，种植点估计。'
    hedge(-266.414,-18.261,-233.067,-18.265,.748,.951,.141)

def build():
    init_centre();seed('地大国际会议中心')
    collection('08 · 会务与后勤/国际会议中心')
    with place('地大国际会议中心 · 主楼',way=380) as ob:
        ob['校准']='R122、R283_bg00 西向立面，P009/010 门廊，西面金属竖格 R864_020，P012/017 东面，R292、R294 支持主楼13层、附楼2层。'
        frame()
    with place('国际会议中心 · 南附楼'):
        theatre();foyer();lanterns()
    ground()
    alternate_sign()

def lanterns():
    # Seasonal dressing visible in the west porch views R312_012 & 037.
    # Kept as a single separate object group for any other season.
    with place('西廊 · 节庆挂饰'):
        pole(0,0,.458,.793,.018,'门铜')
        pole(0,0,.446,.088,.237,'鎏金',24)
        pole(0,0,-.583,.115,.212,'鎏金',24)
        for i in range(18):
            a=tau*i/18
            blob(.215*cos(a),.215*sin(a),0,.544,.544,.509,'红漆',16,10)
            path([(r*cos(a),r*sin(a),z) for r,z in [(.211,-.485),(.551,-.405),(.713,-.222),(.767,0),(.713,.227),(.571,.41),(.217,.486)]],.008,'鎏金',5)
            rod((.133*cos(a),.133*sin(a),-.562),(.153*cos(a),.153*sin(a),-.881),.018,'金黄',6)
        pole(0,0,-.711,.132,.063,'金字')
        for k in (-1,1):toroid(0,0,k*.403,.551,.019,'鎏金')
        lantern=flush('红灯笼 · 门廊',True)
        for y in (-10.569,-2.278,6.169,14.613,22.957):
            put(lantern,(-281.517,y,9.178))

def alternate_sign():
    # An earlier western sign is only visible in one promotional view.
    # Leave the sign off in the base scene as in the university gallery.
    c=collection('08 · 会务与后勤/国际会议中心/选配 · 西侧高位红字')
    c['选配说明']='R312_010 与 T0000 同一画面，摄期未明。R122_003、R283_bg00、R312_011 留白。要显示请同时开启集合的视口与渲染开关。'
    c['默认隐藏']=True
    with place('西侧楼名 · 单一照片版本',-284.217,37.626,-pi/2,z=T+.641):
        text('地大国际会议中心',0,-.079,.038,13.986,1.237,'红漆',0,.076,spacing=1.245)
        text('Geosciences International Conference Centre',0,-.047,-.934,13.838,.371,'花岗红',0,.045,bevel=.002)
        # Stylised inset disk. No logo file used.
        rod((-9.031,-.003,-.157),(-9.031,-.111,-.157),1.002,'红漆',48)
        for i in [0,1]:
            loop(-9.031,-.113,-.157,.847-i*.27,.034,'金字',32,'y')
        for i in range(4):
            a=i*pi/2+.23
            bar((-9.031+.227*cos(a),-.122,-.157+.227*sin(a)),
                (-9.031+.663*cos(a+.54),-.122,-.157+.663*sin(a+.54)),.044,.039,'金字')
        flush('红底嵌片 · 近似')
