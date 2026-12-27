"""Three gnomonic views of P057. Calibration in relation to roof top z=7.822,
not an independent measurement of scale. Estimate common prism arc."""
from math import *
import numpy as np
from scipy.optimize import least_squares
views=[
 (38,987,520,98,1,[18,181,310,414,509,609,725],[355,342,332,326,324,327,332],[None,8,31,39,41,32,6],[101,249,364,462,558,665]),
 (-108,987,520,98,-1,[962,800,674,568,469,368,251],[351,341,330,325,323,324,331],[None,6,30,37,39,28,2],[880,730,619,519,420,311]),
 (-35.65,1140,550,115,1,[739,850,1012],[335,343,362],[75,51,2],[792,923,1127]),
 (-35.65,1140,550,115,-1,[409,297,140],[334,341,359],[74,53,2],[356,224,32])]
def res(par,detail=False):
 X,Y,H,rot,half,r,step,start,tilt=par
 ans=[]
 for angle,W,height,fov,s,xx,bottom,top,plate in views:
  yaw=radians(angle-rot);f=W*.5/tan(radians(fov*.5))
  def pr(k,z,d):
   a=start+k*step;x=r*cos(start)-(r-d)*cos(a)-X;y=s*(half+(r-d)*sin(a)-r*sin(start))-Y
   dist=-x*cos(yaw)+y*sin(yaw)
   tx=x*sin(yaw)+y*cos(yaw)
   z0=z-H+tilt*x
   return np.array([W*.5+f*tx/dist,height*.5-f*z0/dist])
  a=np.array([pr(k,.01,.637)for k in range(len(xx))])
  b=np.array([pr(k,7.822,.669)for k in range(len(xx))])
  c=np.array([pr(k+.5,1,.295)for k in range(len(plate))])
  ans.extend(a[:,0]-xx);ans.extend(a[:,1]-bottom)
  ans.extend((u-v)for u,v in zip(b[:,1],top)if v!=None)
  ans.extend(c[:,0]-plate)
  if detail:
   print('centers',a[:,0].round(1),'foot',a[:,1].round(1),'cap',b[:,1].round(1),'glyph',c[:,0].round(1))
 return np.array(ans)
start=np.array([12.13,0,1.8,-35.67,5.66,15.448,.19,.59,.0])
if __name__=='__main__':
 for p in [np.array([12.13,0,1.8,-35.67,5.66,15.448,.19,0.,0.]),least_squares(res,start,loss='soft_l1',f_scale=3).x]:
  print(p);r=res(p,True)
  X,Y,H,rot,half,R,a,q,b=p
  print(np.percentile(abs(r),[25,50,90,100]),'tip',R*(cos(q)-cos(a*6+q)),half+R*(sin(a*6+q)-sin(q)),'step',R*a,'H',H)
