"""Check the observer, eyewear and binocular head on the saved timeline.

Run in Blender with a single output JSON path after --. Uses the evaluated
eyepiece geometry to find both optical axes, and materials to locate the
modelled irises after deformation and subdivision. Units in the file are mm.
"""
from pathlib import Path
import sys,json
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from itinerary import takes

def parts(mesh,labels):
    # Array for each requested material. Adjacent faces can share vertices.
    counts=len(mesh.polygons)
    slot=np.empty(counts,np.int32);start=slot.copy();n=slot.copy()
    mesh.polygons.foreach_get('material_index',slot)
    mesh.polygons.foreach_get('loop_start',start)
    mesh.polygons.foreach_get('loop_total',n)
    v=np.empty(len(mesh.loops),np.int32)
    mesh.loops.foreach_get('vertex_index',v)
    for name in labels:
        use=slot==mesh.materials.find(name)
        mask=np.repeat(use,n)
        assert np.any(mask),name
        yield np.unique(v[mask])
def coords(ob,base):
    pts=np.empty(3*len(ob.data.vertices),np.float32)
    ob.data.vertices.foreach_get('co',pts)
    transform=np.asarray(base@ob.matrix_world,dtype=float)
    return pts.reshape(-1,3)@transform[:3,:3].T+transform[:3,3]
def test():
    s=next(s for s in bpy.data.scenes if s.name.startswith('01 · '))
    bpy.context.window.scene=s
    optical=next(t for t in takes if t.code=='ocular')
    first=optical.start;last=next(t for t in takes if t.code=='stage').end
    s.frame_set(first)
    context=bpy.context
    head=s.objects['三目头、检偏镜与物镜组']
    parent=head.parent
    pupil=s.objects['第17号薄片 · 观察']
    frame=parent.matrix_world.inverted()
    graph=context.evaluated_depsgraph_get()
    cyl=head.evaluated_get(graph)
    glass,=parts(cyl.data,('岩教·目镜',))
    face=coords(cyl,frame)[glass]
    a=np.array([0.,-.866025404,.5])
    up=np.array([0.,.5,.866025404])
    def centre(s):
        # Exclude the third, vertical tube and the turret objectives.
        rim=face[(s*face[:,0]>0)&(face[:,1]<-.16)]
        tip=rim[(rim@a)>=np.max(rim@a)-.00010]
        assert len(tip)>=8
        return .5*(tip.max(axis=0)+tip.min(axis=0))
    eyes=[centre(1),centre(-1)]
    fixed=BVHTree.FromObject(head,graph)
    change=pupil.evaluated_get(graph)
    iris,specs,lens=parts(change.data,('人像 · 瞳','人像 · 眼镜','实习 · 镀膜镜片'))
    faceids=np.unique(np.r_[iris,specs,lens])
    facial=None
    # Build the facial triangle index once. Subdivision topology is
    # constant through all of this actor's 74 absolute shape samples.
    mesh=change.data
    mesh.calc_loop_triangles()
    triangles=np.empty(len(mesh.loop_triangles)*3,dtype=np.int32)
    mesh.loop_triangles.foreach_get('vertices',triangles)
    triangles=triangles.reshape(-1,3)
    mm=lambda x:round(1000*float(x),5)
    records=[]
    for f2 in range(first*2,last*2+1):
        f=f2*.5
        s.frame_set(f2//2,subframe=(f2%2)*.5)
        ob=pupil.evaluated_get(context.evaluated_depsgraph_get())
        p=coords(ob,frame)
        # Crop to the part of the actor near the objective end of the
        # binocular head. Test the frames, face, clear lenses and hair.
        near=(p[:,1]<-.122)&(p[:,1]>-.295)&(p[:,2]>.321)&(abs(p[:,0])<.083)
        edges=triangles[np.any(near[triangles],axis=1)]
        if len(edges):
            used,ind=np.unique(edges.ravel(),return_inverse=True)
            moving=BVHTree.FromPolygons(p[used].tolist(),ind.reshape(-1,3).tolist(),all_triangles=True)
            collisions=len(fixed.overlap(moving))
        else:collisions=0
        result=[]
        for origin,side in zip(eyes,(1,-1)):
            c=p[iris]
            pos=c[c[:,0]*side>0].mean(axis=0)-origin
            delta=p[faceids]-origin
            d=np.hypot(delta[:,0],delta@up)
            gap=delta@a
            clearance=gap[d<.0127]
            result.append(dict(x=mm(pos[0]),y=mm(pos@up),relief=mm(pos@a),
                               lens_gap=mm(clearance.min()) if len(clearance) else None))
        records.append(dict(frame=f,overlap=collisions,axes=result))
    at_rest=[x for rec in records if rec['frame']>=optical.end-5 for x in rec['axes']]
    summary=dict(axis_centres_mm=[[mm(v)for v in o]for o in eyes],
            frames=[first,last],samples=len(records),overlaps=sum(r['overlap']for r in records),
            min_lens_gap_mm=min(x['lens_gap']for rec in records for x in rec['axes'] if x['lens_gap'] is not None),
            max_iris_offset_mm=max(round(float(np.hypot(x['x'],x['y'])),5)for x in at_rest),
            resting_from=optical.end-5,eye_relief_mm=[f(x['relief']for x in at_rest)for f in (min,max)])
    print('OCULAR',summary,flush=True)
    out=Path(sys.argv[sys.argv.index('--')+1])
    out.write_text(json.dumps(dict(summary=summary,observations=records),ensure_ascii=False,indent=1)+'\n')
    assert summary['overlaps']==0 and summary['min_lens_gap_mm']>0 and summary['max_iris_offset_mm']<.9
if __name__=='__main__':test()
