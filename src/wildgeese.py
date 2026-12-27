"""Autumn geese crossing the Western Hills in the first camera move.

Staggered in space, with individual wing cycles and rests. These distant
figures are a narrative detail, not a record of a particular observation.
"""
from math import sin,cos,exp,atan2,pi,sqrt
from mathutils import Vector as V
from core import obj,empty,DB,clamp
from materials import mat
from ginkgolight import Geo
import random
def body(group,k,paint):
    shell=Geo()
    # rump to crown. Smooth varying cross-sections on the line of flight.
    for j,(y,z,w,h) in enumerate((
            (-421,41,20,11),(-347,48,63,36),(-247,39,117,77),
            (-103,30,154,120),(54,36,135,118),(151,62,107,89),
            (192,98,68,55),(237,117,49,39),(319,133,41,38),
            (417,135,33,36),(490,143,38,35),(549,148,55,51),
            (581,137,48,46),(597,126,33,29),(660,129,17,9))):
        if j:
            for i in range(12):
                a=(j-1)*12+i;b=(j-1)*12+(i+1)%12
                shell.f.append((a,a+12,b+12,b))
        for i in range(12):
            t=2*pi*i/12
            shell.v.append((w*cos(t),y,z+h*sin(t)))
    shell.f.append(tuple(range(12)))
    shell.f.append(tuple(range(len(shell.v)-1,len(shell.v)-13,-1)))
    for i in range(-5,6):
        x=i/5
        shell.pipe([V((x*53,-263,55)),V((x*121,-452+13*abs(x),39.-21*abs(x)))],[34,17],5)
    ob=shell.out(group,'归雁 · 身 %02d'%k,paint)
    return ob

def wing(group,k,paint,freq,phi):
    surf=Geo()
    # Half span and chord in mm. Each line has a leading and trailing edge.
    stations=[(65,147,-224,51),(147,139,-228,91),(249,88,-231,122),
              (379,114,-196,121),(481,168,-153,132),(583,143,-147,120),
              (694,105,-146,95),(757,52,-167,81),(814,-27,-121,64),(867,-93,-102,44)]
    def frame(a,amp):
        out=[]
        for side in (-1,1):
            for x,y,h,z in stations:
                t=max(0.,x-370)/500.
                # The outer remiges follow the rotating humerus, then
                # fold in on the upstroke. A small dihedral in the glide.
                w=sin(a-.019*side)
                swing=.147+amp*.849*w
                wingtip=swing-.522*amp*t*cos(a-.47)
                rise=amp*clamp(cos(a)*1.27)
                x0=min(x,370)*cos(swing)+max(0.,x-370)*cos(wingtip)
                z0=min(x,370)*sin(swing)+max(0.,x-370)*sin(wingtip)
                x0*=1.-.169*t*rise
                for i in range(5):
                    b=i*.25
                    off=sin(pi*b)
                    out.append((side*x0,(1.-b)*y+b*h-202.*rise*t,
                                 z0+z*.508+off*58.-amp*63*b*cos(a)))
        return out
    surf.v=frame(0.,0.)
    for side in (0,1):
        for j in range(9):
            for i in range(4):
                a=50*side+j*5+i
                face=(a,a+1,a+6,a+5)
                surf.f.append(face if side else face[::-1])
    o=surf.out(group,'归雁 · 翼 %02d'%k,paint)
    o.shape_key_add(name='滑翔')
    keys=o.data.shape_keys
    keys.use_relative=False
    times=list(range(223*2,329*2))
    for j,i in enumerate(times):
        f=i*.5
        kb=o.shape_key_add(name='翼 %03d'%j,from_mix=False)
        kb.interpolation='KEY_CATMULL_ROM'
        a=freq*(f-231.)/24.*2*pi+phi
        coast=exp(-((f-(247+6*k))/11.)**4)
        kb.data.foreach_set('co',[w*.001 for p in frame(a,.99-.95*coast)for w in p])
    for t,n in ((times[0]*.5,1),(times[-1]*.5,-1)):
        keys.eval_time=keys.key_blocks[n].frame
        keys.keyframe_insert('eval_time',frame=t)
    for p in keys.animation_data.action.fcurves[0].keyframe_points:p.interpolation='LINEAR'
    return o

def build():
    rng=random.Random(1300)
    feather=mat('归雁 · 背羽','504032',.728)
    grey=mat('归雁 · 腹羽','A4917A',.801)
    # A staggered skein high above Xueyuan Road.
    for k,(lateral,lag,h) in enumerate(((0.,0.,0.),(-3.,2.4,.26),(-6.72,6.16,-.67),(-9.7,9.4,-.804),
                    (3.68,2.17,-.39),(6.39,5.19,-.12),(9.78,8.31,.56),(16.9,15.3,.431)),1):
        freq=rng.uniform(2.76,3.43);phi=rng.random()*6.28
        root=empty('西山 · 归雁 %02d'%k);root.empty_display_size=.24
        size=rng.uniform(.916,1.094)
        root.scale=(size,)*3
        body(root,k,grey);wing(root,k,feather,freq,phi)
        for f in range(220,335,2):
            t=(f-170)/24.
            a=freq*(f-231.)/24.*2*pi+phi
            x=503.-6.7*t+.918*lateral+.392*lag+.24*sin(1.6*t+phi)
            y=-210.-15.8*t-.392*lateral+.918*lag
            z=92.63-.783*t+h+.093*sin(.09*f+phi)-.044*sin(a-.732)
            root.location=(x,y,z)
            root.rotation_euler=(-.063+.026*cos(a),.131*sin(1.25*t+phi*.331),atan2(6.7,-15.8)+.025*cos(1.6*t+phi))
            for key in ('location','rotation_euler'):root.keyframe_insert(key,frame=f)
