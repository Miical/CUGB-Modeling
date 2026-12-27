"""Autumn on the narrow eastern channel of 淼园.

The garden references R049_004–006 show the dark coping, shallow reflective
water and scattered leaves. A single drift and the ripple are staged. The
wave packet is a shading normal, not a water simulation. Dimensions in m.
"""
from core import *
from materials import new
from itinerary import takes
import autumn

CENTRE=(303.683,88.739,.114)
CUE=next(t for t in takes if t.code=='water')
DROP=24

def flutter(frame):
    x,y,z=CENTRE
    t=(frame-DROP)/24
    if t<0:
        # Oscillatory sideslip decays as the blade flattens at the surface.
        a=sin(t*12.9);b=sin(t*7.71);d=sin(t*1.72)
        return ((x-.081*t+.038*a-.017*d,y-.191*t+.052*b-.047*d,
                 z+.0013-.386*t+.0095*a),
                (.605*b-.23*d,.415*a+.477*d,1.947+.972*t+.43*b))
    w=sin(t*19.6)*exp(-4.272*t)
    return ((x-.0252*t-.0037*sin(3.01*t),y+.0149*t+.0051*sin(3.73*t),
             z+.0013-.00114*w+.00047*sin(t*6.03)),
            (.074*w,.035*sin(14.12*t)*exp(-1.73*t),1.947+.333*t+.059*sin(2.312*t)))

def ripple():
    mat=mats['淼园 · 浅水']
    nt=mat.node_tree;wire=nt.links.new
    main=nt.nodes['Principled BSDF']
    # Base disturbance from wind preserved in the second normal input.
    main.inputs['Roughness'].default_value=.041
    main.inputs['Metallic'].default_value=.427
    main.inputs['Base Color'].default_value=rgb('132621')
    main.inputs['Coat Roughness'].default_value=.077
    main.inputs['Specular IOR Level'].default_value=.59
    for n in nt.nodes:
        n.location.x+=1277;n.location.y+=780
    main.location=(2316,688);nt.nodes['Material Output'].location=(2751,681)
    soft=main.inputs['Normal'].links[0].from_node
    soft.inputs['Distance'].default_value=.012
    soft.inputs['Strength'].default_value=.254
    # Values are seconds relative to impact, keyed by film.ripples().
    time=new(nt,'Value',-1308,55,'叶尖入水 · 秒');time.name='落水'
    time.outputs[0].default_value=-1.
    age=time.outputs[0]
    geom=new(nt,'NewGeometry',-1471,618)
    d=new(nt,'VectorMath',-1198,622,'距离 · 米');d.operation='DISTANCE'
    wire(geom.outputs['Position'],d.inputs[0]);d.inputs[1].default_value=CENTRE
    r=d.outputs['Value']
    def scalar(x,y,op,txt,a,b,clip=False):
        n=new(nt,'Math',x,y,txt)
        n.operation=op;n.use_clamp=clip
        for i,value in enumerate([a,b]):
            if isinstance(value,(float,int)):n.inputs[i].default_value=value
            else:wire(value,n.inputs[i])
        return n.outputs[0]
    delta=scalar(-909,-30,'MULTIPLY','群速',age,.224)
    u=scalar(-690,327,'SUBTRACT','波群包络坐标',r,delta)
    spreading=scalar(-894,-348,'MULTIPLY','弥散',age,.059)
    width=scalar(-662,-405,'ADD','波群半宽',spreading,.079)
    sigma=scalar(-487,187,'DIVIDE','归一化',u,width)
    var=scalar(-276,187,'MULTIPLY','距波峰平方',sigma,sigma)
    env=scalar(-64,186,'SUBTRACT','波列范围',1.,var,True)
    amp=scalar(125,187,'MULTIPLY','柔化起止',env,env)
    phase0=scalar(-672,-721,'MULTIPLY','相速',age,.327)
    phase=scalar(-457,-625,'SUBTRACT','相距',r,phase0)
    radial=scalar(-245,-552,'MULTIPLY','波数',phase,126.3)
    cycle=scalar(-33,-546,'SINE','环形波',radial,0.)
    t0=scalar(-426,-1105,'MULTIPLY','入水',age,29.,True)
    peak=scalar(-206,-1031,'MULTIPLY','振幅衰减',age,.459)
    end=scalar(38,-1037,'SUBTRACT','波纹消散',1.,peak,True)
    pulse=scalar(287,-992,'MULTIPLY','强度',t0,end)
    peak=scalar(397,-119,'MULTIPLY','波纹',amp,cycle)
    power=scalar(667,-84,'MULTIPLY','高度包络',peak,pulse)
    bump=new(nt,'Bump',1739,187,'水环 · 0.47 mm')
    bump.inputs['Distance'].default_value=.00047
    bump.inputs['Strength'].default_value=.88
    wire(power,bump.inputs['Height']);wire(soft.outputs[0],bump.inputs['Normal'])
    wire(bump.outputs[0],main.inputs['Normal']);wire(bump.outputs[0],main.inputs['Coat Normal'])

def leaf():
    o=autumn.blade(21,False,True)
    o.name='飘落 · 银杏 · 水中'
    o.scale=(.00142,)*3
    for k in range(-3,CUE.length+3):
        o.location,o.rotation_euler=flutter(k)
        for prop in ('location','rotation_euler'):o.keyframe_insert(prop,frame=k+CUE.start)
    o.animation_data.action.name='淼园 · 托起一片银杏'
    return o

def margins(p):
    # Static, mostly waterlogged leaves at the curved margins. Reuse the
    # same four low-detail meshes, never the hero's vein geometry.
    g=random.Random(764339)
    cache=[]
    for j in range(4):
        o=autumn.blade(129+j,True,False)
        cache.append(o.data)
        DB.objects.remove(o,do_unlink=True)
    spot=[]
    for i in range(119):
        k=g.uniform(.05,len(p)-1.061)
        j=floor(k)
        delta=(p[j+1]-p[j]).normalized()
        side=V((-delta.y,delta.x))
        s=g.choice((-1.,1.))
        if i<99:offset=g.uniform(.63,.941)*s
        else:offset=g.uniform(.057,.815)*s
        at=p[j].lerp(p[j+1],k-j)+side*offset
        if any((at-q).length<.135 for q in spot):continue
        if (at-V(CENTRE[:2])).length<.365:continue
        spot.append(at)
        loc=(*at,.114+g.uniform(.00034,.00068))
        size=g.uniform(.000684,.001111)
        put(cache[i%4],loc,g.uniform(0,tau),size,'淼园 · 浮叶')
    # Collected on the wet coping, leaving the centre of the path open.
    for i in range(107):
        k=g.uniform(.05,len(p)-1.061);j=floor(k)
        d=(p[j+1]-p[j]).normalized()
        at=p[j].lerp(p[j+1],k-j)+V((-d.y,d.x))*g.uniform(1.055,1.191)*g.choice((-1.,1.))
        put(cache[g.randrange(4)],(*at,.2484),g.uniform(0,tau),g.uniform(.00067,.00109),'淼园 · 岸边落叶')

def build(channel):
    collection('05 · 四季广场与六园/淼园/淼园 · 一叶知秋')
    leaf()
    margins(channel)
    ripple()
