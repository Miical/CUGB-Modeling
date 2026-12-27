"""1950s teaching group. Renovation state follows the university's 2022
completion photographs. Ground footprints adjusted within OSM envelopes.
"""
from craft import *
from materials import mat,grid

def init():
    if '赤砖' in mats:return
    grid('赤砖','9c4434','88372c','a76550',.072,.232,.005,.693,.5,True)
    grid('北墙砖','b26a50','a35243','bc7962',.078,.245,.005,.68,.5,True)
    mat('院牌镜银','e8e5df',.315,.621,coat=.235)
    mat('院楼门玻','7e8e96',.095,.717,spec=.56,coat=.233)
    grid('黑石分缝','484546','504c4a','262424',.418,.852,.009,.498,0,True)
    mat('老窗','303635',.32,.48)
    mat('旧檐','b2ada5',.57,grain=(6.2,.18,.004))
    mat('粉砂岩','dcd5c6',.59,grain=(3.4,.12,.003))
    mat('石基','4b4541',.58,grain=(4,.38,.004))
    mat('凝灰石','8c8d92',.64,grain=(7.2,.56,.008))

def enamel(no,x,y,z,a=0):
    box(*off(x,y,a,0,.084),z,1.363,.223,.421,'白铝',a)
    box(*off(x,y,a,-.18,-.044),z,1.033,.033,.403,'地大蓝',a)
    text('教%d楼'%no,*off(x,y,a,-.171,-.068),z+.028,.623,.158,'白字',a,.008)
    text('No. %d Teaching Building'%no,*off(x,y,a,-.177,-.067),z-.124,.771,.049,'白字',a,.007,spacing=1.24)
    text(str(no),*off(x,y,a,.503,-.036),z,.179,.304,'深蓝',a,.011)
    for s in (-1,1):box(*off(x,y,a,-.178,-.064),z+s*.171,.94,.011,.011,'白铝',a)
def plate(s,x,y,z,w=1.187,m='拉丝钢',a=0,style='印'):
    box(*off(x,y,a,0,.105),z,w,.252,w*.547,m,a)
    text(s,*off(x,y,a,0,-.027),z,w*.888,min(.19,w*.81/len(s)),'黑钢',a,.008,style=style,bevel=.0007)
    for i in [-1,1]:
        for j in [-1,1]:
            rod((*off(x,y,a,i*w*.456,0),z+w*.224*j),(*off(x,y,a,i*w*.456,-.038),z+w*.224*j),.014,'门铜',8)

def frames(X,Y,a):
    def pos(t,b):return off(X,Y,a,t,-b)
    def B(t,b,k,w,d,h,m):
        box(*pos(t,b),k,w,d,h,m,a)
    return pos,B

def bevel_panel(pos,a,c,z,w,h):
    # Painted octagonal moulding over the spandrel of a paired window.
    for width,height,depth,material in [(w,h,.181,'旧檐'),(w-.114,h-.117,.217,'灰白'),(w-.231,h-.211,.237,'粉砂岩')]:
        if depth==.181:
            box(*pos(c,.085),z,width*.73,.274,height*.74,'旧檐',a)
        px=width*.5;pz=height*.5;t=height*.145
        p=[(-px+t,-pz),(px-t,-pz),(px,-pz+t),(px,pz-t),(px-t,pz),(-px+t,pz),(-px,pz-t),(-px,-pz+t)]
        v=[(*pos(c+x,k),z+y) for k in [depth,depth+.048] for x,y in p]
        mesh(v,[tuple(range(8,16)),tuple(reversed(range(8)))]+bridge(8),material)
def sash(X,Y,z,w,h,a,color='老窗',large=False):
    # Painted steel sections inside the masonry opening
    window(X,Y,z,w,h,a,'plain',color,detail=2,glassratio=.263,embed=0.134)
    pt,B=frames(X,Y,a)
    cnt=max(2,round(w/.91)) if large else max(2,round(w/1.054))
    for k in range(1,cnt):
        t=(k/cnt-.5)*w
        B(t,.128,z,.056,.082,h,color)
        if large and k%2:
            B(t+.036,.133,z-.152,.021,.079,h*.721,'铝窗')
    B(0,.136,z+h*.21,w,.071,.064,color)
    B(0,.098,z-h/2-.031,w+.18,.289,.086,'灰白')

def trim(x,y,w,a,typ=0):
    pos,B=frames(x,y,a)
    h=(13.14,16.872)[typ]
    ht=2.16 if typ else 1.786
    for z,t,d,m in [(.5*ht,ht,.119,'黑石分缝' if not typ else '凝灰石'),(ht-.01,.066,.17,'石板'),
                    (4.894,.943,.34,'粉砂岩'),(4.424,.092,.413,'旧檐'),(5.39,.085,.378,'灰白'),
                    (h-.053,.871,.38,'粉砂岩'),(h+.45,.174,.628,'旧檐'),(h+.633,.253,.707,'灰白'),
                    (h+.81,.12,.787,'门石'),(h+1.031,.343,.271,'银灰'),(h+1.256,.121,.352,'铅灰')]:
        B(0,d*.4,z,w+.116,d,t,m)
def redwall(x,y,w,a,n,kind='plain',door_at=(),pil=False):
    pos,B=frames(x,y,a)
    trim(x,y,w,a)
    pitch=w/n
    for i in range(n):
        t=(i-(n-1)*.5)*pitch
        side=(i==0 or i==n-1)
        main=(kind=='back' and side or kind=='return' and abs(t)>1.3 or kind=='front' and i in (1,2))
        tight=kind=='end' and side
        if kind=='front':continue
        if tight:
            # P105f, R051_006 and WMC08. The exposed end wall has two
            # very slim outer lights and a low opening at the skirting.
            if w>18:
                sash(*pos(t,.056),3.147,.766,2.005,a)
                for z in (6.791,10.844):
                    sash(*pos(t,.043),z,1.031,2.217,a)
                    B(t,.113,z+1.161,1.24,.316,.091,'灰白')
            elif t*x<0 or abs(t)<5.434:
                sash(*pos(t,.073),3.034,.948,1.233,a)
            continue
        if not main and i not in door_at:
            if kind=='back' and i in (1,7):
                sash(*pos(t*.977,.049),3.05,2.115,2.378,a)
            else:
                sash(*pos(t,.037),3.19,pitch*.786,1.975,a)
        else:
            if not main:
                door(*pos(t,.111),.544,pitch*.655,2.68,a,2,frame='老窗')
                steps(*pos(t,.187),.099,pitch*.69,3,.358,.151,a)
                B(t,.746,3.518,pitch*.726,1.581,.106,'玻6')
                for s in (-1,1):
                    rod((*pos(t+s*.263*pitch,.07),4.105),(*pos(t+s*.263*pitch,1.34),3.612),.018,'不锈钢')
        ww=pitch*.738
        if kind=='back' and side:
            ww=1.326
            t=15.503 if t>0 else -15.503
        for j in range(2):
            z=6.837+j*3.989
            sash(*pos(t,.047),z,ww,2.313,a,large=True)
        B(t,.055,8.849,ww+.109,.261,1.527,'粉砂岩')
        bevel_panel(pos,a,t,8.849,ww-.159,1.228)
        B(t,.048,5.59,ww+.047,.277,.436,'粉砂岩')
        if ww>2:
            bevel_panel(pos,a,t,5.557,ww-.233,.369)
    if pil:
        for i in range(1,n):
            t=w*(i/n-.5)
            B(t,.208,8.983,pitch*.184,.498,7.214,'赤砖')
            if not (kind=='back' and abs(t)>13.4):
                B(t,.227,2.56,pitch*.182,.445,3.721,'赤砖')
                B(t,.274,.897,pitch*.193,.463,1.782,'黑石分缝')
            B(t,.206,4.878,pitch*.241,.642,1.008,'粉砂岩')
            B(t,.218,12.92,pitch*.216,.51,.294,'粉砂岩')
    if w>=10 and kind not in ('back','front'):
        for s in (-1,1):
            u0,v0=pos(s*(.5*w-1.079),.553)
            pipe_color='烟' if kind=='end' else '铅灰'
            pole(u0,v0,.279,13.8,.071,pipe_color,9)
            for z in [2.1,5.76,10.67]:
                pole(u0,v0,z,.07,.081,'烟')
                B(s*(.5*w-1.079),.231,z+.021,.071,.688,.042,pipe_color)
            rod((u0,v0,.31),(*pos(s*(.5*w-1.079),.739),.209),.072,pipe_color,9)
def canopy(no,x,y,a,w=10.47,red=False):
    pos,B=frames(x,y,a)
    ht=.812 if red else .909
    B(0,1.275,ht*.51,w-.273,2.44,ht,'石板')
    steps(*pos(0,2.47),.114,w-.18,5,.351,(ht-.114)/5,a,'水泥',True)
    B(0,1.24,ht+.026,w-.185,2.524,.096,'花岗灰')
    if red:
        for x0 in [-1,0,1]:
            X,Y=pos(x0*2.827,.206)
            door(X,Y,ht+.062,2.605,3.1,a,2,frame='深铝')
    else:
        # P101b, R129_014. Six glass door leaves are flanked by two large
        # windows. The college plaque is on the brickwork, not the column.
        D=6.746
        door(*pos(0,.206),ht+.062,D,3.1,a,6,frame='老窗')
        for s in (-1,1):
            sash(*pos(s*5.986,.214),3.13,2.476,1.753,a,'老窗')
            B(s*5.986,.152,1.497,2.634,.421,1.49,'黑石分缝')
            B(s*5.986,.264,2.234,2.691,.368,.075,'门石')
            B(s*w*.432,1.99,3.179,.464,.143,.91,'门铜')
            B(s*w*.432,2.062,3.179,.368,.081,.839,'暖灯')
        college('地球科学与资源学院','School of Earth Sciences and Resources',x+4.075,'深蓝',3.153,y+.103)
        # Two brass plates on the other side, faces unreadable in P101b.
        for z in (2.931,3.645):
            B(-4.016,.041,z,1.119,.531,.678,'门铜')
            B(-4.016,.314,z,1.072,.024,.629,'拉丝钢')
            for i in (-1,1):
                B(-4.016,.33,z-.014+.118*i,.736,.009,.018,'门铜')
        B(-4.016,.018,2.453,.144,.636,.213,'老窗')
        B(-4.016,.342,2.47,.107,.027,.053,'冷灯')
        B(0,.191,4.136,15.106,.882,.204,'旧檐')
    for s in [-1,1]:
        B(s*w*.432,.987,2.413,.982,1.94,3.73,'赤砖')
        B(s*w*.432,1.037,1.142,1.026,2.022,.761,'石基')
    depth=2.974 if red else 4.637
    for z,t,d,m in [(4.122,.239,0,'灰白'),(4.324,.265,.13,'旧檐'),(4.588,.294,.279,'粉砂岩'),
                    (4.773,.126,.319,'灰白'),(4.91,.216,.363,'铅灰')]:
        B(0,depth*.5,z,w+d,depth+d,t,m)
    for i in range(8):
        X,Y=pos(w*.804*((i+.5)/8-.5),depth*.651);pole(X,Y,3.973,.057,.094,'冷灯',14)
    if not red:
        for i in (-1,1):
            B(w*.39*i,depth*.45,3.79,.32,depth,.524,'粉砂岩')
    for s in (-1,1):
        run=6.94
        # Ramped ends are editable five-sided prisms with a continuous handrail.
        t=w*.5*s
        vv=[(*pos(t+q*s,b),z) for b in [1.224,2.361] for q,z in [(0,.094),(run,.094),(run,.154),(0,ht)]]
        mesh(vv,boxfaces if s>0 else [tuple(reversed(f)) for f in boxfaces],'花岗灰')
        for k in range(6):
            q=k/5
            X,Y=pos(t+run*s*q,2.367)
            pole(X,Y,mix(ht,.157,q),.86,.025,'铝窗',8)
        for k in [.47,.856]:
            rod((*pos(t,2.367),ht+k),(*pos(t+run*s,2.367),.156+k),.034,'亮钢')
    flush(f'教{no} · 雨棚、踏步及玻璃门')
def leaf(x,y,z,a,w,steps_n=0):
    # Paired glass leaves. The bolted projecting brackets on P096/099 are
    # below the glazing, with no hanging tie to the floor above.
    import civic
    civic.init()
    p,B=frames(x,y,a)
    if not a and not steps_n:
        # R129_015–017. Two reflecting door leaves with narrow dark frames.
        B(0,.054,z+1.19,w+.163,.22,2.422,'深铝')
        B(0,.18,z+1.18,w,.044,2.369,'院楼门玻')
        for side in (-1,1):
            for t in (.037,w/2):
                B(side*t,.207,z+1.165,.071,.1,2.324,'老窗')
            for j in range(3):
                B(side*w/2,.25,z+.29+j*.88,.031,.042,.128,'铝边')
            h=side*.165
            B(h,.343,z+1.122,.029,.042,.892,'亮钢')
            for k in (.725,1.527):B(h,.275,z+k,.033,.159,.036,'亮钢')
            B(side*.547,.249,z+2.302,.34,.149,.086,'铝窗')
        B(0,.22,z+2.356,w+.115,.128,.103,'老窗')
        B(0,.211,z+.075,w+.103,.092,.129,'老窗')
        B(0,.322,z+.013,w+.246,.541,.116,'门石')
    else:
        door(*p(0,.084),z,w,2.412,a,2,'老窗')
    B(0,.746,z+2.766,w+1.04,1.614,.025,'雨棚玻璃')
    for i in range(4):
        t=(i-1.5)*(w+.709)/3
        B(t,.712,z+2.643,.055,1.518,.119,'老窗')
        B(t,.067,z+2.626,.095,.244,.191,'铅灰')
        B(t,1.473,z+2.648,.071,.025,.117,'不锈钢')
        for b in (.245,1.337):
            pole(*p(t,b),z+2.695,.068,.032,'不锈钢')
            pole(*p(t,b),z+2.776,.018,.047,'铝边')
            for side in (-1,1):
                k=t+side*.09
                rod((*p(t,b),z+2.7),(*p(k,b),z+2.753),.014,'不锈钢')
                pole(*p(k,b),z+2.743,.043,.031,'亮钢')
    B(w/2+.357,.038,z+1.29,.114,.231,.185,'烟')
    B(w/2+.357,.16,z+1.311,.087,.018,.042,'冷灯')
    if steps_n:
        ht=z-.122
        B(0,.825,z*.5,w+.43,1.656,z,'水泥')
        steps(*p(0,1.655),.122,w+.425,steps_n,.305,ht/steps_n,a,'花岗灰',False)
        for s in (-1,1):
            def railpoint(j,h):
                return (*p(s*(w*.5+.132),max(.317,1.766+j*.305)),z-max(0,j)*ht/steps_n+h)
            for j in [-5,-2,0,steps_n/2,steps_n-1]:
                rod(railpoint(j,-.091),railpoint(j,.904),.024,'亮钢')
            for j,k in [(-5,0),(0,steps_n-.345)]:rod(railpoint(j,.909),railpoint(k,.909),.036,'不锈钢')
def college(title,english,x,colour,z=2.456,y=-11.557):
    box(x,y+.088,z,.923,.196,.688,'院牌镜银')
    for i in (-1,1):
        for j in (-1,1):
            xx=x+.435*i;zz=z+.318*j
            rod((xx,y,zz),(xx,y-.018,zz),.009,'亮钢')
        xx=x+.325*i;zz=z+.161
        # Simplified round college stamps. No raster or scan of the logo.
        rod((xx,y-.009,zz),(xx,y-.015,zz),.051,'地大蓝' if i<0 else colour,24)
        loop(xx,y-.015,zz,.038,.0035,'白字',20,'y')
        box(xx,y-.015,zz,.017,.005,.052,'白字')
        box(xx,y-.015,zz,.049,.004,.011,'白字')
    text('中国地质大学（北京）',x,y-.013,z+.17,.452,.044,'黑钢',depth=.004,style='书',bevel=.0006)
    text(title,x,y-.014,z-.031,.616,.082,'黑钢',depth=.005,style='书',bevel=.0007,spacing=1.11)
    text(english,x,y-.013,z-.125,.612,.037,'黑钢',depth=.004,style='衬',bevel=.00054)
def bay(no,s):
    # South door (P096 and R129_015–017), with the twin windows above it.
    t=s*15.503
    leaf(t,-11.43,.157,0,2.412)
    window(t,-11.512,3.758,2.411,.525,0,'plain','老窗',detail=1,embed=0.134)
    box(t,-11.569,3.446,2.934,.373,.091,'粉砂岩')
    box(t,-11.641,3.758,.056,.141,.52,'老窗')
    # P096b and P077r show bare brick beside the eastern doors.
    # The tall window immediately right of both plaques in R129_016
    # and R129_017 identifies the western doors.
    if s<0:
        if no==3:
            college('人工智能学院','School of Artificial Intelligence',t-1.985,'深蓝')
            college('数理学院','School of Science',t+1.985,'地大蓝')
        else:
            college('经济管理学院','School of Economics and Management',t+1.985,'赤砖')
    slab(t,-16.014,.137,3.941,9.519,.161,'院铺')
    for q in [-1,1]:box(t+q*1.979,-16.226,.132,.135,9.008,.121,'花岗灰')
    # The courtyard stair extends past the end of the classroom wing.
    # Wing cap: a recessed corner with a narrow, tall slot-light stairwell.
    X=s*25.619
    base(X,14.415,0,7.226,2.822,13.759,'赤砖')
    roof(X,14.442,13.838,7.282,2.759,0)
    redwall(X,15.853,7.287,pi,3,'plain',pil=True)
    for a in [-1,1]:
        x=X+a*3.625
        trim(x,14.422,2.887,a*pi/2)
        if a==-s:leaf(x,14.421,.901,a*pi/2,1.787,5)
    enamel(no,s*20.052,13.159,6.647,pi)
    # Inward-facing access on each return. The rail follows the rise in the paving.
    x=s*18.266
    a=-s*pi/2
    p,B=frames(x,6.263,a)
    leaf(x,6.263,.856,a,2.187)
    B(0,1.064,.433,3.271,2.115,.837,'花岗灰')
    steps(*p(0,2.121),.12,3.267,5,.347,.147,a,'水泥')
    run=8.141
    vv=[(*p(-s*(1.622+q),b),z) for b in [.387,2.081] for q,z in [(0,.082),(run,.082),(run,.158),(0,.856)]]
    mesh(vv,boxfaces if s<0 else [tuple(reversed(f)) for f in boxfaces],'花岗灰')
    for b in [.425,2.039]:
        for k in range(8):
            pole(*p(-s*(1.63+run*k/7),b),mix(.843,.143,k/7),.941,.027,'铝窗')
        for k in [.442,.917]:
            rod((*p(-s*1.63,b),.856+k),(*p(-s*(1.63+run),b),.158+k),.031,'亮钢')
    slab(s*15.634,11.972,.123,5.261,15.988,.14,'通砖')
    slab(s*24.471,16.596,.116,18.113,6.829,.14,'通砖')
    flush('教%d · '%no+('东' if s>0 else '西')+'侧门、雨棚与无障碍坡道')

def historic(no,j,x):
    collection('02 · 教学与科研/教三与教四')
    seed(j)
    centerY=0.56 if no==3 else .0
    with place(('教三楼 · 人工智能与数理' if no==3 else '教四楼 · 经济管理'),x,centerY,way=j) as ob:
        ob['依据']='建设处 760970，2022-07 竣工、揭牌 R129、全景 096–104；2020 R452 仅辅助估算。两栋平面按同一模数近似。'
        ob['建筑面积资料（平方米）']=3451.2
        if no==3:
            ob['铭牌']='西门双牌位置据 P096b、R129。2022 左为信息工程学院，人工智能学院 2025 成立 R864，新名称据 2026 发布的招生材料 D29，未复核换牌日期与牌面。'
        if no==4:
            ob['进深']='教四北侧须留出自行车带与通行巷，OSM 北界 13 m，P102–104。P105、WMC08 西侧窄窗与落水管。'
            ob.scale.y=.905
            ob.location.y=-1.087
        base(0,-3.725,0,36.66,15.31,13.75,'赤砖')
        for s in (-1,1):base(s*25.52,2.87,0,14.42,20.462,13.762,'赤砖')
        flush('教%d · 砖混 U 型平面'%no)
        redwall(0,-11.409,36.67,0,9,'back',pil=True)
        redwall(0,3.95,36.672,pi,9,'centre',pil=True)
        for s in (-1,1):
            redwall(s*25.52,-7.369,14.457,0,4,'end',pil=True)
            redwall(s*25.52,13.127,14.451,pi,4,'front',pil=True)
            redwall(s*32.738,2.875,20.491,s*pi/2,5,'end',pil=True)
            redwall(s*18.284,8.56,9.16,-s*pi/2,2,'return')
            # Short return from the street side to the recessed wings
            trim(s*18.349,-9.347,4.073,s*pi/2)
            pole(s*18.71,-10.76,.054,14.056,.081,'铅灰',8)
        flush('教%d · 红砖壁柱、白色腰线、石质勒脚'%no)
        for s in [-1,1]:
            roof(s*25.51,2.799,13.824,14.411,20.594,0)
            # The narrow last bay on the outer face is glazed, not a board.
            enamel(no,s*18.388,-8.876,6.493,s*pi/2)
            enamel(no,s*30.138,-7.415,6.451)
        roof(0,-3.725,13.812,36.61,15.31,0)
        flush('教%d · 低坡顶面与雨落管'%no)
        for s in (-1,1):
            bay(no,s)
        slab(0,10.767,.073,25.87,13.414,.092,'草坪')
        slab(0,5.091,.13,26.27,2.204,.142,'院铺')
        flush('教%d · 连通巷道'%no)

def longwall(x,y,w,a,no,n=10,kind='centre'):
    pos,B=frames(x,y,a)
    trim(x,y,w,a,1)
    pitch=w/n
    restored=(no==2);m='赤砖' if restored else '北墙砖'
    for i in range(n):
        t=(i+.5-n*.5)*pitch
        main=kind=='centre' and (abs(t)<9.45 if restored else i in (0,n-1))
        if not main:
            sash(*pos(t,.106),3.192,pitch*.755,2.086,a,large=True)
            if no==1:
                for j in range(14):B(t+(j/13-.5)*pitch*.756,.335,3.187,.019,.018,2.13,'烟')
                B(t,.346,3.163,pitch*.788,.031,.021,'铅灰')
                if R.random()<.44:put(units['pipe'],(*pos(t,.462),1.544),a)
        B(t,.049,10.983,pitch+.002,.147,11.477,'粉砂岩')
        for j in range(3):
            z=6.918+j*3.687
            sash(*pos(t,.157),z,pitch*.803,2.156,a,'老窗' if restored else '铝窗',True)
            B(t,.204,z+1.12,pitch*.845,.229,.114,'灰白')
            if j<2:
                bevel_panel(pos,a,t,z+1.856,pitch*.792,1.239)
                if no==1 and R.random()<.69:put(units['pipe'],(*pos(t+pitch*.217,.601),z+1.643),a)
        if i%2==0:
            B(t-pitch*.5,.188,10.964,.783,.338,11.41,m)
            for k in (-1,1):B(t-pitch*.5+k*.418,.229,10.963,.092,.33,11.248,'粉砂岩')
        elif kind=='end' and i==n-1:
            B(t+.5*pitch-.095,.196,10.964,.874,.325,11.33,m)
    for i in range(0,n+1,4):
        xx,yy=pos(-w*.5+i*pitch+.188,.490)
        pole(xx,yy,.432,17.438,.079,'铅灰',8)
        for j in range(4):
            z=2.11+j*3.69
            pole(xx,yy,z,.099,.099,'铅灰',9)
            B(-w*.5+i*pitch+.188,.198,z+.046,.081,.603,.056,'铅灰')
    if kind=='end' and w>17:enamel(no,*pos(w*.5-1.79,.365),4.807,a)

def legacy(no,j,x,y):
    collection('02 · 教学与科研/教一与教二')
    seed(j)
    with place('教一楼 · 土地科学' if no==1 else '教二楼 · 地球科学与资源',x,y,way=j) as ob:
        ob['依据']='校建设处 747564、新闻网 43283、全景 049–055、099–102。教一保留窗机与网罩。'
        if no==2:ob['建筑面积资料（平方米）']=7541
        m='赤砖' if no==2 else '北墙砖'
        length,depth,wing,end=(68.92,17.95,14.18,23.21) if no==2 else (67.92,18.32,12.59,24.25)
        half=length*.5;cx=half+wing*.5
        d=depth*.5;e=end*.5
        shift=0 if no==2 else .96
        base(0,0,0,length+.04,depth,17.69,m)
        for s in (-1,1):base(cx*s,shift,0,wing+.012,end,17.68,m)
        flush(f'教{no}楼 · 四层工字楼')
        for s in [-1,1]:
            longwall(0,s*(d+.034),length,0 if s<0 else pi,no,16,'centre' if s<0 else 'back')
            longwall(s*(half+wing+.029),shift,end,pi/2*s,no,6,'end')
            for k in [-1,1]:
                yy=e*k+shift
                longwall(cx*s,yy+k*.018,wing,0 if k<0 else pi,no,4,'end')
                trim(s*half,(yy+d*k)*.5,abs(yy-d*k),-s*pi/2,1)
            roof(s*cx,shift,17.764,wing,end,0)
            flush(f'教{no} · '+('东翼与南北窗带 A' if s>0 else '西翼与南北窗带 B'))
        roof(0,0,17.78,length,depth,0)
        flush(f'教{no} · 中轴屋面')
        if no==2:
            canopy(no,0,-d-.26,0,18.623,False)
            for s in (-1,1):
                slab(s*24.6,-d-1.63,.112,16.186,2.336,.128,'短草')
            slab(0,-d-5.382,.117,20.132,10.928,.136,'院铺')
        else:
            for s in [-1,1]:
                t=s*31.831
                leaf(t,-d-.055,.761,0,2.116,4)
                slab(t,-d-4.847,.127,4.576,9.438,.14,'院铺')
                box(s*29.611,-d-.257,2.847,1.209,.281,.667,'深铝')
                plate('土地科学技术学院' if s<0 else '水资源与环境学院',s*29.611,-d-.411,2.847,1.227)
            flush('教一 · 东西门')
def build():
    init()
    for i,j,x in [(3,232,353.33),(4,412,216.94)]:historic(i,j,x)
    legacy(2,233,286.54,41.75)
    legacy(1,231,288.65,139.09)
