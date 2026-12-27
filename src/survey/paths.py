"""Recheck the staged walking routes after opening the final project.

Use nearest surfaces to screen for possible contact along a capsule and
check both shoe lines down to the surface. This is a conservative filter
for selecting frames for inspection, not a proof of anatomical clearance.
"""
from pathlib import Path
import sys,math,json,bpy
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from survey.clearpath import gather
from itinerary import takes

def trace(o,f):
    c=o.animation_data.action.fcurves
    fc=[c.find('location',index=j) for j in range(3)]
    return np.array([[k.evaluate(float(t)) for t in f] for k in fc]).T

def scan(output,*,shot=None,stride=2,details=None,reach=.112):
    dg=bpy.context.evaluated_depsgraph_get()
    fixed,lo,hi,dynamic=gather(bpy.context.scene,dg)
    walking=bpy.data.collections['路上的同学']
    actors=set(walking.all_objects)
    assert actors and actors<=set(dynamic),actors-set(dynamic)
    cache={};tracks={};result=[]
    traffic=[o for o in dynamic if o not in actors and not o.name.startswith('学院路 ·')]
    frame=np.arange(1,takes[-1].end+1)
    for o in traffic:tracks[o]=trace(o,frame)
    for o in actors:
        f=np.arange(o['入镜帧'],o['离镜帧']+1)
        tracks[o]=np.zeros((len(frame),3))+1.e5
        tracks[o][f-1]=trace(o,f)
    for o in sorted(actors,key=lambda a:a.name):
        f=np.arange(o['入镜帧'],o['离镜帧']+1)
        if shot and not (shot.start==f[0] and shot.end==f[-1]):continue
        F=f-1;world=tracks[o][F]
        step=np.linalg.norm(np.diff(world,axis=0),axis=1)
        error=max(abs(step-o.data['双步距离 (m)']*o.scale.x/o.data['双步帧数']))
        heading=o.rotation_euler.z
        delta=world[-1]-world[0]
        check=math.atan2(-delta[0],delta[1])
        assert math.cos(heading-check)>.99999
        side=np.array([math.cos(check),math.sin(check),0.])
        pts=world[::stride]
        ground=np.vstack([pts+.124*side,pts-.124*side,pts])
        # The sole bridges the 8–10 mm joints in the garden pavers.
        # Retain the centre-ray range as well as the three-ray support.
        along=np.array((-math.sin(check),math.cos(check),0.))*.019
        ground=np.vstack([ground,ground-along,ground+along])
        test=np.array([[0.,0.,h] for h in (.36,.754,1.102,1.456,1.733)])
        torso=(pts[None,:,:]+test[:,None,:]).reshape(-1,3)
        below=ground[:,2]-.15
        errors=np.full(len(below),-1e3)
        cand=np.flatnonzero(((hi>=world.min(axis=0)-.749)&(lo<=world.max(axis=0)+[.749,.749,2.24])).all(axis=1))
        obstructions=[]
        for j in cand:
            ob=fixed[j]
            obj=ob.evaluated_get(dg)
            M=obj.matrix_world
            inv=M.inverted_safe()
            A=np.asarray(inv)
            scale=min(map(abs,M.to_scale()))
            if scale<1e-6:continue
            if obj.data not in cache:cache[obj.data]=BVHTree.FromObject(ob,dg)
            bvh=cache[obj.data]
            row=((ground+[.017,.017,reach+.006]>=lo[j])&(ground-[.017,.017,.153]<=hi[j])).all(axis=1)
            if row.any():
                ztop=ground[row]+[0.,0.,reach]
                down=A[:3,:3]@[0.,0.,-reach-.153]
                vec=V(down)
                for i,org in zip(np.flatnonzero(row),ztop@A[:3,:3].T+A[:3,3]):
                    p=bvh.ray_cast(org,vec,vec.length)[0]
                    if p is not None:errors[i]=max(errors[i],(M@p).z-ground[i,2])
            # Pond surface and low paving are checked by downward rays instead.
            if hi[j,2]<world[0,2]+.136:continue
            row=((torso+.71>=lo[j])&(torso-.71<=hi[j])).all(axis=1)
            best=.721;point=None
            for i,org in zip(np.flatnonzero(row),torso[row]@A[:3,:3].T+A[:3,3]):
                p=bvh.find_nearest(org,best/scale)[0]
                if p is not None:
                    loc=M@p
                    if loc.z-world[0,2]<.129:continue
                    dist=(loc-V(torso[i])).length
                    if dist<best:best=dist;point=(int(f[::stride][i%len(pts)]),round(torso[i,2],3))
            if point:obstructions.append([round(best,4),ob.name,*point])
        nearby=[]
        for other,q in tracks.items():
            if o==other:continue
            d=np.linalg.norm(world[:,:2]-q[F,:2],axis=1)
            j=d.argmin()
            near=d[j]
            if near<5:nearby.append([round(float(near),4),other.name,int(f[j])])
        raw=errors.reshape(3,-1)
        middle=[round(float(x),4)for x in (raw[0].min(),raw[0].max())]
        sole=raw.max(axis=0)
        support=[round(float(x),4) for x in (sole.min(),sole.max())]
        record=dict(actor=o.name,range=[int(f[0]),int(f[-1])],stride_error=round(float(error),6),
           rays=len(ground),support=support,center_ray=middle,static=sorted(obstructions)[:4],passing=sorted(nearby)[:4])
        result.append(record)
        if details is not None:
            details[o.name]=(pts,sole.reshape((3,-1)).T,record)
        if error>.0002 or max(map(abs,support))>.018 or any(q[0]<.46 for q in obstructions) or any(q[0]<(2.6 if '骑行' in q[1] else 1.07) for q in nearby):
            print('REVIEW',o.name,record['support'],record['static'][:1],record['passing'][:1],flush=True)
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2,default=float)+'\n')
    print('routes',len(result),'shoe rays',sum(o['rays'] for o in result),'max stride error',max(o['stride_error'] for o in result),flush=True)
if __name__=='__main__':scan(Path(sys.argv[sys.argv.index('--')+1]))
