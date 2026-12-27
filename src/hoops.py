"""An original set shot on the centre court in the northern row.

All motion is staged. Local +Y is north and +X is the player's right. The
lifting motion, flight, elastic passage through the mesh and resting pose
are retimed together. Nominal timing is 80 frames at 24 frames per second.
"""
from core import *
from materials import mat,new
import core as C
import people as P
from people import _X,_Y,_Z,_ry,_rx,_rz,_frame,_axis,_half,_ik,_ring
from ascent import _arm,_leg,_curve,_smooth

# Existing floor, backboard and orange ring from sport.east_fields.
_ORIGIN=V((210.55,-52.18,.172))
_TARGET=V((.133,4.601,3.051))
_RIM_LOCAL=V((0,2.663,3.051))
_H=P.height(0)/P._H
_RADIUS=.119
_GRAVITY=9.81/24**2
_RELEASE=39.
_SWISH=65.
_COUNT=79.
_START=V((.133,.398,2.171))
_END=_TARGET-.016*_Y
_V0=(_END-_START)/(_SWISH-_RELEASE)+.5*_GRAVITY*(_SWISH-_RELEASE)*_Z
_MOTION=[
#     f         x      y       z       lean   twist   roll   gaze  heel
    (0.,      .012, -.058,   .864,    .134,   .034, -.018,  .102, 0.),
    (5.,      .016, -.072,   .842,    .154,   .043, -.031,  .136, 0.),
    (11.,     .006, -.046,   .874,    .125,   .052, -.014,  .221, 0.),
    (19.,    -.012, -.174,   .704,    .328,   .061,  .026,  .244, 0.),
    (25.,    -.009, -.166,   .718,    .289,   .064,  .019,  .238, 0.),
    (31.,     .004, -.126,   .754,    .231,   .044,  .012,  .248, 0.),
    (35.,     .012, -.071,   .825,    .178,   .049, -.005,  .279, .011),
    (37.,     .019, -.039,   .894,    .133,   .072, -.022,  .296, .101),
    (39.,     .021,  .003,   .964,    .068,   .118, -.061,  .341, .322),
    (41.,     .019,  .011,   .968,    .047,   .121, -.083,  .398, .35),
    (44.,     .017,  .014,   .945,    .045,   .127, -.094,  .468, .22),
    (49.,     .009,  .004,   .883,    .062,   .135, -.088,  .516, 0.),
    (57.,     .006,  .001,   .899,    .073,   .107, -.064,  .466, 0.),
    (66.,     .011,  .009,   .898,    .093,   .076, -.041,  .256, 0.),
    (73.,     .013,  .016,   .891,    .108,   .035, -.031,  .069, 0.),
    (79.,     .012,  .017,   .893,    .11,    .024, -.018, -.071, 0.)]

def _brake(q,a,b):
    """Integral of a smooth step, in nominal frame units."""
    s=clamp((q-a)/(b-a))
    return (b-a)*s**3*(1-.5*s)+max(0.,q-b)

def _flight(q):
    return _START+q*_V0-.5*_GRAVITY*q*q*_Z

_DROP=_COUNT-_SWISH
_MESH_DV=(_RADIUS+.00342-_flight(_COUNT-_RELEASE).z)/_brake(_DROP,.21,3.27)
def _ball(f):
    f=float(f)
    if f<_RELEASE:
        x,=_curve(f,[(0.,.041),(6.,.026),(18.,.039),(28.,.103),(35.,.129),(39.,.133)])
        y=P._profile(f,[(0.,.433,-.011),(5.,.392,0.),(11.,.421,0.),
                       (19.,.419,0.),(27.,.406,-.007),(33.,.354,-.014),
                       (36.,.31,-.009),(37.6,.293,0.),(38.,.302,.034),
                       (39.,_START.y,_V0.y)])
        z=P._profile(f,[(0.,1.287,-.009),(5.,1.184,0.),(10.,1.226,0.),
                       (19.,.971,0.),(24.,1.051,.031),(31.,1.382,.047),
                       (35.,1.552,.053),(36.,1.628,.094),(37.,1.758,.163),
                       (38.,1.946,.206),(39.,_START.z,_V0.z)])
        return V((x,y,z))
    b=_flight(f-_RELEASE)
    if f<=_SWISH:return b
    # Smooth impulse as the ball loads the net. Inside the ring the forward
    # speed drops and the centre of mass continues down through the mesh.
    q=f-_SWISH
    b.y-=(float(_V0.y)-.012)*_brake(q,.0,2.15)
    b.z+=_MESH_DV*_brake(q,.21,3.27)
    return b

def ball_at(frame,start,end):
    """World centre of the basketball, for camera blocking."""
    return tuple(_ORIGIN+_ball(_COUNT*clamp((frame-start)/(end-start))))

def _cup(f,s):
    # The ball gradually rolls from the palm to the shooting fingertips.
    if s<0:
        yaw,pitch=_curve(f,[(0.,-1.253,.107),(8.,-1.344,.164),(19.,-1.401,.261),
                            (27.,-1.384,.193),(34.,-1.334,.123),(36.,-1.386,.083)])
        y,z=.138,.083
        t=min(f,36.)
    else:
        yaw,pitch,y,z=_curve(f,[
            (0.,1.221,.195,.138,.082),(5.,1.234,.274,.138,.082),
            (12.,1.18,.256,.138,.082),(20.,1.325,.362,.138,.082),
            (27.,.945,.524,.138,.082),(32.,.371,.714,.138,.082),
            (35.,.193,.996,.138,.083),(36.,.149,.96,.139,.094),
            (37.,.099,.772,.143,.111),(38.,.072,.387,.145,.15),
            (38.5,.052,.12,.143,.197),(39.,.041,-.238,.123,.263)])
        t=min(f,_RELEASE)
    roll,=_curve(f,[(0.,.765),(5.,1.048),(12.,.94),(20.,1.346),
                      (25.,1.052),(29.,.456),(33.,.068),(36.,0.)])
    r=_rz(yaw)@_rx(pitch)@_ry(s*roll)
    w=_ball(t)-r@V((0,y,z))
    return w,r,y,z

def _hands(s,f,shoulder):
    stop=_RELEASE if s>0 else 36.
    wrist,rot,_,_=_cup(f,s)
    if f>stop:
        # Hold a soft goose-neck on the shooting side. The guide hand
        # opens and separates just before the final push.
        if s>0:
            dx,dy,dz,yaw,pitch=_curve(f,[
                (39.,-.06,.171,.507,.041,-.238),(40.,-.046,.223,.496,.072,-.976),
                (42.,-.039,.261,.477,.113,-1.618),(45.,-.035,.274,.461,.117,-1.705),
                (56.,-.041,.291,.428,.103,-1.591),(63.,-.036,.329,.383,.086,-1.526),
                (71.,.021,.386,.096,.284,-1.408),(79.,.044,.22,-.304,.647,-1.731)])
            wrist=wrist.lerp(shoulder+V((dx,dy,dz)),_smooth(f,39.,40.6))
        else:
            x,y,z,yaw,pitch=_curve(f,[
                (36.,wrist.x,wrist.y,wrist.z,-1.386,.083),(37.,-.041,.287,1.714,-1.325,.032),
                (40.,-.116,.321,1.804,-1.246,-.114),(44.,-.174,.314,1.693,-1.121,-.342),
                (52.,-.215,.321,1.385,-1.084,-.89),(63.,-.251,.201,1.085,-1.392,-1.445),
                (73.,-.259,.077,.892,-1.426,-2.165),(79.,-.265,.06,.855,-1.484,-2.31)])
            wrist=V((x,y,z))
            if f<37.:
                # Retain the vertical velocity while withdrawing the guide.
                wrist+=(_ball(f)-_ball(36.))*(37.-f)**2
                wrist.x-=.004*sin(pi*(f-36.))**2
        rot=_rz(yaw)@_rx(pitch)
    return _frame(wrist,rot)

def _pose(f):
    x,y,z,lean,twist,roll,gaze,heel=_curve(f,_MOTION)
    h=_H
    hip=V((x,y,z))
    belt=_rz(-.061+.053*_smooth(f,26,43))@_ry(.011)
    spine=_rz(twist)@_rx(-lean)@_ry(roll)
    look=_rz(-.045+.029*_smooth(f,18,43))@_rx(gaze)@_ry(.009)
    q={'hip':_frame(hip,belt),'chest':_frame(hip,spine),
       'head':_frame(hip+spine@V((0,.013*h,.56*h)),look)}
    for s in (1,-1):
        toe=_rz(-.088 if s>0 else .205)
        pitch=_rx(-heel)
        p=V((.156*s,.075*s,0))
        offset=(.158*h)*(_Y-pitch@_Y)
        offset.z+=h*max(0.,max((a-.158)*sin(heel)-b*cos(heel) for a,b in P._FOOT[-2:]))
        mat=_frame(p+toe@offset,toe@pitch)
        q['foot',s]=q['toe',s]=mat
        ankle=mat@(_Z*(P._ANKLE*h))
        root=q['hip']@V((s*P._HIP*h,0,0))
        _leg(q,s,root,ankle,V((s*.188,1,0)),h)
        shoulder=q['chest']@V((s*.189*h,0,P._SHOULDER*h))
        grip=_hands(s,f,shoulder)
        q['hand',s]=grip
        relax=_smooth(f,59,72) if s>0 else _smooth(f,43,57)
        pole=V((s*.297,.157,-1)).lerp(V((s*.469,-1.,-.84)),relax)
        _arm(q,s,shoulder,grip.translation,pole,h)
    return q

# Four fingertips on each side. While cradling, each has a short tangent
# from the knuckle and wraps around a parallel section of the ball. Once
# the ball rolls past the palm, transition to fingertip contact and release.
_DIGITS=((-.028,.082,.0095),(-.009,.09,.0098),(.01,.086,.0091),(.028,.071,.0084))
def _digits(f,s):
    _,_,cy,cz=_cup(f,s)
    u=_smooth(f,39,42) if s>0 else _smooth(f,36,39)
    relax=_smooth(f,63,79) if s>0 else _smooth(f,46,68)
    rings=[]
    for j,(x,length,width) in enumerate(_DIGITS):
        x*=s
        y0=.009;z0=.08
        d=hypot(cy-y0,cz-z0)
        r=sqrt((_RADIUS+width-.0007)**2-x*x)
        line=sqrt(max(0,d*d-r*r))
        if line<=length:
            phi=acos(clamp(r/d))-atan2(cz-z0,cy-y0)
        else:
            phi=atan2(cy-y0,cz-z0)-acos(clamp((d*d+length*length-r*r)/(2*d*length)))
        center=[]
        for k in range(11):
            p=k/10
            l=p*length
            if l<=line:y,z=y0+l*sin(phi),z0+l*cos(phi)
            else:
                a=phi+(l-line)/r
                y,z=cy-r*cos(a),cz+r*sin(a)
            turn=(.83-.17*relax if s>0 else .39+.346*relax)+j*.025
            a=p*turn
            y=mix(y,y0+length*(1-cos(a))/turn,u)
            z=mix(z,z0+length*sin(a)/turn,u)
            center.append(V((x*(1+.29*u*p),y,z)))
        for k,p in enumerate(center):
            z=(center[min(k+1,10)]-center[max(k-1,0)]).normalized()
            y=z.cross(_X).normalized()
            x=y.cross(z)
            width0=width*(1.,1.,.956,.94,.996,.957,.948,.965,.95,.956,.979)[k]
            rings.append([p+width0*(x*a+y*b) for a,b in circle(8)])
            if k==10:
                for phi in (.51,1.02,1.52):
                    rings.append([p+width0*(cos(phi)*(x*a+y*b)+sin(phi)*z) for a,b in circle(8)])
    return rings

_OUTER='秋衣 · 衣球衫'
_NAVY='秋衣 · 长裤球场'
_TEE='秋衣 · 拼色墨蓝'
_RED='秋衣 · 拼色亮橙'
_IVORY='秋衣 · 露'
_RUBBER='训练球 · 球皮'
_INK='训练球 · 嵌缝'
def _palette():
    P.init()
    if _OUTER in mats:return
    for key,color in ((_OUTER,'efe7d4'),(_NAVY,'203e55'),(_TEE,'182533'),(_RED,'d65429')):
        P._cloth(key.split(' · ')[1],color)
    for i,c in enumerate(('13131a','211e21','241e1f')):
        mat('训练 · 短发 '+str(i),c,.619,.0,spec=.127,
            grain=(194,.766,.0014))
    mat(_INK,'2a1c1c',.722)
    leather=mat(_RUBBER,'d56527',.634,spec=.273)
    nt=leather.node_tree;link=nt.links.new
    tex=new(nt,'TexCoord',-804,233)
    grain=new(nt,'TexVoronoi',-579,180)
    grain.inputs['Scale'].default_value=76.
    bump=new(nt,'Bump',-234,149)
    bump.inputs['Strength'].default_value=.37
    bump.inputs['Distance'].default_value=.00061
    bump.invert=True
    link(tex.outputs['Generated'],grain.inputs['Vector'])
    link(grain.outputs['Distance'],bump.inputs['Height'])
    link(bump.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])

class _Shooter(P._Suit):
    def __init__(self):
        super().__init__(0,'shot')
        self.coat,self.leg,self.trim=_OUTER,_NAVY,_RED
        self.lower()
        self.jersey()
        self.head()
        for s in (-1,1):
            self.arm(s)
            self.hand(s)
        self.prepare()

    def haircut(self,width):
        # Unequal short tufts and a swept crown. Use the same head-space
        # attachment as the ears and hairline, including through the dip.
        self.hair='训练 · 短发 0'
        super().haircut(width)
        import random
        g=random.Random(1717)
        for cloud in range(3):
            for j in range(23):
                a=(j-11)/10.4+g.uniform(-.04,.04)
                theta=a*(1.475 if cloud==1 else 1.293)
                phi=(1.579,.944,.169)[cloud]+g.uniform(-.107,.147)
                step=(.932,1.175,.765-.306*abs(a))[cloud]
                line=[]
                for k in range(7):
                    u=k/6.
                    b=theta*(.92+.08*sin(pi*u))-.209*(1-u)+.081*sin(pi*u+1.18*j)
                    v=phi-u*step
                    scale=1.-.063*(1-u)+.137*sin(pi*u)+.039*u+.019*sin(4.3*j)
                    line.append((.088*width*sin(b)*cos(v)*scale,
                                 -.008-.115*cos(b)*cos(v)*scale,
                                 .142+.11*sin(v)*scale))
                scale=g.uniform(.68,1.12)
                self.tube('head',line,[w*scale for w in (.004,.008,.011,.011,.008,.005,.00094)],
                          '训练 · 短发 '+str(g.randrange(3)),5,ref=_X)
    def jersey(self):
        rows=[];n=28
        for j,(z,w,d,b) in enumerate([
                (-.034,.18,.128,.002),(-.026,.188,.132,.002),(-.017,.189,.134,.002),
                (.015,.187,.132,.002),(.068,.194,.128,.001),(.091,.184,.124,0),
                (.126,.189,.128,-.002),(.18,.173,.119,-.006),(.245,.181,.122,-.004),
                (.318,.19,.128,-.003),(.37,.198,.133,-.001),(.409,.208,.124,-.003),
                (.444,.217,.111,-.003),(.473,.201,.098,-.006),(.497,.148,.085,-.004),
                (.516,.097,.074,0),(.524,.079,.067,.001)]):
            pts=_ring(0,b,z,w,d,n,.907,.054 if j<8 else .017,.872*j,.008 if j<8 else .002)
            rows.append(('chest',pts))
        a=len(C.faces)
        self.loft(rows,[_NAVY,_RED]+[self.coat]*13+[_NAVY])
        for j in range(2,13):
            for i in (0,n//2):
                for k in (-2,-1,0,1):
                    col=_RED if (k==-2 and i==0) or (k==1 and i!=0) else _NAVY
                    C.slots[a+j*n+(i+k)%n]=C.indices[col]
        self.shape('chest',[(0,.004,.472,.081,.072),(0,.005,.518,.067,.064),
                            (0,.008,.558,.056,.058),(0,.012,.629,.061,.06)],self.skin,16)
        # Plain sewn practice number, conformed separately to front and back.
        def surface(side,x,z):
            def edge(row):
                pts=sorted((v for v in row if v[1]*side>.044))
                for a,b in zip(pts,pts[1:]):
                    if a[0]<=x<=b[0]:break
                return mix(a[1],b[1],clamp((x-a[0])/(b[0]-a[0])))
            for a,b in zip(rows,rows[1:]):
                if b[1][0][2]>=z:break
            return mix(edge(a[1]),edge(b[1]),clamp((z-a[1][0][2])/(b[1][0][2]-a[1][0][2])))+.0036*side
        for side in (-1,1):
            m=.828 if side>0 else 1.
            for points in (((-.068,.045),(-.047,.067),(-.037,.066),(-.037,0),(-.037,-.069)),
                           ((-.006,.061),(.028,.061),(.068,.061),(.069,.052),
                            (.052,.017),(.035,-.018),(.014,-.071))):
                line=[]
                for u,v in points:
                    x=-side*m*u;z=.335+m*v
                    line.append((x,surface(side,x,z),z))
                seam=[]
                for p,q in zip(line,line[1:]):
                    n=max(1,round((V(p)-V(q)).length/.008))
                    for j in range(n):
                        x,y,z=V(p).lerp(V(q),j/n)
                        seam.append((x,surface(side,x,z),z))
                self.tube('chest',seam+[line[-1]],.0039,_NAVY,8,.012*m,ref=_Y)
            # Double stitch along the shoulder; the edge is folded over.
            for sign in (-1,1):
                for dz in (0.,.004):
                    line=[]
                    for i in range(12):
                        x=(.069+.102*i/11)*sign
                        z=.459-.025*(i/11)**2+dz
                        line.append((x,surface(side,x,z)-side*.002,z))
                    self.tube('chest',line,.00112,_NAVY,5,.00123,ref=_Y)

    def lower(self):
        self.shape('hip',[(0,-.019,-.104,.11,.083),(0,-.015,-.078,.154,.106),
                   (0,-.01,-.015,.175,.119),(0,-.004,.044,.171,.111),
                   (0,-.002,.095,.148,.101)],self.leg,20,.819)
        for s in (1,-1):
            self.shoe(s)
            lo='shin',s;mid='knee',s;hi='thigh',s
            # Quarter tights, white striped socks and a soft shorts hem.
            rows=[];colors=[]
            for j,(key,z,w,d,b,col) in enumerate((
                    (lo,.057,.038,.044,0,_IVORY),(lo,.091,.041,.046,0,_IVORY),
                    (lo,.143,.045,.049,-.008,_IVORY),(lo,.167,.047,.055,-.01,_IVORY),
                    (lo,.175,.048,.055,-.01,_NAVY),(lo,.185,.05,.057,-.01,_IVORY),
                    (lo,.191,.05,.057,-.01,_RED),(lo,.211,.052,.059,-.01,_IVORY),
                    (lo,.216,.052,.06,-.01,_TEE),(lo,.264,.054,.059,-.01,_TEE),
                    (lo,.348,.049,.05,-.004,_TEE),(mid,-.029,.051,.052,-.001,_TEE),
                    (mid,.003,.053,.056,.005,_TEE),(mid,.034,.054,.057,.008,_TEE),
                    (hi,-.338,.059,.063,.008,_TEE),(hi,-.313,.064,.073,.009,_TEE),
                    (hi,-.318,.083,.094,.004,_NAVY),(hi,-.308,.086,.095,.004,_IVORY),
                    (hi,-.299,.085,.094,.004,_RED),(hi,-.274,.087,.095,.005,_NAVY),
                    (hi,-.164,.089,.103,.006,_NAVY),(hi,-.091,.093,.114,.007,_NAVY),
                    (hi,-.028,.093,.116,.004,_NAVY),(hi,.053,.078,.099,.002,_NAVY))):
                ring=_ring(0,b,z,w,d,16,.911,.042 if j>=16 else .011,.74*j+s*.61,
                           .007 if j>=16 else .001)
                rows.append((key,ring))
                if j:colors.append(col)
            self.loft(rows,colors)

    def arm(self,s):
        lo='forearm',s;mid='elbow',s;hi='arm',s
        rows=[];colors=[]
        for j,(key,z,w,d,col) in enumerate((
                (lo,-.009,.026,.022,self.skin),(lo,.024,.03,.023,self.skin),
                (lo,.047,.032,.026,self.skin),(lo,.098,.037,.037,self.skin),
                (lo,.149,.046,.044,self.skin),(lo,.189,.045,.043,self.skin),
                (mid,-.022,.041,.041,self.skin),(mid,.003,.041,.043,self.skin),
                (mid,.026,.043,.042,self.skin),(hi,-.228,.046,.049,self.skin),
                (hi,-.197,.051,.052,self.skin),(hi,-.149,.053,.061,self.skin),
                (hi,-.141,.057,.066,_TEE),(hi,-.13,.059,.067,_RED),
                (hi,-.122,.061,.068,_TEE),(hi,-.061,.069,.079,_TEE),
                (hi,.004,.071,.075,_TEE),(hi,.037,.057,.062,_TEE),
                (hi,.057,.037,.044,_TEE),(hi,.064,.016,.017,_TEE))):
            rows.append((key,_ring(0,0,z,w,d,16,.918,.019 if j>11 else .005,j,.0014)))
            if j:colors.append(col)
        self.loft(rows,colors)
        if s>0:self.shape(lo,[(0,0,.024,.031,.026),(0,0,.029,.033,.028),
                              (0,0,.058,.035,.03),(0,0,.06,.033,.028)],_IVORY,14)
        self.bead(lo,(0,0,0),.027,.025,.025,self.skin,11,6)

    def hand(self,s):
        k='hand',s
        self.shape(k,[(0,0,-.014,.021,.02),(0,0,.009,.031,.021),
                     (0,0,.043,.038,.021),(0,.001,.068,.041,.017),
                     (0,.002,.082,.04,.014),(0,.002,.091,.034,.011)],self.skin,16,.827)
        self.tube(k,[(-s*.018,.004,.022),(-s*.032,.007,.035),
                     (-s*.044,.011,.049),(-s*.054,.019,.066),(-s*.064,.026,.08),
                     (-s*.066,.028,.086)],[.017,.016,.014,.012,.011,.006],self.skin,10)
        pts=_digits(0,s)
        for j in range(4):
            self.loft([(('digits',s),row)for row in pts[14*j:14*j+14]],self.skin)

    def at(self,t):
        f=t*_COUNT
        pose=_pose(f)
        result=np.empty_like(self.raw,dtype=np.float32)
        for key,idx,v in self.groups:
            if isinstance(key,tuple) and key[0]=='digits':
                s=key[1];v=np.asarray(_digits(f,s)).reshape((-1,3))
                key='hand',s
            m=np.asarray(pose[key])
            scale=1. if isinstance(key,tuple) and key[0]=='hand' else self.scale
            q=(v*scale)@m[:3,:3].T+m[:3,3]
            if key=='chest':
                a=np.asarray(pose['hip'])
                u=np.clip((.287-v[:,2:3])/.275,0.,1.)
                q+=((v*scale)@a[:3,:3].T+a[:3,3]-q)*u*u*(3-2*u)
            if key in ('hip',('thigh',-1),('thigh',1)):
                # Hold the upper shorts just inside the jersey at the waist.
                a=np.asarray(pose['hip'])
                p=(q-a[:3,3])@a[:3,:3]/scale
                u=np.clip((p[:,2:3]+.104)/.068,0.,1.)
                r=np.maximum(1.,np.hypot(p[:,0:1]/.166,p[:,1:2]/.11))
                p[:,:2]*=1+(1/r-1)*u*u*(3-2*u)
                q=(p*scale)@a[:3,:3].T+a[:3,3]
            if isinstance(key,tuple) and key[0] in ('arm','elbow','forearm'):
                a=np.asarray(pose['elbow',key[1]])
                p=(q-a[:3,3])@a[:3,:3]/scale
                u=np.clip((p[:,1]-.009)/.04,0.,1.)
                d=.036*(1-.56*u)
                if key[0]=='elbow':p[:,2]*=1-.64*u
                elif key[0]=='forearm':p[:,2]=np.minimum(-d,p[:,2])
                else:p[:,2]=np.maximum(d,p[:,2])
                q=(p*scale)@a[:3,:3].T+a[:3,3]
            result[idx]=q
        return result

def _density(f):
    """Increase sampling around the two releases without changing speed."""
    u=2*f;d=2.
    for a,b,gain in ((34.,38.,16.),(37.,41.,52.)):
        x=clamp((f-a)/(b-a))
        u+=gain*x*x*(3-2*x)
        d+=gain*6*x*(1-x)/(b-a)
    return u,d

def _sample(j):
    a=0.;b=_COUNT
    for _ in range(35):
        m=.5*(a+b)
        if _density(m)[0]<j:a=m
        else:b=m
    return m/_COUNT

def _shape(ob,at,start,end,count,marks,shoot=False):
    base=ob.shape_key_add(name='准备',from_mix=False)
    keys=ob.data.shape_keys;keys.name=ob.data.name
    keys.use_relative=False
    base.interpolation='KEY_CATMULL_ROM'
    for j in range(1,count+1):
        block=ob.shape_key_add(name=marks.get(j,'姿态 %03d'%j),from_mix=False)
        block.interpolation='KEY_CATMULL_ROM'
        block.data.foreach_set('co',at(_sample(j) if shoot else j/count).ravel())
    frames=(0.,34.,37.,38.,41.,_COUNT) if shoot else (0.,_COUNT)
    factor=block.frame/count
    for f in frames:
        keys.eval_time=factor*_density(f)[0] if shoot else block.frame*f/_COUNT
        keys.keyframe_insert('eval_time',frame=mix(start,end,f/_COUNT))
    action=keys.animation_data.action
    action.name='罚球 · '+ob.data.name
    fc=action.fcurves[0];pts=fc.keyframe_points
    for j,k in enumerate(pts):
        if not shoot:
            k.interpolation='LINEAR'
            continue
        # Exact cubic inverse clock. Knot values and slopes agree on both
        # sides, including the transition back to ordinary half-frame poses.
        k.interpolation='BEZIER'
        k.handle_left_type=k.handle_right_type='FREE'
        slope=factor*_density(frames[j])[1]*_COUNT/(end-start)
        for side,field in ((-1,'handle_left'),(1,'handle_right')):
            if not 0<=j+side<len(pts):continue
            delta=(pts[j+side].co.x-k.co.x)/3
            setattr(k,field,(k.co.x+delta,k.co.y+slope*delta))
    fc.extrapolation='CONSTANT'
    fc.update()

def _player(start,end):
    suit=_Shooter()
    C.verts[:]=suit.at(0.)
    actor=flush('东场 · 投篮者',origin=(0,0,0))
    _shape(actor,suit.at,start,end,226,
           {10:'持稳',38:'屈膝',64:'举球',80:'放开辅助手',120:'出手',154:'压腕',
            172:'跟随',198:'中篮',226:'收势'},True)

def _spin(f):
    # Positive X gives backspin for a shot towards +Y.
    if f<_RELEASE:
        return P._profile(f,[(0.,.224,.015),(6.,.311,0.),(12.,.307,0.),
                             (21.,.429,0.),(34.,.225,0.),(37.,.367,.136),
                             (_RELEASE,1.192,.592)])
    return 1.192+.592*(f-_RELEASE)-.463*_brake(f-_SWISH,.12,3.07)

def _orange():
    # Pebbled leather and four continuous curved seams, original geometry.
    m,n=40,80;r=_RADIUS
    points=[(0,0,-r)]
    for i in range(1,m):
        a=pi*(i/m-.5)
        points.extend((r*cos(a)*x,r*cos(a)*y,r*sin(a))for x,y in circle(n))
    top=len(points);points.append((0,0,r))
    faces=[(0,1+(j+1)%n,1+j)for j in range(n)]
    for i in range(m-2):faces.extend(bridge(n,True,1+n*i))
    faces.extend((top-n+j,top-n+(j+1)%n,top)for j in range(n))
    mesh(points,faces,_RUBBER,True)
    turn=_ry(.316)@_rz(-.241)
    def seam(pts):
        v=[];faces=[];k=8
        for i,p in enumerate(pts):
            z=turn@p
            t=turn@(pts[(i+1)%len(pts)]-pts[i-1])
            x=z.cross(t).normalized()
            v.extend((r-.00051+.00093*b)*z+.00245*a*x for a,b in circle(k))
            faces.extend(tuple(j%(k*len(pts)) for j in q)for q in bridge(k,True,i*k))
        mesh(v,faces,_INK,True)
    seam([V((x,y,0))for x,y in circle(104)])
    seam([V((x,0,z))for x,z in circle(104)])
    for s in (-1,1):
        pts=[]
        for x,z in circle(108):
            a=.372+.476*z*z
            pts.append(V((x*cos(a),s*sin(a),z*cos(a))))
        seam(pts)
    return flush('东场 · 篮球',origin=(0,0,0))

def _motion(start,end):
    ball=_orange()
    ball['球径 (m)']=2*_RADIUS
    ball['出手帧']=mix(start,end,_RELEASE/_COUNT)
    ball['过圈帧']=mix(start,end,_SWISH/_COUNT)
    def key(frame,f):
        ball.location=_ball(f)
        ball.rotation_euler.x=_spin(f)
        ball.keyframe_insert('location',frame=frame)
        ball.keyframe_insert('rotation_euler',index=0,frame=frame)
    # Quarter-frame interpolation keeps the ball and fingertips together
    # during motion blur, including a shutter centred on the release.
    for f in sorted({j*.25 for j in range(317)}|{36+j/16 for j in range(65)}):
        key(mix(start,end,f/_COUNT),f)
    act=ball.animation_data.action
    act.name='罚球 · 抛物线与回旋'
    for fc in act.fcurves:
        fc.extrapolation='CONSTANT'
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        fc.update()

class _Net:
    """Work on one copy of the existing mesh. Only vertices in the white
    diamond net move. Collapse coincident cord ends into shared simulation
    nodes, then restore the exact original cross sections at each sample.
    """
    def __init__(self,me):
        self.base=np.array([v.co for v in me.vertices],dtype=np.float32)
        self.indices=sorted({i for p in me.polygons if me.materials[p.material_index].name=='网白'
                             for i in p.vertices})
        check(len(self.indices)==96*8)
        verts=self.base[self.indices].astype(float).reshape(-1,2,4,3)
        points=verts.mean(axis=2)
        self.offset=verts-points[:,:,None,:]
        self.center=np.array(_RIM_LOCAL)
        _,first,remap=np.unique(np.round(points.reshape(-1,3),5),axis=0,
                                return_index=True,return_inverse=True)
        self.rest=points.reshape(-1,3)[first]-self.center
        check(len(self.rest)==60)
        self.edges=remap.reshape(-1,2)
        self.free=self.rest[:,2]<-.017
        self.depth=-self.rest[:,2]-.005
        self.axes=points[:,1]-points[:,0]
        self.lengths=np.linalg.norm(self.axes,axis=1,keepdims=True)
        self.axes/=self.lengths

    def move(self,f):
        q=f-_SWISH
        if q<=-.25 or q>=14:return self.rest
        p=self.rest.copy()
        angle,=_curve(q,[(-.25,0.),(.18,.029),(1.,.235),(2.7,.389),
                         (3.46,.41),(5.,.212),(7.12,-.121),(10.18,.049),
                         (12.71,-.012),(14.,0.)])
        d=self.depth
        radius=np.linalg.norm(self.rest[:,:2],axis=1)
        inside=self.rest[:,1]*(1-.223/radius)
        p[:,1]-=d*sin(angle)+inside*(1-cos(angle))
        p[:,2]+=d*(1-cos(angle))-inside*sin(angle)
        v=d/.468
        pulse=np.exp(-((q-.39-4.86*d)/1.2)**2)
        p[:,1]-=.032*np.sin(pi*v)*pulse
        p[:,0]+=.012*v*v*sin(.85*q)*sin(pi*clamp(q/14))**2
        p[~self.free]=self.rest[~self.free]
        # Project the moving cords away from the spherical ball. Distribute
        # each displacement to the ends of that segment, pinning the rim.
        ball=np.array(_ball(f)-_TARGET)*(-1,-1,1)
        a,b=self.edges.T
        mass=self.free.astype(float)
        for _ in range(112):
            # Project centreline lengths, respecting both fixed upper ends.
            v=p[b]-p[a]
            stretch=1-self.lengths/np.linalg.norm(v,axis=1,keepdims=True)
            fix=.443*v*stretch/(mass[a]+mass[b])[:,None]
            np.add.at(p,a,fix*mass[a,None])
            np.add.at(p,b,-fix*mass[b,None])
            if q>=4.5:continue
            u=p[b]-p[a];r=p[a]-ball
            t=np.clip(-np.sum(r*u,axis=1)/np.sum(u*u,axis=1),0.,1.)
            out=r+u*t[:,None]
            distance=np.linalg.norm(out,axis=1,keepdims=True)
            pressure=np.maximum(.1225-distance,0.)
            x=(1-t)*mass[a];y=t*mass[b]
            delta=out*pressure/(distance*np.maximum(.0001,x*x+y*y)[:,None])
            np.add.at(p,a,.51*x[:,None]*delta)
            np.add.at(p,b,.51*y[:,None]*delta)
        return p

    def at(self,t):
        f=_SWISH-1.+15.*t
        v=self.base.copy()
        if f<=_SWISH-.25 or f>=_COUNT:return v
        ends=self.move(f)[self.edges]+self.center
        axes=ends[:,1]-ends[:,0]
        axes/=np.linalg.norm(axes,axis=1,keepdims=True)
        # Shortest rotation from the old cord direction to the new one.
        k=np.cross(self.axes,axes)[:,None,None,:]
        c=np.sum(self.axes*axes,axis=1)[:,None,None,None]
        b=np.cross(k,self.offset)
        new=ends[:,:,None,:]+self.offset+b+np.cross(k,b)/(1+c)
        v[self.indices]=new.reshape(-1,3)
        return v

def _swish(start,end):
    import sport
    # Look up by the surveyed basket, not Blender's auto-generated suffix.
    target=_ORIGIN+_TARGET
    posts=[o for o in DB.objects if o.type=='MESH' and o.data==sport.assets['hoop']
           and o.parent and o.parent.name=='篮球场 · 东区北端'
           and (o.location+o.rotation_euler.to_matrix()@_RIM_LOCAL-target).length<.001]
    check(len(posts)==1)
    ob=posts[0]
    ob.data=ob.data.copy()
    ob.data.name='东场 · 中列北端篮网'
    net=_Net(ob.data)
    _shape(ob,net.at,mix(start,end,(_SWISH-1)/_COUNT),end,120,
           {8:'进圈',21:'撑网',33:'出网',62:'摆回',120:'静止'})

def build(start,end):
    """After sport.build(), with the inclusive action interval in frames."""
    if not start<end:raise ValueError('end must follow start')
    _palette()
    collection('04 · 体育运动/东操场/罚球练习')
    with place('东场 · 罚球练习',_ORIGIN.x,_ORIGIN.y,z=_ORIGIN.z) as root:
        _player(start,end)
        _motion(start,end)
        root['起帧']=start
        root['止帧']=end
        root['动作']='北排中列，定点投篮。球员及动作是原创配景。'
    _swish(start,end)
    return root
