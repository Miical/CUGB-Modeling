"""Far ridges sampled from SRTM/Skadi at their true horizontal range.

In local coordinates the skyline extends many kilometres. The collection is
excluded from shadows, diffuse and transmission rays. It uses a distant-haze
material instead of enlarging the atmospheric volume around the campus.
"""
import gzip
from core import *
from materials import new

def build():
    d=json.loads(gzip.decompress((DATA/'relief.json.gz').read_bytes()))
    r=np.asarray(d['radii'],dtype=np.float32)
    n=d['sectors']
    k=len(r)
    angles=np.arange(n,dtype=np.float32)*tau/n
    coords=np.empty((k,n,3),np.float32)
    coords[:,:,0]=r[:,None]*np.cos(angles);coords[:,:,1]=r[:,None]*np.sin(angles)
    coords[:,:,2]=d['z']
    ns=np.arange(n*(k-1),dtype=np.int32).reshape(k-1,n)
    nn=np.roll(ns,-1,axis=1)
    faces=np.stack([ns,ns+n,nn+n,nn],axis=-1).ravel()
    obname='西山与北山 · 高程采样'
    me=DB.meshes.new(obname)
    me.vertices.add(n*k)
    me.vertices.foreach_set('co',coords.ravel())
    me.loops.add(len(faces));me.loops.foreach_set('vertex_index',faces)
    me.polygons.add(len(faces)//4)
    me.polygons.foreach_set('loop_start',np.arange(0,len(faces),4,dtype=np.int32))
    me.polygons.foreach_set('use_smooth',np.ones(len(faces)//4,np.bool_))
    me.update(calc_edges=True)
    collection('11 · 城市背景/北京西山 · SRTM')
    o=obj(obname,me)
    o['来源']='SRTM data courtesy of the U.S. Geological Survey. Mapzen Terrain Tiles / Skadi.'
    o['说明']='半径 6.25–54.10 km 高程抽稀；参考面 55 m，曲率及远雾近似。'
    o.visible_diffuse=False;o.visible_shadow=False;o.visible_transmission=False;o.visible_volume_scatter=False
    ma=mats[obname]=DB.materials.new(obname)
    ma.diffuse_color=(.25,.327,.46,1);ma.use_nodes=True
    ma.cycles.emission_sampling='NONE'
    me.materials.append(ma)
    nt=ma.node_tree;nt.nodes.clear();link=nt.links.new
    at=new(nt,'CameraData',-781,326)
    dist=new(nt,'MapRange',-506,322)
    dist.inputs[1].default_value=12500
    dist.inputs[2].default_value=43600
    link(at.outputs['View Distance'],dist.inputs[0])
    sun=new(nt,'NewGeometry',-823,-199)
    dot=new(nt,'VectorMath',-548,-119);dot.operation='DOT_PRODUCT'
    dot.inputs[1].default_value=(.722,-.647,.561)
    link(sun.outputs[1],dot.inputs[0])
    light=new(nt,'Math',-309,-47);light.operation='MULTIPLY_ADD'
    link(dot.outputs['Value'],light.inputs[0])
    light.inputs[1].default_value=.551;light.inputs[2].default_value=.635
    dusk=new(nt,'MixRGB',51,251,'西山 · 日暮');dusk.name='西山 · 日暮'
    for i,(near,far) in enumerate([((.082,.176,.339,1),(.426,.749,1.33,1)),
                                  ((.049,.059,.123,1),(.26,.196,.221,1))]):
        m=new(nt,'MixRGB',-226,506-i*231)
        m.inputs[1].default_value=near;m.inputs[2].default_value=far
        link(dist.outputs[0],m.inputs[0]);link(m.outputs[0],dusk.inputs[i+1])
    emit=new(nt,'Emission',314,222)
    link(dusk.outputs[0],emit.inputs[0])
    link(emit.outputs[0],new(nt,'OutputMaterial',518,213).inputs[0])
    tree=nt
    link=tree.links.new
    # The lower slopes receive more scattered light through intervening air.
    sep=new(tree,'SeparateXYZ',-568,-339)
    link(sun.outputs['Position'],sep.inputs[0])
    high=new(tree,'MapRange',-335,-361,'山麓薄雾')
    for i,v in enumerate((79.,410.,.081,.0),1):high.inputs[i].default_value=v
    link(sep.outputs['Z'],high.inputs[0])
    tex=new(tree,'TexNoise',-606,-651,'林影')
    tex.inputs['Scale'].default_value=.00314
    tex.inputs['Detail'].default_value=4.
    tex.inputs['Roughness'].default_value=.661
    link(sun.outputs['Position'],tex.inputs[0])
    u=new(tree,'Math',-104,-398)
    u.operation='MULTIPLY_ADD'
    u.inputs[1].default_value=.539;u.inputs[2].default_value=.724
    link(tex.outputs['Fac'],u.inputs[0])
    v=new(tree,'Math',92,-112)
    v.operation='MULTIPLY_ADD'
    link(light.outputs[0],v.inputs[0]);link(u.outputs[0],v.inputs[1]);link(high.outputs[0],v.inputs[2])
    link(v.outputs[0],emit.inputs[1])
