"""Morning shower. Developed against WMC17, the south entrance of 教二楼.
The clear top layer follows low spots in the paving. Period and extent are
a cinematic choice. All travel is in real space, independent of the camera.
"""
import bpy
from materials import new
from surfaces import noise,ramp

def surface(m,deck=False):
    nt=m.node_tree;wire=nt.links.new
    dry=nt.nodes['Principled BSDF'];out=nt.nodes['Material Output']
    base=dry.inputs[0]
    def slot(src,x,y):
        if src.is_linked:return src.links[0].from_socket
        n=new(nt,'RGB',x,y)
        n.outputs[0].default_value=src.default_value
        return n.outputs[0]
    p=new(nt,'NewGeometry',-1292,-926,'雨后 · 位置')
    q=p.outputs['Position']
    field=noise(nt,-1017,-937,'路面低洼',q,.422 if not deck else .811,5.7,.631,.352)
    micro=noise(nt,-1017,-1322,'雨痕',q,13.,4.714,.681,.277)
    # The edges of a pool break up as they pass the high grains of asphalt.
    var=new(nt,'Math',-737,-912);var.operation='MULTIPLY_ADD'
    wire(micro,var.inputs[0]);var.inputs[1].default_value=.114
    wire(field,var.inputs[2])
    pool=ramp(nt,-410,-965,'积水和潮湿路面',var.outputs[0],
                 [(.417,.116),(.491,.224),(.538,.459),(.541,.872),(.547,.965),(.595,1.)] if not deck else
                 [(.411,.11),(.54,.213),(.589,.427),(.611,.821),(.637,.938)])
    layer=new(nt,'Math',-61,-925,'雨水余量')
    layer.operation='MULTIPLY';layer.name='雨水余量'
    wire(pool,layer.inputs[0]);layer.inputs[1].default_value=1.
    v=new(nt,'MixRGB',219,-463,'暗部 · 透湿')
    v.blend_type='MULTIPLY';v.inputs[0].default_value=1
    wire(slot(base,-233,-468),v.inputs[1]);v.inputs[2].default_value=(.274,.282,.292,1.)
    puddle=new(nt,'BsdfPrincipled',902,-396,'薄水层')
    wire(v.outputs[0],puddle.inputs[0])
    puddle.inputs['Roughness'].default_value=.636
    puddle.inputs['Specular IOR Level'].default_value=.152
    puddle.inputs['Coat IOR'].default_value=1.336
    puddle.inputs['Coat Weight'].default_value=1.
    rr=ramp(nt,1,-1320,'水面平滑度',var.outputs[0],[(.34,.594),(.53,.29),(.54,.079),(.561,.038),(.611,.019)])
    wire(rr,puddle.inputs['Coat Roughness'])
    b=new(nt,'Bump',453,-1245,'浅痕')
    b.inputs['Distance'].default_value=.000392
    b.inputs['Strength'].default_value=.42
    wire(micro,b.inputs['Height']);wire(p.outputs['Normal'],b.inputs['Normal'])
    wire(b.outputs[0],puddle.inputs['Coat Normal'])
    if dry.inputs['Normal'].is_linked:wire(dry.inputs['Normal'].links[0].from_socket,puddle.inputs['Normal'])
    mixed=new(nt,'MixShader',1278,41,'细雨初霁')
    wire(layer.outputs[0],mixed.inputs[0]);wire(dry.outputs[0],mixed.inputs[1]);wire(puddle.outputs[0],mixed.inputs[2])
    out.location=(1535,72);wire(mixed.outputs[0],out.inputs['Surface'])
    return layer.inputs[1]

def pools():
    wet=[]
    for name in ('道路','院铺','通砖','广场石','道黄','斑马线白'):
        if name in bpy.data.materials:wet.append(surface(bpy.data.materials[name],name!='道路'))
    return wet
