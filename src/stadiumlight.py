"""Beam pattern of each real stadium floodlight mast. The upper units
throw across the pitch. The lower bank reaches the near touch line.
Power, beam spread and colour balance are visual estimates.
"""
from math import sin,cos,atan2
def beams(x,y,h,b):
    def source(a,u,t):
        return (x+sin(b)*a+cos(b)*u,y-cos(b)*a+sin(b)*u,h-t)
    def target(a,u):
        return (x+sin(b)*a+cos(b)*u,y-cos(b)*a+sin(b)*u,.158)
    if h>16:
        # Tall western track masts are already oriented towards the centre.
        yield source(1.186,0,1.25),target(24.7,0),15631,89,82
        for sign in (-1,1):
            yield source(1.049,.329*sign,.357),target(68.3,19.7*sign),81328,52,143
    elif h>13:
        yield source(1.128,0,1.112),target(18.388,0),5548,101,68
        for sign in (-1,1):
            yield source(1.101,.327*sign,.235),target(39.81,12.47*sign),18216,73,103
    else:
        yield source(1.014,0,.832),target(13.473,0),3398,111,58

# These three virtual circuits refer to the high western stadium towers,
# tall eastern lights and low practice-court floods. Timings and wattages
# are creative decisions. They do not describe the school's wiring.
banks=('西操场','东操场','练习场')
def bank(h):
    return 0 if h>16 else 1 if h>13 else 2

def label(i):
    return '场灯罩 · '+banks[i]

def levels(value,code,phase=0.):
    def smooth(x):
        x=min(1.,max(0.,x))
        return x*x*(3.-2.*x)
    if code=='fields':
        # The eastern floodlights enter the frame as we clear the near
        # tower. Phase each bank to lead the eye down the opposite sideline.
        return (.772+.228*smooth((phase-.05)/.376),
                .149+.851*smooth((phase-.418)/.238),
                .071+.929*smooth((phase-.618)/.231))
    if value<.702:
        f=smooth((value-.552)/.117)
        return (.772*f,.149*f,.071*f)
    return (1.,1.,1.)

def drive(value,code,frame=None,phase=0.):
    from core import mats
    import lighting
    bank_state=levels(value,code,phase)
    for i,v in enumerate(bank_state):
        if label(i) in mats:
            p=mats[label(i)].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
            p.default_value=.013+v*(9.817 if i==0 else 7.188)
            if frame is not None:p.keyframe_insert('default_value',frame=frame)
    for spec,lamp in lighting.fixtures.items():
        if '操场分路' in lamp:
            lamp.energy=spec[2]*bank_state[lamp['操场分路']]
            if frame is not None:lamp.keyframe_insert('energy',frame=frame)

def raise_lights(shot,channels):
    """After locking cuts, interpolate only the real flood circuits."""
    from core import mats
    import lighting
    lo,hi=shot.start-.5,shot.end
    for j in range(1,29):
        u=j/28
        drive(shot.sun,shot.code,lo+u*(hi-lo),u)
    owners=[o for o in lighting.fixtures.values() if '操场分路' in o]
    owners.extend(mats[label(i)].node_tree for i in range(len(banks)) if label(i) in mats)
    for o in owners:
        for f in channels(o):
            for p in f.keyframe_points:
                p.interpolation='LINEAR' if lo-.01<=p.co.x<hi-.01 else 'CONSTANT'
            f.update()
