"""A class, not a museum display. Poses, clothes and choreography are original.
All characters are fictional adult students. Local +Y points to the objective.
The gesture in the insert is evaluated on the same timeline as the eyepiece.
"""
from core import *
import core as C
import labcam as loc
import people as P
from people import _rx,_ry,_rz,_frame,_X,_Y,_Z,_axis
from ascent import _leg,_arm,_curve
from materials import mat
import upstairs as U
import polarizer
import groom

# Laboratory stool and hand height, relative to worktop level.
LEFT=V((-.151,-.106,.148))
RIGHT=V((.182,-.203,.093))
class Observer(U.Student):
    """The same ochre jacket as in the forecourt, without outdoor luggage."""
    def torso(self):
        super().torso()
        groom.stitches(self)
    def haircut(self,width):
        self.caps=[]
        super().haircut(width)
        surfaces=self.caps;del self.caps
        groom.striae(self,surfaces)
        groom.temples(self,width)
    def loft(self,rows,m,caps=True,smooth=True):
        if hasattr(self,'caps') and m==self.hair:self.caps.append(rows)
        super().loft(rows,m,caps,smooth)
    def carry(self):pass
    def shape(self,k,profiles,m,n=12,q=1):
        if k=='chest' and m==self.skin:
            # The nape and jaw rotate together as the observer leans over.
            self.loft([('chest',P._ring(0,.008,z,w,d,24))for z,w,d in
                    ((.488,.071,.068),(.543,.056,.052),(.574,.05,.051))]+
                    [('head',P._ring(0,y,z,w,d,24))for z,y,w,d in
                    ((.022,-.011,.047,.052),(.054,-.014,.051,.054),(.09,-.016,.052,.052))],m)
        else:super().shape(k,profiles,m,n,q)
    def expression(self):
        for i in self.bind["head"]:self._features.setdefault(i,self.skin)
        super().expression()
        k,idx,v=next(t for t in self.groups if t[0]=='head')
        self.iris=idx[np.array([self._features[int(i)] in ('人像 · 瞳',U._DARK,'秋衣 · 露')
                                 for i in idx])]
    def tube(self,k,path,w,m,n=6,d=None,ref=_X):
        if k=='head' and m=='人像 · 眉':
            groom.lids(self,path)
            if len(path)==9:
                w=[.00035,.00067,.00078,.00095,.00102,.00093,.00082,.00073,.00047]
            elif len(path)==6:
                w=[.00058,.00194,.00209,.00152,.00091,.00022]
        super().tube(k,path,w,m,n,d,ref)
    def at_pose(self,q):
        p=super().at_pose(q)
        # The near glance converges first. At the stop both eyes
        # look straight down the separate parallel ocular tubes.
        if q.get('attention',0)>0:
            signs=np.sign(self.raw[self.iris,0])
            r=np.asarray(q['head'],dtype=float)[:3,:3]
            p[self.iris]+=self.scale*q['attention']*np.column_stack((
                -.00375*signs,.00108+0*signs,.00041+0*signs))@r.T
        # The cushion supports the garment. Compress cloth against the
        # padded seat; blend out over the front rim as the knees bend.
        r=np.hypot(p[:,0],p[:,1]+.562)
        seat=stool_height(self.scale)+.001
        w=np.clip(1.-np.maximum(0.,r-.219)/.066,0.,1.)
        use=(p[:,2]>seat-.101)&(p[:,2]<seat+.02)
        p[use,2]+=w[use]*np.maximum(0.,seat+.004-p[use,2])
        return p
    def notebook(self):self.hand(1)
    def hand(self,s):
        # Fine pose for the thumb and index finger on the rim. The local
        # coordinates here are measured in mm from the spindle. The left
        # thumb is nearest the operator, two fingers cradle the other side.
        k=('hand',s)
        origin=LEFT if s<0 else RIGHT
        def m(p):
            pt=V(p)*.001
            if s>0:pt.z+=.017
            else:pt.x-=.000885+.000504*clamp((-pt.y-.023)/.023)
            return (pt-origin)/self.scale
        def tube(pts,r,n=13,col=None,d=None):
            self.tube(k,list(map(m,pts)),[a*.001/self.scale for a in r],
                      col or self.skin,n,ref=_Z,d=None if d is None else [a*.001/self.scale for a in d])
        def digit(points,r):
            # The stage insert fills the frame. A nail is a region of the
            # distal skin mesh with a low raised bed, a crescent and a pale
            # free edge. Both materials share every boundary vertex.
            thumb=s<0 and r[0]>15
            if thumb:
                data=[(*points[i],r[i]) for i in range(3)]+[
                    (-84.8,-63.7,166.6,11.24),(-80.3,-60.9,166.6,10.77),
                    (-76.9,-58.5,166.48,10.13),(-73.8,-56.4,166.22,9.76),
                    (-70.7,-54.2,166.,9.16),(-68.2,-52.36,165.94,8.47),
                    (-66.49,-51.1,165.94,7.25),(-65.28,-50.22,165.94,5.32),
                    (-64.63,-49.76,165.94,3.31),(-64.32,-49.55,165.94,1.03)]
            else:
                data=[(*pt,rad)for pt,rad in zip(points,r)]
                # Round the last pad without extending the finger into
                # the stage. The last station is a small end cap.
                p=V(points[-1]);axis=(p-V(points[-2])).normalized()
                data[-1]=(*(p-1.03*axis),r[-1]*.92)
                data.extend([(*(p-.27*axis),r[-1]*.54),(*p,r[-1]*.16)])
            keys=[(0.,*data[0])]
            for a,b in zip(data,data[1:]):
                keys.append((keys[-1][0]+(V(b[:3])-V(a[:3])).length,*b))
            length=keys[-1][0]
            # Concentrate the sampling on the nail and distal joint.
            detail=1 if s<0 else 0
            times=np.unique(np.r_[np.linspace(0,length-18.,15 if detail else 10),
                                  np.linspace(length-18.,length,39 if detail else 22)])
            n=64 if thumb else 40 if detail else 26
            offset=.44 if thumb else .074
            def bed(t,a):
                u=(length-t-(9.62 if thumb else 8.6))/(6.47 if thumb else 5.72)
                v=(a-offset)/(.653 if thumb else .72)
                return abs(u)**2.8+abs(v)**2.2
            def sample(t):return _curve(t,keys)
            def point(t):return V(sample(t)[:3])
            def rim(q):
                if s<0:
                    # A soft, flattened contact on the 83 mm radius rim.
                    # The finger turns with the metal. Roll off pressure
                    # gently above and below the knurled edge.
                    d=hypot(q.x,q.y)
                    limit=83.08-.145*min(18,max(0,abs(q.z-167.2)-4.5)**2)
                    lift=limit-d
                    if lift>-.57:
                        lift=lift if lift>=.57 else (lift+.57)**2/2.28
                        q.x*=1+lift/d;q.y*=1+lift/d
                return (q*.001-origin)/self.scale if s<0 else m(q)
            rows=[]
            for t in times:
                p=point(t);rad=sample(t)[3]
                direction=point(t+5.5)-point(t-5.5)
                axis=_axis(direction,_Z)
                ring=[]
                for i in range(n):
                    a=i*tau/n-pi
                    b=bed(t,a)
                    relief=.38*clamp((1.2-b)*1.7)-.18*exp(-((b-1.12)/.203)**2)
                    relief+=.17*exp(-((b-.77)/.29)**2)
                    # Shallow knuckle folds follow the hand in local space.
                    fold=sum(exp(-((t-j+1.54*a*a)/1.05)**2)for j in (keys[1][0],keys[2][0]))
                    relief-=.388*fold*exp(-(a/1.05)**2)
                    local=p+axis@V(((rad+relief)*cos(a),rad*.986*sin(a),0))
                    # The 2D offset at the rim belongs to the centreline.
                    if s<0:local.x-=.885+.504*clamp((-local.y-23.)/23.)
                    ring.append(rim(local))
                rows.append((k,ring))
            first=len(C.faces)
            self.loft(rows,self.skin)
            for j,(a0,a1)in enumerate(zip(times,times[1:])):
                t=.5*(a0+a1)
                for i in range(n):
                    a=(i+.5)*tau/n-pi
                    b=bed(t,a)
                    if b<1.:
                        tip=length-t
                        col='实习 · 甲缘' if tip<(4.12 if thumb else 3.71)or tip>14.8+4.7*(a-offset)**2 else '实习 · 甲面'
                        C.slots[first+n*j+i]=C.indices.setdefault(col,len(C.indices))
        if s<0:
            tube([(-163,-119,141),(-151,-106,148),(-142,-93,155),(-128,-69,165),(-120,-46,174),(-115,-31,176)],
                 [19,21,22,22,18,14],20,d=[25,27,32,37,37,34])
            digit([(-129,-84,158),(-108,-75,162),(-89,-66,166),(-74,-57,166),(-69,-51,166),(-69,-50,166)],
                  [17,14,11.8,10,9,6])
            digit([(-107,-69,164),(-91,-34,181),(-86,-13,184),(-88,2,178),(-88,9,172),(-87,12,169)],
                  [11,10,9.2,8.5,7.1,5.3])
            digit([(-113,-59,171),(-106,-13,187),(-102,7,184),(-95,21,178),(-87,27,171),(-84,28,167)],
                  [11.1,10.15,9.3,8.4,7.3,5.2])
            digit([(-125,-52,176),(-127,-10,184),(-122,10,179),(-113,22,166),(-106,29,157),(-104,31,153)],
                  [10.5,9.7,8.9,7.7,7.1,5.4])
            digit([(-137,-52,169),(-146,-16,171),(-145,0,162),(-139,7,149),(-134,13,143),(-132,15,141)],
                  [9.2,8.5,7.9,7.,6.2,4.1])
        else:
            tube([(188,-214,69),(182,-203,76),(179,-186,78),(170,-163,79),(162,-137,75),(158,-127,72)],
                 [21,21,21,21,18,14],18,d=[23,26,33,38,37,33])
            for i in range(4):
                x=129+18*i;y=-135+4*i;gap=8*i
                digit([(x,y,74),(x-10,y+18,73),(x-13,y+41-gap,69),(x-12,y+54-gap,54),
                       (x-10,y+61-gap,40),(x-8,y+62-gap,36)],[11,10,9.,8.3,7.3,5])
            digit([(150,-181,68),(132,-163,56),(113,-156,44),(102,-148,37),(92,-144,31),(91,-142,27)],
                  [16,14,11,9.7,9.,5.5])

def social_materials():
    if '实习 · 甲面' in mats:return
    mat('实习 · 甲面','d19d85',.403,spec=.366,coat=.109)
    mat('实习 · 甲缘','dfc4ad',.341,spec=.403)
    mat('实习 · 指节','b98172',.551)

def stool_height(h):
    return .551-(h-.958)*.773

def blink(f,middle):
    s=clamp(abs(f-middle)/3.74)
    return 1.-s*s*(3.-2.*s)

def lead(f,suit):
    from itinerary import takes
    mt=next(t for t in takes if t.code=='ocular')
    t=(f-mt.start)*1.496
    # From a quick glance at a neighbour, settle at the eyepieces.
    # At the end the pupils are just behind the exit pupil of the optics.
    yaw,nod,bend,roll,smile,slide=_curve(t,[
        (-111,-.674,-.14,.088,-.038,.474,0),(-78,-.609,-.086,.103,-.056,.692,.008),
        (-59,-.569,-.243,.121,-.036,.613,.004),(-46,-.46,-.197,.149,-.014,.527,.006),
        (-21,-.113,-.48,.205,.011,.281,.013),(0,-.058,-.438,.197,.01,.16,.011),
        (19,.016,-.369,.249,-.006,.149,.014),(37,.005,-.462,.299,.003,.136,.017),
        (52,0,-.519,.357,0,.121,.019),(62,0,-.523,.35,0,.1,.018),
        (113,0,-.526,.349,0,.137,.018),(155,0,-.523,.348,0,.174,.019)])
    h=suit.scale
    q={}
    r=_rz(yaw*.147)@_rx(-bend)@_ry(roll)
    neck=_rz(yaw)@_rx(nod)@_ry(.43*roll)
    z=stool_height(h)+.082*h
    root=V((-.002+roll*.141,-.581+slide,z))
    q['hip']=_frame(root,_rz(yaw*.026))
    q['chest']=_frame(root,r)
    # A slight extension of the neck aligns the glasses with the two
    # eyepieces. The axis in polarizer.head runs 30 degrees above horizontal.
    # Increase the eye relief a little on the first approach.
    def sm(t):
        t=clamp(t)
        return t*t*(3.-2.*t)
    align=sm((t+6.)/55.)
    rest=sm((t-51.)/12.)
    offset=V((.002,.01141+.00359*rest,.01567-.00066*rest))*align
    q['head']=_frame(root+r@V((0,.021*h,.588*h))+offset,neck)
    q['attention']=sm((t+31.)/26.)*(1.-sm((t-28.)/20.))*(1.-blink(t,11))
    U._bags(q,.051*sin(f*.08),.098*cos(f*.103),nod)
    q['blink']=max(blink(t,k)for k in (-72,-27,11))
    q['smile']=smile
    return q

def limbs(suit,q,f):
    h=suit.scale
    for s in (-1,1):
        foot=_frame((s*.136,-.192+.053*s,.001),_rz(-s*.121))
        q['foot',s]=q['toe',s]=foot
        _leg(q,s,q['hip']@(_X*(s*P._HIP*h)),foot@(_Z*(P._ANKLE*h)),V((s*.108,1,.113)),h)
        shoulder=q['chest']@V((s*.191*suit.width*h,-.005*h,P._SHOULDER*h))
        if s<0:
            from itinerary import takes
            t=f-next(t.start for t in takes if t.code=='stage')
            r=_rz(polarizer.turn(min(f,f-t+29))-.023)
            w=r@LEFT+V((0,0,.776))
            # Withdraw and regrip between exercises.
            a,b,c=_curve(t,[(-191,-.053,-.099,-.071),(-134,-.057,-.079,-.059),
                     (-86,-.018,-.053,-.032),(-48,-.011,-.025,.001),
                     (-25,-.003,-.008,.003),(-9,0.,0.,0.)])
            w+=V((a,b,c))
        else:
            r=_rz(.047*sin(f*.048))
            w=RIGHT+V((.004*sin(f*.1),.008*cos(f*.096),.776+.0047*sin(f*.138)))
        q['hand',s]=_frame(w,r)
        _arm(q,s,shoulder,w,V((s*1.23,-.55,-.63)),h)
    return q

def actor(name,suit,x,y,times,calculate):
    for i,f in enumerate(times):
        data=calculate(f)
        if not i:
            C.verts[:]=data
            ob=flush(name,origin=(0,0,0))
            ob.location=(x,y,.001)
            ob.rotation_euler.z=pi/2
        key=ob.shape_key_add(name='实习 · %04d'%f,from_mix=False)
        key.interpolation='KEY_CATMULL_ROM'
        if i:
            key.data.foreach_set('co',data.ravel())
        else:
            keys=ob.data.shape_keys;keys.use_relative=False;keys.name=name
    for f,k in ((times[0],0),(times[-1],len(times)-1)):
        keys.eval_time=keys.key_blocks[k].frame;keys.keyframe_insert('eval_time',frame=f)
    act=keys.animation_data.action;act.name=name
    for k in act.fcurves[0].keyframe_points:k.interpolation='LINEAR'
    return ob

def build():
    from itinerary import takes
    t={k.code:k for k in takes}
    seed('晶体光学 · 专注')
    social_materials()
    collection('02 · 教学与科研/科研楼/九层 · 偏光显微镜实验室/实习学生')
    with place('九层 · 课上',*loc.world(0,0,0)[:2],loc.R,loc.Z):
        i,j=loc.favourite
        observer=Observer()
        times=list(range(t['room'].start-2,t['stage'].end+5,2))
        ob=actor('第17号薄片 · 观察',observer,loc.rows[i],loc.seats[j],times,
              lambda f:observer.at_pose(limbs(observer,lead(f,observer),f)))
        finish_face(ob,observer)
        fellow_students(t)

def finish_face(ob,suit):
    from materials import new
    # Vertex colour follows the shape keys, the microstructure uses the
    # same anatomical coordinates at all times. Neither slides in world space.
    skin=mat('实习 · 暖肤','d59e7b',.506,spec=.284)
    t=skin.node_tree;b=t.nodes['Principled BSDF'].inputs
    b['Subsurface Weight'].default_value=.063
    b['Subsurface Radius'].default_value=(1.,.46,.326)
    b['Subsurface Scale'].default_value=.00173
    m=ob.data
    m.materials[m.materials.find(suit.skin)]=skin
    a=m.color_attributes.new('暖色','FLOAT_COLOR','POINT')
    albedo=np.tile(rgb('dda984'),(len(m.vertices),1)).astype('float32')
    rest=np.empty((len(m.vertices),3),'float32')
    for k,idx,v in suit.groups:
        rest[idx]=v
        if k=='head':
            x,y,z=v.T;d=abs(x)
            cheek=np.exp(-((d-.043)/.024)**2-((z-.091)/.017)**2)
            lid=np.exp(-((d-.031)/.022)**2-((z-.119)/.013)**2)
            nose=np.exp(-(x/.015)**2-((z-.081)/.013)**2)
            mouth=np.exp(-(x/.021)**2-((z-.055)/.006)**2)
            dye=(np.clip(.383*cheek+.39*lid+.26*nose+.508*mouth,0,1)*np.clip((y-.041)/.041,0,1))[:,None]
            albedo[idx]=albedo[idx]*(1-dye)+np.array(rgb('d77868'))*dye
        elif k in (('hand',1),('hand',-1)):
            albedo[idx]=rgb('d39775')
    a.data.foreach_set('color',albedo.ravel())
    pose=m.attributes.new('原形','FLOAT_VECTOR','POINT')
    pose.data.foreach_set('vector',rest.ravel())
    col=new(t,'VertexColor',-459,369);col.layer_name='暖色'
    # A subtle warm variation across the bridge and cheek. Both scales
    # use the rest mesh so motion blur cannot drag surface colour.
    xyz=new(t,'Attribute',-861,17);xyz.attribute_name='原形'
    low=new(t,'TexNoise',-668,623)
    low.inputs['Scale'].default_value=174.
    low.inputs['Roughness'].default_value=.613
    low.inputs['Detail'].default_value=2.58
    t.links.new(xyz.outputs['Vector'],low.inputs[0])
    tint=new(t,'ValToRGB',-410,641)
    for a,z,c in zip(tint.color_ramp.elements,(.264,.742),
                     ((.89,.79,.767,1.),(1.12,1.138,1.174,1.))):
        a.position=z;a.color=c
    t.links.new(low.outputs[0],tint.inputs[0])
    mod=new(t,'MixRGB',-81,471);mod.blend_type='MULTIPLY'
    mod.inputs[0].default_value=.31
    t.links.new(col.outputs[0],mod.inputs[1])
    t.links.new(tint.outputs[0],mod.inputs[2])
    t.links.new(mod.outputs[0],b['Base Color'])
    n=new(t,'TexNoise',-637,-15);n.inputs['Scale'].default_value=718.
    n.inputs['Detail'].default_value=2.2;n.inputs['Roughness'].default_value=.588
    t.links.new(xyz.outputs['Vector'],n.inputs[0])
    h=new(t,'Bump',-145,-137)
    h.inputs['Strength'].default_value=.202;h.inputs['Distance'].default_value=.00037
    t.links.new(n.outputs[0],h.inputs['Height']);t.links.new(h.outputs[0],b['Normal'])
    sub=ob.modifiers.new('柔和轮廓','SUBSURF')
    sub.levels=1;sub.render_levels=1
    # Reflected light from the neighbouring white bench.
    bulb=DB.lights.new('岩教 · 邻座反光','AREA')
    bulb.energy=3.41;bulb.size=.547;bulb.shape='DISK'
    bulb.color=(1,.859,.739)
    bulb.use_custom_distance=True;bulb.cutoff_distance=1.18
    obj0=obj(bulb.name,bulb);obj0.parent=C.parent
    x,y=ob.location[:2]
    obj0.location=(x-.315,y+.562,1.513)
    obj0.rotation_euler=(V((x+.344,y,1.172))-obj0.location).to_track_quat('-Z','Y').to_euler()
    # Sunlight from the windows behind the benches, caught on the
    # hair, shoulder seam and the rolled edge of the clear lenses.
    edge=DB.lights.new('岩教 · 窗沿反光','AREA')
    edge.energy=8.73;edge.size=.229;edge.shape='RECTANGLE';edge.size_y=.747
    edge.color=(1.,.768,.516)
    edge.use_custom_distance=True;edge.cutoff_distance=1.45
    obj1=obj(edge.name,edge);obj1.parent=C.parent
    obj1.location=(x+.776,y-.514,1.744)
    obj1.rotation_euler=(V((x+.37,y,1.227))-obj1.location).to_track_quat('-Z','Y').to_euler()

class Classmate(P._Suit):
    """A lighter performer for group shots. Preserve the suit's proportions."""
    def __init__(self,index,role):
        super().__init__(index,'study')
        self.sit=True
        self.trousers();self.torso();self.head()
        self.hand(-1);self.hand(1)
        if role in ('write','trace'):
            k='pencil'
            self.tube(k,[(0,0,0),(0,0,.004),(0,0,.017),(0,0,.151),(0,0,.166)],
                [.00047,.00086,.004,.004,.004],['岩教·黑漆','岩教·信封','岩教·硫黄','岩教·冷银'],8)
        self.prepare()

    def observe(self,time,task):
        # Each row is doing its own work. Glances are offset by a response
        # time in the three conversations. Other students observe and log.
        h=self.scale
        sit=stool_height(h)
        talk=task in ('ask','reply','smile')
        left=task in ('reply','smile')
        phase=.068*time+self.i
        nod=sin(phase)*.027
        rest=sin(.072*time+self.i*1.725)
        if talk:
            face,tilt,lean,show=_curve(time,[
                (-12,.207,-.33,.239,0.),(1,.506,-.25,.153,.06),
                (17,.912,-.123,.122,.785),(34,1.12,-.08,.107,1.),
                (43,1.08,-.205,.12,.97),(51,1.06,-.114,.143,.831),
                (67,.91,-.26,.164,.39),(88,.169,-.373,.184,0.),
                (105,.013,-.481,.283,0.),(135,.019,-.528,.333,0.)])
            if not left:face=-face
        elif task in ('write','trace'):
            face=-.241-.087*rest
            tilt=-.651-.107*sin(.061*time)
            lean=.238+.039*rest;show=0.
        else:
            u=.5+.5*sin((time+7.)*.045+self.i*.8)
            u=clamp(1.72*(u-.173)) if task=='compare' else .937+.041*rest
            face=(.24-.24*u)*cos(self.i*2.13)
            tilt=-.327-.193*u;lean=.123+.209*u
            show=0.
        root=V((.009*rest,-.574,sit+.083*h))
        hip=_rz(face*.078)
        chest=_rz(face*.314)@_rx(-lean)
        neck=_rz(face)@_rx(tilt+nod)
        pose={'hip':_frame(root,hip),'chest':_frame(root,chest),
              'head':_frame(root+chest@V((0,.023*h,.582*h)),neck)}
        tail=V((0,-.115,.143))*h
        w=_rx(-tilt*.68)@_ry(rest*.048)
        pose['fall']=pose['head']@_frame(tail-w@tail,w)
        for side in (-1,1):
            foot=_frame((side*(.126+.013*(self.i%4)),-.171+.049*side*(-1)**self.i,0),_rz(-side*.125))
            pose['toe',side]=pose['foot',side]=foot
            _leg(pose,side,pose['hip']@(_X*(side*P._HIP*h)),foot@(_Z*(P._ANKLE*h)),V((side*.164,1,.13)),h)
            shoulder=pose['chest']@V((side*.188*h*self.width,-.006*h,P._SHOULDER*h))
            wrist=V((side*(.18+.013*rest),-.204+.01*sin(phase+.7),.831+.003*rest))
            orient=_rz(side*.268)@_rx(1.466)
            if show and side==(-1 if left else 1):
                wrist+=V((side*.133,0,.189))*show
                orient=_rz(-side*.629*show)@_rx(1.516+show*(.544+.096*rest))@_rz(.779*show*side)
            elif task in ('write','trace') and side>0:
                tip=V((.245+.038*sin(.102*time)+.006*sin(.617*time),-.107+.015*cos(.128*time)+.005*cos(time*.42),.782))
                v=_rx(.565+.076*sin(time*.208))@_ry(.307)
                pose['pencil']=_frame(tip,v)
                orient=_rz(.281)@_rx(1.266)
                wrist=pose['pencil']@V((0,0,.044))-orient@V((-.025,.025,-.117))*h
            elif not talk and task not in ('write','trace'):
                wrist+=V((-side*.044,.066,.031))*clamp(lean*3.-.19)
                orient=_rz(side*.186)@_rx(1.597)
            _arm(pose,side,shoulder,wrist,V((side*1.502,-.72,-.47)),h)
            pose['hand',side]=_frame(wrist,orient)
        p=np.empty_like(self.raw,dtype=np.float32)
        for key,idx,v in self.groups:
            a=np.asarray(pose[key])
            points=(h*v)@a[:3,:3].T+a[:3,3]
            if key=='chest':
                w=np.clip((.247-v[:,2:3])/.291,0,1)
                points+=((h*v)@np.asarray(hip).T+np.asarray(root)-points)*w*w*(3.-2.*w)
            p[idx]=points
        return p

def fellow_students(times):
    # Empty places are left between clusters and at the back of class.
    layout=['.ttece','cecrea','wcet.a','cehsct','eacrew','.c.wa.']
    groups={'a':'ask','r':'reply','s':'smile','e':'observe','t':'trace','w':'write','c':'compare'}
    stools={ob.get('座位号'):ob for ob in DB.objects if ob.get('座位号') is not None}
    first=times['room'].start
    end=times['stage'].end+7
    for i,row in enumerate(layout):
        for j,k in enumerate(row):
            if k in ('.','h'):continue
            suit=Classmate((5*j+7*i+3)%12,groups[k])
            x=loc.rows[i];y=loc.seats[j]
            stools[6*i+j].scale.z=stool_height(suit.scale)/.476
            # Interactions share time bases and complementary directions.
            role=groups[k]
            if role in ('write','trace'):
                box(x+.139,y+.262,.7778,.236,.171,.0036,'岩教·白纸')
                box(x+.139,y+.262,.7766,.239,.175,.001,'岩教·窗框')
                for r in range(17):
                    box(x+.033+.012*r,y+.262,.77984,.00037,.161,.00014,'岩教·窗沿')
                    if r<6:
                        for c in range(9):
                            box(x+.037+.012*r,y+.197+.012*c,.77991,.0019,.00841,.000142,'岩教·笔画')
                flush('铅笔记 · 矿物素描本')
            if k=='s':delay=-2
            elif k=='r':delay=36+7*i
            elif k=='a':delay=-47+8*i
            else:delay=int(u(-47,43))
            ob=actor('薄片实习 · %02d'%(6*i+j+1),suit,x,y,range(first-6,end+9,13),
                     lambda f:suit.observe(f-first-delay,role))
            ob['活动']={'ask':'请教','reply':'讨论','observe':'读镜','smile':'回应',
                      'trace':'对照','write':'记录','compare':'比较'}[role]
            P.recolor(ob,((3,4,7,6,5,2),(7,2,4,6,0,5),(3,7,2,5,0,3),(6,7,0,0,2,3),(4,0,5,3,6,7),(6,7,2,4,3,0))[i][j],hair=(i+2*j)%3)
