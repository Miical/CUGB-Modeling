"""Read staged heel contacts from the saved film. No changes to the project.

Run inside Blender with -- route.tsv. Screen coordinates are indicative. A
footstep may be audible even when its shoe is out of the frame or occluded.
"""
import sys,bpy,csv,math
from mathutils import Vector
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from itinerary import takes
from upstairs import _frame_id
slots={t.code:(i+1,t) for i,t in enumerate(takes)}
contacts=[]
def record(k,f,who,point,foot,period):
    i,t=slots[k]
    a,b=t.at((f-t.start)/(t.length-1))
    p=Vector(point)+Vector((0,0,.39))
    u=(Vector(b)-Vector(a)).normalized()
    h=u.cross(Vector((0,0,1))).normalized()
    z=u.cross(-h)
    if k=='gates':
        from southflight import roll
        w=roll(f-t.start)
        h,z=h*math.cos(w)+z*math.sin(w),z*math.cos(w)-h*math.sin(w)
    d=p-Vector(a)
    distance=d.length
    if distance>38.:return
    scale=18.*d.dot(u)/t.lens
    if scale>.01:
        x=h.dot(d)/scale
        y=z.dot(d)*16./9./scale
    else:x=y=20.
    contacts.append((i,k,round(f,4),foot,who,round(distance,3),round(x,3),round(y,3),round(period,4)))
def ground(o):
    me=o.data
    if not me.shape_keys:return
    c=me.shape_keys.animation_data.action.fcurves[0]
    first=c.keyframe_points[0].co.x
    period=me['双步帧数']
    if me.name.startswith('秋日 · 携簿回眸'):first-=.247*period
    elif me.name.startswith('秋日 · 浅蓝同行'):first-=.722*period
    position=o.animation_data.action.fcurves
    functions=[position.find('location',index=k)for k in range(3)]
    start=o.get('入镜帧',slots['stand'][1].start)
    end=o.get('离镜帧',slots['fields'][1].end)
    for j in range(math.ceil((start-.5-first)*2./period),math.ceil((end+.5-first)*2./period)):
        f=first+j*.5*period
        k=next(t.code for t in takes if t.start-.5<=f<t.end+.5)
        p=tuple(u.evaluate(f) if u else o.location[a]for a,u in enumerate(functions))
        record(k,f,o.name,p,'左'if j%2 else'右',period)
for o in bpy.data.collections['路上的同学'].all_objects:ground(o)
for o in bpy.context.scene.objects:
    if o.type=='MESH' and o.data.name.startswith('跑步 ·')and o.animation_data:ground(o)
# The stair carry uses an absolute path stored in the mesh poses.
from upstairs import _path,_side
rows=_path()
for k in list(range(10))+list(range(40,49)):
    f=_frame_id(k)
    code='library'if k<20 else 'reading'
    from upstairs import _X0,_Y0
    record(code,f,'图书馆 · 携簿上阶',Vector((_X0,_Y0,0))+rows[k][0],'右'if _side(k)>0 else'左',24.)
dest=Path(sys.argv[sys.argv.index('--')+1])
with dest.open('w')as l:
    w=csv.writer(l,delimiter='\t',lineterminator='\n')
    w.writerow('镜号 机位 帧号 步 人物 根点距离_m 画幅横向 画幅纵向 双步帧数'.split())
    w.writerows(sorted(contacts))
print(len(contacts),'contacts',dest,flush=True)
