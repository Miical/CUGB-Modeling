"""One continuous shot from a ginkgo to the Western Hills.

The four editing handles cover one physical path and one uncut lighting setup.
The lens, focal plane, pose and their derivatives match across all three joins.
All positions are in campus coordinates and all distances in metres.
"""
from math import radians,cos,sin,exp,log
AZ=300.3
ANGLE=radians(AZ)
D=(sin(ANGLE),cos(ANGLE),0.)
R=(cos(ANGLE),-sin(ANGLE),0.)
P=(362.135,-196.99,8.608)
CODES=('dew','branch','wind','sky')
def coord(x,y,z):
    return tuple(a+b*x+c*y+d*z for a,b,c,d in zip(P,R,D,(0,0,1)))
def curve(x,seq):
    # Weighted harmonic tangents keep close approach, pull-out and flare
    # monotone even when the distances run from millimetres to city blocks.
    if x<=seq[0][0]:return seq[0][1]
    if x>=seq[-1][0]:return seq[-1][1]
    i=next(i for i,v in enumerate(seq[1:]) if v[0]>=x)
    def knot(n):
        t,y=seq[n]
        h=t-seq[n-1][0]
        if n==0:return (seq[1][1]-y)/(seq[1][0]-t)
        a=(y-seq[n-1][1])/h
        if n+1==len(seq):return a
        k=seq[n+1][0]-t
        b=(seq[n+1][1]-y)/k
        if a*b<=0:return 0.
        return 3*(h+k)/((h+2*k)/a+(k+2*h)/b)
    t,y=seq[i]
    h=seq[i+1][0]-t
    z=seq[i+1][1]
    u=(x-t)/h
    return y+(z-y)*u*u*(3-2*u)+u*(1-u)*h*((1-u)*knot(i)-u*knot(i+1))

def walk(f):
    d=exp(curve(f,LOGDIST))
    r=curve(f,LATERAL)*d
    h=curve(f,LIFT)*d
    eye=coord(r,-d,h)
    az=radians(AZ-119.7+curve(f,YAW))
    tilt=radians(curve(f,PITCH))
    direction=(cos(tilt)*sin(az),cos(tilt)*cos(az),sin(tilt))
    if f<84:
        blend=curve(f,[(-8,1.),(43,1.),(84,0.)])
        pin=coord(curve(f,[(-8,-.0121),(28,-.0185),(49,-.015),(84,-.007)]),-.0059,
                    curve(f,[(-6,-.037),(21,-.0365),(45,-.034),(62,-.026),(84,0.)]))
        eye=tuple((p-d*v)*blend+q*(1.-blend) for p,v,q in zip(pin,direction,eye))
    return eye,direction,d
def at(f):
    eye,direction,d=walk(f)
    return eye,tuple(x+v for x,v in zip(eye,direction))

def layout(Take):
    out=[];f=1
    for code,name,n,desc in [
      ('dew','一叶 · 晨露',72,'绕过银杏叶上的水珠，露水落下，叶片轻颤'),
      ('branch','一叶 · 林间',68,'沿同一轨迹穿过枝梢，树后的校园由虚到实'),
      ('wind','一叶 · 迎风',29,'从树冠升起，冬旭广场和教五楼迎向朝阳'),
      ('sky','一叶 · 学院路',163,'西山与学院路校区逐渐展开，片名浮现，收向东门')]:
        knots=[at(f+(n-1)*q/4)for q in range(5)]
        out.append(Take(code,name,n,MM,.048,*zip(*knots),desc,1.,0.,f))
        f+=n
    return out

MM=26.8
LOGDIST=[(i,log(v)) for i,v in ((-6,.0122),(22,.0189),(34,.025),(44,.039),(56,.074),(65,.129),(77,.249),
 (95,.962),(116,5.51),(139,21.),(165,58.),(200,114.),(244,178.),(277,202.),(309,192.),(341,170.))]
LATERAL=[(-4,.37),(23,.28),(49,.097),(73,-.137),(95,-.109),(118,.022),(149,-.096),(205,-.189),(292,.06),(340,.201)]
LIFT=[(-5,-.661),(24,-.428),(52,-.211),(75,-.096),(94,.028),(114,.185),(146,.436),(181,.499),(252,.417),(340,.457)]
YAW=[(-5,87.),(23,105.),(53,124.2),(82,131.9),(109,125.7),(138,117.5),(193,124.36),(269,122.86),(340,115.05)]
PITCH=[(-5,6.62),(24,11.34),(44,11.16),(65,5.02),(91,1.6),(122,-2.33),(161,-5.18),(202,-8.3),(276,-11.95),(340,-14.93)]

def glass(f):
    d=walk(f)[2]
    # Pull focus from the first rib on the blade into the sunlit street.
    stop=curve(f,[(-4,24.8),(17,35.66),(30,31.8),(49,14.16),(64,6.41),(84,2.48),(103,2.01),(138,5.6),(185,8.),(334,8.06)])
    plane=d*curve(f,[(-4,.949),(23,1.001),(48,1.012),(72,1.02),(94,1.1),(119,2.8),(148,5.43),(185,3.24),(332,1.68)])
    # Focus on the refracted canopy, then the bead's edge and the leaf.
    offset=curve(f,[(-4,.0011),(9,.00289),(25,.0038),(43,.00174),(61,0.),(338,0.)])
    return plane-offset,stop

def optics(c,take,still=None):
    c.clip_start=.0023 if take.code!='sky' else .022
    c.clip_end=65000.
    c.display_size=.01 if take.code=='dew' else .1 if take.code=='branch' else 1.38
    o=c.dof;o.use_dof=True;o.aperture_blades=9;o.aperture_rotation=.185
    if still is not None:
        o.focus_distance,o.aperture_fstop=glass(take.start+(take.length-1)*still)
        return
    # Shared handles on all four: Blender's automatic smoothing solves
    # the tangents from the entire curve, including beyond a marker.
    for f in range(-1,335):
        o.focus_distance,o.aperture_fstop=glass(f)
        for a in ('focus_distance','aperture_fstop'):o.keyframe_insert(a,frame=f)
