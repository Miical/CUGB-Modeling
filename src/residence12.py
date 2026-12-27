"""Old east residences and the lane cleared between them in summer 2026.
R252 008,009 give the numbered east walls. 014 looks along the new lane.
"""
from dormkit import *

def tiles(x,y,w,d,eave=10.944,top=13.056,tile='沥青瓦',gutter=True):
    # Folded hips, ridge caps, sheet seams chasing the valley.
    hx=w*.5;hy=d*.5;rx=max(hx-hy*.841,.024)
    slab(x,y,eave+.008,w,d,.189,'檐口')
    for s in (-1,1):
        def slope(t,f):
            return (x+t,y+s*hy*(1-f),mix(eave,top,f))
        A=slope(-hx,0);B=slope(hx,0)
        D=slope(-rx,1);E=slope(rx,1)
        v=(A,B,E,D)
        face(v if s==-1 else v[::-1],tile)
        v=((x+s*hx,y-hy,eave),(x+s*hx,y+hy,eave),(x+s*rx,y,top))
        face(v if s>0 else v[::-1],tile)
        for t in (-1,1):
            rod(slope(t*hx,0),slope(t*rx,1),.087,'防水')
        for i in range(1,int(w/.612)):
            t=i*.612-hx
            rod(slope(t,0),slope(t,min(1,(hx-abs(t))/(hx-rx))),.018,'烟',5)
        for j in range(1,int(d/.612)):
            f=-hy+.612*j
            rod((x+s*hx,y+f,eave),(x+s*mix(hx,rx,1-abs(f)/hy),y+f,mix(top,eave,abs(f)/hy)),.019,'烟',5)
        if gutter:
            box(x,y+s*hy,eave-.058,w+.136,.128,.157,'深铝')
            box(x+s*hx,y,eave-.058,.133,d+.178,.151,'深铝')
    rod((x-rx,y,top),(x+rx,y,top),.103,'防水')
def drain(x,y,a,H=10.86,out=.659):
    p,B=frames(x,y,a)
    # Pitched roofs feed from a projecting eave. At a parapet the pipe
    # turns IN toward the outlet instead, with longer anchors at the wall.
    flat=out is None
    if flat:
        out=.137
        rod((*p(0,-.26),H-.073),(*p(0,out),H-.073),.062,'白铝')
    path([(*p(0,.137),.253),(*p(0,.137),H-.801),(*p(0,out-.022),H-.302),(*p(0,out),H)],.062,'白铝')
    for t in range(4):
        B(0,.031 if flat else .103,1.13+2.89*t,.156,.384 if flat else .24,.046,'银灰')
    pole(*p(0,out-.012),H-.236,.128,.093,'白铝')
def port(x,y,a,H=4.599,bells=True):
    p,B=frames(x,y,a)
    z=platform(x,y,a,4.68,4,1.053,False)
    for s in (-1,1):
        B(2.013*s,.512,(H-.68+z)*.5,.616,1.086,H-.68-z,'花岗灰')
        B(2.013*s,.512,z+.21,.659,1.142,.461,'灰粉刷')
        for j in range(5):
            B(2.013*s,.528,z+.64*j,.628,1.066,.018,'烟')
    B(0,.532,H-.342,4.645,1.065,.688,'花岗灰')
    B(0,.528,H+.029,4.712,1.102,.066,'石板')
    B(0,.522,H-.695,1.162,.118,.044,'冷灯')
    door(x,y,z,3.267,H-z-.732,a,4,'深铝')
    # Recessed entrance luminaire remains lit during the day.
    if '门廊灯芯' not in mats:mat('门廊灯芯','fff9e7',.137,0,5.2)
    B(0,.534,H-.724,1.123,.133,.021,'门廊灯芯')
    lamp=practical('门廊 · 朝下',(*p(0,.72),H-.812),81,(1,.873,.727),.427,(*p(0,.614),.621),113,6)
    lamp.data['常亮瓦']=49.1
    if bells:
        B(1.582,.301,1.936,.186,.153,.287,'深铝')
        B(1.582,.382,1.966,.127,.017,.096,'灰蓝')
def casement(x,y,z,a,w=1.688,h=1.947,opened=False,metal='白铝',grated=False,embed=.015):
    p,B=frames(x,y,a)
    style='guard' if grated and z<4 else 'band'
    window(x,y,z,w,h,a,style,metal,detail=2,embed=embed)
    if opened:
        s=choice([-1,1]);angle=R.uniform(.388,1.212)*s
        t=s*w*.5
        # Side hinge on the outside corner. The leaf swings toward the viewer.
        dx,dy=off(*p(t,.178),a+angle,-s*(w*.25-.018),0)
        q,J=frames(dx,dy,a+angle)
        height=.688*h
        for i in (-1,1):
            # Each open leaf has two knuckles spanning the frame and sash.
            pole(*p(t-s*.012,.162),z-.137*h+i*.248*h-.053,.106,.029,metal,8)
            J(i*(w*.25-.042),0,z-.137*h,.04,.06,height,metal)
            J(0,0,z-.137*h+(height-.044)*.5*i,w*.5-.037,.05,.048,metal)
        J(0,0,z-.137*h,w*.5-.054,.022,height-.057,'雨棚玻璃')
        J(-s*(w*.25-.053),.041,z-.22*h,.035,.071,.191,'铅灰')
# 2026 refit of the two former east dormitories. Coordinates for the side
# courts come from R252_014. P026-027 establish the two portals of 学二.
def stack(p,t,a,offset=0,prob=.083):
    for k in range(3):
        for s in (-1,1):
            if R.random()<prob:continue
            z=2.629+k*3.386+s*.461
            put(units['pipe'],(*p(t+offset,.217),z),a,(.926,.971,.988))
    pole(*p(t-.412,.155),.306,10.008,.025,'灰白')
    for i in range(3):
        rod((*p(t-.421,.153),3.489+3.386*i),(*p(t-.206,.195),3.192+3.386*i),.019,'石灰',6)
        box(*p(t-.411,.073),2.368+i*3.386,.064,.197,.056,'铝窗',a)

def sash(p,B,t,a,f,openable=True):
    # Cream headers and slim dark sills project from the renewed brickwork.
    z=2.647+3.386*f
    opened=openable and R.random()<(.544 if f>0 else .273)
    casement(*p(t,.012),z,a,1.676,1.918,opened,'白铝')
    B(t,.058,z+1.009,1.894,.325,.123,'石灰')
    B(t,.086,z-1.014,1.842,.286,.074,'旧檐边' if f else '灰白')
    if f>0:
        for v in (-.656,.656):
            rod((*p(t+v,.041),z-1.244),(*p(t+v,.211),z-1.017),.016,'铁艺',6)

def bank(x,y,a,w,n,front=False,ac=True):
    p,B=frames(x,y,a)
    # Four windows before the eastern entrance, then seven, then two.
    # The matching pair on 学一 is inferred from its east portal and plan.
    entry=((4,12) if a==pi else (2,10)) if front else ()
    pitch=w/n
    for i in range(n):
        t=(i+.5-n*.5)*pitch
        if i in entry:port(*p(t,.021),a)
        for j in range(3):
            if i in entry and not j:continue
            sash(p,B,t,a,j)
        # P026/027 and R252_009 both place the pipes just off the lintels.
        if ac and i+1<n and i not in entry and i+1 not in entry:
            pairs=(i%2==0 if not front else i in ((0,2,5,7,9,13) if a==pi else (0,4,6,8,11,13)))
            if pairs:stack(p,t+pitch/2,a)
        if i>0 and i%4==3 and i not in entry:
            drain(*p(t-pitch*.404,0),a)
    B(0,.037,1.299,w,.132,.061,'旧檐边')
    for t in (-w*.5+.434,w*.5-.434):drain(*p(t,0),a)

def inside_end(x,y,no,w):
    # Facing west at the end of the new lane. The innermost window is
    # paired with the next one by a double stack of condensers on all floors.
    a=-pi/2
    p,B=frames(x,y,a)
    s=1 if no==2 else -1
    t0=s*(w*.5-3.113)
    t1=t0-3.611*s
    for t in (t0,t1,t1-2.767*s):
        for j in range(3):sash(p,B,t,a,j,False)
    stack(p,(t0+t1)*.5,a,prob=0)
    drain(*p(s*(w*.5-.451),0),a)
    B(0,.057,1.287,w,.129,.061,'旧檐边')

def bike_sign(x,y,a):
    # Unlettered cycle marker. The same type is visible in R708_014
    # and on P026 before the brickwork was renewed.
    p,B=frames(x,y,a)
    pole(x,y,.113,1.947,.037,'铝窗')
    B(0,.057,1.816,.562,.093,.679,'白铝')
    B(0,.114,1.816,.525,.046,.64,'深蓝漆')
    for j in range(3):
        radius=.066 if j<2 else .208
        dx=(j-.5)*.208 if j<2 else 0
        dz=1.831 if j<2 else 1.866
        points=[(*p(dx+cos(tau*k/22)*radius,.141),dz+sin(tau*k/22)*radius) for k in range(23)]
        path(points,.009,'白字',5)
    for line in [[(-.104,1.831),(-.052,1.907),(.061,1.907),(.104,1.831)],
                 [(-.065,1.945),(.015,1.831),(-.104,1.831)],
                 [(.013,1.831),(.073,1.962),(.034,1.968)]]:
        path([(*p(t,.141),z)for t,z in line],.008,'白字',5)
    B(0,.141,1.579,.341,.018,.026,'白字')

def frontpath(x,y,a,n,second):
    # P026 and P027. Keep both landings and the central circulation lane
    # clear, especially opposite the bicycle row of 学十七楼.
    p,B=frames(x,y,a)
    w=54.833
    pitch=w/n
    B(0,1.343,.076,w+1.164,2.817,.149,'通砖')
    B(0,2.661,.094,w+1.185,.186,.167,'石板')
    B(0,2.837,.127,w+1.166,.106,.016,'道黄')
    doors=[(k+.5-n*.5)*pitch for k in ((4,12) if second else (2,10))]
    limits=[-w*.5+.569,doors[0]-2.872,doors[0]+2.872,doors[1]-2.872,doors[1]+2.872,w*.5-.641]
    for lo,hi in zip(limits[::2],limits[1::2]):
        t=(lo+hi)*.5
        count=int((hi-lo)/.652)
        B(t,2.478,.154,hi-lo,.069,.011,'白线')
        for j in (lo,hi):B(j,1.471,.154,.066,2.044,.011,'白线')
        lots.cycles(*p(t,1.421),count,a,.672,.152,density=.794 if second else .737)
    t=-w*.5+.197 if second else w*.5-.214
    bike_sign(*p(t,1.079),pi/2)
    if second:bike_sign(*p(w*.5-.176,.696),-pi/2)

def low(no):
    s=1 if no==1 else -1
    x,y=(1.417,55.217) if s==1 else (-.757,110.503)
    w=54.833
    d=12.691
    d1=10.732 if no==1 else 10.493
    w1=14.562 if no==1 else 13.959
    x1=x-w;y1=y+s*d;y2=y1+s*d1
    a=0 if s==1 else pi
    with place('学'+str(no)+'楼 · 原东'+str(no)+'楼',way=876 if s==1 else 759) as ob:
        ob['校准']='2026年暑期 R252_008、009、014。P026、027 学二两处入口，P037 学一东入口。西门对称关系及檐下细节推定。'
        for X,Y,W,D in [(x-w/2,y+s*d*.5,w,d),(x-w1*.5,y1+s*d1*.5,w1,d1)]:
            base(X,Y,-.02,W,D,10.913,'学一红砖')
            base(X,Y,-.051,W+.054,D+.064,.824,'花岗灰')
            slab(X,Y,10.766,W+.347,D+.342,.164,'墙脚')
        tiles(x-w/2,y+s*d*.5,w+1.323,d+1.325)
        tiles(x-w1*.5,y1+s*(d1*.5-1.644),w1+1.236,d1+4.546,10.95,13.032)
        flush('红砖与灰屋面')
        bank(x-w/2,y,a,w,15,True)
        bank(x1,y+s*d/2,-pi/2,d,3,ac=False)
        bank(x-w1*.5,y2,pi-a,w1,3,ac=False)
        inside_end(x-w1,y1+s*d1*.5,no,d1)
        bank(x-(w+w1)/2,y1,pi-a,w-w1,11)
        # Omit the two narrowed windows near the deep east corners.
        p,B=frames(x,y+s*(d+d1)*.5,pi/2)
        for i in range(4):
            for j in range(3):
                sash(p,B,(i-1.5)*3.684,pi/2,j)
        for t in (0,s*((d+d1)*.5-.526),-s*((d+d1)*.5-.516)):
            drain(*p(t,0),pi/2)
        B(0,.053,1.295,d+d1,.139,.061,'旧檐边')
        plaque(no,x+.029,y+1.523*s,7.383,pi/2)
        flush('学%d · 开扇铝窗与分体空调'%no)
    with place('学%d · 入口场地'%no):
        frontpath(x-w*.5,y,a,15,no==2)
        slab(x+2.863,(y+y2)*.5,.154,5.633,d+d1-.188,.143,'草坪')
        for j in (0,1):
            pole(x+4.816,y+s*(2.111+16.023*j),.129,.576,.113,'铅灰')
            pole(x+4.816,y+s*(2.111+16.023*j),.572,.117,.115,'冷灯')
            pole(x+4.816,y+s*(2.111+16.023*j),.689,.046,.121,'铅灰',10,.059)
        # R005 and R273, low perennials and roses outside the apron on
        # 学一南侧. Leave the passages in front of the landings open.
        if no==1:
            edging(-39.061,51.862,-19.028,52.227)
            edging(-11.423,51.497,-.849,52.218)
        flush('学%d · 沿墙停车带'%no)
        if no==1:
            border(-38.986,52.053,-19.123,52.053,.337,.174,'白',.671)
            border(-11.319,51.837,-.877,51.837,.611,.174,'粉',.714)
            for j in range(11):
                shrub(-11.092+j*.952,51.873,u(.171,.277),u(.201,.373),.166)

def railset(x,y,dx,n,gap):
    """Parallel pairs of unroofed green drying rails in the 2026 photo."""
    v=.132
    for s in (-1,1):
        Y=y+gap*.5*s
        for i in range(n+1):
            X=x+dx*i
            pole(X,Y,v,1.857,.034,'晒衣架')
            pole(X,Y,v,.119,.059,'铁艺')
            pole(X,Y,v+1.843,.048,.045,'晒衣架')
            if i in (0,n):
                box(X,Y,v+1.791,.164,.045,.081,'晒衣架')
        for z in (1.919,1.971):
            rod((x-.062,Y,z),(x+dx*n+.066,Y,z),.013,'晒衣架')
    for i in range(n+1):
        X=x+dx*i
        rod((X,y-gap*.5,1.974),(X,y+gap*.5,1.974),.017,'晒衣架')

def lamp(x,y):
    # Short faceted lantern, flared grille, shallow umbrella and plinth.
    pole(x,y,.147,.762,.078,'旧灯柱')
    pole(x,y,.897,.051,.089,'铅灰')
    pole(x,y,.912,2.153,.041,'旧灯柱',12,.035)
    pole(x,y,3.011,.196,.069,'旧灯柱',10,.108)
    pole(x,y,3.182,.338,.106,'冷灯',12,.224)
    for j in range(8):
        a=tau*j/8
        rod((*circ(x,y,.103,a),3.177),(*circ(x,y,.229,a),3.513),.009,'铅灰',5)
    for j in range(5):pole(x,y,3.219+j*.057,.012,.131+j*.019,'铝窗',12)
    pole(x,y,3.508,.055,.278,'灰白',18)
    pole(x,y,3.562,.113,.281,'银灰',18,.073)
    pole(x,y,3.669,.055,.075,'铅灰',12,.039)
    practical('东一与东二 · 步道庭灯',(x,y,3.181),111,(1,.869,.754),.338,range_m=8.1)

def pollards():
    # R252_014 was taken directly after landscaping. Old heavy trunks have
    # been headed back and carry sprouting clusters, with open sky between.
    import botany as bt
    bt.palette()
    def make(k):
        key=('国槐',k,0)
        shoots=[]
        stem=bt.xyz(0,0,0)
        top=bt.xyz(.971 if k==5 else .141,.142 if k==6 else -.11,5.699 if k==4 else 4.457)
        trunk=[bt.xyz(0,0,-.116),bt.xyz(0,0,.141),bt.xyz(.051,.028,.848),
               top*.49+bt.xyz(-.101,.04,0),top*.734,top*.896,top]
        bt.limb(trunk,.329 if k!=6 else .197,'粗皮',10,.117 if k!=6 else .092,False,1.189,.147)
        for i in range(5):
            a=i*2.398
            rod((*circ(0,0,.41,a),-.019),(*circ(0,0,.201,a),.482),.081,'粗皮',7,.052)
        for j in range(5 if k!=6 else 4):
            base=bt.slide(trunk,u(.614,.912) if j>1 else .857)
            a=j*2.362+u(-.3,.4)
            end=base+bt.polar(a,u(.189,.622) if k!=6 else u(.663,1.301),u(.466,1.498) if k==4 else u(1.133,2.127))
            mid=base.lerp(end,.483)+bt.polar(a+.384,.241,-.116)
            bt.limb([base,mid,end],.134 if k!=6 else .091,'粗皮',8,.069 if k!=6 else .046)
            rod(end-bt.xyz(0,0,.039),end,.071 if k!=6 else .048,'木板',8)
            # Fresh green sprays on a sparse silhouette.
            for i in range(14 if k!=6 else 7):
                t=u(.63,1.001) if i else .431
                p=mid.lerp(end,t)
                b=u(-pi,pi)
                tip=p+bt.polar(b,u(.157,.586),u(.462,1.214))
                knee=p.lerp(tip,.52)+bt.polar(b,.116,.014)
                bt.limb([p,knee,tip],.021,'枝梢',4,.004)
                for w in range(7):
                    q=bt.slide([p,knee,tip],u(.076,.964))
                    e=q+bt.polar(b+2.417*w,u(.217,.521),u(-.221,.38))
                    rod(q,e,.006,'枝梢',4,.003,caps=False)
                    shoots.append([*q,*e,u(.5,3.67)])
                    for l in range(2):
                        t=q.lerp(e,.589)
                        v=t+bt.polar(b+1.587+2.344*w+l*3.02,u(.146,.318),u(-.21,.116))
                        shoots.append([*t,*v,u(.84,3.15)])
        me=bt.bundle('国槐%d · 近 · 修剪留干'%(k+1),bt.leaves(shoots,'国槐',.148,.077,0,['深槐','榆叶','国槐叶','青竹','嫩梢']))
        bt.stock[key]=me;bt.sizes[key]=len(me.polygons)
        return me
    state=R.getstate()
    seed('东一与东二 · 近年截干')
    branches={k:make(k) for k in range(4,7)}
    R.setstate(state)
    # Lower branches beside the north wall are set clear of the exhaust
    # units. Registration in botany lets the shared clearance pass refine it.
    for k,x,y,h,s,a,z in [
        (4,-47.365,78.714,1.119,1.193,-1.883,.167),
        (4,-42.918,78.942,.841,.874,2.416,.167),
        (5,-36.813,78.859,1.122,1.027,1.804,.167),
        (6,-33.362,95.314,1.218,.924,2.638,.131),
        (6,-26.247,95.196,1.149,.918,1.587,.131),
        (5,-19.021,95.073,.937,.667,1.531,.131)]:
        put(branches[k],(x,y,z),a,(s,s,h))

def edging(x0,y0,x1,y1):
    x=(x0+x1)*.5
    y=(y0+y1)*.5
    w=x1-x0
    d=y1-y0
    slab(x,y,.169,w,d,.16,'短草')
    for s in (-1,1):
        box(x,y+s*d*.5,.143,w+.067,.126,.134,'石板')
        box(x+s*w*.5,y,.145,.116,d,.136,'石板')

def court():
    Y=83.013
    # New east-west walk. R252_014 gives a wider continuous apron to the
    # north, three small tree plots to the south and a clipped hedge border.
    slab(-33.543,Y,.127,77.722,4.721,.151,'新巷路')
    slab(-34.531,91.543,.129,42.281,12.844,.153,'防滑砖')
    slab(-34.262,74.614,.131,42.231,13.445,.166,'防滑砖')
    slab(-60.924,Y,.123,22.228,26.803,.156,'防滑砖')
    slab(-5.643,Y,.125,20.671,9.683,.152,'石径')
    for y0,y1 in [(85.373,96.776),(69.183,80.65)]:
        edging(-69.681,y0,-56.341,y1)
        edging(-54.939,y0,-48.417,y1)
    # The narrow band of shrubs stops before the paved crossovers.
    edging(-46.04,85.371,-12.463,86.327)
    edging(-12.087,85.379,3.362,86.902)
    for x0,x1 in [(-48.203,-46.226),(-45.038,-40.934),(-39.679,-33.304),(-31.841,-15.341),(-12.682,3.741)]:
        edging(x0,76.936 if x0<-13 else 79.216,x1,80.658)
    for x,y in [(-33.362,95.314),(-26.247,95.196),(-19.021,95.073)]:
        slab(x,y,.149,1.48,1.491,.082,'灰白')
        slab(x,y,.162,1.337,1.324,.077,'种植土')
        for s in (-1,1):
            for j in range(5):box(x+s*(.409+.052*j),y,.164,.019,1.341,.031,'铅灰')
    for x,y in [(-50.824,86.139),(-33.806,85.983),(-15.714,86.018)]:lamp(x,y)
    for j in range(3):
        x=1.724 if j!=1 else 1.635
        y=80.63+j*2.327
        if j==1:continue
        pole(x,y,.117,.589,.109,'铅灰')
        for z in (.378,.553):pole(x,y,z,.072,.113,'金黄')
    railset(-43.217,90.002,4.33,6,3.174)
    railset(-43.056,73.254,4.262,6,4.616)
    # A small group of hangers near the far end. No construction supplies
    # or temporary outdoor furniture from the dated image.
    for k in range(3):
        clothing(-23.372+k*.574,91.581,1.783,.414,u(.619,.736),choice(['烟','灰影','天蓝漆']))
    flush('新巷 · 石板步道、露天晒架和短庭灯')
    pollards()
    for s in (-1,1):
        ranges=[(-69.481,-56.714),(-54.616,-48.691),(-31.321,-15.644),(-12.042,3.369)]
        if s>0:ranges.insert(2,(-45.964,-32.021))
        for x0,x1 in ranges:
            y=Y+s*2.731
            border(x0,y,x1,y,.522,.174,'白',.449)
            for i in range(int((x1-x0)/.74)):
                x=x0+.356+i*.74+u(-.069,.074)
                shrub(x,y+u(-.062,.067),u(.165,.258),u(.206,.411),.143,'gold')
        for x,w in [(-51.678,6.399),(-61.921,10.971)]:
            meadow(x,Y+s*4.852,w,4.842,.514,.167,'草',1)
        for k in range(3):
            tree('油松',-62.526-(k%2)*4.381,Y+s*(5.213+k*3.344),u(6.261,9.214),.87,.166)
            shrub(-64.772+k*3.194,Y+s*8.226,.876,1.19,.162)
        for y in (7.828,13.107,18.512):
            tree('油松',3.609,Y+s*y,u(5.773,7.911),.782,.141)
            hedge(2.595,Y+s*(y-1.716),2.599,Y+s*(y+1.761),.559,.647,.139)
    # A few ornamentals on the grass behind the two number plaques.
    for x,y in [(3.467,58.844),(3.572,105.969)]:
        tree('黄栌',x,y,3.788,.738,.137)

def build():
    factory();seed('学一二')
    grid('学一红砖','bf4b2d','b54427','9a402e',.08,.241,.007,.706,.5,True)
    grid('新巷路','d6ccc0','ddd4c5','b3aca4',.281,.64,.009,.664,0)
    mat('旧檐边','7e3625',.691)
    mat('旧灯柱','25252e',.376,.38)
    mat('晒衣架','238352',.355,.398)
    collection('07 · 学生公寓/学一、学二楼')
    low(1);low(2)
    collection('06 · 植物/东西新通道')
    with place('2026 · 学一、学二楼间步道') as ob:
        ob['校准']='R252_014 西向东观测。主路宽约4.7米，按晒架、灯杆、断续草池和修剪留干估计布置。'
        court()
