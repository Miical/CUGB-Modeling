"""Run in Blender after loading the campus. No render or scene mutation.
blender -b --disable-autoexec campus.blend --python-exit-code 1 -P .../clearpath.py -- result.json

Static geometry evaluated once. Every film frame checked against a broad
phase of boxes, then local-space triangles. Compare a 5 x 3 grid of short
rays to detect foreground occluders. Treat animated pedestrians and moving
traffic separately by conservative capsules and horizontal discs.
"""
from pathlib import Path
import sys,json
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from itinerary import takes

def log(*a):print(*a,flush=True)
def to_list(x):return np.round(x,5).tolist()
def gather(scene,dg):
    fixed=[];dynamic=[]
    def visit(c):
        # Near-field deformers are checked in performance.py against the
        # evaluated geometry, including the moving sphere and field book.
        if c.name in ('一叶 · 银杏','14 · 序与跋','草坪合影','罚球练习','顶绳训练','九层 · 偏光显微镜实验室','显微 · 干涉色','秋时广场 · 上阶','冬旭 · 秋晨草地'):return
        if c.hide_render:return
        for o in c.objects:
            if c.name=='摇篮路 · 骑行':
                if o.type=='EMPTY' and not o.parent:
                    assert o.name.startswith('摇篮路 · 骑行') and o.animation_data
                    dynamic.append(o)
                continue
            if o.type not in ('MESH','CURVE','FONT','SURFACE') or not o.visible_camera:continue
            if o.get('球径 (m)') or o.name.startswith(('窗光 · 浮尘','飘落 · 银杏','晨霭 · ')):continue
            if o.animation_data and o.animation_data.action:
                if any(f.data_path=='location' for f in o.animation_data.action.fcurves):
                    assert not o.parent
                    dynamic.append(o);continue
            if not o.hide_render:fixed.append(o)
        for kid in c.children:visit(kid)
    visit(scene.collection)
    fixed=list(dict.fromkeys(fixed));dynamic=list(dict.fromkeys(dynamic))
    boxes=[]
    for ref in fixed:
        o=ref.evaluated_get(dg)
        M=np.asarray(o.matrix_world,dtype=np.float64)
        pts=np.asarray(o.bound_box,dtype=np.float64)@M[:3,:3].T+M[:3,3]
        boxes.append((pts.min(axis=0),pts.max(axis=0)))
    lo,hi=np.moveaxis(np.asarray(boxes),1,0)
    log('static',len(fixed),'dynamic',len(dynamic))
    return fixed,lo,hi,dynamic

def movement(objects,F,eyes):
    crowd=[];cars=[];riders=[]
    for o in objects:
        drive=o.name.startswith('学院路 ·')
        riding=o.name.startswith('摇篮路 · 骑行')
        assert drive or riding or o.data.name.startswith(('秋日 ·','跑步 ·')),o.name
        # All traffic restricted to the six central lanes of Xueyuan Rd.
        # Evaluate horizontal distance to the vehicle centre conservatively.
        q=np.flatnonzero((eyes[:,2]<4.)&(eyes[:,0]>400)) if drive else np.arange(len(F))
        c=o.animation_data.action.fcurves
        if drive or c.find('hide_render') is not None:
            active=c.find('hide_render')
            q=q[[active.evaluate(int(i))<.5 for i in F[q]]]
        if not len(q):continue
        pos=np.array([[c.find('location',index=j).evaluate(int(i)) for i in F[q]] for j in range(3)]).T
        delta=eyes[q]-pos
        if riding:delta[:,2]+=pos[:,2]  # Root is at the rear axle.
        h=2.5 if drive else 2.17 if riding else 1.98*max(o.scale)
        delta[:,2]-=delta[:,2].clip(0,h)
        d=np.linalg.norm(delta,axis=1)
        k=d.argmin()
        (cars if drive else riders if riding else crowd).append((round(float(d[k]),4),int(F[q[k]]),o.name))
    return sorted(crowd),sorted(cars),sorted(riders)

def scan(dg,fixed,lo,hi,dynamic,t,models):
    F=np.arange(t.start,t.end+1)
    eye,target=np.moveaxis(np.array([t.at(i/(t.length-1))for i in range(t.length)]),1,0)
    sector=.104 if t.code in ('route','letter') else 2.65
    chosen=np.flatnonzero(np.all((hi>=eye.min(axis=0)-sector)&(lo<=eye.max(axis=0)+sector),axis=1))
    probe=[(x,y,-1.)for x in np.linspace(-18/t.lens,18/t.lens,5)for y in np.linspace(-10.125/t.lens,10.125/t.lens,3)]
    rotations=[(Vector(b)-Vector(a)).to_track_quat('-Z','Y').to_matrix()for a,b in zip(eye,target)]
    if t.code=='gates':
        import southflight
        from mathutils import Matrix
        rotations=[m @ Matrix.Rotation(southflight.roll(j),3,'Z') for j,m in enumerate(rotations)]
    raw=np.array(probe)
    rays=(np.array(rotations)@(raw/np.linalg.norm(raw,axis=1)[:,None]).T).transpose(0,2,1)
    stopped=np.full((len(F),len(probe)),max(1.6,sector))
    nearest=[];crossing=[];obstruction=[]
    for j in chosen:
        mask=((eye+sector>=lo[j])&(eye-sector<=hi[j])).all(axis=1)
        if not mask.any():continue
        ob=fixed[j]
        o=ob.evaluated_get(dg)
        M=o.matrix_world
        inv=M.inverted_safe()
        scale=min(map(abs,M.to_scale()))
        if scale<1e-6:continue
        if o.data not in models:
            models[o.data]=BVHTree.FromObject(ob,dg)
        tree=models[o.data]
        local=np.asarray(inv,dtype=np.float64)
        mat=local[:3,:3]
        pos=eye@mat.T+local[:3,3]
        best=(sector,None)
        for k in np.flatnonzero(mask):
            origin=Vector(pos[k])
            p,_,_,dist=tree.find_nearest(origin,sector/scale)
            if p is None:continue
            d=(M@p-Vector(eye[k])).length
            if d<best[0]:best=(d,int(F[k]))
            if k+1<len(F):
                seg=Vector(pos[k+1])-origin
                if tree.ray_cast(origin,seg,seg.length)[0] is not None:crossing.append((int(F[k]),ob.name))
            for i,u in enumerate(rays[k]@mat.T):
                dest=Vector(u)
                v,_,_,dd=tree.ray_cast(origin,dest,dest.length*stopped[k,i])
                if v is None:continue
                length=dd/dest.length
                stopped[k,i]=min(length,stopped[k,i])
                if length<1.6:obstruction.append((round(length,4),int(F[k]),i,ob.name))
        if best[1] is not None:nearest.append((round(best[0],4),best[1],ob.name))
    crowd,cars,riders=movement(dynamic,F,eye)
    velocity=24*np.linalg.norm(np.diff(eye,axis=0),axis=1)
    # Relative angle between rotation matrices, insensitive to quaternion sign.
    a=np.array(rotations)
    angles=24*np.degrees(np.arccos(np.clip(((a[:-1]*a[1:]).sum(axis=(1,2))-1)/2,-1.,1.)))
    nearest.sort();obstruction.sort()
    result=dict(scope="stage_evaluated_separately" if sector<1 else "campus",name=t.title,start=t.start,end=t.end,metres=round(t.travel(),4),
                min_max_speed=to_list(np.array([velocity.min(),velocity.max()])),peak_deg_s=round(float(angles.max()),4),
                surfaces=nearest[:8],crowd=crowd[:3],cars=cars[:2],riders=riders[:3],crossing=crossing,block=obstruction[:6],
                blocked_rays_under_1_6m=int((stopped<1.6).sum(axis=1).max()))
    log(t.code,'static',nearest[:1],'people',crowd[:1],'cars',cars[:1],'riders',riders[:1],'through',len(crossing),'block',obstruction[:1],'peak°',result['peak_deg_s'])
    return result

def main():
    path=Path(sys.argv[sys.argv.index('--')+1])
    if path.is_dir():path=path/'clearpath.json'
    dg=bpy.context.evaluated_depsgraph_get()
    models={}
    g=gather(bpy.context.scene,dg)
    result={t.code:scan(dg,*g,t,models) for t in takes}
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    log('tested',len(result),'takes',takes[-1].end,'frames',len(models),'BVHs',path)

if __name__=='__main__':main()
