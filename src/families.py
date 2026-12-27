"""South residential strip and western court.

See the plan's characteristic teeth at the projecting stair or balcony bays.
The long red roofs replicate the silhouettes in the left of R302_001.
"""
from homes import *
import sport
def gable(x,y,w,d,z,h,a=0,face_mat='眷米',ridge='眷楼硬山',seams=False):
    def Q(t,i,Z):return (*off(x,y,a,t,i),Z)
    for s in [-1,1]:
        p=Q(-w*.5,s*d*.5,z);q=Q(w*.5,s*d*.5,z)
        b=Q(w*.5,0,z+h);c=Q(-w*.5,0,z+h)
        if s<0:quad(p,q,b,c,ridge)
        else:quad(c,b,q,p,ridge)
        bar(p,q,.115,.135,'水泥沿')
        for i in [-1,1]:
            E=Q(s*(w*.5-.071),i*d*.5,z-.027)
            bar(E,Q(s*(w*.5-.071),0,z+h),.177,.176,'水泥沿')
        t=s*(w*.5-.127)
        face([Q(t,-d*.5,z-.11),Q(t,d*.5,z-.11),Q(t,0,z+h)],face_mat)
        if seams:
            for j in range(ceil(w/.641)):
                t=j*.641-w*.5
                bar(Q(t,0,z+h+.024),Q(t,s*d*.5,z+.019),.044,.043,'赤陶')
            for j in range(ceil(d/2)):
                r=(j+.5)/ceil(d/2)
                foot=z+(1-r)*h
                bar(Q(s*(w*.5-.223),r*d*.5,foot-.036),Q(s*(w*.5-.223),r*d*.5,foot+.261),.051,.051,'铝边')
    bar(Q(-w*.5-.075,0,z+h),Q(w*.5+.075,0,z+h),.179,.156,ridge)

def collectors(x,width,d,z,h):
    # Inferred twin collectors in the clear width between dormers. The
    # south roof pitch varies between rows, so each support has its own run.
    scale=min(1,(width-.12)/2.06)
    offset=min(1.35,width-.99*scale-.07)
    y=-d*.276
    for k in [-1,1]:
        q=x+k*offset
        Z=z+1.681
        for a in [-1,1]:
            t=q+a*.917*scale
            bar((t,y-1.216,Z-.602),(t,y+1.216,Z+.628),.098,.094,'铝窗')
            for dy in [-1.018,1.018]:
                foot=z+h*(1+2*(y+dy)/d)
                head=Z+.013+dy*(1.23/2.432)
                bar((t,y+dy,foot-.058),(t,y+dy,head+.022),.063,.063,'铝边')
        bar((q-.917*scale,y-1.115,Z-.564),(q+.917*scale,y-1.115,Z-.564),.082,.081,'铝窗')
        for r in range(6):
            t=q+(r-2.5)*.289*scale
            bar((t,y-1.144,Z-.587),(t,y+1.147,Z+.612),.266*scale,.071,'玻0')
        rod((q-.952*scale,y+1.135,Z+.663),(q+.952*scale,y+1.135,Z+.663),.195,'银灰',10)

def south_dormer(x,w,d,H):
    """Gabled cheek, a low pentagonal opening and an overhanging tile cap."""
    y=-d*.5-1.303
    e=w*.454
    knee=.901
    rise=e*.893
    sill=H+.207
    crown=sill+knee+rise
    back=min(.23,d*.5*(crown-H)/2.677-d*.5+.345)
    r=.388*e
    def arch(half,lip,haunch,top,b):
        return [(x-half,b,lip),(x+half,b,lip),(x+half,b,haunch),(x,b,top),(x-half,b,haunch)]
    a=arch(e,H+.049,sill+knee,crown,y)
    b=arch(e,H+.049,sill+knee,crown,y+.186)
    inner=arch(e-r,sill,sill+knee-.147,crown-r*1.377,y-.003)
    inside=[(X,y+.317,Z)for X,_,Z in inner]
    for q,s,m in [(a,b,'眷粉'),(a,inner,'眷台粉'),(inner,inside,'眷米')]:
        for j in range(5):
            quad(q[j-1],q[j],s[j],s[j-1],m)
    face(inside,'烟')
    # Narrow bars and a recessed fanlight set in from the fascia.
    for k in range(5):
        bar(inside[k-1],inside[k],.047,.051,'灰白')
    for k in (-1,1):
        t=x+(e-r)*k*.5
        box(t,y+.285,sill+.394,e-r-.036,.047,.707,'玻1')
        box(x+k*(e-r),y+.251,sill+.398,.039,.065,.789,'灰白')
        box(x+e*.904*k,(y+back)/2,sill+.363,e*.192,back-y,.994,'眷米')
    bar((x,y+.237,sill),(x,y+.237,inside[3][2]),.044,.073,'灰白')
    bar(inside[2],inside[4],.066,.063,'灰白')
    box(x,y-.026,sill-.079,w-.063,.28,.112,'眷楼朱')
    # Both valleys run into the principal south slope. No free-standing
    # rear wall above the main roof.
    for s in [-1,1]:
        X=x+s*e*1.036
        end=H+.207+knee
        lo=(X,y-.057,end+.021);hi=(x,y-.057,crown+.039)
        q=(X,back,end+.021);p=(x,back,crown+.039)
        if s>0:quad(lo,q,p,hi,'眷楼硬山')
        else:quad(lo,hi,p,q,'眷楼硬山')
        bar(lo,hi,.083,.119,'眷台粉')
        bar(lo,q,.125,.088,'眷楼朱')
    bar((x,y-.126,crown+.072),(x,back,crown+.072),.116,.101,'赤陶')

def rooftop_rows(w,d,H,g):
    # R302_001, Fang estate photographs 8 and 15. The two facing
    # half-balconies at the party line form a single run under the eaves.
    # The order of the pairs and trios along each row is estimated.
    span=(w-.689)/g
    W=(span-3.21)*.5
    ww=W-.382 if W<5 else min(W*.69,4.77)
    t=1.58+W*.5+(W-.243-ww)*.5
    half=span*.5-t
    for i in range(g+1):
        x=span*(i-g*.5)
        if i==0 or i==g:
            c=x+(half if i==0 else -half)
            n=2;step=ww*.5
        else:
            c=x
            n=3 if i%2 or span>19 else 2
            step=(2*half+ww-.109)/3.
        for k in range(n):
            south_dormer(c+(k+.5-n*.5)*step,step,d,H)
    # Parapets above the enclosed balconies, aligned to the lower modules.
    for i in range(g):
        x=span*(i+.5-g/2)
        for s in (-1,1):
            c=x+t*s
            box(c,-d*.5-.644,H+.019,ww+.121,1.647,.148,'眷台粉')
            box(c,-d*.5-1.394,H+.091,ww+.098,.147,.164,'眷台粉')

def cap(w,d,H,g,j):
    pitch=2.677
    row=j in (708,709,710,711)
    if row:rooftop_rows(w,d,H,g)
    gable(0,0,w+.421,d+.41,H,pitch,0,'眷米','眷楼硬山',True)
    for i in range(g):
        x=w*((i+.5)/g-.5)
        # Low transverse dormers, plastered architraves.
        for k in [-1,1]:
            X=x+k*w/g*.229;Y=-d*.5+1.087
            if not row:
                base(X,Y,H-.118,3.52,4.234,1.374,'眷瓷')
                gable(X,Y,4.777,3.884,H+1.232,1.038,pi/2,'眷瓷')
                window(X,Y-2.116,H+.546,1.86,.884,0,'band','白铝')
                for t in [-1,1]:box(X+t*1.413,Y-2.166,H+.502,.23,.259,1.387,'眷楼朱')
            # Old flues with sheet covers.
            for t in [-1,1]:
                A=X+t*1.539
                base(A,.797,H+2.171,.567,.524,1.166,'水泥沿')
                base(A,.798,H+3.337,.512,.493,.26,'烟')
                base(A,.798,H+3.597,.728,.691,.091,'铝边')
        if i%2==0 or j==707:
            collectors(x,w/g*.229-3.884*.5,d+.41,H,pitch)
    flush('红色坡屋面 · 老虎窗与排气筒')

def balcony(p,B,a,x,z,w,f,b,wall,openend=False):
    B(x,b*.475,z+.52,w,b+.036,1.047,wall)
    B(x,b*.46,z+1.904,w-.186,max(.109,b-.16),1.837,'烟')
    for m in [-1,1]:
        B(x+(w-.109)*.5*m,b*.521,z+1.87,.132,b-.065,1.827,'眷瓷')
    B(x,b,z+1.04,w+.038,.23,.094,'水泥沿')
    B(x,b*.487,z+2.801,w+.091,b+.21,.158,'灰白')
    if openend:
        for k in [-1,1]:
            B(x+k*(w*.5-.533),b+.041,z+.584,.869,.124,.633,'眷米')
        B(x,b+.032,z+1.829,w-.312,.111,1.544,'玄')
        window(*p(x,b+.022),z+1.806,1.751,1.459,a,'band','深铝')
        for k in (-1,1):B(x+k*w*.4,b+.145,z+1.067,.042,.195,.047,'白铝')
        B(x,b+.21,z+1.061,w,.043,.043,'白铝')
        for j in range(round(w/.147)):B(x+(j+.5-round(w/.147)/2)*.147,b+.208,z+1.216,.018,.037,.352,'灰白')
        B(x,b+.212,z+1.388,w,.04,.041,'白铝')
    else:
        window(*p(x,b-.014),z+1.866,w-.196,1.567,a,'band',choice(['白铝','灰白','铝窗']))
    if R.random()<.316:air(p,x+choice([-1,1])*(w/2-.733),b,z+.534,a)

def longface(x,y,w,n,g,a,j,mat):
    p,B=frames(x,y,a)
    H=n*2.871+.587
    back=a==pi
    for i in range(g):
        span=(w-.689)/g
        t=span*(i+.5-g/2)
        W=(span-3.21)*.5
        if back:
            entry(p,B,t,.407,a,footing=True)
            B(t,.18,H/2,2.562,.46,H,mat)
        else:
            B(t,.071,H/2,2.976,.194,H,'眷米')
        for k in [-1,1]:
            # Balcony or living room in a projecting pair, plus short return.
            q=t+(1.58+W/2)*k
            if back and j in (706,707):
                b=1.479
                for f in range(n):
                    balcony(p,B,a,q,.587+f*2.871,W-.215,f,b,'眷粉')
            elif back:
                B(q,.537,H/2,W-.357,1.16,H-.013,mat)
                for f in range(n):
                    z=.587+f*2.871
                    wt=W*.49
                    N=max(1,round(W/3.41))
                    for l in range(N):
                        st=q+(l+.5-N/2)*(W-.449)/N
                        window(*p(st,1.119),z+1.681,min(1.82,(W-.397)/N-.676),1.572,a,
                               'guard' if f<2 and j>700 else 'band','灰白',detail=2 if f<2 and j<=711 else 1)
                        if R.random()<.619:air(p,st-.226,1.123,z+.563,a)
                    if j in (709,710,711,708):
                        B(q-k*(W/2-.437),1.128,z+1.329,.535,.171,2.768,'眷红')
            else:
                b=1.338
                if j not in (706,707):
                    ww=W-.382 if W<5 else min(W*.69,4.77)
                    t0=q+k*(W-.243-ww)/2
                    for f in range(n):
                        z=.587+f*2.871
                        balcony(p,B,a,t0,z,ww,f,b,'眷台粉' if j in (708,709,710,711) else '眷粉',R.random()<.082)
                        if W-ww>1.86:
                            window(*p(q-k*.5*ww,0),z+1.745,W-ww-.65,1.641,a,'band','灰白',detail=1)
                else:
                    for f in range(n):
                        if not f and j==707 and -29.52<q+x<-5.49:continue
                        balcony(p,B,a,q,.587+f*2.871,W-.195,f,b,'眷粉')
            downpipe(p,B,t+span*.492*k,.104,.328,H-.29,.069,'烟',n)
        for f in range(n):
            if f==0 and (back or j==707 and -28.54<t+x<-5.687):continue
            z=.587+2.871*f
            window(*p(t,.412 if back else .17),z+(1.104 if back else 1.716),1.424 if back else 1.899,
                1.455,a,'band','灰白',detail=1)
            if not back and R.random()<.55:air(p,t-.491,.173,z+.556,a)
        if j in (706,707):B(t,.03,H*.5,3.06,.084,H,'眷墙')
    flush('街巷北面' if back else '南向挑台与窗')

def life_shop(y):
    # R252_047 shows a shallow fascia, recessed sliding doors and a roller blind.
    # x is relative to #707. The link with the old POI is uncertain.
    mat('门楣红','a20f2c',.341,.17)
    mat('店帘','80273d',.727,grain=(34,.117,.003))
    mat('商店灯','ffedd8',.341,.0,1.197)
    mat('店窗浅映','b8c5c3',.156,.32,coat=.398)
    with place('家属区 · 地大生活超市（位置推定）',-16.973,y-3.917)as ob:
        ob['定位依据']='2026 后勤 R252_047 证实店招与家属区。OSM node 6081415443 标为我的超市。未证实两店同址，暂按眷39南侧示意。'
        slab(0,1.877,.154,20.539,4.733,.203,'灰白')
        slab(0,-1.981,.105,23.783,3.799,.154,'旧步道')
        for t in [-4.216,4.216]:
            slab(t,-7.282,.099,3.203,6.931,.161,'旧步道')
        for t in [-13.551,12.259]:
            slab(t,-1.716,.101,6.183,3.334,.151,'旧步道')
        base(0,2.261,.125,20.177,3.501,3.017,'烟')
        base(0,1.475,3.091,20.311,2.955,.178,'水泥沿')
        for side in [-1,1]:
            base(side*10.087,1.937,.106,.233,4.024,3.106,'眷米')
            box(side*10.114,1.303,3.276,.186,2.948,.651,'门楣红')
            for q in [-6.077,-2.025,2.025,6.077]:
                m='玻1' if q<0 and side>0 else '烟'
                box(q,.255+side*.128,1.323,1.45,.074,1.977,m)
                if side>0:
                    for h in (.323,2.323):box(q,.294,h,1.54,.468,.056,'铝窗')
        for j in range(6):
            x=(j-2.5)*4.03
            base(x,.002,.106,.181,.244,3.103,'眷瓷')
        for j in range(-2,3):
            x=4.03*j
            box(x,.07,1.503,3.869,.142,2.766,'玻2' if j!=0 else '玻0')
            if j==-2:
                # The first bay in R252_047 has a pale backing and a single
                # glazed leaf with one pull, unlike the paired shop doors.
                box(x,-.012,1.273,3.807,.044,2.194,'店窗浅映')
                box(x,-.013,2.624,3.807,.041,.562,'银灰')
                box(x+.472,-.068,.272,.894,.069,.082,'亮钢')
                for h in (.89,1.368):bar((x+.101,-.026,h),(x+.101,-.192,h),.029,.031,'不锈钢')
                pole(x+.101,-.179,.813,.641,.021,'亮钢')
            if j in (-1,1):
                door(x,.059,.175,3.529,2.312,0,4,'亮钢')
                box(x,-.162,.171,1.286,.049,.147,'金黄')
            for k in range(5):
                t=x+(k-2)*.944
                base(t,-.044,.162,.042,.091,2.851,'亮钢')
            for k in [0,2.159,2.727]:
                box(x,-.076,.192+k,3.823,.087,.053,'铝窗')
            if abs(j)==1:
                # Door stickers fit between the pull bars, one per glass leaf.
                for i in range(4):
                    t=x+(i-1.5)*3.529/4+(-.049 if not i%2 else .049)
                    box(t,-.14,1.216,.557,.009,.124,'门楣红')
                    text('地大生活超市',t,-.147,1.212,.482,.062,'白字',0,.0017,spacing=1.217,bevel=.0002)
            elif j==-2:
                for i in range(4):
                    t=x+(i-1.5)*.944
                    box(t,-.044,1.216,.886,.025,.135,'门楣红')
                    text('地大生活超市',t,-.058,1.212,.578,.064,'白字',0,.002,spacing=1.362,bevel=.0002)
            else:
                box(x,-.102,1.216,3.821,.029,.142,'门楣红')
                for s in [-1,0,1]:
                    text('地大生活超市',x+s*1.281,-.119,1.212,.736,.071,'白字',0,.002,spacing=1.362,bevel=.0002)
            box(x,-.234,2.938,3.922,.452,.078,'店帘')
            rod((x-1.965,-.485,2.932),(x+1.965,-.485,2.932),.073,'店帘',12)
            for s in [-1,1]:
                t=x+1.832*s
                bar((t,-.108,2.757),(t,-.501,2.926),.04,.039,'亮钢')
            box(x,-.178,2.767,.648,.079,.053,'商店灯')
            for s in (-1,1):box(x+s*.224,-.178,2.844,.029,.036,.155,'铝窗')
        box(0,-.125,3.377,20.414,.318,.892,'门楣红')
        box(0,-.309,3.781,20.524,.241,.103,'店帘')
        text('地大生活超市',0,-.364,3.348,9.606,.663,'亮钢',0,.077,spacing=1.847,bevel=.005)
        for x in [-10.47,-7.892,-5.184,-.097,5.265,7.992,10.501]:
            y=-2.734
            pole(x,y,.094,.129,.199,'石板')
            blob(x,y,.411,.296,.296,.296,'花岗灰',22,13)
            pole(x,y,.37,.097,.299,'金黄',22)
        flush('卷帘、门头与街角石墩')
        for x in [-7.623,0,7.623]:practical('生活超市',(x,-.294,2.619),79)

def medium(j,no,n,g,corner=False):
    X,Y,w,d=loc(j)
    if j==707:Y=-86.755;d=20.548
    if j==706:Y=-47.118;d=18.012
    w-=.669;d-=2.604
    H=.587+n*2.871
    mat='眷米' if j>=708 else '眷墙'
    ang={706:-.011,707:.006,708:-.005,709:.001,710:-.003,711:-.0011}.get(j,-.005)
    with place('眷%d楼'%no+(' · 东端折翼' if corner else ''),X,Y,ang,way=j) as root:
        root['推定层数']=n
        if j in (708,709,710,711):
            root['南坡说明']='参考航拍与房天下院落旧照，恢复成对及三联尖窗、粉色挑台。窗数、顺序、修缮状态为推测。'
        base(0,0,-.214,w,d,H+.203,mat)
        base(0,0,-.242,w+.142,d+.13,1.015,'墙脚')
        slab(0,0,H,w+.196,d+.201,.166,'水泥沿')
        if corner:
            dx=17.706;dy=(10.17 if j==707 else 3.116)
            x=(w-dx)/2;y=-(d+dy)*.5
            base(x,y,-.166,dx,dy+.102,H+.154,mat)
            slab(x,y,H+.004,dx+.112,dy+.153,.15,'水泥沿')
            gable(x,y+1.112,dx+.406,dy+2.372,H,1.871,0,mat)
            longface(x,y-dy*.5,dx,n,1,0,j,mat)
        flush('主体与基座')
        cap(w,d,H,g,j)
        longface(0,d/2,w,n,g,pi,j,mat)
        cut=17.814 if corner else 0
        longface(-cut*.5,-d/2,w-cut,n,g-int(corner),0,j,mat)
        for k in [-1,1]:
            a=k*pi*.5;p,B=frames(w*k*.5,0,a)
            home_number(no,*p(-d*.267,.016),a,5.146)
            for f in range(n):
                if j in (706,707,1002,1001):
                    window(*p(.447,.009),.58+(f+.6)*2.871,1.674,1.537,a,detail=0)
                if corner and k>0 and j==707:
                    for s in [-1,1]:
                        window(*p(y+s*1.954,.012),.587+(f+.611)*2.871,1.882,1.514,a,detail=1)
            for s in [-1,1]:downpipe(p,B,(d/2-.069)*s,.092,.147,H,.069,'银灰',n)
        slab(0,0,.067,w+1.675,d+4.765,.147,'旧步道')
        if j==707:
            flush('转角与楼牌')
            life_shop(-d/2)

def short(j,no,n,g):
    X,Y,w,d=loc(j);w-=.491;d-=1.771
    H=.583+n*2.871
    with place('眷%d楼'%no,X,Y,way=j):
        base(0,0,-.205,w,d,H+.189,'眷楼砖')
        base(0,0,-.22,w+.086,d+.082,1.072,'墙脚')
        terrace(w,d,H,g,'西褐')
        home_number(no,w/2,-d*.22,pi/2)
        for k in [-1,1]:
            a=pi if k==1 else 0
            p,B=frames(0,k*d/2,a)
            for i in range(g):
                left=((i+.5)/g-.5)*w
                step=(w-.781)/g/5
                if k==1:
                    B(left,.114,1.447,2.428,.292,2.894,'眷米')
                    entry(p,B,left,.26,a,footing=True)
                for r in [-2,-1,0,1,2]:
                    q=left+step*r
                    for f in range(n):
                        z=.583+2.871*f
                        if r==0 and not f and k==1:continue
                        if r in [-1,1] and k<0:
                            balcony(p,B,a,q,z,step-.073,f,1.023,'眷米')
                        else:
                            window(*p(q,0),z+1.757,step*.558,1.543,a,'band',detail=0)
                            if R.random()<.494:air(p,q+.335,0,z+.484,a)
                downpipe(p,B,left+step*2.339,.131,.222,H,.056,'铝边',n)
            flush('砖墙 · 单元楼道与阳台')
        slab(0,0,.061,w+1.438,d+3.467,.13,'旧步道')

# Front elevations of the western L-shaped estate. A01 includes
# the link between 46 and 47, marked 1A. The OSM polygons meet along
# individual edges, not necessarily along the full sides of the blocks.
towers={1663:('眷46楼',21),1664:('1A楼',5),1665:('眷47楼',18),
        1668:('眷48楼',16),1669:('眷49楼',22)}

def storey(j):
    return 3.294 if j==1664 else 2.764

def cornice(j):
    return storey(j)*towers[j][1]+.721

def blocked(j,x,y):
    hits=[t for t in towers if t!=j and inside(x,y,ways[t][2])]
    return max((cornice(t)+1.101 for t in hits),default=0.)

# Seen obliquely across the courtyard. The window rhythm and warm
# off-white piers are based on R302_001. Blinds, curtain colours,
# guards and relative lightness of individual panes are conjectural.
def occupied_window(p,B,t,b,z,w,a,balcony,unit):
    # Keep all previous choices of glass, AC and apartment placement.
    window(*p(t,b),z,w,1.575,a,'band','铝窗',detail=1)
    for k in (-1,1):
        B(t+k*(w*.5+.053),b+.089,z,.105,.181,1.74,'白涂层' if balcony else '眷瓷')
    B(t,b+.103,z+.829,w+.229,.277,.104,'眷瓷')
    if unit.random()<.72:
        m=unit.choice(['西院棉','西院纱','西院青','西院旧','西院褐','西院青','西院纱'])
        if unit.random()<.35:
            drop=unit.uniform(.27,1.294)
            B(t,b+.065,z+.732-drop*.5,w-.143,.009,drop,m)
            B(t,b+.067,z+.749-drop,w-.141,.011,.019,'灰白')
        else:
            for k in (-1,1):
                cut=unit.uniform(.089,.449)*(w-.14)
                xx=t+k*((w-.14)*.5-cut*.5)
                B(xx,b+.064,z-.061,cut,.007,1.299,m)
                B(xx-k*(cut*.5-.031),b+.07,z-.058,.049,.008,1.298,'西院褐')
    if balcony and unit.random()<.24:
        # Steel clothes rails above the waist panel of a closed loggia.
        for k in (-1,1):B(t+k*w*.427,b+.201,z-.525,.036,.401,.051,'铝窗')
        B(t,b+.378,z-.49,w*.913,.042,.043,'铝边')
    if unit.random()<.143:
        B(t,b+.164,z+.798,w+.226,.351,.057,unit.choice(['灰白','铅灰','银灰']))

def grove_west():
    # The silhouette in the oblique view gives weak information here.
    # Small planted edges along the two unbuilt strips, kept out of lanes.
    seed('西院 · 四组树池')
    collection('06 · 植物/眷楼巷间/西院')
    for x,start,steps,r in [(-597.36,-65.28,6,.704),(-587.16,-63.22,4,.745),(-549.163,-70.99,5,.709),(-597.44,-118.38,3,.69)]:
        for j in range(steps):
            y=start-j*6.82
            xx=x+u(-.157,.157)
            if abs(x+549.163)<.01 and j in (2,4):continue
            if abs(x+587.16)<.01 and j==1:continue
            slab(xx,y,.139,1.382,2.81,.174,'水泥沿')
            slab(xx,y,.15,1.219,2.638,.025,'西院土')
            tree(choice(['银杏','国槐','毛白杨','白蜡']),xx,y,u(7.382,10.831),r,z=.118,lod=1)
            for k in (-1,1):shrub(xx,y+.879*k,r*.56,z=.142,color=choice(['gold','green','green']))
    flush('西院 · 树池')

def tower(j,name,n):
    import random as field_random
    unit=field_random.Random(5702+j)
    X,Y,w,d=loc(j)
    pts=[(x-X,y-Y) for x,y in ways[j][2]]
    H=cornice(j)
    with place(name,X,Y,way=j) as root:
        root['层数 · 含推估']=n
        root['依据']='A01、R302_001。46、48、49 采用 OSM 层数，47 与 1A 推估。标准层按远摄窗列节距近似。'
        p=extrude(pts,-.174,H+.163,'眷瓷')
        extrude(pts,H-.116,.119,'屋面')
        extrude(pts,-.104,1.202,'办公基墙')
        labels=[]
        for (x,y),(ex,ey) in zip(p,p[1:]):
            L=hypot(ex-x,ey-y)
            if L<.5:continue
            a=atan2(ey-y,ex-x)
            pp,B=frames((x+ex)*.5,(y+ey)*.5,a)
            def top(t,u=.177):
                xx,yy=pp(t,u)
                return blocked(j,xx+X,yy+Y)
            if top(0)<H:
                B(0,0,H+.376,L+.196,.274,.794,'眷瓷')
                B(0,0,H+.837,L+.212,.334,.148,'水泥沿')
            N=int(L/3.086)
            if not N:continue
            limit=[max(top((i+u-N/2)*L/N) for u in (.089,.5,.911)) for i in range(N)]
            for i in range(N):
                t=((i+.5)/N-.5)*L
                isbal=(N>=4 and i%4 in [1,2] and j!=1664)
                central=i==N//2 and N>=6
                b=.991 if isbal else (.046 if not central else .7)
                wid=(L-.674)/N
                low=limit[i]
                if low>H-.3:continue
                entry_bay=central and sin(a)>.5 and low==0 and not top(t,b+1.81)
                # Project to the window plane b and bed the back into the
                # main wall. Both the sill and spandrel meet this face.
                B(t,(b-.032)*.5,(H+low)*.5,wid-.083,b+.032,H-low-.04,'灰粉刷' if central else '眷瓷')
                if entry_bay:entry(pp,B,t,b,a,footing=True)
                if j!=1664 and not low and not isbal and not top(t,b+1.61):
                    score=(entry_bay*6+sin(a)*2.4+cos(a)+N*.043-abs(t)*.051)
                    labels.append((score,*pp(t,b),a))
                for f in range(n):
                    if not f and entry_bay:continue
                    z=.719+storey(j)*f
                    if z<low+.112:continue
                    occupied_window(pp,B,t,b,z+1.684,wid*(.763 if isbal or j==1664 else .561),a,isbal,unit)
                    if isbal:
                        B(t,b+.022,z+.466,wid-.061,.061,.85,'白涂层' if not central else '水泥沿')
                    elif R.random()<.288 and f!=3:air(pp,t+.282,b,z+.548,a,1)
                    if f%5==0:B(t,b+.033,z+.049,wid,.236,.109,'水泥沿')
            flush('西院 · 转角封窗与立面')
        if labels:
            _,x0,y0,a=max(labels)
            home_number(name.replace('眷','').replace('楼',''),x0,y0,a,3*storey(j)+1.064)
        if j==1664:
            for s in [-1,1]:
                for k in range(3):
                    base(6.781*s,11.376*(k-1),H,1.173,.961,.837,'铝窗')
            flush('1A · 低排风口')
            return
        base(0,1.35,H,8.643,7.345,3.433,'眷瓷')
        base(0,1.35,H+3.433,9.12,7.831,.216,'银灰')
        for k in [-1,1]:
            grille(k*2.571,-2.321,H+2.091,2.386,1.615,10)
            put(units['hvac2'],(k*5.711,5.697,H))
            bar((k*3,2,H+3.583),(k*3,2,H+6.713),.058,.058,'铝边')
        flush('高层 · 设备间')

def parking():
    # Car bays follow the OSM access aisles. Keep the through streets clear.
    for x,y,w,d in [(-569.427,-83.048,35.674,39.812),(-540.741,-90.449,15.653,46.634),
                     (-570.5,-116.8,37.33,16.736),(-542,-122,21.15,14.334)]:
        slab(x,y,.036,w,d,.085,'灰面')
    for i,y in enumerate([-66.552,-79.49,-86.83,-98.198]):
        lots.parking(-570.667,y,12,pi*(i%2),z=.038,p=.864,d=5.14)
    for y in [-72.19,-79.61,-89.434,-94.576,-103.25,-108.766,-118.396,-123.436]:
        lots.parking(-540.973,y,5,pi*(y%2>.81),z=.038,d=4.934)
    with_shed=loc(1670)
    x,y,w,d=with_shed
    # Coordinates are world space here, including deferred cycles.
    shed(x+.32,y,w-2.364,pi,d-.23,'铝边',.041)
    flush('院内车棚与停车线')
    for x,y,w,d in [(-480.517,-41.417,39.983,5.447),(-492.274,-78.144,37.12,5.222),
                    (-486.273,-114.765,42.91,5.297),(-382.227,-60.111,93.316,4.528),
                    (-384.739,-102.61,104.041,5.324),(-296.28,-62.42,44.633,4.694)]:
        slab(x,y,.095,w,d,.142,'旧步道')
        for s in [-1,1]:box(x,y+(d/2-.056)*s,.094,w,.117,.128,'水泥沿')
        if x<-425:lots.cycles(x,y,round(w*.899),z=.098,density=.73)
        else:
            lots.cycles(x+w*.299,y,round(w*.508),z=.101)
            lots.parking(x-w*.206,y,round(w*.175),0,d=4.664,z=.098)
    # Clothes lines and metal enclosures on the north edge of 眷43.
    slab(-48.284,-109.145,.141,44.233,3.183,.165,'旧步道')
    for i in range(7):
        x=-67.12+3.687*i
        for k in [-1,1]:
            pole(x+1.648*k,-109.178,.147,1.881,.029,'亮钢')
            box(x+k*1.648,-109.174,.219,.212,1.123,.139,'裸砼')
            rod((x+k*1.648,-109.764,1.948),(x+k*1.648,-108.588,1.948),.031,'铝边')
        for s in [-1,1]:rod((x-1.717,-109.178+s*.486,1.923),(x+1.717,-109.178+s*.486,1.923),.038,'不锈钢')
        if i in (1,2,4,6):
            y=-108.692
            for s in [-1,1]:
                t=x+s*.696;h=u(.658,1.237)
                m=choice(['眷瓷','眷米','白字','灰蓝','石灰'])
                for k in range(16):
                    x0=t+(k-8)*.068
                    def pt(x,t):return (x,y+.033*sin(x*35)+.087*t,1.956-t*h+.013*cos(27*x)*t)
                    quad(pt(x0,0),pt(x0+.068,0),pt(x0+.068,1),pt(x0,1),m)
    lots.cycles(-36.536,-109.264,12,pi,z=.146)
    flush('住宅巷道与晾衣架')
    collection('06 · 植物/眷楼巷间')
    for x,y,n,s in [(-581,-54.312,8,6.892),(-570,-125.34,5,7.11),(-514,-73.448,9,6.91),
            (-511,-108.645,9,7.272),(-516,-47.151,9,7.452),(-437,-70.34,15,7.139),
            (-435,-94.968,14,7.442),(-438,-35.174,14,7.384),(-317,-69.213,9,6.834),(-317,-104.239,7,6.65),
            (-267,-145.111,31,8.327)]:
        for k in range(n):
            xx=x+k*s+u(-.66,.66)
            if yy_clear(xx,y):tree(choice(['银杏','毛白杨','国槐','白蜡','悬铃木']),xx,y+u(-.621,.642),u(7.238,13.614),.814,lod=1)
        if y<-144:continue
        for i in range(n//2):shrub(x+u(0,s*(n-1)),y+u(-.814,.81),u(.412,1.033),color=choice(['green','green','gold']))
def yy_clear(x,y):
    return not (-296.175-1.827<x<-296.175+1.827 and -109<y<-100 or -304.421-1.836<x<-304.421+1.836 and -109<y<-100 or -293<x<-279 and y<-141 or -494<x<-486 and y>-53)
def build():
    seed('眷楼南区')
    prepare();sport.init()
    for name,c in [('西院棉','b7a89b'),('西院纱','a7a4a2'),('西院青','748789'),('西院旧','948979'),('西院褐','5f5651'),('西院土','5e503e')]:
        mat(name,c,.779,grain=(10.815,.235,.0041))
    mat('眷台粉','d8957e',.682,grain=(4.671,.479,.0095))
    collection('09 · 社区与配套/体育馆西南 · 眷38至43楼')
    for j,no,n,g in [(706,38,6,4),(707,39,6,4),(708,40,6,2),(709,41,6,5),(710,42,6,6),(711,43,6,4)]:
        medium(j,no,n,g,j<708)
    collection('09 · 社区与配套/西南片 · 眷16至19、33、34、37楼')
    for j,no,n,g in [(1000,33,5,7),(1001,34,6,7),(1002,37,6,7)]:medium(j,no,n,g)
    for j,no in zip(range(720,724),range(16,20)):short(j,no,5,4)
    collection('09 · 社区与配套/西院 · 眷46至49与1A楼')
    for j,(name,n) in towers.items():
        seed(name)
        tower(j,name,n)
    seed('西院停车')
    collection('00 · 地形与街道/西院 · 巷弄')
    parking()
    grove_west()
