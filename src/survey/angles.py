"""Extra architectural views of groups which have partial coverage in the film.

Use --library to create a single Blender collection for File > Append.
Use --out on an open CUGB-Campus.blend to render the observations. The
additional cameras are linked to scene 02 only, never saved in the campus.
No changes to building meshes, tree visibility, sunlight or the film edit.
"""
from pathlib import Path
import argparse,json,bpy,sys,time,os
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'src'))
sys.dont_write_bytecode=True
from render import device
from cugb_meta import AUTHOR,credit

def add(rows):
    db=bpy.data
    col=db.collections.new('补充视角 · 院落与楼群')
    credit(col)
    cameras={}
    for key,(eye,aim,mm,frame,ids,name,note) in rows.items():
        data=db.cameras.new(key+' · '+name)
        data.lens=mm
        data.sensor_width=36.
        data.sensor_fit='HORIZONTAL'
        data.clip_start=.075
        data.clip_end=65000
        data.display_size=1.25
        camera=db.objects.new(data.name,data)
        credit(camera)
        col.objects.link(camera)
        camera.location=Vector(eye)
        camera.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        camera['建议帧']=frame
        camera['说明']=note
        camera['核对组号']=ids
        camera['地点']=name
        cameras[key]=camera
    return col,cameras

def verify(src,rows):
    with bpy.data.libraries.load(str(src),link=False)as (data,dst):
        assert len(data.collections)==1 and len(data.cameras)==len(rows)
        assert not data.scenes and not data.meshes
        dst.collections=list(data.collections)
    group=dst.collections[0]
    assert group['author']==AUTHOR
    for cam in group.objects:
        assert cam['作者']==AUTHOR
        key=cam.name.split()[0]
        eye,aim,mm,f,ids,title,text=rows[key]
        assert cam.type=='CAMERA' and not cam.animation_data
        assert cam['建议帧']==f and cam['核对组号']==ids and cam['说明']==text
        assert (Vector(eye)-cam.location).length<.0001 and abs(cam.data.lens-mm)<.0001
        ray=cam.rotation_euler.to_matrix()@Vector((0,0,-1))
        assert (ray-(Vector(aim)-Vector(eye)).normalized()).length<.00001
    print('VIEW LIBRARY',len(group.objects),'OK',flush=True)

def main(d):
    rows=json.loads(d.input.read_text(encoding='utf8'))
    if d.verify:
        verify(d.verify.resolve(),rows)
        return
    col,cams=add(rows)
    if d.library:
        lib=d.library.resolve()
        if lib.exists() or lib.suffix!='.blend':raise ValueError(lib)
        lib.parent.mkdir(exist_ok=True,parents=True)
        bpy.data.libraries.write(str(lib),{col},fake_user=True,compress=True)
        print('VIEW LIBRARY',lib.name,lib.stat().st_size,flush=True)
    if not d.out:return
    s=next(s for s in bpy.data.scenes if s.name.startswith('02 · '))
    bpy.context.window.scene=s
    s.collection.children.link(col)
    r=s.render;c=s.cycles
    assert not s.timeline_markers and not r.use_motion_blur
    assert (r.resolution_x,r.resolution_y)==(1920,1080)
    assert not r.use_border and r.pixel_aspect_x==r.pixel_aspect_y
    device(d.device,c)
    c.use_adaptive_sampling=True
    c.adaptive_threshold=d.adaptive
    c.adaptive_min_samples=min(d.samples,32)
    c.samples=d.samples;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
    r.use_persistent_data=True;r.resolution_percentage=d.scale
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=18
    out=d.out.resolve();out.mkdir(exist_ok=True,parents=True)
    for k in d.only or cams:
        target=out/(k+'.png')
        if target.exists()and not d.replace:raise FileExistsError(target)
        tmp=target.with_suffix('.tmp.png')
        r.filepath=str(tmp)
        cam=cams[k]
        s.camera=cam;s.frame_set(cam['建议帧'])
        bpy.context.view_layer.update()
        assert s.camera==cam and s.frame_start<=s.frame_current<=s.frame_end
        t=time.monotonic()
        bpy.ops.render.render(write_still=True,scene=s.name)
        tmp.replace(target)
        print('ANGLE',k,cam['地点'],s.frame_current,round(time.monotonic()-t,2),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,default=root/'data/angles.json')
    p.add_argument('--library',type=Path)
    p.add_argument('--verify',type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--replace',action='store_true')
    p.add_argument('--only',nargs='+')
    p.add_argument('--device',choices=['OPTIX','CUDA','CPU'],default='OPTIX')
    p.add_argument('--samples',type=int,default=512)
    p.add_argument('--adaptive',type=float,default=.008)
    p.add_argument('--scale',type=int,default=100)
    opt=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not(opt.library or opt.verify or opt.out):p.error('Use --out, --library or --verify')
    main(opt)
