"""Fingerprint marker cameras of an open project, or regenerate their curves in an empty scene.

In Blender, pass -- OUT.json after this script. Without a loaded project,
--src can point to an alternative source tree with its own ../data. Requires
only the camera build, no rendering. No project files are saved here.
"""
from pathlib import Path
import argparse,hashlib,json,sys
import bpy
sys.dont_write_bytecode=True

def digest(a):
    raw=json.dumps(a,allow_nan=False,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf8')
    return hashlib.sha256(raw).hexdigest()

def curves(o):
    ad=o.animation_data
    if not ad:return {}
    assert not ad.drivers and not ad.nla_tracks
    if not ad.action:return {}
    out={}
    for layer in ad.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                if bag.slot!=ad.action_slot:continue
                for fc in bag.fcurves:
                    key=fc.data_path+'['+str(fc.array_index)+']'
                    assert not fc.mute and not fc.modifiers and not fc.sampled_points and key not in out
                    out[key]=[fc.extrapolation,[[p.interpolation,p.handle_left_type,p.handle_right_type,
                            *p.co,*p.handle_left,*p.handle_right]for p in fc.keyframe_points]]
    return out

def identity(o,offset=0):
    c=o.data
    assert o.rotation_mode=='QUATERNION' and not o.parent and not o.constraints
    assert c.dof.focus_object is None and tuple(o.scale)==(1,1,1)
    motion=curves(o);lens=curves(c)
    # Verification of a reused shot. The handles are absolute frame
    # numbers too. Only move the comparison clock, never edit the project.
    if offset:
        for block in (motion,lens):
            for _,keys in block.values():
                for row in keys:
                    for idx in (3,5,7):row[idx]-=offset
    assert set(motion)=={f'{s}[{i}]'for s,n in [('location',3),('rotation_quaternion',4)]for i in range(n)}
    optics={}
    for k in ['type','lens','sensor_fit','sensor_width','sensor_height','shift_x','shift_y',
              'clip_start','clip_end','dof.use_dof','dof.focus_distance','dof.aperture_fstop',
              'dof.aperture_blades','dof.aperture_rotation','dof.aperture_ratio']:
        if k+'[0]'not in lens:optics[k]=c.path_resolve(k)
    def stat(ch):return sum(len(points)for _,points in ch.values())
    return dict(camera=o.name,position_keys=stat(motion),lens_keys=stat(lens),
                pose=digest(motion),focus=digest(lens),fixed=digest(optics),
                fields=sorted(lens),properties=optics)

def collect():
    args=argparse.ArgumentParser()
    args.add_argument('out',type=Path)
    args.add_argument('--src',type=Path,default=Path(__file__).resolve().parents[1])
    args.add_argument('--previous-cut',action='store_true',
                      help='Compare 59–67 to their original production times before the long south-gate shot.')
    cfg=args.parse_args(sys.argv[sys.argv.index('--')+1:])
    if bpy.data.filepath:
        s=next(q for q in bpy.data.scenes if q.name.startswith('01 · '))
        mode='project'
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sys.path.insert(0,str(cfg.src.resolve()))
        import film
        film.cameras(None)
        s=film.scene
        mode='camera_build'
    m=sorted(s.timeline_markers,key=lambda x:x.frame)
    assert m and all(o.camera for o in m)and len({o.frame for o in m})==len(m)
    record=[]
    for k,o in enumerate(m,1):
        delta=408 if cfg.previous_cut and k>=59 else 0
        record.append(dict(shot=k,start=o.frame-delta,**identity(o.camera,delta)))
    data=dict(mode=mode,blender=bpy.app.version_string,first=s.frame_start,last=s.frame_end,fps=s.render.fps,
              scope='Object position and quaternion keys, optical keys, unanimated optical properties',
              shots=record)
    cfg.out.parent.mkdir(parents=True,exist_ok=True)
    cfg.out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('CAMERA PASS',mode,len(record),sum(t['position_keys']+t['lens_keys']for t in record),flush=True)
if __name__=='__main__':collect()
