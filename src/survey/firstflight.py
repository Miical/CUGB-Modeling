"""The four camera markers span a single move. Audit both sides of every join.

Use with Blender --disable-autoexec, opening the film scene, then -- report.json.
The continuous camera is checked without evaluating a frame handler.
"""
import sys,math,json,bpy
from pathlib import Path
from mathutils import Vector,Quaternion
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import film,firstlight
s=bpy.context.scene
out=Path(sys.argv[sys.argv.index('--')+1])
cameras=[m.camera for m in sorted(s.timeline_markers,key=lambda a:a.frame)[:4]]
assert tuple(o['分镜']for o in cameras)==firstlight.CODES
assert len(set(o.data.lens for o in cameras))==1
def register(o):
    fcs={(f.data_path,f.array_index):f for q in [o,o.data]for f in film.curves(q)}
    def pose(t):
        def val(k,j=0):return fcs[k,j].evaluate(t)
        xyz=Vector(tuple(val('location',j)for j in range(3)))
        aim=Quaternion(tuple(val('rotation_quaternion',j)for j in range(4))).normalized()
        return (xyz,aim,val('dof.focus_distance'),val('dof.aperture_fstop'))
    return pose
poses=list(map(register,cameras))
report=[]
for i,f in enumerate((72.5,140.5,169.5)):
    joins=[]
    for dt in (-.497,-.25,0.,.25,.497):
        a,b=(q(f+dt) for q in poses[i:i+2])
        err=(a[0]-b[0]).length
        ray=(a[1]@Vector((0,0,-1))-b[1]@Vector((0,0,-1))).length
        # Focus distance disagreement in pixels of geometric defocus,
        # using the 36 mm horizontal gate and the thinner of the two stops.
        z1,z2=a[2],b[2];lens=firstlight.MM*.001
        spread=(lens*lens/min(a[3],b[3]))*abs(1/z1-1/z2)*1920/.036
        assert err<.0001 and ray<1.e-5 and spread<.025,(f,dt,err,ray,spread)
        joins.append({'time':f+dt,'centre_error_m':err,'ray_vector_error':ray,
                      'focus_1_m':z1,'focus_2_m':z2,'stop_1':a[3],'stop_2':b[3],
                      'defocus_difference_px':spread})
    report.append(joins)
sil=[]
for f in range(1,62):
    s.frame_set(f)
    ob=bpy.data.objects['晨露 · 叶尖']
    p=ob.matrix_world.translation
    q=world_to_camera_view(s,s.camera,p)
    if f<56:assert 0<q.x<1 and 0<q.y<1 and q.z>s.camera.data.clip_start
    sil.append(dict(frame=f,centre_px=[round(q.x*1920,3),round((1-q.y)*1080,3)],depth_m=q.z))
probe=[]
for f in (1,55,71,72,73,75,85,86,87,116,117,118,140,141,169,170,244,332,333,420,5290):
    s.frame_set(f)
    dawn=s.world.node_tree.nodes['破晓 · 银杏'].inputs[0].default_value
    group=bpy.data.collections['一叶 · 银杏'].all_objects
    count=sum(1 for o in group if o.type!='EMPTY'and not o.hide_render)
    assert (count==0)==(f>332) and dawn==float(f<=332),(f,count,dawn)
    probe.append(dict(frame=f,dawn=dawn,active_objects=count))
out.write_text(json.dumps(dict(joins=report,drop=sil,visibility=probe),indent=2,ensure_ascii=False)+'\n')
print('First light',len(report),'joins',len(sil),'dew frames',len(probe),'visibility states')
