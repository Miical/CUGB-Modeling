"""A field notebook on the way to the library.

One original adult figure, facing north. The outer stairs are measured in
the coordinate frame of library.flights. The foot that is supporting the
body remains on its tread while the other clears two successive nosings.
The scene contains ordinary location curves and absolute mesh shape keys.
"""
from core import *
import core as C
import people as P
from people import _X,_Y,_Z,_rx,_ry,_rz,_frame,_axis,_half,_ring
from ascent import _curve,_smooth,_leg
from materials import mat
from functools import lru_cache

_H=P.height(1)/P._H
_WIDTH=1-.081+.031*sin(2.057)
_X0,_Y0=137.50,-8.691
_FIRST,_LAST=-4,50
_PAUSE=27
_TITLE='图书馆 · 携簿上阶'
_MESH='秋日 · 携簿上阶'

# Integer times count individual footfalls. Right foot on the first step.
# The penultimate and final stones of a flight have the same pitch in the
# model as the earlier ones. The much deeper tenth tread gets two flat steps.
def _side(k):
    return 1 if k%2==0 else -1

@lru_cache(None)
def _path():
    from library import flights
    lower=list(reversed(list(flights())))
    upper=list(reversed(list(flights(True))))
    assert len(lower)==20 and len(upper)==7
    front=lower[0][2]
    assert abs(10.293+front-_Y0)<1.e-4
    ground=lower[0][3]-lower[0][-1]
    route=[(y,ground) for y in (-1.862,-1.774,-1.354,-.789,-.231)]
    for j,w,y,z,d,h in lower:
        line=y-front+.113
        route.append((line,z))
        if d>.6:
            route.extend((line+a,z) for a in (.431,.862))
    flat=lower[-1][3]
    route.extend((y,flat) for y in (8.015,8.611,9.154,9.553,9.664,9.553,9.664))
    route.extend((y,flat) for y in np.linspace(10.097,16.33,12))
    route.extend((y-front+.12,z)for j,w,y,z,d,h in upper)
    route.extend((y,upper[-1][3]) for y in (19.374,19.554,19.374,19.554))
    rows={}
    # A gentle arc across the plaza leads to the small door east of the
    # revolving door. The glass stays closed. Stop short of the handle.
    def lateral(y):
        return 1.55*_smooth(y,7.809,16.312)
    for k,(y,z) in enumerate(route,_FIRST-1):
        s=_side(k)
        x=lateral(y)
        turn=-atan((lateral(y+.066)-lateral(y-.066))/.132)
        centre=V((x,y,z))
        stance=k<=-4 or 25<=k<=28 or k>=48
        width=.109 if stance else .082+.006*cos(k*2.417)
        toe=.135 if stance else .074+.011*sin(k*5.336)
        foot=centre+_rz(turn)@(_X*(s*width))
        rows[k]=(centre,foot,turn,turn-s*toe)
    assert max(rows)==_LAST+1
    return rows

@lru_cache(None)
def _route():
    # Knot positions of the pelvis at the double support portions. Flat
    # walking steps are longer and require slightly more flex at contact.
    rows=_path();knots=[]
    for k in range(_FIRST,_LAST+1):
        a=rows[k-1][0];b,_,turn,_=rows[k]
        step=b.z-a.z
        rise=clamp(step/.165)
        gap=max(0.,min(.64,b.y-a.y))
        p=a.lerp(b,.49+.083*rise)
        p.z=a.z+.874-.049*(gap/.577)**2-.001*rise
        knots.append((k,*p,turn))
    return knots

def _moving(u):
    return _smooth(u,-4,-3.06)*(1.-_smooth(u,25.02,26.52))+_smooth(u,27.64,28.98)*(1.-_smooth(u,47.99,49.5))

def _steps(u):
    return (_smooth(u,-1.42,-.145)*(1.-_smooth(u,9.02,10.41))
            +_smooth(u,10.82,12.0)*(1.-_smooth(u,20.92,22.51))
            +_smooth(u,39.56,40.89)*(1.-_smooth(u,46.94,48.55)))

def _foot(u,k):
    # Swing is centred on the opposite contact k. A foot goes from a
    # stationary flat sole through heel lift, forefoot roll and toe-off.
    rows=_path()
    _,a,_,ra=rows[k-1]
    _,b,_,rb=rows[k+1]
    v=u-k
    sign=_side(k-1)
    if (b-a).length<.001:
        p=_frame(a,_rz(ra))
        return p,p
    first=rows[k][0].z-a.z
    second=b.z-rows[k][0].z
    lift=first>.08
    high=second>.08
    # Stance begins with the heel. A planted forefoot remains flat until
    # the ankle is already well above the surface. A step onto a flat
    # has a more pronounced heel strike than a step onto a higher stone.
    arrival=.009 if abs(a.z-rows[max(_FIRST-1,k-2)][0].z)>.08 else .014
    if k<=_FIRST+1 or k in (28,29):arrival=0.
    angle,=_curve(v,[(-1.,arrival),(-.884,0.),(-.375,0.),(-.25,-.0045),(-.125,-.028),(.015,-.144),
                   (.194,-.524),(.351,-.785),(.47,-.649),(.607,-.286),
                   (.751,0.),(.871,.042 if high else .083),
                   (1.,.009 if high else .014)])
    if k in (_FIRST,28):
        angle,=_curve(v,[(0.,0.),(.125,-.017),(.25,-.112),(.375,-.316),(.5,-.433),
                         (.607,-.256),(.751,0.),(.871,.083),(1.,.014)])
    elif k in (24,25,47,48):
        angle*=1.-_smooth(v,.665,.886)
    toe=angle if angle>=0 else angle*_smooth(v,.028,.452)
    # Hold back until the foremost point is above the nearest overhang.
    if lift:
        forward,=_curve(v,[(.235,0.),(.36,.003),(.406,.014),(.477,.091),
                          (.578,.287),(.694,.617),(.806,.887),(.937,.994),(1.,1.)])
    else:
        forward,=_curve(v,[(.183,0.),(.291,.048),(.407,.183),(.54,.401),
                          (.681,.682),(.789,.86),(.907,.982),(1.,1.)])
    first_up,air,drift=_curve(v,[(.011,0.,0.,0.),(.125,.014,.00051,0.),
        (.25,.143,.0035,.004),(.375,.679,.017,.014),(.5,1.,.036,.021),
        (.641,1.,.048,.022),(.75,1.,.0226,.017),(.875,1.,.003,.005),
        (1.,1.,0.,0.)])
    left=first*first_up
    right=second*_smooth(v,.277 if not lift else .35,.654)
    # The first/last half steps and the short pause have less swing.
    amplitude=min(1.,(b-a).length/.74)
    base=a.lerp(b,forward)
    base.z=a.z+left+right+air*amplitude
    base.x+=sign*drift*amplitude
    if lift:
        # Draw the toe back a little as the bent shoe leaves the surface.
        base.y-=.027*_smooth(v,.181,.338)*(1.-_smooth(v,.362,.624))
    rotation=_rz(mix(ra,rb,forward)-sign*.029*sin(pi*forward))
    # The rear and front shoe sections share a hinge at the ball of the
    # foot. Integrate the length of the rolled sole to prevent skating.
    pivot=-.059 if angle>0 else .158
    rise=0.;length=pivot
    if angle<0:
        for y,z in P._FOOT[-2:]:
            dy=y-pivot;dz=z-rise
            if dy*sin(toe)+dz*cos(toe)>=0:break
            length+=hypot(dy,dz)
            pivot=y;rise=z
    rear=rotation@_rx(angle)
    front=rotation@_rx(toe)
    joint=base+rotation@(_Y*(length*_H))
    joint+=(rear if pivot<0 else front)@((_Y*(P._BALL-pivot)-_Z*rise)*_H)
    return tuple(_frame(joint-m@(_Y*(P._BALL*_H)),m)for m in (rear,front))

_LOOK=[
    (-4.,.079,-.068),(-2.3,.045,-.132),(-.55,.011,-.177),
    (.72,.024,-.106),(1.72,.119,-.048),(2.9,.067,-.149),
    (4.45,.045,-.122),(5.85,.132,.05),(7.21,.178,.143),
    (8.18,.111,.091),(9.74,.027,-.126),(11.7,-.045,-.062),
    (14.,-.108,-.14),(16.8,.059,-.024),(19.45,.138,.011),
    (21.56,.062,-.089),(23.86,-.071,.067),(25.11,.121,.112),
    (26.79,.41,.156),(27.38,.404,.143),(29.17,.12,.009),
    (31.7,-.084,-.069),(33.3,-.129,-.005),(35.28,.106,.129),
    (38.06,.062,.074),(40.19,-.014,-.163),(41.56,-.083,-.095),
    (43.71,-.027,-.137),(46.68,.07,.076),(49.82,.042,.022)]

def _pose(u):
    u=clamp(u,_FIRST,_LAST)
    k=min(_LAST-1,floor(u))
    x,y,z,yaw=_curve(u,_route())
    climb=_steps(u);speed=_moving(u)
    phase=pi*u
    shift=sin(phase+.298)*speed
    sway=cos(phase-.293)*speed
    stride=cos(phase-.524)*speed
    # The stance hip takes the load before the other heel leaves the
    # ground. Keep a little weight to one side while standing still.
    heading=_rz(yaw)
    centre=V((x,y,z))+heading@V((.042*shift+.022*(1-speed),-.004*speed*sin(2*phase),0))
    centre.z+=speed*((.031-.018*climb)*sin(phase)**2-.005*sin(2*phase))
    belt=heading@_rz(.079*sway)@_ry(.041*shift-.021*(1-speed))
    q={}
    for s in (1,-1):
        rear,fore=_foot(u,k+int(s==_side(k)))
        q['foot',s]=rear;q['toe',s]=fore
        ankle=rear@(_Z*(P._ANKLE*_H))
        hip=belt@(_X*(P._HIP*_H*s))
        d=centre+hip-ankle
        limit=ankle.z-hip.z+sqrt((.844*_H-.006)**2-d.x**2-d.y**2)
        # A differentiable limit on hip height near a straight knee.
        centre.z=min(centre.z,limit)-.003*max(0.,1.-abs(centre.z-limit)/.012)**2
    lean=.056+.14*climb+.02*speed*cos(phase*2-.26)
    spine=heading@_rz(-.098*stride+.043*(1-speed))@_rx(-lean)@_ry(-.057*shift+.015*(1-speed))
    turn,look=_curve(u,_LOOK)
    neck=heading@_rz(turn-.025*stride)@_rx(look-.017*speed*cos(phase*2-.68))@_ry(-.028*shift)
    q['hip']=_frame(centre,belt)
    q['chest']=_frame(centre,spine)
    q['head']=_frame(centre+spine@V((0,.022*_H,.566*_H)),neck)
    drag=sin(phase-.44)*speed
    bounce=sin(2*phase-.7)*speed
    _bags(q,drag,bounce,look)
    for s in (-1,1):
        pivot=q['hip']@(_X*(s*P._HIP*_H))
        ankle=q['foot',s]@(_Z*(P._ANKLE*_H))
        _leg(q,s,pivot,ankle,heading@V((s*.118,1,.083)),_H)
    _arms(q,heading,stride,climb,drag)
    return q

def _bags(q,drag,bounce,look):
    # Small inertial lags about the shoulder yoke and the hair tie.
    for key,parent,pivot,r in (
            ('fall','head',(0,-.117,.162),_ry(.159*drag)@_rx(-look*.91+.071*bounce)),
            ('pack','chest',(0,-.153,.438),_ry(.027*drag)@_rx(-.022*bounce))):
        p=V(pivot)*_H
        q[key]=q[parent]@_frame(p-r@p,r)

def _arms(q,heading,stride,climb,drag):
    for s in (-1,1):
        # The free arm swings more than the arm holding the field book.
        arm=q['chest']@V((s*.191*_WIDTH*_H,-.005*_H,P._SHOULDER*_H))
        motion=(.18 if s>0 else .273)*stride*s
        angle=-.116-motion+.026*climb
        flex=(.249 if s>0 else .343)-.269*motion+.072*climb
        upper=heading@_ry(-s*(.196 if s>0 else .21))@_rx(angle)
        lower=heading@_ry(-s*(.085 if s>0 else .074))@_rx(angle+flex)
        elbow=arm-upper@(_Z*(P._UPPER*_H))
        wrist=elbow-lower@(_Z*(P._LOWER*_H))
        q['arm',s]=_frame(arm,upper)
        q['elbow',s]=_frame(elbow,_half(upper,lower))
        q['forearm',s]=_frame(wrist,lower)
        hand=(heading@_rz(-.012-.028*drag)@_rx(.091-.51*motion+.042*drag)
              if s>0 else lower@_rx(-.137+.067*motion)@_rz(-.251))
        q['hand',s]=_frame(wrist,hand)

def _times():
    from itinerary import takes
    table={t.code:t for t in takes}
    day=table['library'];night=table['reading']
    return day.start,(day.length-1)/9.,night.start,(night.length-1)/8.5

def _frame_id(u,evening=False):
    start,step,reading,pace=_times()
    if evening or u>_PAUSE:return reading+(u-39.5)*pace
    return start+u*step

def _unit(frame):
    a,b,c,d=_times()
    return clamp((frame-a)/b,_FIRST,_PAUSE)+clamp((frame-c)/d+39.5,_PAUSE,_LAST)-_PAUSE

def focus(frame):
    """Centre of the backpack in world metres, for framing suggestions."""
    m=_pose(_unit(frame))['pack']
    return tuple(m@V((0,-.255*_H,.253*_H))+V((_X0,_Y0,0)))

# Reusable model of the same student for other short scenes. Translations
# of pose matrices are metres here. Garment dimensions are still given on
# the shared mannequin before applying its stature factor.
def pose(mode='walk',t=0.,idle=False):
    """A level-ground pose dictionary. t is a fraction of a whole cycle."""
    if mode not in ('walk','stand'):raise ValueError(mode)
    t=t%1.
    q=P._kinematics(1,mode,t,idle and mode=='stand')
    for key,m in list(q.items()):
        q[key]=_frame(m.translation*_H,m.to_3x3())
    a=tau*t
    walk=mode=='walk'
    drag=sin(a-.44)*(1. if walk else .093 if idle else 0.)
    stride=cos(a-.317)*(1.15 if walk else .114 if idle else 0.)
    _arms(q,P._I,stride,0.,drag)
    _bags(q,drag,sin(2*a-.614) if walk else 0.,q['head'].to_euler().x)
    return q

_CANVAS='秋衣 · 背包 · 岩青'
_BINDING='秋衣 · 背带 · 松青'
_BASE='秋衣 · 拼底 · 栗棕'
_PANEL='秋衣 · 背袋 · 晴岚'
_JACKET='秋衣 · 衣身 · 秋赭'
_DENIM='秋衣 · 长裤 · 海蓝'
_WELT='秋衣 · 拼边 · 茶褐'
_THREAD='实地 · 麻线'
_BOTTLE='实地 · 水壶'
_INDIGO='实地 · 靛蓝书皮'
_PAPER='实地 · 象牙书口'
_RIBBON='实地 · 布签'
_BRASS='实地 · 黄铜扣'
_ROSE='实地 · 赭红'
_DARK='秋衣 · 墨'
_DUSK='人像 · 拉链'

def _palette():
    P.init()
    if _CANVAS in mats:return
    for key,color in [(_CANVAS,'254757'),(_BINDING,'203644'),(_BASE,'754432'),
                      (_PANEL,'345765'),(_JACKET,'b85d37'),(_DENIM,'2e4055'),
                      (_WELT,'8f4b30')]:
        P._cloth(key.split(' · ',1)[1],color)
    for key,color,r,m in [(_THREAD,'eccd97',.761,0.),(_BOTTLE,'ccd4c5',.332,.48),
                          (_INDIGO,'12323d',.578,.039),(_PAPER,'fff1ca',.832,0.),
                          (_RIBBON,'953123',.815,0.),(_BRASS,'bb894e',.395,.693),
                          (_ROSE,'b96e5a',.622,0.)]:
        mat(key,color,r,m)

class Student(P._Suit):
    """The field-book student. Fill core.verts once and reuse at_pose(q)."""
    def __init__(self,mode='walk'):
        _palette()
        super().__init__(1,mode)
        self.coat=_JACKET
        self.leg=_DENIM
        self.trim='秋衣 · 拼色2'
        self.pack=_CANVAS
        self.trousers()
        self.torso()
        self.carry()
        self.head()
        self.hand(-1)
        self.notebook()
        self.prepare()
        self.expression()

    _zip=[(.415,.132,.002,.001),(.438,.128,.011,.001),(.457,.118,.019,.002),
          (.477,.108,.028,.003),(.499,.102,.035,.005),(.517,.096,.044,.008),
          (.528,.09,.047,.011),(.536,.081,.048,.013),(.541,.071,.047,.018)]

    def loft(self,rows,m,caps=True,smooth=True):
        if (m=='秋衣 · 露' and rows[0][0]=='chest' and len(rows[0][1])==6):
            # The triangular undershirt panel follows the curve of the zip.
            rows=[]
            for z,y,w,d in self._zip:
                front=[(w*t,y-d*t*t,z)for t in (-1,-.5,0.,.5,1.)]
                panel=front+[(x,y-.016,z)for x,y,z in front[::-1]]
                rows.append(('chest',panel[::-1]))
        super().loft(rows,m,caps,smooth)

    def torso(self):
        super().torso()
        # A raised, open jacket collar and a narrow knit crew neck.
        k='chest'
        self.shape(k,[(0,.008,.503,.073,.074),(0,.008,.529,.073,.076),
                   (0,.008,.541,.067,.064),(0,.008,.546,.064,.062)],'秋衣 · 露',24)
        rows=[]
        for z,w,d,a in [(.474,.127,.097,.46),(.5,.111,.096,.508),
                        (.522,.101,.093,.556),(.542,.094,.091,.611),
                        (.548,.093,.088,.615)]:
            curve=np.linspace(pi*.5+a,pi*2.5-a,29)
            outer=[(w*cos(b),d*sin(b),z-.005*sin(b))for b in curve]
            inner=[((w-.011)*cos(b),(d-.011)*sin(b),z-.005*sin(b))for b in curve[::-1]]
            rows.append((k,outer+inner))
        self.loft(rows,[self.coat,self.coat,self.coat,_WELT],caps=False)
        for a in (0,28):
            self.tube(k,[row[a] for _,row in rows[2:]],.004,self.coat,7)

    def head(self):
        first=len(C.faces)
        super().head()
        # Local labels let a small smile move cheeks, corners and eyelids
        # together. The glasses stay level even during an eyelid closure.
        names={v:k for k,v in C.indices.items()}
        self._features={}
        for i in range(first,len(C.faces)):
            label=names[C.slots[i]]
            for idx in C.faces[i]:self._features[idx]=label

    def bead(self,k,p,w,d,h,m,n=10,l=6,rot=None):
        if k!='head' or m!='人像 · 瞳':
            return super().bead(k,p,w,d,h,m,n,l,rot)
        offset=rot or P._I
        x=V(p)
        super().bead(k,p,.0044,.00194,.00356,m,12,6,rot)
        super().bead(k,x+offset@V((0,.00113,0)),.0023,.00123,.00248,_DARK,9,5,rot)
        super().bead(k,x+offset@V((-.00128,.00217,.00128)),
                     .0007,.00049,.00062,'秋衣 · 露',7,4,rot)

    def expression(self):
        m=[(idx,v) for key,idx,v in self.groups if key=='head']
        idx,v=m[0]
        role=np.array([self._features[int(i)]for i in idx])
        x,y,z=v.T;d=np.abs(x)
        self.smile=np.zeros_like(v);self.blink=np.zeros_like(v)
        self.blink_hide=np.zeros_like(v)
        front=np.clip((y-.041)/.036,0.,1.)*(role!='人像 · 眼镜')
        skin=front*(role!='发色 · 1')
        cheek=skin*np.exp(-((d-.031)/.022)**2-((z-.079)/.026)**2)
        mouth=skin*np.exp(-((z-.054)/.017)**2)
        curl=mouth*np.minimum(1.,d/.022)**1.57*np.exp(-np.maximum(0.,(d-.023)/.021)**2)
        self.smile[:,0]=np.sign(x)*(.0039*curl+.00079*cheek)
        self.smile[:,1]=-.0017*curl+.0021*cheek
        self.smile[:,2]=.0039*cheek+.0033*curl+.0006*mouth*np.tanh(x/.011)
        eye=(d<.053)&(d>.011)&(z>.108)&(z<.128)&(y>.071)
        lid=eye&np.isin(role,['人像 · 眉','人像 · 睑'])
        aperture=eye&np.isin(role,['人像 · 瞳',_DARK,'秋衣 · 露','秋衣 · 粉'])
        mid=.116+.00172*np.clip((d-.018)/.028,0.,1.)
        selected=lid|aperture
        v[selected,2]=mid[selected]+1.16*(v[selected,2]-mid[selected])
        self.blink[lid,2]=.81*(mid[lid]-z[lid])
        self.blink[aperture,2]=.96*(mid[aperture]-z[aperture])
        self.blink_hide[aperture,1]=-.0058
        brow=(role=='人像 · 眉')&(z>.13)
        self.blink[brow,2]=-.0019
        self.smile[brow,2]=.0016
        self.smile[lid|aperture,2]+=.135*self.blink[lid|aperture,2]

    def tube(self,k,path,w,m,n=6,d=None,ref=_X):
        if k=='chest' and m==self.coat and len(path)==6 and d==.006:
            # Replace the two folded lapels together with the shirt front.
            s=1 if path[-1][0]>0 else -1
            path=[(s*(w+.001),y-h+.003,z) for z,y,w,h in self._zip]
            w=[.005,.008,.009,.01,.012,.013,.012,.011,.009]
            return super().tube(k,path,w,m,9,.006)
        if k=='head' and m=='人像 · 唇' and len(path)==11:
            if path[5][2]>.053:
                self._upper=path
                return
            crease=[];rows=[]
            for j,((x,y,z),(a,b,c)) in enumerate(zip(self._upper,path)):
                t=(j-5)/5.
                f=max(.071,1.-t*t)
                r=.00295*f**.66
                p,z=.5*(y+b),.5*(z+c)
                rows.append((k,[(x,p+.00185*f*u,z+r*v)for u,v in circle(9)]))
                crease.append((x,p+.00177*f,z+.00041*exp(-12*t*t)))
            self.loft(rows,_ROSE)
            return super().tube(k,crease,.00062,m,5,.0004,_Z)
        if isinstance(k,tuple) and k[0]=='foot' and m=='秋衣 · 粉' and len(path)==3:
            # Bury each end of the lace in the upper.
            path=[(x,y,z-(.005 if j!=1 else 0.))for j,(x,y,z) in enumerate(path)]
        if len(path)<6 or (V(path[-1])-V(path[0])).length>1.e-6:
            return super().tube(k,path,w,m,n,d,ref)
        # A continuous welt or spectacle frame closes without an end cap.
        pts=path[:-1]
        if m=='人像 · 眼镜':
            pts=[(mix(V(path[i]),V(path[i+1]),t)
                  +.0625*(V(path[i])+V(path[i+1])-V(pts[i-1])-V(pts[(i+2)%len(pts)]))*(t>0))
                 for i in range(len(pts))for t in (0.,.5)]
        ring=[];faces=[]
        for i,p in enumerate(pts):
            axis=_axis(V(pts[(i+1)%len(pts)])-V(pts[i-1]),ref)
            ring.extend(V(p)+axis@V((x*w,y*(d or w),0.))for x,y in circle(n))
            faces.extend(tuple(v%(len(pts)*n)for v in quad)for quad in bridge(n,True,i*n))
        self.note(k,len(C.verts),len(ring))
        mesh(ring,faces,m,True)

    def trousers(self):
        self.shape('hip',[(0,-.008,-.081,.084,.058),(0,-.012,-.064,.145,.094),
                   (0,-.013,-.027,.171,.117),(0,-.009,.033,.175,.119),
                   (0,0,.107,.157,.103)],self.leg,24,.829)
        for s in (-1,1):
            self.shoe(s)
            k='jeans',s
            rows=[];seam=[]
            # Distances up the limb measured from the knee. The cuff has
            # its own layers and shallow folds collect behind the knee.
            for j,(z,y,w,d,wrinkle) in enumerate([
                    (-.42,.001,.059,.062,.011),(-.404,.001,.062,.065,.025),
                    (-.401,.003,.063,.065,.017),(-.394,.004,.069,.074,.054),
                    (-.379,.004,.067,.076,.058),(-.365,-.005,.061,.069,.038),
                    (-.352,-.003,.068,.067,.054),(-.324,-.002,.064,.067,.036),
                    (-.271,-.003,.066,.071,.016),(-.206,-.007,.068,.076,.02),
                    (-.162,-.006,.068,.073,.021),(-.113,-.008,.066,.069,.054),
                    (-.082,-.003,.063,.064,.044),(-.064,-.006,.066,.065,.068),
                    (-.048,-.005,.065,.067,.053),(-.027,.001,.065,.066,.029),
                    (-.009,.004,.067,.068,.027),(.009,.005,.069,.069,.021),
                    (.026,.006,.068,.071,.021),(.044,.008,.069,.072,.031),
                    (.068,.008,.069,.074,.048),(.094,.008,.072,.076,.027),
                    (.123,.013,.073,.079,.033),(.181,.013,.079,.086,.013),
                    (.235,.011,.083,.094,.021),(.273,.009,.087,.103,.028),
                    (.341,.008,.093,.107,.019),(.392,.001,.093,.111,.013),
                    (.448,-.003,.09,.108,.017),(.476,-.004,.08,.098,.012)]):
                ripple=.002 if j<3 else .005 if j<11 else .0036 if j<23 else .007
                ring=_ring(.0015*sin(j*.871)*s,y,z,w,d,18,.917,wrinkle,.933*j+s*.639,ripple)
                rows.append((k,ring))
                if j<26:seam.append(ring[0 if s>0 else 9])
            self.loft(rows,self.leg)
            self.tube(k,seam,.00118,_BINDING,5)
            tab=rows[1][1]
            self.tube(k,tab+[tab[0]],.00107,_BINDING,5,ref=_Z)

    def denim(self,q,s,v):
        # Roll the cloth around a circular fillet between shin and thigh.
        # Offset the outer face for the patella. The inner folds compress
        # at deep flexion without folding a trouser leg through itself.
        lo=q['shin',s].to_3x3()@_Z
        hi=q['thigh',s].to_3x3()@_Z
        angle=max(.0001,.5*lo.angle(hi))
        axis=_axis(lo+hi,lo.cross(hi))
        span=max(.078,.125*tan(angle))
        radius=span/tan(angle)
        y=v[:,1];z=v[:,2]
        theta=angle*np.clip(z/span,-1.,1.)
        c=np.cos(theta);d=np.sin(theta)
        line=z-np.clip(z,-span,span)
        a=v.copy()
        a[:,1]=(radius+y)*c-radius/cos(angle)-line*d
        a[:,2]=(radius+y)*d+line*c
        crease=np.maximum(0.,1.-(z/span)**2)**2
        front=np.clip((y+.071)/.132,0.,1.)
        a[:,1]+=radius*(1./cos(angle)-1.)*crease*front**2*(3.-2.*front)
        coords=(a*self.scale)@np.asarray(axis).T+np.asarray(q['knee',s].translation)
        return coords

    def shoe(self,s):
        first=len(C.verts)
        super().shoe(s)
        # Shallow two-tone rubber tread. The support points under the
        # heel and ball are unchanged by the recesses between the lugs.
        for row in range(2,8):
            for col in range(8):
                index=first+8*row+col
                x,y,z=C.verts[index]
                C.verts[index]=(x,y,z+.0029*max(0.,1.-(z-P._FOOT[-1-row][1])/.009))
        for a,b,w in [(-.059,-.048,.045),(-.043,-.033,.046),
                (-.028,-.015,.047),(.092,.103,.044),(.107,.116,.044),
                (.121,.13,.042),(.134,.144,.04),(.148,.158,.036)]:
            key=('toe' if a>.13 else 'foot'),s
            for side in (-1,1):
                shift=.001*side
                shape=[(.003,a),(.004,a),(.016,a+.002),(w,a),
                       (w,b-.001),(.017,b),(.003,b-.002)]
                if side<0:shape=shape[::-1]
                self.loft([(key,[(side*x+shift,y,z)for x,y in shape])
                           for z in (0.,.0046)],'秋衣 · 石',smooth=False)
        k=('foot',s)
        # Heel counter, pull tab, and a short stripe under the collar.
        self.tube(k,[(-.036,-.061,.061),(-.021,-.076,.057),
                  (0,-.079,.057),(.021,-.076,.057),(.036,-.061,.061)],
                  .0062,_CANVAS,7,.002,_Z)
        self.bar(k,(0,-.078,.074),.014,.004,.025,self.trim,_rx(-.119))
        self.tube(k,[(-.033,-.065,.036),(0,-.08,.034),(.033,-.065,.036)],
                  .0012,_WELT,5,ref=_Z)

    def sleeve(self,s):
        start=len(C.verts)
        super().sleeve(s)
        for j in range(19):
            f=.031 if 3<=j<=11 else .017
            for i in range(14):
                t=tau*i/14
                p=start+14*j+i
                x,y,z=C.verts[p]
                ripple=1.+f*(.64*sin(5*t+j*.689)+.45*sin(3*t-1.352*j))
                shoulder=.009*max(0.,1.-abs(j-16)/3.)
                C.verts[p]=(x*ripple,y*ripple,z+shoulder+.003*cos(t*2+j))
        seam=[C.verts[start+14*j+(12 if s>0 else 9)]for j in range(10,18)]
        self.tube(('arm',s),seam,.00147,_WELT,5)
        k='forearm',s
        self.shape(k,[(0,0,.009,.038,.041),(0,0,.013,.041,.044),
                   (0,0,.029,.041,.045),(0,0,.032,.039,.044)],_WELT,16)

    def hand(self,s):
        k='hand',s
        rows=[(k,_ring(x,y,z,w,d,14,.87))for x,y,z,w,d in [
              (.007,.001,-.104,.013,.034),(.005,.002,-.087,.017,.041),
              (0,.003,-.062,.021,.042),(0,.002,-.037,.023,.038),
              (0,.001,-.017,.024,.032)]]
        rows.extend([(('forearm',s),_ring(0,0,z,w,d,14,.87))
                   for z,w,d in [(0.,.025,.03),(.028,.028,.031)]])
        self.loft(rows,self.skin)
        for j in range(4):
            y=.031-.019*j
            length=(.066,.077,.073,.055)[j]
            self.tube(k,[(.005,y,-.085),(.008,y-.001,-.108),
                      (.016+.002*j,y-.003,-.092-.73*length),
                      (.027+.003*j,y-.006,-.089-length),
                      (.034+.003*j,y-.007,-.09-length)],
                      [.01,.0094,.0088,.0078,.0053],self.skin,7,ref=_Y)
        self.tube(k,[(.001,.023,-.04),(.012,.038,-.062),(.023,.045,-.081),
                  (.031,.043,-.095),(.033,.041,-.101)],
                  [.017,.015,.011,.009,.006],self.skin,8)

    def haircut(self,width):
        k='head';m=self.hair;n=40
        # Swept hairline and a low nape. Heights across the temple are
        # independent of the crown, so the surface wraps behind the ear.
        rings=[]
        for j in range(-1,11):
            ring=[]
            for i,(a,b) in enumerate(circle(n)):
                z=.106-.057*max(-b,0.)+.069*max(b,0.)**.86
                z+=.009*a*max(0.,b)+.0015*cos(2*i+.5)
                angle=asin((z-.142)/.121)
                theta=mix(angle,pi*.486,max(0.,j)/10.)
                f=cos(theta)*(1+.014*sin(2.22*i+.375*j))*(.812 if j<0 else 1.)
                ring.append((a*width*.088*f,-.008+b*.115*f,.142+.109*sin(theta)))
            rings.append((k,ring))
        self.loft(rings,m)
        for s in (-1,1):
            # A narrow lock follows the skull. Transport the oval section
            # against the surface normal through the bend at the temple.
            points=[(-.015,.031,.23),(-.015+s*.012,.054,.221),
                   (-.013+s*.026,.073,.209),(-.008+s*.041,.078,.198),
                   (s*.053,.071,.183),(s*.062,.06,.17),(s*.07,.045,.153),
                   (s*.076,.033,.135),(s*.079,.024,.114),(s*.078,.016,.099),
                   (s*.079,.019,.082)]
            radii=[.002,.007,.01,.012,.013,.012,.011,.01,.008,.005,.001]
            knots=[(j,*p,radii[j]) for j,p in enumerate(points)]
            rows=[];path=[]
            centre=V((0,-.008,.142))
            for j in range(21):
                x,y,z,r=_curve(j*.5,knots)
                p=V((x,y,z))-centre
                d=sqrt((p.x/.088)**2+(p.y/.115)**2+(p.z/.11)**2)
                path.append((centre+p*(.976+.027*sin(pi*j/20.))/d,r))
            for j,(p,r) in enumerate(path):
                tangent=path[min(20,j+1)][0]-path[max(0,j-1)][0]
                across=(p-centre).cross(tangent)
                rot=_axis(tangent,across)
                rows.append((k,[p+rot@V((a*r,b*r*.58,0)) for a,b in circle(8)]))
            self.loft(rows,m)
            self.tube(k,[(s*.076,.031,.163),(s*.081,.019,.141),
                      (s*.084,-.013,.132),(s*.077,-.039,.116),
                      (s*.067,-.063,.077),(s*.057,-.069,.048)],
                      [.007,.011,.009,.012,.007,.0012],m,8)
            # Smaller, softer strands gather towards the nape.
            for j in range(3):
                x=.078-.008*j
                self.tube(k,[(.076*s,-.017,.159+.018*j),
                         (s*x,-.054,.137+.029*j),
                         (s*.8*x,-.081,.122+.033*j),
                         (s*.61*x,-.099,.122+.032*j),
                         (s*.39*x,-.117,.158+.01*j)],
                         [.003,.01,.013,.012,.006],m,8)
        for j in range(7):
            a=(j-3)/3.
            x=.063*a
            self.tube(k,[(.61*x,-.026,.241-.019*a*a),
                       (.85*x,-.051,.232-.021*a*a),
                       (x,-.073,.213-.022*a*a),
                       (.91*x,-.093,.196-.022*a*a),
                       (.61*x,-.11,.181-.011*a*a),(.34*x,-.118,.169)],
                      [.005,.01,.013,.012,.009,.004],m,8)
        # A single continuous curved ponytail with smaller offset locks.
        # The tie and the root of the tail share the same swing centre.
        self.bead(k,(0,-.116,.167),.036,.028,.029,_WELT,16,8)
        trunk=[(-.001,-.117,.166),(-.003,-.14,.176),(-.004,-.161,.174),
               (-.003,-.177,.163),(.001,-.188,.142),(.004,-.192,.117),
               (.005,-.192,.09),(.004,-.193,.062),(-.001,-.196,.036),
               (-.006,-.201,.014),(-.009,-.207,-.002),(-.011,-.218,-.012)]
        widths=[.022,.028,.035,.039,.041,.04,.038,.034,.03,.022,.012,.003]
        depths=[.013,.016,.021,.024,.024,.022,.022,.021,.018,.016,.011,.002]
        self.tube('fall',trunk,widths,m,17,depths)
        for j in range(8):
            a=(j-3.5)/4.
            path=[]
            for i,(x,y,z) in enumerate(trunk):
                d=i/11.
                f=sin(pi*d)**.6
                wobble=.0036*sin(4.*d+2.17*j)
                path.append((x+a*(widths[i]+.013*d)+wobble,
                         y-depths[i]*(1.-.39*a*a)*f+.002*sin(6.45*d+j*.585),
                         z-.009*a*a*d-.017*d**4*(.59+.411*sin(1.73*j))))
            self.tube('fall',path,[.003,.006,.008,.009,.008,.008,.007,.007,
                     .006,.005,.003,.0008],m,6,
                     [.002,.004,.005,.007,.006,.006,.006,.005,.004,.003,.002,.0006])

    def carry(self):
        # Follow each shoulder around to the back instead of attaching a
        # floating ribbon to the silhouette.
        k='chest'
        for s in (-1,1):
            pts=[(s*.128,-.181,.112),(s*.164,-.107,.145),
                 (s*.172,-.037,.182)]
            for x,z in [(.161,.218),(.146,.258),(.126,.32),(.116,.385),
                        (.118,.438),(.114,.479)]:
                pts.append(self.front(s*x*self.width,z,.008))
            pts.extend([(s*.113,.053,.51),(s*.115,.012,.521),
                        (s*.113,-.049,.51),(s*.111,-.101,.466),(s*.107,-.157,.405)])
            w=[.016,.016,.017,.018,.023,.026,.027,.027,.028,.028,.028,.027,.026,.023]
            self.tube(k,pts,w,_BINDING,10,[.004 if i<4 else .011 for i in range(len(pts))])
            self.bar(k,self.front(s*.141*self.width,.263,.017),.045,.014,.029,_DARK,_ry(-s*.27))
            self.bar(k,self.front(s*.141*self.width,.261,.025),.033,.004,.008,_BRASS,_ry(-s*.27))
            tab=[self.front(s*x*self.width,z,.013) for x,z in [(.14,.253),(.15,.218),(.163,.188)]]
            self.tube(k,tab,.014,_BINDING,7,.004)
            self.bar(k,self.front(s*.118*self.width,.39,.015),.046,.007,.007,_THREAD,_ry(-s*.12))

        k='pack';n=32
        # The depth of the pack varies with both height and width.
        # Projecting the piping and embroidery onto those same sections
        # keeps the details flush with the fabric.
        def shell(profiles,colors,q):
            rings=[_ring(0,y,z,w,d,n,q) for y,z,w,d in profiles]
            self.loft([(k,row)for row in rings],colors)
            def face(x,z,lift=.001):
                def back(j):
                    half=rings[j][n//2:]+[rings[j][0]]
                    for a,b in zip(half,half[1:]):
                        if x<=b[0]:break
                    return mix(a[1],b[1],clamp((x-a[0])/(b[0]-a[0])))
                for j in range(1,len(rings)):
                    if profiles[j][1]>=z:break
                t=clamp((z-profiles[j-1][1])/(profiles[j][1]-profiles[j-1][1]))
                return x,mix(back(j-1),back(j),t)-lift,z
            return rings,face
        main,back=shell([
            (-.197,.046,.091,.046),(-.201,.055,.129,.078),
            (-.204,.072,.146,.092),(-.205,.115,.151,.094),
            (-.202,.159,.154,.094),(-.201,.267,.153,.095),
            (-.197,.338,.151,.093),(-.193,.374,.145,.085),
            (-.183,.411,.133,.078),(-.174,.445,.108,.062),
            (-.169,.461,.071,.044),(-.171,.464,.042,.028)],
            [_BASE]*3+[_CANVAS]*8,.672)
        # The front compartment has a boxed bottom and a stitched seam.
        pocket,front=shell([
            (-.289,.101,.094,.018),(-.288,.112,.119,.033),
            (-.291,.134,.13,.044),(-.292,.197,.129,.046),
            (-.289,.229,.126,.043),(-.285,.248,.119,.032),
            (-.283,.255,.097,.024)],
            [_BASE,_BASE,_PANEL,_PANEL,_PANEL,_PANEL],.571)
        for row,col,r in [(main[3],_WELT,.0021),(pocket[2],_WELT,.0021)]:
            self.tube(k,row+[row[0]],r,col,6,ref=_Z)
        zipper=[front(j*.011,.211-.004*(j/10)**2,.002) for j in range(-10,11)]
        self.tube(k,zipper,.005,_BINDING,8,.0027,_Z)
        self.tube(k,[(x,y-.002,z-.001)for x,y,z in zipper],.0009,_DUSK,5,ref=_Z)
        self.bar(k,front(.073,.21,.007),.014,.007,.008,_BRASS)
        self.tube(k,[front(.073,.211,.009),front(.077,.197,.011),
                  front(.081,.174,.009)],[.004,.005,.005],_BASE,7,.002)
        self.bead(k,front(.08,.182,.012),.002,.001,.002,_BRASS,7,4)
        # Arched zipper over the laptop compartment and its two pulls.
        for s in (-1,1):
            points=[(s*row[0][0],row[0][1],row[0][2]) for row in main[3:10]]
            points+=[(.079*s,-.172,.458),(.054*s,-.17,.464),(0,-.17,.466)]
            self.tube(k,points,.0055,_BINDING,8,.0031,_Y)
            self.tube(k,[(x*1.016,y,z+.002) for x,y,z in points],.0012,_DUSK,6,ref=_Y)
            x,y,z=points[4 if s>0 else 3]
            self.bar(k,(x*1.023,y,z),.008,.014,.021,_BRASS,_ry(-s*.2))
            self.tube(k,[(x*1.041,y,z),(x*1.056,y-.018,z-.013),
                      (x*1.072,y-.022,z-.039)],.006,_BASE,7,.002,_Y)
        self.tube(k,[(-.055,-.155,.443),(-.051,-.151,.463),
                  (-.036,-.143,.479),(0,-.141,.481),(.036,-.143,.479),
                  (.051,-.151,.463),(.055,-.155,.443)],.011,_BINDING,8,.0033,_Y)
        # Two ridges and a sun, drawn as a small embroidered badge.
        for line,col,r in [
            ([(-.046,.309),(-.025,.336),(-.017,.329),(.001,.359),(.019,.337),(.028,.341),(.046,.309)],_THREAD,.002),
            ([(-.032,.309),(-.011,.322),(.005,.316),(.024,.327),(.04,.309)],_BRASS,.0018),
            ([(-.04,.3),(-.011,.303),(.013,.299),(.042,.301)],_THREAD,.0011)]:
            self.tube(k,[back(x,z,.00078)for x,z in line],r,col,6,ref=_Y)
        self.bead(k,back(-.023,.354,.0018),.007,.0018,.007,_BRASS,14,5)
        # Enamel water flask held by a canvas sleeve and a cinch band.
        self.shape(k,[(-.153,-.231,z,r,r)for z,r in [
                   (.124,.03),(.135,.036),(.298,.036),(.307,.035),
                   (.318,.027),(.321,.025),(.34,.025),(.344,.022)]],
                   [_BOTTLE]*5+[_BINDING,_BINDING],18)
        self.shape(k,[(-.153,-.231,z,r,d) for z,r,d in [
                   (.108,.022,.035),(.13,.043,.046),(.174,.044,.047),
                   (.218,.042,.046),(.229,.042,.046),(.234,.04,.044)]],
                   [_BASE,_PANEL,_PANEL,_BINDING,_BINDING],18,.874)
        self.shape(k,[(-.153,-.231,z,.0368,.0368)for z in (.282,.287)],_BRASS,18)

    def notebook(self):
        # The closed indigo journal has the same 117.8 by 174.2 mm cover,
        # red ribbon and ivory page edges as the open one in journal.py.
        k='hand',1
        w=.1742/_H;d=.1178/_H
        y0=-.014;z0=-.127
        def bound(x,t,width,height,col):
            rows=[]
            for xx in (x-t*.5,x+t*.5):
                ring=[]
                for j in range(4):
                    signy=1 if j in (0,3)else -1
                    signz=1 if j<2 else -1
                    for i in range(4):
                        a=(j+i/3)*pi/2
                        ring.append((xx,y0+signy*(width*.5-.004)+.004*cos(a),
                                     z0+signz*(height*.5-.004)+.004*sin(a)))
                rows.append((k,ring))
            self.loft(rows,col,smooth=False)
        bound(-.016,.0098,w-.004,d-.0029,_PAPER)
        for s in (-1,1):
            bound(-.016+s*.0056,.002,w,d,_INDIGO)
        self.bar(k,(-.016,y0,z0-d*.5+.0016),.0131,w-.004,.0034,_INDIGO)
        self.bar(k,(-.016,y0-w/2-.004,z0+.015),.002,.018,.009,_RIBBON)
        for i in range(3):
            self.bar(k,(-.0089,y0-.059,z0-.017+.005*i),.0014,.037-.007*i,.0014,_BRASS)
        # Fingers lie against the outer cover. The thumb curls around the
        # top edge to take the weight on the inner face.
        rows=[(k,_ring(x,y,z,w,d,14,.837))for x,y,z,w,d in [
              (.006,0,-.101,.012,.033),(.008,.002,-.083,.016,.04),
              (.006,.003,-.051,.022,.043),(.004,.003,-.028,.024,.037),
              (0,.001,-.01,.025,.03)]]
        rows.extend([(('forearm',1),_ring(0,0,z,w,d,14,.862))
                   for z,w,d in [(.004,.025,.03),(.029,.028,.031)]])
        self.loft(rows,self.skin)
        for j in range(4):
            y=.032-.019*j
            length=(.069,.078,.073,.056)[j]
            path=[(.005,y,-.084),(.005,y-.002,-.109),(.001,y-.002,-.09-.698*length),
                  (-.0014,y-.007,-.088-length),(-.002,y-.008,-.093-length)]
            self.tube(k,path,[.0098,.0091,.0086,.0078,.0044],self.skin,9,ref=_Y)
        self.tube(k,[(-.003,.023,-.032),(-.019,.036,-.048),(-.031,.039,-.063),
                  (-.034,.039,-.081),(-.033,.033,-.102),(-.031,.028,-.111)],
                  [.017,.015,.0112,.011,.0091,.005],self.skin,9,ref=_Y)

    def at_pose(self,q):
        """Return posed coordinates in metres. Optional blink and smile run 0..1."""
        coords=np.empty_like(self.raw,dtype=np.float32)
        h=self.scale
        for key,idx,v in self.groups:
            if key=='head':
                smile=clamp(float(q.get('smile',0.)))
                blink=clamp(float(q.get('blink',0.)))
                v=v+self.smile*smile+self.blink*blink+self.blink_hide*blink**3
            if key=='chest':
                v=v.copy()
                hem=np.clip((.175-v[:,2])/.15,0.,1.)
                back=np.clip((.061-v[:,1])/.146,0.,1.)
                v[:,2]-=(.013+.036*back)*hem*hem*(3.-2.*hem)
            if isinstance(key,tuple) and key[0]=='jeans':
                p=self.denim(q,key[1],v)
            else:
                m=np.asarray(q[key],dtype=np.float64)
                p=(h*v)@m[:3,:3].T+m[:3,3]
            if isinstance(key,tuple) and key[0] in ('foot','toe'):
                # The shoe upper bends gradually over the forefoot hinge.
                # The rubber sole retains its two distinct pressure areas.
                toe=key[0]=='toe'
                m=np.asarray(q['foot' if toe else 'toe',key[1]])
                w=np.clip((v[:,1:2]-.083)/.103,0.,1.)
                w=(1.-w if toe else w)*np.clip((v[:,2:3]-.024)/.031,0.,1.)
                p+=((h*v)@m[:3,:3].T+m[:3,3]-p)*w
            if key=='chest':
                # Tuck the hem against the belt while leaving the shoulder
                # straps and neckline free to turn with the shoulders.
                a=np.asarray(q['hip'])
                w=np.clip((.257-v[:,2:3])/.29,0.,1.)
                p+=((v*h)@a[:3,:3].T+a[:3,3]-p)*w*w*(3.-2.*w)
            if key in ('hip',('jeans',-1),('jeans',1)):
                a=np.asarray(q['hip'])
                v0=(p-a[:3,3])@a[:3,:3]/h
                w=np.clip((v0[:,2:3]+.091)/.106,0.,1.)
                d=np.maximum(np.hypot(v0[:,0:1]/.154,v0[:,1:2]/.116),1.)
                v0[:,:2]*=1.+(1./d-1.)*w*w*(3.-2.*w)
                p=(v0*h)@a[:3,:3].T+a[:3,3]
            coords[idx]=p
        return coords

    def at(self,t):
        return self.at_pose(pose(self.pose,t,self.idle))

def student(mode='walk'):
    """Prepare the model for a custom pose. Call before core.flush()."""
    return Student(mode)

_cache={}
def prototype(pose='walk',period=26,phase=0.,*,idle=False):
    """Mesh for core.put(). Walk forward 1.286 m per cycle in local +Y."""
    if pose not in ('walk','stand'):raise ValueError(pose)
    if idle and pose=='walk':raise ValueError('idle only applies to stand')
    moving=idle or pose=='walk'
    if not moving:period=phase=0
    if moving and period<=0:raise ValueError(period)
    token=(pose,period,phase%1.)
    if token in _cache:return _cache[token]
    suit=student(pose);suit.idle=idle
    C.verts[:]=suit.at(-1/32 if moving else 0.)
    me=flush('秋日 · 携簿'+('步行' if pose=='walk' else '驻足'),True)
    if moving:P._bake(me,suit,period,phase%1.)
    if pose=='walk':
        me['双步距离 (m)']=P.stride(1)
        me['双步帧数']=period
    if idle:me['站姿帧数']=period
    _cache[token]=me
    return me

_MARKS={-4:'广场',-2:'起步',0:'首级',9:'缓台',12:'第二跑',21:'大平台',
        25:'收步',27:'望向馆名',29:'灯下',41:'北梯',47:'门前',50:'停步'}
_DENSITY=8

def _location(ob,origins):
    # Cubic action handles match the Catmull-Rom interpolation of the
    # absolute shape keys. A planted shoe is still in world space even
    # between samples. The editor can reposition or retime either action.
    ob.animation_data_create()
    act=DB.actions.new('携簿 · 位置')
    ob.animation_data.action=act
    hold=(_PAUSE-_FIRST)*_DENSITY
    for axis in range(3):
        fc=act.fcurves.new(data_path='location',index=axis)
        pts=fc.keyframe_points
        pts.add(len(origins)+1)
        for j,p in enumerate(pts):
            i=j-int(j>hold)
            p.co=(_frame_id(_FIRST+i/_DENSITY,j>hold),origins[i][axis])
            p.interpolation='BEZIER'
            p.handle_left_type=p.handle_right_type='FREE'
        for j,p in enumerate(pts):
            i=j-int(j>hold)
            slope=.5*(origins[min(len(origins)-1,i+1)][axis]-origins[max(0,i-1)][axis])
            for s,attr in ((-1,'handle_left'),(1,'handle_right')):
                if not 0<=j+s<len(pts):continue
                delta=(pts[j+s].co.x-p.co.x)/3.
                d=0. if min(j,j+s)==hold else s*slope/3.
                setattr(p,attr,(p.co.x+delta,p.co.y+d))
        fc.update()
    if not ob.animation_data.action_slot:ob.animation_data.action_slot=act.slots[0]

def build():
    """One continuous action on the lower stairs and another by the door."""
    collection('12 · 师生/秋时广场 · 上阶')
    suit=student()
    origins=[]
    for j in range((_LAST-_FIRST)*_DENSITY+1):
        u=_FIRST+j/_DENSITY
        pose_at=_pose(u)
        offset=pose_at['hip'].translation-.856*_Z
        origins.append(offset+V((_X0,_Y0,0)))
        points=suit.at_pose(pose_at)-np.asarray(offset,np.float32)
        if not j:
            C.verts[:]=points
            ob=flush(_TITLE,origin=(0,0,0))
            ob.data.name=_MESH
        label=_MARKS.get(u,'迈步 %03d'%j)
        block=ob.shape_key_add(name=label,from_mix=False)
        block.interpolation='KEY_CATMULL_ROM'
        if j:block.data.foreach_set('co',points.ravel())
        else:
            keys=ob.data.shape_keys
            keys.use_relative=False
            keys.name=_MESH
    for u,evening in ((_FIRST,False),(_PAUSE,False),(_PAUSE,True),(_LAST,True)):
        keys.eval_time=keys.key_blocks[(u-_FIRST)*_DENSITY].frame
        keys.keyframe_insert('eval_time',frame=_frame_id(u,evening))
    act=keys.animation_data.action
    act.name='携簿 · 脚步与背包'
    for p in act.fcurves[0].keyframe_points:p.interpolation='LINEAR'
    # Assign the object's location Action last. Adding shape keys to an
    # already animated object can put the two channels into different
    # slots of one action, leaving an unseen eased timing curve.
    _location(ob,origins)
    check(act!=ob.animation_data.action and act.fcurves[0].data_path=='eval_time')
    ob['首级']=_frame_id(0)
    ob['缓台']=_frame_id(9)
    ob['北梯']=_frame_id(41)
    ob['动作']='带实习簿去图书馆。日间上两跑台阶，平台驻足，灯下走向东侧小门。原创配景。'
    return ob
