"""Render the isolated collections with original surfaces and a separate studio rig.

Use Blender 4.5 background and a local collection file from blocks.py.
Camera azimuth is measured east from campus south. No turntable transform
is applied to the imported geometry. Objects retain their campus locations.
A neutral ground and a soft sun are used here only, never in the motion picture.
"""
import sys,math,argparse,bpy
from pathlib import Path
from mathutils import Vector
import numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from survey.footprints import world_box

POSE={
    '门01':(68,26),'门02':(205,18),'门03':(154,22),'门04':(203,21),'门05':(-67,20),'门06':(28,20),
    '229':(68,26),'301':(34,21),'293':(-52,22),'294':(25,23),'231':(55,26),'232':(-32,25),
    '233':(-31,23),'412':(-52,28),'300':(-29,26),'228':(49,28),'1035':(54,18),
    '295':(-34,31),'296':(150,26),'378':(-29,34),'1815':(25,39),'1279':(-24,43),
    '补12':(20,23),'补03':(43,17),'补10':(29,21),'补01':(-35,22),'1670':(151,21),
    '1664':(110,23),'1665':(-46,27),'1668':(20,24),
    '444':(54,23),'380':(-26,24),'688':(-28,25),'698':(-38,26),'1664':(35,29)}

def new(col,data,name):
    ob=bpy.data.objects.new(name,data)
    col.objects.link(ob)
    return ob

def layout(scene):
    rig=bpy.data.collections.new('Studio')
    scene.collection.children.link(rig)
    cam=scene.camera=new(scene.collection,bpy.data.cameras.new('Axonometric'),'Axonometric')
    cam.data.type='ORTHO'
    cam.data.clip_end=4000.
    sun=new(rig,bpy.data.lights.new('Studio sun','SUN'),'Studio sun')
    sun.data.energy=5.1
    sun.data.angle=math.radians(8.)
    sun.data.color=1,.85,.65
    mesh=bpy.data.meshes.new('Base')
    mesh.from_pydata([(-1600,-1600,0),(1600,-1600,0),(1600,1600,0),(-1600,1600,0)],[],[(0,1,2,3)])
    base=new(rig,mesh,'Base')
    matte=bpy.data.materials.new('Matte')
    matte.diffuse_color=(.20,.244,.244,1)
    matte.use_nodes=True
    matte.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=matte.diffuse_color
    matte.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.95
    # A cool graduated studio sweep solely on the temporary ground plane.
    # None of the architectural materials in the collection library change.
    nt=matte.node_tree
    uv=nt.nodes.new('ShaderNodeTexCoord')
    axes=nt.nodes.new('ShaderNodeSeparateXYZ')
    tint=nt.nodes.new('ShaderNodeValToRGB')
    stops=tint.color_ramp.elements
    stops[0].color=(.225,.316,.355,1)
    stops[1].color=(.63,.692,.676,1)
    tint.color_ramp.interpolation='EASE'
    nt.links.new(uv.outputs['Window'],axes.inputs[0])
    nt.links.new(axes.outputs['Y'],tint.inputs[0])
    nt.links.new(tint.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    mesh.materials.append(matte)
    world=scene.world=bpy.data.worlds.new('Studio')
    world.use_nodes=True
    bg=world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.66,.8,1.,1.)
    bg.inputs[1].default_value=.80
    return cam,sun,base

def direction(az,alt):
    a,b=map(math.radians,(az,alt))
    return Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))

def frame(scene,group,cam,sun,base):
    key=group['组号']
    geo=[o for o in group.objects if o.type=='MESH' and o.visible_camera]
    bb=np.concatenate([world_box(o)for o in geo])
    low,high=bb.min(0),bb.max(0)
    w,d,height=high-low
    az,alt=POSE.get(key,((31 if w>d else 59),25))
    src=direction(az,alt)
    cam.rotation_euler=(-src).to_track_quat('-Z','Y').to_euler()
    sun.rotation_euler=(-direction(az-49,49)).to_track_quat('-Z','Y').to_euler()
    mat=cam.rotation_euler.to_matrix()
    # Find the silhouette bounds on projected vertices, retaining the
    # perspective-independent offset of fonts and trim with a margin.
    R=np.asarray(mat)
    values={}
    l,h=np.full(2,np.inf),np.full(2,-np.inf)
    for o in geo:
        if o.data not in values:
            xyz=np.empty((len(o.data.vertices),3),np.float32)
            o.data.vertices.foreach_get('co',xyz.ravel())
            values[o.data]=xyz
        tr=np.asarray(o.matrix_world)
        m=values[o.data]@(tr[:3,:3].T@R[:,:2])+tr[:3,3]@R[:,:2]
        l=np.minimum(l,m.min(0));h=np.maximum(h,m.max(0))
    u,v=(l+h)*.5
    z=((high+low)*.5)@R[:,2]
    cam.location=mat@Vector((float(u),float(v),float(z)+700.))
    cam.data.ortho_scale=float(max(h-l))*1.157
    base.location.z=float(low[2])-.01
    bpy.context.view_layer.update()
    print('POSE',key,az,alt,round(cam.data.ortho_scale,4),min(low[2],0),flush=True)

def main(o):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    cam,sun,base=layout(s)
    s.render.engine='CYCLES'
    c=s.cycles
    c.device='CPU'
    c.samples=o.samples
    c.use_adaptive_sampling=True;c.adaptive_threshold=.016;c.adaptive_min_samples=min(16,o.samples)
    c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=4
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
    c.denoising_use_gpu=False
    r=s.render
    r.resolution_percentage=100;r.resolution_x=r.resolution_y=o.width
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8';r.image_settings.compression=40
    r.use_persistent_data=True
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.frame_end=5874
    s.frame_set(3210)
    if o.ordinary_pages:
        from survey.cpu_pages import standard_pages
        standard_pages(s)
    with bpy.data.libraries.load(str(o.lib.resolve()),link=False)as (src,dst):
        dst.collections=[q for q in src.collections if not o.only or q.split()[1]in o.only]
    groups=dst.collections
    if o.only:assert {x['组号']for x in groups}==set(o.only)
    else:assert len(groups)==90
    o.out.mkdir(exist_ok=True,parents=True)
    for g in sorted(groups,key=lambda x:x.name):
        key=g['组号']
        target=(o.out/(key+'.png')).resolve()
        if target.exists():
            if o.resume:continue
            raise FileExistsError(target)
        s.collection.children.link(g)
        s.frame_set(3210)
        bpy.context.view_layer.update()
        frame(s,g,cam,sun,base)
        temp=target.with_name('.'+target.name)
        r.filepath=str(temp)
        if bpy.ops.render.render(write_still=True,scene=s.name)!={'FINISHED'}:raise RuntimeError(key)
        temp.replace(target)
        print('PLATE',key,target.stat().st_size,flush=True)
        s.collection.children.unlink(g)
    print('DONE',len(groups),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('lib',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--only',nargs='+')
    p.add_argument('--width',type=int,default=512)
    p.add_argument('--samples',type=int,default=96)
    p.add_argument('--ordinary-pages',action='store_true')
    p.add_argument('--resume',action='store_true')
    main(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
