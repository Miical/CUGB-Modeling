"""田径场西看台。P115、117–120 与 R302_001、R630_006、R159_025、R596_006、R697_006。"""
from sport import *
from library import initialize
from school import frames

Y0=-149.422
EXT=75.83
# R630_006 at the half-way line, R302_001 from above. Seven full waves,
# a transition and three full waves on each side of the three small waves.
BAY=151.2/(2*(7+.652+3)+1.5)
ONE=[1]*7+[.652]+[1]*3
PITCH=ONE+[.5]*3+ONE[::-1]
GRID=[Y0-75.6]
for span in PITCH:GRID.append(GRID[-1]+BAY*span)
WALL=47.211
EDGE=50.229
DECK=3.934
REAR=34.737
BUMP=30.614
ROW=.871
FIRST=48.349
HIGH=.393
BOT=4.207

def back(y):
    return BUMP if abs(y-Y0)<=25.266 else REAR

def station(y):
    # The central service block steps out towards the street (OSM #1035).
    return back(y)-2.822

def roofxyz(a,y,d=0):
    return V((31.548+a*19.713,y,12.624+3.366*a+1.172*4*a*(1-a)+d))

def tie(A,B,r=.046,m='棚钢',n=6):
    rod(A,B,r,m,n,caps=False)

def canopy():
    # The lower chords follow a flatter curve than the membrane. Terminate
    # every diagonal on a chord, knot, transverse tie or frame.
    n=16;k=8
    for i,(y0,y1) in enumerate(zip(GRID,GRID[1:])):
        w=y1-y0
        rise=.812*(w/BAY)**.51
        def Q(j,t,h=0):
            return roofxyz(j/n,y0+w*t/k,4*rise*(t/k)*(1-t/k)+h)
        pts=[Q(j,t,.046) for j in range(n+1) for t in range(k+1)]
        mesh(pts,[(p,p+k+1,p+k+2,p+1) for j in range(n) for t in range(k) for p in [j*(k+1)+t]],'展开膜',True)
        for j in range(n+1):
            r=.078 if j in (0,n) else .059 if j%4==0 else .038
            for t in range(k):tie(Q(j,t),Q(j,t+1),r)
            if j not in (0,4,9,14):continue
            # Secondary bowstring trusses visible between the main ribs.
            def arch(b):
                return Q(j,b,-.71 if j else -.903)
            for t in range(0,k,2):
                tie(arch(t),arch(t+2),.054)
                tie(arch(t),Q(j,t+1),.035)
                tie(Q(j,t+1),arch(t+2),.035)
        for t in ((2,4,6) if w>5 else (4,)):
            for j in range(n):tie(Q(j,t),Q(j+1,t),.038)
        if i in (1,4,6,8,10,14,16,18,20,23):
            P=Q(10,4,-.442)
            tie(Q(10,4),P,.038)
            pole(*P,.212,.186,'银灰',10,.091)
            pole(*(P-V((0,0,.013))),.029,.174,'冷灯')
            practical('看台棚灯',P-V((0,0,.121)),461,(.995,.815,.48),.53,(44,P.y,5.24),109,18)
        if i%5==4:flush('西看台 · 拱膜与横向张弦桁架 %02d'%(i//5+1))
    for i,y in enumerate(GRID):
        def L(j):
            a=j/n
            return roofxyz(a,y,-1.098+.889*a-1.124*4*a*(1-a))
        def U(j,s):
            a=j/n;t=(.387-.301*a)*s
            return roofxyz(a,y+t,.294*abs(t))
        for j in range(n):
            tie(L(j),L(j+1),.103,'棚钢',8)
            for s in (-1,1):
                tie(U(j,s),U(j+1,s),.064)
                tie(L(j+1-j%2),U(j+j%2,s),.053)
            if j%2==0:
                tie(U(j,-1),U(j,1),.041)
                tie(L(j),roofxyz(j/n,y),.047)
        for s in (-1,1):
            tie(L(n),U(n,s),.052)
            for j in (2,6,10,14):
                # Stay within the actual span at both edges of the canopy.
                k1=i+s
                if k1<0 or k1>=len(GRID):continue
                reach=(GRID[k1]-y)/8
                peak=.812*(abs(GRID[k1]-y)/BAY)**.51*7/16
                tie(L(j),roofxyz(j/n,y+reach,peak),.042)
        # At the ends a narrow straight eave returns past the first upright.
        if i in (0,len(GRID)-1):
            s=-1 if i==0 else 1
            def tip(j):return roofxyz(j/n,y+1.167*s,.105)
            for j in range(n):
                a,b=tip(j),tip(j+1)
                p=[roofxyz(j/n,y,.045),roofxyz((j+1)/n,y,.045),b,a]
                face(p if s==1 else p[::-1],'展开膜')
                tie(a,b,.073)
                tie(a,U(j,s),.044);tie(a,U(j+1,s),.045)
            tie(tip(n),U(n,s),.05)
        if i%5==4 or i==len(GRID)-1:
            flush('西看台 · 纵向鱼腹桁架 %02d'%(i//5+1))
    towers()

def towers():
    # P115b/l and P120b show pairs of posts set normal to the west wall,
    # a trussed horizontal girder, and X-bracing in selected end bays.
    for i,y in enumerate(GRID):
        if i in (12,13):continue
        x=station(y)
        for t in (x,x+1.297):
            base(t,y,.079,.558,.557,.253,'水泥')
            pole(t,y,.253,12.242,.138,'白钢顶',10)
            pole(t,y,.247,.115,.214,'铅灰',9)
        for j in range(9):
            z=.322+1.324*j
            p=x+(j%2)*1.297;q=x+(1-j%2)*1.297
            tie((p,y,z),(q,y,z+1.324),.063,'白钢顶')
        tie((x,y,12.421),(x+1.297,y,12.421),.101,'屋盖')
        # The projecting central block shortens the covered sidewalk.
        for t in (x,x+1.297):
            tie((t,y,12.412),roofxyz(0,y),.132,'屋盖',9)
            tie((t,y,10.432),roofxyz(0,y,-1.098),.139,'屋盖',8)
        for a in (.0625,.1875):
            h=-1.098+.889*a-1.124*4*a*(1-a)
            tie((x+1.297,y,9.13 if x<30 else 8.433),roofxyz(a,y,h),.122,'屋盖',9)
        if i==len(GRID)-1 or i==11:continue
        Y=GRID[i+1];X=station(Y)
        for h in (7.634,8.316):
            tie((x,y,h),(X,Y,h),.079,'屋盖',8)
            tie((x,y,h),(x+1.297,y,h),.076,'屋盖',7)
        for j in range(3):
            def pt(a,h):return mix(x,X,a),mix(y,Y,a),h
            tie(pt(j/3,7.634),pt((j+.5)/3,8.316),.051,'屋盖')
            tie(pt((j+.5)/3,8.316),pt((j+1)/3,7.634),.051,'屋盖')
        if i in (0,4,7,17,21,24):
            for z in (2.39,8.416):
                h=7.591 if z<4 else 12.136
                tie((x,y,z),(X,Y,h),.089,'白钢顶')
                tie((x,y,h),(X,Y,z),.089,'白钢顶')
        if i in (4,9,16,21):flush('西看台 · 西侧排架与交叉斜撑')
    flush('西看台 · 端架与承托')

def screened(x,y,z,w=1.486,h=1.359,a=pi/2,deep=True):
    """Grille with an angle-iron return. P117/118, and R159_025."""
    p,B=frames(x,y,a)
    window(x,y,z,w,h,a,'plain','深铝',choice(['玻4','玻2','玻0','玻5']))
    d=.332 if deep else .206
    u=w/2+.081;r=h/2+.087
    for s in (-1,1):
        B(s*u,d/2,z,.027,d+.029,2*r+.025,'烟')
        B(0,d,z+s*r,u*2,.032,.032,'烟')
        B(s*u,d,z,.027,.032,2*r+.023,'烟')
        if deep:
            for t in (-1,1):B(t*u,d/2,z+s*r,.037,d,.039,'烟')
    for j in range(-5,6):B(j*u/6,d,z,.018,.022,h+.172,'铅灰')
    for j in (-1,1):
        for s in (-1,1):tie((*p(0,d+.008),z+r*.64*s),(*p(u*.64*j,d+.008),z),.012,'铝窗',5)
        B(j*u*.677,d,z,.016,.022,2*r,'铅灰')
        B(j*u*.833,d+.009,z,.054,.031,.057,'铅灰')

def metal_door(x,y,z,w,h,a=pi/2,m='蓝灰'):
    p,B=frames(x,y,a)
    B(0,.046,z+h/2,w+.136,.11,h+.071,'深铝')
    for s in (-1,1):
        t=w*.251*s
        B(t,.098,z+h/2,w*.491,.071,h,m)
        for k in range(3):
            H=z+h*(.191+.312*k)
            B(t,.141,H,w*.393,.043,.262*h,'铅灰')
            B(t,.158,H,w*.326,.029,.225*h,m)
        B(s*.078,.174,z+1.098,.043,.116,.21,'亮钢')
    B(0,.088,z+h+.071,w+.21,.193,.092,'铅灰')

def banner(x,y,z,idx):
    pole(x,y,z,2.861,.029,'拉丝钢')
    pole(x,y,z+2.861,.106,.046,'门铜')
    n=8;v=[]
    for i in range(n+1):
        t=i/n
        for s in [0,1]:
            v.append((x+.133*sin(9*t+idx*.616)*t+t*.233,y-.966*t,z+2.774-.878*s-.24*t+.122*t*sin(idx+6*t+s*.7)))
    mesh(v,[(i,i+1,i+3,i+2) for i in range(0,n*2,2)],['天蓝漆','缎红','金黄','嫩叶','月季','金黄'][idx%6],True)

def press_box():
    # R697_006. Upper glass on a service core, then a paired speaker
    # on the separate mast immediately to the left of the booth.
    x=38.979;y=Y0;z=8.504
    base(x,y,3.812,3.487,3.041,4.82,'灰面')
    metal_door(40.697,y,7.328,1.433,1.191,pi/2,'烟')
    base(x,y,z,3.571,3.155,3.031,'体育播音窗')
    slab(x,y,11.69,3.769,3.344,.156,'白铝')
    for t in (-1.583,-.999,.999,1.583):
        box(40.77,y+t,10.026,.106,.082,3.136,'铝边')
    for k in (8.551,9.409,11.494):
        box(40.776,y,k,.113,3.236,.079,'铝边')
        for s in (-1,1):box(x,y+s*1.583,k,3.593,.086,.092,'铝边')
    for s in (-1,1):
        box(40.776,y+1.271*s,10.396,.11,.591,.076,'铝边')
        for dx in (-1.765,-.587,.587):
            box(x+dx,y+s*1.583,10.023,.08,.095,3.021,'铝边')
        box(40.736,y+s*1.261,8.091,.173,.231,.335,'石板')
    t=y-BAY/2
    base(37.953,t,9.171,.425,.704,1.683,'灰挂板')
    for s in (-1,1):pole(37.998,t+.245*s,10.669,1.755,.031,'铁艺',7)
    for h in (11.841,12.433):
        box(38.105,t,h,.492,.631,.589,'黑钢')
        box(38.353,t,h,.018,.573,.51,'烟')
        for j in (-1,1):box(38.363,t,h+j*.156,.015,.061,.031,'碳黑')
    flush('西看台 · 高位玻璃播音间与双音箱')

def dais():
    # Ground plinth, paired stairs and balustrades. The splayed stair
    # starts are distinct from the doors and windows set back beneath.
    z=1.013;half=13.261;front=51.512
    base((front+WALL)/2,Y0,.122,front-WALL+.105,half*2+.381,z-.122,'花岗灰')
    slab((front+WALL)/2,Y0,z+.062,front-WALL+.182,half*2+.522,.089,'石板')
    for j in range(1,15):
        box(front+.052,Y0+(j-7.5)*1.842,.598,.019,.022,.836,'铅灰')
    metal_door(WALL,Y0,z+.06,1.909,2.046)
    for s in (-1,1):
        for k in (3.848,7.552):screened(WALL,Y0+k*s,2.426,1.563,1.363,deep=False)
        for j in range(3):
            y=Y0+s*1.568;h=2.944-j*.563
            box(WALL+.034,y,h,.078,.797,.489,'拉丝钢')
            if s<0 and j<2:
                label='体育运动委员会' if j==0 else '体育部'
                text(label,WALL+.078,y,h,.673 if j==0 else .443,.087 if j==0 else .126,'玄',pi/2,.006,bevel=.0005)
            else:box(WALL+.071,y,h,.019,.538,.052,'铅灰')
        box(WALL+.035,Y0+s*2.438,2.947,.098,.754,.457,'门铜' if s<0 else '拉丝钢')
        # Open returns to the top landing, supported by a square outer pier.
        y=Y0+s*half;X=49.127;w=2.046;run=5.263;n=19;h=(DECK-1.075)/n
        base(X+.491,y,.921,.372,.378,DECK-.922,'白涂层')
        def P(t,u,v):return X+u,y-s*run*(1-t),1.075+(DECK-1.075)*t+v
        bar(P(0,0,-.134),P(1,0,-.134),w,.281,'灰白')
        for i in range(n):
            x1,y1,h1=P((i+.5)/n,0,.5*h)
            slab(x1,y1,h1,w,run/n,.223,'花岗灰')
        for u in (-.921,.921):
            for i in range(0,n+1,3):
                t=(i+.5)/n
                pole(*P(t,u,-.028),.962,.021,'亮钢',7)
            for v in (.318,.954):rod(P(.023,u,v),P(1,u,v),.024,'不锈钢',7)
            rod(P(.023,u,.318),P(.023,u,.954),.024,'不锈钢',7)
            rod(P(1,u,.318),P(1,u,.954),.024,'不锈钢',7)
        slab(X,y+s*.635,DECK,w,1.578,.342,'白涂层')
        rail(X+.925,y,X+.925,y+s*1.398,DECK-.021,.972,m='铝边')
    rail(47.206,Y0-13.13,47.206,Y0+13.13,DECK-.027,.976,1.513,'铝边',4)
    for i in range(3):
        slab(46.313-i*.838,Y0,4.192+.402*i,1.012,24.339,.358+.402*i,'石板')
    base(44.019,Y0,4.641,.316,22.998,1.632,'深石')
    box(44.085,Y0,6.302,.419,23.114,.087,'烟')
    for s in (-1,1):
        for i in range(8):
            slab(47.072-.423*i,Y0+s*12.073,4.167+.26*i,.454,1.038,.321+.26*i,'花岗灰')
        for k in range(5):
            pole(47.114-.841*k,Y0+s*12.614,4.027+.52*k,1.143,.024,'亮钢',7)
        for v in (.437,.959):
            rod((47.114,Y0+s*12.614,4.157+v),(43.75,Y0+s*12.614,6.234+v),.027,'亮钢',7)
    flush('西看台 · 主席台、对向外梯与部门铭牌')

def lower():
    # Three access steps and caged windows in the long service wings.
    base((REAR+WALL)/2,Y0,.089,WALL-REAR,EXT*2,DECK-.198,'米粉刷')
    box(WALL-.082,Y0,2.024,.192,26.695,3.812,'白涂层')
    slab((REAR+WALL)/2,Y0,DECK,WALL-REAR,EXT*2,.301,'花岗灰')
    base((BUMP+REAR)/2,Y0,.054,REAR-BUMP,50.532,9.167,'米粉刷')
    base((REAR+38.693)/2,Y0,3.572,38.693-REAR,EXT*2,5.497,'米粉刷')
    slab((REAR+38.316)/2,Y0,9.119,38.316-REAR,EXT*2,.155,'石板')
    base(37.817,Y0,9.024,.266,150.997,1.433,'米粉刷')
    rail(37.807,Y0-75.379,37.807,Y0+75.379,10.423,.171,1.744,'铁艺')
    for s in (-1,1):
        def y(d):return Y0+s*d
        slab((WALL+EDGE)/2,y(44.52),DECK,EDGE-WALL,62.699,.318,'米粉刷')
        box(EDGE,y(44.52),3.826,.147,62.711,.244,'水泥')
        for k in range(4):
            slab(WALL+1.412-k*.166,y(51.28),.307+.156*k,3.018-.332*k,47.944,.173,'花岗灰')
        # P117b, R596_006: two doors in a shaded return beside the aisle.
        for j in (0,1):
            Y=y(22.462+3.102*j)
            metal_door(WALL,Y,.167,1.491,2.448,m='烟')
            box(WALL+.071,Y,2.968,.149,1.739,.579,'藏青')
            if s>0 and not j:text('力量房',WALL+.151,Y,2.969,1.074,.288,'白字',pi/2,.009)
        for j in range(3):
            screened(WALL,y(14.538+j*2.83),2.296,1.478,1.312)
        # Exterior air conditioners are against walls, others sit on the
        # raised walk with a surrounding grille.
        for j in range(14):
            t=28.877+j*3.363
            screened(WALL,y(t),2.296,1.511,1.336)
            if j in (0,2,6,11,13):
                put(units['small'],(WALL+.344,y(t-1.63),2.364),pi/2)
            if j in (1,4,9,12):
                put(units['deck'],(WALL+.696,y(t),1.112),pi/2)
        for j in range(18):
            box(WALL+.022,y(27.911+j*2.601),3.373,.132,.054,.341,'铅灰')
        rod((WALL+.089,y(25.434),3.459),(WALL+.089,y(73.133),3.459),.038,'烟',7)
        box(WALL+.177,y(24.289),1.899,.612,.753,3.521,'米粉刷')
        for k in range(2):
            z=.149;x=48.293+k*.674
            base(x,y(26.856),z,.587,.569,.82,'银灰')
            box(x,y(26.856),1.002,.623,.611,.096,'铁艺')
            box(x+.296,y(26.856),.828,.021,.503,.122,'玄')
        # Posts in front of the central pier and between the two end rooms.
        base(49.408,y(24.271),.073,.333,.701,3.583,'米粉刷')
        for t in (15.114,20.788,31.213,52.941,70.018):
            box(EDGE+.043,y(t),3.809,.071,.711,.144,'白石')
    flush('西看台 · 训练用房、凸窗护栏与沿廊台阶')

def tiers():
    # The two broad breaks on the sides of the red field are raised stair
    # flights over a dark tunnel, not more rows of seats.
    for i in range(12):
        x=FIRST-i*ROW;z=BOT+i*HIGH
        for s in (-1,1):
            for a,b in ((12.732 if i<5 else (1.66 if i>=8 else .608),24.237),(26.306,75.414)):
                y=Y0+s*(a+b)/2
                slab(x,y,z,ROW+.006,b-a,z-DECK+.041,'灰粉刷')
                box(x+ROW/2-.033,y,z-.044,.095,b-a,.097,'灰白')
            for lane in (50.715,):
                if i:slab(x+ROW*.732,Y0+s*lane,z-HIGH/2,ROW*.535,1.351,.226,'水泥')
        if i in (5,6,7):
            y=Y0
            slab(x,y,z,ROW+.006,1.314,z-DECK+.026,'灰面')
            if i>5:slab(x+ROW*.745,y,z-.191,ROW*.524,1.328,.267,'石板')
    for s in (-1,1):
        y=Y0+s*25.27
        start=FIRST+ROW*.584
        run=ROW*12
        for i in range(24):
            x=start-(i+.5)*ROW/2
            z=BOT-HIGH/2+i*(HIGH/2)
            slab(x,y,z,ROW/2+.008,2.115,.217,'灰面')
            box(x+ROW/4-.019,y,z-.029,.054,2.127,.061,'灰白')
        for t in (-.856,.856):
            a=V((start,y+t,BOT-.59));b=V((start-run,y+t,BOT+11.5*HIGH-.59))
            bar(a,b,.284,.537,'灰白')
            for j in range(9):
                p=a.lerp(b,(j+.042)/8.087)
                pole(*p,1.574,.023,'亮钢',7)
            for z in (1.051,1.561):
                rod(a+V((0,0,z)),b+V((0,0,z)),.027,'不锈钢',7)
            for h in (4.009,7.694):
                box(38.636,y+t,h,.352,.246,.526,'灰白')
        box(38.106,y,8.911,.611,2.163,.316,'水泥')
        box(37.804,y,9.592,.44,2.174,1.481,'米粉刷')
        for t in (-1.057,1.057):
            pole(38.587,y+t,3.62,5.126,.108,'水泥',8)
        # The sloping end wall is solid to the finish, with a low cap at
        # every row. Both exterior ends are visible from the track.
        y=Y0+s*75.546
        for i in range(12):
            x=FIRST-i*ROW
            z=BOT+i*HIGH+1.043
            slab(x,y,z,ROW+.012,.573,z-DECK+.038,'米粉刷')
        bar((48.787,y,BOT+.811),(38.283,y,9.529),.623,.175,'灰白')
        rail(50.077,Y0+s*13.317,50.077,Y0+s*75.479,DECK-.032,1.033,1.818,'铝边',4)
        for j in range(9):
            banner(50.062,Y0+s*(16.138+j*6.913),DECK-.043,j)
    flush('西看台 · 阶梯席台、架空侧梯和旗列')
    # R630_006: 12 rows, six colour blocks, the middle pair both red.
    for s in (-1,1):
        for m in range(3):
            for i in range(12):
                x=FIRST-i*ROW;z=BOT+i*HIGH
                left,right=[(12.829 if i<5 else (1.822 if i>=8 else .706),24.025),(26.572,49.718),(51.612,75.197)][m]
                n=int((right-left)/.523)
                for j in range(n):
                    y=Y0+s*mix(left,right,(j+.5)/n)
                    col=['椅红','椅黄','椅蓝'][m]
                    box(x,y,z+.059,.397,.469,.124,col)
                    box(x-.174,y,z+.133,.073,.463,.149,col)
                    box(x+.181,y,z+.048,.061,.46,.089,col)
            flush('西看台 · '+('北' if s==1 else '南')+['红','黄','蓝'][m]+'区座椅')

def endflight(s):
    # P119l. A two-flight outside stair against the blank north end, with
    # a break at mid-rise. Preserve the corridor to the entrance fencing.
    y=Y0+s*(EXT+1.115)
    start=34.949;n=12;d=.326;h=(DECK-.147)/(n*2)
    for j in range(2):
        z=.147+j*n*h
        for i in range(n):
            x=start+d*(i+.5)
            base(x,y,.079,d,2.149,z+h*(i+1)-.079,'米粉刷')
            slab(x,y,z+h*(i+1)+.008,d,2.175,.055,'石板')
        for t in (-1,1):
            v=y+t*.984
            for i in range(0,n,3):
                pole(start+d*(i+.5),v,z+h*(i+.833),1.012,.022,'铝窗',7)
            for top in (.534,.987):
                rod((start,v,z+top),(start+n*d,v,z+top+n*h),.027,'不锈钢',7)
        start+=d*n
        L=2.297 if not j else 5.147
        base(start+L/2,y,.114,L,2.149,z+n*h-.114,'水泥')
        for t in (1,-1) if not j else (s,):
            rail(start,y+t*.984,start+L,y+t*.984,z+n*h-.01,.991,m='铝窗')
        start+=L
    rail(start-.036,y-.984,start-.036,y+.984,DECK-.011,.997,m='铝窗')
    if s>0:
        for j in range(6):
            x=37.949+j*1.417
            box(x,y+1.089,1.075,1.26,.093,1.672 if j else 1.238,['橙','绿松','青','伞红','海蓝','金黄'][j])
            for k in range(3):
                box(x,y+1.139,1.022-k*.184,.713 if k else .986,.019,.054,'灰白')
            rod((x+.207,y+1.124,1.283),(x+.207,y+1.165,1.283),.158,'淡黄',11)
    flush('西看台 · '+('北' if s>0 else '南')+'端外梯与中间平台')

def rear_entry(x,y):
    # P115b. Door and upper lights have different alignments from the
    # typical service bays. No replica of the small departmental plaques.
    metal_door(x,y,.602,1.737,2.662,-pi/2,'烟')
    slab(x-1.238,y,4.023,2.821,4.795,.221,'米粉刷')
    pole(x-1.814,y,3.767,.043,.119,'冷灯',10)
    for k in range(3):
        box(x-.036,y+1.656,1.939+.54*k,.084,.658,.531,'拉丝钢')
    for k in range(2):box(x-.034,y+2.621,2.244+.583*k,.079,.62,.399,'门铜')
    for k in range(3):
        slab(x-2.301+.18*k,y,.296+.153*k,4.809-.36*k,5.958-.1*k,.192,'花岗灰')
    window(x,y,5.589,1.284,1.389,-pi/2,'slit','深铝','玻0')
    for t in (-2.42,2.42):
        for z in (4.797,7.139):
            window(x,y+t,z,1.237,.983,-pi/2,'plain','深铝','玻2')
            box(x-.079,y+t,z,.109,.038,.997,'深铝')
    x-=3.397
    base(x,y+2.154,.593,.419,.46,.764,'木板')
    box(x,y+2.154,1.307,.483,.499,.177,'黑钢')

def rear():
    # Openings follow the support bays. A few narrow windows are tilted
    # outward in P115; lower grille depths are taken from the same panorama.
    for i,(u,v) in enumerate(zip(GRID,GRID[1:])):
        x=back((u+v)*.5)
        y=(u+v)*.5;w=v-u
        if i in (2,20):
            if i==20:y-=.499
            rear_entry(x,y)
            continue
        if i==12:
            metal_door(x,y,.189,2.003,2.676,-pi/2,'烟')
            slab(x-1.012,y,3.445,2.439,3.014,.231,'米粉刷')
            window(x,y,6.002,1.604,1.457,-pi/2,'plain','深铝')
            continue
        for j in range(2 if w>5 else 1):
            Y=y+(j-.5)*w/2 if w>5 else y
            if i==24 and j==1 or i==0 and j==0:
                metal_door(x,Y,.16,1.37,2.59,-pi/2,'烟')
            else:screened(x,Y,2.107,1.321,1.389,-pi/2,False)
            window(x,Y,5.884,1.214,1.441,-pi/2,'plain','深铝','玻2')
            box(x-.078,Y-.183,5.884,.101,.052,1.462,'深铝')
            if (i+2*j)%4==1:
                box(x-.297,Y+.443,5.889,.541,.035,1.42,'深铝')
                box(x-.264,Y+.389,5.889,.468,.062,1.344,'玻3',.27)
        if i in (1,3,4,6,9,14,16,18,21,22,23):
            # New wall anchors in craft extend 422 mm behind the centre.
            put(units['small'],(x-.404,y-.628,4.559),-pi/2)
            path([(x-.371,y-1.052,4.531),(x-.262,y-1.286,4.513),
                  (x-.068,y-1.432,4.596),(x-.067,y-1.43,5.878),(x+.02,y-1.416,5.921)],.021,'烟',6)
    for s in (-1,1):
        y=Y0+50.548*s
        slab(34.536,y,9.203,.736,50.566,.449,'米粉刷')
        for z in (3.564,3.631):
            rod((34.718,Y0+s*25.386,z),(34.718,Y0+s*56.619,z),.026,'烟',7)
            rod((34.718,Y0+s*64.97,z),(34.718,Y0+s*75.773,z),.026,'烟',7)
    slab(BUMP+.092,Y0,9.323,.676,50.593,.363,'米粉刷')
    flush('西看台 · 西墙入口、错层窗与线管')


def low_rail(x,y,Y):
    # White rounded-top barriers in P115. Keep both pedestrian approaches open.
    count=max(1,round(abs(Y-y)/.236));p=(Y-y)/count
    for i in range(count):
        v=y+p*(i+.5)
        pts=[(x,v-.091,.221),(x,v-.091,.947),
             (x,v-.066,1.018),(x,v,1.043),(x,v+.066,1.018),
             (x,v+.091,.947),(x,v+.091,.221)]
        for a,b in zip(pts,pts[1:]):tie(a,b,.013,'白铝',5)
    strip(x,y,x,Y,.237,.061,.051,'白铝')
    for j in range(ceil(abs(Y-y)/2.31)+1):
        v=mix(y,Y,j/ceil(abs(Y-y)/2.31))
        base(x,v,.152,.39,.127,.061,'石板')
        pole(x,v,.203,.761,.027,'铝窗',7)

def spiral(x,y):
    pole(x,y,.141,1.03,.084,'白钢顶',12)
    pole(x,y,.149,.057,.122,'烟',12)
    pole(x,y,1.154,.066,.084,'白钢顶',12,.051)
    for i in range(3):
        z=.398+.247*i
        v=[(x+.086*cos(t*pi/6),y+.086*sin(t*pi/6),z-(t/12)*.18+h) for t in range(13) for h in (0,.12)]
        mesh(v,[(i,i+2,i+3,i+1) for i in range(0,24,2)],'缎红',True)

def booth():
    # P115l. A separate sentry box on the east apron of #177. Do not
    # carry the temporary barriers from the event photo onto the roadway.
    x=21.94;y=-108.241
    slab(x,y+.188,.224,1.926,3.55,.254,'石板')
    slab(x,y+.168,.287,1.901,2.685,.083,'水泥')
    base(x,y,.253,1.629,1.921,2.389,'白铝')
    for s in (-1,1):
        X=x+s*.807;Y=y+s*.962
        base(X,y,.294,.042,1.953,.242,'藏青')
        base(x,Y,.298,1.639,.042,.241,'藏青')
        for h in (.884,1.071):
            box(X,y,h,.055,1.951,.118,'藏青')
            box(x,Y,h,1.641,.055,.118,'藏青')
        for j in (-1,1):
            box(x+.807*j,Y,1.446,.078,.081,2.377,'藏青')
        window(X,y,1.702,1.271,1.071,s*pi/2,'plain','白铝','玻4')
        box(X+.091*s,y,1.701,.094,.058,1.024,'白铝')
        if s>0:
            box(x-.173,Y+.038,1.284,.689,.097,1.997,'银灰')
            box(x-.173,Y+.096,.731,.568,.052,.837,'白铝')
            box(x-.477,Y+.121,1.152,.037,.11,.194,'亮钢')
            window(x-.173,Y+.069,1.701,.542,1.076,pi,'plain','白铝','玻3')
            window(x+.417,Y+.04,1.701,.455,1.076,pi,'plain','白铝','玻4')
        else:window(x,Y,1.702,1.061,1.071,0,'plain','白铝','玻3')
    slab(x,y+.291,2.738,1.956,3.324,.183,'白铝')
    # Asymmetric eaves over the door, with corrugations and a ridge cap.
    v=[]
    for i in range(7):
        h=.978-.121*i;d=1.662-.232*i
        v.extend((x+h*s,y+.291+d*t,2.729+.064*i) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1)))
    mesh(v,[q for i in range(6) for q in bridge(4,off=4*i)],'蓝灰')
    for i in range(1,6):
        for j in range(4):
            tie(v[i*4+j],v[i*4+(j+1)%4],.011,'深铝',5)
    slab(x,y+.291,3.149,.724,.652,.044,'深铝')
    for s in (-1,1):box(x+.167*s,y+.291,3.21,.322,.322,.13,'缎红' if s==1 else '深蓝漆')
    pole(x,y+1.581,2.529,.058,.131,'冷灯',9)
    practical('西操场 · 值守亭',(x,y+1.279,2.479),47,(.992,.889,.795),.137,range_m=9)
    flush('西看台 · 路边蓝白值守亭')

def apron():
    import lots
    # Finished paving reaches the back wall and stays east of the avenue.
    slab(28.681,Y0,.156,12.463,152.78,.175,'院铺')
    slab(26.631,-67.675,.154,8.362,10.942,.175,'院铺')
    # Drop back to the service walk without impeding the main carriageway.
    for y,Y,z in ((-225.791,-228.89,.156),(-62.21,-59.197,.154)):
        bar((25,y,z-.081),(25,Y,.023-.081),4.251,.162,'院铺')
    for i in (2,20):
        y=(GRID[i]+GRID[i+1])*.5-(.499 if i==20 else 0)
        for s in (-1,1):box(26.494,y+s*2.346,.158,7.571,.162,.007,'灰面')
    for y in (-78.147,-84.461,-92.421,-100.014,-111.913,-118.753,-191.361):
        pole(26.615,y,.152,.009,.287,'铅灰',17)
        pole(26.615,y,.161,.006,.258,'烟',17)
    for u,v in ((-78.969,-100.291),(-106.558,-114.877)):
        low_rail(22.706,u,v)
    for y in (-79.032,-100.332,-106.355):spiral(22.697,y)
    flush("西看台 · 条石铺装与白栏")
    booth()
    beds=[]
    for i in (0,1,3,4,5,6,7,18,19,21,22,23,24):
        y=GRID[i];x=back(y)
        if i in (1,5,7,18,19,21,23,24):
            # Tapered low granite beds at the feet of the braced posts.
            a=x-6.881;b=x-1.377;w=1.911
            for s in (-1,1):
                Y=y+s*w/2
                face([(a,Y,.156),(b,Y,.156),(b,Y,.519),(a,Y,.326)],'石板')
                bar((a,Y,.324),(b,Y,.523),.097,.067,'花岗灰')
            for t,h in ((a,.335),(b,.517)):base(t,y,.145,.106,w+.113,h-.119,'石板')
            bar((a,y,.236),(b,y,.426),w,.127,'草坪')
            beds.append((x,y))
        if i in (0,1,4,5,6,18,23):
            lots.parking(x-3.488,(GRID[i]+GRID[i+1])/2,1,pi/2,z=.156,p=.787,lines=False)
    for y,n in ((-108.894,5),(-94.521,4),(-77.659,7),(-199.463,8),(-181.453,7)):
        lots.cycles(30.294,y,n,-pi/2,z=.156,density=.881)
    flush('西看台 · 石池与停车带')
    for x,y in beds:hedge(x-4.697,y,x-1.643,y,.723,1.726,.369,'green')

def build():
    init();initialize()
    mat('棚钢','dfc9a5',.387,.216)
    mat('体育播音窗','5a9ec1',.112,.489,spec=.516,coat=.228)
    seed('田径场西看台')
    collection('04 · 体育运动/西看台')
    with place('田径场看台',way=1035) as o:
        o['参考']='P115、117–120，R302_001、R630_006、R159_025、R596_006、R697_006。跨距、剖高与座数为照片约束的近似值。'
        lower();dais();tiers();press_box()
        for s in (-1,1):endflight(s)
        rear();canopy();apron()
