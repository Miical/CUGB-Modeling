"""Folded poplar leaves for the canopy lift from Yaolan Road.

The outline, position on the short shoot and midrib coordinates are part
of the mesh. No texture, scattering add-on or render-time subdivision.
"""
import numpy as np
from materials import new

# Short stalk, rounded lobes, recurved shoulder and pointed apex, in
# units of half-width and length. Two slightly dissimilar half-blades.
outer=((.032,.102,.171),(.58,.139,-.221),(.896,.241,-.425),
       (1.,.386,-.203),(.885,.553,-.105),(.622,.683,.194),(.196,.897,.156))
coords=[(0.,0.)]+[(x,y)for x,y,_ in outer]+[(-x,y)for x,y,_ in outer]+[(0.,1.),(0.,.649),(0.,.294)]
halves=np.asarray([(0,1,2,3,4,5,6,7,15,16,17),(0,17,16,15,14,13,12,11,10,9,8)],dtype=np.int32)
def contour(base,edge,long,fold,tip):
    n=len(base)
    # Independent of the botanical seed. Refining a leaf must not move a
    # branch, a tree pit or any part of the campus cast.
    g=np.random.default_rng(36789)
    def roll(lo,hi):return g.uniform(lo,hi,(n,1)).astype(np.float32)
    offset=fold*roll(.664,1.073)
    pts=[base]
    for s in (1,-1):
        turn=roll(-.068,.076)
        width=roll(.894,1.025)
        f=roll(.672,1.143)
        for x,y,z in outer:
            pts.append(base+long*(y+x*turn)+edge*(x*s*width)+offset*(f*z+roll(-.109,.109)))
    pts.extend((tip+offset*.176,base+long*.649+offset*.855,base+long*.294+offset*.821))
    vs=np.stack(pts,axis=1).reshape(-1,3)
    fs=(np.arange(n,dtype=np.int32).reshape(-1,1,1)*len(pts)+halves).reshape(-1,halves.shape[1])
    return vs,fs
def veins(me,start):
    count=len(me.vertices)-start
    assert count%len(coords)==0
    xyz=np.zeros((len(me.vertices),3),np.float32)
    xyz[start:,:2]=np.tile(np.asarray(coords,np.float32),(count//len(coords),1))
    xyz[start:,2]=1.
    attr=me.attributes.new('杨叶 · 叶脉','FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',xyz.ravel())
def pigment(nt):
    # Gentle broad falloff at the central seam, with a finer highlight.
    # The coordinate on a coarse tree is zero. Keep the original colour.
    wire=nt.links.new
    tint=next(n for n in nt.nodes if n.label=='叶色 · 株间')
    destinations=[link.to_socket for link in tint.outputs[0].links]
    p=new(nt,'Attribute',-1501,34,'折面局部坐标');p.attribute_name='杨叶 · 叶脉'
    a=new(nt,'SeparateXYZ',-1298,-17)
    wire(p.outputs['Vector'],a.inputs[0])
    d=new(nt,'Math',-1097,-27);d.operation='ABSOLUTE'
    wire(a.outputs[0],d.inputs[0])
    c=new(nt,'ValToRGB',-865,-83,'中脉与薄叶缘')
    wire(d.outputs[0],c.inputs[0])
    first,last=c.color_ramp.elements
    first.position=.008;first.color=(1.77,1.708,1.236,1.)
    last.position=.931;last.color=(1.141,1.13,1.124,1.)
    c.color_ramp.elements.new(.042).color=(1.023,1.039,.995,1)
    c.color_ramp.elements.new(.469).color=(.865,.935,.914,1)
    blend=new(nt,'MixRGB',-562,30,'透光的叶缘')
    blend.blend_type='MULTIPLY'
    wire(a.outputs[2],blend.inputs[0])
    wire(tint.outputs[0],blend.inputs[1]);wire(c.outputs[0],blend.inputs[2])
    for target in destinations:wire(blend.outputs[0],target)
