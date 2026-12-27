"""P010 西端。轴向和站点高度有限变动下的估值。"""
import math as m
def ray(yaw,pitch,fov,W,H,x,y):
    theta,phi=map(m.radians,[yaw,pitch])
    a=x-W*.5;b=H*.5-y
    l=W*.5/m.tan(m.radians(fov/2))
    q=l*m.cos(phi)-m.sin(phi)*b
    return theta+m.atan2(a,q),m.hypot(a,q)/(b*m.cos(phi)+l*m.sin(phi))
from math import *
# P010. The western run of Yaolan Lu gives a horizontal reference.
# The camera sees all three flagpoles in front of the western hotel portico.
def calc(vp,cy,x,height,tilt):
 a=ray(-72,tilt,113,1160,476,vp,238.01)[0]
 def sight(u,v):
    t,k=ray(-77,4+tilt,28,1280,429,u,v)
    return t-a-pi*.5,k
 def back(u,v):
    # intersection with the classroom facade as represented by OSM 1046046004
    a,k=sight(u,v)
    d=(47.3-cy+.01484*(x+393.27))/(cos(a)-sin(a)*.01484)
    return tuple(round(p,2)for p in (x+d*sin(a),cy+d*cos(a),height+d/k))
 print(vp,cy,x,height,tilt,'roof',back(350,168),back(548,152),back(692,140),'bands',back(570,232),back(570,309),'flags',end=' ')
 print([round(cy+(-319.197-x)/tan(sight(u,306)[0]),2)for u in [427,548,660]])
for p in [(143,-26.94,-284.3,1.635,0),(153,-26.27,-282.91,1.75,.35),(140,-27.41,-285.3,1.5,-.35)]:
 calc(*p)
