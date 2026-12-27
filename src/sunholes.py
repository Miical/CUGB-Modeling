"""Editable cloud shadows for the aerial views. Camera and bounce rays pass through."""
import bpy
import numpy as np
import math

def gobo(col):
    # Soft cast shadow. A shadow-only transparent veil above the city; the
    # eccentric openings reveal the main block, sports fields and library.
    n=231
    tick=np.linspace(-3050.,3050.,n)
    x,y=np.meshgrid(tick,tick)
    def band(a,b,turn,rx,ry):
        u=math.cos(turn);v=math.sin(turn)
        X=x-a;Y=y-b
        d=((u*X+v*Y)/rx)**2+((u*Y-v*X)/ry)**2
        return d
    d=np.minimum.reduce([band(120,-88,-.53,466,122),
        band(289,-127,.27,149,133),band(16,-146,-.03,318,93),
        band(-487,448,.45,684,111),band(418,-743,.447,574,123),
        band(285,876,-.132,791,163),band(-1459,-156,.51,828,217)])
    # Uneven edges with less contrast than the inner shafts.
    def cloud(a):
        return np.sin(x*a-.692*a*y)*np.sin(a*1.37*y+.24*x*a+.71)+.37*np.sin(a*.71*(x+y))
    t=np.clip(.821-d*.436+.148*cloud(.0121)+.077*cloud(.0287)+.048*cloud(.0624),0,1)
    t=t*t*(3-2*t)
    t=np.clip(.128+.086*cloud(.0034)+.068*cloud(.0072)+1.398*t,.019,1.)
    points=np.stack((x,y,x*0),-1).reshape(-1,3)
    q=np.arange(n*n,dtype=np.int32).reshape(n,n)[:-1,:-1].ravel()
    faces=(q[:,None]+[0,1,1+n,n]).tolist()
    name='云影 · 光隙'
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(points,[],faces)
    attr=mesh.attributes.new('透过率','FLOAT','POINT')
    attr.data.foreach_set('value',t.astype(np.float32).ravel())
    ob=bpy.data.objects.new(name,mesh)
    col.objects.link(ob)
    ob.display_type='BOUNDS'
    ob['用途']='只影响投影。模仿破开云层的阳光，透过率逐顶点编辑。'
    for k in ['camera','diffuse','glossy','transmission','volume_scatter']:setattr(ob,'visible_'+k,False)
    material=bpy.data.materials.new(name);material.use_nodes=True
    nt=material.node_tree;nt.nodes.clear()
    def node(k,x,y,name):
        h=nt.nodes.new('ShaderNode'+k);h.name=name;h.label=name;h.location=x,y
        return h
    opacity=node('Attribute',-501,151,'透过率');opacity.attribute_name='透过率'
    factor=node('MixRGB',-162,169,'云影深度');factor.inputs[1].default_value=(1.,1.,1.,1.)
    nt.links.new(opacity.outputs['Fac'],factor.inputs[2])
    trans=node('BsdfTransparent',72,95,'云影')
    nt.links.new(factor.outputs[0],trans.inputs[0])
    nt.links.new(trans.outputs[0],node('OutputMaterial',345,66,'输出').inputs[0])
    mesh.materials.append(material)
    return ob,factor.inputs[0]

def cast(pair,angle,depth,centre=(0.,0.),height=444.):
    ob,amount=pair
    amount.default_value=depth
    dx,dy,dz=angle
    ob.location=(centre[0]+dx/dz*height,centre[1]+dy/dz*height,height)
