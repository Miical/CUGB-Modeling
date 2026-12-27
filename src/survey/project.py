"""Audit a reopened 4.5 file. Requires only Blender and the spline table.

Pass -- <output directory> [--inputs] after the script name. --inputs also
matches packed resources with the accompanying distribution. No file is saved
to the scene. Reports are generated in the specified output directory.
"""
from pathlib import Path
from collections import Counter
import argparse, hashlib, sys, math, json
import bpy
import numpy as np
from mathutils import Vector

SRC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SRC))
sys.dont_write_bytecode = True
from itinerary import takes


def camera_error(cam, shot):
    """Compare XYZ and *view directions* on a 1/4-frame grid, incl. shutter."""
    action=cam.animation_data.action
    channels={(fc.data_path,fc.array_index):fc for fc in action.fcurves}
    keys=[channels[path,i] for path,n in [('location',3),('rotation_quaternion',4)]
          for i in range(n)]
    assert cam.rotation_mode=='QUATERNION' and not cam.constraints and not cam.parent
    assert len({len(fc.keyframe_points) for fc in keys})==1
    max_view=max_xyz=max_roll=max_dev=0.
    count=0
    for relative in np.arange(-.5,shot.length-.25,.25):
        point,target=shot.at(float(relative)/(shot.length-1))
        should=np.subtract(target,point)
        should=should/np.linalg.norm(should)
        raw=np.array([fc.evaluate(shot.start+relative) for fc in keys])
        distance=np.linalg.norm(raw[:3]-point)
        w,x,y,z=raw[3:]/np.linalg.norm(raw[3:])
        # Camera aims along its local -Z. Measure deviation from the specified right-axis bank.
        actual=(-2*(x*z+w*y),2*(w*x-y*z),2*(x*x+y*y)-1)
        angle=math.degrees(2*math.asin(min(1.,.5*np.linalg.norm(should-actual))))
        import southflight
        programmed=southflight.roll(float(relative)) if shot.code=='gates' else 0.
        vertical=2*(x*z-w*y)
        expected=math.sin(programmed)*math.hypot(should[0],should[1])
        roll=math.degrees(math.asin(min(1.,abs(vertical-expected))))
        max_dev=max(max_dev,roll)
        assert distance<.004 and angle<.005 and roll<.005, (cam.name,relative,distance,angle,roll)
        max_view=max(angle,max_view)
        max_xyz=max(float(distance),max_xyz)
        max_roll=max(max_roll,math.degrees(math.asin(min(1.,abs(vertical)))))
        count+=1
    return dict(samples=count,keys_per_channel=len(keys[0].keyframe_points),
                max_position_mm=round(max_xyz*1000,6),max_angle_degrees=round(max_view,7),
                max_bank_error_degrees=round(max_dev,7),max_right_axis_tilt_degrees=round(max_roll,7))


def check_markers(s):
    markers=sorted(s.timeline_markers,key=lambda o:o.frame)
    assert len(markers)==len(takes)
    assert (s.frame_start,s.frame_end,s.frame_step)==(1,takes[-1].end,1)
    assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1920,1080,100)
    assert s.render.fps==24 and s.render.fps_base==1
    assert s.render.use_motion_blur and s.render.engine=='CYCLES'
    assert len({m.camera for m in markers})==len(takes)
    result={}
    for i,(t,m) in enumerate(zip(takes,markers),1):
        c=m.camera
        assert c.get('分镜')==t.code and c==s.objects.get(c.name) and m.frame==t.start
        assert c.get('入点')==t.start and c.get('出点')==t.end
        assert abs(c.data.lens-t.lens)<.0001 and c.data.type=='PERSP'
        if t.code in ('route','letter'):
            assert c.data.clip_start<=.001 and c.data.dof.use_dof and c.data.clip_end<7
        assert t.start==(takes[i-2].end+1 if i>1 else 1)
        mid=(t.start+t.end)//2
        still=next(o for o in s.objects if o.name.startswith(f'A{i:02d} · ') and o.type=='CAMERA')
        assert still['建议帧']==mid and abs(still.data.lens-t.lens)<.0001
        assert (still.location-Vector(t.at(.5)[0])).length<.001
        for f in (t.start,mid,t.end):
            s.frame_set(f)
            assert s.camera==c,(f,c.name,s.camera.name)
            eye,aim=t.at((f-t.start)/(t.length-1))
            view=c.matrix_world.to_quaternion()@Vector((0,0,-1))
            assert (c.matrix_world.translation-Vector(eye)).length<.004
            assert (view-(Vector(aim)-Vector(eye)).normalized()).length<.0001
        result[t.code]=dict(frame_in=t.start,frame_out=t.end,marker=m.name,**camera_error(c,t))
    return result


def resources(db,inputs):
    # Check resources as loaded in memory. bpy.path.abspath() is not used
    # here; a successful check must not depend on resolving saved paths.
    items={}
    assert not db.libraries and not db.sounds and not db.movieclips and not db.cache_files
    assert all(not t.use_module for t in db.texts)
    for pool in [db.fonts,db.images]:
        for block in pool:
            name=block.filepath
            if not name or name.startswith('<'):continue
            assert name.startswith('//data/') and '..' not in Path(name).parts
            packed=block.packed_file
            assert packed and packed.size>0,(name,block.name)
            sha=hashlib.sha256(packed.data).hexdigest()
            if inputs:
                assert sha==hashlib.sha256((SRC.parent/name[2:]).read_bytes()).hexdigest(),name
            items[name]=dict(name=block.name,bytes=packed.size,sha256=sha)
    assert items and len(items)==len(set(items))
    return items


def run():
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    p.add_argument('--inputs',action='store_true')
    opts=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    dest=opts.out
    dest.mkdir(parents=True,exist_ok=True)
    db=bpy.data
    assert len(db.scenes)==3
    s,second,third=sorted(db.scenes,key=lambda a:a.name)
    assert s==bpy.context.scene and s.camera==min(s.timeline_markers,key=lambda x:x.frame).camera
    assert all(not t.timeline_markers and not t.render.use_motion_blur for t in (second,third))
    entry=next(i for i,t in enumerate(takes,1) if t.code=='threshold')
    assert second.camera.name.startswith(f'A{entry:02d} · ') and third.camera.name.startswith('B01 · ')
    assert all(set(t.objects)==set(s.objects) for t in (second,third))
    assert all(f'B{i:02d}' in {o.name.split(' ')[0] for o in s.objects
                                if o.type=='CAMERA' and o.data.type=='ORTHO'} for i in range(1,5))
    assert all(k in db.texts for k in ('00 · 使用说明','01 · 分镜表','02 · 地理数据与字体'))
    result=dict(blender=bpy.app.version_string,bytes=Path(db.filepath).stat().st_size,
                objects=len(s.objects),types=Counter(o.type for o in s.objects),
                collections=len(db.collections),groups={k.name:len(k.all_objects) for k in s.collection.children},
                scenes={k.name:[len(k.objects),k.camera.name,len(k.timeline_markers)] for k in db.scenes},
                frame_count=s.frame_end,cycles_samples=s.cycles.samples,shutter=round(s.render.motion_blur_shutter,4),
                packed=resources(db,opts.inputs),checked_against_disk=opts.inputs)
    assert sorted(k.split(' ')[0] for k in result['groups'])==[f'{i:02}' for i in range(15)],result['groups']
    result['blocks']={k:len(getattr(db,k)) for k in
                      ['actions','materials','lights','meshes','cameras','curves','shape_keys','texts','node_groups']}
    result['motion']=dict(animated_objects=sum(bool(o.animation_data and o.animation_data.action) for o in s.objects),
                          shape_key_actions=sum(bool(k.animation_data and k.animation_data.action) for k in db.shape_keys))
    result["motion"]["nla_objects"]=sum(bool(o.animation_data and o.animation_data.nla_tracks) for o in s.objects)
    result["motion"]["nla_shape_keys"]=sum(bool(k.animation_data and k.animation_data.nla_tracks) for k in db.shape_keys)
    result['mesh']={}
    for k in ('vertices','polygons'):
        result['mesh']['unique_'+k]=sum(len(getattr(m,k)) for m in db.meshes)
        result['mesh']['per_object_'+k]=sum(len(getattr(o.data,k)) for o in s.objects if o.type=='MESH')
    with (dest/'glyphs.tsv').open('w',encoding='utf8') as f:
        for o in sorted(s.objects,key=lambda x:x.name):
            if o.type=='FONT':
                print(o.data.font.name,o.data.body.replace('\n',''),sep='\t',file=f)
    result['shots']=check_markers(s)
    (dest/'project.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('PROJECT PASS',result['objects'],result['mesh'],len(result['packed']),len(result['shots']),flush=True)


if __name__=='__main__':
    run()
