"""Compute thin-layer scattering from the reopened campus and saved cameras.

RAYS=/absolute/path/air.so THREADS=12 blender -b --disable-autoexec CUGB-Campus.blend \
    -P src/post/airpass.py -- /path/to/new-pass [--shots 4 5 6 ...]
Compile aerial.cpp as a shared object. These maps can be recreated; never
required to open the scenes. Static approximation except for the rear tracking
shot in the avenue, where the animated cyclists clip the path to the sunlit air.
"""
from pathlib import Path
import argparse,ctypes as ct,json,sys,time,zlib,hashlib,collections
import bpy,numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from survey import sight
from itinerary import takes
from mathutils import Vector
WIDTH=416
HEIGHT=WIDTH*9//16
OMIT={1,2,3,22,23,24,25,33,34,36,40,43,59,60,66}
def cyclists(s,f):
    s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    tris=[]
    for src in bpy.data.collections['摇篮路 · 骑行'].all_objects:
        if src.type!='MESH' or not src.visible_camera:continue
        ob=src.evaluated_get(dg)
        if ob.hide_render or min(map(abs,ob.matrix_world.to_scale()))<1e-7:continue
        me=ob.data
        if not me.polygons:continue
        co=np.empty((len(me.vertices),3),np.float32)
        me.vertices.foreach_get('co',co.ravel())
        idx=np.empty((len(me.loop_triangles),3),np.int32)
        me.loop_triangles.foreach_get('vertices',idx.ravel())
        m=np.asarray(ob.matrix_world,dtype=np.float32)
        # Match the current steer, pedal phase and shape keys in world space.
        world=co@m[:3,:3].T+m[:3,3]
        tris.append(world[idx])
    return np.ascontiguousarray(np.concatenate(tris),dtype=np.float32)
def work():
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    p.add_argument('--camera-only',action='store_true')
    p.add_argument('--shots',nargs='+',type=int)
    p.add_argument('--samples',nargs='+',type=int,help='actual frames to study separately')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    out=a.out
    cache=collections.defaultdict(list)
    start=time.monotonic()
    take_number={t.code:i for i,t in enumerate(takes,1)}
    for c,f,view in sight.frames():
        i=take_number[c]
        if a.samples and f not in a.samples:continue
        if a.shots and i not in a.shots:continue
        if i in OMIT:continue
        view[2:]*=sight.w/WIDTH
        cache[i].append((f,view))
    for i,listed in cache.items():
        (out/f'{i:03}-rays.json').write_text(json.dumps({f:view.tolist() for f,view in listed})+'\n')
    if a.camera_only:
        print('RAYS',len(cache),'shots')
        return
    lib=sight.passer;lib.sunlight.argtypes=[ct.c_void_p];lib.sunlight.restype=None
    lib.daylight.argtypes=[ct.c_void_p,ct.c_int,ct.c_int,ct.c_void_p];lib.daylight.restype=None
    lib.update_foreground.argtypes=[ct.c_void_p,ct.c_int];lib.update_foreground.restype=None
    sight.install()
    buf=np.empty((HEIGHT,WIDTH,4),np.uint8)
    last=None
    for i,listed in cache.items():
        f0=listed[0][0]
        t=takes[i-1]
        s=sight.s
        s.frame_set(t.start)
        sun=max((s.objects[k] for k in ('晨光 · 东南','夕光 · 西南')),key=lambda o:o.data.energy)
        vec=np.array(sun.location.normalized(),np.float32)
        if last is None or not np.array_equal(last,vec):
            lib.sunlight(vec.ctypes.data)
            last=vec
        seq=[]
        for f,view in listed:
            if t.code=='poplar':
                tris=cyclists(s,f)
                lib.update_foreground(tris.ctypes.data,len(tris))
            lib.daylight(view.ctypes.data,WIDTH,HEIGHT,buf.ctypes.data)
            data=zlib.compress(buf,level=2)
            file=out/f'{f:04}.air'
            file.write_bytes(data)
            seq.append([f,hashlib.sha256(data).hexdigest()])
        report=dict(shot=i,code=t.code,light=sun.name,direction=vec.tolist(),
            units='metres',width=WIDTH,height=HEIGHT,frames=seq)
        if t.code=='poplar':
            lib.update_foreground(None,0)
            report['animated_visibility']='摇篮路 · 骑行'
        (out/f'{i:03}.json').write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n')
        print('AERIAL',i,t.code,sun.name,len(listed),round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':work()
