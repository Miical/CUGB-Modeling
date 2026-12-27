"""Local material refinements for road and tree views. Scales in metres.
All colours are authored estimates. References inform tone and structure only.
"""
import bpy
from core import rgb
from materials import new

def ramp(nt,x,y,label,feed,stops):
    n=new(nt,'ValToRGB',x,y,label);c=n.color_ramp
    for j,(position,v) in enumerate(stops):
        a=c.elements[j] if j<2 else c.elements.new(position)
        a.position=position
        a.color=rgb(v) if isinstance(v,str) else (v,v,v,1)
    nt.links.new(feed,n.inputs[0])
    return n.outputs[0]

def noise(nt,x,y,label,feed,scale,detail,rough,distort=0):
    n=new(nt,'TexNoise',x,y,label)
    for k,v in [('Scale',scale),('Detail',detail),('Roughness',rough),('Distortion',distort)]:
        n.inputs[k].default_value=v
    nt.links.new(feed,n.inputs[0])
    return n.outputs[0]

def tint(nt,x,y,label,a,b,factor=1.0):
    n=new(nt,'MixRGB',x,y,label)
    n.blend_type='MULTIPLY'
    n.inputs[0].default_value=factor
    nt.links.new(a,n.inputs[1]);nt.links.new(b,n.inputs[2])
    return n.outputs[0]

def road():
    # R825_016 / R824_013, P057b, P059f. Large fields of warm and cool
    # aggregate over continuous fine structure, avoiding seams and UV repeats.
    mat=bpy.data.materials['道路']
    nt=mat.node_tree;wire=nt.links.new;s=nt.nodes.get('Principled BSDF')
    base=s.inputs[0].links[0].from_socket
    s.location=(643,220);nt.nodes.get('Material Output').location=(987,234)
    p=new(nt,'NewGeometry',-1133,743,'路面 · 米').outputs['Position']
    slow=noise(nt,-837,783,'磨耗 · 大尺度',p,.493,5.7,.657,.13)
    wear=ramp(nt,-533,754,'骨料明暗',slow,[(.25,.634),(.412,.816),(.534,1.062),(.701,1.292)])
    rough=ramp(nt,-537,1062,'明暗与粗糙度',slow,[(.223,.452),(.479,.622),(.72,.794)])
    wire(rough,s.inputs['Roughness'])
    dry=noise(nt,-807,-350,'细砂',p,92,2.62,.624)
    grit=ramp(nt,-528,-371,'浅色砾粒',dry,[(.227,.47),(.478,.837),(.559,1.167),(.763,2.481)])
    grain=tint(nt,7,307,'老化',base,wear)
    wire(tint(nt,257,250,'沥青和骨料',grain,grit,.677),s.inputs[0])
    # Some mottling remains where a paint band has worn thin.
    for name in ('道黄','斑马线白'):
        s=bpy.data.materials[name];nt=s.node_tree;wire=nt.links.new
        b=nt.nodes.get('Principled BSDF')
        v=b.inputs[0];orig=tuple(v.default_value)
        src=v.links[0].from_socket if v.is_linked else None
        b.location=(488,181);nt.nodes.get('Material Output').location=(872,151)
        if src is None:
            n=new(nt,'RGB',-258,198,'道漆');n.outputs[0].default_value=orig
            src=n.outputs[0]
        p=new(nt,'NewGeometry',-916,-410,'路面 · 米').outputs['Position']
        wear=noise(nt,-688,-392,'漆面剥蚀',p,7.78,4.72,.729,.46)
        weight=ramp(nt,-381,-398,'车辙与砂砾',wear,[(.307,.168),(.378,.473),(.452,.858),(.582,1.021),(.673,1.075)])
        wire(tint(nt,122,43,'露底',src,weight),v)

def bark():
    # R825_016. Pale lenticels are interspersed with darker bark scars.
    nt=bpy.data.materials['杨干'].node_tree
    wire=nt.links.new;pr=nt.nodes.get('Principled BSDF')
    u=next(n for n in nt.nodes if n.type=='VECT_MATH')
    u.inputs[1].default_value=(2.062,2.062,1.174)
    n=next(n for n in nt.nodes if n.type=='TEX_NOISE')
    n.inputs['Distortion'].default_value=.324
    n.inputs['Scale'].default_value=3.08
    c=next(n for n in nt.nodes if n.type=='VALTORGB').color_ramp
    for a,h in zip(c.elements,['292729','393636','7c766b','a4a298','b3b3a9','d2d0be']):a.color=rgb(h)
    v=pr.inputs[0].links[0].from_socket
    pr.location=(534,264);nt.nodes.get('Material Output').location=(894,270)
    tex=new(nt,'NewGeometry',-1131,758,'树皮 · 米')
    sc=new(nt,'VectorMath',-933,777,'横向皮孔');sc.operation='MULTIPLY'
    sc.inputs[1].default_value=(1.66,1.66,5.16)
    wire(tex.outputs['Position'],sc.inputs[0])
    s=noise(nt,-719,781,'层纹',sc.outputs[0],9.53,4.36,.691)
    hi=ramp(nt,-389,745,'树皮细纹',s,[(.225,.636),(.389,.826),(.579,1.131),(.614,1.661)])
    b=tint(nt,151,488,'浅纹',v,hi,.838)
    wire(b,pr.inputs[0])
    w=bpy.data.materials['石灰浆'].node_tree
    c=next(n for n in w.nodes if n.type=='VALTORGB').color_ramp
    for a,x,h in zip(c.elements,[.201,.329,.365,.431,.484,.635],
                      ['726457','998d79','bbb7a9','c7c5b9','d7d7ce','f6f6f0']):
        a.position=x;a.color=rgb(h)

def build():
    road()
    bark()
