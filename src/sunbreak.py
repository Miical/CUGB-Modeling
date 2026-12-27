"""First light over the campus. All the light is in world coordinates.

A dawn variant of the existing cloud map. The broad disc and glow are
optical (camera path only). Actual direct lighting, shadows and mist use
the physical sun at the matching bearing. No image plane in the 3D view.
"""
import bpy
from math import radians,sin,cos
from mathutils import Vector as V
from materials import new
from atmosphere import unit
import sunholes

AZ,EL=112.84,14.21
MIST=.636
FOG_TOP=41.
BEAM=11.36
VEIL=.971
AIR=(.497,.638,.917)
ENERGY=.474
MOTION=(62.,-26.)
CENTRE=(2.,-61.)
TINT=(1.,.596,.252)
EXPOSURE=.107

def environment(s):
    nt=s.world.node_tree
    link=nt.links.new
    n=nt.nodes
    yaw=n['雨后 · 风向']
    bg=next(o for o in n if o.type=='BACKGROUND')
    original=bg.inputs[0].links[0].from_socket
    eye=next(o for o in n if o.type=='LIGHT_PATH')
    p=yaw.inputs['Vector'].links[0].from_socket
    def math(op,a,b,x,y,t):
        ob=new(nt,'Math',x,y,t);ob.operation=op
        for i,q in enumerate((a,b)):
            if hasattr(q,'node'):link(q,ob.inputs[i])
            else:ob.inputs[i].default_value=q
        return ob.outputs[0]
    def tint(a,b,f,x,y,t,kind='MIX'):
        ob=new(nt,'MixRGB',x,y,t);ob.blend_type=kind
        for i,q in enumerate((f,a,b)):
            if hasattr(q,'node'):link(q,ob.inputs[i])
            else:ob.inputs[i].default_value=q
        return ob.outputs[0]
    def fall(d,k,x,y,t):
        return math('POWER',d,k,x,y,t)
    z=new(nt,'SeparateXYZ',-2060,-1655,'朝霞高度')
    link(p,z.inputs[0])
    elev=z.outputs['Z']
    sun=new(nt,'VectorMath',-2010,-2017,'朝日方向')
    sun.operation='DOT_PRODUCT'
    link(p,sun.inputs[0]);sun.inputs[1].default_value=unit(AZ,EL)
    m=math('MAXIMUM',sun.outputs['Value'],0.,-1800,-2018,'前向散射')
    high=new(nt,'VectorRotate',-1760,-1350,'低云斜角')
    high.rotation_type='AXIS_ANGLE'
    a=radians(124.)
    high.inputs['Axis'].default_value=(cos(a),-sin(a),0.)
    high.inputs['Angle'].default_value=radians(-1.2)
    link(yaw.outputs['Vector'],high.inputs['Vector'])
    tex=new(nt,'TexEnvironment',-1550,-1350,'云隙 · 斜阳')
    tex.image=n['破晓 · 雨过'].image;tex.interpolation='Linear'
    link(high.outputs[0],tex.inputs[0])
    hu=new(nt,'HueSaturation',-1260,-1332,'云底 · 破晓')
    hu.inputs['Saturation'].default_value=1.35
    hu.inputs['Value'].default_value=.839
    link(tex.outputs[0],hu.inputs['Color'])
    # More amber at the cloud edge than in the open sky.
    luma=new(nt,'RGBToBW',-1260,-1592)
    link(tex.outputs[0],luma.inputs[0])
    ratio=math('MULTIPLY',luma.outputs[0],.401,-1075,-1592,'天光')
    warm=math('MINIMUM',ratio,1.,-906,-1592,'向阳')
    gel=tint((.59,.707,1.20,1.),(1.32,.87,.519,1.),warm,-710,-1514,'冷暖云层')
    cloudy=tint(hu.outputs['Color'],gel,1.,-510,-1333,'透射',kind='MULTIPLY')
    # Match the horizon to the distance-dependent air tint applied to
    # far geometry. Suppress the abrupt end of the flat city floor.
    hf=math('MULTIPLY',elev,7.25,-1372,-1844,'气层')
    hf.node.use_clamp=True
    cold=tint((*[x/ENERGY for x in AIR],1.),cloudy,hf,-297,-1333,'天际过渡')
    forward=fall(m,43.,-1441,-2025,'气溶胶')
    shaft=fall(m,466.,-1223,-2193,'云间辉光')
    circ=fall(m,7375.,-998,-2351,'日晕')
    disc=math('MULTIPLY',math('SUBTRACT',m,.999961,-1448,-2469,'日盘边缘'),74601.,-1210,-2493,'日盘')
    disc.node.use_clamp=True
    air=tint(cold,(2.226,1.015,.292,1.),forward,-86,-1360,'日出 · 云缘',kind='ADD')
    aura=tint(air,(5.64,2.841,.665,1.),shaft,94,-1360,'日出 · 光柱',kind='ADD')
    rim=tint(aura,(12.2,6.15,1.88,1.),circ,291,-1362,'日出 · 近晕',kind='ADD')
    direct=tint(rim,(111.,81.,40.,1.),disc,488,-1359,'日出 · 日轮',kind='ADD')
    # Preserve a cool fill on the shadow sides. Reflections see the clouds.
    rays=math('MAXIMUM',eye.outputs['Is Camera Ray'],eye.outputs['Is Transmission Ray'],351,-1060,'直视')
    sky=tint(air,direct,rays,709,-1331,'云层与光晕')
    seen=math('MAXIMUM',rays,eye.outputs['Is Glossy Ray'],689,-1081,'玻璃反射')
    optical=tint(original,sky,seen,910,-1335,'天空 · 首镜')
    control=tint(original,optical,0.,1110,-1114,'破晓 · 银杏')
    control.node.name='破晓 · 银杏'
    link(control,bg.inputs[0])
    return control.node.inputs[0]

def apply(s,animate=True):
    import film
    def setval(owner,key,value):
        setattr(owner,key,value)
        if animate:owner.keyframe_insert(key,frame=.5)
    def val(socket,v):setval(socket,'default_value',v)
    D=bpy.data
    sun=D.objects['晨光 · 东南']
    normal=V(unit(AZ,EL))
    setval(sun,'rotation_euler',(-normal).to_track_quat('-Z','Y').to_euler())
    setval(sun,'location',normal*480.)
    setval(sun.data,'energy',BEAM)
    setval(sun.data,'color',TINT)
    setval(sun.data,'angle',radians(.71))
    veil=D.objects['云影 · 光隙']
    sh=veil.data.materials[0].node_tree.nodes['云影深度'].inputs[0]
    sunholes.cast((veil,sh),normal,VEIL,CENTRE)
    setval(veil,'location',tuple(veil.location));val(sh,VEIL)
    fog=D.objects['晨霭 · 雨后'];nodes=fog.data.materials[0].node_tree.nodes
    setval(fog,'hide_render',MIST<=0.)
    val(nodes['水气浓度'].inputs[1],MIST*.001)
    val(nodes['雾顶倒数'].inputs[1],1./FOG_TOP)
    val(next(q for q in nodes if q.type=='VOLUME_SCATTER').inputs['Anisotropy'],.615)
    w=s.world;nt=w.node_tree
    val(nt.nodes['雨后 · 风向'].inputs['Angle'],radians(AZ-124.))
    val(next(q for q in nt.nodes if q.type=='BACKGROUND').inputs[1],ENERGY)
    control=environment(s)
    if animate:
        control.default_value=0.;control.keyframe_insert('default_value',frame=332.5)
    val(control,1.)
    setval(w.mist_settings,'start',165.);setval(w.mist_settings,'depth',2696.)
    comp=s.node_tree.nodes
    haze=next(k for k in comp if k.type=='MIX_RGB' and k.location.x==639.)
    val(haze.inputs[2],(*AIR,1.))
    val(haze.inputs[0].links[0].from_node.inputs[1],0. if animate else .419)
    val(comp['山脚 · 空气色'].inputs[2],(*AIR,1.))
    halo=comp['高光扩散']
    for key,x in [('Strength',.193),('Threshold',1.36),('Size',.715),('Maximum',21.7)]:
        val(halo.inputs[key],x)
    setval(s.view_settings,'exposure',EXPOSURE)

def distance_air(s,curves):
    # A sky mask calculated from depth is inappropriate at high magnification.
    # Fade up the distance-only pass as the view moves out of the canopy.
    tree=s.node_tree
    haze=next(k for k in tree.nodes if k.type=='MIX_RGB' and k.location.x==639.)
    weight=haze.inputs[0].links[0].from_node.inputs[1]
    fc=next(f for f in curves(tree) if f.data_path==weight.path_from_id('default_value'))
    for x,y in ((86,0.),(117,.419)):
        fc.keyframe_points.insert(x,y)
    for p in fc.keyframe_points:
        if p.co.x==86.:p.interpolation='LINEAR'
        if p.co.x==117.:p.interpolation='CONSTANT'
    fc.update()
