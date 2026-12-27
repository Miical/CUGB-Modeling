"""学十九楼 · 求真路围庭、中北路架空层和成府路北立面。

P043、P044 与 H0294 可数中段的低楼层，R302_001 的外轮廓也明显低于两翼。
按一层门厅、三层橘墙和六层深封窗重建中段，两翼为九层深封窗。东西两翼
的端部素墙和楼梯间位置据 P030、P031、P041 至 P045 及 R252_018 调整。
"""
from dormkit import *
import lots

C=74.572
FRONT=152.315
BACK=168.342
INNER=18.181
OUTER=40.046
SOUTH=131.172
NORTH=176.889
G=5.328
L=3.517
U=3.168
FIFTH=G+3*L
WALL='十九真石漆'
DARK='十九基墙'
STEEL='银灰'
def height(n):return FIFTH+n*U

def gridwall(x,y,a,w,n,levels=9,joints=True):
    """Pairs of rooms, single drain between each group, external AC on floors 2 and 4."""
    p,B=frames(x,y,a)
    pitch=w/n
    h=height(levels)
    B(0,.052,G+L*1.5,w+.056,.148,3*L+.077,WALL)
    B(0,.079,FIFTH-.061,w+.112,.236,.134,'橘墙线脚')
    for i in range(n):
        bay=(i+.5-n*.5)*pitch
        # Leave a solid jamb at the sign on the northwest corner.
        t=bay
        if n==14:
            offset=(1.357,.443,.175,.047)
            idx=i if a<0 else n-1-i
            if idx<len(offset):t+=(-1 if a>0 else 1)*offset[idx]
        for j in range(3):
            z=G+(j+.546)*L
            g=choice(['玻4','玻4','玻5','烟灰玻璃','玻1','玻6','亮0'])
            window(*p(t,.129),z,1.935,2.078,a,'band','白铝',g,detail=2)
            B(t,.267,z-.619,1.857,.082,.066,'白铝')
            B(t+.496,.25,z,.059,.068,2.031,'白铝')
            if j==2 or (not j and joints and R.random()<.87):
                X,Y=p(t,.387)
                B(t,.149,z-1.596,.669,.144,.177,STEEL)
                put(units['small'],(X,Y,z-1.185),a)
                # Under the tray the narrow pipe slopes into the shared riser.
                s=-1 if i%2==0 else 1
                q=t+.459*s
                path([(*p(q,.357),z-1.122),(*p(q+.129*s,.27),z-1.177),
                      (*p(bay+.5*s*pitch-.214*s,.267),z-1.398),
                      (*p(bay+.5*s*pitch-.162*s,.312),z-1.637)],.023,'灰白',5)
        t=bay
        t1=t+(.157 if not i%2 else -.157)
        for j in range(levels):
            put(choice(rooms[19]),(*p(t1,.109),FIFTH+j*U),a,((pitch-.314)/3.463,.945,1.012))
            B(t1,1.272,FIFTH+j*U+1.087,pitch-.343,.317,.089,'铅灰')
            B(t1,1.236,FIFTH+j*U+2.816,pitch-.355,.216,.068,'深铝')
        if i%2==0:
            B(t+.5*pitch,.833,(h+FIFTH+.825)/2,.302,1.749,h-FIFTH+1.074,'封窗板')
            B(t+.5*pitch,1.704,(h+FIFTH+.868)/2,.324,.074,h-FIFTH+1.044,'铅灰')
    for i in range(n//2+1):
        t=w*(2*i/n-.5)
        B(t,.108,(G+h+.48)/2,.512,.331,h-G+.604,WALL)
        B(t,.638,(FIFTH+h+.541)/2,.499,1.384,h-FIFTH+.632,'橘墙线脚')
        for s in (-1,1):
            if (not i and s<0) or (i==n//2 and s>0):continue
            tt=t+.169*s
            pole(*p(tt,.312),G-.151,h-G+.619,.039,'白铝',7)
            for j in range(4):
                B(tt,.318,G+j*3.522,.094,.087,.026,STEEL)
            for j in range(levels):
                B(t,.611,FIFTH+j*U+.188,.571,.624,.077,'银灰')
    B(0,.183,h+.228,w+.039,.525,.587,WALL)
    B(0,.241,h+.576,w+.123,.549,.114,'檐口')
    flush('学十九 · %d 跨，%d 层封窗'%(n,levels))

def casement(x,y,w,h=2.439,z=2.958,a=0):
    p,B=frames(x,y,a)
    window(x,y,z,w,h,a,'band','白铝','玻1',detail=1,embed=.131)
    B(0,.137,z-.272*h,w-.022,.063,.083,'白铝')
    for s in (-1,1):B(w*.412*s,.144,z,.077,.041,h-.038,'白铝')

def lobby():
    # P043f: central triple door and steps with dark inlays. Glass canopies
    # at three depths run out to the recessed corners and turn along both sides.
    W=30.265
    p,B=frames(C,FRONT,0)
    B(0,.101,2.709,W+.078,.417,5.431,DARK)
    for s in (-1,1):
        for t,w,d in [(4.494,1.882,.327),(6.965,2.862,.686),(11.752,4.251,.361)]:
            casement(*p(t*s,d),w)
        B(6.96*s,.351,1.192,2.974,.704,1.166,DARK)
        B(6.96*s,.377,4.72,3.051,.676,.957,DARK)
        for k in (-1,1):
            x=6.96*s+k*1.485
            B(x,.507,2.952,.069,.417,2.437,'玻1')
            for z in (1.75,2.327,3.437,4.129):
                B(x,.522,z,.097,.526,.059,'白铝')
        B(3.092*s,.39,3.168,.941,.708,3.996,DARK)
        B(3.092*s,.793,3.734,.223,.117,.831,'冷灯')
        B(3.092*s,.763,2.763,.919,.084,.589,'铝边')
        B(3.094*s,.821,2.771,.456,.037,.187,'灰蓝')
        B(3.09*s,.854,3.733,.026,.053,.832,'深铝')
        B(4.481*s,.326,1.658,1.848,.123,.671,'玻0')
        practical('学十九 · 门廊下',(*p(4.271*s,2.114),4.844),161)
    rise=platform(*p(0,.313),0,15.765,9,2.041,True,.125,.151,.327)
    door(*p(0,.341),rise,4.969,3.218,0,6,'拉丝钢')
    for j in range(3):
        t=(j-1)*1.657
        B(t,.579,3.721,.376,.137,.064,'铝窗')
        B(t,.657,3.721,.444,.042,.304,'地大蓝')
        text(('出口','出口','入口')[j],*p(t,.682),3.721,.343,.131,'白字',depth=.004)
    for i in range(9):
        z=rise-i*.151
        d=2.354+(i+1)*.327
        B(0,d+.018,z-.024,15.727,.048,.037,'檐口')
        B(0,d-.063,z+.009,15.726,.051,.011,'深石')
    for i in range(9):
        B((i-4)*1.97,2.563,5.103,.118,4.821,.094,'白铝')
    for d in [.783,2.11,3.411,4.716]:
        B(0,d,5.161,15.726,.129,.072,'银灰')
    for s in (-1,1):
        B(11.932*s,2.55,5.071,8.017,.114,.144,'白铝')
        # Low railing and a dark light well beside the staircase.
        B(s*12.88,2.566,.163,9.824,4.361,.136,'深石')
        B(s*12.897,4.714,.216,9.824,.217,.394,DARK)
        rail(*p(s*7.951,4.705),*p(s*17.861,4.705),.399,1.024,1.469,'拉丝钢',7)
        for i in range(1,17):
            t=.058*i
            B(s*7.689,2.363+t*2.937,1.965-t*1.271,.021,.021,.838,'拉丝钢')
        for i in range(9):
            B(s*3.863,2.354+(i+.485)*.327,rise-i*.151+.019,.316,.315,.014,'铅灰')
        for z in [2.6,3.94]:
            B(s*4.486,.452,z,1.903,.144,.046,'铝边')
        B(16.503*s,.106,2.729,2.728,.292,5.269,WALL)
        grille(*p(16.496*s,.264),3.533,2.128,1.359,16,'深铝')
        if s==-1:
            for k in range(3):
                put(units['small'],(*p(-15.583-k*.907,.463),2.225),0,(.993,1.166,1.982))
            B(s*16.475,.503,1.549,2.965,.68,.129,'拉丝钢')
        visor(*p(11.893*s,.392),5.122,8.019,2.145,0,7,False)
        visor(*p(17.019*s,.403),5.332,2.217,3.341,0,3,False)
        visor(C+s*INNER,148.521,5.029,4.85,1.497,-s*pi/2,4,False)
        for t in (10.996,14.682):
            rod((*p(s*t,2.367),5.128),(*p(s*(t-.28),.154),6.241),.028,'银灰')
    visor(*p(0,.301),5.249,15.762,4.646,0,8,False)
    for s in (-1,1):
        for t in (1.991,5.915):
            rod((*p(s*t,4.397),5.301),(*p(s*3.089,.314),6.966),.033,'拉丝钢')
        B(3.089*s,.341,6.947,.205,.25,.248,'铝窗')
    fabric(C-9.958,FRONT-4.712,1.447,2.014,.739,'灰蓝')
    flush('学十九 · 南门三扇、转折雨棚与步级')

def stairs(s):
    # Ventilated stair return framing the centre, visible on P043f and P044r.
    w=INNER-15.135
    x=C+s*(15.135+w/2)
    h=48.139
    base(x,FRONT+3.821,5.246,w,4.354,h-5.264,WALL)
    for i in (-1,1):
        base(x+i*(w-.293)*.5,FRONT+1.122,5.137,.325,2.211,h-5.171,WALL)
    for j in range(13):
        z=G+min(j,3)*L+max(0,j-3)*U
        slab(x,FRONT+1.034,z+.218,w+.017,2.263,.344,WALL)
        window(x,FRONT+1.623,z+1.511,1.465,1.847,0,'band','铝边','玻1')
        bx=x+.571*s
        box(bx,FRONT+.947,z+1.427,.104,1.934,.152,'灰白')
        box(bx,FRONT+.033,z+.816,.112,.123,1.224,'铅灰')
        for i in (0,1):
            rod((x-w*.412,FRONT+.128,z+.343+i*.622),(x+w*.412,FRONT+.128,z+.343+i*.622),.025,'铅灰')
        if j%3==1:
            slab(x-.421*s,FRONT+1.166,z+.455,.947,.405,.247,'女儿墙')
            put(units['small'],(x-.421*s,FRONT+1.188,z+.793))
    slab(x,FRONT+2.973,h,w+.179,6.119,.196,WALL)
    slab(x,FRONT+2.973,h+.052,w+.068,6.037,.074,'防水')
    flush('学十九 · 转角敞廊')

def covered(s):
    # P041 through P045. Through the two high slots one can see daylight,
    # so the wing is supported at grade on three rows of columns.
    x=C+s*.5*(INNER+OUTER)
    w=OUTER-INNER
    X=C+s*INNER
    y0=135.144;y1=146.497
    base(x,(133.524+y0)/2,.008,w,y0-133.524,G+.059,WALL)
    for i in (0,1,2):
        y=mix(y0,y1,i/2)
        box(x,y,G-.122,w+.016,.792,.687,WALL)
        for t in (-w*.5+.48,-3.66,3.66,w*.5-.48):
            box(x+t,y,G*.5,.92,.877,G,WALL)
    slab(x,(y0+y1)*.5,G+.078,w-.126,y1-y0,.226,'灰白')
    for i in range(4):
        for j in range(2):
            X0=x+(i-1.5)*5.26
            y=mix(y0,y1,.25+.5*j)
            pole(X0,y,G-.221,.079,.151,'白铝',10)
            pole(X0,y,G-.263,.051,.118,'冷灯',10)
    z=.131
    base(x,145.312,z,w-.882,1.453,.291,DARK)
    rail(x-.47*w,144.568,x+.47*w,144.568,.418,1.008,2.02,'拉丝钢',8)
    for q in (-1,1):
        rail(x+q*w*.47,144.568,x+q*w*.47,y1,.418,1.008,1.421,'拉丝钢',5)
    for t in [-2.215,2.229]:
        box(x+t,144.882,.854,1.394,.291,.925,'铝边')
        box(x+t,144.887,1.383,1.556,.309,.137,'铅灰')
    for t in np.linspace(-1,1,6):
        box(x+t*6.816,135.877,.68,.497,.274,1.108,'拉丝钢')
        box(x+t*6.816,135.872,1.278,.512,.277,.118,'深蓝')
    # Inner slip window and white service pipe; the western duct meets services.gallery.
    Xn=C+s*19.745
    if s>0:
        curtain(Xn-.118,132.879,.281,1.144,43.591,1,23,-pi/2,.017)
    z=G-.221
    path([(X-.139*s,134.981,.251),(X-.139*s,134.981,z-.159),(X-.139*s,135.116,z),
          (X-.139*s,146.136,z),(X-.139*s,146.174,z+.141)],.056,'灰白')
    for y in (148.31,151.087):
        casement(X-s*.123,y,1.779,2.476,2.884,-s*pi/2)
    flush('学十九 · 双跨架空层与设备挡板')

def rear(s):
    # P030l. A narrow corner window turns towards a reflective stair screen.
    X=C+s*OUTER
    p,B=frames(X,NORTH,pi)
    h=height(9)
    width=7.957
    t=9.018*s
    B(t,.462,2.693,width+.573,.994,5.414,DARK)
    casement(*p(t,1.016),width-.756,3.022,2.995,pi)
    B(t,.627,(G+h)/2,width,1.391,h-G,'封窗板')
    for k in (-1,1):
        B(t+k*.5*width,1.367,(G+h)*.5,.361,.41,h-G+.427,'封窗板')
        curtain(*p(t+k*width*.5,.584),G,1.224,h-G,1,24,-k*pi/2,.02)
    for j in range(12):
        z=G+min(j,3)*L+max(0,j-3)*U
        a=L if j<3 else U
        for i in range(8):
            tx=t+(i-3.5)*.937
            B(tx,1.378,z+a*.511,.906,.096,a-.082,
              '梯间镜窗' if (i+j)%5 else '蓝玻')
            B(tx,1.448,z+a*.621,.943,.053,.055,STEEL)
            if i in [1,5] and j%3!=2:
                B(tx+.198,1.451,z+a*.316,.104,.074,a*.424,'铁艺')
        B(t,.831,z+.08,width+.499,1.82,.156,'深铝')
    B(t,.834,h+.282,width+.519,1.829,.479,'铅灰')
    # The northwest bay is wrapped in glazing at the outermost edge.
    B(.403*s,.457,(h+FIFTH)/2,3.441,1.082,h-FIFTH+.023,'封窗板')
    for j in range(9):
        z=FIFTH+j*U
        window(*p(.412*s,1.027),z+1.898,3.176,1.669,pi,'band','铝窗','玻6',detail=2)
        B(.402*s,1.029,z+.531,3.275,.219,.565,'铅灰')
        B(.402*s,1.037,z+2.984,3.286,.196,.397,'铅灰')
        B(.401*s,1.093,z+2.388,3.149,.071,.069,STEEL)
    for i in range(3):
        t0=(14.566+2.825*i)*s
        for j in range(3):
            z=G+(j+.53)*L
            window(*p(t0,.067),z,1.921,2.064,pi,'band','铝边',embed=.072)
            if j==2:
                B(t0,.077,z-1.578,.704,.176,.165,STEEL)
                put(units['small'],(*p(t0,.327),z-1.223),pi)
        if i==1:
            louvred_vent(*p(t0,.106),2.692,2.235,2.346,17,'灰白',pi,.118)
        else:window(*p(t0,.092),2.661,1.907,2.413,pi,'band','白铝',embed=.093)
        for j in range(9):
            put(choice(rooms[19]),(*p(t0,.194),FIFTH+j*U),pi,(.791,1,1.011))
        B(t0-1.422*s,.694,(h+FIFTH)/2,.247,1.544,h-FIFTH+.917,'封窗板')
    # Ends facing the small north service yard.
    X=C+s*INNER
    for j in range(13):
        z=2.845 if j==0 else G+min(j-1,3)*L+max(0,j-4)*U+1.721
        for k in (-1,1):
            window(X-s*.085,172.698+1.761*k,z,1.718,1.819,-s*pi/2,'band','铝窗',embed=.089)
    flush('学十九 · 北侧梯间幕墙与转角飘窗')

def carpark():
    # P031r. Twin openings for the car park under the western wing.
    # Keep the detailed threshold and a dark, level return inside the block.
    x=C-OUTER
    y=171.561
    p,B=frames(x,y,-pi/2)
    B(0,.131,.071,10.291,18.643,.11,'旧道')
    for t in [-4.722,4.722]:
        B(t,4.393,.125,.081,8.661,.009,'石板')
        B(t,5.925,.125,.148,1.657,.011,'白线')
    B(0,3.232,.124,.134,6.436,.013,'暗黄')
    B(0,-10.48,2.671,10.478,.978,5.357,'死黑')
    for t in (-4.466,0,4.466):
        B(t,-4.886,2.66,.904 if t else .72,10.01,5.353,WALL)
        B(t,-3.219,4.984,.969,6.733,.477,'井道')
        if t:
            B(t,-1.753,.443,.818,3.849,.653,'裸砼')
    B(0,-5.033,G-.151,9.426,10.437,.386,'灰白')
    for i in range(5):B(0,-1.316-i*1.923,G-.379,8.443,.348,.342,'灰影')
    for t,status in [(-2.225,'车辆出口'),(2.225,'入口')]:
        B(t,-.117,3.531,3.553,.091,.531,'地大蓝')
        B(t,-.115,3.941,3.681,.128,.071,'拉丝钢')
        for k in (-1,1):B(t+k*1.412,-.106,4.342,.034,.054,1.249,'拉丝钢')
        if t<0:
            text(status,*p(t-.836,-.063),3.578,1.276,.238,'白字',-pi/2,.009)
            text('禁止驶入',*p(t+.839,-.063),3.578,1.241,.238,'白字',-pi/2,.009)
            pt=(*p(t,-.081),3.576)
            rod(pt,(*p(t,-.009),3.576),.169,'红漆',16)
            B(t,.005,3.577,.264,.041,.053,'白字')
            text('CAR PARK',*p(t-.836,-.066),3.353,1.236,.091,'白字',-pi/2,.006)
        else:
            text(status,*p(t+.067,-.063),3.578,.813,.248,'白字',-pi/2,.009)
            text('ENTRANCE',*p(t+.039,-.066),3.347,1.625,.095,'白字',-pi/2,.006)
            for sign in (-1,1):
                tt=t+1.177*sign
                rod((*p(tt,-.081),3.551),(*p(tt,-.022),3.551),.233,'红漆',20)
                rod((*p(tt,-.026),3.551),(*p(tt,-.008),3.551),.193,'白字',20)
            text('5',*p(t-1.177,-.002),3.551,.161,.261,'深蓝',-pi/2,.005)
            B(t+1.177,.002,3.552,.241,.022,.031,'深蓝')
        for i in range(13):
            B(t-1.649+i*.259,-1.949,1.167,.261,.086,.103,'白铝' if i%2 else '青')
        B(t+1.355,-1.939,.731,.352,.379,1.24,'拉丝钢')
        B(t+1.355,-1.939,1.441,.36,.386,.215,'天蓝漆')
        B(t,-.836,.146,3.811,.173,.043,'铅灰')
        for i in range(21):B(t-1.881+i*.19,-.84,.168,.127,.106,.009,'玄')
    B(0,.159,G-.245,9.813,.184,.583,WALL)
    plaque(19,*p(-4.158,.154),7.026,-pi/2)
    # P031r ground-level equipment and curved roof over the basement stair.
    p,B=frames(x,156.89,-pi/2)
    B(0,.041,2.684,19.965,.346,5.392,DARK)
    for t in [-4.632,2.423]:
        casement(*p(t,.263),5.897,2.838,3.192,-pi/2)
    louvred_vent(*p(-8.408,.257),.947,1.934,1.169,13,'铅灰',-pi/2,.059)
    for t in [-8.974,-7.883]:
        put(units['small'],(*p(t,.536),1.896),-pi/2)
        B(t,.537,1.543,.961,.729,.111,'铝窗')
    for t in [-7.013,-5.061,-3.516]:
        B(t,.621,.142,1.036,.838,.088,'裸砼')
        put(units['small'],(*p(t,.694),.521),-pi/2)
    B(-5.549,.664,.783,1.68,.664,1.211,'灰白')
    rail(*p(-8.427,1.453),*p(-2.827,1.453),.127,.951,1.847,'拉丝钢',7)
    B(4.208,1.768,.317,10.347,2.983,.405,DARK)
    B(4.208,1.733,.542,10.349,3.162,.099,'石板')
    rail(*p(-.836,3.236),*p(9.393,3.236),.584,.989,1.628,'拉丝钢',8)
    rail(*p(-.836,.433),*p(-.836,3.236),.584,.989,1.223,'拉丝钢',7)
    # Elliptical section, narrow ribs visible from the avenue.
    def pt(t,k):return (*p(t,.839+2.113*sin(k*pi/16)),1.533+.742*cos(k*pi/16))
    for j in range(8):
        t=.347+j*1.13
        for i in range(8):
            rod(pt(t,i),pt(t,i+1),.031,'拉丝钢',6)
            if j<7:quad(pt(t,i),pt(t,i+1),pt(t+1.13,i+1),pt(t+1.13,i),'雨棚玻璃')
        B(t,2.953,1.064,.067,.067,.983,STEEL)
        B(t,.839,1.413,.073,.073,1.827,STEEL)
    for t in (1,3,5,7):rod(pt(.347,t),pt(8.257,t),.022,'拉丝钢',6)
    flush('学十九 · 中北路地库入口、设备井和弧面顶')

def wing(s):
    w=OUTER-INNER
    x=C+s*(OUTER+INNER)/2
    X=C+s*OUTER;Xi=C+s*INNER
    A=s*pi/2
    h=height(9)
    Y=133.523
    # Recess the first metres of the inner corner for the chimney duct.
    base(x,(Y+NORTH)/2,G-.194,w,NORTH-Y,h-G+.194,WALL)
    span=OUTER-19.759
    base(X-s*span*.5,(SOUTH+Y)*.5,.021,span,Y-SOUTH+.028,h-.021,WALL)
    y=166.695 if s<0 else NORTH
    base(x,(146.493+y)*.5,.034,w,y-146.493,G+.071,WALL)
    if s<0:
        base(x+5.187,(166.695+NORTH)*.5,.026,w-10.374,NORTH-166.695,G+.116,WALL)
        base(X+5.239,NORTH-.212,.023,10.454,.423,G+.061,WALL)
    covered(s)
    gridwall(X,155.41,A,42.801,14)
    gridwall(Xi,143.463,-A,17.731,6)
    if s<0:carpark()
    else:
        for j in range(7):
            y=148.801+4.246*j
            casement(X+.099,y,2.271,2.695,2.889,A)
            if j%2:
                louvred_vent(X+.149,y,1.123,1.459,.652,8,'铝窗',A,.162)
    rear(s)
    # South end: a single line of windows; upper opening shaded by a ledge.
    Xn=X-11.996*s
    for j in range(13):
        z=G+min(j-1,3)*L+max(0,j-4)*U if j else .031
        z1=z+(2.684 if not j else 1.656)
        window(Xn,SOUTH-.03,z1,1.843,1.376,0,'band','铝边',detail=1)
        box(X-s*span*.5,SOUTH-.017,z1-.723,span-.109,.032,.022,'井道')
        if j==11:box(Xn,SOUTH-.729,z1+1.176,2.272,1.662,.194,'橘墙线脚')
    plaque(19,X-s*18.872,SOUTH-.029,6.926,0)
    plaque(19,X+s*.029,131.992,6.953,A)
    curtain(X+s*.137,133.441,G-.026,1.142,h-G-.112,1,23,A,.031)
    # The end walls project slightly above the balcony roof (R302_001).
    base(X-s*span*.5,(Y+SOUTH)*.5,h-.147,span+.033,Y-SOUTH+.029,1.012,WALL)
    slab(X-s*span*.5,(Y+SOUTH)*.5,h+.905,span+.09,Y-SOUTH+.031,.067,'檐口')
    roof(x,(Y+NORTH)/2,h+.074,w-.082,NORTH-Y-.097,0)
    for sign in (-1,1):
        box(x,(Y+NORTH)*.5+(NORTH-Y-.142)*.5*sign,h+.322,w-.221,.215,.613,WALL)
        box(x+sign*(w-.181)*.5,(Y+NORTH)*.5,h+.324,.219,NORTH-Y-.208,.624,WALL)
    for j in range(3):
        slab(x,158.139+j*2.396,h+.157,1.681,1.836,.161,'女儿墙')
        put(units['hvac1'],(x,158.139+j*2.396,h+.153),A)
    base(x-7.447*s,150.862,h+.041,5.534,8.361,3.651,WALL)
    slab(x-7.447*s,150.862,48.144,5.713,8.526,.171,'檐口')
    grille(x-7.447*s,146.673,46.379,2.115,1.19,14,'铅灰')
    flush('学十九 · 南山墙与屋顶')

def lantern(x,y):
    # White pole supporting two concentric crowns of teal lanterns in P043.
    pole(x,y,.114,.162,.214,'铅灰',12,.151)
    pole(x,y,.228,1.423,.119,'白铝',12,.101)
    pole(x,y,1.614,3.914,.071,'白铝',12,.051)
    pole(x,y,3.912,1.483,.094,'绿松',12,.071)
    for tier,(n,z,r) in enumerate([(4,4.699,.513),(6,5.199,.943)]):
        loop(x,y,z,r,.022,'绿松',n=30)
        for j in range(n):
            a=tau*j/n+.384*tier
            X,Y=circ(x,y,r,a)
            path([(x,y,3.918+.189*tier),(*circ(x,y,r*.497,a),z-.277),(X,Y,z)],.036,'绿松',6)
            pole(X,Y,z-.59,.61,.122,'冷灯',10,.097)
            for k in range(8):
                pole(X,Y,z-.581+k*.077,.03,.153-.004*k,'绿松',11)
            for offa in (0,pi):
                T=circ(X,Y,.12,a+offa)
                pole(*T,z-.591,.603,.018,'绿松',6)
            rod((X,Y,z-.611),(X,Y,z),.013,'绿松',5)
    blob(x,y,5.422,.246,.246,.226,'廊前灯芯',16,8)
    for i in range(4):
        a=i*pi/2
        rod((*circ(x,y,.176,a),5.306),(*circ(x,y,.129,a),5.606),.015,'绿松',5)
    pole(x,y,5.612,.069,.161,'绿松',12,.068)
    practical('学十九 · 庭灯',(x,y,5.773),112)

def plaza():
    slab(C,140.098,.124,80.434,24.671,.144,'防滑砖')
    slab(C,127.459,.121,80.988,7.192,.139,'通砖')
    slab(30.25,150.451,.123,10.886,53.512,.183,'通砖')
    slab(117.972,150.747,.119,9.143,53.233,.148,'通砖')
    slab(74.778,173.366,.123,38.284,9.481,.176,'旧道')
    for x in [C-18.336,C-10.181,C,C+10.181,C+18.336]:
        box(x,138.697,.129,.241,20.497,.017,'灰蓝')
    for y in [128.481,134.932,141.983]:box(C,y,.132,37.117,.233,.018,'灰蓝')
    for s in [-1,1]:
        lantern(C+s*10.083,141.423)
        box(C+.762*s,138.405,.132,.286,2.127,.013,'白线')
        box(C+3.725*s,138.457,.132,.227,2.072,.013,'白线')
    for x,y,r in [(75.895,134.186,.338),(82.213,142.631,.311),(94.103,133.931,.353),
                  (58.783,133.921,.332),(30.12,165.483,.327),(29.441,158.392,.374)]:
        pole(x,y,.116,.025,r,'铅灰',24)
        pole(x,y,.141,.011,r*.921,'灰影',24)
        for ratio in (.251,.751):
            arc(x,y,.15,r*ratio,.007,'铅灰',n=21)
    for x in (63.141,84.728):
        box(x,128.221,.136,1.225,.526,.026,'玄')
        for i in range(11):
            box(x+(i-5)*.114,128.221,.149,.044,.529,.031,'铅灰')
    for s in (-1,1):
        box(C+s*28.071,128.209,.128,22.876,.125,.019,'暗黄')
        box(C+s*27.482,SOUTH-.372,.178,12.619,.774,.149,'石板')
    for y in (130.151,164.173):
        for x in [27.894,29.974,32.07]:
            pole(x,y,.086,.705,.117,'铁艺')
            for k in [0,1]:pole(x,y,.313+.241*k,.113,.121,'金黄')
    for y in [135.117,143.622,151.211,159.689]:
        slab(28.085,y,.143,1.627,1.621,.087,'种植土')
        for s in (-1,1):
            box(28.085+s*.805,y,.139,.101,1.724,.077,'石板')
            box(28.085,y+s*.805,.139,1.497,.106,.077,'石板')
    lots.cycles(30.412,134.57,7,pi/2,z=.127)
    lots.cycles(116.677,157.169,28,pi/2,z=.122)
    lots.cycles(49.442,126.514,13,pi,z=.129)
    lots.parking(75.334,172.462,11,pi,z=.125,p=.689)
    flush('学十九 · 庭灯与井盖、双色铺地')
    collection('06 · 植物/学十九 · 中北路侧')
    for y in [135.117,143.622,151.211,159.689]:
        tree('国槐',28.085,y,u(11.525,13.689),.957,.134)

def build():
    factory();seed('学十九')
    # A fine sprayed finish on the refurbished wall. Avoid a mottled
    # limestone appearance in close shots from the court.
    for m in (WALL,'橘墙线脚'):
        for node in mats[m].node_tree.nodes:
            if node.type=='TEX_NOISE':node.inputs['Scale'].default_value=13.127
            if node.type=='BUMP':node.inputs['Distance'].default_value=.004
    grid(DARK,'40474c','42464b','282e35',.875,1.342,.012,.317,vertical=True)
    mat('梯间镜窗','85a4b2',.131,.638)
    mat('廊前灯芯','eee3b1',.351,.03,.367)
    collection('07 · 学生公寓/学十九楼')
    with place('学十九楼 · 双翼十三层与中楼',way=295) as ob:
        ob['校准']='建设处 2020 年安全整治后真石漆。P043／044 可见底层、三层橘色墙和六（两翼九）层封窗。P030、031、041 对照两道地库口、北端梯间和南面架空层。'
        for s in (-1,1):wing(s)
        h=height(6)
        w=30.279
        base(C,(FRONT+BACK)*.5,.025,w,BACK-FRONT,h-.026,WALL)
        for s in (-1,1):
            x=C+s*.5*(INNER+w/2)
            span=INNER-w/2
            base(x,(FRONT+BACK)*.5,.012,span+.011,BACK-FRONT,G+.021,WALL)
            base(x,(FRONT+5.971+BACK)*.5,G,span+.015,BACK-FRONT-5.971,h-G,WALL)
            stairs(s)
        lobby()
        gridwall(C,FRONT,0,30.163,10,6,False)
        gridwall(C,BACK,pi,35.995,12,6)
        for j in range(7):
            t=j-3
            x=C+t*4.661
            if abs(t)>1:casement(x,BACK+.113,2.826,2.619,2.776,pi)
            else:louvred_vent(x,BACK+.122,2.761,3.561,3.337,19,'深铝',pi,.134)
        roof(C,(FRONT+BACK)*.5,h+.054,30.207,BACK-FRONT-.091,0)
        for s in [-1,1]:
            x=C+s*((w/2+INNER)/2)
            roof(x,(BACK+FRONT+6.119)*.5,h+.057,INNER-w/2,BACK-FRONT-6.172,0)
            base(x,(BACK+FRONT+6.093)*.5,h-.107,INNER-w/2,BACK-FRONT-5.996,.181,'屋面')
        for j in range(5):
            slab(C+(j-2)*4.442,161.246,h+.148,1.847,1.638,.163,'女儿墙')
            put(units['hvac1'],(C+(j-2)*4.442,161.246,h+.142))
        flush('学十九 · 中楼屋面及北墙')
    plaza()
