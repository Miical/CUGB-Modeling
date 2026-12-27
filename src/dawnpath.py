"""First flight, Dongxu lawn. Original staging, dimensions in metres."""
from math import sin,cos,pi,tau,exp
X,Y,Z=341.367,-157.073,.135
SPRING=23.
def blend(t):
    a=max(0.,min(1.,t))
    return a*a*(3.-2.*a)
def u(t,a,b):return blend((t-a)/(b-a))

def flight(f):
    t=max(0.,(f-SPRING)/24.)
    # Throw from the legs, accelerating in the first half second. Gradual
    # bank round the south of the plinth. The last beats give way to a glide.
    stroke=tau*(5.264*t+.372*(1.-exp(-4.96*t))-.189*t*t)
    glide=u(f,58,64)*u(f,77,73)
    run=2.21*t+6.13*(t-.455*(1-exp(-t/.455)))
    x=X-run+.044*sin(5.21*t)
    y=Y-1.08*sin(1.472*t)-.881*t
    z=Z+.15+(2.691+.861*u(f,23,39))*t+.521*t*t-.177*t**3+.012*(1-glide)*sin(stroke-.312)*u(f,23,27)
    if f<SPRING:
        z+=.004*sin(f*.412)-.03-.027*u(f,16.,21.02)+.057*max(0.,(f-21.15)/1.85)**3.3
    return x,y,z,stroke,glide

def framing():
    # The aim rises with the bird and then the parapet at the top of the block.
    eye=[(342.546,-156.911,.305),(342.456,-157.049,.29),(342.314,-157.161,.282),
         (342.184,-157.484,.364),(342.041,-157.883,.488),(341.857,-158.117,.722),
         (341.451,-158.354,1.021),(340.591,-158.88,1.418),(338.619,-159.862,1.929),
         (335.853,-160.973,2.432),(332.766,-161.981,3.019),(329.637,-162.788,3.672)]
    slopes=[(-.047,-.112),(-.029,.002),(-.002,.123),(.166,.059),
            (.348,-.034),(.388,-.053),(.376,.083),(.321,.136),(.276,.16),
            (.261,.214),(.249,.325),(.253,.432)]
    aim=[(x-2.,y+dy*2,z+dz*2)for (x,y,z),(dz,dy) in zip(eye,slopes)]
    return eye,aim
