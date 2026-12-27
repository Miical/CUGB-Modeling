"""Pure bpy + NumPy playback verification from a relocated .blend."""
import bpy,sys,time,json
import numpy as np
from pathlib import Path
from mathutils import Vector
T0=time.time()
def log(*p):print('REPLAY',round(time.time()-T0,3),*p,flush=True)
D=Path(sys.argv[sys.argv.index('--')+1])
scene=bpy.context.scene
layout=json.loads((D/'keypoints.json').read_text())
group=bpy.data.collections['摇篮路 · 骑行']
roots=sorted((ob for ob in group.objects if ob.parent is None),key=lambda o:o.name)
last=scene.frame_end
starts={m.camera.get('分镜'):m.frame for m in scene.timeline_markers}
assert len(roots)==3 and last>starts['evening'] and scene.render.fps==24
assert all(not o.animation_data or not o.animation_data.drivers for o in list(group.objects)+list(bpy.data.shape_keys))
# Reuse the original collection and all original actions. The temporary
# view layer only evaluates the bike group, so no rebuilds or proxies.
window=bpy.context.window
native=scene
scene=bpy.data.scenes.new('检查骑行 · 不保存')
scene.render.fps=native.render.fps
scene.frame_start=native.frame_start
scene.frame_end=native.frame_end
scene.collection.children.link(group)
window.scene=scene
meshes={o.data for o in group.objects if o.type=='MESH'}
keys={m.shape_keys for m in meshes if m.shape_keys}
assert len(keys)==3 and all(not k.use_relative and len(k.key_blocks)==(123 if "链节" in k.name else 31) for k in keys)
log('file',bpy.data.filepath,'objects',len(group.objects),'meshes',len(meshes),'shapes',len(keys),
    'vertices',sum(len(m.vertices) for m in meshes),'faces',sum(len(m.polygons) for m in meshes))
# Keep the raw evaluated paths, including exact subframe sampling.
f=np.arange(.5,last+.51,.25)
F=np.arange(1,last+1)
class Bike:
 def __init__(b,j):
  b.j=j;b.root=roots[j];b.meta=layout[int(j!=0)]
  b.objects=b.root.children_recursive
  b.rider=next(o for o in b.objects if o.name.startswith('骑行者'))
  b.frame=b.rider.parent
  b.turn=next(o for o in b.objects if o.name.startswith('前叉轴'))
  b.yoke=next(o for o in b.objects if '前叉与车把' in o.name)
  b.refhand={};b.slip=[]
  b.pedals={s:next(o for o in b.objects if o.name.startswith('单车 · 脚踏') and o.parent.location.x*s>0)for s in (-1,1)}
  b.wheels=sorted([o for o in b.objects if '轮组' in o.name],key=lambda o:int(o.parent==b.turn))
  b.crank=next(o for o in b.objects if '牙盘' in o.name)
  b.lamp=next(o for o in b.objects if o.type=='LIGHT')
  b.width=[0.,0.,0.];b.depth=0.;b.height=0.;b.body=[];b.feet=[];b.grips=[];b.poses=[];b.ground=[]
  b.meta['rider']=b.rider.name
  b.axis=[0.,0.]
  def curve(o,prop,i):
   fc=o.animation_data.action.fcurves.find(prop,index=i)
   assert fc and all(v.interpolation=='LINEAR'for v in fc.keyframe_points)
   return np.fromiter((fc.evaluate(q)for q in f),float,len(f))
  b.p=np.array([*[curve(b.root,'location',k)for k in range(3)],*[curve(b.root,'rotation_euler',k)for k in range(3)],
                curve(b.turn,'rotation_axis_angle',0),curve(b.wheels[0],'rotation_euler',0),curve(b.wheels[1],'rotation_euler',0)])
  b.path=b.p[:,2:-2:4];assert b.path.shape[1]==last
  np.savez(D/f'native{j}.npz',f=f,p=b.p)
  r=b.meta['axle'];L=b.meta['length']
  x,y,z,pitch,bank,yaw,steer,backspin,frontspin=b.p
  front=np.array([x+L*(np.sin(bank)*np.sin(pitch)*np.cos(yaw)-np.cos(pitch)*np.sin(yaw)),
          y+L*(np.sin(bank)*np.sin(pitch)*np.sin(yaw)+np.cos(pitch)*np.cos(yaw)),z+L*np.sin(pitch)*np.cos(bank)])
  for label,pts,roll in [('rear',b.p[:3],backspin),('front',front,frontspin)]:
   distance=np.linalg.norm(np.diff(pts,axis=1),axis=0)
   displacement=-np.diff(roll+pitch)*r
   residual=distance-displacement
   log(j,label,'distance',round(distance.sum(),4),'wheel arc',round(displacement.sum(),4),'max 1/4f delta mm',round(abs(residual).max()*1000,4))
   assert abs(residual).max()<.0003
  b.vertices=np.empty((len(b.rider.data.vertices),3),np.float32)
  b.tyre=[]
  for o in b.wheels:
   xyz=np.empty((len(o.data.vertices),3),np.float32)
   o.data.vertices.foreach_get('co',xyz.ravel())
   b.tyre.append(xyz[np.hypot(xyz[:,1],xyz[:,2])>r-.009])
  log('tyre',j,[len(v)for v in b.tyre])
  b.low=[];b.surface=[]
 def observe(b,frame,dg):
  meta=b.meta
  rider=b.rider.evaluated_get(dg)
  v=b.vertices
  rider.data.vertices.foreach_get('co',v.ravel())
  e=b.root.evaluated_get(dg);w=b.wheels
  W=np.array([*e.location,*e.rotation_euler,b.turn.rotation_axis_angle[0],w[0].rotation_euler.x,w[1].rotation_euler.x])
  b.poses.append(abs(W-b.path[:,frame-1]).max())
  b.depth=max(b.depth,float(abs(v[:,1]).max()))
  b.height=max(b.height,float(v[:,2].max()))
  A=np.asarray(b.yoke.evaluated_get(dg).matrix_world.inverted()@rider.matrix_world)
  for side in (-1,1):
   q=meta[str(side)]
   # Mark two sides of the real sole, average at the ball of each foot,
   # compare against the rotated spindle on the actual pedal surface.
   co=v[q['shoe']].mean(axis=0)
   po=b.pedals[side].evaluated_get(dg)
   M=(rider.matrix_world.inverted()@po.matrix_world)
   target=M@Vector((q['shoeX'],0,.013))
   b.feet.append(np.linalg.norm(co-np.array(target)))
   pt=v[q['grasp']]@A[:3,:3].T+A[:3,3]-q['grip']
   if side not in b.refhand:b.refhand[side]=pt.copy()
   b.slip.append(np.linalg.norm(pt-b.refhand[side],axis=1).max())
   b.grips.append(np.hypot(pt[:,1],pt[:,2]).min())
  b.body.append(v[meta['hip'],2].min()-meta['seat'])
  for i,h in enumerate((.125,.826,3.)):
   ss=v[v[:,2]<h]
   if len(ss):b.width[i]=max(b.width[i],abs(ss[:,0]).max())
  # Frame coordinates of the lowest visible tyre vertices in world units.
  tyres=[]
  for k,obj in enumerate(b.wheels):
   M=np.asarray(obj.evaluated_get(dg).matrix_world)
   P=b.tyre[k]@M[:3,:3].T+M[:3,3]
   tyre=P[P[:,2].argmin()]
   tyres.append([*tyre,*M[:3,3]])
   if abs(M[0,3]+113.231)<1.25:
    b.low.append([frame,k,*M[:3,3],tyre[2]])
  b.surface.append(tyres)
  if frame in (1,starts['poplar'],starts['evening'],last):log(b.j,'lamp',frame,b.lamp.data.energy)
 def report(b):
  feet=np.asarray(b.feet);body=np.asarray(b.body);grips=np.asarray(b.grips)
  low=np.array(b.low)
  sun=np.array(b.surface)
  mask=(abs(sun[:,:,3]+113.231)>1.25)&(abs(sun[:,:,3]+257.126)>1.25)
  gap=(sun[:,:,2][mask]-.023)*1e3
  def mm(a):return np.round([a.min()*1e3,a.max()*1e3],4)
  log('BIKE',b.j,b.rider.name,'max path error',max(b.poses))
  log('--- foot delta mm',mm(feet),'tire mm',np.round([gap.min(),gap.max()],4),'palm radius mm',mm(grips),'hip-seat mm',mm(body))
  log('--- widths',np.round(b.width,4),'abs Y',round(b.depth,4),'height',round(b.height,4))
  np.save(D/f'replay_ground{b.j}.npy',sun);np.save(D/f'replay_strip{b.j}.npy',low)
  log('--- steering range',np.round(np.degrees([b.p[6].min(),b.p[6].max()]),4),'palm-slip mm',mm(np.asarray(b.slip)))
  assert max(b.slip)<.00023
  assert feet.max()<.001 and grips.max()<.021 and abs(body).max()<.004
  assert gap.min()>-1. and gap.max()<1. and max(b.poses)<.0004
bikes=[Bike(j) for j in range(3)]
for fr in F:
 scene.frame_set(int(fr));dg=bpy.context.evaluated_depsgraph_get()
 for b in bikes:b.observe(fr,dg)
 if fr%720==0:log('progress',fr)
for b in bikes:b.report()
window.scene=native
bpy.data.scenes.remove(scene)
log('All assertions passed')
