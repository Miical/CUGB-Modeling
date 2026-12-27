"""Test foot contact on library stairs, from the open armature-free campus.
Pass -- path/to/stairs.json. Sample every eighth of a frame within
the two visible takes. Clearances are to the analytic tread profile in
library.flights, not the whole building. No changes are written to the file.
"""
import bpy,sys,numpy as np,os,time,math
from collections import defaultdict,Counter
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as Tree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import json
import upstairs as U,itinerary,core as C,library
original=next(sc for sc in bpy.data.scenes if sc.name.startswith("01 · "))
obj=original.objects[U._TITLE]
assert not obj.parent and not obj.constraints
s=bpy.data.scenes.new('鞋底与踏面')
s.collection.objects.link(obj)
bpy.context.window.scene=s
ks=obj.data.shape_keys
print('ACTOR',obj.name,ks.name,len(ks.key_blocks),ks.key_blocks[-1].frame)
print('ACTION',ks.animation_data.action.name,[(c.data_path,len(c.keyframe_points))for c in ks.animation_data.action.fcurves])
assert ks.animation_data.action!=obj.animation_data.action
U._palette=lambda:None
su=U.Student('walk')
assert len(su.raw)==len(obj.data.vertices)
mat0=V((U._X0,U._Y0,0))
obj.data.calc_loop_triangles()
triangles=np.asarray([t.vertices[:]for t in obj.data.loop_triangles],np.int32)
edges=np.unique(np.sort(np.concatenate((triangles[:,[0,1]],triangles[:,[0,2]],triangles[:,[1,2]])),axis=1),axis=0)
def labels(suit):
 d=np.empty(len(suit.raw),dtype='<U32')
 for k,ids in suit.bind.items():
  d[ids]=str(k) if isinstance(k,str) else k[0]+str(k[1])
 return d
roles=labels(su)
def at(f,ob=obj):
 i=int(f)
 s.frame_set(i,subframe=f-i)
 dg=bpy.context.evaluated_depsgraph_get()
 o=ob.evaluated_get(dg)
 M=o.matrix_world
 p=np.empty((len(o.data.vertices),3),np.float32)
 o.data.vertices.foreach_get('co',p.ravel())
 return p@np.asarray(M.to_3x3()).T+np.asarray(M.translation-mat0)
def narrow(ids):
 idx=np.full(len(su.raw),-1,np.int32)
 idx[ids]=np.arange(len(ids))
 ed=idx[edges]
 return ed[np.all(ed>=0,axis=1)]
sel={j:np.array(sum((su.bind.get((k,j),[]) for k in ('foot','toe','shin','knee','jeans')),[])) for j in [-1,1]}
ed={j:narrow(sel[j]) for j in (-1,1)}
heel={j:np.array(su.bind['foot',j])for j in (-1,1)}
legfloor={j:np.array(su.bind['foot',j]+su.bind['toe',j])for j in (-1,1)}
flights=sorted((y+10.293-U._Y0,z,d)for j,w,y,z,d,h in list(library.flights())+list(library.flights(True)))
def clearance(pts,s):
 # Minimum signed margin over all mesh vertices and edges, including the
 # point of balance between front and top distances at each leading edge.
 near=pts[:,1].min()-.023
 far=pts[:,1].max()+.025
 lowest=pts[:,2].min()
 margin=lowest-.139
 for y,z,d in flights:
  if y>far:break
  if y+.027<near:
   margin=min(margin,lowest-z)
   continue
  if z+.002<lowest-margin:continue
  q=pts[:,1]-(y-.022)
  r=pts[:,2]-z
  m=np.maximum(-q,r).min()
  e=ed[s]
  a,b=e.T
  t=q+r
  crossing=np.where((t[a]<0)!=(t[b]<0))[0]
  if len(crossing):
   i,j=e[crossing].T
   w=t[i]/(t[i]-t[j])
   m=min(m,(r[i]+w*(r[j]-r[i])).min())
  margin=min(margin,m)
  # The 17 mm wide contrast strip projects 1.5 mm above the tread.
  q=pts[:,1]-(y+.0085)
  strip=np.maximum(np.maximum(-q,q-.017),r-.0015).min()
  margin=min(margin,strip)
 return margin
def audit():
 values=defaultdict(list)
 sub=8
 def record(label,v):
  values[label].append((float(v)*1000.,f,t))
 bad=[]
 stance=defaultdict(list)
 nominal=U._times()
 print('CLOCK',nominal)
 def times(a,b):
  return np.arange(math.floor(a*sub),math.ceil(b*sub)+1)/sub
 clips=[t for t in itinerary.takes if t.code in ('library','reading')]
 assert len(clips)==2
 stamps=np.concatenate([times(t.start-.5,t.end+.5)for t in clips])
 for n,f in enumerate(stamps):
  p=at(f);t=U._unit(f)
  k=math.floor(t);current=U._side(k)
  exact=su.at_pose(U._pose(t)) if n%sub==0 else None
  for j in (1,-1):
   low=clearance(p[sel[j]],j)
   record('body vs treads',low)
   if low<-.0009:bad.append((round(float(f),4),round(t,4),j,round(low*1000.,3)))
   if j==current:
    ground=U._path()[k][0].z
    record('stance',p[legfloor[j],2].min()-ground)
    if .24<=t-k<=.704:
     stance[k].append(p[legfloor[j]])
   if exact is not None:
    gap=np.linalg.norm(p[legfloor[j]]-exact[legfloor[j]],axis=1).max()
    record('shoe error',gap)
    if j==current and .24<=t-k<=.704:record('stance error',gap)
  if exact is not None:
   record('body error',np.linalg.norm(p-exact,axis=1).max())
 print('samples',len(stamps),'beyond 0.90 mm',len(bad),bad[:4])
 for k,v in values.items():
  lo=min(v);hi=max(v)
  print('%20s mm  n=%d  min %9.5f @%.4f (%.4f)  max %9.5f @%.4f (%.4f)'%(k,len(v),*lo,*hi))
 for k in stance:
  a=np.asarray(stance[k])
  stance[k]=np.linalg.norm(np.ptp(a,axis=0),axis=1).max()*1000
 print('flat contact largest displacement upper bound mm',round(float(max(stance.values())),4),'footfall',max(stance,key=stance.get))
 result=dict(blender=bpy.app.version_string,actor=obj.name,regions=[[t.start,t.end]for t in clips],
     interval=1/sub,frames=len(stamps),mesh_vertices=len(obj.data.vertices),shapes=len(ks.key_blocks),
     method='Stair profiles, leg and shoe positions at eighth-frames. Stance drift uses the middle part of each supporting step.',
     min_max_mm={k:[min(v)[0],max(v)[0]]for k,v in values.items()},
     max_contact_drift_mm=float(max(stance.values())),over_limit=len(bad))
 out=Path(sys.argv[sys.argv.index('--')+1])
 out.parent.mkdir(parents=True,exist_ok=True)
 out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+chr(10),encoding='utf8')
 assert not bad and result['max_contact_drift_mm']<1
 print('STAIR PASS',len(stamps))
if __name__=='__main__':audit()
