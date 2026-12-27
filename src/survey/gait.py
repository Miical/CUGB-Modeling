"""Measure shoe drift on the baked shapes in the released film.

Run under Blender with -- /path/to/output_directory. This reads the stored
animation curves and evaluates one instance per stride mesh on integer
frames, then applies each actor's stored rotation, location and scale.
No authoring functions, pose estimators, render scripts or external data
are used. The temporary scene never gets saved in the project.

A contact pair is the same vertex no higher than 1.5 mm above the local
sole plane at both ends of a frame interval. This excludes swing and brief
flight and allows the contact patch to roll over a shoe. Distances are in
the world XY plane, relative to the actual frame-to-frame root travel.
Use paths.py for the separate road-height test. The stairs, bike riders,
sports skills and seated figures do not use these cyclic displacements.
"""
from pathlib import Path
from collections import defaultdict
import sys,json

import bpy
import numpy as np

LIMIT=.0015


def channel(o,attr,i,f):
    curve=o.animation_data.action.fcurves.find(attr,index=i)
    if curve is None:return np.full(len(f),getattr(o,attr)[i])
    return np.fromiter((curve.evaluate(float(k)) for k in f),np.float64,count=len(f))


def poses(temp,meshes,period):
    # sample the evaluated positions at each integer frame in a cycle
    # plus the closing sample. Runners with non-integer periods are
    # sampled throughout the film, without modulo or rounding.
    window=bpy.context.window
    original=window.scene
    proxies={m:bpy.data.objects.new('步态采样 '+m.name,m) for m in meshes}
    for ob in proxies.values():temp.collection.objects.link(ob)
    window.scene=temp
    result={m:[]for m in meshes}
    previous={}
    floors={m:[]for m in meshes}
    try:
        for t in range(1,max(period[m] for m in meshes)+2):
            temp.frame_set(t)
            dg=bpy.context.evaluated_depsgraph_get()
            for m,o in proxies.items():
                if t>period[m]+1:continue
                a=o.evaluated_get(dg)
                points=np.empty((len(m.vertices),3),np.float32)
                a.data.vertices.foreach_get('co',points.ravel())
                floors[m].append(float(points[:,2].min()))
                if t>1:
                    before=previous[m]
                    mask=(points[:,2]<=LIMIT)&(before[:,2]<=LIMIT)
                    result[m].append((before[mask,:2].astype(float),points[mask,:2].astype(float)))
                previous[m]=points
    finally:
        window.scene=original
        for o in proxies.values():bpy.data.objects.remove(o,do_unlink=True)
    return result,floors


def summarize(a):
    return [round(float(n)*1000,5)for n in np.percentile(a,[0,50,95,100])]


def cameras(scene):
    from mathutils import Quaternion
    markers=sorted(scene.timeline_markers,key=lambda m:m.frame)
    tracks=np.empty((scene.frame_end,16),float)
    for idx,m in enumerate(markers):
        cam=m.camera
        assert cam.data.sensor_fit=='HORIZONTAL' and not cam.parent
        assert cam.data.shift_x==cam.data.shift_y==0 and cam.rotation_mode=='QUATERNION'
        end=markers[idx+1].frame if idx+1<len(markers) else scene.frame_end+1
        frames=range(m.frame,end)
        xyz=np.column_stack([channel(cam,'location',i,frames)for i in range(3)])
        q=np.column_stack([channel(cam,'rotation_quaternion',i,frames)for i in range(4)])
        for f,x,r in zip(frames,xyz,q):
            axes=np.array(Quaternion(r).normalized().to_matrix()).T
            axes[2]*=-1
            tracks[f-1,:]=[*x,*axes.ravel(),1920*cam.data.lens/cam.data.sensor_width,
                             cam.data.clip_start,cam.data.clip_end,idx+1]
    return tracks


def projection(views,path,angles,u,v):
    # Both poses projected onto the same camera at the first exposure.
    # Use the character's support plane in both cases. Ignore vertical roll
    # and camera motion. Screen test conservatively includes occluded feet.
    def xy(pos,rot,points):
        h=(pos[:,0]+1j*pos[:,1])[:,None]+rot[:,None]*(points[:,0]+1j*points[:,1])
        d=np.stack((h.real,h.imag,np.broadcast_to(path[:,0,2,None],h.shape)),axis=-1)-views[:,None,:3]
        local=np.einsum('bvk,bjk->bvj',d,views[:,3:12].reshape(-1,3,3))
        z=local[:,:,2]
        good=(z>views[:,13,None])&(z<views[:,14,None])
        x=local[:,:,:2]*views[:,None,12:13]/np.where(good,z,1.)[:,:,None]
        return x,good&(abs(x[:,:,0])<=960)&(abs(x[:,:,1])<=540)
    a,b=xy(path[:,0],angles[:,0],u)
    c,d=xy(path[:,1],angles[:,1],v)
    return np.linalg.norm(c-a,axis=2),b&d,a


def actor(o,segments,floor,n,tracks):
    mesh=o.data
    category='runner'if mesh.name.startswith('跑步 ·')else 'scene'if '入镜帧'in o else 'campus'
    f=np.arange(o.get('入镜帧',1),o.get('离镜帧',n)+1)
    assert o.parent is None and abs(o.rotation_euler.x)+abs(o.rotation_euler.y)<1.e-6
    scale=np.asarray(o.scale)
    assert np.ptp(scale)<.00001
    path=np.column_stack([channel(o,'location',i,f)for i in range(3)])
    yaw=channel(o,'rotation_euler',2,f)
    # Work in complex numbers in XY. Changes in heading on the bends
    # contribute to measured drift, even with constant speed.
    delta=np.diff(path[:,0]+1j*path[:,1])
    rotation=np.exp(1j*yaw)*scale[0]
    frames=(f[:-1]-1)%len(segments)
    med=np.full(len(frames),np.nan)
    peak=np.full(len(frames),np.nan)
    points=0
    seen=0
    peak_px=0.
    worst_xy=None
    peak_median_px=0.
    median_xy=None
    per_frame=[]
    views=tracks[f[:-1]-1]
    # Omit the frame interval across an edit. Reject distant views
    # only when a 1.5 m horizontal margin cannot reach the frustum.
    axis=views[:,3:12].reshape(-1,3,3)
    loc=np.einsum('ijk,ik->ij',axis,path[:-1]-views[:,:3])
    far=loc[:,2]+1.5
    possible=(views[:,15]==tracks[f[1:]-1,15])&(far>views[:,13])&(loc[:,2]-1.5<views[:,14])
    possible&=(abs(loc[:,0])-1.5)*views[:,12] <=960*far
    possible&=(abs(loc[:,1])-1.5)*views[:,12] <=540*far
    for ind,(u,v)in enumerate(segments):
        if not len(u):continue
        if len(segments)>=n-1:
            if ind>=len(frames):continue
            indexes=slice(ind,ind+1)
            count=1
        else:
            indexes=np.flatnonzero(frames==ind)
            count=len(indexes)
            if not count:continue
        d=abs(delta[indexes,None]+rotation[1:][indexes,None]*(v[:,0]+1j*v[:,1])
              -rotation[:-1][indexes,None]*(u[:,0]+1j*u[:,1]))
        points+=len(u)*count
        med[indexes]=np.median(d,axis=1)
        peak[indexes]=np.max(d,axis=1)
        if not np.any(possible[indexes]):continue
        inds=np.arange(ind,ind+1)if len(segments)>=n-1 else indexes
        inds=inds[possible[inds]]
        # Stack self-contained two-frame intervals instead of pairing unrelated strides.
        paired=np.stack((path[inds],path[inds+1]),axis=1)
        rotation_pair=np.stack((rotation[inds],rotation[inds+1]),axis=1)
        drift,inside,xy=projection(views[inds],paired,rotation_pair,u,v)
        for j in np.flatnonzero(inside.any(axis=1)):
            screen=drift[j,inside[j]]
            seen+=len(screen)
            x,y=xy[j,inside[j]][screen.argmax()]
            site=[int(f[inds[j]]),round(960+float(x)),round(540-float(y))]
            normal=float(np.median(screen))
            per_frame.append(normal)
            if screen.max()>peak_px:peak_px=float(screen.max());worst_xy=site
            if normal>peak_median_px:peak_median_px=normal;median_xy=site
    keep=np.isfinite(med)
    assert keep.any()
    if category!='runner':assert keep.mean()>.75,(o.name,keep.mean())
    k=int(np.nanargmax(med))
    feet=np.array(floor)[(f-1)%len(segments)]*scale[2]
    nominal=mesh['双步距离 (m)']*scale[0]/mesh['双步帧数']
    return dict(actor=o.name,mesh=mesh.name,kind=category,span=[int(f[0]),int(f[-1])],
         intervals=len(frames),contacts=int(keep.sum()),vertex_pairs=points,
         minimum_z_relative_mm=summarize(feet),travel_error_mm=summarize(abs(abs(delta)-nominal)),
         median_patch_drift_mm=summarize(med[keep]),max_patch_drift_mm=summarize(peak[keep]),
         screen_vertex_pairs=seen,screen_peak_px=round(peak_px,5),screen_peak_fxy=worst_xy,
         screen_worst_median_px=round(peak_median_px,5),screen_worst_fxy=median_xy,
         peak_frame=int(f[k]),travel_at_peak_mm=round(1000*float(abs(delta[k])),5),
         peak_position_m=np.round(path[k],3).tolist()),med[keep],peak[keep],per_frame


def main(out):
    out.mkdir(parents=True,exist_ok=True)
    native=bpy.context.scene
    n=native.frame_end
    assert n>1 and native.render.fps==24
    tracks=cameras(native)
    cast=defaultdict(list)
    for o in native.objects:
        if o.type!='MESH' or '双步帧数'not in o.data or not o.animation_data:continue
        assert o.data.shape_keys.animation_data
        cast[o.data].append(o)
    periods={}
    for m in cast:
        curve=m.shape_keys.animation_data.action.fcurves[0]
        a,b=curve.keyframe_points
        assert curve.data_path=='eval_time' and curve.modifiers[0].type=='CYCLES'
        p=float(b.co.x-a.co.x)
        periods[m]=int(round(p)) if abs(round(p)-p)<1.e-4 else n-1
        print('CYCLE',m.name,len(cast[m]),p,periods[m],flush=True)
    temp=bpy.data.scenes.new('鞋底随动测量')
    temp.render.fps=24
    temp.frame_end=n
    seen_patches=defaultdict(list)
    rows=[];patches=defaultdict(list);edges=defaultdict(list)
    for all_frames in [False,True]:
        meshes=[m for m in cast if (periods[m]==n-1)==all_frames]
        if not meshes:continue
        poses_by_mesh,z=poses(temp,meshes,periods)
        for mesh in meshes:
            for o in cast[mesh]:
                report,med,peak,seen=actor(o,poses_by_mesh[mesh],z[mesh],n,tracks)
                seen_patches[report["kind"]].extend(seen)
                rows.append(report)
                patches[report['kind']].append(med)
                edges[report['kind']].append(peak)
    bpy.data.scenes.remove(temp)
    assert bpy.context.scene==native
    rows.sort(key=lambda r:r['actor'])
    result=dict(blender=bpy.app.version_string,threshold_m=LIMIT,frame_count=n,
        mesh_count=len(cast),actor_count=len(rows),stats='min,median,p95,max',
        note='XY on the same vertex in two frames. Relative Z is not the distance to a ray-tested road.',
        groups={},actors=rows)
    for group in sorted(patches):
        trial=[row for row in rows if row['kind']==group]
        first=max(trial,key=lambda r:r['median_patch_drift_mm'][-1])
        total=dict(actors=len(trial),intervals=sum(r['intervals']for r in trial),
                   contacts=sum(r['contacts']for r in trial),vertex_pairs=sum(r['vertex_pairs']for r in trial),
                   median_patch_drift_mm=summarize(np.concatenate(patches[group])),
                   max_patch_drift_mm=summarize(np.concatenate(edges[group])),
                   peak_actor=first['actor'],peak_frame=first['peak_frame'])
        if seen_patches[group]:
            total.update(screen_pairs=len(seen_patches[group]),
              screen_median_patch_drift_px=[round(float(x),6)for x in np.percentile(seen_patches[group],[0,50,95,100])],
              screen_max_vertex_drift_px=max(r['screen_peak_px']for r in trial))
        result['groups'][group]=total
        print('GAIT',group,total,flush=True)
    (out/'gait.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')


if __name__=='__main__':main(Path(sys.argv[sys.argv.index('--')+1]))
