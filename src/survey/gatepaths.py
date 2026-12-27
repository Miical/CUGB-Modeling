"""Measure the 9 long-take extras in the saved south-flight camera.
Use a conservative sphere around each student's shoe and body instead
of point sampling the centre alone. No occlusion is assumed. Run in
Blender with -- output_directory after loading CUGB-Campus.blend.
"""
import json,sys,bpy,numpy as np
from mathutils import Vector,Quaternion
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from survey.paths import scan
from itinerary import takes
def ranges(mask,first):
    idx=np.flatnonzero(mask)
    if not len(idx):return []
    return [[int(v[0])+first,int(v[-1])+first] for v in np.split(idx,np.where(np.diff(idx)>1)[0]+1)]
def main(out):
    t=takes[57]; assert t.code=='gates'
    frames=range(t.start,t.end+1)
    d={}
    scan(out/'gate-ground.json',shot=t,stride=1,details=d)
    assert len(d)==9
    cam=next(m.camera for m in bpy.context.scene.timeline_markers if m.frame==t.start)
    assert cam.rotation_mode=='QUATERNION' and cam.data.shift_x==cam.data.shift_y==0.
    c=cam.animation_data.action.fcurves
    def values(key,n,f):return [c.find(key,index=i).evaluate(f) for i in range(n)]
    eye=np.array([values('location',3,f) for f in frames])
    rot=np.array([Quaternion(values('rotation_quaternion',4,f)).normalized().to_matrix() for f in frames])
    bx=.5*cam.data.sensor_width/cam.data.lens
    by=bx*9/16
    def inside(pt,radius):
        x,y,z=np.einsum('ij,ijk->ik',pt-eye,rot).T
        return (z<radius)&(abs(x)+z*bx<radius*np.hypot(1,bx))&(abs(y)+z*by<radius*np.hypot(1,by))
    report={}
    import ctypes as ct
    from survey import sight
    sight.install()
    sight.passer.sightline.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p]
    sight.passer.sightline.restype=None
    # Use metres for the interior grid and report the fractional depth of
    # the nearest obstruction. End just short of each target in case it is
    # exactly on a path or the southern curb.
    def blocked(eyes,targets):
        eyes=np.ascontiguousarray(eyes,dtype=np.float32)
        targets=np.ascontiguousarray(targets,dtype=np.float32)
        hit=np.full(len(eyes),np.nan,np.float32)
        sight.passer.sightline(eyes.ctypes.data,targets.ctypes.data,len(eyes),hit.ctypes.data)
        assert np.isfinite(hit).all() and np.all(hit>=0)
        return hit
    def uv(p):
        x,y,z=np.einsum('ij,ijk->ik',p-eye,rot).T
        return np.array([960-x*960/(bx*z),540+y*540/(by*z)]).T
    def probe(p,q,h):
        if not q.any():return {}
        dp=np.array([[x,y,z] for x in (-.28,0,.28) for y in (-.28,0,.28)
                     for z in (.035,.13,.27,.52,.82,1.25,1.48,1.75,1.9)])
        tests=p[q,None,:]+dp
        targets=tests.reshape(-1,3)
        eyes=np.repeat(eye[q],len(dp),axis=0)
        hits=blocked(eyes,targets)
        sep=((1-hits)*np.linalg.norm(targets-eyes,axis=1)).reshape(len(tests),len(dp))
        open_body=sep.min(axis=1)<.02
        open_feet=sep[:,dp[:,2]<.3].min(axis=1)<.02
        correction=np.zeros_like(p)
        correction[:,2]=abs(h).max(axis=1)
        shift=np.linalg.norm(uv(p+correction)-uv(p),axis=1)[q]
        return dict(frames=int(q.sum()),n=len(hits),feet=int(open_feet.sum()),body=int(open_body.sum()),
          min_blocker=round(float(sep.min()),3),max_px=round(float(shift.max()),4),
          open_foot_px=round(float(shift[open_feet].max()),4) if open_feet.any() else None)
    for name,(p,h,raw) in d.items():
        torso=inside(p+[0,0,.93],1.35)
        foot=inside(p,.75)
        high=abs(h).max(axis=1)>.018
        rec=dict(foot_window=ranges(foot,t.start),body_window=ranges(torso,t.start),
           deviation_window=ranges(high,t.start),candidate=ranges(high&foot,t.start),
           possible_shoe_max_mm=round(float(abs(h[foot]).max())*1000,3) if foot.any() else None,
           total_max_mm=round(float(abs(h).max())*1000,3),
           near=[(j,ob,f,bool(torso[f-t.start]))for j,ob,f,_ in raw['static'] if j<.46],
           pairs=[(j,ob,f,bool(torso[f-t.start]))for j,ob,f in raw['passing'] if j<1.07])
        rec['line_test']=probe(p,foot&high,h)
        rec['distant_test']=probe(p,torso&(np.array(frames)>=4650),h)
        report[name]=rec
        print(name,rec,flush=True)
    (out/'gate-screen.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main(Path(sys.argv[sys.argv.index('--')+1]))
