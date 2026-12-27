"""Check the as-built camera and surface proximity to the 39 R302 control points.

These points are estimates supplied to the model at calibration, not necessarily
vertices. A nearby surface might belong to a different detail of the same group.
No automatic shifting, re-fitting or nearest-corner selection is applied.
"""
import csv,sys,math
from pathlib import Path
from mathutils import Vector
import bpy
from bpy_extras.object_utils import world_to_camera_view

sys.dont_write_bytecode=True
src=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(src))
import calibration as ca
from survey import footprints as fp

ids=[229]*7+[447]*5+[301]*3+[1035]*2+[380]*3+[296]*3+[229,229,'冬旭像',301]+[378]*3+[295]*5+[1035]+['弧形东门']*3
out=Path(sys.argv[sys.argv.index('--')+1])
if out.exists():raise FileExistsError(out)
out.parent.mkdir(parents=True,exist_ok=True)
bpy.context.window.scene=scene=next(s for s in bpy.data.scenes if s.name.startswith('02 · '))
scene.camera=cam=next(o for o in scene.objects if o.name.startswith('R302 · ') and o.type=='CAMERA')
scene.frame_set(3210)
bpy.context.view_layer.update()
layer=bpy.context.view_layer.layer_collection
dg=bpy.context.evaluated_depsgraph_get()
assert math.dist(cam.matrix_world.translation,ca.location)<.0001
assert abs(cam.data.lens-ca.lens)<.0001
assert cam.data.sensor_fit=='HORIZONTAL' and cam.data.sensor_width==36.
assert max(abs(cam.matrix_world[r][c]-ca.basis[r][c])for c in range(3)for r in range(3))<.00001
s=scene.render
assert s.resolution_x*9==16*s.resolution_y and s.pixel_aspect_x==s.pixel_aspect_y
site={int(i): r for i,r in fp.read_data('site.json').items()}
ms,_=fp.groups(layer,{str(site[j][0]):j for j in fp.CAMPUS})
def find(j):
    if j=='冬旭像':
        return [o for o in fp.visible(layer)if o.name.startswith('冬旭 · 白石纪念像')and o.type=='MESH']
    return [o for objects in ms[j].values()for o in objects]

def group(items):
    if not items:raise RuntimeError('missing group')
    for obj in items:
        ob=obj.evaluated_get(dg)
        if not len(ob.data.polygons):continue
        coords=fp.world_box(ob)
        yield ob,Vector(coords.min(axis=0)),Vector(coords.max(axis=0))
by={j:list(group(find(j)))for j in set(ids)}

def on_mesh(p,j):
    # For each object the candidate is its closest point in local space.
    # Compare positions in world space. Under nonuniform scaling this
    # procedure can only give an upper bound on the closest distance.
    def lower(record):
        obj,lo,hi=record
        return math.sqrt(sum(max(0,a-u,u-b)**2 for u,a,b in zip(p,lo,hi)))
    best=float('inf')
    for item in sorted(by[j],key=lower):
        if lower(item)>best+.005:break
        obj=item[0]
        tr=obj.matrix_world
        ok,q,_,poly=obj.closest_point_on_mesh(tr.inverted()@p)
        if not ok:continue
        q=tr@q
        dist=(q-p).length
        if dist<best:hit=(dist,obj.name,poly,q);best=dist
    if not math.isfinite(best):raise ValueError(j)
    return hit
def image(p):
    vec=world_to_camera_view(scene,cam,p)
    assert vec.z>0
    return (vec.x*ca.W,(1-vec.y)*ca.W*9/16+ca.H/2-ca.W*9/32)
def read(r,prefix):
    return [float(r[prefix+k])for k in 'xyz']
def rounded(*values):return [round(float(x),5)for x in values]
with (ca.DATA/'aerial.tsv').open(encoding='utf8')as f:rows=list(csv.DictReader(f,delimiter='\t'))
assert len(rows)==len(ids)
outrows=[]
for i,(r,k) in enumerate(zip(rows,ids),1):
    assert int(r['id'])==i
    pick=[float(r['pixel_'+a]) for a in 'uv']
    pt=Vector(read(r,''));p0=Vector(read(r,'before_'))
    u,v=image(pt)
    gap,ob,face,q=on_mesh(pt,k)
    dev=math.dist((u,v),ca.project(read(r,'')))
    assert dev<.01,dev
    outrows.append([i,r['landmark'],'门01' if k=='弧形东门'else k,*rounded(*pick,*image(p0),u,v,dev,gap),ob,face,*rounded(*q,*image(q))])
with out.open('w',encoding='utf8',newline='')as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n')
    w.writerow('序号 地点 核验组 航片u 航片v 初始u 初始v 校准u 校准v 摄影机复算差px 同组表面距离上限m 对象 面号 表面x 表面y 表面z 表面u 表面v'.split())
    w.writerows(outrows)
print('CONTROL',len(outrows),'camera agreement px',max(s[9]for s in outrows),
      'max candidate surface distance m',max(s[10]for s in outrows),flush=True)
