"""Coverage of on-campus architectural groups vs the actual film.
Mesh ID ray tests. See comments on caveats, in particular groups with landscape.
"""
from pathlib import Path
import bpy,numpy as np,ctypes as ct,json,sys,time,os,csv
def log(*a):print('SIGHT',*a,flush=True)
src=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(src));sys.dont_write_bytecode=True
from survey import footprints as fp
from itinerary import takes
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]);out.mkdir(exist_ok=True,parents=True)
w=int(os.getenv('WIDTH',352));h=w*9//16
s=next(s for s in bpy.data.scenes if s.name.startswith('01 · '))
bpy.context.window.scene=s
s.frame_set(next(t.start for t in takes if t.code=='threshold'))
layer=bpy.context.view_layer
site={int(i): r for i,r in fp.read_data('site.json').items()}
ids={str(site[j][0]):j for j in fp.CAMPUS}
ms,_=fp.groups(layer.layer_collection,ids)
codes={j:str(j) for j in fp.CAMPUS}
codes.update({n:f'门{i:02d}'for i,n in enumerate(fp.GATES,1)})
codes.update({n:f'补{i:02d}'for i,n in enumerate(fp.EXTRA,1)})
label=['-']+list(codes.values())
def owners():
    for j,roots in ms.items():
        if j not in codes:continue
        for g in roots.values():
            for o in g:yield o,label.index(codes[j])
owned=dict(owners())
passer=ct.CDLL(str(Path(os.environ['RAYS']).resolve()))
ptr=ct.c_void_p
passer.mesh.argtypes=[ptr,ptr,ct.c_int]
passer.object.argtypes=[ct.c_int,ct.c_int,ptr,ptr]
passer.idmap.argtypes=[ptr,ct.c_int,ct.c_int,ptr]
_ready=False
def install():
    global _ready
    if _ready:return
    # Static mesh geometry only. Ignore travelling figures, extra sheds without
    # assigned roots, and geometry set to camera-invisible. All fixed foreground
    # plants cast silhouettes. Treat thin transparent surfaces as opaque.
    geos={};num=0;n=0
    now=time.monotonic()
    for o in dict.fromkeys(fp.visible(layer.layer_collection)):
        if o.type!='MESH' or not o.visible_camera or not o.data.polygons:continue
        if not o in owned and (o.animation_data or o.parent and o.parent.animation_data):continue
        if o.name.startswith(('云影 ·','晨霭 ·','晨雾 ·')):continue
        me=o.data
        if me not in geos:
            xyz=np.empty((len(me.vertices),3),np.float32)
            me.vertices.foreach_get('co',xyz.ravel())
            tri=np.empty((len(me.loop_triangles),3),np.int32)
            me.loop_triangles.foreach_get('vertices',tri.ravel())
            if not len(tri):continue
            n+=len(tri)
            geos[me]=passer.mesh(xyz.ctypes.data,tri.ctypes.data,len(tri))
        i=o.matrix_world.inverted_safe()
        a=np.array([*np.asarray(i)[:3,:3],i.translation[:]],np.float32)
        b=fp.world_box(o)
        box=np.array([b.min(0)-.003,b.max(0)+.003],np.float32)
        num=passer.object(geos[me],owned.get(o,0),a.ctypes.data,box.ctypes.data)+1
    log('mesh',len(geos),'instances',num,'tagged',len(owned),'roots',len(ms),'tris',n,'time',round(time.monotonic()-now,2))
    passer.build(int(os.getenv('THREADS',12)))
    _ready=True
    log('built',round(time.monotonic()-now,2))
from mathutils import Vector as V,Quaternion
buf=np.empty((h,w),np.int16)
def data(a,b,l):
    front=(V(b)-V(a)).normalized();right=front.cross(V((0,0,1))).normalized();up=right.cross(front)
    scale=36./w/l
    return np.array([V(a),front,right*scale,up*scale],np.float32)
def run(file,obs,imgs=False):
    if not _ready:raise RuntimeError('Call sight.install() before tracing a view')
    if imgs:(out/file).mkdir(exist_ok=True)
    now=time.monotonic()
    with (out/(file+'.tsv')).open('w') as f:
        t=csv.writer(f,delimiter='\t',lineterminator='\n')
        t.writerow('镜头 帧号 序号 画幅占比‰ 近竖面‰ xmin ymin xmax ymax 均x 均y'.split())
        for j,(name,fr,view) in enumerate(obs):
            passer.idmap(view.ctypes.data,w,h,buf.ctypes.data)
            total=np.bincount(abs(buf.ravel()))
            if imgs:np.savez_compressed(out/file/(str(fr)+'.npz'),ids=buf)
            for i,c in enumerate(total):
                if not i or c<3:continue
                y,x=np.nonzero(abs(buf)==i)
                t.writerow([name,fr,label[i],round(1000*c/(w*h),4),round(1000*(buf==i).sum()/(w*h),4),
                    int(x.min()),int(y.min()),int(x.max()),int(y.max()),round(x.mean(),2),round(y.mean(),2)])
            if j%60==0:log('scanned',j,name,fr,round(time.monotonic()-now,2));f.flush()
    log('finish',file,j+1,'images',round(time.monotonic()-now,2))
def frames():
    # Read the saved curves instead of relying on planned knots. The film
    # uses unparented, fixed-lens cameras and no aiming constraints.
    markers={m.frame:m.camera for m in s.timeline_markers}
    camera_log=[]
    for t in takes:
        if t.code in ('letter','room','ocular','stage','polar','route','fossil'):continue
        cam=markers[t.start]
        assert not cam.parent and not cam.constraints and cam.get('分镜')==t.code
        assert cam.rotation_mode=='QUATERNION' and cam.data.sensor_fit=='HORIZONTAL'
        assert cam.data.shift_x==cam.data.shift_y==0 and abs(cam.data.sensor_width-36.)<1e-4
        keys={(fc.data_path,fc.array_index):fc for fc in cam.animation_data.action.fcurves}
        def current(key,count,f):
            return [keys[key,j].evaluate(f)for j in range(count)]
        maximum=offset=0.
        scale=cam.data.sensor_width/w/cam.data.lens
        for fr in np.unique(np.linspace(t.start,t.end,max(5,round(t.length/float(os.getenv('STEP',9)))+1)).round().astype(int)):
            f=int(fr)
            origin=V(current('location',3,f))
            q=Quaternion(current('rotation_quaternion',4,f)).normalized()
            axis=q@V((0,0,-1))
            view=np.array([origin,axis,q@V((scale,0,0)),q@V((0,scale,0))],np.float32)
            eye,target=map(V,t.at((fr-t.start)/(t.length-1)))
            offset=max(offset,(origin-eye).length)
            maximum=max(maximum,(axis-(target-eye).normalized()).length/scale)
            yield t.code,f,view
        camera_log.append((t.code,t.start,t.end,cam.name,round(offset,7),round(maximum,6)))
    with (out/'cameras.tsv').open('w')as f:
        t=csv.writer(f,delimiter='\t',lineterminator='\n')
        t.writerow('机位 首帧 末帧 已保存摄影机 最大偏移_m 中心射线最大差_px'.split())
        t.writerows(camera_log)
def extra(p):
    return ((k,k,data(*v[:3])) for k,v in json.load(p.open()).items())
def orthographic():
    if not _ready:raise RuntimeError('Call sight.install() before tracing the plan')
    plan=next(ob for ob in s.objects if ob.name.startswith('B01 · ') and ob.type=='CAMERA')
    target=next(t for t in bpy.data.scenes if t.name.startswith('03 · '))
    r=target.render
    assert target.camera==plan and plan.data.type=='ORTHO'
    assert r.resolution_percentage==100 and r.pixel_aspect_x==r.pixel_aspect_y and plan.data.shift_x==plan.data.shift_y==0
    W,H=r.resolution_x,r.resolution_y
    assert W>H and plan.data.sensor_fit=='HORIZONTAL'
    pixel=plan.data.ortho_scale/W
    rot=plan.matrix_world.to_quaternion()
    view=np.array([plan.matrix_world.translation,rot@V((0,0,-1)),rot@V((pixel,0,0)),rot@V((0,pixel,0))],np.float32)
    ids=np.empty((H,W),np.int16)
    passer.orthomap.argtypes=[ptr,ct.c_int,ct.c_int,ptr]
    passer.orthomap.restype=None
    passer.orthomap(view.ctypes.data,W,H,ids.ctypes.data)
    np.savez_compressed(out/'B01.npz',ids=ids,view=view)
    log('B01',W,H,'pixel_m',pixel,'roof groups',len(np.unique(abs(ids)))-1)

if __name__=='__main__':
    install()
    (out/'labels.json').write_text(json.dumps(dict(shape=[h,w],groups=label),ensure_ascii=False))
    orthographic()
    if os.getenv('PLAN_ONLY')!='1':
        run('shots',frames(),True)
    for p in args[1:]:
        path=Path(p)
        run(path.stem,extra(path))
