"""A short top-rope passage at the north face of the 2026 training wall.

The two adult figures, route, equipment and timing are original staging.
Hold positions refer to the faceted reconstruction in cliff.front(), not
a surveyed course or a rigging plan. Coordinates inside the group face the
wall, so +X is the climber's right, +Y points south and +Z is up.
"""
from craft import *
from materials import mat
import people as P
from people import _X,_Y,_Z,_rx,_ry,_rz,_frame,_axis,_half,_ik,_ring

# Origin of the performance, and contacts picked on the raised lips of the
# actual meshes. Numbers denote zero-based hold order on the front wall.
_X0,_Y0=105.,-253.5
def _local(x,y,z):
    return V((_X0-x,_Y0-y,z))
def _world(p):
    return (_X0-p.x,_Y0-p.y,p.z)
_LIP={
    132:_local(104.656,-253.857,3.572), # carbon, right foot
    135:_local(105.004,-253.901,3.840), # violet, next right foot
    136:_local(105.730,-253.877,3.8645), # green, left foot
    138:_local(104.308,-253.8163,4.571), # green, right hand
    139:_local(105.313,-253.703,5.103), # red, left hand
    140:_local(104.650,-253.730,5.087), # violet, next right hand
}
_H=P.height(6)/P._H
_B=P.height(3)/P._H
_MAT=.167
_PARTNER=_local(106.34,-251.13,_MAT)
_TURN=_rz(-.477)
_HAND=(.222,.500)
_STEP=(.589,.773)
def _smooth(t,a,b):
    u=clamp((t-a)/(b-a))
    return u*u*(3-2*u)
def _curve(t,rows):
    """Shape-preserving cubic for each channel. Rest at both end poses."""
    def diff(i,j):
        return (rows[i][j]-rows[i-1][j])/(rows[i][0]-rows[i-1][0])
    def slope(i,j):
        if not 0<i<len(rows)-1:return 0.
        a,b=diff(i,j),diff(i+1,j)
        return 0. if a*b<=0 else 2*a*b/(a+b)
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        if t<=b[0]:
            interval=b[0]-a[0]
            f=clamp((t-a[0])/interval)
            return tuple(P._hermite(f,a[j],b[j],slope(i,j)*interval,slope(i+1,j)*interval)
                         for j in range(1,len(a)))
    return tuple(rows[-1][1:])

# Seconds are deliberately absent. The director may retime both actors and
# rope together. Pelvic coordinates are followed by twists and side bends.
_WEIGHT=[
#    t       x       y     z       belt    tilt    chest    lean    roll
    (0.,    .018,   .005, 4.107,  -.123,   .06,   -.185,  .110,    .075),
    (.089,  .007,   .018, 4.121,  -.114,   .05,   -.236,  .113,    .056),
    (.182,  .044,  -.026, 4.061,  -.146,   .079,  -.183,  .118,    .061),
    (.240,  .028,  -.017, 4.086,  -.123,   .088,  -.122,  .127,    .067),
    (.388, -.021,   .009, 4.215,  -.022,   .115,   .174,  .063,    .025),
    (.456, -.030,   .015, 4.242,  -.013,   .092,   .268,  .028,   -.085),
    (.521, -.055,   .004, 4.210,   .006,   .102,   .172,  .017,   -.068),
    (.596, -.145,  -.054, 4.198,   .055,   .131,   .096,  .054,    .061),
    (.699, -.219,  -.111, 4.241,   .163,  -.021,   .047,  .116,    .126),
    (.768, -.225,  -.078, 4.261,   .154,  -.077,   .033,  .064,    .118),
    (.817, -.189,  -.097, 4.239,   .106,  -.054,   .026,  .069,    .054),
    (.946, -.145,  -.092, 4.483,   .024,  -.055,   .103,  .013,    .096),
    (1.,   -.155,  -.094, 4.469,   .022,  -.040,   .118,  .012,    .077)]
_LOOK=[
    (0.,  -.608,  .019),(.115,-.789, .348),(.261,-.815, .322),
    (.442,-.709, .144),(.482,-.723, .113),(.619,-.456,-.598),
    (.703,-.317,-.611),(.784,-.432,-.189),(.887,-.687,.346),
    (1.,-.739,.415)]
def focus(frame,start,end):
    """World-space centre of action. A smooth camera can follow its envelope."""
    x,y,z,*_=_curve((frame-start)/(end-start),_WEIGHT)
    return (_X0-x,_Y0-y,z+.339)

def _foot(s,t):
    if s>0:
        u=_smooth(t,*_STEP)
        lift=sin(pi*u)
        toe=_LIP[132].lerp(_LIP[135],u)+V((.034,-.078,.104))*lift
        yaw=-.303-.093*u-.206*lift
        pitch=-.203+.136*u-.125*lift-.173*_smooth(t,.817,.967)
        pitch+=.033*_smooth(t,0,.091)-.088*_smooth(t,.11,.239)+.055*_smooth(t,.323,.445)
    else:
        toe=_LIP[136]
        yaw=1.178
        pitch=-.108-.143*_smooth(t,.806,.949)
    r=_rz(yaw)@_rx(pitch)
    return _frame(toe,r)

def _grip(s,t):
    if s<0:return _frame(_LIP[139],_rz(.12)@_ry(.041))
    # First unweight the old hold, draw the hand out to clear the wall and
    # reach just above the next lip before settling the fingertips on it.
    u=_smooth(t,*_HAND)
    lift=sin(pi*u)
    p=_LIP[138].lerp(_LIP[140],u)+V((.061,-.109,.106))*lift
    p.z+=.049*sin(pi*_smooth(t,.365,.50))
    return _frame(p,_rz(mix(-.11,.08,u))@_ry(mix(-.277,.166,u)-.208*lift)@_rx(.25*lift))

def _leg(q,s,pivot,ankle,knee_dir,h):
    knee=_ik(pivot,ankle,knee_dir,P._THIGH*h,P._SHIN*h)
    x=(knee-ankle).cross(pivot-knee).normalized()
    up=_axis(pivot-knee,x)
    down=_axis(knee-ankle,x)
    q['thigh',s]=_frame(pivot,up)
    q['knee',s]=_frame(knee,_half(up,down))
    q['shin',s]=_frame(ankle,down)

def _arm(q,s,shoulder,wrist,elbow_dir,h):
    elbow=_ik(shoulder,wrist,elbow_dir,P._UPPER*h,P._LOWER*h)
    x=(shoulder-elbow).cross(elbow-wrist).normalized()
    up=_axis(shoulder-elbow,x)
    down=_axis(elbow-wrist,x)
    q['arm',s]=_frame(shoulder,up)
    q['elbow',s]=_frame(elbow,_half(up,down))
    q['forearm',s]=_frame(wrist,down)

def _wrist(s):
    return V((-.042,-.093,-.095) if s>0 else (-.06,-.076,-.121))

def _climb(t):
    x,y,z,twist,side,turn,lean,roll=_curve(t,_WEIGHT)
    yaw,pitch=_curve(t,_LOOK)
    h=_H
    hip=V((x,y,z))
    belt=_rz(twist)@_ry(side)
    spine=_rz(turn)@_rx(-lean)@_ry(roll)
    neck=_rz(yaw)@_rx(pitch)@_ry(roll*.29)
    q={'hip':_frame(hip,belt),'chest':_frame(hip,spine),
       'head':_frame(hip+spine@V((0,.016*h,.566*h)),neck)}
    for s in (-1,1):
        shoe=_foot(s,t);q['foot',s]=shoe
        ankle=shoe@V((0,-.163*h,.078*h))
        root=q['hip']@V((s*P._HIP*h,0,0))
        _leg(q,s,root,ankle,V((.92,.64,.94) if s>0 else (-1.38,.297,.25)),h)
        shoulder=q['chest']@V((s*.189*h,-.005*h,P._SHOULDER*h))
        hand=_grip(s,t)
        q['hand',s]=hand
        _arm(q,s,shoulder,hand@(_wrist(s)*h),V((.42,-1.20,-1.35) if s>0 else (-1.24,-1.20,-1.7)),h)
    return q

def _belay(t):
    # The guiding hand descends as the climber stands on each new foothold.
    # Keep the other hand continuously below the belay device.
    take,shift,nod=_curve(t,[
        (0.,.05, .00,.758),(.16,.00,-.01,.754),(.258,.25,-.017,.771),
        (.47,1., .01,.796),(.548,.93,.012,.79),(.723,.08,-.02,.769),
        (.806,.19,-.017,.776),(.968,1.,.018,.83),(1.,.98,.018,.826)])
    h=_B
    hip=_PARTNER+_TURN@V((.015,shift,.872*h-.008*take))
    belt=_TURN@_rz(.057)@_ry(-.039)
    spine=_TURN@_rz(.14-.031*take)@_rx(.073-.041*take)@_ry(-.059)
    head=_TURN@_rz(-.073+.076*take)@_rx(nod)@_ry(-.058)
    q={'hip':_frame(hip,belt),'chest':_frame(hip,spine),
       'head':_frame(hip+spine@V((0,.016*h,.566*h)),head)}
    for s in (-1,1):
        sole=_PARTNER+_TURN@V((.149*s,-.178*s,0))
        shoe=_frame(sole,_TURN@_rz(-s*.205))
        q['toe',s]=q['foot',s]=shoe
        root=q['hip']@V((s*P._HIP*h,0,0))
        _leg(q,s,root,shoe@(_Z*(P._ANKLE*h)),_TURN@V((s*.344,1,0)),h)
        shoulder=q['chest']@V((s*.173*h,-.005*h,P._SHOULDER*h))
        if s>0:
            hand=V((.218+.042*take,.199-.029*take,.016-.052*take))
        else:
            hand=V((-.121,.367-.036*take,.543-.166*take))
        grip=_frame(hip+_TURN@hand,_TURN)
        q['hand',s]=grip
        _arm(q,s,shoulder,grip@(_catch(s)*h),_TURN@V((s*.57,-1,-.694)),h)
    return q

def _catch(s):
    return V((s*.029,-.063,s*.029))

# Bespoke climbing kit. Separate slot colours keep the two outfits editable.
_RED='秋衣 · 衣攀岩橙'
_RED2='秋衣 · 拼色朱红'
_PANTS='秋衣 · 长裤砂砾'
_BLUE='秋衣 · 衣湖蓝'
_AQUA='秋衣 · 拼色靛青'
_DARK='攀岩 · 扁带'
_EDGE='攀岩 · 包边'
_GOLD='攀岩 · 金橙'
_METAL='攀岩 · 锁扣'
_ROPE='攀岩 · 主绳'
_SOLE='攀岩 · 橡胶'
_SHOE='攀岩 · 鞋面'
_CHALK='攀岩 · 粉袋'
_WHITE='攀岩 · 珍珠白'
_DUST='攀岩 · 镁粉'
_NAIL='攀岩 · 甲缘'
_POWDER='攀岩 · 拭粉'
_TAPE='攀岩 · 指带'
def _palette():
    P.init()
    if _RED in mats:return
    for name,tint in ((_RED,'e85628'),(_RED2,'af3422'),(_PANTS,'afa58c'),
                      (_BLUE,'248198'),(_AQUA,'204865')):
        P._cloth(name.split(' · ')[1],tint)
    for name,tint,rough,metal in (
            (_DARK,'20252e',.715,0),(_EDGE,'424859',.664,0),(_GOLD,'efa832',.54,.033),
            (_METAL,'c8cbd0',.252,.75),(_ROPE,'ffc640',.582,0),
            (_SOLE,'24232b',.472,0),(_SHOE,'cfde53',.586,0),
            (_CHALK,'258b96',.626,0),(_WHITE,'f3ebde',.412,.028),
            (_DUST,'eee8dd',.864,0),(_NAIL,'eac0ad',.479,0),
            (_POWDER,'d19e7f',.771,0),(_TAPE,'c5bcb0',.877,0)):
        paint=mat(name,tint,rough,metal)
        if name==_POWDER:
            nt=paint.node_tree
            color=nt.nodes.new('ShaderNodeVertexColor')
            color.layer_name='指尖镁粉'
            color.location=(-240,360)
            nt.links.new(color.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])

class _Athlete(P._Suit):
    def __init__(self,lead):
        super().__init__(6 if lead else 3,'climb' if lead else 'belay')
        self.lead=lead;self.thumb={};self.load=[];self.chalk=[]
        self.coat,self.trim,self.leg=(_RED,_RED2,_PANTS) if lead else (_BLUE,_AQUA,'秋衣 · 长裤4')
        self.tights()
        self.jersey()
        self.harness()
        self.head()
        self.shell()
        for s in (-1,1):
            if lead:self.grip(s)
            else:self.catch(s)
        self.prepare()
        if self.lead:self.gaze()

    def jersey(self):
        w=self.width
        rows=[];colors=[];n=40 if self.lead else 28
        # Fitted athletic jersey. Gather the lower seam above the waist belt.
        for j,(z,waist,chest,back,fold) in enumerate((
                (.081,.154,.104,-.003,.009),(.133,.156,.103,-.005,.011),
                (.148,.164,.115,-.004,.044),(.165,.174,.121,-.003,.047),
                (.188,.171,.12,-.004,.031),(.221,.168,.117,-.005,.038),
                (.27,.174,.115,-.006,.026),(.346,.192,.127,-.002,.013),
                (.391,.202,.122,-.005,.013),(.424,.215,.117,-.007,.014),
                (.452,.222,.1,-.004,.013),(.473,.204,.094,-.005,.021),
                (.492,.164,.087,-.006,.014),(.51,.115,.079,-.003,.012),
                (.522,.082,.071,.006,.009),(.53,.073,.066,.007,.008))):
            ring=_ring(0,back,z,waist*w,chest,n,.932,fold,.83*j,.004 if j<11 else .002)
            if self.lead:
                # Curve the gusset and spread the fabric below the sleeve.
                extent=(.71,.84,.91,1.02,1.12,1.26,1.6,1.89,2.25,2.6,2.91,2.55,2.,2.,2.,2.)[j]
                dense=_ring(0,back,z,waist*w,chest,12*n,.932,fold,.83*j,.004 if j<11 else .002)
                def panel(k):
                    a=round(2*k/n)*n/2
                    d=abs(k-a)
                    if d>=5:return ring[k]
                    u=d*extent/2 if d<=2 else extent+(d-2)*(5-extent)/3
                    v=a+copysign(u,k-a)
                    v*=12
                    i=floor(v)
                    return V(dense[i%(12*n)]).lerp(V(dense[(i+1)%(12*n)]),v-i)
                ring=[panel(k)for k in range(n)]
            rows.append(('chest',ring))
            if j:colors.append(self.trim if j==15 else self.coat)
        start=len(C.faces)
        self.loft(rows,colors)
        col=C.indices[self.trim]
        # A darker gusset widens towards the armpits.
        for j in range(10):
            width=2 if self.lead or j>=5 else 1
            for i in range(-width,width):
                for side in (0,n//2):
                    C.slots[start+j*n+(side+i)%n]=col
        for s in (-1,1):
            if self.lead:
                for i in (2,-2):
                    line=[r[(i+(0 if s>0 else n//2))%n]for k,r in rows[:11]]
                    self.tube('chest',line,.00164,self.trim,6,ref=_Y)
            self.arm(s)
            # Pick the raglan piping directly on the back cross sections.
            seam=[]
            for j,u in ((9,2.2),(10,3.),(11,3.6),(12,4.),(13,4.4),(14,4.9)):
                u*=n/28
                f=n-u if s>0 else n/2+u
                i=int(f)
                ring=rows[j][1]
                seam.append(V(ring[i]).lerp(V(ring[i+1]),f-i)-_Y*.0007)
            self.tube('chest',seam,.0017,self.trim,6)
        # A tiny reflective tab centred on the back.
        self.bar('chest',(0,-.099,.472),.036,.006,.009,_WHITE,_rx(-.268))
        self.shape('chest',[(0,.005,.481,.078,.073),(0,.008,.532,.062,.057),
                            (0,.009,.571,.052,.052),(0,.013,.634,.055,.053)],self.skin,17)

    def arm(self,s):
        lo='forearm',s;mid='elbow',s;hi='arm',s
        n=32 if self.lead else 12
        rows=[];colors=[]
        def add(k,z,r,d,col=None,b=0):
            j=len(rows)
            cloth=self.lead and k==hi and col==self.coat
            ripple=.031 if cloth else .014 if k==hi else .006
            pts=_ring(0,b,z,r,d,n,.965,ripple,j,.003 if cloth else .0014)
            if self.lead and k in (lo,mid,hi):
                # Align the anatomical twist with the knuckle row.
                pts=pts[-6*s:]+pts[:-6*s]
            rows.append((k,pts))
            if j:colors.append(col or self.skin)
        if self.lead:
            # One uninterrupted surface from palm through wrist to upper arm.
            a=_wrist(s)
            b=V((-.002,-.033,-.043))
            slope=_axis(a-b)
            for j,(t,w,d) in enumerate((
                    (-.185,.031,.009),(-.088,.038,.014),(.08,.04,.016),
                    (.214,.041,.017),(.36,.041,.018),(.59,.038,.018),(.72,.035,.0176),(.84,.031,.017))):
                p=b.lerp(a,t)
                if s>0:p.y-=.00207*max(0.,1.-(t+.185)/.302)
                ring=_ring(0,0,0,w,d,n,.817 if j<4 else .934)
                # The back of the hand rises softly over the knuckles.
                def back(x,y,z):
                    ridges=sum(exp(-((x/w-r)/.136)**2)for r in (-.713,-.223,.239,.685))
                    lift=.00183*ridges*max(0.,y/d)*max(0.,1.-abs(t-.205)/.584)
                    return x,y+lift,z
                ring=[back(*v)for v in ring]
                rows.append((('hand',s),[p+slope@V(v) for v in ring]))
                if j:colors.append(self.skin)
            add(('carpus',s),0,.028,.019)
            add(('wrist',s),.014,.028,.022)
            add(('wrist',s),.04,.031,.025)
            add(('turn',s),.078,.036,.032)
            add(lo,.102,.042,.04)
        else:
            add(lo,-.012,.024,.023)
            add(lo,.011,.031,.024)
            add(lo,.038,.031,.026)
            add(lo,.084,.038,.035)
        add(lo,.128,.046,.044)
        add(lo,.163,.048,.047)
        add(lo,.183,.045,.043)
        if self.lead:add(mid,-.046,.043,.042,b=-.001)
        add(mid,-.024,.042,.041,b=-.003)
        if self.lead:add(mid,-.011,.041,.041,b=-.005)
        add(mid,.003,.041,.043,b=-.005)
        if self.lead:add(mid,.015,.041,.043,b=-.004)
        add(mid,.027,.041,.042,b=-.002 if self.lead else 0)
        if self.lead:add(mid,.044,.042,.045)
        add(hi,-.228,.044,.048,b=.004)
        add(hi,-.195,.049,.052,b=.005)
        add(hi,-.173,.053,.056,b=.005)
        add(hi,-.171,.059,.063,self.trim)
        add(hi,-.163,.06,.064,self.trim)
        if self.lead:add(hi,-.158,.061,.063,self.coat)
        add(hi,-.146,.061,.064,self.coat)
        if self.lead:add(hi,-.126,.061,.066,self.coat)
        add(hi,-.102,.062,.069,self.coat)
        add(hi,-.041,.067,.076,self.coat)
        add(hi,.005,.068,.073,self.coat)
        add(hi,.036,.057,.064,self.coat)
        add(hi,.057,.039,.046,self.coat)
        add(hi,.064,.017,.019,self.coat)
        self.loft(rows,colors)
        if self.lead:
            # Overlapping turns of tape, including the lower selvedge.
            k='wrist',s
            wrap=_DUST if s>0 else _DARK
            edge=_TAPE if s>0 else _EDGE
            self.shape(k,[(0,0,.019,.03,.024),(0,0,.02,.032,.026),
                       (0,0,.023,.032,.026),(0,0,.034,.0323,.0264),
                       (0,0,.035,.0338,.0276),(0,0,.044,.034,.028),
                       (0,0,.046,.031,.026)],
                       [edge,edge,wrap,edge,wrap,edge],24)
            hem=rows[-9][1]
            # Pull the thread through the sleeve at the two ends.
            self.tube(hi,[hem[(j+6*s)%n]for j in range(-14,3)],.00136,self.trim,6,ref=_Z)
            self.tube(hi,[loop[(25+6*s)%n]for part,loop in rows[-9:-1]],.00187,self.trim,6,ref=_Y)

    def bend(self,q,key,v):
        # Round the elbow along the two bone tangents. Keep the dorsal
        # silhouette at the olecranon while compressing the inside fold.
        part,s=key
        fore=q['forearm',s].to_3x3()@_Z
        arm=q['arm',s].to_3x3()@_Z
        half=max(.0001,.5*fore.angle(arm))
        radius=max(.065,.048/tan(half))
        span=radius*tan(half)
        a=v.copy()
        y=v[:,1]
        # Gather the cuff inside a deeply flexed elbow.
        y=y-.532*np.maximum(y-.041,0.)*_smooth(half,.858,1.106)
        t=v[:,2]+{'arm':P._UPPER,'forearm':-P._LOWER,'elbow':0.}[part]
        pivot=np.clip(t,-span,span)
        c=np.cos(half*pivot/span);b=np.sin(half*pivot/span)
        a[:,1]=radius/cos(half)-(radius-y)*c+(t-pivot)*b
        a[:,2]=(radius-y)*b+(t-pivot)*c
        cover=np.clip((.038-y)/.076,0.,1.)
        arc=np.maximum(0.,1.-(t/span)**2)**2
        a[:,1]-=radius*(1./cos(half)-1.)*arc*cover*cover*(3.-2.*cover)
        m=np.asarray(q['elbow',s])
        return (a*self.scale)@m[:3,:3].T+m[:3,3]

    def tights(self):
        self.shape('seat',[(0,-.01,-.087,.079,.052),(0,-.014,-.073,.138,.088),
                   (0,-.016,-.023,.166,.109),(0,-.011,.036,.172,.111),
                   (0,-.003,.092,.156,.102),(0,-.002,.119,.15,.097)],self.leg,20,.831)
        for s in (-1,1):
            lo='shin',s;mid='knee',s;hi='thigh',s
            if self.lead:self.slipper(s)
            else:self.shoe(s)
            self.shape(lo,[(0,0,z,.034,.036)for z in (-.032,.011,.096)],self.skin,13)
            rows=[]
            for j,(part,z,w,d,b) in enumerate((
                    (lo,.044,.041,.044,.002),(lo,.056,.042,.044,0),
                    (lo,.064,.046,.05,0),(lo,.082,.049,.052,-.005),
                    (lo,.11,.05,.054,-.006),(lo,.181,.058,.069,-.013),
                    (lo,.243,.061,.069,-.012),(lo,.31,.057,.059,-.006),
                    (lo,.346,.055,.055,-.002),
                    (mid,-.036,.057,.056,.002),(mid,-.006,.06,.059,.006),
                    (mid,.018,.061,.062,.009),(mid,.042,.063,.064,.009),
                    (hi,-.328,.067,.067,.007),(hi,-.273,.069,.075,.009),
                    (hi,-.233,.073,.082,.01),(hi,-.183,.077,.087,.009),
                    (hi,-.155,.078,.093,.004),(hi,-.124,.079,.093,.002),
                    (hi,-.087,.083,.096,.001),(hi,-.041,.091,.107,.003),
                    (hi,.012,.086,.098,.004),(hi,.058,.072,.089,.002))):
                pts=_ring(.002*s*sin(j),b,z,w,d,16,.927,.036 if j in (3,4,7,9,12,14,16) else .018,
                          j*1.49+s*.971,.004 if j<16 else .002)
                rows.append((part,pts))
            self.loft(rows,self.leg)
            # Sewn-in fit at the ankle and the outside knee dart.
            self.shape(lo,[(0,0,.044,.042,.045),(0,0,.056,.043,.045)],
                       '秋衣 · 石' if self.lead else self.leg,14)
            self.tube(hi,[(s*.062,.021,-.326),(s*.07,.004,-.29),
                          (s*.069,-.009,-.259)],.0021,'秋衣 · 石',6)

    def tube(self,k,path,w,*args,**kw):
        if not self.lead and isinstance(k,tuple) and k[0]=='foot' and w==.0025:
            # Set the laces slightly into the upper.
            path=[(x,y,z-.0024)for x,y,z in path]
        if k=='head' and args and args[0]==self.hair and len(path)==6:
            # The crown sits close under the helmet.
            w=[.004,.009,.012,.018,.011,.002]
        if len(path)>4 and tuple(path[0])==tuple(path[-1]):
            # Sweep a closed ring with a continuous seam around the
            # harness hardware. Preserve the width of flat webbing.
            m,n=args[:2]
            d=args[2] if len(args)>2 else w
            ref=kw.get('ref',_X)
            pts=[V(a).lerp(V(b),t)for a,b in zip(path,path[1:])for t in (.235,.765)]
            v=[]
            for j,p in enumerate(pts):
                a=_axis(pts[(j+1)%len(pts)]-pts[j-1],ref)
                v.extend(p+a@V((x*w,y*d,0))for x,y in circle(n))
            self.note(k,len(C.verts),len(v))
            C.mesh(v,[tuple(q%len(v)for q in f)for i in range(len(pts))
                      for f in bridge(n,True,n*i)],m,True)
            return
        super().tube(k,path,w,*args,**kw)

    def slipper(self,s):
        # Tight downturned toe and a separate rubber rand. Local (0,0,0)
        # is the load on the foothold, rather than the middle of the shoe.
        k='foot',s
        bottom=[];trim=[];cap=[]
        profile=[(.018,.018,.014,.035),(.011,.03,.005,.044),
                 (.0,.038,.0,.05),(-.024,.043,.003,.056),
                 (-.059,.047,.011,.06),(-.094,.043,.022,.078),
                 (-.127,.039,.029,.099),(-.16,.038,.024,.102),
                 (-.184,.035,.019,.093),(-.208,.027,.022,.087),
                 (-.218,.014,.031,.072)]
        for j,(y,w,z,h) in enumerate(profile):
            x=s*(.012*sin(j*.373))
            def ring(pts,b,l):
                return k,[(x+a*w,y,z+b+f*l)for a,f in pts]
            rim=[(-.888,0),(.874,0),(.986,.331),(.983,.82),(.889,1),
                 (-.89,1),(-.982,.82),(-.992,.315)]
            edge=.016+(.009 if j<3 else .004 if j>7 else 0)
            bottom.append(ring(rim,0,.0065))
            trim.append(ring(rim,.006,.001+edge-.006))
            cap.append(ring([(-.94,-.03),(.94,-.03),(.965,.25),(.861,.65),(.532,.9),
                             (.19,1),(-.19,1),(-.532,.9),(-.861,.65),(-.965,.25)],
                            edge,max(.004,h-z-edge)))
        self.loft(bottom,_SOLE)
        self.loft(trim,_SOLE)
        self.loft(cap,[_SOLE,_SOLE,_SOLE,_SHOE,_SHOE,_SHOE,_EDGE,_EDGE,_SOLE,_SOLE])
        self.tube(k,[(s*.036,-.126,.057),(s*.034,-.121,.087),
                     (.006*s,-.108,.094),(-s*.021,-.093,.083),(-s*.033,-.088,.056)],
                  .014,_DARK,7,.004,ref=_Y)
        self.bar(k,(s*.043,-.116,.063),.006,.033,.013,_METAL,_rx(-.23))
        self.tube(k,[(s*.032,-.211,.071),(s*.024,-.222,.103),
                     (s*.013,-.218,.112),(0,-.213,.076)],.005,_SHOE,6,.009,ref=_Y)

    def harness(self):
        k='hip'
        self.shape(k,[(0,-.003,z,w,d) for z,w,d in (
                    (.049,.165,.115),(.056,.176,.122),(.066,.178,.123),
                    (.082,.176,.118),(.103,.172,.116),(.122,.168,.115),
                    (.133,.167,.115),(.136,.16,.109))],
                   [_DARK,_GOLD,_EDGE,_DARK,_EDGE,_GOLD,_DARK],28,.899)
        for s in (-1,1):
            # Padded leg loop. A short articulated riser carries the rear
            # edge of the band upwards to the back of the waist belt.
            loop='band',s
            self.shape(loop,[(0,.004,z,w,d)for z,w,d in (
                    (-.152,.079,.094),(-.148,.085,.098),(-.143,.086,.1),
                    (-.13,.085,.102),(-.115,.086,.103),(-.105,.086,.101),
                    (-.1,.084,.1),(-.096,.08,.096))],
                    [_DARK,_GOLD,_EDGE,_DARK,_EDGE,_GOLD,_DARK],18)
            self.shape(('riser',s),[(0,0,z,.01,.0036) for z in (0,1)],_DARK,8,.462)
            # Rear gear loop and clipped partners, hanging free of the legs.
            self.tube(k,[(s*.109,-.097,.103),(s*.137,-.124,.085),
                         (s*.166,-.139,.047),(s*.196,-.11,.054),
                         (s*.203,-.06,.085),(s*.174,-.03,.104)],.006,_DARK,7)
            self.bar(k,(s*.143,-.082,.106),.03,.013,.026,_METAL,_rz(.891*s))
            self.bar(k,(s*.148,-.086,.106),.019,.014,.016,_DARK,_rz(.891*s))
            self.tube(k,[(s*.101,.084,.089),(s*.06,.112,.093),
                         (s*.031,.126,.102),(0,.147,.106)],.012,_DARK,7,.008,ref=_Z)
            self.tube(k,[(s*.092,.067,.001),(s*.058,.103,.012),
                         (s*.022,.137,.026),(0,.149,.044)],.011,_DARK,7,.007,ref=_Z)
        self.tube(k,[(0,.13,.115),(0,.155,.115),(0,.171,.104),
                     (0,.171,.041),(0,.145,.031),(0,.124,.04),
                     (0,.124,.106),(0,.13,.115)],.012,_GOLD,8,.005)
        if not self.lead:
            self.tube(k,[(0,.163,.088),(0,.188,.107),(0,.22,.114),
                         (0,.231,.093),(0,.207,.06),(0,.173,.048),(0,.16,.068),(0,.163,.088)],
                      .0057,_METAL,8)
            self.bead(k,(0,.216,.119),.028,.017,.033,_EDGE,12,6,_ry(.216))
            self.bead(k,(.013,.222,.119),.014,.016,.021,_GOLD,9,5,_ry(.216))
            return
        # Compact sculpted binding with a clear return below the tie.
        turns=[(-.016*cos(a),.194+.016*sin(a),.112+.0031*a)
               for a in np.linspace(0.,4.*pi,43)]
        link=[(.014,.174,.139),(.014,.155,.113),(.014,.128,.108),
              (.014,.129,.036),(.013,.164,.024),(-.008,.185,.049),
              (-.016,.187,.084),(-.016,.189,.103)]
        self.tube(k,link+turns+[(-.013,.203,.158),(0,.197,.168)],.00645,_ROPE,10)
        self.tube(k,[(0,.197,.164),(0,.194,.141),(0,.194,.118),
                     (.004,.186,.099),(.021,.178,.093),(.042,.175,.081),
                     (.046,.171,.056)],.0061,_ROPE,10)
        for s in (-1,1):
            clip='clip',s
            path=[(.0,0,.005),(-.019,0,-.007),(-.022,0,-.024),
                  (-.023,0,-.066),(-.008,0,-.087),(.007,0,-.087),
                  (.021,0,-.052),(.019,0,-.012),(.009,0,.004),(.0,0,.005)]
            self.tube(clip,path,.005,_METAL,8,ref=_Y)
            self.bar(clip,(.02,0,-.034),.011,.013,.034,_GOLD if s>0 else _CHALK)
        # Roll-top chalk pouch, hollow inside the rim.
        k='chalk'
        self.tube(k,[(0,-.107,.099),(0,-.135,.097),(0,-.142,.072),(0,-.136,.046)],
                  .02,_DARK,8,.008)
        self.bar(k,(0,-.133,.052),.044,.024,.035,_EDGE)
        self.shape(k,[(0,-.184,-.09,.035,.027),(0,-.191,-.082,.063,.047),
                      (0,-.194,-.064,.071,.056),(.002,-.195,-.039,.072,.059),
                      (0,-.197,.012,.067,.062),(-.002,-.195,.045,.072,.061),
                      (0,-.196,.06,.074,.065),(0,-.196,.073,.073,.064),
                      (0,-.196,.075,.06,.053),(0,-.196,.05,.061,.05),
                      (0,-.196,.026,.053,.047)],
                   [_DARK,_EDGE,_CHALK,_CHALK,_CHALK,_EDGE,_DARK,_DARK,_EDGE,_DARK],22)
        self.bead(k,(0,-.196,.028),.052,.046,.008,_DUST,16,4)
        self.bar(k,(0,-.255,-.014),.045,.006,.021,_DARK,_rx(.015))
        self.bar(k,(0,-.259,-.014),.027,.003,.005,_WHITE)
        self.tube(k,[(.058,-.221,.043),(.069,-.228,.041),(.089,-.23,.009),
                     (.097,-.225,.004),(.102,-.217,.009),(.096,-.21,.026),
                     (.079,-.211,.05),(.057,-.213,.05)],.0027,_GOLD,8,ref=_Y)

    def grip(self,s):
        k='hand',s
        # Pressures in millimetres at the intermediate joint and fingertip
        # pad. The inclined first edge and flatter upper lips take different
        # finger lengths. Values are fitted to the three faceted holds.
        lower=((.41,4.11),(.78,3.32),(1.54,2.02),(.61,-.86))
        upper=((3.49,9.97),(2.96,8.7),(2.66,6.99),(2.77,3.19))
        left=((3.42,9.38),(2.93,8.35),(3.5,6.6),(2.57,3.05))
        n=16
        for j,(base,r,tip,delta) in enumerate((
                (-.0276,.0102,.001,-.001),(-.0087,.0106,.0,.001),
                (.0107,.0097,-.002,.002),(.0288,.0083,-.005,.005))):
            x=base*s
            path=[(x*.72-.008,-.046,-.054),(x*.92-.005,-.038,-.042),
                  (x-.002,-.033,-.034),(x,-.029,-.029),
                  (x,-.024,-.021+tip),(x,-.018,-.014+tip),
                  (x,-.016,-.009+tip),(x+.34*delta*s,-.011,-.003+tip),
                  (x+.71*delta*s,-.006,.006+tip),(x+.83*delta*s,.001,.012+tip),
                  (x+delta*s,.009,.016+tip),(x+delta*s,.016,.017+tip),
                  (x+delta*s,.023,.015+tip),(x+delta*s,.026,.012+tip)]
            widths=(.69,.928,.989,1.012,.882,.937,.99,.891,.848,.939,.854,.818,.682,.251)
            rows=[]
            # Round the knuckle and flatten the pad against the stone.
            for i,p in enumerate(path):
                axis=_axis(V(path[min(i+1,len(path)-1)])-V(path[max(0,i-1)]))
                key=k if i<7 else ('finger',s)
                size=r*widths[i]
                ring=_ring(0,0,0,size,size*(1.046 if i<9 else .914),n,.916)
                rows.append((key,[V(p)+axis@V(v)for v in ring]))
            start=len(C.verts)
            colors=[_POWDER]*13
            if j==(2 if s>0 else 1):colors[4]=_TAPE
            self.loft(rows,colors)
            # A vertex mask lets the chalk fade at the knuckle. Pressure
            # additions below also carry the nail and its surrounding skin.
            self.dusting(start,n,(0,0,.006,.012,.026,.047,.082,.079,
                                  .108,.174,.264,.337,.436,.558))
            order=list(np.repeat(np.arange(len(rows)),n))
            # A short, curved nail follows the dorsal arc on the last
            # phalanx, tapering into the surrounding skin at either end.
            plate=[]
            for t,radius in ((9.81,.39),(10.,.81),(10.48,.93),(11.,.94),(11.53,.86),(11.84,.55)):
                def surface(a,h):
                    i=int(t)
                    j0=12+a*2.*radius
                    def sample(i):
                        v=rows[i][1];j=int(j0)
                        p=v[j].lerp(v[j+1],j0-j)
                        return p.lerp(V(path[i]),h)
                    return sample(i).lerp(sample(i+1),t-i)
                q=[surface(a,-.088)for a in (-1,-.5,0,.5,1)]
                q.extend(surface(a,.159)for a in (1,.5,0,-.5,-1))
                plate.append((('finger',s),q))
                order.extend([t]*len(q))
            # Close the curved ends with quads instead of nearly
            # collinear ears of a long, concave cap.
            base=len(C.verts)
            self.loft(plate,_NAIL,caps=False)
            for end,flip in ((base,-1),(len(C.verts)-10,1)):
                for p in range(4):
                    C.faces.append(tuple(end+i for i in (p,p+1,8-p,9-p))[::flip])
                    C.slots.append(C.indices[_NAIL])
            def press(levels):
                a,b=levels[j]
                return np.interp(order,[0,3,6,8,12,13],[0,0,.79*a,a,b,b])*.001
            initial=press(lower if s>0 else left)
            final=press(upper) if s>0 else initial
            self.load.append((s,np.arange(start,len(C.verts)),initial,final))

        # The opposed thumb begins inside the thenar pad. Its terminal
        # phalanx curls independently as the higher hold takes the load.
        a=_wrist(s)
        thumb=[a.lerp(V((-.004,-.036,-.041)),.36),
               a.lerp(V((-.028*s,-.043,-.051)),.53),(-.031*s-.009,-.048,-.059),
               (-.054*s,-.043,-.052),(-.06*s,-.033,-.046),
               (-.064*s,-.024,-.038),(-.065*s,-.017,-.031),
               (-.064*s,-.013,-.025),(-.062*s,-.01,-.021)]
        a=len(C.verts)
        self.tube(k,thumb,[.006,.014,.017,.014,.013,.012,.011,.009,.004],
                  _POWDER,14)
        self.dusting(a,14,(0,0,0,.013,.061,.092,.181,.367,.491))
        self.thumb[s]=np.arange(a,len(C.verts))


    def dusting(self,start,n,levels):
        for i,f in enumerate(levels):
            for j,(x,y) in enumerate(circle(n)):
                powder=f*(1.+.47*y+.111*sin(i*2.717+j*1.279))
                self.chalk.append((start+i*n+j,powder))

    def dust(self,mesh):
        # Local colour travels with each finger during the reach.
        paint=mesh.color_attributes.new('指尖镁粉','FLOAT_COLOR','POINT')
        skin=np.array(rgb('c88d69'))
        pale=np.array(rgb('efe2d4'))
        data=np.tile(skin,(len(mesh.vertices),1)).astype(np.float32)
        for j,amount in self.chalk:data[j]=skin+(pale-skin)*amount
        paint.data.foreach_set('color',data.ravel())

    def catch(self,s):
        k='hand',s
        a=_catch(s)
        self.bead(('forearm',s),(0,0,.003),.027,.029,.027,self.skin,9,5)
        self.tube(k,[a,(s*.033,-.04,s*.017),(s*.028,-.017,s*.003),
                     (s*.021,.002,0)],[.026,.034,.04,.039],
                  self.skin,10,[.023,.018,.016,.013],_Z)
        for j in range(4):
            z=(.028-.018*j)*s
            self.tube(k,[(s*.024,-.009,z),(s*.021,.009,z),(s*.011,.019,z),
                         (-s*.002,.0147,z),(-s*.014,.008,z),(-s*.015,-.005,z)],
                      [.01,.01,.0098,.009,.008,.007],self.skin,7,ref=_Z)
        self.tube(k,[(s*.021,-.033,-s*.013),(.0,-.028,-s*.022),
                     (-s*.018,-.013,-s*.015),(-s*.022,.006,-s*.007)],
                  [.017,.016,.013,.01],self.skin,8,ref=_Z)

    def head(self):
        if not self.lead:return super().head()
        self.face_open=True
        self.eyes={}
        self.iris=[]
        start=len(C.faces)
        super().head()
        self.face_open=False
        # Keep the two white strips attached to the eye sockets, with
        # a thin inward return at the upper and lower lids.
        def selected(material):
            slot=C.indices[material]
            return [j for j in range(start,len(C.faces)) if C.slots[j]==slot]
        whites=selected(P._lining)
        for side in (-1,1):
            offset={}
            edges={}
            for j in whites:
                f=C.faces[j]
                if C.verts[f[0]][0]*side<0:continue
                for a,b in zip(f,f[1:]+f[:1]):
                    if a not in offset:
                        offset[a]=len(C.verts)
                        self.note('head',len(C.verts),1)
                        C.verts.append(V(C.verts[a])-_Y*.006)
                    if (b,a) in edges:del edges[b,a]
                    else:edges[a,b]=1
                C.faces.append(tuple(offset[a]for a in reversed(f)))
                C.slots.append(C.slots[j])
            for a,b in edges:
                C.faces.append((b,a,offset[a],offset[b]))
                C.slots.append(C.indices[P._lining])
        for m in (P._lining,'人像 · 睑','人像 · 眉'):
            self.eyes[m]={i for j in selected(m) for i in C.faces[j]}

    def loft(self,rows,m,caps=True,smooth=True):
        if getattr(self,'face_open',False) and m==self.skin and len(rows)==22:
            # Smooth the cheekbone, jawline and bridge without moving
            # the original profile vertices used to lay out facial features.
            a=np.asarray([v for k,v in rows])
            dense=[]
            for j in range(len(a)-1):
                v,w=a[j:j+2]
                p=.559*(v+w)-.059*(a[max(j-1,0)]+a[min(j+2,len(a)-1)])
                dense.extend((rows[j],('head',p)))
            rows=dense+[rows[-1]]
        super().loft(rows,m,caps,smooth)

    def bead(self,k,p,w,d,h,m,n=10,l=6,rot=None):
        if getattr(self,'face_open',False):
            if m==self.skin and h==.032:
                return self.ear(p)
            if m=='人像 · 耳' or (m==self.skin and h==.011):return
            if m=='人像 · 瞳':
                a=len(C.verts)
                super().bead(k,p,.0055,.0021,.0031,m,16,7,rot)
                super().bead(k,V(p)+V((copysign(.0021,p[0]),.00172,.00091)),
                             .00117,.00087,.00087,_WHITE,9,5)
                self.iris.extend(range(a,len(C.verts)))
                return
        super().bead(k,p,w,d,h,m,n,l,rot)

    def ear(self,p):
        # A folded rim around a single recessed bowl.
        s=1 if p[0]>0 else -1
        rows=[]
        for x,w in ((-.016,.53),(-.008,.93),(-.002,1.),(.005,.99),
                    (.011,.897),(.012,.799),(.009,.692),(.006,.622),
                    (.005,.464),(.005,.256)):
            v=[]
            for a,b in circle(24):
                y=.0196*a*w*(1.+.182*b)-.0064*b*w
                z=.0317*b*w
                v.append(V(p)+V((s*(x-.156*y+.092*z),y,z)))
            rows.append(('head',v[::s]))
        self.loft(rows,[self.skin]*6+['人像 · 耳']*3)
        def P0(x,y,z):return V(p)+V((s*x,y,z))
        path=[P0(x,y,z)for x,y,z in [
              (.007,.003,-.014),(.009,-.003,-.012),(.011,-.007,-.007),
              (.011,-.008,.001),(.012,-.007,.007),(.011,-.005,.013),
              (.007,-.003,.016)]]
        self.tube('head',path,[.002,.003,.0028,.0027,.0027,.0022,.0013],self.skin,8,ref=_X)
        super().bead('head',P0(.008,.009,-.006),.0043,.0048,.0076,self.skin,11,6,_rx(.222))

    def gaze(self):
        lids=self.eyes[P._lining]|self.eyes['人像 · 睑']
        upper=self.eyes['人像 · 眉']
        brow={j for j in upper if self.raw[j,2]>.128}
        ids=sorted(lids|(upper-brow)|set(self.iris)|brow)
        self.ids=np.asarray(ids,int)
        self.white=np.isin(self.ids,list(self.eyes[P._lining]))
        self.pupil=np.isin(self.ids,self.iris)
        self.brow=np.isin(self.ids,list(brow))

    def look(self,t,result,pose):
        # A small saccade anticipates each turn of the head. Brief
        # blinks are timed to the weight shifts away from the opening shot.
        x,z=_curve(t,[(0.,.0014,-.00068),(.026,.0018,.00029),
                  (.079,-.0012,.00086),(.172,-.0004,.00024),
                  (.391,.00071,.00035),(.483,.00078,.00015),
                  (.549,-.0016,-.00078),(.743,-.0003,-.00024),
                  (.811,.0011,.00072),(1.,.00024,.00033)])
        blink=max(P._pulse(t,.536,.021),P._pulse(t,.795,.019))
        lid=1.-.923*blink
        v=self.raw[self.ids].copy()
        a,b=self.pupil,self.brow
        v[a,0]+=x
        v[a,1]-=x*.231*np.sign(v[a,0])
        v[a,2]+=z
        centre=.117+.002*np.clip((abs(v[:,0])-.017)/.029,0.,1.)
        v[~b,2]=centre[~b]+1.337*lid*(v[~b,2]-centre[~b])
        v[~b,1]+=.00108
        v[self.white,1]-=.00055
        v[b,2]+=.00132*sin(pi*_smooth(t,.026,.193))
        r=np.asarray(pose['head'])
        result[self.ids]=(v*self.scale)@r[:3,:3].T+r[:3,3]

    def haircut(self,width):
        if self.lead:return super().haircut(width)
        # A close front under the helmet, tied low at the nape.
        self.i=6
        super().haircut(width)
        self.i=3
        self.bead('head',(0,-.092,.087),.045,.033,.031,self.hair,14,6)
        self.bead('head',(0,-.113,.077),.029,.019,.028,_DARK,14,6)
        self.bead('head',(0,-.136,.063),.047,.037,.042,self.hair,15,7)
        for s in (-1,1):
            self.tube('head',[(s*.014,-.127,.096),(s*.03,-.147,.092),
                              (s*.038,-.148,.068),(s*.033,-.146,.045),
                              (s*.009,-.14,.026)],.009,self.hair,7,ref=_Y)

    def shell(self):
        k='head'
        shell=_WHITE if self.lead else _GOLD
        n=88
        rows=[]
        # The air slots and lower bead belong to the helmet surface.
        # Mirror each opening across the sagittal plane.
        vents=((-9,-2,7,9),(3,9,7,9),(-7,1,12,14),(6,11,12,14))
        profile=(
            (146,87,113,-5),(148,99,124,-5),(152,102,127,-6),
            (157,105,130,-7),(162,106,132,-8),(169,106,133,-9),
            (183,105,132,-10),(197,103,129,-11),(203,102,127,-11),
            (209,100,125,-11),(216,97,121,-11),(226,92,114,-11),
            (235,86,107,-11),(241,81,101,-11),(247,76,95,-11),
            (255,67,84,-11),(263,55,69,-10),(269,42,52,-9),
            (273,29,37,-7),(276,15,19,-5),(277,5,6,-5))
        for i,(z,w,d,c) in enumerate(profile):
            row=[]
            for j,(x,y) in enumerate(circle(n)):
                u=asin(y)*n/tau
                radial=normal=rounding=0.
                for a,b,l,h in vents:
                    if min(abs(u-a),abs(u-b))<.25:
                        if i==l:rounding=.0038
                        if i==h:rounding=-.0038
                    if a+.5<u<b-.5 and l<i<h:
                        radial=.0062
                        normal=.0019
                rake=(.006*y-.002*cos(tau*j*2/n))*(1.-i/(len(profile)-1))
                row.append(((w*.001-radial)*x,c*.001+(d*.001-radial)*y,
                            z*.001+rake-normal+rounding))
            rows.append((k,row))
        start=len(C.faces)
        self.loft(rows,[_DARK,_DARK,_EDGE]+[shell]*(len(profile)-4))
        for j in range(n):
            u=asin(sin(tau*(j+.5)/n))*n/tau
            for a,b,l,h in vents:
                if not a<u<b:continue
                for i in range(l,h):
                    slot=_DARK if a+1<u<b-1 else _EDGE
                    C.slots[start+i*n+j]=C.indices[slot]
        # Webbing branches retain a continuous chin strap under the jaw.
        for s in (-1,1):
            self.tube(k,[(s*.086,.052,.164),(s*.081,.046,.132),
                         (s*.078,.04,.098),(s*.074,.033,.065),
                         (s*.069,.028,.045),(s*.059,.033,.029),
                         (s*.045,.044,.016),(s*.026,.057,.008),
                         (s*.01,.062,.005),(0,.063,.005)],
                      .0062,_DARK,8,.0029,_Y)
            self.tube(k,[(s*.088,-.071,.162),(s*.086,-.056,.128),
                         (s*.084,-.047,.103),(s*.082,-.031,.087),
                         (s*.076,-.002,.065),(s*.069,.028,.045)],
                      .0028,_DARK,8,.0064)
            self.bead(k,(s*.071,.025,.046),.0049,.01,.011,_EDGE,14,5,_rx(-.28))
            self.bead(k,(s*.075,.026,.046),.0019,.0041,.0041,_DARK,10,5)
            self.bead(k,(s*.105,.011,.176),.0026,.0064,.0064,_EDGE,12,5)
            self.bead(k,(s*.107,.011,.176),.0013,.0022,.0022,_METAL,10,4)
        self.bead(k,(0,.063,.005),.026,.008,.0054,_DARK,16,6)
        self.bead(k,(0,-.134,.15),.021,.009,.021,_DARK,16,6)
        self.bead(k,(0,-.141,.15),.012,.005,.012,shell,14,5)
        self.bar(k,(0,-.14,.184),.043,.005,.01,_EDGE,_rx(-.146))

    def _poses(self,t):
        q=_climb(t) if self.lead else _belay(t)
        q['seat']=q['hip']
        h=self.scale
        if self.lead:
            u=_smooth(t,*_HAND)
            curl=_rx(.35*sin(pi*u))
            centre=V((0,-.022,-.021))*h
            q['finger',1]=q['hand',1]@_frame(centre-curl@centre,curl@_rx(.087+.401*u))
            q['finger',-1]=q['hand',-1]@_frame((0,0,0),_rx(.478))
            # Slight drag of the pouch on its waist loop.
            d=V((0,-.12,.109))*h
            a,b=_curve(t,[(0.,-.03,.016),(.205,.071,.013),(.381,-.089,-.134),
                    (.522,.084,.032),(.663,-.112,.052),(.818,.058,.154),
                    (.916,-.074,-.016),(1.,.013,.018)])
            r=_ry(a)@_rx(b)
            q['chalk']=q['hip']@_frame(d-r@d,r)
        for s in (-1,1):
            if self.lead:
                hand=q['hand',s].to_3x3()
                fore=q['forearm',s].to_3x3()
                p=q['forearm',s].translation
                x=hand@_X
                u=fore@_Z
                v=hand@(_wrist(s)-V((-.002,-.033,-.043))).normalized()
                axes=_axis(u,x)
                q['carpus',s]=_frame(p,_axis(u+v,x))
                q['wrist',s]=_frame(p,axes)
                q['turn',s]=_frame(p,_half(axes,fore@_rz(-s*3*pi/8)))
            # Align the short riser between its two stitched ends, without
            # stretching the padded loop when the knee comes up.
            m=q['thigh',s]
            q['band',s]=m
            a=q['hip']@(V((s*.118,-.099,.087))*h)
            p=V((0,.004,-.125))*h
            v=m.inverted()@a-p;v.z=0
            b=m@(p+.095*h*v.normalized())
            r=_axis(a-b,q['hip'].to_3x3()@_X)
            r.col[2]=(a-b)/h
            q['riser',s]=_frame(b,r)
            if self.lead:
                q['clip',s]=q['hip']@_frame(V((s*.179,-.134,.048))*h,
                                _rz(s*.651)@_ry(-s*.244))
        return q

    def at(self,t):
        pose=self._poses(t)
        result=np.empty_like(self.raw,dtype=np.float32)
        def apply(m,v):
            return self.scale*v@m[:3,:3].T+m[:3,3]
        for key,idx,v in self.groups:
            if self.lead and key[0] in ('arm','forearm','elbow'):
                result[idx]=self.bend(pose,key,v)
                continue
            q=apply(np.asarray(pose[key]),v)
            if isinstance(key,tuple) and key[0]=='finger':
                # Blend the phalanges at the middle joint as the grip opens.
                w=np.clip((.012-v[:,2:3])/.022,0.,1.)
                q+=(apply(np.asarray(pose['hand',key[1]]),v)-q)*w*w*(3-2*w)
            if key=='chest':
                u=np.clip((.314-v[:,2:3])/.183,0.,1.)
                q+=(apply(np.asarray(pose['hip']),v)-q)*u*u*(3-2*u)
            if isinstance(key,tuple) and key[0] in ('shin','thigh','knee','forearm','arm','elbow'):
                # Compress cloth and skin on the flexor side of each joint.
                part,s=key
                leg=part in ('shin','thigh','knee')
                pivot='knee' if leg else 'elbow'
                m=np.asarray(pose[pivot,s])
                p=(q-m[:3,3])@m[:3,:3]/self.scale
                f=np.clip(((-1 if leg else 1)*p[:,1]-.009)/(.054 if leg else .037),0.,1.)
                f=f*f*(3-2*f)
                d=(.055 if leg else .036)*(1-.58*f)
                if part==pivot:p[:,2]*=1-.657*f
                elif part in ('shin','forearm'):p[:,2]=np.minimum(-d,p[:,2])
                else:p[:,2]=np.maximum(d,p[:,2])
                q=apply(m,p)
            result[idx]=q
        if self.lead:
            # Opposed thumbs close on different sides of the two lips.
            u=_smooth(t,*_HAND)
            shift=V((.021,.024,0)).lerp(V((0,.0098,0)),u)
            shift-=V((.015,.011,0))*sin(pi*u)
            w=np.repeat([0,0,.08,.22,.48,.72,.95,1,1],14)[:,None]
            for s,v in ((1,shift),(-1,V((-.004,.016,0)))):
                result[self.thumb[s]]+=w*np.array(pose['hand',s].to_3x3()@v)
            # Unload and extend the moving fingers, then settle the pads
            # onto the new lip. The planted hand remains fixed in space.
            for s,ids,a,b in self.load:
                load=(a+(b-a)*u)*(1.-.92*sin(pi*u)) if s>0 else a
                normal=pose['hand',s].to_3x3()@V((0,.73,-.684))
                result[ids]+=load[:,None]*np.asarray(normal)
        if self.lead:self.look(t,result,pose)
        return result

def _animate(name,origin,at,start,end,n):
    """Absolute Blender poses. Hold the opening and closing stances outside
    the cut. Paired linear timing keys keep all objects in sync if retimed.
    """
    C.verts[:]=at(0.)
    ob=flush(name,origin=origin)
    base=ob.shape_key_add(name='站稳',from_mix=False)
    keys=ob.data.shape_keys
    keys.name=name
    keys.use_relative=False
    base.interpolation='KEY_CATMULL_ROM'
    marks={round(n*t):title for t,title in (
        (.182,'蓄力'),(.222,'松手'),(.455,'探点'),(.5,'扣住'),(.589,'提脚'),
        (.773,'落脚'),(.817,'换重心'),(.946,'蹬伸'),(1.,'稳住'))}
    pivot=np.array(origin,dtype=np.float32)
    for j in range(1,n+1):
        key=ob.shape_key_add(name=marks.get(j,'动作 %02d'%j),from_mix=False)
        key.interpolation='KEY_CATMULL_ROM'
        key.data.foreach_set('co',(at(j/n)-pivot).ravel())
    for frame,key in ((start,base),(end,key)):
        keys.eval_time=key.frame
        keys.keyframe_insert('eval_time',frame=frame)
    action=keys.animation_data.action
    action.name='上攀 · '+name
    f=action.fcurves[0]
    for point in f.keyframe_points:point.interpolation='LINEAR'
    f.extrapolation='CONSTANT'
    f.update()
    return ob

def _cast(start,end):
    _palette()
    for lead,part,centre,n in ((True,'登攀者',V((0,0,4.1)),72),
                               (False,'地面同伴',_PARTNER,48)):
        figure=_Athlete(lead)
        ob=_animate('难度壁 · '+part,centre,figure.at,start,end,n)
        if lead:figure.dust(ob.data)

# Two directionals keep the climber-side strand in front of the overhang at
# z=7.2 m and clear of the climber's face. The last turn hangs under the
# centre beam. The returning strand runs freely down to the guiding hand.
_LOW=_local(104.65,-253.675,5.43)
_HIGH=_local(105.08,-252.6355,7.387)
_TOP=_local(104.71,-250.503,17.575)
_WHEEL=.029
_R=.0061
def _anchors():
    for pin,base in ((_LOW,_local(104.65,-253.712,5.531)),
                     (_HIGH,_local(105.08,-252.781,7.509))):
        # Bolt plate, short link and rounded steel eye.
        rod(base+.033*_Y,base-.014*_Y,.028,_METAL,13)
        rod(base-.011*_Y,base-.025*_Y,.014,_EDGE,6)
        a=base-.02*_Y-.011*_Z
        b=pin+.022*_Y+.002*_Z
        rod(a,b,.013,_EDGE,9)
        rod(a-.006*_X,b-.006*_X,.0065,_GOLD,7)
        loop(*pin,.021,.0052,_METAL,24)
        rod(pin+.021*_X-.009*_Y,pin+.021*_X+.01*_Y,.0074,_GOLD,9)
    x,y,z=_TOP
    box(x,y,17.782,.157,.278,.04,_METAL)
    for s in (-1,1):
        box(x+.068*s,y,17.85,.018,.262,.161,_EDGE)
        box(x,y+.035*s,17.682,.063,.014,.178,_EDGE)
        for sign in (-1,1):pole(x+.049*s,y+.108*sign,17.742,.042,.014,_DARK,6)
        rod((x,y+.022*s,z),(x,y+.044*s,z),.049,_METAL,18)
    rod((x,y-.026,z),(x,y+.026,z),.023,_EDGE,18)
    rod((x,y-.057,z),(x,y+.057,z),.009,_DARK,7)
    flush('难度壁 · 顶部挂点与折面导向')

def _ground(x,y,z=_R):
    return _PARTNER+_TURN@V((x,y,z))

def _strand(t):
    q=_climb(t)
    r=_belay(t)
    tie=q['hip']@(V((0,.197,.168))*_H)
    guide=r['hand',-1].translation
    brake=r['hand',1].translation
    device=r['hip']@(V((0,.216,.119))*_B)
    pts=[tie]
    def line(p,n):
        a=pts[-1]
        pts.extend(a.lerp(p,j/n) for j in range(1,n+1))
    line(_LOW,6)
    line(_HIGH,9)
    line(_TOP-_WHEEL*_X,21)
    for j in range(1,13):
        a=pi*j/12
        pts.append(_TOP+_WHEEL*(-cos(a)*_X+sin(a)*_Z))
    line(guide+.061*_Z,34)
    for a in (.022,-.018,-.049):pts.append(guide+a*_Z)
    line(device+.022*_Z,3)
    pts.extend((device+.003*_Z,device+_TURN@V((.021,0,-.011))))
    line(brake+_TURN@V((-.02,.006,.063)),3)
    pts.append(brake+.039*_Z)
    pts.append(brake-.039*_Z)
    a=pts[-1]
    b=a-.413*_Z
    c=_ground(.265,.053)
    d=_ground(.349,.053)
    for j in range(1,17):
        u=j/16
        pts.append(a*(1-u)**3+3*b*u*(1-u)**2+3*c*u*u*(1-u)+d*u**3)
    return pts

def _length(pts):
    return sum((b-a).length for a,b in zip(pts,pts[1:]))

def _loose(width):
    # Flat loose loop after the brake hand, in front of the coil.
    return [_ground(.349+.5*u,.053+width*sin(pi*u)**2)
            for u in (j/32 for j in range(33))]

def _line(t,total):
    # As slack is recovered the loose loop grows. Preserve the total
    # centreline length with a scalar solve, without scaling the rig.
    p=_strand(t)
    goal=total-_length(p)
    a=.008;b=.774
    for _ in range(17):
        m=.5*(a+b)
        extra=_loose(m)
        if _length(extra)<goal:a=m
        else:b=m
    check(abs(_length(extra)-goal)<.0001)
    return p+extra[1:]

def _sweep(points,n=10):
    """Parallel-transported sections along a continuous length of rope."""
    vertices=[]
    x=_X
    for j,p in enumerate(points):
        z=(points[min(j+1,len(points)-1)]-points[max(0,j-1)]).normalized()
        y=z.cross(x).normalized()
        x=y.cross(z)
        vertices.extend(p+_R*(a*x+b*y) for a,b in circle(n))
    return np.array(vertices,dtype=np.float32)

def _cord(points,n=10):
    v=_sweep(points,n)
    f=[face for j in range(len(points)-1) for face in bridge(n,True,n*j)]
    f.extend((tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))))
    mesh(v,f,_ROPE,True)

def _rope(start,end):
    total=_length(_strand(0))+_length(_loose(.227))
    _cord(_line(0,total))
    line=_animate('难度壁 · 保护绳',V((0,-1.5,8.8)),
                  lambda t:_sweep(_line(t,total)),start,end,72)
    coil=[]
    for j in range(397):
        a=tau*j/36
        r=.299-.0139*j/36
        d=r*(1+.027*sin(3*a)+.009*sin(5*a))
        coil.append(_ground(.849+1.134*d*sin(a),.053-.299+d*cos(a)))
    _cord(coil,8)
    flush('难度壁 · 地垫绳圈')
    line['总长 (m)']=round(total+_length(coil),3)

def build(start,end):
    """Build once after cliff and the crowd, with inclusive shot bounds."""
    if not start<end:raise ValueError('end must follow start')
    collection('04 · 体育运动/攀岩场 · 2026/顶绳训练')
    with place('难度壁 · 顶绳训练',_X0,_Y0,pi) as root:
        _cast(start,end)
        _anchors()
        _rope(start,end)
        root['起帧']=start
        root['止帧']=end
        root['动作']='右手由绿点移至紫点，右脚跟步，转移重心后蹬伸'
        root['标注']='原创配景。岩点按墙面重建模型布设。'
    return root
