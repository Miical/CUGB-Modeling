"""Render existing Blender animation without loading any project modules.

Use after loading the project in background mode. Frame ranges are inclusive.
Example flags after -- : /path/to/output 144 100 1:8 144 145
"""
import argparse
from pathlib import Path
import json,sys,time,os
import bpy

def log(*items):
    print('TOUR',*items,flush=True)

def device(kind,settings):
    if kind=='CPU':
        settings.device='CPU'
        settings.denoising_use_gpu=False
        return
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type=kind
    p.refresh_devices()
    for d in p.devices:d.use=d.type==kind
    live=[d.name for d in p.devices if d.use]
    if not live:raise RuntimeError('No '+kind+' device found')
    log('device',kind,*live)
    settings.device='GPU'
    settings.denoising_use_gpu=True

def parse_frames(frames):
    for token in frames:
        if ':' not in token:
            yield int(token)
            continue
        start,end,*step=map(int,token.split(':'))
        yield from range(start,end+1,*step)

def hold_constants(s,first,last):
    """Skip redundant scene uploads in one constant-light shot.
    This changes only the in-memory render copy. Controllers of people,
    water, cameras, titles and traffic remain live. Inspect the actual
    curve keys before removing any animation from a data block.
    """
    s.frame_set(first)
    pad=max(.25,s.render.motion_blur_shutter if s.render.use_motion_blur else 0.)
    def held(curve):
        keys=curve.keyframe_points
        if not keys or curve.modifiers:return False
        # Only inspect the interval covered by this shutter range. A curve
        # may be held for the whole day and linear during the final sunset.
        # Never discard an animated channel that reaches into this take.
        before=None
        for pt in keys:
            if pt.co.x<=first-pad:
                before=pt
            elif pt.co.x<last+pad:
                return False
            else:
                return (curve.extrapolation=='CONSTANT' if before is None
                        else before.interpolation=='CONSTANT')
        return curve.extrapolation=='CONSTANT'
    count=0
    controlled=('晨光 · 东南','夕光 · 西南','云影 · 光隙','晨霭 · 雨后')
    for owner in [s.world,*bpy.data.lights,*(o for o in s.objects if o.name in controlled),
                  s.world.node_tree,*(m.node_tree for m in bpy.data.materials if m.use_nodes)]:
        ad=owner.animation_data
        if not ad or not ad.action or ad.drivers or ad.nla_tracks:continue
        curves=[fc for l in ad.action.layers for strip in l.strips for bag in strip.channelbags
                   if bag.slot==ad.action_slot for fc in bag.fcurves]
        if curves and all(held(fc) for fc in curves):
            count+=len(curves)
            owner.animation_data_clear()
    log('unchanging light channels',count)
    bpy.context.view_layer.update()

def run():
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    p.add_argument('samples',type=int)
    p.add_argument('scale',type=int)
    p.add_argument('frames',nargs='+')
    p.add_argument('--scene',type=int,default=1,choices=(1,2,3))
    p.add_argument('--camera',help='e.g. A01, B02 or R302')
    p.add_argument('--device',default='OPTIX',choices=('OPTIX','CUDA','CPU'))
    p.add_argument('--adaptive',default=0,type=float)
    p.add_argument('--batch',action='store_true',help='Render consecutive frames from a single shot as an animation')
    p.add_argument('--prefix',default='')
    p.add_argument('--hold',action='store_true',help='In memory, skip re-evaluation of unchanging lamp controllers')
    p.add_argument('--clean',action='store_true',help='Skip title/credits in the rendered copy')
    p.add_argument('--sharp',action='store_true',help='Disable motion blur in this copy')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    s=next(s for s in bpy.data.scenes if s.name.startswith(f'{args.scene:02d} · '))
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    markers=sorted(s.timeline_markers,key=lambda x:x.frame)
    assert bool(markers)==(args.scene==1)
    if args.camera:
        assert not markers,'Use scene 2 or 3 for stills'
        s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(args.camera+' · '))
    if args.clean:
        for node in s.node_tree.nodes:
            if node.get('字幕'):node.mute=True
    r=s.render;c=s.cycles
    device(args.device,c)
    c.use_adaptive_sampling=args.adaptive>0
    if args.adaptive:
        c.adaptive_threshold=args.adaptive
        c.adaptive_min_samples=min(32,args.samples)
    c.samples=args.samples
    c.use_denoising=True
    c.denoiser='OPENIMAGEDENOISE'
    r.use_persistent_data=True
    if args.sharp:r.use_motion_blur=False
    r.resolution_percentage=args.scale
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.compression=12
    log('scene',s.name,'samples',c.samples,'scale',args.scale,'motion',r.use_motion_blur)
    frames=list(parse_frames(args.frames))
    if args.hold:hold_constants(s,min(frames),max(frames))
    if args.batch and len(frames)>1 and frames==list(range(frames[0],frames[-1]+1)):
        # Reuse the evaluated view layer across a contiguous interval. Never
        # carry a camera over a cut. Save each validated frame separately.
        first,last=frames[0],frames[-1]
        assert s.frame_start<=first<last<=s.frame_end and s.frame_step==1
        assert not any(first<m.frame<=last for m in markers)
        s.frame_start=first;s.frame_end=last
        s.frame_set(first)
        cam=s.camera
        if markers:assert cam==next(m.camera for m in reversed(markers) if m.frame<=first)
        r.use_file_extension=True
        r.filepath=str(out/('.'+args.prefix+'####'))
        completed=[]
        checkpoint=[time.monotonic()]
        def finished(scene,*args):
            f=scene.frame_current
            assert f==first+len(completed) and scene.camera==cam
            path=out/(args_pfx+format(f,'04d')+'.png')
            path.with_name('.'+path.name).replace(path)
            completed.append(f)
            now=time.monotonic()
            log('DONE',f,round(now-checkpoint[0],3),cam.name)
            checkpoint[0]=now
        args_pfx=args.prefix
        log('sequence',first,last,cam.name,round(s.view_settings.exposure,4))
        bpy.app.handlers.render_write.append(finished)
        try:
            bpy.ops.render.render(animation=True,scene=s.name)
        finally:
            bpy.app.handlers.render_write.remove(finished)
        assert completed==frames
        return
    for frame in frames:
        t=time.monotonic()
        assert s.frame_start<=frame<=s.frame_end
        s.frame_set(frame)
        cam=s.camera
        if markers:
            expect=next(m.camera for m in reversed(markers) if m.frame<=frame)
            assert cam==expect,(frame,cam.name,expect.name)
        name=f'{args.prefix}{frame:04d}.png'
        final=out/name
        tmp=out/('.'+name)
        r.filepath=str(tmp)
        log('begin',frame,cam.name,round(s.view_settings.exposure,4))
        bpy.ops.render.render(write_still=True,scene=s.name)
        assert s.camera==cam,(frame,cam.name,s.camera.name)
        tmp.replace(final)
        log('DONE',frame,round(time.monotonic()-t,3),cam.name)

if __name__=='__main__':
    run()
