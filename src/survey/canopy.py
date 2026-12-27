"""Independent crown clearance check in Blender.

Tests tree vertices against oriented architectural boxes reconstructed from
the actual base meshes. Does not measure visibility or guarantee clearance
at wires, fences, pitched roofs, fine details or loose leaves between samples.
"""
from collections import defaultdict
from pathlib import Path
from math import *
import os,sys,re,json,time
import numpy as np
import bpy

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT)not in sys.path:sys.path.insert(0,str(ROOT))
import botany

def matrix(o):return np.asarray(o.matrix_world,dtype=np.float32)
def coordinates(me):
    c=np.empty(len(me.vertices)*3,np.float32)
    me.vertices.foreach_get('co',c)
    return c.reshape(-1,3)

def solids(me):
    # box() and extrude() consist of a reversed base, a positive top
    # and a rim. Select adjacent pairs with exactly four vertices each.
    N=len(me.polygons)
    if N<6:return
    starts=np.empty(N,np.int32)
    me.polygons.foreach_get('loop_start',starts)
    rows=np.diff(starts)==4
    s=starts[:-2][rows[:-1]&rows[1:]]
    if not len(s):return
    a=np.empty(len(me.loops),np.int32)
    me.loops.foreach_get('vertex_index',a)
    keep=(a[s+1]==a[s+4]-1)&(a[s+4]+3==a[s+7])&(a[s+4]+1==a[s+5])&(a[s+2]+2==a[s+4])
    s=s[keep]
    if not len(s):return
    v=coordinates(me)
    corners=v[a[s+4,None]+np.arange(-4,4,dtype=np.int32)]
    # Skip small repetitive window trim and mechanical fittings early.
    w=np.ptp(corners[:,:,:2],axis=1).max(axis=1)
    h=np.ptp(corners[:,:,2],axis=1)
    q=corners[(w>.61)&(h>.086)]
    return q if len(q) else None

def architecture(objects):
    cache={};parts=[];labels=[]
    for o in objects:
        if o.type!='MESH' or o.hide_render:continue
        me=o.data
        if me not in cache:cache[me]=solids(me)
        if cache[me] is None:continue
        v=cache[me]
        M=matrix(o)
        if max((M[2,:3]@p)+M[2,3]for p in o.bound_box)<1.55:continue
        q=(v.reshape(-1,3)@M[:3,:3].T+M[:3,3]).reshape(-1,8,3)
        h=q[:,:,2]
        good=(np.ptp(h[:,:4],axis=1)<.026)&(np.ptp(h[:,4:],axis=1)<.026)&(h[:,4]>1.55)&(h[:,0]<31.)
        q=q[good]
        if not len(q):continue
        e=q[:,1,:2]+q[:,2,:2]-q[:,0,:2]-q[:,3,:2]
        u=e/np.maximum(.0001,np.linalg.norm(e,axis=1,keepdims=True))
        M=np.stack((u,np.stack((-u[:,1],u[:,0]),axis=1)),axis=1)
        v=q[:,:4,:2]
        centre=v.mean(axis=1)
        uv=(v-centre[:,None,:])@np.swapaxes(M,1,2)
        L,W=np.max(np.abs(uv),axis=1).T
        z=q[:,0,2];Z=q[:,4,2]
        keep=((np.minimum(L,W)>.116)&(np.maximum(L,W)>.478)&(Z-z>1.19))|((np.minimum(L,W)>.536)&(np.maximum(L,W)>1.12)&(Z-z>.12))
        if not np.any(keep):continue
        b=np.c_[centre,L,W,u,z,Z,v.min(axis=1),v.max(axis=1)][keep]
        parts.append(b)
        labels.extend([o.name]*len(b))
    return np.concatenate(parts),np.array(labels,dtype=object)

def gather():
    scene=bpy.context.scene
    groups=['01','02','03','04','05','07 · 学生','08','09 · 社']
    structures=[o for c in scene.collection.children if any(c.name.startswith(p)for p in groups)for o in c.all_objects]
    trees=[o for o in scene.objects if o.type=='MESH' and re.fullmatch(r'(.+)[0-9] · [远近].*',o.data.name) and o.data.name.split(' · ')[0][:-1] in botany.profiles]
    return trees,*architecture(structures)

def depth(v,boxes,margin=.0,full=False):
    # Clip progressively against the principal bounding slabs. Preserve
    # object IDs only for the ones actually touched by a point.
    x,y,z=v.T
    bounds=np.r_[v.min(axis=0),v.max(axis=0)]
    result={}
    for k,(a,b,w,d,c,s,h,H,x0,y0,x1,y1) in enumerate(boxes):
        if x0-margin>=bounds[3] or x1+margin<=bounds[0]or y0-margin>=bounds[4] or y1+margin<=bounds[1] or h-margin>=bounds[5]or H+margin<=bounds[2]:continue
        vmask=(x>x0-margin)&(x<x1+margin)&(y>y0-margin)&(y<y1+margin)&(z>h-margin)&(z<H+margin)
        if not vmask.any():continue
        xx=x[vmask]-a;yy=y[vmask]-b;zz=z[vmask]
        dep=np.minimum.reduce((w-abs(xx*c+yy*s),d-abs(yy*c-xx*s),zz-h,H-zz))
        if dep.max()>-margin:result[k]=(int((dep>-margin).sum()),round(float(dep.max()),4))
    return result

def nearby(p,boxes,r=16):
    x,y,z=p
    return np.flatnonzero((boxes[:,8]<x+r)&(boxes[:,10]>x-r)&(boxes[:,9]<y+r)&(boxes[:,11]>y-r))

def run(dest):
    t=time.monotonic()
    trees,boxes,labels=gather()
    print('ARBOUR',len(trees),len(boxes),round(time.monotonic()-t,3),flush=True)
    rows=[];stat=[];cache={};all_trees=[]
    for o in trees:
        M=matrix(o);p=M[:3,3]
        x,y,z=p.tolist()
        me=o.data
        if not (-651<x<407 and -272<y<193):continue
        desc=[o.name,me.name,round(x,3),round(y,3),round(z,3),o.users_collection[0].name]
        all_trees.append(desc)
        k=nearby(p,boxes)
        if len(k)==0:continue
        if me not in cache:cache[me]=coordinates(me)
        world=cache[me]@M[:3,:3].T+p
        d=depth(world,boxes[k])
        if d:
            for j,(count,q) in d.items():rows.append([*desc,labels[k[j]],count,q])
            stat.append([*desc,sum(item[0] for item in d.values()),max(item[1]for item in d.values())])
    for label,items in [('structure',rows),('crown',stat),('trees',all_trees)]:
        (dest/(label+'.json')).write_text(json.dumps(items,ensure_ascii=False))
    print('ARBOUR',len(all_trees),len(rows),len(stat),'secs',round(time.monotonic()-t,3),flush=True)
if __name__=='__main__':
    run(Path(sys.argv[-1]))
