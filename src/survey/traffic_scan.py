"""Read back the six Xueyuan Road traffic streams, camera poses, wheels
and neighbouring road geometry from a saved Blender scene. Run in Blender,
after the film project, with -- <output_dir>. See traffic_check.py.
"""
from pathlib import Path
from collections import Counter
import sys,json,time,math
import numpy as np
import bpy
from mathutils import Quaternion
T=time.time()
def log(*items):print(round(time.time()-T,3),*items,flush=True)
D=Path(sys.argv[sys.argv.index('--')+1]);D.mkdir(parents=True,exist_ok=True)
scene=next(s for s in bpy.data.scenes if s.name.startswith('01 · '))
bpy.context.window.scene=scene
dg=bpy.context.evaluated_depsgraph_get()
log(scene.name,scene.frame_start,scene.frame_end,len(scene.timeline_markers))
def visible(layer):
 if layer.exclude or layer.collection.hide_render:return
 for o in layer.collection.objects:yield o
 for k in layer.children:yield from visible(k)
obs=list(dict.fromkeys(visible(bpy.context.view_layer.layer_collection)))
def moving(o):
 return o.animation_data and o.animation_data.action and o.animation_data.action.fcurves.find('location',index=0)
def raw_mesh(me):
 pts=np.empty((len(me.vertices),3),np.float32)
 me.vertices.foreach_get('co',pts.ravel())
 tri=me.loop_triangles
 idx=np.empty((len(tri),3),np.int32);tri.foreach_get('vertices',idx.ravel())
 return pts,idx
positions=[];drivers=[];actors=[];car_models={};moving_cars=[]
for o in obs:
 if o.type!='MESH' or not o.visible_camera:continue
 if not o.name.startswith(('学院路 · 北行','学院路 · 南行')):continue
 assert moving(o) and o.parent is None,o.name
 fcs=o.animation_data.action.fcurves
 xyz=[fcs.find('location',index=i)for i in range(3)]
 assert o.name.startswith(('学院路 · 北行','学院路 · 南行')) and o.rotation_mode=='XYZ'
 assert max(abs(q-1.)for q in o.scale)<1e-4 and not o.constraints and not o.modifiers
 assert not any(abs(q)>1e-4 for q in o.rotation_euler[:2])
 moving_cars.append(o)
 mesh=o.data
 if mesh not in car_models:
  q=len(car_models);car_models[mesh]=q
  v,t=raw_mesh(mesh)
  np.savez(D/f'car{q:02d}.npz',v=v,t=t)
  actors.append((q,mesh.name,len(v),len(t),v.min(axis=0).tolist(),v.max(axis=0).tolist()))
 curves=xyz+[fcs.find('rotation_euler',index=2)]
 assert all(k.interpolation=='LINEAR'for f in curves for k in f.keyframe_points)
 hide=fcs.find('hide_render',index=0)
 assert all(k.interpolation=='CONSTANT'for k in hide.keyframe_points)
 first,last=[float(k.co[0])for k in hide.keyframe_points][1:]
 times=np.arange(max(scene.frame_start,math.ceil(first)),min(scene.frame_end,math.ceil(last)-1)+1)
 assert not len(times) or hide.evaluate(int(times[0]))==hide.evaluate(int(times[-1]))==0.
 assert not len(times) or times[0]==1 or hide.evaluate(int(times[0])-1)>.5
 assert not len(times) or times[-1]==scene.frame_end or hide.evaluate(int(times[-1])+1)>.5
 traj=np.empty((len(times),6),np.float64)
 traj[:,0]=len(drivers);traj[:,1]=times
 for k,f in enumerate(curves):traj[:,k+2]=np.fromiter((f.evaluate(int(t))for t in times),float,count=len(times))
 positions.append(traj)
 drivers.append([o.name,car_models[mesh],first,last,len(times),*[[(float(q.co[0]),float(q.co[1]))for q in f.keyframe_points]for f in curves]])
log('drivers',len(drivers),'active',sum(bool(r[4])for r in drivers),'models',len(actors))
positions=np.concatenate(positions)
log('positions',len(positions),'lo',positions.min(axis=0),'hi',positions.max(axis=0))
np.save(D/'pos.npy',positions);(D/'active.json').write_text(json.dumps([drivers,actors],ensure_ascii=False))
markers=sorted([m for m in scene.timeline_markers if m.camera],key=lambda m:m.frame)
shots=[];frames=[]
for j,m in enumerate(markers):
 cam=m.camera
 assert cam.parent is None and cam.data.sensor_fit=='HORIZONTAL' and cam.rotation_mode=='QUATERNION'
 f=cam.animation_data.action.fcurves
 curves=[f.find('location',index=i)for i in range(3)]+[f.find('rotation_quaternion',index=i)for i in range(4)]
 end=(markers[j+1].frame-1)if j+1<len(markers)else scene.frame_end
 shots.append([m.frame,end,cam.name,cam.data.lens,cam.data.sensor_width,cam.data.shift_x,cam.data.shift_y,cam.data.clip_end,cam.data.clip_start])
 for k in range(m.frame,end+1):
  p=[fc.evaluate(k)for fc in curves]
  rot=np.asarray(Quaternion(p[3:]).normalized().to_matrix())
  frames.append([k,j,*p[:3],*rot.flatten(),cam.data.lens,cam.data.sensor_width])
np.save(D/'cameras.npy',np.array(frames));(D/'shots.json').write_text(json.dumps(shots,ensure_ascii=False))
log('cameras',len(frames))
low=np.array([407.,-736.,-.12]);high=np.array([454.,750.,2.61]);col=[];traces=[];own=[];mats=[];labels=[]
for base in obs:
 if base.type not in ('MESH','CURVE','FONT','SURFACE') or base.hide_render or not base.visible_camera or moving(base):continue
 o=base.evaluated_get(dg)
 M=np.asarray(o.matrix_world,dtype=np.float64)
 box=np.asarray(o.bound_box)@M[:3,:3].T+M[:3,3]
 if (box.max(axis=0)<low).any() or (box.min(axis=0)>high).any():continue
 me=o.data if o.type=='MESH'else o.to_mesh()
 if me is None:continue
 v,t=raw_mesh(me)
 v=v@M[:3,:3].T+M[:3,3]
 hit=np.ones(len(t),bool)
 for k in range(3):
  a=v[:,k][t];hit&=(a.max(axis=1)>=low[k])&(a.min(axis=1)<=high[k])
 if not hit.any():
  if o.type!='MESH':o.to_mesh_clear()
  continue
 mat=np.empty(len(me.loop_triangles),np.int32)
 me.loop_triangles.foreach_get('material_index',mat)
 ms=[m.name if m else 'none'for m in me.materials]
 owner=[base.name,base.parent.name if base.parent else '',base.users_collection[0].name,base.data.name]
 col.append(owner)
 pts=v[t[hit]]
 traces.append(pts);own.append(np.full(len(pts),len(col)-1,np.int32))
 refs=[]
 for v0 in ms or ['none']:
  if v0 not in labels:labels.append(v0)
  refs.append(labels.index(v0))
 mats.append(np.array(refs,np.int32)[mat[hit]])
 if o.type!='MESH':o.to_mesh_clear()
log('static count',len(col),'tris',sum(map(len,traces)),'materials',len(labels))
log('group counts',Counter(t[2]for t in col).most_common(17))
np.savez(D/'tri.npz',p=np.concatenate(traces),i=np.concatenate(own),m=np.concatenate(mats))
(D/'static.json').write_text(json.dumps([col,labels],ensure_ascii=False))
log('DONE')
