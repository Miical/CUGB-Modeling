"""Optional ordinary-page probe for this project's offline CPU render.

For the Blender 4.5.9 Linux bundle only. Use INSTEAD of -P src/render.py
with the same arguments, including --device CPU. No system configuration
or installation changes. No output from the tiny empty warmup is saved.
The setting is process-local and may stop applying if Cycles replaces the
render device. Normal OptiX rendering does not use any of this code.

References:
  https://github.com/RenderKit/embree/blob/master/doc/src/api.md
  https://github.com/RenderKit/embree/blob/v4.4.0/common/sys/alloc.cpp
  https://github.com/RenderKit/embree/blob/v4.4.0/include/embree4/rtcore_device.h
  https://github.com/blender/blender/blob/v4.5.9/intern/cycles/device/cpu/device_impl.cpp
"""
from pathlib import Path
import argparse,ctypes,hashlib,sys
import bpy

def standard_pages(scene):
    # Use only the same libembree4 loaded with the official Linux binary.
    lib=Path(bpy.app.binary_path).resolve().parent/'lib'/'libembree4.so.4'
    if not lib.is_file():raise FileNotFoundError(lib)
    import os
    rtc=ctypes.CDLL(str(lib),mode=os.RTLD_NOLOAD)
    rtc.rtcNewDevice.argtypes=[ctypes.c_char_p]
    rtc.rtcNewDevice.restype=ctypes.c_void_p
    rtc.rtcReleaseDevice.argtypes=[ctypes.c_void_p]
    rtc.rtcReleaseDevice.restype=None
    rtc.rtcGetDeviceProperty.argtypes=[ctypes.c_void_p,ctypes.c_int]
    rtc.rtcGetDeviceProperty.restype=ctypes.c_ssize_t

    # First let Cycles create a persistent CPU session. Skip all geometry
    # on this prepass so an unsupported large-page request never arises.
    r=scene.render;c=scene.cycles
    state=r.resolution_percentage,c.samples,c.use_denoising,c.use_adaptive_sampling,r.use_compositing
    flags=[(x,x.hide_render)for x in scene.collection.children]
    assert flags and scene.camera and not [x for x in scene.collection.objects if x.type!='CAMERA']
    r.use_persistent_data=True
    c.device='CPU'
    c.denoising_use_gpu=False
    try:
        for x,_ in flags:x.hide_render=True
        r.resolution_percentage=2
        c.samples=1;c.use_denoising=False;c.use_adaptive_sampling=False
        r.use_compositing=False
        if bpy.ops.render.render(scene=scene.name)!={'FINISHED'}:
            raise RuntimeError('CPU warmup failed')
    finally:
        for x,flag in flags:x.hide_render=flag
        r.resolution_percentage,c.samples,c.use_denoising,c.use_adaptive_sampling,r.use_compositing=state
        bpy.context.view_layer.update()
    assert all(x.hide_render==flag for x,flag in flags)

    # The Linux Embree included here initializes its page policy inside
    # rtcNewDevice. This second device is only used to select normal pages
    # for the remaining allocations of the same running process.
    dev=rtc.rtcNewDevice(b'hugepages=0,verbose=0')
    if not dev:raise RuntimeError('Embree device creation failed')
    try:
        version=rtc.rtcGetDeviceProperty(dev,0)   # RTC_DEVICE_PROPERTY_VERSION
        if not 40000<=version<50000:raise RuntimeError(version)
    finally:
        rtc.rtcReleaseDevice(dev)
    print('CPU PROBE','libembree version',version,'sha256',hashlib.sha256(lib.read_bytes()).hexdigest(),
          'hugepages=0','collections restored',len(flags),flush=True)

if __name__=='__main__':
    if sys.platform!='linux' or tuple(bpy.app.version)!=(4,5,9) or not bpy.app.background:
        raise RuntimeError('Use only with the Linux background build of Blender 4.5.9')
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    import render
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--scene',type=int,choices=(1,2,3),default=1)
    parser.add_argument('--device',choices=['CPU'],required=True)
    args,_=parser.parse_known_args(sys.argv[sys.argv.index('--')+1:])
    s=next(q for q in bpy.data.scenes if q.name.startswith(f'{args.scene:02d} · '))
    bpy.context.window.scene=s
    standard_pages(s)
    render.run()
