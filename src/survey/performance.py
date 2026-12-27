"""Lens clearance against the evaluated close‑up sets. No simulation or drivers.

Run with a .blend as in clearpath.py, then pass an output directory.
Reads the shot markers, actual camera matrix and evaluated mesh each integer
frame. Segment tests in moving local coordinates are for rigid objects only.
Shape-key targets are tested at frame time. This is not a continuous solver.
"""
import sys,json
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from itinerary import takes

groups=[
    ('dew branch wind sky','一叶 · 银杏',1.7),
    ('route letter','14 · 序与跋',.4),
    ('room ocular stage','九层 · 偏光显微镜实验室',1.92),
    ('polar','显微 · 干涉色',.88),
    ('library reading','秋时广场 · 上阶',4.),
    ('court','冬旭 · 秋晨草地',3.),
    ('water','淼园 · 一叶知秋',1.),
    ('shot arc swish','罚球练习',5.2),
    ('gates reach cliff summit','顶绳训练',5.3),
    ('letters','草坪合影',2.163),
    ('stand fields','西场 · 训练',4.2),
    ('pedal poplar evening','摇篮路 · 骑行',5.5),
]
def subjects(name):
    result=list(bpy.data.collections[name].all_objects)
    if name=='罚球练习':
        result.extend(o for o in bpy.context.scene.objects if o.data and o.data.name=='东场 · 中列北端篮网')
    return [o for o in dict.fromkeys(result) if o.type in ('MESH','CURVE','SURFACE','FONT') and o.visible_camera]

def bounds_in_range(o,pos,limit):
    pts=o.bound_box
    for k in range(3):
        if pos[k]-limit>max(x[k] for x in pts) or pos[k]+limit<min(x[k] for x in pts):
            return False
    return True

def probe(scene,t,actors,radius):
    hits=[];seen={};segments=[];previous={};cache={};flags=[]
    rays=[Vector((x*18./t.lens,y*10.125/t.lens,-1.)) for x in (-1,0,1) for y in (-1,0,1)]
    for f in range(t.start,t.end+1):
        scene.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        cam=scene.camera.evaluated_get(dg)
        assert cam.get('分镜')==t.code
        M=cam.matrix_world.copy()
        eye=M.translation
        edge=cam.data.clip_start
        guard=edge*max(r.length for r in rays)*1.02
        dirs=[M.to_3x3()@r for r in rays]
        # Update the best distance first; boxes farther away than this
        # need only segment and clipping tests, never large BVH queries.
        min_dist=radius
        local={}
        for ob in actors:
            o=ob.evaluated_get(dg)
            if o.hide_render:continue
            w=o.matrix_world
            scale=min(map(abs,w.to_scale()))
            if scale<1.e-9:continue
            inv=w.inverted_safe()
            p=inv@eye
            deform=bool(o.modifiers or getattr(ob.data,'shape_keys',None))
            seg=None
            if not deform:
                local[ob]=p
                if ob in previous:seg=previous[ob]-p
            limit=max(guard,min_dist)/scale
            if not bounds_in_range(o,p,max(limit,0. if seg is None else seg.length)):continue
            key=ob.data
            if deform:tree=BVHTree.FromObject(ob,dg)
            else:
                if key not in cache:cache[key]=BVHTree.FromObject(ob,dg)
                tree=cache[key]
            if seg is not None and seg.length>1e-9 and tree.ray_cast(p,seg,seg.length)[0] is not None:
                segments.append([f-1,f,ob.name])
            q=tree.find_nearest(p,limit)[0]
            if q is None:continue
            dist=(w@q-eye).length
            if dist<min_dist:min_dist=dist
            if ob.name not in seen or dist<seen[ob.name][0]:
                seen[ob.name]=(dist,f)
            if dist<=guard:
                flags.append([f,ob.name,round(dist,7)])
                for i,d in enumerate(dirs):
                    ray=inv.to_3x3()@d
                    if tree.ray_cast(p,ray,ray.length*edge)[0] is not None:
                        hits.append([f,i,ob.name])
        previous=local
    r=sorted([round(v[0],6),v[1],k] for k,v in seen.items())
    print(t.code,t.start,t.end,len(actors),'nearest',r[:1],'clips',len(hits),'segments',len(segments),'close',len(flags),flush=True)
    return dict(shot=t.title,start=t.start,end=t.end,objects=len(actors),clip_start_m=round(edge,6),
                radius_m=radius,nearest_m=r[:5],near=flags,clip_rays=hits,rigid_segments=segments)
def main():
    out=Path(sys.argv[sys.argv.index('--')+1])/'performance.json'
    scene=bpy.context.scene;result={}
    for codes,name,radius in groups:
        actors=subjects(name)
        assert actors,name
        for code in codes.split():
            t=next(s for s in takes if s.code==code)
            result[code]=probe(scene,t,actors,radius)
            out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print('checked',len(result),'takes',sum(s['end']-s['start']+1 for s in result.values()),'frames',out,flush=True)
if __name__=='__main__':main()
