"""A common, editable time curve for crank, feet and chain.

On Y a frame of the source action is proportional to metres travelled.
The two wider views are over a minute apart. The riders ease up before
the library, then roll on. The pass on Yaolan Road plays at full cadence.
"""
import numpy as np
from itinerary import takes,source_takes,RIDE

start=next(t.start for t in takes if t.code=='pedal')
end=next(t.end for t in takes if t.code=='poplar')
limit=takes[-1].end
# Integrate piecewise linear rates exactly. The rider passes two marks at
# specific times. Adjust cadence between them, including the chain action.
def at(c,sequence):
    return next(s.start for s in sequence if s.code==c)
gap=at('pedal',source_takes)-start
night=at('evening',takes)
extension=at('evening',source_takes)-night
a=start-19
b=end+16
h=82
lead=at('dome',takes)
lag=night-80
A=a-h
B=b+98
slow=((start-a+h*.5)*(RIDE-1.)-gap)/((A-lead)-86*.5+h*.5)
rest=((b-start+49)*(RIDE-1.)+gap-extension)/((lag-B)-130*.5+49)
knots=np.array([[-96,1.],[lead,1.],[lead+86,1.-slow],[A,1.-slow],
                [a,RIDE],[b,RIDE],[B,1.-rest],[lag-130,1.-rest],
                [lag,1.],[limit+192,1.]])
x,rate=knots.T
y=np.r_[x[0],x[0]+np.cumsum(np.diff(x)*.5*(rate[1:]+rate[:-1]))]
def clock(f):
    i=np.clip(np.searchsorted(x,f,side='right')-1,0,len(x)-2)
    u=f-x[i]
    return y[i]+rate[i]*u+.5*(rate[i+1]-rate[i])*u*u/(x[i+1]-x[i])
assert (np.diff(x)>0).all() and (rate>.77).all() and abs(clock(start)-start-gap)<1e-6
assert abs(clock(lag)-lag-extension)<1e-6 and abs(clock(end)-start-gap-(end-start)*RIDE)<1e-6
assert abs(clock(night)-at('evening',source_takes))<1e-6
mesh=np.arange(x[0],x[-1]+.1,.0625)
source=clock(mesh)
def timeline(f):
    out=np.interp(f,source,mesh)
    return out,np.interp(out,x,rate)

def animate(owner):
    # Put a single source action in a native NLA strip. The action's
    # Cycles modifier keeps the loop boundary exact through all cadence
    # changes. No script, driver or custom object is needed on playback.
    ad=owner.animation_data
    act=ad.action
    ad.action=None
    track=ad.nla_tracks.new()
    track.name='踏频 · 随车速'
    s=track.strips.new('沿途节拍',int(x[0]),act)
    s.action_frame_start=x[0];s.action_frame_end=y[-1]
    s.frame_start=x[0];s.frame_end=x[-1]
    s.use_animated_time=True
    s.use_animated_time_cyclic=False
    curve=s.fcurves.find('strip_time')
    pts=curve.keyframe_points
    while len(pts):pts.remove(pts[-1])
    pts.add(len(x))
    for j,k in enumerate(pts):
        k.co=(x[j],y[j])
        k.interpolation='BEZIER'
        k.handle_left_type=k.handle_right_type='FREE'
        r=(x[j+1]-x[j])/3 if j+1<len(x) else 1.
        l=(x[j]-x[j-1])/3 if j else 1.
        k.handle_right=(x[j]+r,y[j]+rate[j]*r)
        k.handle_left=(x[j]-l,y[j]-rate[j]*l)
    curve.update()
