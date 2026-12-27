"""馆内借阅的匿名人物。

R908_006、R909_007 的书台周边与借阅区活动仅作空间及密度参考。
人物、动作和时序均原创。以二层书台轴线地坪为米制原点。
"""
from math import pi,sin,tau,sqrt
import core as G
import people as P
import campus_cast as C
import life
from readinghall import UPPER,PILE
from ascent import _arm

X,Y,H=136.41,32.793,4.540

class Reader(P._Suit):
    """Use the same poses as the campus, with local glances and seated idles."""
    def __init__(self,i,task):
        P.init()
        pose={'display':'stand','catalogue':'catalogue','textbook':'read','sit':'sit'}[task]
        super().__init__(i,pose)
        self.sit=task!='display'
        self.task=task
        self.idle=True
        self.trousers();self.torso();self.carry()
        self.props();self.head();self.prepare()

    def at(self,t):
        t=t%1.
        q=P._kinematics(self.i,'sit' if self.sit else self.pose,t,not self.sit)
        if self.task in ('catalogue','textbook'):
            self.desk(q,t)
        elif self.sit:
            # Keep the open folio and wrists together. Pivot the upper body
            # from the pelvis without disturbing either shoe or the seat.
            breath=sin(2*tau*t+.294*self.i)
            scan=sin(tau*t+.592*self.i)
            pivot=q['hip'].translation
            shift=P._frame(pivot,P._rz(.042*scan)@P._rx(.023*breath))@P._frame(-pivot)
            for k in q:
                if k in ('chest','head','fall','book') or isinstance(k,tuple) and k[0] in ('arm','elbow','hand','forearm'):
                    q[k]=shift@q[k]
            C.turn(q,.094*sin(2*tau*t+.41),.044*scan-.086+.092*P._pulse(t,.573,.157))
        else:
            # Follow the head on the plinth, then the shelf below.
            down=C.smooth(t,.233,.418)*C.smooth(t,.913,.738)
            C.turn(q,.137-.42*down,.524-.944*down)
        return self.at_pose(q)

    def desk(self,q,t):
        # The terminal faces south. One hand on the mouse, the other
        # above the keyboard. Across the room the student raises a book.
        V=G.V
        reading=self.task=='textbook'
        scale=self.scale*(.458 if reading else .483)/.44
        a=.107   # azimuth of the easternmost chair of the catalogue row
        phase=sin(tau*t)
        scan=sin(2*tau*t)
        root=q['hip'].translation
        tilt=-.152+.022*phase if reading else -.056+.017*phase
        chest=P._rz(.038*scan)@P._rx(tilt)
        q['chest']=P._frame(root,chest)
        delta=-.52+.061*scan if reading else -.264-.357*P._pulse(t,.314,.207)
        neck=P._rz(.093*phase)@P._rx(delta)
        q['head']=P._frame(root+chest@V((0,.025,.567)),neck)
        q['fall']=q['head']
        if reading:
            q['book']=P._frame(V((.016*phase,.452,1.049+.018*scan))/scale,
                                 P._rx(-.628+.073*phase)@P._rz(.038*phase))
        for s in (-1,1):
            if reading:
                wrist=q['book']@V((s*.104,.01,-.172))
                palm=q['book'].to_3x3()@P._rx(-pi)
            else:
                if s<0:target=V((-.049+.021*phase,.345,.8502+.00021*scan))
                else:target=V((.236+.005*scan,.366,.8512-.00172*scan))
                wrist=P._rz(-a)@target/scale
                palm=P._rz(-a-.036*s)@P._rx(1.593+.013*scan)@P._rz(s*pi*.5)
            shoulder=q['chest']@V((s*.189*self.width,-.005,P._SHOULDER))
            # Resolve each arm in the plane a sleeve radius above the desk,
            # then recover the full shoulder and wrist orientations.
            h=.785/scale+.075
            u=sqrt(P._UPPER**2-(shoulder.z-h)**2)
            v=sqrt(P._LOWER**2-(wrist.z-h)**2)
            elbow=P._ik(V((shoulder.x,shoulder.y,h)),V((wrist.x,wrist.y,h)),V((s,0.,0.)),u,v)
            _arm(q,s,shoulder,wrist,elbow-shoulder,1.)
            q['hand',s]=P._frame(wrist,palm)

def animate(label,i,pose,period,at_start):
    suit=Reader(i,pose)
    samples=20 if suit.sit else 30
    G.verts[:]=suit.at(-1/samples)
    me=G.flush('秋日 · 馆内'+('小坐' if suit.sit else '驻足')+' · '+label,True)
    phase=(at_start-(C.shots['fossil'].start-1)/period)%1.
    P._bake(me,suit,period,phase,n=samples)
    me['坐姿帧数' if suit.sit else '站姿帧数']=period
    me['起始相位']=phase
    if suit.sit:
        keys=me.shape_keys
        keys.name='坐姿 · '+label
        for k in keys.key_blocks:k.name=k.name.replace('站姿','坐姿')
    return me

def rest(label,x,y,z,a,i,pose,color,sc=1.,cycle=None):
    me=animate(label,i,pose,*cycle) if cycle else life._rest(i,pose)
    ob=G.put(me,(X+x,Y+y,H+z),a,sc,'馆内 · '+label)
    return P.recolor(ob,color)

def build():
    # The desk, carpet, platform, chairs and northern gallery are built
    # by readinghall. Set all feet directly on their support surfaces.
    G.collection('12 · 师生/馆内 · 阅览')
    rest('翻阅图册',-3.465,.628,PILE,-1.172,2,'read',4,.984)
    rest('看展',3.378,.378,PILE,1.584,9,'display',1,.988,(193,.053))
    rest('来借书',-2.053,6.292,0.,-.085,1,'chat',3)
    rest('回应',-2.211,8.118,0.,3.197,8,'chat',5)
    rest('检索目录',-6.14,6.404,0.,.107,5,'catalogue',6,.483/.44,(162,.328))
    rest('自习',6.008,4.647,0.,.074,3,'textbook',7,.458/.44,(193,.244))
    rest('楼梯平台',-8.336,-3.594,UPPER/2,-1.913,7,'phone',0)
    # Seat centres and upholstery height follow readinghall.lounge().
    for label,x,y,a,i,c,cycle in [('读期刊',-2.42,3.083,-1.219,7,2,(191,.17)),
                                  ('读书',1.571,3.313,.568,0,0,(218,.599))]:
        rest(label,*G.off(x,y,a,0,.113),PILE,a,i,'sit',c,.428/.44,cycle)
    C.group('fossil','馆内 · 借阅')
    C.walk(X-5.283,Y-.529,H,-.082,11,2,.983)
    C.walk(X-2.249,Y+7.684,H+UPPER,pi/2,1,0,.952,hair=1)
