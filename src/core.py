"""Meter-based mesh construction helpers. Face colors are material slots.
All placement transforms are baked as object transforms, not runtime drivers.
"""
from math import *
from mathutils import Vector as V, Matrix, Euler
from contextlib import contextmanager
import bpy
import numpy as np
import os, sys, re, json, random, time, hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
DATA=ROOT/'data'
DB=bpy.data
scene=bpy.context.scene
ways={int(key):row for key,row in json.loads((DATA/'site.json').read_text()).items()}
boundary=ways[303][2]
mats={}
R=random.Random(1952)
choice=R.choice
u=R.uniform
def seed(key):
    R.seed(int.from_bytes(str(key).encode('utf-8'),'big')+1952)
def check(x):
    if not x: raise ValueError('geometry failed')
def clamp(x,b=0,e=1):return min(max(x,b),e)
def mix(a,b,t):return a+(b-a)*t
def extent(points):
    px,py=zip(*points)
    return (min(px)+max(px))/2,(min(py)+max(py))/2,max(px)-min(px),max(py)-min(py)
def inside(x,y,p):
    return bool(sum((ay>y)!=(by>y) and (x<(bx-ax)*(y-ay)/(by-ay)+ax)
                    for (ax,ay),(bx,by) in zip(p,p[1:]))%2)
def axis_rect(x,y,w,d):
    return [(x+w*i*.5,y+d*j*.5) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]]
def off(x,y,a,s,t):
    return x+s*cos(a)-t*sin(a),y+s*sin(a)+t*cos(a)
def circ(x,y,r,a):return x+r*cos(a),y+r*sin(a)
def norm(a,b):
    return (V(b)-V(a)).normalized()
def rgb(s):
    def conv(v):
        v=int(v,16)/255
        return v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4
    return tuple(conv(s[i:i+2]) for i in (0,2,4))+(1,)
def log(*args):print('CUGB',time.strftime('%H:%M:%S'),*args,flush=True)

def collection(path):
    global group
    node=scene.collection
    for name in path.split('/'):
        child=node.children.get(name)
        if child is None:
            child=DB.collections.new(name)
            node.children.link(child)
        node=child
    group=node
    return node
def obj(name,mesh=None):
    ob=DB.objects.new(name,mesh)
    group.objects.link(ob)
    return ob
def empty(name,pos=(0,0,0),a=0,way=None):
    ob=obj(name)
    ob.empty_display_size=.5
    ob.location=pos;ob.rotation_euler.z=a
    if way is not None:ob['OSM way']=ways[way][0]
    return ob

# Transform the local frame when constructing each building or a set of objects.
parent=None
@contextmanager
def place(name,x=0,y=0,a=0,z=0,way=None):
    global parent
    check(not verts)
    prev=parent
    parent=empty(name,(x,y,z),a,way)
    parent.parent=prev
    try:yield parent
    finally:
        if verts:flush(name+' · 细部')
        parent=prev

verts=[];faces=[];slots=[];indices={};smooth=[]
def mesh(v,f,m,soft=False):
    k=len(verts)
    verts.extend(v)
    faces.extend(tuple(i+k for i in row) for row in f)
    indices.setdefault(m,len(indices))
    slots.extend([indices[m]]*len(f))
    if soft:smooth.extend(range(len(faces)-len(f),len(faces)))
def finish(name,asset=False,bevel=0,origin=None):
    if not verts:return None
    me=DB.meshes.new(name)
    if origin is None:
        if asset:origin=(0,0,0)
        else:
            arr=np.asarray(verts,dtype=np.float32)
            lo=arr.min(axis=0);hi=arr.max(axis=0)
            origin=tuple((lo+hi)*.5)
    me.from_pydata(verts,[],faces)
    if not asset:me.transform(Matrix.Translation(-V(origin)))
    for m in indices:me.materials.append(mats[m])
    me.polygons.foreach_set('material_index',np.asarray(slots,dtype=np.int32))
    if smooth:
        soft=np.zeros(len(slots),dtype=np.bool_);soft[smooth]=True
        me.polygons.foreach_set('use_smooth',soft)
    me.update()
    verts.clear();faces.clear();slots.clear();indices.clear();smooth.clear()
    if asset:return me
    ob=obj(name,me);ob.parent=parent;ob.location=origin
    if bevel:
        mod=ob.modifiers.new('倒角','BEVEL');mod.width=bevel;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.63;mod.harden_normals=False
    return ob
flush=finish
def put(asset,loc,rot=0,scale=1,name=None):
    o=obj(name or asset.name,asset);o.parent=parent;o.location=loc
    if type(rot) in (tuple,list,Euler):o.rotation_euler=rot
    else:o.rotation_euler.z=rot
    o.scale=(scale,)*3 if np.isscalar(scale) else scale
    return o

# Standard winding: bottom then top, each ring CCW in plan
boxfaces=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def box(x,y,z,w,d,h,m,a=0):
    if min(w,d,h)<=0:raise ValueError((x,y,z,w,d,h,m))
    if not a:
        x1,x2=x-w*.5,x+w*.5;y1,y2=y-d*.5,y+d*.5
        p=((x1,y1),(x2,y1),(x2,y2),(x1,y2))
    else:
        c=cos(a);s=sin(a);wx=c*w*.5;wy=s*w*.5;dx=-s*d*.5;dy=c*d*.5
        p=((x-wx-dx,y-wy-dy),(x+wx-dx,y+wy-dy),(x+wx+dx,y+wy+dy),(x-wx+dx,y-wy+dy))
    k=len(verts);verts.extend((a,b,c) for c in (z-h*.5,z+h*.5) for a,b in p)
    faces.extend(((k,k+3,k+2,k+1),(k+4,k+5,k+6,k+7),(k,k+1,k+5,k+4),
                  (k+1,k+2,k+6,k+5),(k+2,k+3,k+7,k+6),(k+3,k,k+4,k+7)))
    slots.extend((indices.setdefault(m,len(indices)),)*6)
def base(x,y,z,w,d,h,m,a=0):box(x,y,z+h*.5,w,d,h,m,a)
def slab(x,y,z,w,d,t,m,a=0):box(x,y,z-t*.5,w,d,t,m,a)
def face(pts,m):mesh(pts,[tuple(range(len(pts)))],m)
def quad(a,b,c,d,m):mesh([a,b,c,d],[(0,1,2,3)],m)
def strip(x,y,X,Y,z,w,h,m):
    length=hypot(X-x,Y-y)
    if length>.0005:box((x+X)*.5,(y+Y)*.5,z,length,w,h,m,atan2(Y-y,X-x))
def bar(A,B,w,d,m):
    a=V(A);b=V(B);dr=(b-a).normalized()
    e=dr.cross(V((0,0,1)))
    if e.length<.01:e=V((1,0,0))
    e.normalize();f=dr.cross(e)*(.5*d);e*=w*.5
    mesh([p+q for p in (a,b) for q in (-e-f,e-f,e+f,-e+f)],boxfaces,m)
rings={}
def circle(n):
    if n not in rings:rings[n]=[(cos(i*tau/n),sin(i*tau/n)) for i in range(n)]
    return rings[n]
def bridge(n,closed=True,off=0):
    return [(i+off,(i+1)%n+off,(i+1)%n+n+off,i+n+off) for i in range(n if closed else n-1)]
def rod(A,B,r,m,n=8,r2=None,soft=True,caps=True):
    a=V(A);b=V(B);d=(b-a).normalized()
    if not d.length:return
    e=d.orthogonal().normalized();f=d.cross(e)
    ring=[e*x+f*y for x,y in circle(n)]
    points=[p+v*l for p,l in [(a,r),(b,r if r2 is None else r2)] for v in ring]
    mesh(points,bridge(n),m,soft)
    if caps:
        k=len(verts)-n*2;faces.extend((tuple(range(k+n-1,k-1,-1)),tuple(range(k+n,k+2*n))))
        slots.extend([indices[m]]*2)
def pole(x,y,z,h,r,m,n=10,r2=None,soft=True):
    rod((x,y,z),(x,y,z+h),r,m,n,r2,soft)
def lathe(x,y,profile,m,n=20):
    v=[(x+r*i,y+r*j,z) for z,r in profile for i,j in circle(n)]
    mesh(v,[f for j in range(len(profile)-1) for f in bridge(n,True,j*n)],m,True)
def arc(x,y,z,r,w,m,start=0,end=tau,n=64,ry=None):
    ry=ry if ry else r
    v=[(x+(r+k)*cos(t),y+(ry+k)*sin(t),z) for j in range(n+1) for t in [start+(end-start)*j/n] for k in (-w/2,w/2)]
    mesh(v,[(i,i+1,i+3,i+2) for i in range(0,n*2,2)],m)
def loop(x,y,z,r,t,m,n=18,axis='z',start=0,end=tau):
    v=[]
    for j in range(n+1):
        a=start+(end-start)*j/n
        i=r*cos(a);k=r*sin(a)
        v.append(dict(z=(x+i,y+k,z),x=(x,y+i,z+k),y=(x+i,y,z+k))[axis])
    for a,b in zip(v,v[1:]):rod(a,b,t,m,6,caps=False)
def path(points,r,m,n=8):
    for a,b in zip(points,points[1:]):rod(a,b,r,m,n)
def extrude(p,z,h,m):
    p=list(p)
    if p[0]==p[-1]:p=p[:-1]
    if sum(a*d-b*c for (a,b),(c,d) in zip(p,p[1:]+p[:1]))<0:p=p[::-1]
    n=len(p)
    mesh([(x,y,k) for k in [z,z+h] for x,y in p],[tuple(reversed(range(n))),tuple(range(n,2*n))]+bridge(n),m)
    return p+p[:1]
def blob(x,y,z,w,d,h,m,n=10,rings=6,jitter=0,soft=True):
    v=[(x,y,z-h)];f=[]
    for j in range(1,rings):
        a=pi*(j/rings-.5)
        for i in range(n):
            b=tau*(i+.24*(j%2))/n;l=(u(1-jitter,1+jitter) if jitter else 1)*cos(a)
            v.append((x+w*cos(b)*l,y+d*sin(b)*l,z+h*sin(a)))
            if j>1:
                k=(j-2)*n+i+1;t=(j-2)*n+(i+1)%n+1;f.append((k,t,t+n,k+n))
            else:f.append((0,(i+1)%n+1,i+1))
    k=len(v);v.append((x,y,z+h));f.extend((k-n+i,k-n+(i+1)%n,k) for i in range(n))
    mesh(v,f,m,soft)
def toroid(x,y,z,rr,r,m,axis='z',n=24,k=6):
    v=[];f=[]
    for i,(a,b) in enumerate(circle(n)):
        for j,(c,d) in enumerate(circle(k)):
            p=(rr+c*r)*a;q=(rr+c*r)*b;s=d*r
            v.append({'z':(x+p,y+q,z+s),'x':(x+s,y+p,z+q),'y':(x+p,y+s,z+q)}[axis])
            l=i*k;m0=(i+1)%n*k
            f.append((l+j,m0+j,m0+(j+1)%k,l+(j+1)%k))
    mesh(v,f,m,True)
def curve(name,coords,rad,m,closed=False):
    c=DB.curves.new(name,'CURVE');c.dimensions='3D'
    c.bevel_depth=rad;c.bevel_resolution=1;c.resolution_u=8;c.materials.append(mats[m])
    p=c.splines.new('BEZIER');p.bezier_points.add(len(coords)-1)
    for b,xyz in zip(p.bezier_points,coords):
        b.co=xyz;b.handle_left_type=b.handle_right_type='AUTO'
    p.use_cyclic_u=closed
    o=obj(name,c);o.parent=parent;return o

# Local fonts packed on save. DejaVu Serif uses Bitstream Vera, others OFL.
fonts={}
def font(which):
    if which not in fonts:
        file={'楷':'Iansui-Regular.ttf','印':'NotoSansCJKsc-Medium.otf','书':'MaShanZheng.ttf','衬':'DejaVuSerif.ttf'}[which]
        fonts[which]=DB.fonts.load(str(DATA/'fonts'/file))
    return fonts[which]
labels=[]
def text(body,x,y,z,w,h,m,a=0,depth=.018,style='印',tilt=0,spacing=1,bevel=.0018):
    label=''.join(body.splitlines())
    c=DB.curves.new(label,'FONT');c.font=font(style);c.body=body;c.align_x='CENTER';c.align_y='CENTER'
    c.space_character=spacing;c.extrude=depth;c.resolution_u=6;c.bevel_depth=bevel;c.bevel_resolution=1
    c.materials.append(mats[m])
    o=obj('铭 · '+label,c);o.parent=parent;o.rotation_euler=(pi/2+tilt,0,a);o.location=(x,y,z)
    labels.append((o,w,h))
    return o
def typeset():
    bpy.context.view_layer.update()
    for o,w,h in labels:
        v=[V(pt) for pt in o.bound_box]
        dx=v[6].x-v[0].x;dy=v[6].y-v[0].y
        assert min(dx,dy)>.0001,(o.name,dx,dy)
        o.scale=(w/dx,h/dy,1)
        o.location-=o.rotation_euler.to_matrix()@V(((v[6].x+v[0].x)*o.scale.x/2,(v[6].y+v[0].y)*o.scale.y/2,0))
    labels.clear()
    for c in DB.collections:
        if c.get("默认隐藏",False):
            c.hide_viewport=True
            c.hide_render=True
    bpy.context.view_layer.update()
def reflect_layout(path,name,way=None):
    collection(path);seed(name)
    return place(name,way=way)
