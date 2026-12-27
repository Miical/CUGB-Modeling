"""Probe linked wall and roof units against the nearby base mesh. The
sampled clearance is conservative. Stainless pipes and other links outside
the test can provide additional contacts."""
import bpy
import numpy as np
from collections import defaultdict
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
import sys,json
# Match the shared data blocks by the mesh labels assigned in craft.factory.
NAMES={'pipe':'分体空调 · pipe','small':'分体空调 · small','deck':'分体空调 · deck',
       'vent0':'新风 · 风帽 0','vent1':'新风 · 风帽 1','hvac1':'风冷机组 · 1','hvac2':'风冷机组 · 2'}
def visible(layer):
    if layer.exclude or layer.collection.hide_render:return
    yield from (o for o in layer.collection.objects if not o.hide_render)
    for child in layer.children:yield from visible(child)


def equipment(out,all_objects):
    units={k:bpy.data.meshes[v] for k,v in NAMES.items()}
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    testme={m:k for k,m in units.items()}
    objs=[];bounds=[];test=[];cache={}
    for ob in all_objects:
        if ob.type!='MESH' or ob.hide_render:continue
        v=np.array([ob.matrix_world@V(pt) for pt in ob.bound_box])
        bounds.append([*v.min(0),*v.max(0)])
        if ob.data in testme:test.append(len(objs))
        objs.append(ob)
    r=[];a=np.array(bounds)
    for j in test:
        ob=objs[j];key=testme[ob.data];M=ob.matrix_world
        rays=[]
        if key in ('pipe','small'):
            for s in [-.278,.278]:
                for z in [-.347,-.514,-.245]:
                    rays.append(((s,.16,z),(0,1,0),.074 if z==-.245 else .262))
                for y in [-.136,.176,.031]:rays.append(((s,y,-.298),(0,0,-1),.043))
                rays.append(((s,.203,-.52),(0,0,-1),.059))
        elif key=='deck':
            for s in [-.278,.278]:
                for y in [-.136,.136,0]:rays.append(((s,y,-.298),(0,0,-1),.043))
        elif key.startswith('hvac'):
            for y in [-.55,.55]:
                for x in [-.64,0,.64]:rays.append(((x,y,.014),(0,0,-1),.164))
        else:
            for x in [-.27,0,.27]:rays.append(((x,0,.024),(0,0,-1),.100))
        rays=[(M@V(b),M.to_3x3()@V(t),h)for b,t,h in rays]
        ids=np.flatnonzero(((a[:,:3]<a[j,3:]+.24)&(a[:,3:]>a[j,:3]-.24)).all(axis=1))
        best=2
        for k in ids:
            if j==k:continue
            h=objs[k]
            if h.data not in cache:cache[h.data]=BVHTree.FromObject(h,deps)
            B=h.matrix_world.inverted_safe()
            for org,direc,t in rays:
                n=B.to_3x3()@direc
                point,_,_,dist=cache[h.data].ray_cast(B@org,n,.38*n.length)
                if point is None:continue
                best=min(best,(dist/n.length-t)*direc.length)
                if best<.001:break
            if best<.001:break
        r.append([ob.users_collection[0].name,key,*[round(q,3) for q in M.translation],round(best,4)])
    (out/'supports.tsv').write_text('集合\t单元\tx\ty\tz\t估计最小间隙\n'+'\n'.join('\t'.join(map(str,row)) for row in r)+'\n')

def signs(out,all_objects):
    scene=bpy.context.scene
    bpy.context.view_layer.update()
    solids=[];boxes=[];banks={};signs=[]
    deps=bpy.context.evaluated_depsgraph_get()
    for o in all_objects:
        if o.hide_render or o.type not in ('MESH','FONT'):continue
        if o.type=='FONT':
            signs.append(o);continue
        v=np.array([o.matrix_world@V(pt) for pt in o.bound_box])
        boxes.append([*v.min(axis=0),*v.max(axis=0)])
        solids.append(o)
    A=np.array(boxes)
    reports=[]
    for o in signs:
        v=np.array([o.matrix_world@V(pt) for pt in o.bound_box])
        mn,mx=v.min(axis=0),v.max(axis=0)
        hits=np.where(((A[:,3:]>mn-.41)&(A[:,:3]<mx+.41)).all(axis=1))[0]
        ms=o.matrix_world
        n=ms.to_3x3().col[2].normalized()
        base=(np.array(o.bound_box).min(axis=0)+np.array(o.bound_box).max(axis=0))*.5
        xx,yy,zz=np.ptp(np.array(o.bound_box),axis=0)*.5
        rays=[ms@V((base[0]+t*xx,base[1]+q*yy,0))+n*.28 for t in [-.937,-.77,-.444,-.115,0,.115,.444,.77,.937] for q in [-.853,0,.855]]
        observed=np.full(len(rays),-1000.)
        for i in hits:
            h=solids[i]
            if h.data not in banks:banks[h.data]=BVHTree.FromObject(h,deps)
            M=h.matrix_world.inverted_safe()
            nn=M.to_3x3()@(-n)
            for j,ray in enumerate(rays):
                pt,_,_,dist=banks[h.data].ray_cast(M@ray,nn,.71*nn.length)
                if pt is None:continue
                observed[j]=max(observed[j],.28-dist/nn.length)
        item=[o.users_collection[0].name,o.data.body,*(round(float(v),3) for v in ms.translation),round(float(zz),4),*np.round([observed.min(),np.median(observed),observed.max()],4).tolist(),int((observed>zz+.001).sum()),int((observed<-.036-zz).sum())]
        reports.append(item)
    (out/'labels.json').write_text(json.dumps(reports,ensure_ascii=False,indent=1))
    (out/'signs.tsv').write_text('集合\t字面\tx\ty\tz\t半厚\t安装板最低\t中值\t最高\t遮挡样点\t离板大于36mm\n'+'\n'.join('\t'.join(str(q).replace('\n','⏎') for q in r) for r in reports)+'\n')

if __name__=='__main__':
    out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    out.mkdir(parents=True,exist_ok=True)
    candidates=list(dict.fromkeys(visible(bpy.context.view_layer.layer_collection)))
    print('contact candidates',len(candidates),flush=True)
    signs(out,candidates)
    print('lettering probe complete',flush=True)
    equipment(out,candidates)
    print('equipment probe complete',flush=True)
