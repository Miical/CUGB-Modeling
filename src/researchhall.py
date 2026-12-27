"""科研楼 2008 · Eleven visible floors and skylights on the road side.

Study of P045–048 and /xyfg2/39108. Levels -1…-3 are documented, excluded
from the exterior model. The unobserved north elevation echoes the south.
"""
from civic import *

from park import beacon

def build_palette():
    init()
    grid('科研楼外墙','ddcabc','e8d6c9','a7988e',.491,.904,.011,.412,vertical=True)
    grid('科研楼台基','cab5a4','d9c8b5','948678',.611,.971,.012,.39,vertical=True)
    mat('蓝绿浅玻','527481',.103,.551,coat=.337)
    mat('氟碳灰','66676a',.29,.653)

def metalwin(x,y,z,w=2.535,h=2.487,a=0,hero=True,op=None):
    p,B=frames(x,y,a)
    frame='氟碳灰'
    glass=choice(['蓝绿浅玻','隔光玻璃','玻6','玻5','玻3','玻7','蓝玻','亮1'])
    B(0,.031,z,w+.165,.133,h+.164,'深石')
    B(0,.113,z,w,.04,h,glass)
    for s in (-1,1):
        B(0,.142,z+h*.5*s,w,.124,.073,frame)
        B(s*w*.5,.141,z,.073,.121,h,frame)
        B(s*(w*.5+.116),.224,z,.132,.285,h+.319,'科研楼外墙')
    B(0,.154,z+h*.287,w,.091,.057,frame)
    B(0,.151,z-h*.361,w,.082,.044,'铝窗')
    B(0,.214,z-h*.5-.093,w+.284,.397,.175,'科研楼外墙')
    B(0,.227,z+h*.5+.097,w+.286,.291,.177,'科研楼外墙')
    if w<1.8:
        return
    if not hero:
        B(0,.153,z,.057,.066,h,frame)
        return
    # Asymmetrical casement, sometimes outward-tilted. Glazing and
    # blind sit behind the mullion; no simply painted openings.
    s=choice([-1,1])
    B(s*w*.207,.154,z,.057,.073,h,frame)
    if R.random()<.416:
        d=u(.11,.52)*w
        B(-s*(w*.475-d*.5),.133,z-.03*h,d,.016,h*.604,choice(['烟','灰影','银灰','灰蓝']))
        for j in range(ceil(d/.133)):
            t=w*.475-min(d-.018,.031+j*.133)
            B(-s*t,.139,z-.03*h,.022,.014,h*.605,'灰影')
    if op is None:op=R.random()<.22
    if op:
        def at(i,t):return (*p(s*w*(.212+.272*i),.181+t*.313),z+h*(.278-.64*t))
        patch=[at(0,0),at(1,0),at(1,1),at(0,1)]
        B(s*w*.354,.159,z-.04*h,w*.252,.027,h*.621,'玄')
        face(patch,'蓝绿浅玻')
        for i in range(4):bar(patch[i-1],patch[i],.048,.044,frame)

def upper():
    for x,y,a,w,n in [(0,-14.894,0,67.364,10),(0,14.894,pi,67.364,10),
                      (33.689,0,pi/2,29.799,7),(-33.689,0,-pi/2,29.799,7)]:
        p,B=frames(x,y,a)
        B(0,.091,43.491,w+.129,.427,1.013,'科研楼外墙')
        B(0,.15,44.043,w+.263,.511,.114,'石灰')
        if n==10:
            for s in (-1,1):
                t=s*22.371
                curtain(*p(t,.116),13.395,3.526,29.376,3,17,a,.031)
                for q in [-1,1]:
                    B(t+q*1.841,.343,28.22,.117,.367,29.997,'科研楼外墙')
                B(t,.218,43.006,4.044,.623,.343,'科研楼外墙')
                B(t,.372,28.183,.328,.244,29.447,'科研楼外墙')
        for j in range(8):
            z=15.588+j*3.713
            if n==10:
                for i in range(n):
                    t=(i-4.5)*3.907
                    if a==0 and j==5 and 5<=i<=7:
                        # The three real openings are built from their reveals
                        # outwards in opticslab. Preserve the seeded infill
                        # choices for every other window.
                        import core
                        state=[len(core.verts),len(core.faces),len(core.smooth)]
                        metalwin(*p(t,0),z,2.522,2.356,a,True)
                        del core.verts[state[0]:];del core.faces[state[1]:]
                        del core.slots[state[1]:];del core.smooth[state[2]:]
                        continue
                    metalwin(*p(t,0),z,2.522,2.356,a,a==0)
                for s in [-1,1]:
                    for t in [27.371,30.792]:metalwin(*p(s*t,0),z,1.636,1.896,a,False)
            else:
                for i in range(n):
                    t=(i-3)*3.961
                    if i in (1,2,4,5):
                        B(t,.216,z,.873,.677,3.782,'科研楼外墙')
                    else:metalwin(*p(t,0),z,1.889,2.111,a,False)
        flush('科研楼上部 · '+{0:'南面十跨',pi:'北面十跨',pi/2:'东山墙',-pi/2:'西山墙'}[a])
def podium():
    for x,y,a,w,n in [(0,-15.168,0,67.924,16),(0,15.168,pi,67.924,16),
                       (33.962,0,pi/2,30.346,7),(-33.962,0,-pi/2,30.346,7)]:
        p,B=frames(x,y,a)
        for z,h,d,m in [(12.656,.484,.762,'科研楼台基'),(12.964,.218,.911,'石板'),(13.209,.279,1.049,'深石'),(13.418,.153,1.203,'银灰')]:
            B(0,d*.398,z,w+d*1.948,d,h,m)
        stations=[(-30.88,3.24),(-23.373,5.51),(-17.814,3.31),(-13.666,3.31),(-9.518,3.31),(-5.37,3.31)]
        # Slots beside the central vestibule.
        if n==16:
            for s in (-1,1):
                for k,(t,W) in enumerate(stations):
                    # The first slim return bay has its own projecting pier.
                    t=t*s
                    if k==1:
                        curtain(*p(t,.095),.634,W-.194,10.99,5,8,a,.019)
                        for j in range(2):B(t+1.117*(1-2*j),.294,5.991,.089,.219,10.712,'银灰')
                        if a==0:
                            door(*p(t,.268),.371,4.718,3.129,a,4)
                            visor(*p(t,.427),3.834,5.91,1.77,a,5,False)
                            platform(*p(t,.271),a,5.557,2,1.024,False,.128,.123)
                    else:
                        for j in range(3):
                            z=2.477+3.868*j
                            window(*p(t,.103),z,W-.319,2.738,a,'band','氟碳灰',choice(['蓝绿浅玻','隔光玻璃','玻4','亮1']),2,embed=0.146)
                            for i in range(6):B(t,.305,z-.86+i*.343,W-.261,.116,.077,'铝窗')
                    for sign in [-1,1]:
                        B(t+sign*W*.5,.217,6.066,.762,.876,11.913,'科研楼台基')
                    B(t,.316,11.833,W+.692,.964,.317,'科研楼台基')
                B(s*27.631,.497,6.126,2.268,1.692,12.123,'科研楼台基')
                grille(*p(s*27.627,1.352),11.333,1.529,1.236,15,'石板',a)
                if a==0:
                    address('科研楼',*p(s*27.627,1.374),5.476,a,1.69)
                    B(s*27.629,1.387,4.734,1.087,.116,.686,'门铜')
            curtain(*p(0,.236),4.549,7.55,7.189,5,6,a,.044)
            B(0,.473,11.887,8.428,.946,.317,'科研楼台基')
            B(0,.246,4.53,7.86,.565,.771,'科研楼台基')
            access(*p(0,.332),a,'科研楼',7.492,4.111,2)
            for k in [-1,1]:
                B(k*4.113,.541,6.294,.693,.479,12.293,'科研楼台基')
                if a==0:
                    rail(*p(2.721*k,2.297),*p(2.721*k,4.253),.133,.924,1.992,'亮钢')
        else:
            for i in range(6):
                t=(i-2.5)*4.673
                for j in range(3):
                    window(*p(t,.101),2.487+3.842*j,2.304,2.657,a,'band','氟碳灰',detail=1,embed=0.146)
                B(t,.139,11.879,2.697,.714,.392,'科研楼台基')
        flush('科研楼台基 · '+{0:'求真路入口',pi:'北侧',pi/2:'东侧',-pi/2:'西侧'}[a])

def well(side):
    with place(('东' if side>0 else '西')+'侧 · 地下空间采光顶',side*18.434,-26.334) as ob:
        ob['说明']='地表可见部位按 P046／047，地下方向和净高估计。'
        z0=.183
        # The glazed volume steps up twice. Keep dark surfaces inside
        # the outer glass to suggest the void, no traversable basement.
        base(0,0,.123,24.048,5.418,.219,'石板')
        slab(0,0,.36,23.721,5.026,.125,'碳黑')
        for t,span,h in [(-8.415,7.248,1.439),(-2.822,3.951,2.383),(5.598,12.848,3.313)]:
            x=side*t
            box(x,0,h,span,5.327,.218,'石板')
            slab(x,0,h+.126,span-.208,5.123,.059,'屋面')
            for s in [-1,1]:
                box(x,s*2.657,h-.164,span+.011,.136,.271,'科研楼台基')
                box(x,s*2.646,h+.104,span+.025,.159,.072,'氟碳灰')
                n=ceil(span/1.637)
                for i in range(n):
                    dx=x+span*((i+.5)/n-.5)
                    base(dx,s*2.543,z0,span/n-.041,.035,h-.376,'雨棚玻璃')
                    box(dx+.5*span/n,s*2.544,h*.5,.069,.128,h-.2,'铅灰')
                    if i%2==0:
                        box(dx,s*1.604,h-.264-.035*h,.093,.168,.346+.07*h,'铝边')
                box(x,s*2.551,h*.52,span,.161,.088,'铝窗')
            bx=x-side*(span/2-.223)
            base(bx,0,z0,.773,5.389,h+.13-z0,'科研楼台基')
            for c in [0,1,2]:
                b=x+span*(c/3-.5)
                box(b,0,h-.314,.198,5.262,.144,'白铝')
        box(12.013*side,0,3.14,.187,5.483,.401,'石板')
        for i in range(5):
            box(11.998*side,-2.282+i*1.139,1.656,.206,.139,3.121,'灰白')
        for s in [-1,1]:
            box(0,1.376*s,1.262,23.94,.128,.144,'银灰')
            for j in range(9):
                p=2.625*(j-4)
                bar((p-.118,1.347*s,1.216),(p+1.317,1.347*s,.348),.115,.076,'铝边')
        flush('下沉入口 · 玻璃围护')
    with place('科研楼侧 · 排风亭',side*34.525,-26.268):
        base(0,0,.058,3.236,3.234,4.086,'科研楼台基')
        for X,Y,a in [(0,-1.641,0),(1.633,0,pi/2),(-1.636,0,-pi/2),(0,1.624,pi)]:
            p,B=frames(X,Y,a)
            grille(*p(0,-.006),3.399,2.402,.981,12,'氟碳灰',a)
            B(0,.067,1.688,3.317,.174,1.421,'拉丝钢')
            B(0,.157,1.693,3.074,.087,1.268,choice(['绛红','深蓝','蓝灰']))
            for j in range(7):
                B(.145,.208,2.016-.106*j,u(1.341,2.191),.032,.038,'亚麻')
        slab(0,0,4.555,3.834,3.853,.421,'科研楼台基')
        slab(0,0,4.594,3.92,3.925,.069,'深石')
        flush('排风亭 · 三面格栅')
def flanks():
    collection('00 · 地形与街道/科研楼前庭')
    slab(174.549,131.739,.122,92.013,16.571,.18,'石径')
    slab(137.076,153.167,.12,14.726,34.85,.173,'院铺')
    slab(218.958,152.683,.124,12.205,31.026,.181,'院铺')
    slab(177.883,173.62,.123,91.519,7.001,.177,'旧道')
    for i in range(3):box(178.41,125.74+5.31*i,.127,86.711,.353,.017,'院砖',-.012)
    for s in (-1,1):
        X=178.47+s*19.039
        slab(X,125.456,.173,24.48,1.873,.131,'草坪')
        for x,y in [(X+s*11.486,132.995),(X+s*3.464,132.814),(178.713+6.43*s,135.144)]:
            beacon(x,y)
        for y in [126.37,130.298,134.213]:
            pole(178.657+s*41.68,y,.127,.143,.248,'石板',16,.193)
            blob(178.657+s*41.68,y,.463,.333,.334,.325,'花岗灰',16,9)
        for j in range(4):
            x=178.71+s*11.09;y=130.9+j*2.003
            box(x,y,.126,.419,.614,.017,'铅灰')
            for i in range(9):box(x,y-.265+.064*i,.142,.299,.024,.011,'玄')
    # Soft planted ends and wrap-around pavement to Chengfu Road.
    for x,y,w,d in [(220.98,135.514,9.991,11.414),(136.221,162.776,11.759,8.681)]:
        slab(x,y,.248,w,d,.152,'石板')
        slab(x,y,.283,w-.333,d-.371,.116,'草坪')
    lots.cycles(149.926,173.916,21,pi,z=.123)
    lots.cycles(199.656,173.817,25,0,z=.123)

    lots.parking(220.398,154.736,8,-pi/2,z=.126,p=.849)
    flush('科研楼 · 方格与铺石')
    collection('06 · 植物/科研楼入口与后庭')
    for x,X in [(147.112,170.631),(185.797,209.561)]:
        hedge(x,125.526,X,125.48,1.081,1.728,.188)
        hedge(x,125.577,x,131.278,.953,1.733,.129)
        hedge(X,125.587,X,131.227,.937,1.381,.141)
    for x,y in [(219.094,135.441),(136.248,162.131)]:
        tree('垂柳',x,y,u(10.33,15.713),.972,.25)
        border(x-3.972,y+2.231,x+3.994,y+2.238,.913,.268,'白')
        for j in range(7):shrub(x+u(-3.95,3.669),y+u(-2.217,2.123),u(.68,1.128),u(.816,1.393),.211)
    for x in np.arange(136,221,8.99):
        tree('国槐',x,177.027,u(9.71,14.47),.912,.046)
    for x,y in [(127.038,163.494),(224.802,166.582),(224.112,145.932)]:
        tree('悬铃木',x,y,u(13.21,18.413),.931,.061)

def build():
    seed('科研楼');build_palette()
    import park
    park.init()
    collection('02 · 教学与科研/科研楼')
    with place('科研楼 · 地上十一层',178.712,155.538,-.026,way=293) as b:
        b['层数']='校园风光 39108 介绍 1 至 11 层和地下 3 层，实景照片核对。只建地上。'
        base(0,0,.018,67.916,30.312,13.329,'科研楼台基')
        # Cut out the south bays across the whole storey, without a boolean
        # or z-fighting. Window centres at 34.153 m above campus datum.
        from labcam import width,depth,Z
        top=Z+3.422
        for z1,z2 in ((13.288,Z-.058),(top,43.423)):
            base(0,0,z1,67.331,29.746,z2-z1,'科研楼外墙')
        for x1,x2,y1 in ((-33.6655,-.097,-14.873),(width+.097,33.6655,-14.873),
                         (-.097,width+.097,-14.873+depth+.093)):
            base((x1+x2)/2,(14.873+y1)/2,Z-.058,x2-x1,14.873-y1,top-Z+.058,'科研楼外墙')
        podium();upper()
        roof(0,0,43.506,67.342,29.764,2)
        # The school field views R158_007 and R498_023 show twin
        # square apertures on the west machine room. Depth is estimated.
        for x in [-22.451,22.451]:
            base(x,-3.86,43.431,8.578,16.073,3.466,'科研楼外墙')
            slab(x,-3.863,46.981,8.815,16.352,.199,'石板')
            for side in [-1,1]:
                window(x+side*1.711,-11.917,45.305,.692,.658,0,'plain','铅灰',
                       glass='玻1',detail=0,embed=.143)
            grille(x,4.18,45.285,3.721,1.287,10,'铝窗',pi)
        for j in range(12):
            put(units['hvac2'],(-21.31+j*3.868,10.531,43.647))
        box(0,8.595,43.927,44.306,.869,.844,'银灰')
        for i in range(8):
            box(-21.211+i*6.017,6.344,43.962,.538,5.963,.657,'银灰')
        flush('科研楼 · 顶层机房与通风管')
        for s in [-1,1]:well(s)
    flanks()
