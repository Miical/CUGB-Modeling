"""Distant city light falloff for the aerials. Reuse the OSM road network.
Illuminance and operating windows are artistic estimates, not traffic data.
"""
from core import *
from materials import mat,new
KEY='外街 · 夜间反光'
def surface():
    # Low-resolution lanes outside the grounds already have planar geometry.
    # Pool the reflected light on that surface. No displaced point sprites.
    for code,warm,tint in [
         (0,'fac17d','fad9a4'),(1,'ffac57','ffdca3'),(2,'f3b158','deebf5')]:
        k=KEY+str(code)
        m=mats[k]=mats['楼道'].copy()
        m.name=k
        m.cycles.emission_sampling='NONE'
        nt=m.node_tree
        bs=nt.nodes['Principled BSDF']
        bs.location=(490,289)
        nt.nodes['Material Output'].location=(815,310)
        wire=nt.links.new
        pos=new(nt,'NewGeometry',-1237,-321)
        n=new(nt,'TexNoise',-973,-211,'路面反射')
        n.inputs['Scale'].default_value=.033
        n.inputs['Detail'].default_value=2.21
        n.inputs['Roughness'].default_value=.47
        wire(pos.outputs[0],n.inputs['Vector'])
        remap=new(nt,'ValToRGB',-647,-47,'路灯下的明暗')
        a=remap.color_ramp
        a.interpolation='EASE'
        a.elements[0].position=.27
        a.elements[0].color=(.018,.018,.018,1.)
        a.elements[1].position=.693
        a.elements[1].color=(1.,1.,1.,1.)
        a.elements.new(.502).color=(.116,.116,.116,1.)
        wire(n.outputs[0],remap.inputs[0])
        b=new(nt,'MixRGB',-229,-13,'光池')
        b.blend_type='MULTIPLY'
        b.inputs[0].default_value=1.
        b.inputs[1].default_value=rgb(warm)
        wire(remap.outputs[0],b.inputs[2])
        wire(b.outputs[0],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=0.

def pavement(i,t,w):
    if t=='water':return '河面'
    return KEY+str(2 if w>=12 or t in ('motorway','trunk') else 1 if w>=7.932 else 0)

def feather(tree,source,r,x,y,title):
    f=tree.nodes.new('CompositorNodeBlur')
    f.location=(x,y);f.filter_type='GAUSS'
    f.label=title
    f.inputs['Size'].default_value=(r,r)
    tree.links.new(source,f.inputs['Image'])
    return f.outputs[0]

def belt(tree,depth,image):
    """Layer the far urban plain over the near foot of the foothills.
    Fade in across the far district, then out before the distant ridges.
    """
    def ramp(a,b,x,y,title):
        n=tree.nodes.new('CompositorNodeMapRange')
        n.location=x,y
        n.label=title;n.use_clamp=True
        tree.links.new(depth,n.inputs[0])
        for j,val in enumerate(((a,b,0.,1.) if a<b else (b,a,1.,0.))):n.inputs[j+1].default_value=val
        return n.outputs[0]
    up=ramp(4163,7654,-387,-538,'城区尾端')
    down=ramp(18634,9186,-387,-807,'西山山麓')
    product=tree.nodes.new('CompositorNodeMath')
    product.location=-81,-537;product.operation='MULTIPLY'
    product.label='远景层次'
    tree.links.new(up,product.inputs[0]);tree.links.new(down,product.inputs[1])
    level=tree.nodes.new('CompositorNodeMath')
    level.location=187,-513;level.operation='MULTIPLY'
    level.inputs[1].default_value=.397
    surface=tree.nodes.new('CompositorNodeMath')
    surface.location=(83,-795);surface.operation='MULTIPLY'
    valid=tree.nodes.new('CompositorNodeMath')
    valid.operation='LESS_THAN';valid.inputs[1].default_value=19864
    valid.location=(-262,-1116)
    tree.links.new(depth,valid.inputs[0])
    tree.links.new(valid.outputs[0],surface.inputs[0]);tree.links.new(product.outputs[0],surface.inputs[1])
    tree.links.new(surface.outputs[0],level.inputs[0])
    soft=tree.nodes.new('CompositorNodeMixRGB')
    soft.location=946,226;soft.name='山脚 · 空气色';soft.label=soft.name
    soft.inputs[2].default_value=(.593,.823,1.143,1.)
    # Filter only the masks derived from the single sample depth pass.
    tree.links.new(feather(tree,level.outputs[0],2.85,426,-522,'远景深度采样'),soft.inputs[0])
    tree.links.new(image,soft.inputs[1])
    return soft.outputs[0]

def adjust(tree,params,frame=None):
    sky=tree.nodes['山脚 · 空气色'].inputs[2]
    day=(.449,.712,1.134)
    dusk=(.527,.356,.389)
    night=(.041,.078,.143)
    sky.default_value=(*(mix(mix(a,b,params['copper']),c,params['cobalt'])
                       for a,b,c in zip(day,dusk,night)),1.)
    if params['after']:
        # Local haze in the band between the plain and the first ridge,
        # in the same linear colour space as the two animated sky maps.
        u=clamp((params['value']-.787)/.11)
        sky.default_value=(*(a+b*u for a,b in zip(sky.default_value,(.078,.055,.038))),1.)
    if params['morning']:sky.default_value=(.412,.506,.841,1.)
    if frame is not None:sky.keyframe_insert('default_value',frame=frame)

def tones():
    import districts
    for i,spill in enumerate((.03,.058,.095)):
        if KEY+str(i) in mats:districts.halfshade(mats[KEY+str(i)],spill)
    # R708: pale office lights and dormitory rooms mixed with domestic warmth.
    for prefix in ('亮','邻窗'):
        for i,h in enumerate(('d7e6ee','fad5a0','dfe7d5','ffe5be')):
            m=mats.get(prefix+str(i))
            if m is None:continue
            m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=rgb(h)
    for i in range(8):
        m=mats.get('远景楼面 '+str(i))
        if m is None:continue
        districts.texture(m,i>=5)
