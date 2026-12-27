"""Check entry/exit of cars against the saved exterior cameras and static occluders.
An open test ray is a manual-review candidate. It does not by itself prove visibility.
Run in Blender, using -- <traffic_scan_directory>.
"""
from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
from traffic_data import *
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter,defaultdict
start_time=time.time()
def log(*p):print(round(time.time()-start_time,3),*p,flush=True)
scene=next(s for s in bpy.data.scenes if s.name.startswith('01 · '))
bpy.context.window.scene=scene
dg=bpy.context.evaluated_depsgraph_get()
assert not any(m.camera.data.animation_data and m.camera.data.animation_data.action and m.camera.data.animation_data.action.fcurves.find('lens') for m in scene.timeline_markers if m.camera)
def visible(layer):
 if layer.exclude or layer.collection.hide_render:return
 for o in layer.collection.objects:yield o
 for k in layer.children:yield from visible(k)
obs=list(dict.fromkeys(visible(bpy.context.view_layer.layer_collection)))
def moving(o):
 return o.animation_data and o.animation_data.action and o.animation_data.action.fcurves.find('location',index=0)
ends=((frame>1)&(driver!=np.roll(driver,1)))|((frame<len(cams))&(driver!=np.roll(driver,-1)))
ix=np.flatnonzero(ends)
v,b,j,d=camera(ix)
ii=ix[b]
print('car appearances/disappearances',len(ix),'intersecting camera frustum',len(ii),flush=True)
records=[]
targets=[]
for i in ii:
 mesh=np.load(D/f'car{models[driver[i]]:02d}.npz')['v']
 top=mesh[:,2].max()
 targets.extend([(x[i]+c[i]*dx*wx[i]-s[i]*dy*wy[i],y[i]+s[i]*dx*wx[i]+c[i]*dy*wy[i],z[i]+va*top)
              for dx,dy,va in [(0,0,.52),(0,0,.96),(0,0,.18),(-.67,-.78,.3),(-.67,.78,.3),(.67,-.78,.3),(.67,.78,.3),(-.45,-.41,.91),(-.45,.41,.91),(.45,-.41,.91),(.45,.41,.91)]])
S=11
origins=cams[np.repeat(frame[ii],S)-1,2:5]
directions=np.array(targets)-origins
inv=1./directions
objects=[];low=[];high=[]
for base in obs:
 if base.type!='MESH' or base.hide_render or not base.visible_camera or moving(base):continue
 o=base.evaluated_get(dg)
 M=np.asarray(o.matrix_world)
 box=np.asarray(o.bound_box)@M[:3,:3].T+M[:3,3]
 lo=box.min(axis=0);hi=box.max(axis=0)
 if not len(ii) or hi[2]<.21 or lo[2]>origins[:,2].max()+2:continue
 objects.append(base);low.append(lo);high.append(hi)
lo=np.array(low);hi=np.array(high)
use=defaultdict(list)
log('candidates',len(ii),'rays',len(targets),'objects',len(objects))
for k,(origin,u) in enumerate(zip(origins,inv)):
 a=(lo-origin)*u;b=(hi-origin)*u
 l=np.maximum(np.minimum(a,b).max(axis=1),0)
 h=np.minimum(np.maximum(a,b).min(axis=1),1)
 for idx in np.flatnonzero(l<h):use[idx].append(k)
log('tested objects',len(use))
hits=[None]*len(targets)
def rank(uid):
 obj=objects[uid];label=obj.name
 n=len(obj.data.polygons)
 return (-len(use[uid])/(1 if n<=25000 else 7 if n<150000 else 30),-n)
tested=0
for uid in sorted(use,key=rank):
 rays=[k for k in use[uid] if hits[k] is None]
 if not rays:continue
 base=objects[uid]
 bvh=BVHTree.FromObject(base,dg)
 o=base.evaluated_get(dg)
 im=o.matrix_world.inverted_safe()
 for k in rays:
  a=im@Vector(origins[k])
  d=im@Vector(targets[k])-a
  pt,n,idx,dist=bvh.ray_cast(a,d.normalized(),d.length)
  if pt is None:continue
  mat=o.data.polygons[idx].material_index
  label=o.data.materials[mat].name if mat<len(o.data.materials) and o.data.materials[mat] else ''
  if any(x in label for x in ('水','透明','玻','叶','树','草','花','窗','反射','网','屏')):continue
  hits[k]=(base.name,label)
 tested+=1
 del bvh
 if tested%100==0:log('progress',tested,'open',hits.count(None))
 if None not in hits:break
for a,i in enumerate(ii):
 h=hits[a*S:a*S+S]
 f=int(frame[i])
 shot=shots[int(cams[f-1,1])]
 mesh=np.load(D/f'car{models[driver[i]]:02d}.npz')['v']
 pts=np.stack([x[i]+c[i]*mesh[:,0]-s[i]*mesh[:,1],y[i]+s[i]*mesh[:,0]+c[i]*mesh[:,1],z[i]+mesh[:,2]],axis=1)
 uv,vv,depth,_,_=point_camera(pts,np.full(len(pts),f))
 coords=[(uv.min()+1)*960,(uv.max()+1)*960,(1-vv.max())*540,(1-vv.min())*540]
 cut=f in shot[:2]
 records.append(dict(shot=shot[2],frame=f,driver=drivers[driver[i]][0],open_rays=h.count(None),rect=coords,cut=bool(cut)))
 print('probe',shots[int(cams[frame[i]-1,1])][2],mark(i),'open',h.count(None),Counter(h).most_common(3),flush=True)
log('tested',tested,'of',len(use),'open rays',hits.count(None),'of',len(hits))

(D/'transitions.json').write_text(json.dumps(dict(events=len(ix),candidates=records),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
