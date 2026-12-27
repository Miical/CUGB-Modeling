"""Make five continuous equirectangular skies, with editable controls for the tour."""
from core import *
from materials import new

def fade(a):
    a=np.clip(a,0,1)
    return a*a*(3-2*a)

def noise(x,y,grid):
    ix=np.floor(x).astype(np.int32);iy=np.floor(y).astype(np.int32)
    f=fade(x-ix);g=fade(y-iy)
    row0=mix(grid[iy&511,ix&511],grid[iy&511,(ix+1)&511],f)
    row1=mix(grid[(iy+1)&511,ix&511],grid[(iy+1)&511,(ix+1)&511],f)
    return mix(row0,row1,g)

import atmosphere,nightscape,sunholes,stadiumlight
import intervals

def skies(w):return atmosphere.pack(w)

def sky_nodes(nt,images):
    """One sphere for camera, reflection and ambient light."""
    wire=nt.links.new
    prev=None;blend=None
    xyz=new(nt,'TexCoord',-1936,-16,'天球方向')
    turn=new(nt,'VectorRotate',-1735,-31,'云层偏航')
    turn.rotation_type='Z_AXIS';turn.name='云层偏航'
    wire(xyz.outputs['Generated'],turn.inputs['Vector'])
    orb=new(nt,'VectorRotate',-1751,-346,'落日仰角')
    orb.name='落日仰角';orb.rotation_type='AXIS_ANGLE'
    orb.inputs['Axis'].default_value=(-.292,.956,0.)
    wire(turn.outputs[0],orb.inputs['Vector'])
    for j,im in enumerate(images):
        sky=new(nt,'TexEnvironment',-1493,734-392*j,im.name)
        sky.width=243
        sky.image=im;sky.interpolation='Linear'
        wire((orb if j==2 else turn).outputs[0],sky.inputs[0])
        if not j:
            prev=sky.outputs[0];continue
        name=['午后','落日','暮蓝'][j-1]
        node=new(nt,'MixRGB',-1116+231*(j-1),576-j*224,name)
        node.name=name
        wire(prev,node.inputs[1]);wire(sky.outputs[0],node.inputs[2])
        node.inputs[0].default_value=0.
        if j==1:blend=node
        prev=node.outputs[0]
    return prev,blend


def lamp(name,direction,color,energy,angle):
    data=DB.lights.new(name,'SUN')
    o=obj(name,data)
    data.energy=energy;data.angle=radians(angle);data.color=color
    o.rotation_euler=(-V(direction)).to_track_quat('-Z','Y').to_euler()
    o.location=V(direction).normalized()*480
    return data

def clear_sky(nt,path,original):
    # R302_001. The high-altitude opening looks across a much paler
    # horizon than the uphill angles shot under the trees. Use a blue
    # elevation ramp for part of the camera path, retaining the same
    # hemispherical radiance for reflected, diffuse and shadow rays.
    wire=nt.links.new
    xyz=new(nt,'TexCoord',-739,-739,'天球方向')
    sep=new(nt,'SeparateXYZ',-526,-741,'仰角')
    wire(xyz.outputs['Generated'],sep.inputs[0])
    col=new(nt,'ValToRGB',-293,-742,'云后晴空')
    a=col.color_ramp
    a.elements[0].color=(.593,2.29,4.691,1)
    a.elements[1].color=(.012,.251,.899,1)
    a.elements[1].position=.46
    a.elements.new(.161).color=(.096,.881,2.904,1)
    a.elements.new(.28).color=(.03,.491,1.463,1)
    wire(sep.outputs['Z'],col.inputs[0])
    sky=new(nt,'MixRGB',447,51,'晴光')
    mux=new(nt,'Math',159,-403,'晴光强度');mux.operation='MULTIPLY'
    mux.name='晴光强度';mux.inputs[1].default_value=0
    wire(path.outputs['Is Camera Ray'],mux.inputs[0])
    wire(mux.outputs[0],sky.inputs[0])
    wire(original,sky.inputs[1]);wire(col.outputs[0],sky.inputs[2])
    return sky.outputs[0]

def build(w=2048):
    collection('13 · 光影与镜头/天光')
    scene.world=world=DB.worlds.new('海淀 · 秋日')
    world.use_nodes=True
    nt=world.node_tree;nt.nodes.clear();wire=nt.links.new
    images=skies(w)
    combined,blend=sky_nodes(nt,images)
    bg=new(nt,'Background',-96,77);bg.inputs[1].default_value=.54
    blend.inputs[0].default_value=0
    # Give recessed fronts and covered walks a little more scattered light
    # without bleaching the sky visible through the camera.
    lp=new(nt,'LightPath',-76,-221)
    scat=new(nt,'MixRGB',147,75,'漫射天光')
    scat.blend_type='MULTIPLY'
    scat.inputs[2].default_value=(1.782,1.809,1.941,1)
    wire(lp.outputs['Is Diffuse Ray'],scat.inputs[0])
    # The colour correction lives in the environment so that it reaches
    # window and water reflections and skin, not just the background.
    sunwarm=new(nt,'HueSaturation',-361,345,'云底颜色')
    sunwarm.name='云底颜色'
    turn=new(nt,'MixRGB',-142,368,'霞光色温')
    turn.name='霞光色温';turn.blend_type='MULTIPLY'
    turn.inputs[0].default_value=1.
    wire(combined,sunwarm.inputs['Color']);wire(sunwarm.outputs[0],turn.inputs[1])
    wire(turn.outputs[0],scat.inputs[1])
    bg.location=(695,83)
    wire(clear_sky(nt,lp,scat.outputs[0]),bg.inputs[0])
    wire(bg.outputs[0],new(nt,'OutputWorld',936,95).inputs[0])
    key=lamp('晨光 · 东南',(.755,-.53,.64),(1,.896,.762),5.55,.811)
    west=lamp('夕光 · 西南',(-.937,-.339,.23),(1,.508,.219),0,3.1)
    # Approximate the soft reflected illumination seen under the tree rows.
    # This is a weak fill, with no secondary solar highlights.
    fill=lamp('林下 · 漫反射补光',(.14,-.21,.95),(.917,.951,1.),.124,63)
    fill.use_shadow=False
    fill.specular_factor=0
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.051
    # A small amount of depth haze masks the far edge of the context massing.
    scene.use_nodes=True
    scene.view_layers[0].use_pass_mist=True
    world.mist_settings.start=117;world.mist_settings.depth=2670;world.mist_settings.falloff='LINEAR'
    comp=scene.node_tree;comp.nodes.clear();link=comp.links.new
    def node(k,x,y):
        t=comp.nodes.new('CompositorNode'+k);t.location=x,y
        return t
    a=node('RLayers',-704,110);weight=node('Math',-433,197);weight.operation='MULTIPLY'
    weight.inputs[1].default_value=.56
    # Mist pass also covers the sky. Use the depth mask so the zenith
    # stays saturated without suppressing the distant silhouettes.
    scene.view_layers[0].use_pass_z=True
    land=node('Math',-690,-203);land.operation='LESS_THAN'
    land.inputs[1].default_value=61500
    link(a.outputs['Depth'],land.inputs[0])
    atten=node('Math',-419,-115);atten.operation='MULTIPLY'
    link(nightscape.feather(comp,land.outputs[0],1.45,-616,-385,'天际线采样'),atten.inputs[0]);link(a.outputs['Mist'],atten.inputs[1])
    link(atten.outputs[0],weight.inputs[0])
    haze=node('MixRGB',-162,92)
    link(weight.outputs[0],haze.inputs[0])
    # Slightly open up the toe in linear space without raising the black
    # point. For luminance Y, multiply RGB by (1 + k / (Y + 0.034)).
    levels=a.outputs['Image']
    luma=node('RGBToBW',-492,525);link(levels,luma.inputs[0])
    plus=node('Math',-281,552);plus.operation='ADD'
    link(luma.outputs[0],plus.inputs[0]);plus.inputs[1].default_value=.034
    ratio=node('Math',-59,565);ratio.operation='DIVIDE'
    link(plus.outputs[0],ratio.inputs[1]);ratio.inputs[0].default_value=.041
    lift=node('MixRGB',173,493);lift.blend_type='MULTIPLY'
    lift.inputs[0].default_value=1
    link(levels,lift.inputs[1]);link(ratio.outputs[0],lift.inputs[2])
    add=node('MixRGB',401,421);add.blend_type='ADD'
    add.inputs[0].default_value=1
    link(levels,add.inputs[1]);link(lift.outputs[0],add.inputs[2])
    haze.location=(639,192)
    link(add.outputs[0],haze.inputs[1])
    haze.inputs[2].default_value=(.85,.985,1.13,1)
    from lens import glow
    nightscape.tones()
    base=nightscape.belt(comp,a.outputs['Depth'],haze.outputs[0])
    halo=glow(comp,base)
    halo.node.location=(1156,187)
    link(halo,node('Composite',1412,185).inputs[0])
    # Broad reflected light from the open ground in the shade of the trees.
    # The softbox is a cinematography aid, excluded from glass reflections.
    name='教四楼 · 侧面反光'
    bounce=DB.lights.new(name,'AREA')
    lam=obj(name,bounce)
    lam.location=(209.174,-25.745,4.635)
    lam.rotation_euler=(V((214.,-20.442,1.07))-lam.location).to_track_quat('-Z','Y').to_euler()
    bounce.shape='RECTANGLE';bounce.size=3.24;bounce.size_y=2.82
    bounce.color=(1.,.788,.593);bounce.specular_factor=.545
    bounce.use_custom_distance=True;bounce.cutoff_distance=17.4
    bounce.cycles.max_bounces=2
    lam.visible_glossy=False
    lam['说明']='教四楼跟拍反光板，独立镜头光源。'
    # Two large, feathered sources graze the shaded climbing wall. They
    # suggest sunset bouncing back from the track and cool overhead light.
    collection('13 · 光影与镜头/训练场反光')
    for label,co,to,radius,high,col in [
        ('西照',(100.245,-250.818,6.057),(104.74,-253.73,4.76),.45,888.,(1.,.515,.252)),
        ('天顶',(108.937,-249.445,7.256),(104.71,-253.73,4.63),1.01,356.,(.568,.737,1.))]:
        p=practical('顶绳训练 · '+label,co,high,col,radius,to,64,13.)
        p.data.spot_blend=.933
        p.data.cycles.max_bounces=1
        p.visible_glossy=False
        p['说明']='攀登特写的独立光源，仅用于塑造明暗'
    collection('13 · 光影与镜头/秋时广场')
    name='图书馆 · 广场反射'
    source=DB.lights.new(name,'AREA')
    source.shape='RECTANGLE';source.size,source.size_y=4.79,2.786
    source.color=(.873,.84,1.)
    source.use_custom_distance=True;source.cutoff_distance=13.2
    source.cycles.max_bounces=2
    p=obj(name,source);p.location=(135.351,4.669,6.606)
    p.rotation_euler=(V((139.124,9.52,5.491))-p.location).to_track_quat('-Z','Y').to_euler()
    p.visible_glossy=False
    p['说明']='携簿上阶镜头模拟广场反射'
    name='摇篮石 · 路面回光'
    stone=DB.lights.new(name,'AREA')
    stone.shape='RECTANGLE';stone.size,stone.size_y=4.72,3.43
    stone.color=(1.,.788,.543)
    stone.use_custom_distance=True;stone.cutoff_distance=10.9;stone.cycles.max_bounces=2
    p=obj(name,stone);p.location=(-.85,-20.65,4.66)
    p.rotation_euler=(V((-2.,-16.08,1.6))-p.location).to_track_quat('-Z','Y').to_euler()
    p.visible_glossy=False
    p['说明']='只在摇篮石镜头中模拟林间路面回光'
    shadows=sunholes.gobo(collection('13 · 光影与镜头/穿云日光'))
    import dawn
    rain=dawn.install(scene,collection('13 · 光影与镜头/雨后晨光'),DATA)
    return key,west,blend.inputs[0],bg.inputs[1],weight.inputs[1],haze.inputs[2],fill,ratio.inputs[0],bounce,shadows,rain

def weather(value,code):
    """Exposure-independent state in common physical axes. The western
    avenue is photographed in side light, later than the east gate."""
    morning=code=='sky'
    water=code=='water'
    inside=code in ('room','ocular','stage')
    avenue=code in ('pedal','poplar')
    close=code=='evening'
    after=code=='whole'
    def smooth(start,stop):
        t=clamp((value-start)/(stop-start))
        return t*t*(3.-2.*t)
    afternoon=1. if avenue else smooth(.422,.482)
    dawn=1.-smooth(.048,.131) if .047<value<.131 else 0.
    copper=smooth(.518,.739)
    cobalt=smooth(.724,.889)
    # The block facing north retains cooler scattered light in the shade.
    late=smooth(.72,.939)
    s=1.-smooth(.543,.98)
    sun_power=6.628 if morning else 7.665 if avenue else (1.-afternoon)*max(.0,6.761-4.841*value)
    if inside:sun_power=8.632
    west_power=0. if avenue else afternoon*(4.923-.986*copper)*(1.-smooth(.609,.875))
    gain=.756-.25*copper-.215*cobalt-.072*late-.197*dawn
    if inside:gain=.528
    light_haze=tuple(mix(a,b,copper)for a,b in zip((.724,.878,1.131),(.723,.549,.616)))
    tint=tuple(mix(a,b,cobalt)for a,b in zip(light_haze,(.041,.103,.233)))
    strength=.137+.09*value
    if morning:strength=.18;tint=(.585,.612,.904)
    if code=='overview':strength=.052;tint=(.618,.761,1.09)
    if avenue:strength=.376;tint=(.492,.677,1.035)
    if close:strength=.531;tint=(.07,.141,.325)
    if after:
        gain+=.069+.031*late
        strength=.247+.042*late
        tint=tuple(mix(a,b,smooth(.748,.891))for a,b in zip((.527,.328,.327),(.046,.104,.24)))
    if code in ('stand','fields','summit','cliff','reach'):
        strength=.28 if code=='fields' else .197
        tint=(.623,.461,.528)
    # The upper deck of cloud takes the colour of the low sun first.
    flame=smooth(.537,.692)*(1.-smooth(.709,.896))
    if code=='fields':
        strength=.312;tint=(.512,.353,.421)
    if morning:
        strength=.282;tint=(.487,.585,.994)
        sun_power=9.152;gain=.553
    if code in ('ginkgo','nineteen','north','lane','seventeen'):
        sun_power*=1.249
        gain*=.917
    if code=='crest':
        strength=.241;tint=(.504,.632,.986)
    if code in ('crest','overview'):
        sun_power*=1.158
    # Carry the low side light from the rider to the forecourt and
    # across the three facades along the corner of Zhongbei Road.
    plaza=code in ('steps','library','office','annals','source')
    if plaza:sun_power=7.52
    return locals()

def sky_state(params,frame=None):
    D=params
    nt=scene.world.node_tree
    leeward=DB.objects['夕光 · 西南']
    sun=DB.objects['晨光 · 东南']
    for lamp,direction,col,radius in [
        (sun,(.596,-.829,.299) if D['inside'] else (-.921,-.224,.423) if D['avenue'] else (.807526,-.411455,.422618) if D['water'] else (.744,-.518-.11*D['dawn'],.637-.362*D['dawn']),
         (1,.782,.508) if D['inside'] else (1,.818,.607) if D['avenue'] else (1,.907-.241*D['dawn'],.786-.349*D['dawn']),
         1.14 if D['inside'] else .647 if D['morning'] else .608 if D['avenue'] else .735),
        (leeward,atmosphere.unit(mix(244.,253.,D['copper']),mix(18.8,2.74,D['copper'])),
         (1.,mix(.747,.376,D['copper']),mix(.494,.168,D['copper'])),mix(.776,1.643,D['copper']))]:
        if lamp==sun:
            if D['morning']:
                direction=(.764,-.637,.25);col=(1,.597,.354);radius=.722
            elif D['code'] in ('ginkgo','nineteen','north','lane','seventeen'):
                a=clamp((D['value']-.302)/.105)
                direction=(mix(.242,.053,a),-.856,.667)
                col=(1.,.826,.638);radius=.835
            elif D['code']=='crest':col=(1.,.797,.619)
            elif D['code']=='overview':col=(1.,.868,.711)
            elif D['plaza']:
                direction=(-.889,-.515,.409)
                col=(1.,.841,.656)
            if 'rain_angle' in D:
                a,h=D['rain_angle']
                p=clamp((h-14.3)/10.)
                direction=atmosphere.unit(a,h)
                col=(1.,.631+.132*p,.325+.182*p) if not D['morning'] else (1.,.608,.318)
                radius=.831-.116*p
        lamp.rotation_euler=(-V(direction)).to_track_quat('-Z','Y').to_euler()
        lamp.location=V(direction).normalized()*480
        lamp.data.color=col
        lamp.data.angle=radians(radius)
        if frame is not None:
            lamp.keyframe_insert('location',frame=frame)
            lamp.keyframe_insert('rotation_euler',frame=frame)
            lamp.data.keyframe_insert('color',frame=frame)
            lamp.data.keyframe_insert('angle',frame=frame)
    flame=D['flame']
    copper= .441 if D['morning'] else mix(D['copper']+.31*D['dawn'],1.,flame)
    for name,v in [('落日',copper),('暮蓝',D['cobalt']+.019*flame)]:
        f=nt.nodes[name].inputs[0]
        f.default_value=v
        if frame is not None:f.keyframe_insert('default_value',frame=frame)
    # Air-clearance adjustment at high altitude, and a tiny azimuthal
    # shift of the equirectangular light over the course of the day.
    clear=nt.nodes['晴光强度'].inputs[1]
    clear.default_value=0.
    shift=nt.nodes['云层偏航'].inputs['Angle']
    shift.default_value=2.02 if D['dawn']>0. else mix(-.051*D['value'],.185,flame)
    for socket,v in [(nt.nodes['云底颜色'].inputs['Saturation'],1.+.353*flame),
                     (nt.nodes['云底颜色'].inputs['Value'],1.+.126*flame),
                     (nt.nodes['霞光色温'].inputs[2],(1.+.23*flame,1.-.024*flame,1.-.025*flame,1.))]:
        socket.default_value=v
        if frame is not None:socket.keyframe_insert('default_value',frame=frame)
    setting=nt.nodes['落日仰角'].inputs['Angle']
    angle=clamp((D['value']-.787)/.072)
    setting.default_value=radians((2.679*angle if D['after'] else 0.)-.861*flame)
    nightscape.adjust(scene.node_tree,D,frame)
    w=scene.world
    w.mist_settings.start=8.53 if D['close'] else 8. if D['avenue'] else 76.
    w.mist_settings.depth=436. if D['close'] else 731. if D['avenue'] else 2826.
    if D['code']=='fields':w.mist_settings.start,w.mist_settings.depth=160.,2098.
    if D['morning']:w.mist_settings.start,w.mist_settings.depth=161.,2272.
    elif D['code']=='crest':w.mist_settings.start,w.mist_settings.depth=128.,2112.
    if D['code'] in intervals.AIR:w.mist_settings.start,w.mist_settings.depth=intervals.AIR[D['code']][:2]
    if frame is not None:
        for f in [clear,shift,setting]:f.keyframe_insert('default_value',frame=frame)
        for name in ('start','depth'):w.keyframe_insert('mist_settings.'+name,frame=frame)

def time_of_day(light,value,frame=None,reflect=1.,code=None):
    key,west,sky,gain,mist,haze,fill,ratio,bounce,shadows,rain=light
    # Keyframe real sockets on each material. No driver namespace needed on replay.
    # One high, steep shot is the plan view. Keep atmospheric perspective
    # subtle in this shot so that road alignments are easy to follow.
    from lens import TABLE
    still=code in TABLE
    halo=scene.node_tree.nodes['高光扩散']
    if code=='sky':params=(.167,1.01,.639,12.4)
    elif code in ('crest','overview'):params=(.163,1.14,.581,12.4)
    elif code in ('daybreak','sunroad'):params=(.195,.923,.621,17.)
    elif still:params=(.374,.961,.717,47.)
    elif code in ('room','ocular','stage'):params=(.237,1.088,.646,7.6)
    elif code in ('gates','summit','stand','fields'):params=(.303,.913,.593,10.83)
    elif code in intervals.AIR:params=(.192,1.069,.615,11.075)
    elif code in ('poplar','ginkgo','lane','library'):params=(.177,.958,.614,12.51)
    elif code=='evening':params=(.342,.543,.531,21.66)
    elif code=='whole':params=(.392,.102,.607,5.85)
    elif value>.792:params=(.227,.674,.482,7.18)
    elif value>.57:params=(.142,1.021,.543,10.83)
    else:params=(.093,1.667,.527,12.4)
    for name,u0 in zip(('Strength','Threshold','Size','Maximum'),params):
        v=halo.inputs[name];v.default_value=u0
        if frame is not None:v.keyframe_insert('default_value',frame=frame)
    params=weather(value,code)
    import dawn
    dawn.apply(rain,params,frame)
    intervals.adjust(params)
    opening=params['morning']
    row=params['avenue']
    sky_state(params,frame)
    # The light leaks follow the projected direction of the sun. Animation
    # is stepped only at cuts so the shot can always be read as one place.
    gaps={'sky':(.969,(19.,13.)),'crest':(.94,(33.,47.)),'overview':(.768,(-158.,60.)),
          'steps':(.91,(65.,-11.))}
    gaps.update(intervals.GAPS)
    veil,density=shadows
    veil.hide_render=code not in gaps
    if code in gaps:
        key_name='夕光 · 西南' if params['west_power']>params['sun_power'] else '晨光 · 东南'
        sunholes.cast(shadows,DB.objects[key_name].location,*gaps[code])
        if frame is not None:
            density.keyframe_insert('default_value',frame=frame)
            veil.keyframe_insert('location',frame=frame)
    if frame is not None:veil.keyframe_insert('hide_render',frame=frame)
    scatter=next(n for n in scene.world.node_tree.nodes if n.label=='漫射天光').inputs[2]
    scatter.default_value=(1.317,1.608,1.984,1.) if params['inside'] else (1.195,1.243,1.446,1) if opening else (1.615,1.626,1.702,1) if row else (1.654,1.723,1.812,1)
    if code in ('summit','stand','fields'):
        scatter.default_value=(1.47,1.541,1.713,1.)
    if params['plaza']:scatter.default_value=(1.451,1.622,1.808,1.)
    if frame is not None:scatter.keyframe_insert('default_value',frame=frame)
    # Manual exposure per cut. The long shaded facades are two to
    # four times dimmer than the open forecourt.
    scene.view_settings.exposure={
        'route':-.589,'letter':0.,
        'sky':.118,'pedal':.276,'poplar':.211,'overview':-.106,'fourth':.302,'first':.074,'lab':-.443,
        'room':.521,'ocular':.231,'stage':.334,'polar':0.,
        'threshold':.273,'inscribed':.263,'axis':.23,'court':.197,'crest':.01,
        'water':.267,'bamboo':1.044,'tunnel':-.22,'corner':.38,'south':.096,'ore':.278,'ginkgo':.317,'north':.322,'nineteen':.191,'lane':.29,'seventeen':.123,'dining':1.007,
        'letters':.238,'boots':.498,'stones':.649,'cliff':.173,'reach':.173,'summit':.009,
        'stand':.04,'fields':-.234,'evening':.379,'reading':.331,
        'daybreak':.118,'square':.038,'wings':-.041,'sunroad':.112,'brick':1.063,'dome':-.612,
        'rain':.147,'redhall':.691,'annals':-.102,'office':-.26,'sea':.138,
        'steps':-.519,'library':.105,'source':.654,'fossil':-.314,
        'flue':.11,'smallgate':.237,'homewest':.259,'grove':.387,
        'whole':.078,'summer':.297,'school':.24,'gates':.285,
        'drift':.719,'swish':-.289,'shot':.099
    }.get(code,-.051)
    if code in intervals.EXPOSURE:scene.view_settings.exposure=intervals.EXPOSURE[code]
    if frame is not None:scene.keyframe_insert(data_path='view_settings.exposure',frame=frame)
    def lamp_level(k,e):
        bulb=mats[k].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
        bulb.default_value=e
        if frame is not None:bulb.keyframe_insert('default_value',frame=frame)
    for i in range(4):
        t=clamp((value-.557-.045*i)*3.33)
        t=t*t*(3-2*t)
        lamp_level('亮'+str(i),(.98+i*.61)*t+.008)
        if '邻窗'+str(i) in mats:lamp_level('邻窗'+str(i),(.38+i*.16)*t+.008)
    t=clamp((value-.467)*2.92)
    for k,e in [('灯箱',2.41),('暖灯',8.2),('冷灯',5.7),('彩灯',6.4)]:
        lamp_level(k,.048+e*t)
    if '骑行 · 灯芯' in mats:lamp_level('骑行 · 灯芯',.043+42.15*t**3)
    if '灯布' in mats:lamp_level('灯布',.116+6.131*t)
    if '乳白灯' in mats:lamp_level('乳白灯',.074+4.657*t)
    if '园灯' in mats:lamp_level('园灯',.011+3.22*t)
    if '渠内灯' in mats:lamp_level('渠内灯',.013+4.73*t)
    for i,level in enumerate((.323,.91,1.158)):
        q=nightscape.KEY+str(i)
        if q in mats:lamp_level(q,level*clamp((value-.601)*3.74)**1.72)
    u=clamp((value-.503)*3.32)
    for name,low,high in [('幕墙低光',.004,.258),('幕墙内灯',.002,.399),
                          ('阅览厅 · 日光灯',1.89,8.61),('阅览厅 · 顶棚',0.034,0.124),
                          ('阅览厅 · 窗帘',0.114,0.289),('阅览厅 · 墙面',0.043,0.088),('阅览厅 · 侧厅',0.026,0.052),
                          ('阅览厅 · 门廊',1.593,5.821)]:
        if name in mats:lamp_level(name,mix(low,high,u))
    for spec,bulb in fixtures.items():
        floor=bulb.get('常亮瓦',0.0)
        if '操场分路' in bulb:continue
        factor=t**1.8
        if spec[0]=='晶园 · 叶隙':factor=float(code=='bamboo')
        if spec[0].startswith('顶绳训练 · '):factor=float(code in ('gates','reach','cliff'))
        bulb.energy=floor+(spec[2]-floor)*factor
        if code=='whole':
            # Only the final pullback. Lift the reflection under the tree
            # canopy relative to the brilliant stadium and residential light.
            bulb.energy*={'支路灯':5.03,'长臂路灯':4.51,'林荫 · 树冠反照':12.4,
                          '道路灯具':5.67,'园灯 · 双面庭灯':4.44,'金石坪 · 射灯':2.01}.get(spec[0],1.)
        if spec[0]=='林荫 · 树冠反照':
            bulb.color=(1.,.708,.379) if code=='whole' else spec[3]
            if frame is not None:bulb.keyframe_insert('color',frame=frame)
        if frame is not None:bulb.keyframe_insert('energy',frame=frame)


    stadiumlight.drive(value,code,frame)
    for i in range(8):
        name='远景楼面 '+str(i)
        if name in mats:
            peak=mats[name].node_tree.nodes["薄暮开窗"].inputs[1]
            peak.default_value=clamp((value-.572-i*.009)*3.4)*.443
            if frame is not None:peak.keyframe_insert("default_value",frame=frame)
    daylight=params['s']
    aerial=params['tint']
    if "西山与北山 · 高程采样" in mats:
        skyweight=mats["西山与北山 · 高程采样"].node_tree.nodes["西山 · 日暮"].inputs[0]
        skyweight.default_value=clamp((value-.384)*1.756)
        if frame is not None:skyweight.keyframe_insert("default_value",frame=frame)
    for owner,field,val in [(bounce,'energy',534. if code=='fourth' else 0.),
                          (DB.lights['摇篮石 · 路面回光'],'energy',305. if code=='source' else 0.),
                          (DB.lights['图书馆 · 广场反射'],'energy',82. if code=='reading' else 0.),
                          (fill,'energy',reflect*(.118*daylight+.0156)),
                          (ratio,'default_value',0. if still else .0213 if opening else .0258*reflect*(.789*daylight+.318)),
                          (key,'energy',params['sun_power']),(west,'energy',params['west_power']),
                          (sky,'default_value',params['afternoon']),(gain,'default_value',params['gain']),
                          (mist,'default_value',params['strength']),(haze,'default_value',(*aerial,1))]:
        setattr(owner,field,val)
        if frame is not None:owner.keyframe_insert(field,frame=frame)

# Small groups use shared native light data. Every instance has its own location.
fixtures={}
def practical(key,p,watts=142,color=(1,.668,.36),size=.33,aim=None,spread=93,range_m=14):
    typ='SPOT' if aim else 'POINT'
    ident=(key,typ,watts,color,size,spread,range_m)
    if ident not in fixtures:
        bulb=DB.lights.new(key,typ)
        bulb.color=color;bulb.energy=0;bulb.shadow_soft_size=size
        bulb.use_custom_distance=True;bulb.cutoff_distance=range_m
        if aim:bulb.spot_size=radians(spread);bulb.spot_blend=.73
        fixtures[ident]=bulb
    o=obj(key,fixtures[ident])
    import core
    o.parent=core.parent
    o.location=p
    if aim:o.rotation_euler=(V(aim)-V(p)).to_track_quat('-Z','Y').to_euler()
    return o
