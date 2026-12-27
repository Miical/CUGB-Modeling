"""鑫园留影。三名原创角色在装置前的花岗岩铺地上合影。

照片 R342_003、R503_005 和 R708_013 对应留影装置与草坪。
角色、动作及手机 UI 均为演出设计。通过 Cycles 的光线传送节点，
取景屏内为同一时刻、同一空间的三维场景，无视频或照片素材。
"""
from core import *
import core as G
import people as P
import upstairs as U
import campus_cast as C
from materials import mat,new
from people import _frame,_rx,_ry,_rz,_half,_X,_Y,_Z
from ascent import _arm,_smooth,_curve

SHOT=C.shots['letters']
PHOTO=V((-146.55,85.488,.147))
HEADING=.083
FRIEND=V((-149.603,97.507,.143))
LEAD=V((-149.058,97.833,.143))
RATE=P.stride(1)/P.stride(3)
DEVICE='相机'
RIM='合影 · 阳极铝'
CASE='合影 · 玄青壳'
EDGE='合影 · 拉丝银'
GLASS='合影 · 黑玻璃'
SCREEN='合影 · 取景'
UI='合影 · 白色控件'
GOLD='合影 · 对焦'
NAIL='合影 · 指甲'
LUNE='合影 · 甲弧'
SKIN='合影 · 掌背'
SKINATTR='掌背纹理'
DIRECTION='画面方向'
ORIGIN='镜头位置偏移'

def centre(f):
    t=_smooth(f,-4.,18.)
    return V((.014+.003*sin(.22*f),
              .503+.022*t+.002*sin(.121*f),
              1.507+.048*t+.002*sin(.153*f-.27)))

def display(f):
    return tuple(PHOTO+_rz(HEADING)@(centre(f)+V((0,-.005,0))))

def palette():
    mat(RIM,'566873',.237,.69,grain=(220,.04,.000024))
    mat(CASE,'25333b',.354,.141)
    mat(EDGE,'b7c6cc',.26,.78)
    mat(GLASS,'060911',.183,.119,spec=.304,coat=.196)
    mat(UI,'f5f6f4',.49,glow=.816,spec=.12)
    mat(GOLD,'ffcc48',.362,glow=.89,spec=.117)
    mat(NAIL,'d59b86',.372,.019,coat=.194)
    mat(LUNE,'dfad95',.431,.018,coat=.053)
    hand=mat(SKIN,'c88d69',.553,spec=.246)
    nt=hand.node_tree;wire=nt.links.new;bs=nt.nodes['Principled BSDF']
    attr=new(nt,'Attribute',-1154,82,'随手部运动的材质')
    attr.attribute_name=SKINATTR
    noise=new(nt,'TexNoise',-928,116)
    wire(attr.outputs['Vector'],noise.inputs['Vector'])
    noise.inputs['Scale'].default_value=721.
    noise.inputs['Detail'].default_value=2.2
    band=new(nt,'ValToRGB',-659,82)
    for c,v in zip(band.color_ramp.elements,('bd815e','db9c78')):c.color=rgb(v)
    wire(noise.outputs[0],band.inputs[0]);wire(band.outputs[0],bs.inputs['Base Color'])
    normal=new(nt,'Bump',-379,-163)
    normal.inputs['Strength'].default_value=.218
    normal.inputs['Distance'].default_value=.000123
    wire(noise.outputs[0],normal.inputs['Height']);wire(normal.outputs[0],bs.inputs['Normal'])
    screen=mat(SCREEN,'141b25',.211,.081,spec=.342)
    screen.cycles.emission_sampling='NONE'
    nt=screen.node_tree
    wire=nt.links.new
    geo=new(nt,'NewGeometry',-1030,579)
    portal=new(nt,'BsdfRayPortal',-117,428,'取景镜头')
    portal.inputs['Color'].default_value=(1.136,1.158,1.19,1.)
    for j,name in enumerate((ORIGIN,DIRECTION)):
        p=396-j*263
        attr=new(nt,'Attribute',-1043,p,name)
        attr.attribute_name=name
        rot=new(nt,'VectorTransform',-776,p)
        rot.vector_type='VECTOR';rot.convert_from='OBJECT';rot.convert_to='WORLD'
        wire(attr.outputs['Vector'],rot.inputs[0])
        out=rot.outputs[0]
        if j==0:
            plus=new(nt,'VectorMath',-494,513)
            plus.operation='ADD'
            wire(geo.outputs['Position'],plus.inputs[0]);wire(out,plus.inputs[1])
            out=plus.outputs[0]
        wire(out,portal.inputs['Direction' if j else 'Position'])
    bs=nt.nodes['Principled BSDF'];bs.location=(114,-216)
    bs.inputs['Emission Color'].default_value=(.032,.039,.061,1.)
    bs.inputs['Emission Strength'].default_value=.419
    add=new(nt,'MixShader',383,417,'取景屏与环境反光')
    ray=new(nt,'LightPath',-136,837)
    weight=new(nt,'Math',115,704)
    weight.operation='MULTIPLY'
    weight.inputs[1].default_value=.903
    wire(ray.outputs['Is Camera Ray'],weight.inputs[0]);wire(weight.outputs[0],add.inputs[0])
    wire(bs.outputs[0],add.inputs[1]);wire(portal.outputs[0],add.inputs[2])
    surface=nt.nodes['Material Output'];surface.location=(666,418)
    wire(add.outputs[0],surface.inputs['Surface'])

def bind_screen(me,suit):
    # Explicit lens offsets and rays stored on the display's four corners.
    idx=suit.screen
    raw=suit.raw[idx]
    n=len(me.vertices)
    me.attributes.new(SKINATTR,'FLOAT_VECTOR','POINT').data.foreach_set('vector',suit.raw.astype(np.float32).ravel())
    for attr in (ORIGIN,DIRECTION):
        values=np.zeros((n,3),dtype=np.float32)
        if attr==ORIGIN:
            values[idx]=np.array([.052,.017,.02])-raw
        else:
            values[idx,0]=raw[:,0]/.182
            values[idx,1]=1.
            values[idx,2]=raw[:,2]/.182-.031
        me.attributes.new(attr,'FLOAT_VECTOR','POINT').data.foreach_set('vector',values.ravel())


def rounded(w,h,r,n=7):
    pts=[]
    for i,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(n+1):
            t=(i+j/n)*pi/2
            pts.append(((w*.5-r)*a+r*cos(t),(h*.5-r)*b+r*sin(t)))
    return pts

def telephone(suit):
    k=DEVICE
    def row(y,w,h,r):
        return k,[(x,y,z) for x,z in rounded(w,h,r,11)]
    # Front cover, raised trim, key caps, two rear lenses and a flash.
    suit.loft([row(.0058,.151,.071,.0093),row(.0051,.155,.074,.0104),
               row(.0042,.157,.076,.0109),row(.0027,.158,.077,.0114),
               row(-.0024,.158,.077,.0114),row(-.0041,.157,.076,.0111),
               row(-.00466,.155,.074,.01)], [CASE,CASE,RIM,RIM,RIM,EDGE])
    suit.loft([row(-.00437,.1554,.0745,.0101),row(-.00494,.1547,.0738,.01),
               row(-.00513,.1539,.0733,.0098)],GLASS)
    for x,w in ((-.034,.023),(.039,.018)):
        suit.bar(k,(x,0,.0387),w,.0032,.00151,RIM)
    for i in (-1,1):
        suit.bar(k,(i*.057,.0003,-.03848),.0018,.00541,.00055,CASE)
    suit.loft([(k,[(.0563+x,y,.014+z) for x,z in rounded(.034,.033,.006)])
               for y in (.0079,.0045)],RIM)
    for x,z in ((.049,.021),(.063,.007)):
        suit.tube(k,[(x,y,z) for y in (.006,.0089,.0096,.0098)],.00683,[CASE,EDGE,GLASS],30)
    suit.tube(k,[(.065,.007,.022),(.065,.0086,.022)],.00336,'秋衣 · 露',16)
    suit.tube(k,[(-.0724,-.005,0),(-.0724,-.00533,0)],.00188,RIM,22)
    suit.tube(k,[(-.0724,-.00529,0),(-.0724,-.0054,0)],.00158,GLASS,22)
    # LCD aperture in landscape orientation. 4:3 imaging area, two side strips.
    y=-.005219
    w=.0468
    h=.0351
    idx=len(G.verts);suit.note(k,idx,4)
    suit.screen=np.arange(idx,idx+4)
    mesh([(-w,y,-h),(w,y,-h),(w,y,h),(-w,y,h)],[(0,1,2,3)],SCREEN)
    def ring(x,z,r,width,m=UI):
        yy=-.005326
        f=[];v=[]
        for j in range(56):
            a=tau*j/56
            for t in (r,r-width):v.append((x+t*cos(a),yy,z+t*sin(a)))
            u=2*j;l=(u+2)%112
            f.append((u,l,l+1,u+1))
        suit.note(k,len(G.verts),len(v));mesh(v,f,m)
    def line(pts,m=UI,r=.000129):
        suit.tube(k,[(x,-.0054,z) for x,z in pts],r,m,6,ref=_Y)
    ring(.0614,.002,.00969,.00077)
    aperture=len(G.verts)
    ring(.0614,.002,.00788,.00785)
    suit.aperture=slice(aperture,len(G.verts))
    ring(.0614,.0257,.00411,.00023)
    line([(.059,.0253),(.0595,.027),(.0613,.0275),(.063,.0268),(.0631,.0262)])
    line([(.0634,.0264),(.0632,.0251),(.0641,.0258)])
    line([(.0636,.0253),(.0631,.0244),(.0615,.0239),(.0599,.0246)])
    # Flash-off icon, fine-level indicator and viewfinder corners.
    line([(-.0591,.0273),(-.0618,.0242),(-.0601,.0244),(-.0613,.0216),(-.0584,.025),(-.06,.0247),(-.0591,.0273)])
    line([(-.0631,.0267),(-.0576,.0221)])
    for x in (-.0621,-.0607,-.0593):
        line([(x,-.002),(x,.002)])
    for i in range(3):ring(-.0607,-.025+.0012*i,.000352,.000335)
    for j in range(3):
        ring(-.0436+j*.0014,.0317,.00037,.00032, GOLD if not j else UI)
    for j in (-1,1):
        for i in (-1,1):
            x=-.0267+i*.01091
            z=-.0049+j*.0158
            line([(x-i*.003,z),(x,z),(x,z-j*.003)],GOLD,.000162)
    for x,r in ((-.0017,.00021),(0,.00033),(.0017,.00021)):
        ring(x,-.03286,r,r*.93,GOLD if x==0 else UI)


def hold(suit,s):
    # Wrist, palm, fingers and nail surfaces in coordinates of the phone.
    def samples(rows,steps):
        data=[(j,*row) for j,row in enumerate(rows)]
        return [_curve(t/steps,data) for t in range((len(rows)-1)*steps+1)]
    def pipe(points,r,d=None,ref=_X):
        data=samples([(s*x,y,z,a,b) for (x,y,z),a,b in zip(points,r,d or r)],3)
        suit.tube(DEVICE,[v[:3] for v in data],[v[3] for v in data],
                  SKIN,18,[v[4] for v in data],ref)
    pipe([(.124,-.121,-.089),(.117,-.103,-.073),(.113,-.096,-.065),(.112,-.089,-.063),(.11,-.072,-.056),
          (.105,-.053,-.043),(.103,-.034,-.034),(.099,-.017,-.019),
          (.097,-.002,-.011),(.096,.004,-.008),(.096,.009,-.006)],
         [.019,.026,.028,.029,.027,.024,.021,.0182,.0157,.0145,.009],
         [.021,.03,.033,.033,.033,.034,.034,.033,.033,.031,.024])
    for j in range(4):
        z=(.026,.009,-.008,-.023)[j]
        a=.001*(1 if s>0 else -1)
        tip=(.061,.047,.052,.063)[j]+a
        rear=.0159 if j<2 and s>0 else .0134
        pipe([(.102,-.022,z-.021),(.104,-.011,z-.009),(.103,.002,z-.004),
              (.098,.014,z+.001),(.091,.021,z+.002),(.082,.023,z+.002),
              (.075,.021,z+.001),(tip+.009,rear+.0021,z), (tip+.004,rear,z-.002),
              (tip+.001,rear,z-.003), (tip,rear,z-.004)],
             [.0106,.0102,.01,.0099,.0093,.0088,.0089,.0084,.0078,.0055,.002],ref=_Z)
    # Follow the thumb's distal pad with the nail. Its boundary is sewn
    # into the skin mesh, with a small crescent and a crease at the joint.
    x=.0683 if s>0 else .0678
    z=-.0101 if s>0 else -.0224
    profile=[(.105,-.065,-.047,.014,.014),(.102,-.055,-.036,.0184,.0162),
             (.098,-.045,-.03,.0193,.0164),(.092,-.035,z-.011,.0168,.0151),
             (.087,-.026,z-.0063,.014,.0135),(.083,-.021,z-.003,.0129,.0123),
             (.08,-.0185,z-.0011,.0121,.0117),(.078,-.01743,z-.00024,.0119,.0116),
             (x+.0075,-.01634,z,.0111,.0112),(x+.0052,-.0158,z+.00045,.01074,.01071),
             (x+.0025,-.01543,z+.00083,.01052,.0104),(x,-.01529,z+.0012,.01029,.01015),
             (x-.002,-.01522,z+.00143,.00977,.00976),(x-.004,-.0152,z+.00161,.00893,.00922),
             (x-.0061,-.01521,z+.00172,.00768,.00817),(x-.008,-.01539,z+.00179,.00567,.00625),
             (x-.0091,-.01547,z+.00181,.00355,.0041),(x-.0098,-.0155,z+.00184,.00114,.00136)]
    data=samples([(s*t,y,u,w,d) for t,y,u,w,d in profile],4)
    def nail(t,a):
        return abs((t/4-10.99)/2.75)**2.19+abs(a/.596)**2.4
    n=56
    rows=[]
    for j,(xx,y,h,w,d) in enumerate(data):
        t=V(data[min(j+1,len(data)-1)][:3])-V(data[max(j-1,0)][:3])
        frame=P._axis(t,_Z)
        ring=[]
        for i in range(n):
            a=i*tau/n-pi
            radius=nail(j,a)
            raise_=.000297*clamp((1.3-radius)*1.71)
            crease=.00025*exp(-((abs(a)/1.1)**2))*sum(exp(-((j-c-1.3*a*a)/.86)**2)for c in (21.3,24.6))
            angle=a-s*pi/2
            ring.append(V((xx,y,h))+frame@V((w*cos(angle),(d+raise_-crease)*sin(angle),0)))
        rows.append((DEVICE,ring))
    first=len(G.faces)
    if s>0:
        # Move the right thumb pad across the glass as far as the shutter.
        # Keep the palm, first crease and device in the same material space.
        start=len(G.verts)
        suit.thumb=slice(start,start+n*len(rows))
        suit.thumb_weights=np.repeat([_smooth(j,6.,42.) for j in range(len(rows))],n)[:,None]
    suit.loft(rows,SKIN)
    for j in range(len(rows)-1):
        for i in range(n):
            a=(i+.5)*tau/n-pi
            bound=nail(j+.5,a)
            if bound<1:
                key=LUNE if j<35-8*a*a or j>=53 else NAIL
                G.slots[first+n*j+i]=G.indices.setdefault(key,len(G.indices))


def lean(q,angle):
    pivot=q['chest'].translation
    m=_frame(pivot,_ry(angle))@_frame(-pivot)
    for k in q:
        if k in ('chest','head','fall','pack') or isinstance(k,tuple) and k[0] in ('arm','elbow','forearm','hand'):
            q[k]=m@q[k]

class Photograph(P._Suit):
    def __init__(self):
        super().__init__(6,'stand')
        self.trousers();self.torso();self.carry();self.head()
        telephone(self)
        for side in (-1,1):hold(self,side)
        self.prepare()
        # This physical phone is the same size in any performer's hands.
        self.groups=[(key,idx,v/self.scale if key==DEVICE else v) for key,idx,v in self.groups]
    def sample(self,f):
        q=P._kinematics(self.i,'stand',.711+f/227.,True)
        focus=centre(f)/self.scale
        q[DEVICE]=_frame(focus)
        for s in (-1,1):
            shoulder=q['chest']@V((s*.189*self.width,-.005,P._SHOULDER))
            wrist=focus+V((s*.113,-.093,-.063))/self.scale
            _arm(q,s,shoulder,wrist,V((s*.462,-.36,-1.)),1.)
        C.turn(q,.237,-.164+.058*_smooth(f,-6,20))
        pts=self.at_pose(q)
        slide=_smooth(f,-1.,9.)*(1.-_smooth(f,12.,21.))
        tap=_smooth(f,6.,10.)*(1.-_smooth(f,11.,16.))
        # 10 frames into the shot. The fingertip arcs up before making
        # contact. A short squeeze of the shutter symbol confirms capture.
        arc=-.00255-.0031*sin(slide*pi)+.00215*tap
        pts[self.thumb]+=self.thumb_weights*np.array([-.00524*slide,arc,.01084*slide])
        pivot=np.asarray(centre(f))+np.array([.0614,-.005326,.002])
        pts[self.aperture]=pivot+(pts[self.aperture]-pivot)*(1.-.264*tap)
        return pts

class Lead(U.Student):
    def sample(self,f):
        q=U.pose('stand',.248+f/212.,True)
        closer=_smooth(f,9,46)
        gaze=1.-_smooth(f,12,33)
        lean(q,.129*closer)
        # Hold the same indigo field notebook across the jacket.
        chest=q['chest']
        shoulder=chest@V((.191*U._WIDTH*U._H,-.005*U._H,P._SHOULDER*U._H))
        wrist=chest@V((.103,.218,.182+.012*closer))
        _arm(q,1,shoulder,wrist,V((.391,-.685,-1.23)),U._H)
        hand=chest.to_3x3()@_ry(.28)@_rz(.977)@_rx(1.677)
        q['hand',1]=_frame(wrist,hand)
        C.turn(q,-.32-.524*gaze+.032*sin(f*.088),.021+.078*gaze)
        q['smile']=.17+.697*_smooth(f,11.,41.)-.18*_smooth(f,81.,96.)
        q['blink']=exp(-((f-24.)/1.39)**2)
        return self.at_pose(q)

class Friend(P._Suit):
    def __init__(self):
        super().__init__(3,'stand')
        self.trousers();self.torso();self.carry();self.head()
        self.hand(-1)
        self.open_hand()
        self.prepare()
    def open_hand(self):
        key='hand',1
        self.bead(('forearm',1),(0,0,0),.026,.025,.028,self.skin)
        self.shape(key,[(0.,0.,-.007,.024,.024),(0.,0.,.015,.029,.021),
                        (-.001,0.,.043,.037,.019),(0.,0.,.077,.037,.016),
                        (.001,0.,.089,.033,.013)],self.skin,14)
        for i in range(4):
            x=-.027+.018*i
            z=.081
            d=(.068,.078,.071,.054)[i]
            w=(-.013,-.002,.009,.019)[i]
            self.tube(key,[(x,0.,z),(x+.22*w,.001,z+.22*d),(x+.65*w,.005,z+.64*d),
                      (x+.93*w,.011,z+.923*d),(x+w,.013,z+d)],
                      [.0098,.0093,.008,.0073,.0039],self.skin,9)
        self.tube(key,[(-.019,.006,.019),(-.033,.013,.043),(-.048,.018,.054),
                  (-.059,.021,.069),(-.061,.021,.074)],[.014,.014,.011,.0094,.0044],self.skin,10)
    def sample(self,f):
        q=P._kinematics(3,'stand',.562+f/206.,True)
        closer=_smooth(f,8,37)
        lean(q,-.133*closer)
        gaze=1.-_smooth(f,2,24)
        C.turn(q,.318+.627*gaze,-.063+.069*sin(f*.064))
        lift=_smooth(f,20.,54.)
        sweep=_smooth(f,47,55)*sin((f-53.)*.262)
        wrist=V(_curve(f,[(-2.,.295,.031,.878),(17.,.307,.07,.897),
                      (30.,.415,.213,1.009),(41.,.496,.238,1.267),
                      (54.,.432,.196,1.507),(88.,.431,.211,1.536)]))
        wrist.x+=.031*sweep
        shoulder=q['chest']@V((.189*self.width,-.005,P._SHOULDER))
        lift_arm=_smooth(f,13.,31.)
        wrist=q['forearm',1].translation.lerp(wrist,lift_arm)
        at_rest=q['elbow',1].translation-shoulder
        bend=at_rest.normalized().lerp(V((1.34,-.437,-1.06)).normalized(),lift_arm)
        _arm(q,1,shoulder,wrist,bend,1.)
        palm=_ry(.079+.276*sweep)@_rx(-pi*(1-lift)-.083*lift)@_rz(1.349*(lift-1.))
        q['hand',1]=_frame(wrist,palm)
        return self.at_pose(q)

def actor(suit,label,origin,heading,ratio=1.,swatch=None):
    # Absolute keys local to this take. Include a sample outside both
    # shutter intervals for Catmull-Rom interpolation at the cut.
    G.verts[:]=suit.sample(-2.)
    me=flush('秋日 · 留影 · '+label,True)
    if isinstance(suit,Photograph):bind_screen(me,suit)
    ob=put(me,origin,heading,ratio,'草坪 · '+label)
    if swatch is not None:P.recolor(ob,swatch)
    for f in range(-2,SHOT.length+3,2):
        key=ob.shape_key_add(name='留影 %03d'%f,from_mix=False)
        key.interpolation='KEY_CATMULL_ROM'
        keys=me.shape_keys;keys.use_relative=False
        key.data.foreach_set('co',suit.sample(f).ravel())
    keys.name=ob.name+' · 排练'
    for j in (0,-1):
        keys.eval_time=keys.key_blocks[j].frame
        keys.keyframe_insert('eval_time',frame=SHOT.start-2+(0 if j==0 else 2*(len(keys.key_blocks)-1)))
    anim=keys.animation_data.action;anim.name=ob.name+' · 留影'
    for k in anim.fcurves[0].keyframe_points:k.interpolation='LINEAR'
    C.cast_window(ob,SHOT.start,SHOT.end)
    return ob

def build():
    P.init()
    palette()
    collection('12 · 师生/草坪合影')
    actor(Lead('stand'),'实习簿',LEAD,-2.927)
    actor(Friend(),'浅蓝同行',FRIEND,-2.811,RATE,4)
    actor(Photograph(),'拍照的同学',PHOTO,HEADING,1.,3)
