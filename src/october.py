"""Intermittent eddies over the northern avenue at noon.

All leaves have a trajectory outside the shutter window. No stock particle
plate, no simulation cache. The ginkgo mesh originates at its petiole.
"""
import math
import random
from core import DB,V,collection,put,log
import autumn
from itinerary import takes
from campus_cast import cast_window
from traffic import fcurve

def build():
    shot=next(s for s in takes if s.code=='ginkgo')
    collection('06 · 植物/中北路 · 一阵风')
    rng=random.Random(131847)
    leaves=[]
    for j in range(5):
        ob=autumn.blade(558+j,False,False)
        leaves.append(ob.data)
        DB.objects.remove(ob,do_unlink=True)
    u=rng.uniform;sin=math.sin;cos=math.cos
    poses={i:V(shot.at(i/(shot.length-1))[0]) for i in range(-2,shot.length+2)}
    count=0;closest=1.e5
    for j in range(130):
        # A group near the camera, then a more diffuse second swirl at
        # the crossing. Locations avoid the students, poles and the canopy.
        if j<78:
            x=u(17.89,21.38);y=u(97.2,114.22);z=u(3.81,7.683)
        else:
            x=u(12.75,18.84);y=u(121.88,138.79);z=u(4.971,7.345)
        speed=u(.46,1.18)
        vx=u(-1.41,-.52);vy=u(-.52,.183)
        phase=u(0,math.tau);freq=u(5.6,9.1)
        phi=u(0,math.tau);twist=u(-2.54,1.844)
        def pose(i):
            t=i/24.
            beat=freq*t+phase
            a=x+vx*t+.193*sin(beat*.61)+.073*sin(beat)
            b=y+vy*t+.274*cos(beat*.76)
            c=z-t*speed+.083*cos(beat)
            return (a,b,c),(.794*sin(beat+.127),.709*sin(beat*.64),phi+twist*t+.576*sin(beat))
        trajectory={i:pose(i) for i in poses}
        if min(p[0][2]for p in trajectory.values())<(.164 if j<78 else 2.17):continue
        near=min((poses[i]-V(q)).length for i,(q,r) in trajectory.items())
        if near<.694:continue
        closest=min(closest,near)
        ob=put(rng.choice(leaves),trajectory[0][0],trajectory[0][1],u(.000939,.001815),'飘落 · 银杏 · 中北路')
        for k in range(3):
            for m,attr in enumerate(('location','rotation_euler')):
                fcurve(ob,attr,k,[(shot.start+i,p[m][k])for i,p in trajectory.items() if not i%2])
        cast_window(ob,shot.start,shot.end)
        count+=1
    log('中北路 · 在风中',count,'叶心离镜头最近 m',round(closest,3))
