"""中国地质图书馆，两翼与退台。长度为局部米制，正立面的墙角为 y=0。

查图索引 A01，P067–071，P103–105，P111–113，R302_001，R708_008，R815_002..005。
A01 和各视图支持两翼不同的开洞方式。未见的一段北墙按西北角窗组延续。
"""
from craft import *
from school import frames
from materials import mat
from lighting import practical

W=30.77
A=10.472
H=21.188
L=5.19
# South wing, back set-in and north-east reading room.
west=-23.126
east=23.142
N=50.294
joint=20.538
ledge=19.268
# Active glazing starts inside the reveals. Keep wall returns solid even
# when viewed along the facade from the eastern and western courtyards.
def panel(X,Y,a,width,z,Z,cuts,m,project=.357,inner=-.089):
    point,B=frames(X,Y,a)
    low=-width/2
    for center,w,h0,h1 in sorted(cuts):
        left=center-w/2
        assert left>=low-.001 and z<=h0<h1<=Z,(center,w,h0,h1,left,low,z,Z)
        for u0,u1,v0,v1 in ((low,left,z,Z),(left,left+w,z,h0),(left,left+w,h1,Z)):
            if min(u1-u0,v1-v0)>.0001:
                B((u0+u1)/2,(project+inner)*.5,(v0+v1)/2,u1-u0,project-inner,v1-v0,m)
        low=left+w
    if low<width/2:
        B((low+width/2)*.5,(project+inner)*.5,(z+Z)/2,width/2-low,project-inner,Z-z,m)

def pane(x,y,a,b,t,z,Z,w,shade=False,solid=True,slit=False):
    p,B=frames(x,y,a)
    h=Z-z
    B(t,b+.007,(Z+z)/2,w+.034,.057,h+.055,'玄')
    m=choice(['烟灰玻璃','玻4','玻2','玻2','玻4','隔光玻璃','玻7'])
    if R.random()<.068:m=choice(['亮0','亮1','亮3'])
    # Reading rooms share lights in groups along each facade.
    bay=int((x+cos(a)*t+1.47*y+sin(a)*t)/5.286)
    if (bay*61+int(z/3.82)*17)%23<6:m='亮1' if bay%3 else '亮0'
    B(t,b+.052,(z+Z)/2,w-.034,.039,h-.05,m)
    E=Z-min(.684,h*.339)
    for v in [z+.03,Z-.03,E]:
        B(t,b+.086,v,w,.081,.063,'深铝')
    for s in (-1,1):B(t+s*(w-.053)*.5,b+.086,(z+Z)/2,.054,.079,h,'深铝')
    if not slit and w>.96:
        B(t+.01,b+.083,(z+E)/2,.042,.067,E-z,'铅灰')
    if shade:
        B(t,b+.14,E,w,.123,.082,'深铝')
        B(t,b+.206,E+.013,.289,.034,.029,'铝窗')
    if solid:
        B(t,.243,z-.017,w+.13,.404,.051,'石板')
        B(t,.408,z-.038,w+.139,.117,.071,'石灰')
        B(t,.443,z-.078,w+.053,.052,.027,'灰白')

def band(x,y,a,width,z=H,bottom=True):
    p,B=frames(x,y,a)
    if bottom:
        B(0,.176,L-.137,width+.07,.601,.161,'褐花岗岩')
        B(0,.204,L-.028,width+.134,.673,.091,'深石')
    B(0,.129,z-.106,width+.068,.51,.168,'馆墙')
    B(0,.137,z-.016,width+.122,.581,.066,'灰白')

def front(s,wing=None):
    # P067b / P069b. In each wing the window groups are 2, 3, 3.
    a=0
    w=W-A
    X=s*(W+A)*.5
    Y=.353
    p,B=frames(X,Y,a)
    def axis(x):return s*(x-A-w*.5)
    q=[12.377,14.281,17.032,19.216,21.388,24.219,26.386,28.59]
    pts=[axis(x) for x in q]
    cuts=[]
    for j in range(4):
        z=L+.054 if j==0 else 5.739+j*3.832
        Z=7.839+j*3.832
        for t in pts:
            cuts.append((j,t,1.315,z,Z))
    for j in range(4):
        panel(X,Y,a,w,L+j*3.832,L+(j+1)*3.832,
            [(t,b,z,Z) for k,t,b,z,Z in cuts if k==j],'馆墙')
    panel(X,Y,a,w,L+4*3.832,H,[],'馆墙')
    if wing is None:
        for j,t,b,z,Z in cuts:pane(X,Y,a,.015,t,z,Z,b,j==2,j>0)
    else:
        wing(s,X,Y,cuts)
    for j,(x,x1) in enumerate(zip(q,q[1:])):
        for dx in ((-.413,.413) if j in (1,4) else (0,)):
            t=axis((x+x1)*.5+dx)
            B(t,.394,(H+L)*.5,.118,.154,H-L-.153,'素石')
            B(t+s*.051,.46,(H+L)*.5,.04,.045,H-L-.185,'门石')
    side=[(axis(x),1.227,.973,3.66) for x in q[2:]]
    panel(X,Y,a,w,.014,L,side,'褐花岗岩',.425)
    for t,b,z,Z in side:pane(X,Y,a,.051,t,z,Z,b,False,False)
    band(X,Y,a,w)
    # narrow granite border at the external return
    B(s*(w*.5-.056),.397,2.578,.211,.172,5.16,'褐花岗岩')
    B(s*(w*.5-.086),.358,13.146,.177,.121,15.941,'馆墙')
    # Two support tabs and a small articulated mounting arm.
    rod((*p(s*(w*.5-.37),.423),3.995),(*p(s*(w*.5-.064),.797),4.124),.024,'亮钢')
    rod((*p(s*(w*.5-.064),.797),4.124),(*p(s*(w*.5-.064),.797),3.877),.026,'铝边')
    blob(*p(s*(w*.5-.064),.797),3.859,.091,.092,.076,'白铝',10,6,.005)
    flush('南翼 · 三组凹窗和花岗岩裙墙')

def canopy(x,y,Z,s,open_sky):
    """Bow-shaped screen with an elliptical opening, exposed soffit."""
    # A solid segment where it meets the wall, an elliptical opening outboard.
    r=1.211 if open_sky else 1.189
    b=.341 if open_sky else .846
    def at(t,g,z):
        return x+s*(.343+(b+.69*g)*cos(t)),y+r*sin(t),z
    z=Z-(.426 if open_sky else .826)
    m='素石' if open_sky else '褐花岗岩'
    if open_sky:
        # Match a D-shaped outer curve to an interior ellipse. Both wind
        # anticlockwise when viewed from above on the east side.
        out=[]
        for i in range(25):out.append(at(-pi/2+i*pi/24,1,Z)[:2])
        for i in range(1,25):out.append((x+s*.343,y+r*cos(i*pi/25)))
        n=len(out)
        ctr=x+s*.768
        hole=[]
        for X,Y in out:
            t=atan2(Y-y,s*(X-ctr))
            h=1/sqrt((cos(t)/.389)**2+(sin(t)/.947)**2)
            hole.append((ctr+s*h*cos(t),y+h*sin(t)))
        # Shared perimeter vertices keep the slot closed in edit mode.
        points=[(*pt,h) for h in (z,Z)for ring in (out,hole)for pt in ring]
        skin=[];lining=[]
        for j in range(n):
            k=(j+1)%n
            u,v=(j,k) if s>0 else (k,j)
            skin.extend([(2*n+u,2*n+v,3*n+v,3*n+u),(u,n+u,n+v,v),(u,v,2*n+v,2*n+u)])
            lining.append((n+u,3*n+u,3*n+v,n+v))
        mesh(points,skin+lining,m)
        slots[-n:]=[indices.setdefault('门石',len(indices))]*n
    else:
        extrude([at(-pi/2+i*pi/30,1,Z)[:2] for i in range(31)],z,Z-z,m)
        for dy in (-.424,.424):
            pole(x+s*.944,y+dy,z-.031,.041,.118,'铝窗',15)
            pole(x+s*.944,y+dy,z-.036,.015,.091,'冷灯',12)

def flight(x,y,a,w,sign):
    """Side access and glass double door, P104 and 112."""
    p,B=frames(x,y,a)
    B(0,.584,.388,w,1.341,.688,'石板')
    door(*p(0,.041),.74,1.78,2.795,a,2,'铅灰')
    steps(*p(0,1.246),.136,w,4,.329,.151,a,hand=False)
    for d in [-1,1]:
        B(d*(w*.5+.127),1.419,.433,.29,2.426,.772,'褐花岗岩')
        B(d*(w*.5+.127),1.413,.843,.31,2.483,.067,'灰面')
    B(-.647,.277,2.226,.496,.026,.133,'深蓝漆')
    for j in range(6):B(-.811+j*.065,.293,2.219,.038,.013,.061,'白字')
    if sign:practical('图书馆 · 侧门',(*p(0,.977),3.392),84,aim=(*p(0,1.592),1.117),spread=112,range_m=7.1)

def flank(s,curtain):
    # The stairwells do not mirror one another. P112 shows an additional
    # vertical glazed slot on the side facing the administration building.
    a=pi/2*s
    x=s*(W-.35)
    q=ledge*.5
    p,B=frames(x,q,a)
    t=lambda y:s*(y-q)
    entry=12.291
    windows=[(1.093,.744),(5.583,.796),(6.817,.796)]
    if s<0:windows=windows[1:]
    low=[(t(y),w,1.061,3.605) for y,w in windows]+[(t(entry),2.077,.628,3.728)]
    panel(x,q,a,ledge-.207,.0,L,low,'褐花岗岩',.416)
    for u0,w,z,Z in low[:-1]:pane(x,q,a,.031,u0,z,Z,w,False,False,True)
    flight(x,entry,a,3.221,True)
    canopy(x,entry,4.388,s,False)
    for j in range(4):
        z=L+.031 if j==0 else L+j*3.832+.461
        Z=L+j*3.832+2.561
        holes=[(t(y),g,z,Z) for y,g in windows]+[(t(entry),1.296,z,Z)]
        panel(x,q,a,ledge-.207,L+j*3.832,L+(j+1)*3.832,holes,'馆墙')
        for v,w,z,Z in holes:pane(x,q,a,.031,v,z,Z,w,j>1,False,w<1)
        canopy(x,entry,Z+.414,s,True)
    panel(x,q,a,ledge-.207,L+4*3.832,H,[],'馆墙')
    for y in (4.759,8.603,15.389):
        B(t(y),.363,(H+L)/2,.059,.053,H-L,'门石')
    B(t(.132),.199,H/2,.282,.339,H,'馆墙')
    B(t(.113),.231,L/2,.293,.376,L,'褐花岗岩')
    band(x,q,a,ledge)
    flush(('东' if s>0 else '西')+'侧 · 石门楣和透空半圆窗檐')
    # Fan-shaped return of the full-height blue stair window.
    for pos in ([ledge+.412] if s>0 else [3.084,ledge+.46]):
        X=x+s*.573
        for j in range(8):
            def at(k,z):
                t=-pi*.5+k*pi/8
                return X+s*.633*cos(t),pos+.773*sin(t),z
            for v in range(13):
                z=1.132+v*1.559;Z=z+1.559
                quad(at(j,z),at(j+1,z),at(j+1,Z),at(j,Z),'翠玻' if j%3!=1 else '隔光玻璃')
                rod(at(j,z),at(j+1,z),.035,'铝边',6)
            rod(at(j,1.125),at(j,21.434),.026,'深铝',6)
        for r in [-1,1]:box(X-s*.377,pos+r*.752,11.215,.771,.066,20.483,'铅灰')
        pole(X,pos,.026,1.11,.795,'褐花岗岩',21)
        pole(X,pos,21.381,.097,.782,'铝窗',21)
    B(t(ledge+.05),.175,10.624,.268,.403,21.222,'馆墙')
    flush('转角蓝玻璃 · 采光竖井')

def regular(x,y,a,w,n,nfloor=4,height=H,doorway=False,allground=False):
    end=w/2
    p,B=frames(x,y,a)
    pitch=(w-.306)/n
    row=[pitch*(i+.5-n*.5) for i in range(n)]
    cuts=[]
    for j,t in enumerate(row):
        if doorway and j==n//2:cuts.append((t,2.373,.553,3.533))
        elif allground or j%4!=3:cuts.append((t,min(1.708,pitch*.617),1.177,3.488))
    panel(x,y,a,w,.0,L,cuts,'褐花岗岩')
    for t,W1,z,Z in cuts:
        if W1>2:flight(*p(t,0),a,2.593,False)
        else:pane(x,y,a,.011,t,z,Z,W1,False,False)
    dz=(height-L-.212)/nfloor
    for j in range(nfloor):
        z0=L+dz*j
        z=z0+(.107 if j==0 else .737);Z=z0+dz-.958
        cuts=[(t,min(1.578,pitch*.6),z,Z) for t in row]
        panel(x,y,a,w,z0,z0+dz,cuts,'馆墙')
        for t,g,z,Z in cuts:pane(x,y,a,.018,t,z,Z,g,j==0,False)
    panel(x,y,a,w,height-.212,height,[],'馆墙')
    band(x,y,a,w,height)

def stacks():
    # P113b and P112r. Five recessed slots on the long western face;
    # compare the short windows on the north return. No glass fins here.
    X=west+.37
    end=32.186
    a=-pi/2
    front=joint+.14
    w=end-front
    regular(X,(front+end)/2,a,w,3,4,H,True)
    p,B=frames(X,end,a)
    for i in [0,1]:
        t=-(i*5.386+.278)
        for j in range(17):B(t+j*.064,.462,12.905,.035,.449,15.591,'铅灰')
    w=N-end
    p,B=frames(X,N,a)
    B(w*.5,.104,L*.5,w,.576,L,'褐花岗岩')
    # The raised ribs terminate above the granite base. Each slit is
    # on the north-facing edge of its recess, as in P113.
    last=0
    for i,slot in enumerate([3.416,6.344,9.332,12.314,15.294]):
        g=.891
        B((last+slot-g*.5)*.5,.509,(H+L)/2,slot-g*.5-last,1.314,H-L,'馆墙')
        for k in range(4):
            z=L+k*3.973
            B(slot,.343,z+1.924,g+.038,.667,3.976,'馆墙')
            B(slot,.679,z+1.861,g,.056,2.781,'石灰')
            B(slot,.716,z+1.947,g-.127,.037,2.597,'玻4' if i%3 else '玻7')
            B(slot,.739,z+2.313,g-.09,.058,.063,'深铝')
        last=slot+g*.5
    B((last+w)/2,.547,(H+L)*.5,w-last,1.256,H-L,'馆墙')
    B(w*.5,.37,L+.189,w-.018,.846,.418,'素石')
    B(w*.5,.426,H-.128,w,1.516,.252,'馆墙')
    for v in (12.463,14.201,16.091):
        window(*p(v,.473),2.789,.882,2.27,a,'slit','深铝',detail=1,embed=.12)
    flush('西库 · 五列深竖缝及百叶')

def stepped(curtain):
    # A01 outline. South face of the northeast projection and the
    # sheltered passage below it are seen in P104f and P105b.
    for s in [-1,1]:
        facepoint=s*(W+east)*.5
        width=W-east+.397
        regular(facepoint,joint-.302,pi,width,2,4,H)
    bottom=34.354
    c=(bottom+joint)*.5
    # Upper storeys of the side gallery terminate one storey below the eave.
    regular(east-.35,c,pi/2,bottom-joint+.237,4,3,17.341,True,True)
    p,B=frames(east-.35,c,pi/2)
    B(1.731,1.842,4.01,4.674,3.348,.202,'石板')
    for i in range(8):B(i*.597-.355,1.977,4.168,.096,3.424,.169,'银灰')
    for i in (-.226,3.731):
        rod((*p(i,.469),6.651),(*p(i,3.413),4.132),.062,'铝边')
    # Corner module and the shallow eastern elevation. Its roof carries
    # a white room with a low sheet-metal gable (R302_001).
    top=47.129
    regular((W+east)/2,bottom+.362,0,W-east+.631,2,3,17.334,False,True)
    regular(W-.348,(bottom+top)/2,pi/2,top-bottom-.378,2,3,17.334)
    regular((W+.318)/2,top-.337,pi,W+.167,8,3,17.334)
    regular(.277,(top+N)*.5,pi/2,N-top+.299,1,4,H)
    regular(west*.5-.237,N-.373,pi,-west+1.167,8,4,H)
    flush('后廊 · 东北角、小门和北侧窗列')

def attic():
    # The view in R302_001 is shallow and partly obscured by treetops.
    # Use it for relative heights and outlines, not service specifications.
    z=H-.516
    for x,w,y,d in [(0,2*W-.598,12.354,15.847),(-20.608,19.689,2.348,4.169),
                    (20.608,19.689,2.348,4.169),(3.631,7.192,26.264,11.937),
                    (-11.481,22.94,35.161,29.746)]:
        slab(x,y,z,w,d,.176,'屋面')
    # Lower eastern step; a room with a pale sheet-metal roof.
    e=17.035
    for x,y,w,d in [(14.962,40.648,30.76,12.302),(14.863,27.503,15.973,13.981)]:
        slab(x,y,e,w,d,.155,'屋面')
    for x,y,h,w,d in [(16.439,17.18,6.339,6.023,5.377),
                       (11.302,14.938,3.213,4.348,6.922),
                       (-14.747,30.981,3.339,14.924,10.182)]:
        base(x,y,z-.065,w,d,h+.065,'馆墙')
        slab(x,y,z+h+.057,w+.284,d+.295,.214,'灰面')
        slab(x,y,z+h+.079,w-.117,d-.118,.04,'屋面')
        for i in (-1,1):
            box(x+w*.5*i,y,z+h+.121,.198,d+.091,.297,'灰白')
            box(x,y+i*d*.5,z+h+.121,w+.089,.194,.293,'灰白')
        n=4 if x<0 else 1
        for i in range(n):
            window(x+(i+.5-n*.5)*3.561,y-d*.5,z+h-.972,
                   1.897 if n>1 else .871,1.032 if n>1 else .658,0,'slit','深铝',detail=1)
        if x<0:
            for i in range(4):window(x+w*.5,y-3.6+i*2.227,z+2.381,1.029,1.575,pi/2,'slit','深铝',detail=1)
    # R815_005. Estimate the span from the 8 x 8 squares on the plan.
    # The cross bars and tint are a reconstruction, not a construction detail.
    box(-.136,24.911,z+.132,14.075,14.413,.433,'深石')
    glass='隔光玻璃'
    for i in range(9):
        for j in range(9):
            X,Y=(i-4)*1.726-.136,(j-4)*1.769+24.911
            if i!=8:box(X+.863,Y,z+.423,1.732,.106,.198,'铝边')
            if j!=8:box(X,Y+.8845,z+.423,.101,1.778,.198,'铝边')
            if i==8 or j==8:continue
            box(X+.863,Y+.8845,z+.369,1.721,1.754,.056,glass)
            for k in [0,1]:
                strip(X,Y+k*1.769,X+1.726,Y+(1-k)*1.769,z+.408,.047,.065,'铝窗')
    flush('五层中央 · 八乘八斜撑格栅')
    # The small east-facing gable is just behind the L-shaped parapet.
    x=18.053;y=40.918;w=22.839;d=9.516
    h=e+2.261
    base(x,y,e-.036,w,d,h-e+.046,'白涂层')
    for i in range(6):
        window(x+(i-2.48)*3.783,y-d*.5,h-1.163,1.261,1.686,0,'slit','铝边',detail=1)
    for t in [-1,1]:
        X=x+t*w/2
        face([(X,y-d*.5,h-.062),(X,y+d*.5,h-.062),(X,y,h+.914)],'白涂层')
        p0=V((x-w/2-.286,y+t*(d*.5+.176),h))
        p1=V((p0.x,y,h+.953))
        bar(p0+V((w*.5+.253,0,0)),p1+V((w*.5+.253,0,0)),w+.62,.153,'灰白')
        for i in range(44):
            q=V((.118+i*.536,0,.077))
            rod(p0+q,p1+q,.027,'银灰',5)
    for i in range(4):
        put(units['hvac2'],(-16.565,8.235+2.431*i,z),pi/2)
    for x in (-18.961,-11.954):
        base(x,14.607,z,1.08,8.479,.694,'银灰')
        for i in range(5):base(x,10.732+1.923*i,z+.005,1.213,.094,.78,'铅灰')
    for x,y in [(-20.977,5.744),(-20.975,6.715),(6.514,4.93),(21.815,8.15),(24.368,16.861),(-18.329,24.125),(-7.459,44.723)]:
        put(units['vent0'],(x,y,z))
    flush('东西退台 · 机房、通风道和低坡铁皮屋')

def shell(curtain,wing=None):
    # Stepped plan from A01; the footprint in OSM is a larger rectangle.
    # Under the south roof, the optional reading rooms have their own
    # floor plates and reveals in front of the opaque stacks.
    F,G=(7.481,10.397) if wing else (.402,4.237)
    shape=[(-W+.369,F),(-A,F),(-A,G),(A,G),(A,F),(W-.369,F),
           (W-.369,joint-.336),(7.231,joint-.336),(7.231,32.271),(-.037,32.271),
           (-.037,N-.367),(west+.4,N-.367),(west+.4,joint-.336),(-W+.369,joint-.336)]
    low=[(-1.26,19.827),(east-.411,19.827),(east-.411,34.734),
         (W-.382,34.734),(W-.382,46.806),(-1.26,46.806)]
    if wing:
        # R815_002–005. Leave the central atrium open from the second
        # floor to the underside of the roof. The dark top of the light
        # well is on the attic side, above the interior diffuser.
        extrude(shape,0,4.477,'馆墙')
        extrude(low,0,4.441,'馆墙')
        y=32.115
        def block(x0,x1,y0,y1,z0=4.412,z1=H-.526):
            base((x0+x1)/2,(y0+y1)/2,z0,x1-x0,y1-y0,z1-z0,'馆墙')
        extrude([(-W+.369,F),(-A,F),(-A,y),(-.037,y)]+shape[-4:],
                4.415,H-.526-4.415,'馆墙')
        block(A,W-.369,F,joint-.336)
        block(-A,A,G,15.865,16.674)
        block(7.231,A,15.849,joint-.336,16.922)
        block(-.057,7.231,y,32.271)
        extrude([(A,19.827)]+low[1:]+[(-1.26,y),(A,y)],4.416,16.56,'馆墙')
    else:
        extrude(shape,0,H-.526,'馆墙')
        extrude(low,0,16.976,'馆墙')
    # Face the exposed height difference and the inner atrium returns.
    box(7.224,26.214,18.836,.166,12.165,4.171,'馆墙')
    box(3.544,32.257,18.892,7.411,.206,4.253,'馆墙')
    box(-.031,39.699,19.023,.244,15.251,4.24,'馆墙')
    for s in [-1,1]:
        box(s*A,2.117,10.54,.238,4.248,21.08,'馆墙')
        box(s*10.673,.251,H*.5,.434,.516,H,'馆墙')
        box(s*10.608,2.322,H-.213,.483,4.587,.475,'白涂层')
    flush('馆舍 · 南部阅览区及北部错落楼身')
    for s in [-1,1]:
        front(s,wing)
        flank(s,curtain)
    stacks()
    stepped(curtain)
    attic()
