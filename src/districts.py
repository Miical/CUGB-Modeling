"""A second scale of light variation for the westward view.
Keep variations attached to the geometry through a camera move. No noise
is evaluated in screen space. Only the artificial light is affected.
"""
from core import *
from materials import new
def texture(m,office=False):
    tree=m.node_tree;wire=tree.links.new
    bs=tree.nodes['Principled BSDF']
    # Existing window index already snaps to the exact elevation and bay.
    index=next(n for n in tree.nodes if n.type=='TEX_WHITE_NOISE')
    pos=next(n for n in tree.nodes if n.type=='NEW_GEOMETRY')
    window=tree.nodes['薄暮开窗']
    lit=window.inputs[0].links[0].from_socket
    def mul(x,y,a,b,label):
        n=new(tree,'Math',x,y,label);n.operation='MULTIPLY'
        wire(a,n.inputs[0]);wire(b,n.inputs[1]);return n.outputs[0]
    def remap(x,y,feed,low,high,v0,v1,label):
        n=new(tree,'MapRange',x,y,label);n.clamp=True
        for i,t in enumerate((low,high,v0,v1),1):n.inputs[i].default_value=t
        wire(feed,n.inputs[0]);return n.outputs[0]
    row=new(tree,'SeparateColor',308,-303,'户间差异')
    wire(index.outputs['Color'],row.inputs[0])
    levels=remap(540,-293,row.outputs[1],.048,.992,.091,1.172,'室内亮度')
    # Soft horizontal bands describe occupancy differences between levels.
    p=new(tree,'VectorMath',-101,-645,'街区与楼层');p.operation='MULTIPLY'
    p.inputs[1].default_value=(.014,.014,.047 if office else .012)
    wire(pos.outputs['Position'],p.inputs[0])
    n=new(tree,'TexNoise',155,-654,'片区')
    wire(p.outputs[0],n.inputs['Vector'])
    n.inputs['Scale'].default_value=1.;n.inputs['Detail'].default_value=1.12
    n.inputs['Roughness'].default_value=.392
    blocks=remap(411,-682,n.outputs[0],.293,.689,.092,1.34,'楼群亮度')
    variation=mul(772,-307,levels,blocks,'室内与楼群')
    window.location=(1170,20)
    bs.location=(1450,365)
    tree.nodes['Material Output'].location=(1770,350)
    wire(mul(955,45,lit,variation,'城市窗灯'),window.inputs[0])
    # Cool offices, mixed warm and white light in apartments.
    c=new(tree,'MixRGB',962,-415,'窗内色温')
    c.inputs[1].default_value=rgb('ffd097' if not office else 'ffddb5')
    c.inputs[2].default_value=rgb('daebfa')
    wire(row.outputs[2],c.inputs[0])
    wire(c.outputs[0],bs.inputs['Emission Color'])

def halfshade(m,amount):
    # Additional spill reaches the next group of lamps. Keep road colour
    # independent of how bright the faintest distant pools are.
    nt=m.node_tree
    a=next(n for n in nt.nodes if n.label=='路灯下的明暗').color_ramp
    a.elements[0].color=(amount,amount,amount,1)
    a.elements[1].color=(.279,.279,.279,1)
