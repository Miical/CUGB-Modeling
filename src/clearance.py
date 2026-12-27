"""Orient trees toward free space, keeping editable, shared crowns.

The support map bounds every vertex above and below the height of an
obstacle. A vector toward the nearest point on each wall gives a separating
axis. The stem origin and height stay unchanged. Several variants share one
directionally grown form per species near a particularly close wall.
"""
from core import *
import botany
from survey.canopy import coordinates, matrix, nearby, gather
from collections import Counter

bins=144
step=tau/bins
dz=.22
supports={}
pruned={}

def envelope(me):
    if me in supports:return supports[me]
    x,y,z=coordinates(me).T
    height=np.maximum(0,np.floor(z/dz).astype(int))
    radius=np.zeros((height.max()+1,bins),dtype=np.float32)
    index=np.floor(np.arctan2(y,x)/step).astype(int)%bins
    np.maximum.at(radius,(height,index),np.hypot(x,y))
    # Round outwards by a full angular sector for point and wall quantization.
    w=radius.copy()
    for r in range(1,bins//4+1):
        w=np.maximum(w,np.maximum(np.roll(radius,r,1),np.roll(radius,-r,1))*cos((r-1)*step))
    supports[me]=w
    return w

def trained(original):
    kind=original.name.split(' · ')[0][:-1]
    far=' · 远' in original.name
    if (kind,far) in pruned:return pruned[kind,far]
    # With the wall facing local +X, the stem leans into the open,
    # and branches on the wall side remain short. Preserve branch joints.
    me=original.copy()
    me.name=kind+'4 · '+('远' if far else '近')+' · 临墙'
    H,D,r=botany.profiles[kind][:3]
    v=coordinates(me)
    x=v[:,0];z=v[:,2]
    x-=np.minimum(1,np.maximum(0,(z-.23)/(H*.61)))**1.37*(.431*D)
    x[:]=np.minimum(0,x)+np.tanh(np.maximum(x,0)/(.219*D))*(.219*D)
    me.vertices.foreach_set('co',v.ravel())
    me.update()
    pruned[kind,far]=me
    botany.stock[kind,3,int(far)]=me
    return me

def constraints(o,M,p,b):
    x,y,z=p
    a,l,w,d,c,s,h,H=b[:,:8].T
    dx=a-x;dy=l-y
    du=dx*c+dy*s;dv=dy*c-dx*s
    A=du-np.clip(du,-w,w)
    B=dv-np.clip(dv,-d,d)
    g=np.hypot(A,B)
    height=M[2,2]
    mask=(H>z+.18)&(h<z+height*(o.bound_box[1][2]+.14))&(g<envelope(o.data).max()*max(o.scale.x,o.scale.y)*1.75+.1)
    if not mask.any():return
    theta=np.arctan2(A*s+B*c,A*c-B*s)
    return np.c_[theta,np.maximum(0,g-.048),(h-z-.05)/height,(H-z+.05)/height][mask].astype(float)

def optimum(me,limits,phi,sx,sy):
    env=envelope(me)
    ratio=np.ones(bins,dtype=float)
    shift=np.arange(bins)*step
    for angle,g,z,Z in limits:
        if g<.03:continue
        w=env[max(0,floor(z/dz)):floor(Z/dz)+1]
        if not len(w):continue
        width=w.max(axis=0)
        if g>=max(sx,sy)*width.max():continue
        ca=cos(angle-phi);sa=sin(angle-phi)
        # Original anisotropic dimensions are retained in local axes.
        x=sx*(ca*np.cos(shift)+sa*np.sin(shift))
        y=sy*(sa*np.cos(shift)-ca*np.sin(shift))
        idx=np.floor(np.arctan2(y,x)/step).astype(int)%bins
        need=width[idx]*np.hypot(x,y)
        ratio=np.minimum(ratio,g/np.maximum(need,.000001))
    j=np.argmax(ratio-.012*np.abs(np.sin(shift*.5)))
    return float(ratio[j]),float(shift[j])

def build():
    bpy.context.view_layer.update()
    trees,boxes,labels=gather()
    counts=Counter()
    for o in trees:
        M=matrix(o);p=M[:3,3]
        if not(-651<p[0]<407 and -272<p[1]<193):continue
        ids=nearby(p,boxes,18)
        if not len(ids):continue
        limits=constraints(o,M,p,boxes[ids])
        if limits is None:continue
        a=atan2(M[1,0],M[0,0])
        sx,sy,sz=o.scale
        size,angle=optimum(o.data,limits,a,sx,sy)
        if size==1. and angle==0.:continue
        if size<.765:
            me=trained(o.data)
            r,b=optimum(me,limits,a,sx,sy)
            if r>size+.084:
                size,angle=r,b
                o.data=me
                counts['偏冠']+=1
        if size<.62:
            log('窄间距',o.data.name,*[round(float(q),3) for q in (p[0],p[1],size)])
        size=max(.56,size)
        o.rotation_euler.z+=angle
        if size<1.:o.scale=(sx*size,sy*size,sz)
        counts['定向' if size==1. else '缩冠']+=1
    log('建筑净距',len(trees),len(boxes),dict(counts))
    supports.clear()
