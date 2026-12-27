"""Original staffage for the campus walks. Units are metres. Forward is +Y.

The body is built from cross sections in local frames. Arms and legs use
two-link chains. Bake those frames to ordinary absolute shape keys so neither
a rig, drivers nor a script needs to run when the project is opened. Move
each mesh instance along its local +Y by stride(i) over period frames.

The seated figure's support surface is at local z=0.44, with hip centre
above the local origin. The figures are intended for outdoor context views.
"""
from craft import *
import core as C
from materials import mat,new

_H=1.735
_heights=(1.782,1.662,1.751,1.691,1.726,1.645,1.803,1.716,1.763,1.675,1.741,1.656)
_steps=(1.405,1.286,1.363,1.312,1.359,1.274,1.424,1.356,1.388,1.271,1.328,1.317)
def height(index):return _heights[index%12]
def stride(index):return _steps[index%12]
_titles={'walk':'步行','stand':'驻足','chat':'交谈','phone':'看手机','read':'读书','sit':'小坐'}
_cache={}
def _activity(i,pose):
    if pose=='sit':return 'read' if i in (0,2,5,7) else 'phone'
    return pose
_X=V((1,0,0));_Y=V((0,1,0));_Z=V((0,0,1))
_I=Matrix.Identity(3)
def _rx(a):return Matrix.Rotation(a,3,'X')
def _ry(a):return Matrix.Rotation(a,3,'Y')
def _rz(a):return Matrix.Rotation(a,3,'Z')
def _frame(p,r=_I):
    m=r.to_4x4()
    m.translation=p
    return m
def _axis(z,x=_X):
    z=z.normalized()
    y=z.cross(x).normalized()
    return Matrix((y.cross(z),y,z)).transposed()
def _half(a,b):
    return a.to_quaternion().slerp(b.to_quaternion(),.5).to_matrix()
def _ik(a,b,pole,u,v):
    """Elbow or knee given the lengths and a point-of-bend direction."""
    r=b-a;d=r.length
    axis=r.normalized()
    q=(pole-pole.dot(axis)*axis).normalized()
    x=(u*u-v*v+d*d)/(2*d)
    return a+axis*x+q*sqrt(max(0,u*u-x*x))
def _hermite(t,a,b,d0,d1):
    return mix(a,b,t*t*(3-2*t))+t*(1-t)*((1-t)*d0-t*d1)
def _profile(t,knots):
    """Time, ordinate and first derivative at each landmark."""
    for (a,p,x),(b,q,y) in zip(knots,knots[1:]):
        if t<=b:return _hermite((t-a)/(b-a),p,q,(b-a)*x,(b-a)*y)
    return knots[-1][1]

# Local sole profile in the sagittal plane. The ball of the foot is an
# extra hinge. In stance the pressure starts under the heel, travels over
# the flat sole and rolls out on the toe. The root displacement cancels
# the backwards motion of the planted shoe exactly on the flat section.
_FOOT=((-.078,.011),(-.073,.006),(-.059,0),(-.015,0),(.03,.002),
       (.103,0),(.13,0),(.158,0),(.188,.009),(.199,.015))
_BALL=.13
def _foot(s,p,L,spread,toe):
    """World coordinates relative to the moving body, before stature scaling."""
    # Pitch at the heel and at the forefoot.
    a=_profile(p,((0,.246,-3.68),(.078,0,0),(.354,0,0),
                  (.456,-.148,-2.89),(.531,-.475,-6.41),
                  (.605,-.966,-5.47),(.641,-1.064,0),(.719,-.691,6.95),
                  (.812,-.148,3.77),(.891,.125,2.21),(.966,.306,0),(1,.246,-3.68)))
    b=(a if p<.354 else 0.) if p<.446 else _profile(p,((.446,0,0),(.515,-.027,-.97),
                  (.605,-.527,-8.65),(.653,-.804,0),(.739,-.531,6.042),
                  (.812,-.148,3.77))) if p<.812 else a
    # The heel or toe bends around a fixed support point. During swing,
    # interpolate the sole path. The ankle then follows from the shoe pitch.
    if p<=.605:
        shift=L*(.246-p)
        up=0.
        drift=0.
    else:
        shift=_profile(p,((.605,L*(.246-.605),-L),(.642,-.374*L,0),
                        (.738,-.162*L,3.056*L),(.873,.166*L,1.843*L),
                        (.954,.264*L,0),(1,.246*L,-L)))
        up=_profile(p,((.605,0,0),(.685,.056,0),(.812,.018,0),
                       (.898,.034,0),(1,0,0)))
        drift=.023*sin(pi*(p-.605)/.395)**2
        if .795<p<.899:
            # Round the transition between heel and toe during swing.
            e=abs(sin(a))*.217
            up+=.5*(hypot(e,.019)-e)*sin(pi*(p-.795)/.104)**2
    pivot=-.059 if a>0 else .158
    rise=0.
    dist=pivot
    if a<0:
        for front,z in _FOOT[-2:]:
            length=front-pivot;dz=z-rise
            if length*sin(b)+dz*cos(b)>=0:break
            dist+=hypot(length,dz)
            rise=z
            pivot=front
    # For very steep angles support migrates to the front lip.
    rot=_rz(-s*toe)
    pitch=_rx(a)
    roll=_rx(b)
    r=_Y*(_BALL-pivot)-_Z*rise
    anchor=V((s*(spread+drift),shift,up))+rot@(_Y*dist)
    joint=anchor+rot@((pitch if pivot<0 else roll)@r)
    rear=_frame(joint-rot@(pitch@(_Y*_BALL)),rot@pitch)
    fore=_frame(joint-rot@(roll@(_Y*_BALL)),rot@roll)
    return rear,fore

# Anthropometry of the underlying figure, before stature scaling.
_HIP=.087
_THIGH=.416
_SHIN=.428
_ANKLE=.086
_SHOULDER=.448
_UPPER=.29
_LOWER=.244

def _pulse(t,centre,radius):
    """One raised-cosine accent, with a quiet interval either side."""
    d=abs((t-centre+.5)%1-.5)
    return .5+.5*cos(pi*d/radius) if d<radius else 0.

def _kinematics(i,pose,t,idle=False):
    walk=pose=='walk';sit=pose=='sit'
    prop=_activity(i,pose)
    narrow=i%2
    scale=height(i)/_H
    offset=1 if i%4<2 else -1
    width=1-.081*narrow+.031*sin(i*2.057)
    half=.189*width
    stride0=stride(i)/scale
    feet={}
    h={}
    if walk:
        cycle=t*tau
        swing=sin(cycle-.092)
        transfer=cos(cycle-.078)
        root=V((.029*swing,0,.906-.019*cos(cycle*2-.478)))
        hip_r=_rz(.101*transfer)@_ry(-.042*swing)
        lean=.071+.017*sin(cycle*2-.44)+(.018 if i in (0,2,7,10) else 0.)
        shoulder_r=_rz(-.102*transfer)@_rx(-lean)@_ry(.027*swing)
        glance=.122*sin(i*1.916+.419)+.057*offset
        neck_r=_rz(-.031*transfer+glance)@_rx(-.067-.023*cos(i*1.506)-.016*sin(cycle*2-.73))@_ry(.017*swing+.021*sin(i*1.64))
        for s in (1,-1):
            p=t if s==1 else (t+.5)%1
            feet[s]=_foot(s,p,stride0,.063+.009*(i%3==0),.065+.033*(i%3))
    elif sit:
        root=V((0,0,.44/scale+.088))
        hip_r=_rz(.021*offset)
        shoulder_r=_rz(.083*offset)@_rx(-.203)
        neck_r=_rz(.026*offset)@_rx(-.568)
        for s in (1,-1):
            flat=_frame((s*.142,.374+s*.085*offset,0),_rz(-s*.162))
            feet[s]=(flat,flat)
    else:
        attention=pose in ('read','phone')
        root=V((.027*offset,0,.921))
        hip_r=_rz(.069*offset)@_ry(-.027*offset)
        shoulder_r=_rz((.041 if attention else -.123)*offset)@_rx(-(.083 if attention else .017))@_ry(-.033*offset)
        look=(.052 if attention else .129 if pose=='chat' else .273)*offset
        neck_r=_rz(look)@_rx(-.539 if attention else .003+.049*cos(i*1.592))@_ry(.051*offset)
        if idle:
            # A small transfer of weight between planted feet. The shoulders
            # lead the hand and the head turns independently of the torso.
            angle=tau*t
            balance=.78*sin(angle+i*.923)+.22*sin(2*angle+i*.38)
            breath=sin(2*angle+i*1.717+.161*sin(angle))
            glance=_pulse(t,.477,.16)-.47*_pulse(t,.924,.112)
            talk=pose=='chat'
            lift=(.78*_pulse(t,.202,.154)+.33*_pulse(t,.318,.067)+
                  .204*_pulse(t,.182,.058)) if talk else 0.
            nod=(_pulse(t,.706,.063)+.39*_pulse(t,.797,.049)) if talk else 0.
            root.x+=.022*balance
            root.y+=.004*breath+.006*lift
            root.z=.928+.0015*breath
            hip_r=hip_r@_rz(.024*balance)@_ry(-.016*balance)
            shoulder_r=shoulder_r@_rz(.041*balance+.05*offset*(glance-lift))@_rx(-.013*breath-.026*lift-.018*nod)@_ry(.021*balance)
            yaw=(.057 if attention else .097 if talk else .217)*glance*offset+.033*balance
            neck_r=neck_r@_rz(yaw)@_rx(.029*breath-.144*nod+.047*lift-.051*glance)@_ry(.014*balance)
        for s in (1,-1):
            flat=_frame((s*(.112+.008*(i%3)),s*.074*offset,0),_rz(-s*(.197-s*offset*.061)))
            feet[s]=(flat,flat)
    if walk or idle:
        slack=.002 if walk else .0006
        softness=.009 if walk else .0018
        for s,(rear,_) in feet.items():
            ankle=rear@V((0,0,_ANKLE));joint=hip_r@(_X*(_HIP*s))
            dx=root.x+joint.x-ankle.x;dy=joint.y-ankle.y
            room=ankle.z-joint.z+sqrt((_THIGH+_SHIN-slack)**2-dx*dx-dy*dy)
            root.z=.5*(root.z+room-hypot(root.z-room,softness))
    h['hip']=_frame(root,hip_r)
    h['chest']=_frame(root,shoulder_r)
    h['head']=_frame(root+shoulder_r@V((0,.028 if prop in ('read','phone') else .017,.567)),neck_r)
    # A loose ponytail rotates around the tie. The pack yields a little to
    # the shoulders with a small lag. Both stay rigid above the attachments.
    tail=V((0,-.115,.138 if i==9 else .156))
    pivot=V((0,-.15,.429))
    sway=(tau*t if walk else 0.)
    hair_r=_ry(.083*sin(sway))@_rx(.061*sin(2*sway))
    bag_r=_ry(.019*sin(sway))@_rx(-.017*sin(2*sway))
    h['fall']=h['head']@_frame(tail-hair_r@tail,hair_r)
    h['pack']=h['chest']@_frame(pivot-bag_r@pivot,bag_r)
    for s,(rear,fore) in feet.items():
        hip=h['hip']@V((s*_HIP,0,0))
        ankle=rear@V((0,0,_ANKLE))
        knee=_ik(hip,ankle,V((s*.095,1,.066)),_THIGH,_SHIN)
        upper=_axis(hip-knee,hip_r@_X)
        lower=_axis(knee-ankle,_rz(-s*.052)@_X)
        h['thigh',s]=_frame(hip,upper)
        h['knee',s]=_frame(knee,_half(upper,lower))
        h['shin',s]=_frame(ankle,lower)
        h['foot',s]=rear
        h['toe',s]=fore
        arm=h['chest']@V((s*half,-.005,_SHOULDER))
        # Arms swing opposite to the legs. Independent flex at the elbow.
        turn=cos(t*tau-.152)*s if walk else 0
        angle=(-(.311+.038*sin(3.315*i+s*.531))*turn-.128) if walk else -.159-.043*s
        flex=.354-.127*turn+.051*sin(i*2.381) if walk else .402+.079*s
        if idle:
            angle+=.028*s*balance
            flex+=.026*breath
        upper_r=shoulder_r@_ry(-s*(.253 if idle else .215 if walk else .219))@_rx(angle)
        el=arm-upper_r@(_Z*_UPPER)
        reach=max(0,-turn)
        inward=.008-.073*(1-turn*turn)+.129*reach**3 if walk else -.042
        lower_r=shoulder_r@_ry(s*inward)@_rx(angle+flex)
        wrist=el-lower_r@(_Z*_LOWER)
        finger_r=lower_r@_rx(-.137-.038*turn)@_rz(s*(.308+.132*turn))
        special=None
        if prop=='phone':
            centre=V((root.x+.013*offset,.412 if not sit else .458,root.z+(.339 if not sit else .239)))
            h['phone']=_frame(centre,_rx(-.498 if not sit else -.834)@_rz(-.051*offset))
            if idle:
                h['phone']=h['phone']@_frame((0,0,.018*breath),_rx(.047*glance)@_rz(.036*balance))
            wrist=h['phone']@V((.064*s,-.011,-.128-.013*s))
            finger_r=h['phone'].to_3x3()@_rz(s*.171)@_rx(-pi)
            special=V((s*.265,-.316,-1))
        elif prop=='read':
            centre=V((root.x,.465 if sit else .392,root.z+(.252 if sit else .317)))
            h['book']=_frame(centre,_rx(-1.013 if sit else -.894)@_rz(-.043*offset))
            if idle:
                h['book']=h['book']@_frame((0,0,.013*breath),_rx(.037*glance)@_rz(.043*balance))
            wrist=h['book']@V((s*.104,.01,-.172))
            finger_r=h['book'].to_3x3()@_rx(-pi)
            special=V((s*(.495 if idle else .435),-.219,-1))
        elif pose=='chat' and s==offset:
            # Open palm at three different heights, with a relaxed wrist.
            reach=i%3
            palm=V((s*(.151+.038*reach),.318+.019*reach,root.z+.158+.067*reach))
            palm_r=_rz(.268*s)@_rx(1.717+.186*reach)@_rz(s*.992)
            if idle:
                # Turn the palm up briefly, then let it fall back toward
                # the belt while listening. IK carries both sleeve sections.
                u=.165+.065*sin(1.82*i)+.723*lift+.249*_pulse(t,.916,.094)
                palm.x+=.022*balance+s*(.043-.017*reach+.016*lift+.01*breath)
                wrist=wrist.lerp(palm,u)
                wrist.x+=.008*s*sin(pi*u)
                wrist.y+=.083*sin(pi*u)
                finger_r=finger_r.to_quaternion().slerp(palm_r.to_quaternion(),u).to_matrix()
            else:
                wrist=palm;finger_r=palm_r
            special=V((s*.431,-.382,-1))
        elif (pose=='stand' and s==offset and i in (0,1,2,7,9,10)) or (walk and s==offset and i in (2,9)):
            wrist=h['chest']@V((s*.142,.191,.302))
            finger_r=shoulder_r@_rx(-pi-.152)
            special=V((s*.427,.178,-1))
        if special is not None:
            el=_ik(arm,wrist,special,_UPPER,_LOWER)
            upper_r=_axis(arm-el)
            lower_r=_axis(el-wrist)
        h['arm',s]=_frame(arm,upper_r)
        h['elbow',s]=_frame(el,_half(upper_r,lower_r))
        h['forearm',s]=_frame(wrist,lower_r)
        h['hand',s]=_frame(wrist,finger_r)
    return h

# Four garment slots are independently replaceable on linked instances.
_swatches=(
    ('284579','365470','b5c4d5','282a31'),
    ('ae5735','263448','ebcc94','403a37'),
    ('e0d6bf','4e6985','9f674a','ad7050'),
    ('335954','252d39','938c68','b3a78f'),
    ('86a0b8','333b51','e6eff1','243445'),
    ('726254','25272b','c5bba2','495049'),
    ('842d37','5a6a7c','efdec5','383d46'),
    ('26262c','837569','96847b','3b4551'))
_dye={}
def _cloth(name,color,r=.708):
    p=mat('秋衣 · '+name,color,r,spec=.218)
    bs=p.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Sheen Weight'].default_value=.066
    if name[0] in '衣长背拼':
        # A little variation in the fabric. Generated coordinates stay on
        # the cloth as it travels along the path.
        nt=p.node_tree;wire=nt.links.new
        tex=new(nt,'TexCoord',-1184,171)
        scale=new(nt,'VectorMath',-960,178);scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(.55,.851,1.74)
        wire(tex.outputs['Generated'],scale.inputs[0])
        weave=new(nt,'TexNoise',-738,201)
        weave.inputs['Scale'].default_value=97.
        weave.inputs['Detail'].default_value=2.4
        weave.inputs['Roughness'].default_value=.673
        wire(scale.outputs[0],weave.inputs['Vector'])
        ramp=new(nt,'ValToRGB',-459,219)
        for v,j in zip((.713,1.196),ramp.color_ramp.elements):
            j.color=tuple(c*v for c in rgb(color)[:3])+(1.,)
        wire(weave.outputs[0],ramp.inputs[0])
        wire(ramp.outputs[0],bs.inputs['Base Color'])
        bump=new(nt,'Bump',-211,-92)
        bump.inputs['Strength'].default_value=.268
        bump.inputs['Distance'].default_value=.00093
        wire(weave.outputs[0],bump.inputs['Height'])
        wire(bump.outputs[0],bs.inputs['Normal'])
    return '秋衣 · '+name
def init():
    """Initialize once in the same Blender session as materials.palette()."""
    if _dye:return
    for j,tints in enumerate(_swatches):
        for k,hexcode in zip(('衣身','长裤','拼色','背包'),tints):
            name=_cloth(k+str(j+1),hexcode)
            _dye[name]=k
    for i,c in enumerate(('c88d69','deab88','c98c70','d19d76','edbb99')):
        mat('肤色 · '+str(i),c,.597,spec=.207)
    for i,c in enumerate(('171517','2f241f','201b1d','372825')):
        mat('发色 · '+str(i),c,.47,spec=.211)
    for k,c in [('墨','151521'),('露','e9e6df'),('粉','d0c2ae'),('石','777878'),
                ('底','bbad99'),('苔','777d47'),('柑','e19038'),('靛','233249')]:
        _cloth(k,c)
    for k,c,r,m in [
            ('眉','35241f',.62,0),('睑','573a33',.63,0),('唇','975247',.572,0),
            ('瞳','2e2220',.432,0),('耳','b9725c',.654,0),('丝','554139',.554,0),
            ('拉链','9a9591',.373,.568),('鞋底','3c3b41',.582,0),
            ('眼镜','211e23',.326,.41),('纸','eeeadc',.819,0),
            ('屏','475964',.196,.242),('封面','a35140',.648,0),
            ('书脊','843727',.711,0),('机身','212b36',.378,.349)]:
        mat('人像 · '+k,c,r,m,spec=.281)

def recolor(o,variant,*,hair=None):
    """Override clothing and optional hair colour without splitting a mesh."""
    for j,m in enumerate(o.data.materials):
        if m.name in _dye:
            slot=o.material_slots[j]
            slot.link='OBJECT'
            slot.material=mats['秋衣 · '+_dye[m.name]+str(1+variant%8)]
        elif hair is not None and m.name.startswith('发色 · '):
            slot=o.material_slots[j]
            slot.link='OBJECT'
            slot.material=mats['发色 · '+str(hair)]
    return o

_dark='秋衣 · 墨'
_light='秋衣 · 露'
_lining='秋衣 · 粉'
_ash='秋衣 · 石'
_zip='人像 · 拉链'
def _pow(x,q):return copysign(abs(x)**q,x)
def _ring(x,y,z,w,d,n=12,q=1,ripple=0,seed=0,hem=0):
    """Horizontal section. Smooth lobes suggest gathering at cuffs and seams."""
    v=[]
    for j,(a,b) in enumerate(circle(n)):
        theta=tau*j/n
        noise=sin(theta*5+seed)*.66+sin(theta*3-seed*.53)*.38
        f=1+ripple*noise
        v.append((x+w*_pow(a,q)*f,y+d*_pow(b,q)*f,z+hem*sin(theta*2+.71*seed)))
    return v

class _Suit:
    """Store each vertex once in a bone space shared by all shape samples."""
    def __init__(self,i,pose):
        check(not C.verts)
        self.i=i;self.pose=pose;self.idle=False
        self.narrow=i%2
        self.width=1-.081*self.narrow+.031*sin(i*2.057)
        self.scale=height(i)/_H
        self.sit=pose=='sit'
        self.code=(0,2,5,4,7,6,3,1,4,0,1,3)[i]
        self.coat,self.leg,self.trim,self.pack=[
            '秋衣 · '+k+str(1+self.code)for k in ('衣身','长裤','拼色','背包')]
        self.skin='肤色 · '+str((1,3,2,4,3,2,0,1,3,4,2,1)[i])
        self.hair='发色 · '+str((0,1,2,0,3,2,0,1,0,3,1,2)[i])
        self.bind={}
    def note(self,key,a,n):
        self.bind.setdefault(key,[]).extend(range(a,a+n))
    def loft(self,rows,m,caps=True,smooth=True):
        """Rows of (local frame, perimeter vertices). Side groups share normals."""
        n=len(rows[0][1]);count=len(rows)-1
        verts=[]
        for key,pts in rows:
            self.note(key,len(C.verts)+len(verts),n)
            verts.extend(pts)
        if isinstance(m,str):colors=[m]*count
        else:colors=m
        assert len(colors)==count and len(verts)==(count+1)*n
        f=[face for j in range(count) for face in bridge(n,True,j*n)]
        if caps:f.extend((tuple(reversed(range(n))),tuple(range(count*n,count*n+n))))
        a=len(C.faces)
        C.mesh(verts,f,colors[0])
        if smooth:C.smooth.extend(range(a,a+n*count))
        for j,col in enumerate(colors):
            if col!=colors[0]:
                C.slots[a+j*n:a+(j+1)*n]=[C.indices.setdefault(col,len(C.indices))]*n
        if caps:C.slots[-1]=C.indices[colors[-1]]
    def shape(self,k,profiles,m,n=12,q=1):
        self.loft([(k,_ring(x,y,z,w,d,n,q))for x,y,z,w,d in profiles],m)
    def bead(self,k,p,w,d,h,m,n=10,l=6,rot=None):
        x,y,z=p;rows=[]
        for j in range(l+1):
            a=(j/l-.5)*pi;f=max(.051,cos(a))
            v=_ring(0,0,h*sin(a),w*f,d*f,n)
            if rot is not None:v=[rot@V(i)for i in v]
            rows.append((k,[(x+s,y+t,z+u)for s,t,u in v]))
        self.loft(rows,m)
    def bar(self,k,p,w,d,h,m,rot=None):
        x,y,z=p;rows=[]
        for s in (-1,1):
            r=[(w*a/2,d*b/2,s*h/2)for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            if rot is not None:r=[rot@V(i)for i in r]
            rows.append((k,[(x+i,y+j,z+l)for i,j,l in r]))
        self.loft(rows,m,smooth=False)
    def tube(self,k,path,w,m,n=6,d=None,ref=_X):
        rows=[]
        if np.isscalar(w):w=[w]*len(path)
        if d is None:d=w
        elif np.isscalar(d):d=[d]*len(path)
        for j,p in enumerate(path):
            t=V(path[min(len(path)-1,j+1)])-V(path[max(0,j-1)])
            cross=_axis(t,ref)
            rows.append((k,[V(p)+cross@V((x*w[j],y*d[j],0))for x,y in circle(n)]))
        self.loft(rows,m)
    def prepare(self):
        self.raw=np.asarray(C.verts,dtype=np.float64)
        self.groups=[]
        used=np.empty(len(self.raw),dtype=np.uint8);used.fill(0)
        for key,indices in self.bind.items():
            idx=np.asarray(indices,dtype=np.int32)
            used[idx]+=1
            self.groups.append((key,idx,self.raw[idx]))
        check(np.all(used==1))
    def at(self,t):
        return self.at_pose(_kinematics(self.i,self.pose,t%1,self.idle))
    def at_pose(self,m):
        coords=np.empty_like(self.raw,dtype=np.float32)
        for key,idx,v in self.groups:
            r=np.asarray(m[key],dtype=np.float64)
            q=self.scale*(v@r[:3,:3].T+r[:3,3])
            if key=='chest':
                # Let the hem follow the hip while the shoulders rotate away.
                a=np.asarray(m['hip'],dtype=np.float64)
                f=np.clip((.267-v[:,2:3])/.341,0,1)
                q+=(self.scale*(v@a[:3,:3].T+a[:3,3])-q)*f*f*(3-2*f)
            if not self.sit and key in (('thigh',-1),('thigh',1),'hip'):
                # Tuck the trouser tops below the moving hem. Limit their
                # radius gradually in hip space before the seam.
                a=np.asarray(m['hip'],dtype=np.float64)
                p=(q/self.scale-a[:3,3])@a[:3,:3]
                u=p[:,0:1]/((self.waist-.035)*self.width)
                y=p[:,1:2]/.091
                amount=np.maximum(np.sqrt(u*u+y*y),1.)
                blend=np.clip((p[:,2:3]-self.hem+.151)/.118,0,1)
                p[:,:2]*=1+(1/amount-1)*blend*blend*(3-2*blend)
                q=self.scale*(p@a[:3,:3].T+a[:3,3])
            if self.sit and key in (('thigh',-1),('thigh',1),'hip'):
                # Compression on the bench. Keep the fabric against the seat.
                q[:,2]=np.maximum(q[:,2],.44)
                x0=.44+.088*self.scale
                # Compress the thighs lightly where the coat rests on the lap.
                lim=x0+self.scale*(.031+.168*np.clip((q[:,1]/self.scale-.093)/.167,0,1))
                q[:,2]=np.minimum(q[:,2],lim)
            coords[idx]=q
        return coords

    def shoe(self,s):
        rear='foot',s;fore='toe',s
        leather=(_light,_light,_dark,_lining,_dark,_light,_dark,_light,_light,_light,_dark,_lining)[self.i]
        toe=leather if self.i%4 else self.trim
        tread='人像 · 鞋底' if self.i%3 else '秋衣 · 底'
        sole=_light if self.i not in (2,4,10) else _ash
        # Side-to-side sections from toe cap to heel counter.
        widths=(.014,.029,.04,.045,.046,.056,.057,.054,.041,.016)
        tops=(.075,.094,.106,.117,.127,.08,.066,.059,.054,.047)
        mids=(.037,.037,.036,.036,.034,.026,.026,.026,.028,.032)
        bottom=[];middle=[];upper=[]
        for j in reversed(range(len(_FOOT))):
            y,z=_FOOT[j]
            key=rear if y<=_BALL else fore
            w=widths[j]*(.94 if self.narrow else 1.)
            x=s*(.003*sin(j*.8)+.002)
            def section(contour,base,amount):
                return key,[(x+w*dx,y,z+base+amount*dz)for dx,dz in contour]
            edge=[(-.89,0),(.89,0),(.994,.14),(.97,.846),(.91,1),(-.91,1),(-.97,.846),(-.994,.14)]
            bottom.append(section(edge,0,.009))
            middle.append(section(edge,.0085,mids[j]-.0085))
            rise=tops[j]-z-mids[j]
            upper.append(section([(-.914,-.044),(.914,-.044),(.95,.256),(.824,.695),(.556,.905),
                                  (.193,1),(-.193,1),(-.556,.905),(-.824,.695),(-.95,.256)],
                                  mids[j],max(.007,rise)))
        self.loft(bottom,tread)
        self.loft(middle,sole)
        self.loft(upper,[toe,leather,leather,leather,leather,leather,leather,leather,self.trim])
        self.shape(('shin',s),[(0,0,q,.039,.042)for q in (-.027,.023,.105)],_light,10)
        self.tube(rear,[(0,.017,.11),(0,.033,.126),(0,.055,.104),(0,.094,.082)],
                  [.025,.026,.027,.024],leather,6,.009)
        lace=_light if leather!=_light else _lining
        for j in range(4):
            y=.048+.013*j;z=.128-.0094*j
            self.tube(rear,[(-.027,y,z-.013),(0,y+.007,z+.001),(.027,y+.003,z-.013)],.0025,lace,5,ref=_Y)
        for x in (-1,1):
            self.tube(rear,[(x*.042,-.021,.074),(x*.045,-.003,.065),
                            (x*.046,.017,.057),(x*.043,.054,.056),(x*.045,.08,.052)],
                      [.004,.011,.006,.005,.003],toe if toe!=leather else self.trim,5,.0035,_Z)

    def trousers(self):
        i=self.i
        relaxed=i in (1,4,5,7,8,11)
        jog=i in (0,3,6,10)
        factor=.954 if self.narrow else 1.
        level=.011 if relaxed else .032 if jog else .04
        width=.073 if relaxed else .048 if jog else .058
        self.shape('hip',[(0,-.008,-.088,.09,.064),(0,-.012,-.071,.143,.098),
                   (0,-.012,-.024,.173,.119),(0,-.007,.033,.177,.116),(0,0,.099,.157,.102)],
                   self.leg,16,.814)
        for s in (-1,1):
            self.shoe(s)
            shin='shin',s;knee='knee',s;thigh='thigh',s
            rows=[]
            def add(key,z,w,d,back=0,f=.026,r=.006):
                j=len(rows)
                x=.003*cos(1.71*j)*s
                verts=_ring(x,back,z,w*factor,d*factor,14,.899,f,j*.962+s*.676,r)
                rows.append((key,verts))
            add(shin,level,width,width+.003,0,.018,.002)
            add(shin,level+.026,width+.001,width+.003,0,.019,.004)
            add(shin,level+.031,width+.007,width+.012,.001,.062)
            add(shin,level+.047,width+.008,width+.012,.003,.057)
            add(shin,level+.066,width-.003,width+.007,-.006,.026,.011)
            add(shin,.146,.073 if relaxed else .06,.078 if relaxed else .067,-.002,.047)
            add(shin,.238,.079 if relaxed else .069,.083 if relaxed else .073,-.008)
            add(shin,.313,.077 if relaxed else .066,.076 if relaxed else .065,-.009,.046,.012)
            add(knee,-.057,.074 if relaxed else .062,.071 if relaxed else .062,-.005,.069,.011)
            add(knee,-.017,.079 if relaxed else .068,.073 if relaxed else .067,0,.068,.014)
            add(knee,.012,.076 if relaxed else .065,.072 if relaxed else .069,.008,.036)
            add(knee,.041,.081 if relaxed else .071,.077 if relaxed else .073,.011,.043,.013)
            add(thigh,-.328,.082 if relaxed else .073,.082 if relaxed else .075,.01,.055,.014)
            add(thigh,-.244,.085 if relaxed else .077,.092 if relaxed else .085,.013,.024,.008)
            add(thigh,-.13,.089,.104,.01,.038,.013)
            add(thigh,-.042,.097,.117,.005,.037,.011)
            add(thigh,.021,.094,.111,.004,.026)
            add(thigh,.059,.084,.098,0,.013,.002)
            self.loft(rows,self.leg)
            if i in (0,4,8):
                # Pleated outer thigh pocket and flap.
                self.bar(thigh,(s*.078,.014,-.162),.023,.119,.136,self.leg,_rx(-.061))
                self.bar(thigh,(s*.088,.012,-.113),.012,.127,.039,self.leg,_rx(-.061))
                self.bead(thigh,(s*.094,.013,-.116),.002,.005,.005,_dark,7,3)

    def torso(self):
        i=self.i
        n=20
        wool=i in (3,5,8,11)
        hood=i in (0,3,7,8)
        rib=i in (1,3,4,5,6,8,11)
        compact=i in (1,5,11)
        jacket=self.coat
        border=self.trim if i in (4,6)else jacket
        w=self.width
        base=.073 if self.sit else .012 if compact else -.091 if i in (7,10) else -.047
        # Taper the field coat and let the sweater gather above its ribbing.
        waist=.175 if compact else .186 if rib else .196
        under=.027 if self.sit else 0.
        self.hem=base
        self.waist=waist
        rows=[];colors=[]
        def add(z,rx,ry,cy=0,f=.021,h=.005,col=None):
            a=len(rows)
            verts=_ring(0,cy,z,rx*w,ry*(.979 if self.narrow else 1),n,.899,
                        f,a*1.358+i*.47,h)
            rows.append(('chest',verts))
            if a:colors.append(col or jacket)
        add(base,waist-.011,.122,-.003,.015,.011)
        add(base+.012,waist,.129,-.003,.021,.009,border)
        add(base+.029,waist,.129,-.003,.021,.008,border)
        add(base+.04,waist+.008,.135,.002,.036,.009)
        add(base+.061,waist+.011,.139,.001,.042,.008)
        add(base+.097,waist+.005,.131,-.003,.043,.014)
        add(.185+under,.173 if self.narrow else .181,.124,-.005,.033,.007)
        add(.267,.178 if self.narrow else .187,.126,-.008,.026,.008)
        add(.34,.185 if self.narrow else .196,.136,.003,.015,.005)
        add(.389,.202,.133,.002,.012,.003,self.trim if i==0 else jacket)
        add(.418,.211,.123,-.005,.013,.005,self.trim if i in (0,6) else jacket)
        add(.457,.223,.111,-.008,.017,.005,self.trim if i==6 else jacket)
        add(.477,.21,.098,-.009,.021,.004,self.trim if i==6 else jacket)
        add(.498,.163,.088,-.006,.02,.003)
        add(.523,.106,.081,.003,.014,.003)
        add(.534,.071,.067,.009,.025,.003,border)
        self.loft(rows,colors)
        # The neckline runs into the base of the jaw.
        neck=.973 if self.narrow else 1.
        self.shape('chest',[(0,.005,.488,.079,.073),(0,.009,.533,.062*neck,.058),
                     (0,.009,.573,.053*neck,.053),(0,.006,.641,.058,.054)],self.skin)
        # Closures follow the original cross sections.
        zipline=[v[n//4] for _,v in rows]
        def point(x,z,d=.005):
            for k in range(1,len(rows)):
                if zipline[k][2]>z:break
            a,b=zipline[k-1],zipline[k]
            t=clamp((z-a[2])/(b[2]-a[2]))
            def side(row):
                j=n//4
                for j in range(n//2):
                    if row[j+1][0]<=x:break
                a,b=row[j],row[j+1]
                return mix(a[1],b[1],clamp((x-a[0])/(b[0]-a[0])))
            return (x,mix(side(rows[k-1][1]),side(rows[k][1]),t)+d,z)
        self.front=point
        if not wool:
            end=len(rows)-1 if i not in (1,2,7,10) else 8 if i==10 else 10
            seam=[(x,y+.003,z)for x,y,z in zipline[:end+1]]
            self.tube('chest',seam,.006 if i==10 else .0045,_dark if i in (1,2,7,10) else _zip,6,.003)
            x,y,z=seam[-1]
            self.bar('chest',(x,y+.006,z-.012),.009,.007,.03,_zip,_rz(.152))
            if end<len(rows)-1:
                # Triangular opening in the field jacket and folded edges.
                panels=[];edges={-1:[],1:[]}
                for j in range(end,len(rows)):
                    z=zipline[j][2]
                    dx=(j-end)/(len(rows)-1-end)*.059+.002
                    for s in edges:edges[s].append(point(s*dx,z,.009))
                    panels.append(('chest',[point(-dx,z,.008),point(0,z,.009),point(dx,z,.008),
                                         point(dx,z,-.005),point(0,z,-.005),point(-dx,z,-.005)][::-1]))
                self.loft(panels,_light)
                for s,path in edges.items():
                    self.tube('chest',path,[.007+.016*(k/(len(path)-1))for k in range(len(path))],jacket,6,.006)
            if i in (0,4,6,9):
                self.shape('chest',[(0,0,.493,.119,.095),(0,.002,.514,.102,.092),
                          (0,.009,.55,.089,.081),(0,.007,.555,.086,.079)],jacket,16,.838)
                self.tube('chest',[(0,.089,.502),(0,.096,.53),(0,.09,.553)],.005,_zip)
        if hood:
            self.shape('chest',[(0,-.112,.31,.027,.027),(0,-.129,.355,.096,.047),
                       (0,-.126,.413,.134,.063),(0,-.091,.476,.149,.087),
                       (0,-.057,.521,.132,.11),(0,-.052,.542,.112,.095),
                       (0,-.061,.555,.084,.079)],jacket,18,.865)
            for s in (-1,1):
                self.tube('chest',[(s*.107,-.074,.531),(s*.109,.006,.525),
                          (s*.083,.069,.508),(s*.048,.075,.502)],
                          [.024,.025,.019,.014],jacket,9,ref=_Z)
                if i in (3,8):
                    path=[point(s*q,z,.008)for q,z in [(.04,.51),(.043,.483),(.046,.447),(.043,.413),(.042,.391),(.044,.369+s*.013)]]
                    self.tube('chest',path,.0026,_light,5)
                    x,y,z=path[-1]
                    self.bar('chest',(x,y,z),.006,.007,.015,_zip,_rz(.316))
        if wool:
            self.shape('chest',[(0,.009,.51,.093,.09),(0,.017,.52,.083,.077),
                  (0,.013,.535,.078,.074)],border,16)
        if i in (3,8):
            pouch=[]
            for z,w0 in [(.01,.124),(.027,.134),(.069,.129),(.102,.102),(.158,.078),(.171,.067)]:
                z+=base+.046
                row=[point(w0*j/4,z,.009)for j in range(-4,5)]
                row.extend(point(w0*j/4,z,-.014)for j in range(4,-5,-1))
                pouch.append(('chest',row[::-1]))
            self.loft(pouch,jacket)
        elif not wool:
            for s in (-1,1):
                path=[point(s*q*w,base+z,.004)for q,z in [(.101,.084),(.116,.126),(.13,.179),(.138,.205)]]
                self.tube('chest',path,.008,jacket,6,.004)
                self.tube('chest',[(x,y+.004,z)for x,y,z in path],.0017,_zip if i%2 else _dark,4)
        if i in (2,10):
            for s in (-1,1):
                path=[point(s*x,z,.009)for x,z in ((.039,.326),(.077,.327),(.109,.329),(.132,.334))]
                self.tube('chest',path,.015,jacket,6,.004,_Z)
                self.bead('chest',point(s*.081,.326,.015),.006,.003,.006,_zip,7,4)
        if i in (0,3,4,6,7,8):
            # A small embroidered ridge, drawn from scratch.
            for k in (0,1):
                x=.039+.018*k;z=.381-.012*k
                line=[point(q,l,.005) for q,l in ((x,z),(x+.013,z+.015),(x+.027,z))]
                self.tube('chest',line,.0022,self.trim if i!=0 else jacket,5,ref=_Z)
        for s in (1,-1):self.sleeve(s)

    def sleeve(self,s):
        upper=('arm',s);lower=('forearm',s);elbow=('elbow',s)
        i=self.i
        short=i in (1,10)
        armcolor=self.trim if i in (4,6) else self.coat
        rib=self.coat if i in (4,6) else armcolor
        width=(.939 if self.narrow else 1)*(.89 if i==10 else .929)
        rows=[];colors=[]
        def add(key,z,w,d,ripple=.039,hem=.005,m=None,dy=0):
            j=len(rows)
            v=_ring(.002*sin(j*.971),dy,z,width*w,width*d,14,.97,ripple,j*.889+s*.715,hem)
            rows.append((key,v))
            if j:colors.append(m or armcolor)
        add(lower,.013 if short else -.006,.044,.047,.024,.002)
        add(lower,.039 if short else .025,.045,.05,.024,.002,rib)
        add(lower,.046 if short else .032,.057,.062,.064,.004,rib)
        add(lower,.061,.057,.062,.059,.006)
        add(lower,.085,.053,.059,.073,.009)
        add(lower,.107,.059,.065,.046,.009)
        add(lower,.159,.059,.067,.044,.006)
        add(lower,.195,.063,.069,.041,.009)
        add(elbow,-.022,.065,.071,.067,.009,dy=-.005)
        add(elbow,.013,.067,.073,.056,.007,dy=-.004)
        add(upper,-.244,.064,.067,.074,.012)
        add(upper,-.213,.066,.069,.048,.009)
        add(upper,-.153,.068,.074,.034,.006)
        add(upper,-.099,.071,.081,.023,.004,self.trim if i==0 else armcolor)
        add(upper,-.061,.073,.082,.025,.004,self.trim if i==0 else armcolor)
        add(upper,-.012,.071,.075,.024,.003)
        add(upper,.018,.062,.063,.027,.003)
        add(upper,.037,.05,.051,.025,.002)
        add(upper,.045,.022,.026,.017,.001)
        self.loft(rows,colors)
        if i==6:
            for v in (-1,1):
                path=[(s*q,v*.014,z)for z,q in ((-.203,.066),(-.144,.067),(-.093,.069),(-.036,.071),(.016,.063))]
                self.tube(upper,path,.005,self.coat,5,.003,_Y)

    def carry(self):
        i=self.i
        if self.sit:return
        m=self.pack;k='chest'
        if i in (0,1,2,7,9,10):
            wide=i in (0,2,10)
            strap=m
            # Two padded shoulder straps with a buckle and an adjustable tail.
            for s in (1,-1):
                pts=[(s*x*self.width,y,z)for x,y,z in [
                    (.134,-.182,.107),(.169,-.094,.157),(.177,-.016,.198),
                    (.163,.067,.224),(.139,.094,.282),(.127,.112,.342),
                    (.111,.11,.39),(.112,.096,.44),(.119,.07,.495),
                    (.121,.038,.522),(.122,-.009,.523),(.118,-.06,.505),
                    (.115,-.108,.456),(.109,-.144,.402)]]
                for j in range(3,9):
                    x,y,z=pts[j]
                    pts[j]=self.front(x,z,.0065 if j<7 else .0095)
                w=[.016,.016,.016,.017,.023,.025,.026,.026,.026,.026,.027,.027,.026,.021]
                self.tube(k,pts,w,strap,8,[.004 if j<4 else .011 for j in range(len(pts))])
                self.bar(k,self.front(s*.133*self.width,.26,.008),.043,.016,.028,_dark,_ry(-s*.324))
                self.tube(k,[self.front(s*x*self.width,z,.011)for x,z in
                          ((.137,.254),(.148,.222),(.157,.185))],.011,strap,5,.003)
                self.bar(k,self.front(s*.111*self.width,.392,.015),.042,.006,.008,self.trim,_ry(-s*.112))
            # Rounded laptop compartment, outside pocket, welt and zip pulls.
            k='pack'
            w=1.03 if wide else .887
            self.shape(k,[(0,-.211,.056,w*.121,.045),(0,-.204,.069,w*.155,.083),
                     (0,-.202,.096,w*.163,.094),(0,-.201,.205,w*.168,.098),
                     (0,-.197,.367,w*.163,.088),(0,-.184,.42,w*.154,.083),
                     (0,-.175,.457,w*.112,.067),(0,-.176,.463,w*.064,.041)],m,18,.605)
            self.shape(k,[(0,-.279,.084,w*.103,.02),(0,-.282,.092,w*.127,.033),
                      (0,-.285,.121,w*.137,.05),(0,-.282,.206,w*.132,.048),
                      (0,-.279,.234,w*.118,.041),(0,-.278,.24,w*.097,.036)],m,14,.545)
            self.bar(k,(0,-.333,.192),w*.217,.004,.007,_dark)
            self.bar(k,(w*.084,-.338,.181),.008,.006,.026,_zip,_ry(-.161))
            self.bar(k,(-w*.093,-.335,.127),.041,.005,.024,self.trim)
            self.tube(k,[(w*x,-.243+.008*cos(12*x),z) for x,z in
                      ((-.166,.147),(-.168,.236),(-.164,.343),(-.144,.407),
                       (-.109,.442),(-.064,.451),(0,.455),(.064,.451),
                       (.109,.442),(.144,.407),(.164,.343),(.168,.236),(.166,.147))],
                      .0045,_dark,6,ref=_Y)
            self.bar(k,(w*.157,-.235,.373),.008,.013,.04,_zip,_ry(-.212))
            self.bar(k,(w*.159,-.247,.365),.012,.014,.026,self.trim)
            if wide:
                self.shape(k,[(w*.146,-.235,.085,.029,.038),(w*.148,-.229,.109,.046,.047),
                            (w*.157,-.229,.227,.043,.05)],m,11,.788)
                self.shape(k,[(w*.168,-.229,.188,.032,.035),(w*.168,-.229,.287,.032,.035),
                             (w*.168,-.229,.301,.019,.019),(w*.168,-.229,.32,.02,.02)],
                            [_ash,_ash,self.trim],11)
        elif i in (3,8,11):
            # Crossbody pouch, clear of the arm swing.
            strap=[(-.136,-.067,.486),(-.132,-.016,.511),(-.114,.033,.518)]
            for x,z in ((-.088,.494),(-.074,.471),(-.051,.439),(-.019,.395),
                        (.006,.359),(.044,.311),(.083,.26),(.112,.219),(.14,.166)):
                strap.append(self.front(x,z,.013 if z<.465 else .018))
            strap.extend([(.168,.026,.126),(.153,-.071,.104),(.114,-.117,.131),
                          (.024,-.146,.246),(-.071,-.132,.367),(-.126,-.109,.446),(-.136,-.067,.486)])
            self.tube(k,strap,.02,m,8,.007)
            self.shape(k,[(.059,-.166,.064,.064,.028),(.063,-.163,.079,.094,.054),
                          (.062,-.161,.171,.097,.061),(.061,-.161,.206,.079,.034)],m,12,.511)
            self.bar(k,(.058,-.221,.156),.112,.007,.008,self.trim,_ry(-.065))

    def props(self):
        pose=_activity(self.i,self.pose)
        if pose=='phone':
            k='phone'
            self.bar(k,(0,0,0),.075,.009,.152,'人像 · 机身')
            self.bar(k,(0,-.0052,0),.069,.0018,.144,'人像 · 屏')
            self.bar(k,(.019,.0058,.052),.029,.003,.035,_dark)
            for z in (.058,.046):self.bead(k,(.02,.007,z),.005,.002,.005,_zip,8,4)
        if pose=='read':
            k='book'
            self.bar(k,(0,.022,0),.023,.034,.207,'人像 · 书脊' if self.i%3 else _dark)
            for s in (-1,1):
                x=.074*s
                self.bar(k,(x,-.011,0),.146,.027,.197,'人像 · 纸',_rz(-s*.253))
                self.bar(k,(x,.005,0),.154,.005,.207,'人像 · 封面' if self.i%3 else '秋衣 · 靛',_rz(-s*.253))
                for j in range(4):
                    self.bar(k,(x,-.026,.074-.011*j),.078,.0017,.0022,_ash,_rz(-s*.253))
            self.bar(k,(.09,.006,.052),.091,.004,.018,_lining,_rz(-.253))
        for s in (1,-1):self.hand(s)

    def hand(self,s):
        pose=_activity(self.i,self.pose)
        k='hand',s
        color=self.skin
        self.bead(('forearm',s),(0,0,.002),.027,.031,.027,color,10,5)
        if pose=='phone':
            k='phone'
            self.tube(k,[(s*.064,-.011,-.128-.013*s),(s*.057,-.004,-.086),
                         (s*.048,.002,-.057),(s*.045,.003,-.027)],
                         [.024,.027,.022,.014],color,9,[.029,.033,.028,.017])
            for j in range(4):
                z=-.025-.015*j
                self.tube(k,[(s*.048,.006,z),(s*.041,.016,z+.004),
                             (s*.026,.017,z+.008),(s*.012,.011,z+.008)],
                             [.009,.009,.008,.006],color,6,ref=_Z)
            self.tube(k,[(s*.051,-.011,-.061),(s*.039,-.021,-.036),
                       (s*.025,-.017,-.016+s*.013),(s*.018,-.012,-.009+s*.013)],
                       [.014,.012,.01,.007],color,7,ref=_Z)
            return
        if pose=='read':
            k='book'
            self.tube(k,[(s*.104,.01,-.172),(s*.114,.001,-.14),
                         (s*.12,-.003,-.108),(s*.123,-.001,-.081)],
                         [.023,.032,.033,.023],color,9,[.024,.026,.021,.016])
            for j in range(4):
                x=(.143-.015*j)*s
                self.tube(k,[(x,0,-.107),(x,.008,-.086),(x,.008,-.059),
                             (x+.006*s,.001,-.045+.004*j)],
                             [.009,.009,.008,.006],color)
            self.tube(k,[(s*.121,-.012,-.13),(s*.117,-.046,-.111),
                         (s*.111,-.061,-.09),(s*.101,-.058,-.078)],
                         [.016,.012,.011,.008],color,7)
            return
        offset=1 if self.i%4<2 else -1
        if s==offset and ((pose=='stand' and self.i in (0,1,2,7,9,10)) or
                          (pose=='walk' and self.i in (2,9))):
            k='chest'
            self.tube(k,[(s*.142,.191,.302),(s*.135,.163,.333),
                         (s*.12,.153,.36),(s*.112,.148,.389)],
                         [.024,.027,.029,.027],color,9,[.027,.026,.023,.018])
            for j in range(4):
                z=.399-.016*j
                self.tube(k,[(s*.13,.153,z),(s*.106,.158,z),
                             (s*.093,.14,z-.003),(s*.094,.126,z-.009)],
                             [.009,.009,.008,.006],color,6,ref=_Z)
            self.tube(k,[(s*.149,.153,.34),(s*.142,.161,.359),
                        (s*.125,.168,.381),(s*.108,.166,.383)],
                        [.014,.012,.011,.008],color,7,ref=_Z)
            return
        # Softly curled fingers. Individual fingertips separate in conversation.
        open_hand=pose=='chat' and s==offset
        self.shape(k,[(-s*.006,0,-.103,.013,.035),(-s*.004,.002,-.087,.018,.041),
                    (0,.002,-.047,.023,.043),(0,0,-.022,.027,.034)],color,10,.836)
        for j in range(4):
            y=.03-.019*j
            length=(.07,.079,.072,.055)[j]
            curve=.013 if open_hand else .031+.003*j
            d=(.008*(1-j*.65) if open_hand else -.004-.0021*j)
            bend=0 if open_hand else .012+.003*j
            self.tube(k,[(-s*.004,y,-.087),(-s*.009,y+.45*d,-.111),
                         (-s*curve*.58,y+.89*d,-.091-.77*length+.23*bend),
                         (-s*curve,y+d,-.09-length+bend)],
                      [.01,.0094,.0081,.0069],color,6,ref=_Y)
        self.tube(k,[(0,.024,-.04),(-s*.011,.039,-.06),
                     (-s*.023,.045,-.079),(-s*.03,.044,-.094)],
                     [.017,.015,.011,.008],color,7)

    def head(self):
        # A continuous cheek, jaw and nasal bridge. More points are allocated
        # across the front of each horizontal section than across the nape.
        k='head'
        width=(.974 if self.narrow else 1.013)+.028*sin(self.i*2.013)
        rows=[]
        # z, width, rear, width-midpoint y, front, bridge relief
        profile=[
           (.008,.012,.045,.061,.074,0),
           (.013,.027,.031,.055,.083,0),
           (.024,.042,.011,.039,.087,0),
           (.039,.053,-.025,.015,.088,0),
           (.049,.058,-.047,.006,.091,0),
           (.058,.061,-.058,.003,.094,0),
           (.066,.064,-.068,.001,.091,.002),
           (.074,.066,-.078,-.001,.089,.009),
           (.078,.067,-.082,-.001,.089,.021),
           (.084,.069,-.086,-.002,.09,.025),
           (.092,.072,-.091,-.002,.092,.02),
           (.103,.074,-.096,-.003,.093,.014),
           (.113,.075,-.1,-.004,.093,.01),
           (.121,.075,-.102,-.004,.093,.008),
           (.131,.075,-.102,-.004,.094,.007),
           (.138,.076,-.102,-.004,.096,.006),
           (.151,.076,-.101,-.004,.096,.002),
           (.174,.074,-.096,-.004,.092,0),
           (.196,.068,-.083,-.006,.082,0),
           (.214,.053,-.067,-.007,.063,0),
           (.227,.033,-.047,-.008,.036,0),
           (.231,.016,-.024,-.008,.013,0)]
        cols=(1,.957,.875,.768,.663,.557,.47,.387,.289,.205,.128,.063,0)
        across=cols+tuple(-v for v in cols[-2::-1])
        for z,w,b,c,f,nose in profile:
            points=[]
            for q in across:
                x=w*q
                y=c+(f-c)*max(0,1-abs(q)**2.585)**.438
                # Nose, nostrils, soft eye sockets, brow and cheekbone.
                y+=nose*exp(-(x/(.011 if z>.078 else .014))**2)
                y+=.009*exp(-((abs(x)-.013)/.005)**2-((z-.078)/.006)**2)
                y-=.008*exp(-((abs(x)-.031)/.019)**2-((z-.119)/.009)**2)
                y+=.0036*exp(-((abs(x)-.033)/.023)**2-((z-.135)/.009)**2)
                y+=.0045*exp(-((abs(x)-.043)/.024)**2-((z-.096)/.014)**2)
                points.append((x*width,y,z))
            for j in range(1,10):
                a=j*pi/10
                points.append((-w*width*cos(a),c+(b-c)*sin(a),z))
            rows.append((k,points))
        self.loft(rows,self.skin)
        def face(x,z,d=0):
            for j in range(1,len(profile)):
                if profile[j][0]>=z:break
            t=(z-profile[j-1][0])/(profile[j][0]-profile[j-1][0])
            def sample(row):
                for j in range(len(across)-1):
                    if row[j+1][0]<=x:break
                a,b=row[j],row[j+1]
                return mix(a[1],b[1],clamp((x-a[0])/(b[0]-a[0])))
            return x,mix(sample(rows[j-1][1]),sample(rows[j][1]),t)+d,z
        for s in (-1,1):
            self.bead(k,(s*.075*width,-.003,.096),.012,.021,.032,self.skin,10,5,_rx(.22))
            self.bead(k,(s*.083*width,.001,.096),.005,.012,.019,'人像 · 耳',8,4,_rx(.31))
            self.bead(k,(s*.08*width,.011,.086),.006,.007,.011,self.skin,8,4)
            self.bead(k,face(s*.009,.076,.0006),.0039,.0014,.0013,'人像 · 唇',7,3,_rz(-s*.208))
            # A fine brow and very small almond aperture. No baked textures.
            line=[face(s*x,z,.001)for x,z in
                    ((.015,.137),(.022,.139),(.033,.14),(.042,.141),(.05,.139),(.055,.136))]
            self.tube(k,line,[.001,.0023,.0023,.0018,.0013,.0005],'人像 · 眉',5,.0011,_Z)
            upper=[];lower=[];eye=[]
            for j in range(9):
                t=j/8
                x=s*(.017+.029*t)
                z=.117+.002*t
                h=.021+.979*sin(t*pi)
                upper.append(face(x,z+.0038*h,.0013))
                lower.append(face(x,z-.0024*h,.001))
                for a in (-1,1):eye.append(face(x,z+h*(.0038 if a>0 else -.0024),.0012))
            self.note(k,len(C.verts),len(eye))
            C.mesh(eye,[(j,j+1,j+3,j+2) if s==1 else (j+2,j+3,j+1,j)
                       for j in range(0,len(eye)-2,2)],_lining,True)
            self.tube(k,upper,.0012,'人像 · 眉',5,.0015,_Z)
            self.tube(k,lower,.00062,'人像 · 睑',4,.00075,_Z)
            self.bead(k,face(s*.031,.1174 if self.pose in ('read','phone','sit') else .1185,.002),.0057,.0019,.0031,'人像 · 瞳',8,4,_rz(-s*.26))
        top=[];lip=[]
        for j in range(-5,6):
            x=(.0043+.00023*cos(self.i*3.4))*j
            z=.054+(.0019+.0014*sin(self.i*1.856))*(j/5)**2
            top.append(face(x,z,.0007));lip.append(face(x,z-.0025,.0004))
        self.tube(k,top,[.0005+.0008*sin(j*pi/10)for j in range(11)],'人像 · 唇',5,.0009,_Z)
        self.tube(k,lip,[.00018+.00104*sin(j*pi/10)for j in range(11)],'人像 · 唇',5,.0012,_Z)
        if self.i in (1,2,5,8,10):
            unit='人像 · 眼镜'
            for s in (-1,1):
                path=[]
                for a,b in circle(16)+circle(16)[:1]:
                    x=.033+.027*_pow(a,.758 if self.i%2==0 else .986)
                    path.append((s*x,.102-.186*(x-.033),.118+.019*_pow(b,.723 if self.i%2==0 else 1)))
                self.tube(k,path,.0019 if self.i%2==0 else .0013,unit,6,ref=_Y)
                self.tube(k,[(s*.06,.097,.121),(s*.068,.092,.124),
                          (s*.079,.021,.124),(s*.078,-.011,.119)],.0018,unit)
            self.tube(k,[(-.006,.107,.121),(0,.109,.124),(.006,.107,.121)],.0018,unit,ref=_Z)
        self.haircut(width)

    def haircut(self,width):
        i=self.i;k='head'
        cap=i in (4,9)
        bob=i in (3,7,11)
        pony=i in (1,5,9)
        short=not (bob or pony)
        fade=i in (2,6,10)
        m=self.hair
        n=28
        rows=[]
        for j in range(-1,9):
            row=[]
            for l,(a,b) in enumerate(circle(n)):
                front=max(0,b)
                z=.102-.041*max(0,-b)+.072*front**.637
                if b>0:z+=.009*sin(4*l+i)
                if bob:z-=.037*(1-front)
                if short and not fade:z-=.012*front
                if fade:z+=.006
                z=clamp(z,.042,.201)
                angle=asin((z-.142)/.12)
                v=mix(angle,pi*.485,max(0,j)/8)
                f=cos(v)*(1+.027*sin(1.77*l+.636*j))*(.845 if j<0 else 1.)
                if cap:f*=1-.105*clamp((v+.074)/.187)
                row.append((a*width*(.089 if not fade else .084)*f,
                            -.008+b*(.115 if not fade else .11)*f,
                            .142+(.105 if cap or fade else .111)*sin(v)))
            rows.append((k,row))
        self.loft(rows,m)
        if short and not cap:
            cut=.029 if fade else 0.
            comb={0:-.018,2:.018,6:.007,8:.023,10:-.027}[i]
            for j in range(9):
                s=(j-4)/4
                x=.061*s
                dx=.008*cos(j*.453+i)+comb*(1-.47*s*s)
                twist=.008*sin(j*1.73+i)-.007*sin(i)
                pts=[(x*.617-dx*.85,.014,.23+.009*(1-s*s)),
                     (x*.721-dx*.81,.038,.226+.018*(1-s*s)),
                     (x*.855-dx*.61,.065,.213+.019*(1-s*s)),
                     (x,.088-.036*s*s,.189+.014*(1-s*s)+cut*.37),
                     (x+dx,.097-.046*s*s,.161+twist+cut*.62),
                     (x+dx*1.27,.093-.046*s*s,.143+twist+cut*.75)]
                self.tube(k,pts,[.006,.015,.02,.02,.011,.002],m,8,[.003,.01,.012,.015,.01,.002])
            for s in (1,-1):
                self.tube(k,[(s*.054,.022,.215),(s*.068,.04,.176),
                          (s*.072,.031,.139),(s*.072,.025,.097+cut*.65)],
                          [.012,.019,.012,.003],m,9,ref=_Y)
        if bob or (pony and not cap):
            for s in (-1,1):
                # Swept side part. Outer strands cover the upper ears.
                pts=[(-.018,.043,.237),(s*.029,.074,.217),(s*.061,.069,.185),
                     (s*.074,.049,.143),(s*.076,.026,.099),(s*.075,.026,.081)]
                self.tube(k,pts,[.012,.019,.022,.014,.007,.002],m,8,ref=_Y)
                if not bob:continue
                length=(-.007 if i==3 else .044 if i==11 else .087)
                for j in range(6):
                    a=1.051+j*.414
                    x=s*sin(a);y=cos(a)
                    path=[(x*.067,y*.075-.009,.211),(x*.082,y*.097-.006,.17),
                          (x*.087,y*.111-.006,.103),(x*.092,y*.104-.016+.009*cos(j*1.47),.054),
                          (x*(.096+.007*sin(j+i*.91)),y*.099-.023,.014-length*.72),
                          (x*(.095+.006*sin(j*1.1)),y*.093-.02,.001-length+.006*sin(j*1.91))]
                    self.tube(k,path,[.011,.027,.028,.023,.018,.002],m,9)
        if i in (3,7):
            # Face-framing strands for the two short cuts.
            for j in range(7):
                x=(j-3)*.014
                dx=(-.015 if i==3 else .02)*(.451+abs(x)*6.)
                self.tube(k,[(x*.61,.057,.226),(x,.077,.195),
                             (x+dx,.092-.017*(j-3)**2/9,.173),
                             (x+dx*1.5,.094-.017*(j-3)**2/9,.145+.003*sin(j*1.31)+(i==7)*.013)],
                           [.01,.016,.013,.001],m,7,[.008,.012,.008,.002])
        if pony:
            if i==5:
                self.bead(k,(0,-.084,.205),.059,.058,.056,m,14,7)
                self.bead(k,(.015,-.104,.221),.046,.047,.041,m,11,6)
            else:
                z=.133 if cap else .162
                self.bead(k,(0,-.117,z),.036,.028,.032,self.trim,10,5)
                for j in range(5):
                    x=.013*(j-2)
                    self.tube('fall',[(x*.6,-.117,z),(x,-.144,z+.013),
                             (x*1.224,-.17,z-.016),(x*1.37,-.179,z-.081),
                             (x*1.15,-.188,z-.171),(x,-.214,z-.21+.012*cos(j))],
                             [.013,.019,.021,.021,.016,.004],m,8)
        if cap:
            color=_dark if self.i==4 else _light
            self.shape(k,[(0,-.004,.145,.096,.115),(0,-.007,.162,.097,.118),
                          (0,-.012,.205,.092,.108),(0,-.012,.235,.067,.079),
                          (0,-.014,.253,.026,.034)],color,20)
            self.bead(k,(0,-.009,.254),.011,.011,.006,color,9,3)
            self.bead(k,(0,.102,.151),.103,.071,.007,color,16,4,_rx(-.084))

def _bake(me,suit,period,phase,n=32):
    """Pad both ends with adjacent poses for a C1 periodic Catmull-Rom seam."""
    ob=DB.objects.new('临时 · 行走采样',me)
    try:
        key=ob.shape_key_add(name='循环前沿',from_mix=False)
        keys=me.shape_keys;keys.use_relative=False
        keys.name=('站姿 · ' if suit.idle else '步态 · ')+me.name
        for j in range(-1,n+2):
            label=('右脚着地' if j in (0,n) else '左脚着地' if 2*j==n else
                   '循环后沿' if j>n else '步态 %02d'%j)
            if suit.idle:label='站姿 %02d'%j if j<=n else '循环后沿'
            if j!=-1:key=ob.shape_key_add(name=label,from_mix=False)
            key.interpolation='KEY_CATMULL_ROM'
            key.data.foreach_set('co',suit.at(j/n).ravel())
        first=1-phase*period
        for frame,timing in [(first,keys.key_blocks[1].frame),(first+period,keys.key_blocks[n+1].frame)]:
            keys.eval_time=timing
            keys.keyframe_insert('eval_time',frame=frame)
        act=keys.animation_data.action
        act.name=('驻留动作 · ' if suit.idle else '双步循环 · ')+me.name
        fc=act.fcurves[0]
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        fc.modifiers.new('CYCLES')
        fc.update()
    finally:
        DB.objects.remove(ob)

def prototype(index,pose='walk',period=26,phase=0,*,idle=False):
    """Return a cached Mesh for core.put. Phase is measured in cycles on frame 1.

    Choose an index 0..11 and one of walk, stand, chat, read, phone, sit.
    Period is in frames. Location and heading belong to the caller. Use
    recolor(instance, variant) with variant 0..7 for instance-only changes.
    For upright resting poses, idle=True bakes a quiet cycle of period frames.
    """
    init()
    i=index%12
    if pose not in _titles:raise ValueError(pose)
    moving=pose=='walk'
    if idle and pose in ('walk','sit'):raise ValueError(pose)
    if not (moving or idle):period=phase=0
    elif period<=0:raise ValueError(period)
    phase=phase%1
    token=(i,pose,period,phase)
    if token in _cache:return _cache[token]
    suit=_Suit(i,pose)
    suit.idle=idle
    suit.trousers()
    suit.torso()
    suit.carry()
    suit.props()
    suit.head()
    suit.prepare()
    C.verts[:]=suit.at(-1/32 if moving else 0)
    me=flush('秋日 · %02d · '%(i+1)+_titles[pose],True)
    if moving:
        _bake(me,suit,period,phase)
        me['双步距离 (m)']=stride(i)
        me['双步帧数']=period
        me['起始相位']=phase
    elif idle:
        _bake(me,suit,period,phase,n=36 if pose=='chat' else 24)
        me['站姿帧数']=period
        me['起始相位']=phase
    _cache[token]=me
    return me
