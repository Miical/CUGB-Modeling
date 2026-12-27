"""Inspect text-to-text, text-to-ground and other exceptions to contacts.py.

Run in Blender with -- <directory containing labels.json>. The earlier screen
rays span whole bounding boxes and only visit opaque mesh supports. Here we
start at the actual letter faces. Measurements are in the evaluated world,
also for the scaled notebook. This is not a test of engineering fasteners.
"""
import sys,json
from pathlib import Path
from collections import Counter
import bpy
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
from contacts import visible


def panel(o):
    x=o.matrix_world
    v=np.array([x@V(pt) for pt in o.bound_box])
    return v.min(axis=0),v.max(axis=0)


def grid(o,deps):
    # Drive probes from points in ink, avoiding the void within or between
    # characters. Use an orthonormal basis along the face, in world metres.
    d=o.evaluated_get(deps)
    mesh=d.to_mesh()
    axis=o.matrix_world.to_3x3().normalized()
    xyz=np.array([axis.transposed()@(o.matrix_world@v.co) for v in mesh.vertices])
    d.to_mesh_clear()
    low,high=xyz.min(axis=0),xyz.max(axis=0)
    loz,hiz=low[2],high[2]
    tree=BVHTree.FromObject(o,deps)
    inv=o.matrix_world.inverted_safe()
    N=axis.col[2].normalized()
    step=inv.to_3x3()@(-N)
    posts=[]
    dims=high-low
    dims=np.maximum([7,7],(np.array(dims[:2])*38/max(dims[:2])).astype('int'))
    for x in np.linspace(low[0],high[0],dims[0]+2)[1:-1]:
        for y in np.linspace(low[1],high[1],dims[1]+2)[1:-1]:
            position=axis@V((x,y,hiz+.003))
            hit=tree.ray_cast(inv@position,step,(hiz-loz+.006)*step.length)[0]
            if hit is not None:posts.append(o.matrix_world@hit)
    assert posts,o.name
    return posts,N,loz,hiz


def scan(o,neighbors,deps,banks):
    points,normal,bottom,top=grid(o,deps)
    # Search towards the wall from the front, retaining the first other
    # letter layer. Independently check for protrusions across the front.
    depth=top-bottom
    stood=o.data.body in {'I','C','U','G','B'} and o.users_collection[0].name=='留影装置'
    behind=V((0,0,-1)) if stood else -normal
    closest=[]
    overlap=[]
    if stood:
        bottom=panel(o)[0][2]
        points_b=[V((p.x,o.matrix_world.translation.y,bottom+.05)) for p in points]
    else:points_b=points
    for direction,samples,dist,hits in [(behind,points_b,.46+depth,closest),(normal,points,.28,overlap)]:
        best=[(dist,'')]*len(samples)
        for other in neighbors:
            if other==o:continue
            if other.data not in banks:banks[other.data]=BVHTree.FromObject(other,deps)
            tree=banks[other.data]
            inv=other.matrix_world.inverted_safe()
            ray=inv.to_3x3()@direction
            scale=ray.length
            for j,point in enumerate(samples):
                hit,_,_,length=tree.ray_cast(inv@point,ray,best[j][0]*scale)
                if hit is not None:best[j]=(length/scale,other.name)
        hits.extend((d,n) for d,n in best if n)
    def stats(hits,base=0.):
        mm=[round(float(q),3)for q in np.percentile([(x-base)*1e3 for x,_ in hits],[0,50,100])] if hits else []
        return dict(hits=len(hits),min_median_max_mm=mm,objects=Counter(n for _,n in hits))
    return dict(object=o.name,body=o.data.body,group=o.users_collection[0].name,
                evaluated_frame=bpy.context.scene.frame_current,ink_samples=len(points),
                back_axis='down'if stood else 'back',thickness_mm=round(1000*depth,3),
                relative_to_back=stats(closest,.05 if stood else depth),in_front=stats(overlap))


def run(path):
    candidates=list(dict.fromkeys(visible(bpy.context.view_layer.layer_collection)))
    s=bpy.context.scene
    s.frame_set(1)
    text=[o for o in candidates if o.type=='FONT']
    rows=json.loads((path/'labels.json').read_text(encoding='utf-8'))
    assert len(rows)==len(text)
    todo=[]
    # Match by data and position instead of relying on iteration order.
    for line in rows:
        if not any(line[-2:]):continue
        hits=[o for o in text if o.data.body==line[1] and (o.matrix_world.translation-V(line[2:5])).length<.0012]
        assert len(hits)==1,(line,hits)
        todo.append(hits[0])
    result=[]
    for f,group in [(1,False),(6200,True)]:
        s.frame_set(f)
        deps=bpy.context.evaluated_depsgraph_get()
        solids=[q for q in candidates if q.type in {'MESH','FONT'}]
        low,high=map(np.array,zip(*map(panel,solids)))
        banks={}
        for o in todo:
            if (o.users_collection[0].name=='野簿')!=group:continue
            a,b=panel(o)
            idx=np.where(((low<b+.42)&(high>a-.42)).all(axis=1))[0]
            row=scan(o,[solids[i]for i in idx],deps,banks)
            result.append(row)
            print('SIGN',row['object'],row['ink_samples'],row['relative_to_back'],row['in_front'],flush=True)
    assert len(result)==len(todo)
    (path/'letterfaces.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':run(Path(sys.argv[sys.argv.index('--')+1]))
