"""Native camera F-curves for the 24 fps cut. No playback scripts.

Time is local to each cut, from 0 to length-1 inclusive. A rig follows
two independent splines. The long south circuit adds a small bank about the optical axis.
Use derivative-matched cubic Beziers in Blender instead of evaluating
a constraint, or baking noisy Euler coordinates every frame.
"""
import math
import numpy as np
import bpy
from core import DB,scene,collection,obj,log
import lighting,lens
from itinerary import takes
import finishing

def pose(take,relative_frame):
    p,q=take.at(float(relative_frame)/(take.length-1))
    x,y,z=[b-a for a,b in zip(p,q)]
    az=math.atan2(-x,y)
    tilt=math.atan2(z,math.hypot(x,y))+math.pi*.5
    # azimuth around world Z, then local X. Camera looks down local -Z.
    a,b=math.cos(az*.5),math.sin(az*.5)
    c,d=math.cos(tilt*.5),math.sin(tilt*.5)
    if take.code=='gates':
        import southflight
        h=southflight.roll(float(relative_frame))*.5
        r,s=math.cos(h),math.sin(h)
        return np.array((*p,a*c*r-b*c*s,a*d*r+b*d*s,b*d*r-a*d*s,b*c*r+a*c*s))
    return np.array((*p,a*c,a*d,b*d,b*c))

def align(v,last):
    if last is not None and np.dot(v[3:],last[3:])<0:
        v[3:]*=-1
    return v

def checkpoints(take,spacing=10):
    if take.code in ('dew','branch','wind','sky','gates'):
        return list(range(-1,take.length+1))
    tuned=take.code in finishing.SPEED
    if tuned: spacing=min(1.08,spacing)
    n=math.ceil((take.length-1)/spacing)
    times=[0.,*np.linspace(.5,take.length-1.5,n+1),float(take.length-1)]
    # Include each knot of either spline. Paths with nonzero ease are
    # slightly slower at the ends, so invert the timestamp numerically.
    for knots in (take.A,take.B):
        for j in range(1,len(knots)-1):
            if isinstance(knots[0],(float,int)):break
            t=u=j/(len(knots)-1)
            if tuned:t=finishing.inverse(take.code,u,take.ease)
            else:
                for k in range(12):
                    t=u+take.ease*math.sin(math.tau*t)/math.tau
            f=(take.length-1)*t
            i=min(range(len(times)),key=lambda i:abs(times[i]-f))
            if abs(times[i]-f)<(.363 if tuned else 2.5):times[i]=f
            else:times.append(f)
            if take.code=='fourth' and min(abs(p-u*(take.length-1)) for p in times)>.223:
                times.append(u*(take.length-1))
    return [-1.,*sorted(times),float(take.length)]

def key_camera(camera,take):
    close=take.code in lens.TABLE or take.code in (
        'pedal','poplar','evening','reach','cliff','summit','shot','arc','swish','library','fossil','derrick','water')
    frames=checkpoints(take,1.25 if close or take.code in ('fourth','first','bamboo','axis','lab','room','ocular','stage','court') else 3.5)
    keys=[];der=[];delta=.004
    for t in frames:
        q=align(pose(take,t),keys[-1] if keys else None)
        keys.append(q)
        a=align(pose(take,t-delta),q);b=align(pose(take,t+delta),q)
        der.append((b-a)*(.5/delta))
    camera.rotation_mode='QUATERNION'
    camera.location=keys[1][:3]
    camera.rotation_quaternion=keys[1][3:]
    ad=camera.animation_data_create()
    act=DB.actions.new(camera.name)
    ad.action=act
    fields=[('location',i) for i in range(3)]+[('rotation_quaternion',i)for i in range(4)]
    for axis,(field,index) in enumerate(fields):
        fc=act.fcurves.new(data_path=field,index=index,action_group='机位' if axis<3 else '朝向')
        pts=fc.keyframe_points
        pts.add(len(frames))
        for k,(p,t,q,m) in enumerate(zip(pts,frames,keys,der)):
            left=(t-frames[k-1])/3 if k else 1/3
            right=(frames[k+1]-t)/3 if k<len(frames)-1 else 1/3
            frame=t+take.start
            v=float(q[axis]);slope=float(m[axis])
            p.co=(frame,v)
            p.interpolation='BEZIER'
            p.handle_left_type='FREE';p.handle_right_type='FREE'
            p.handle_left=(frame-left,v-left*slope)
            p.handle_right=(frame+right,v+right*slope)
        fc.update()
    if not ad.action_slot and act.slots:ad.action_slot=act.slots[0]

def curves(block):
    # Blender 4.5 can store both Scene and NodeTree slots in one action.
    # action.fcurves alone would expose only the first of those slots.
    ad=block.animation_data
    if not ad or not ad.action:return
    for layer in ad.action.layers:
        for strip in layer.strips:
            if strip.type!='KEYFRAME':continue
            for bag in strip.channelbags:
                if bag.slot==ad.action_slot:yield from bag.fcurves

def freeze_between_cuts(blocks):
    # Only the lighting rig uses CONSTANT interpolation. Actor movement,
    # camera moves and printed title opacity keep their own interpolation.
    total=0
    for block in blocks:
        for f in curves(block):
            for k in f.keyframe_points:k.interpolation='CONSTANT'
            f.update();total+=1
    return total

def cameras(rig):
    scene.name='01 · 去往山河的路 · 学院路校区'
    scene.frame_start=1;scene.frame_end=takes[-1].end
    scene.render.fps=24;scene.render.fps_base=1
    scene.frame_step=1
    scene.sync_mode='FRAME_DROP'
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='METERS'
    assert not scene.timeline_markers
    cameras=[]
    for i,take in enumerate(takes):
        sections={'dew':'序 · 银杏叶脉','threshold':'一 · 学院路','fourth':'二 · 石头里的光',
                  'shot':'三 · 课间','library':'四 · 从书中到路上','ginkgo':'五 · 住在北地',
                  'summer':'六 · 老友','willow':'七 · 西边的光','reach':'八 · 向上',
                  'reading':'九 · 归途','letter':'跋 · 还是这条路'}
        if take.code in sections:chapter=sections[take.code]
        collection('13 · 光影与镜头/时间轴/'+chapter)
        label=f'{i+1:02d} · {take.title}'
        # UTF-8 names of the timeline camera, A preset, and marker must fit in Blender 4.5.
        if len(("A"+label).encode("utf8"))>63: raise ValueError("Shorten shot title "+label)
        c=DB.cameras.new(label)
        c.lens=take.lens;c.sensor_width=36;c.sensor_fit='HORIZONTAL'
        c.dof.use_dof=False
        c.clip_start=.067;c.clip_end=65000
        c.display_size=.475 if take.A[0][2]<6 else 1.612
        c.passepartout_alpha=.923
        lens.configure(c,take)
        camera=obj(label,c)
        camera['分镜']=take.code
        camera['运镜']=take.move
        camera['入点']=take.start;camera['出点']=take.end
        camera['镜头内位移 m']=round(take.travel(),3)
        key_camera(camera,take)
        marker=scene.timeline_markers.new(label,frame=take.start)
        marker.camera=camera
        cameras.append(camera)
        if rig and take.code not in ('branch','wind','sky'):
            lighting.time_of_day(rig,take.sun,take.start-.5,reflect=take.fill,code='sky' if take.code=='dew' else take.code)
    if rig:
        if any(t.code=="letter" for t in takes):
            import fieldnotes
            fieldnotes.light_cues(takes)
        shade=[m.node_tree for m in DB.materials if m.use_nodes]
        blocks=[scene,*DB.lights,scene.node_tree,scene.world,DB.objects['晨光 · 东南'],
                DB.objects['夕光 · 西南'],DB.objects['云影 · 光隙'],DB.objects['晨霭 · 雨后'],scene.world.node_tree,*shade]
        dusk=takes[-1]
        if dusk.code=='whole':
            # Background colour and lights change continuously during the
            # last move. Exact keys either side of the shutter, no drivers.
            for j in range(1,17):
                t=j/16
                f=dusk.start-.5+t*dusk.length
                q=t*t*(3.-2*t)
                lighting.time_of_day(rig,dusk.sun+(.931-dusk.sun)*(.42*q+.58*t),
                                     f,reflect=dusk.fill,code=dusk.code)
        import sunbreak
        sunbreak.apply(scene)
        count=freeze_between_cuts(blocks)
        sunbreak.distance_air(scene,curves)
        import stadiumlight,dawn
        for shot in takes:
            if shot.code in dawn.intervals.WIND:dawn.drift(shot,curves)
            if shot.code=='fields':stadiumlight.raise_lights(shot,curves)
            if shot.code=='letter':fieldnotes.warm_up(shot,curves)
        if dusk.code=='whole':
            changing=0
            for owner in blocks:
                for fc in curves(owner):
                    pts=[p for p in fc.keyframe_points if p.co.x>=dusk.start-.51]
                    if len(pts)<2:continue
                    # Constant channels stay inexpensive in full-frame renders.
                    if max(p.co.y for p in pts)-min(p.co.y for p in pts)<.0000001:continue
                    for key in pts[:-1]:key.interpolation='LINEAR'
                    fc.update();changing+=1
            log('日落渐变',changing)
        log('光照曲线',count)
    scene.camera=cameras[0]
    scene.frame_set(1)
    log('时间轴',len(cameras),'段',scene.frame_end,'帧')
    return cameras

def ripples():
    """Subtle change in the position-space noise, continuous through each cut."""
    shade=DB.materials['淼园 · 浅水'].node_tree
    n=shade.nodes['水纹']
    w=n.inputs['W']
    for t in takes:
        if t.code in ('water','willow'):
            for frame in [t.start-.5,t.end+.5]:
                w.default_value=(frame-1)*.026/24
                w.keyframe_insert('default_value',frame=frame)
    from backwater import CUE,DROP
    age=shade.nodes['落水'].outputs[0]
    for frame in [CUE.start-.5,CUE.end+.5]:
        age.default_value=(frame-CUE.start-DROP)/24
        age.keyframe_insert('default_value',frame=frame)
    for c in curves(shade):
        for pt in c.keyframe_points:
            if any(pt.co.x==q.start-.5 and q.code in ('water','willow') for q in takes):
                pt.interpolation='LINEAR'
            else:pt.interpolation='CONSTANT'
        c.update()

def captions():
    """Insert two animated, packed overlays in the motion picture scene only."""
    from core import DATA
    tree=scene.node_tree
    link=tree.links.new
    target=next(n for n in tree.nodes if n.type=='COMPOSITE')
    feed=target.inputs[0].links[0].from_socket
    def node(k,x,y):
        n=tree.nodes.new('CompositorNode'+k)
        n.location=x,y
        return n
    front=next(t for t in takes if t.code=='sky')
    head=front.start
    for j,(name,title,gain,stops) in enumerate([
        ('title','片名 · 去往山河的路',1.241,[(head+7,0),(head+37,1),(front.end-52,1),(front.end-23,0)]),
        ('credits','片尾 · 地图、体量与高程',.87,[(takes[-1].start+72,0),(takes[-1].start+98,1)])]):
        im=DB.images.load(str(DATA/(name+'.png')),check_existing=True)
        im.pack()
        start=949+j*995
        a=node('Image',start,-89)
        a.image=im
        a.label=title
        fit=node('Scale',start+235,-71)
        fit.space='RENDER_SIZE'
        fit.frame_method='FIT'
        link(a.outputs[0],fit.inputs[0])
        ev=node('Exposure',start+434,-19)
        ev.inputs[1].default_value=gain
        link(fit.outputs[0],ev.inputs[0])
        # The 4.5 Alpha Over legacy storage is avoided. Convert the
        # filtered overlay to straight RGB before applying its alpha.
        straight=node('PremulKey',start+617,27)
        straight.mapping='PREMUL_TO_STRAIGHT'
        link(ev.outputs[0],straight.inputs[0])
        blend=node('MixRGB',start+787,326)
        blend.use_alpha=True
        blend['字幕']=True
        blend.name=title
        blend.label=title
        link(feed,blend.inputs[1])
        link(straight.outputs[0],blend.inputs[2])
        opacity=blend.inputs[0]
        for frame,alpha in stops:
            opacity.default_value=alpha
            opacity.keyframe_insert('default_value',frame=frame)
        feed=blend.outputs[0]
        for c in curves(tree):
            if c.data_path==opacity.path_from_id('default_value'):
                for p in c.keyframe_points:
                    p.interpolation='BEZIER'
                    p.handle_left_type='AUTO_CLAMPED'
                    p.handle_right_type='AUTO_CLAMPED'
                c.update()
    target.location=(3035,311)
    link(feed,target.inputs[0])
