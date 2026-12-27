"""Sidelit dawn with lifting banks of mist and matching wet paving."""
import bpy
from math import radians
from mathutils import Vector as V
from materials import new
from surfaces import noise,ramp

def environment(nt,im):
    wire=nt.links.new
    # Merge behind any clear-air camera-ray bias, before the common grade.
    grade=nt.nodes['云底颜色']
    v=grade.inputs['Color'].links[0].from_socket
    coord=next(n for n in nt.nodes if n.type=='TEX_COORD' and n.location.x<-1100)
    yaw=new(nt,'VectorRotate',-1678,-1128,'雨后 · 风向')
    yaw.rotation_type='Z_AXIS';yaw.name='雨后 · 风向'
    wire(coord.outputs['Generated'],yaw.inputs['Vector'])
    layer=new(nt,'TexEnvironment',-1425,-1114,'破晓 · 雨过')
    layer.name='破晓 · 雨过';layer.width=244;layer.image=im
    wire(yaw.outputs[0],layer.inputs[0])
    mix=new(nt,'MixRGB',-586,345,'破晓 · 初霁')
    mix.name='破晓 · 初霁'
    wire(v,mix.inputs[1]);wire(layer.outputs[0],mix.inputs[2]);wire(mix.outputs[0],grade.inputs['Color'])
    mix.inputs[0].default_value=0.
    return mix.inputs[0],yaw.inputs['Angle']
def fogbank(col):
    # One bounded cell of moisture. Rough lower crest, fades at its upper
    # boundary, feathered in plan to avoid a visible boundary from above.
    name='晨霭 · 雨后'
    m=bpy.data.meshes.new(name)
    v=[(x,y,z)for z in (-4.,127.)for x,y in [(-1380,-874),(948,-874),(948,895),(-1380,895)]]
    m.from_pydata(v,[],[(0,3,2,1),(4,5,6,7),*((i,(i+1)%4,4+(i+1)%4,4+i)for i in range(4))])
    fog=bpy.data.objects.new(name,m);col.objects.link(fog)
    fog.display_type='WIRE';fog.visible_diffuse=False;fog.visible_glossy=False;fog.visible_transmission=False
    ma=bpy.data.materials.new(name);ma.use_nodes=True
    nt=ma.node_tree;nt.nodes.clear();wire=nt.links.new
    p=new(nt,'NewGeometry',-1414,-266,'空间');pos=p.outputs['Position']
    height=new(nt,'SeparateXYZ',-971,321,'离地')
    wire(pos,height.inputs[0])
    # Weakly elongated banks, not camera-aligned. One octave of finer wisps.
    streak=new(nt,'VectorMath',-1117,-320,'水平拖曳')
    streak.operation='MULTIPLY';streak.inputs[1].default_value=(.51,1.,1.19)
    wire(pos,streak.inputs[0])
    n=noise(nt,-814,-369,'水气',streak.outputs[0],.01387,3.61,.58,.326)
    shape=ramp(nt,-553,-331,'雨雾起伏',n,[(.254,.041),(.414,.192),(.548,.427),(.668,.848),(.783,1.)])
    def mul(x,y,a,b,title=''):
        t=new(nt,'Math',x,y,title);t.operation='MULTIPLY'
        wire(a,t.inputs[0])
        if isinstance(b,float):
            t.inputs[1].default_value=b
            if title:t.name=title
        else:wire(b,t.inputs[1])
        return t
    vertical=mul(-705,263,height.outputs['Z'],1./77.,'雾顶倒数')
    decay=ramp(nt,-429,233,'高度衰减',vertical.outputs[0],[(0.,1.),(.113,.89),(.43,.42),(.88,.073),(1.,0.)])
    distance=new(nt,'VectorMath',-614,-732,'边界')
    distance.operation='DISTANCE';wire(pos,distance.inputs[0]);distance.inputs[1].default_value=(27.,-33.,7.3)
    t=mul(-339,-745,distance.outputs['Value'],1./811.)
    edge=ramp(nt,-104,-724,'片区边缘',t.outputs[0],[(0.,1.),(.413,1.),(.621,.89),(.893,.063),(.997,0.)])
    q=mul(-28,225,decay,shape);r=mul(176,-59,q.outputs[0],edge)
    strength=mul(403,-114,r.outputs[0],.0013,'水气浓度')
    light=new(nt,'VolumeScatter',642,-91,'体积散射')
    wire(strength.outputs[0],light.inputs['Density'])
    light.inputs['Color'].default_value=(.98,.962,.938,1.)
    light.inputs['Anisotropy'].default_value=.55
    dest=new(nt,'OutputMaterial',952,40);wire(light.outputs[0],dest.inputs['Volume'])
    m.materials.append(ma)
    return fog,strength.inputs[1],light.inputs['Anisotropy'],vertical.inputs[1]

def reflectors(objects):
    for ob in objects:
        if ob.type=='LIGHT' and ob.name.startswith(('林荫 · 树冠反照','林下 · 漫反射补光')):
            ob.visible_glossy=False;ob.visible_volume_scatter=False

def install(scene,col,data):
    import bluehour,drizzle
    reflectors(scene.objects)
    im=bluehour.pack(data/'showers.npz')
    sky=environment(scene.world.node_tree,im)
    mist=fogbank(col)
    wet=drizzle.pools()
    mist[0]['用途']='镜头内低空雨雾。体积无表面，画面以外逐渐变薄。逐镜关键帧控制高度、浓度、散射和可见性。'
    return sky,mist,wet

# World coordinates keep the lighting of the reverse angle consistent.
# Azimuth, elevation, scatter density (1/km), anisotropy, mist height (m),
# background energy, direct beam, wetness, cloud cover blend.
MORNING={
    'sky':       (124.0,14.3,0.00,.51,63.,.531,10.47,.614,1.),
    'threshold': (116.8,14.6,1.17,.57,38.,.437,10.09,.658,1.),
    'inscribed': (115.8,14.6,1.26,.57,38.,.431,10.14,.677,1.),
    'axis':      (114.9,14.6,1.46,.58,38.,.429,10.16,.767,1.),
    'daybreak':  (114.45,14.3,1.767,.576,36.,.394,11.43,.812,1.),
    'court':     (116.4,15.1,1.11,.583,36.,.482,9.37,.746,1.),
    'square':    (116.4,15.1,1.04,.583,36.,.482,9.25,.734,1.),
    'crest':     (120.6,16.5,0.00,.541,34.,.578,8.48,.682,.92),
    'wings':     (120.6,16.9,.57,.555,34.,.59,8.22,.631,.873),
    'sunroad':   (114.45,14.3,5.28,.667,53.,.353,13.171,.893,1.),
    'brick':     (118.75,17.8,1.57,.557,31.,.567,8.33,.638,.691),
    'rain':      (122.9,19.4,.74,.539,31.,.62,7.74,.925,.593),
    'academy':   (123.6,20.1,0.,.47,31.,.656,7.19,.572,.422),
    'redhall':   (124.6,23.2,.38,.44,28.,.692,7.15,.376,.252)
}
import intervals
MORNING.update(intervals.LIFT)
def apply(kit,params,f):
    sky,mist,wet=kit
    blend,shift=sky
    fog,mass,g,height=mist
    code=params['code']
    if code in MORNING:
        az,alt,rho,phase,top,bg,beam,w,b=MORNING[code]
        params.update(sun_power=beam,gain=bg,rain_angle=(az,alt))
    else:
        b,rho,phase,top,az=0.,0.,.51,40.,124.
        w={'fourth':.256,'first':.174,'facade':.12,'lab':.092}.get(code,0.)
    fog.hide_render=rho<=0.
    if f is not None:fog.keyframe_insert('hide_render',frame=f)
    for socket,val in [(blend,b),(shift,radians(az-124.)),(mass,.001*rho),
                       (g,phase),(height,1./top),*((s,w)for s in wet)]:
        socket.default_value=val
        if f is not None:socket.keyframe_insert('default_value',frame=f)

def drift(shot,curves):
    # A light westerly wind moves the projected break diagonally across
    # the ground. Its shadow is felt more in the foreground than at the ridge.
    ob=bpy.data.objects['云影 · 光隙']
    a=.5 if shot.code=='sky' else shot.start-.5
    b=shot.end+.465
    for fc in curves(ob):
        if fc.data_path!='location' or fc.array_index==2:continue
        mid=fc.evaluate(a)
        v=intervals.WIND[shot.code][fc.array_index]
        k=fc.keyframe_points.insert(a,mid-.5*v,options={'REPLACE'})
        fc.keyframe_points.insert(b,mid+.5*v)
        for key in fc.keyframe_points:
            if key.co.x==a:key.interpolation='LINEAR'
            elif abs(key.co.x-b)<.003:key.interpolation='CONSTANT'
        fc.update()
