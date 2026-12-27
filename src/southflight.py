"""From the gate to the climber, entirely in the campus coordinate system.
Positions in metres. Bearing is clockwise from true north. The shot is continuous.
The unwrapped heading deliberately leads the turn at the top of the circuit.
"""
from math import radians,cos,sin,atan2,degrees,hypot
from functools import lru_cache
from bisect import bisect_right
LENGTH=462
CUT=44
# local frame (0-based), camera east, north, height, bearing, elevation, roll
# The turn alternates the near edge of the stands, the school library and
# the track as guides. Ease off well before the last few metres at the wall.
ROUTE=(
 (53,18.87,-245.8,19.4,48.6,-5.06,-.85),
 (67,27.6,-234.2,27.4,49.8,-6.04,-.52),
 (87,43.5,-209.6,36.3,39.8,-6.95,2.73),
 (115,62.,-165.,44.2,27.5,-7.3,2.06),
 (145,76.,-105.,58.1,25.2,-10.3,-1.39),
 (175,91.,-41.,81.,39.,-16.5,-4.91),
 (206,132.,15.,112.,77.,-22.4,-6.03),
 (236,198.,37.,124.,121.,-24.8,-4.35),
 (264,249.,14.,118.,165.,-22.2,-4.32),
 (294,257.,-40.,96.,203.,-15.5,-3.2),
 (320,223.,-87.,70.,216.,-12.2,-1.33),
 (345,172.,-120.,45.,210.,-13.5,2.78),
 (372,123.,-154.,23.,191.,-10.2,4.06),
 (397,101.,-192.,11.8,174.8,-4.72,1.81),
 (419,99.5,-222.5,6.97,170.6,-1.72,.58),
 (437,101.1,-239.4,5.24,165.81,-.76,.16),
 (449,102.47,-247.,4.59,160.2,1.29,.03),
 (461,103.41,-251.38,4.57,151.76,4.35,0.),
)
# The two boundary slopes are fixed. Solve for the interior second
# derivatives once, keeping acceleration continuous through the whole arc.
def cubic(X,Y,v,w):
    n=len(X)
    H=[q-p for p,q in zip(X,X[1:])]
    D=[(q-p)/h for p,q,h in zip(Y,Y[1:],H)]
    B=[2*H[0],*[2*(h+k)for h,k in zip(H,H[1:])],2*H[-1]]
    R=[6*(D[0]-v),*[6*(q-p)for p,q in zip(D,D[1:])],6*(w-D[-1])]
    for j in range(1,n):
        a=H[j-1]/B[j-1]
        B[j]-=a*H[j-1];R[j]-=a*R[j-1]
    M=[0.]*n;M[-1]=R[-1]/B[-1]
    for j in range(n-2,-1,-1):M[j]=(R[j]-M[j+1]*H[j])/B[j]
    def f(x):
        i=max(0,min(n-2,bisect_right(X,x)-1))
        h=H[i];b=(x-X[i])/h;a=1-b
        return a*Y[i]+b*Y[i+1]+h*h/6*(M[i]*(a*a*a-a)+M[i+1]*(b*b*b-b))
    return f

def enter(f):
    from itinerary import spline
    from finishing import clock,ADJUST
    q=clock('gates',f/53.,0.)
    return tuple(spline(ADJUST['gates'][k],q) for k in ('A','B'))
def values(f):
    p,q=enter(f);x,y,z=[b-a for a,b in zip(p,q)]
    return *p,degrees(atan2(x,y)),degrees(atan2(z,hypot(x,y))),0.

@lru_cache(maxsize=1)
def curves():
    d=.0001
    start=[(b-a)/2/d for a,b in zip(values(CUT-d),values(CUT+d))]
    terminal=(.013,-.141,.013,-.29,.084,0.)
    x,*y=zip((CUT,*values(CUT)),*ROUTE)
    return tuple(cubic(x,k,a,b)for k,a,b in zip(y,start,terminal))
def roll(f):
    return 0. if f<CUT else radians(curves()[-1](f))
def at(f):
    if f<=CUT:return enter(f)
    x,y,z,bearing,angle,_=(c(f)for c in curves())
    az,tilt=radians(bearing),radians(angle)
    u=cos(tilt)*sin(az);v=cos(tilt)*cos(az)
    return (x,y,z),(x+u*37.,y+v*37.,z+sin(tilt)*37.)
