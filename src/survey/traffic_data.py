"""Read a local directory produced by traffic_scan.py. Last CLI argument is the directory."""
from pathlib import Path
import json
import numpy as np
import sys
D=Path(sys.argv[-1])
drivers,actors=json.loads((D/'active.json').read_text())
cams=np.load(D/'cameras.npy')
shots=json.loads((D/'shots.json').read_text())
q=np.load(D/'pos.npy',mmap_mode='r')
driver=q[:,0].astype(np.int32);frame=q[:,1].astype(np.int32)
x,y,z,rot=q[:,2:].T
c=np.cos(rot);s=np.sin(rot)
models=np.array([v[1]for v in drivers],dtype=np.int32)
dim=np.maximum(-np.array([v[4]for v in actors]),np.array([v[5]for v in actors]))
wx,wy,wz=dim[models[driver]].T
hw=np.abs(c)*wx+np.abs(s)*wy
hh=np.abs(s)*wx+np.abs(c)*wy
laneidx=np.full(len(drivers),-1,dtype=np.int32)
for flag,offset in [('南行',0),('北行',3)]:
 seq=sorted((v[5][0][1],i)for i,v in enumerate(drivers)if flag in v[0])
 j=offset
 for k,(v,i)in enumerate(seq):
  if k and v-seq[k-1][0]>1.:j+=1
  laneidx[i]=j
 assert j==offset+2
lane=laneidx[driver]
far_clip=np.array([float(p[7]) for p in shots])
def point_camera(points,f):
 v=cams[f-1]
 p=np.einsum('ij,ijk->ik',points-v[:,2:5],v[:,5:14].reshape(-1,3,3))
 d=-p[:,2]
 w=d*v[:,15]/v[:,14]/2
 u=p[:,0]/np.maximum(1e-5,w)
 a=p[:,1]/np.maximum(1e-5,w*.5625)
 return u,a,d,w,v[:,1].astype(int)
def camera(ix):
 u,v,d,w,m=point_camera(np.stack([x[ix],y[ix],z[ix]+.75],axis=1),frame[ix])
 rad=np.sqrt(hw[ix]**2+hh[ix]**2+1.1**2)
 # Conservative sphere vs planes with signs preserved behind camera.
 a=cams[frame[ix]-1,15]/cams[frame[ix]-1,14]/2
 b=a*.5625
 tx=np.abs(u)*np.maximum(1e-5,w)
 ty=np.abs(v)*np.maximum(1e-5,w*.5625)
 limits=far_clip[m]
 return (np.abs(u)<1)&(np.abs(v)<1)&(d>.1)&(d<limits), (d+rad>0)&(d-rad<limits)&(tx-w<=rad*np.hypot(a,1))&(ty-w*.5625<=rad*np.hypot(b,1)),m,d
def mark(j):
 return [drivers[driver[j]][0],actors[models[driver[j]]][1],int(frame[j]),round(x[j],3),round(y[j],3),round(rot[j],5)]
