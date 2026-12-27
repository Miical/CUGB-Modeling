"""Resolve parking rows only after all permanent objects have been placed.

Ground elevations and clearances are sampled from base triangles. The same
linked meshes are used on campus and outside the gates. These are representative
parking arrangements, not measured counts, itineraries or active traffic.
"""
from core import *
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
import botany,understory,lots,cyclespot,motor,campus

store={};circles=defaultdict(list);static=None;chosen=[];stats=Counter()
def nearby(x,y,t):
    for i in range(floor((x-t)/5),floor((x+t)/5)+1):
        for j in range(floor((y-t)/5),floor((y+t)/5)+1):
            yield from circles.get((i,j),())
def addcircle(x,y,r):circles[(floor(x/5),floor(y/5))].append((x,y,r))
def index():
    # Keep near-ground triangles only. Foliage uses stem and bed proxies.
    global static
    bpy.context.view_layer.update()
    stems={me:botany.profiles[k][2] for (k,v,l),me in botany.stock.items()}
    shrubs={me:k[0] for k,me in understory.cache.items()}
    vs=[];fs=[];vcount=0
    for o in list(scene.objects):
        if o.type!='MESH':continue
        me=o.data
        if me in stems or me in shrubs:
            x,y,z=o.matrix_world.translation
            if z>1.923:continue
            scale=o.matrix_world.to_scale()
            if me in stems:addcircle(x,y,max(scale.x,scale.y)*stems[me]*1.203)
            elif shrubs[me] in ('圆柏','绿篱'):addcircle(x,y,min(scale.x,scale.y)*.394)
            continue
        if not len(me.vertices):continue
        mx=o.matrix_world
        if min((mx@V(p)).z for p in o.bound_box)>2.052:continue
        xyz=np.empty(len(me.vertices)*3,dtype=np.float32)
        me.vertices.foreach_get('co',xyz)
        M=np.array(mx,dtype=np.float32)
        xyz=(xyz.reshape(-1,3)@M[:3,:3].T)+M[:3,3]
        tr=me.loop_triangles
        ids=np.empty(len(tr)*3,dtype=np.int32)
        tr.foreach_get('vertices',ids);ids=ids.reshape(-1,3)
        z=xyz[:,2][ids]
        t=ids[(z.min(axis=1)<2.052)&(z.max(axis=1)>-.042)]
        if not len(t):continue
        unique,inverse=np.unique(t,return_inverse=True)
        vs.append(xyz[unique]);fs.append(vcount+inverse.reshape(-1,3));vcount+=len(unique)
    if not vs:raise ValueError('Campus surface required')
    vs=np.concatenate(vs);fs=np.concatenate(fs)
    log('街景避让 · 近地三角',len(fs),'树干、绿篱',sum(map(len,circles.values())))
    static=BVHTree.FromPolygons(vs.tolist(),fs.tolist(),all_triangles=True)
def level(x,y,a,pts):
    z=[]
    for s,t in pts:
        g=static.ray_cast((*off(x,y,a,s,t),.297),(0,0,-1),.363)[0]
        if g is None:return
        z.append(g.z)
    if max(z)-min(z)>.036:return
    return .5*(max(z)+min(z))-.0021
def clear(x,y,a,z,w,d,h):
    # Test the perimeter at two heights, a centre line and both diagonals.
    for qx,qy,r in nearby(x,y,d+2.61):
        dx,dy=off(0,0,-a,qx-x,qy-y)
        if max(0,abs(dx)-w)**2+max(0,abs(dy)-d)**2<r*r:return False
    corners=[off(x,y,a,s*w,t*d)for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for p in (.33,h*.792):
        tests=list(zip(corners,corners[1:]+corners[:1]))
        tests.append((off(x,y,a,0,-d),off(x,y,a,0,d)))
        tests+=[(corners[0],corners[2]),(corners[1],corners[3])]
        for (u,v),(U,V0) in tests:
            if static.ray_cast((u,v,z+p),(U-u,V0-v,0),hypot(U-u,V0-v))[0] is not None:return False
    return True
def asset(key):
    if key not in store:
        mode,*k=key
        state=R.getstate()
        store[key]={'car':motor.sedan,'bike':cyclespot.bike,'elec':cyclespot.scooter}[mode](*k)
        R.setstate(state)
    return store[key]
cars=[('三厢','珠光白',1,False),('三厢','亮黑',1,False),('三厢','铅银',2,True),('三厢','钛青',0,False),
      ('小型','薄荷',1,True),('小型','珠光白',0,True),('小型','车粉',0,True),
      ('流线','红莓',1,True),('流线','珠光白',2,True),('流线','亮黑',1,True),
      ('两厢','碧蓝',1,False),('两厢','珠光白',0,False),('两厢','铅银',1,False),
      ('旅行','云母棕',1,False),('旅行','珠光白',0,True),('旅行','钛青',1,True),
      ('高顶','亮黑',1,False),('高顶','铅银',2,False),
      ('越野','亮黑',0,False),('越野','珠光白',2,False),('越野','铅银',1,False)]
weights=[9,8,4,3,2,3,1,3,5,4,2,3,2,2,5,4,3,2,5,6,3]
bikes=[(0,'共享黄'),(1,'海水蓝'),(2,'铅银'),(2,'亮黑'),(2,'踏板米'),(2,'深蓝漆'),
       (3,'电蓝'),(3,'亮黑'),(4,'喜庆'),(4,'青瓷'),(5,'亮黑'),(5,'浅米'),(5,'亮黑')]
scooters=[(0,'踏板米'),(0,'亮黑'),(0,'珠光白'),(0,'海水蓝'),(1,'钛青'),(1,'亮黑'),(1,'车粉'),(1,'红莓'),
          (1,'珠光白'),(2,'喜庆'),(2,'铅银'),(2,'亮黑'),(2,'珠光白')]
def park_cars():
    seed('车位选择')
    for x,y,_,a in lots.car_spots:
        key=R.choices(cars,weights)[0]
        if -86<x<-84 and -55.2<y<-43.9:
            # P004f. Echo the dark / white alternation of the first row.
            # Body types are illustrative. Preserve the vacant spaces.
            key=cars[[18,11,2,0,1][round((-y-44.545)/2.498)]]
            a=a%pi  # front faces the arena to the west
        ok=False
        for k in [key,choice(cars[4:7])]:
            kind,m,trim,ev=k
            W,L,H,r,f,b,k0,k1,k2,k3,h=motor.models[kind]
            tire=[((W/2-.101)*s,j*L*.5)for s in [-1,1]for j in (-b,f)]
            z=level(x,y,a,tire)
            if z is None or not clear(x,y,a,z,W*.5+.097,L*.5+.216,H):continue
            put(asset(('car',*k)),(x,y,z),a)
            for p in np.linspace(-L*.5+.535,L*.5-.535,6):addcircle(*off(x,y,a,0,p),W*.5+.027)
            stats['汽车']+=1
            chosen.append((kind,x,y,z,a))
            ok=True;break
        if not ok:stats['汽车避让']+=1

def park_cycles():
    seed('两轮车')
    for x,y,_,a,e in lots.bike_spots:
        k,m=choice(scooters if e else bikes)
        key=('elec' if e else 'bike',k,m)
        r=.618 if e and k==2 else .556 if e else (.516 if k<3 else .546)
        z=level(x,y,a,[(0,-r),(0,r)])
        if z is None or not clear(x,y,a,z,.248 if e else .219,.887,1.092):
            stats['两轮避让']+=1;continue
        front=r-.155 if e else .287
        hx,hy=off(x,y,a,0,front);handler=.324 if e else .286
        if any((X-hx)**2+(Y-hy)**2<(handler+r0-.027)**2 for X,Y,r0 in nearby(hx,hy,.963)):
            stats['车把避让']+=1;continue
        put(asset(key),(x,y,z),a)
        for j in [-.6,-.274,.092,.574]:addcircle(*off(x,y,a,0,j),.167 if e else .119)
        addcircle(hx,hy,handler-.017)
        stats['电单车' if e else '自行车']+=1
        chosen.append((key[0],x,y,z,a))

def parked_coaches():
    # From R388. Southern frontage of the research building is visible behind
    # the long coach. The short coach is placed further along the same road.
    for x,ev in [(197.441,False),(112.107,True)]:
        X,Y,a=campus.along(452,x,1.962)
        A=a+pi*.5;d=4.074 if ev else 6.062
        Y+=.041
        if not clear(X,Y,A,.02,1.236 if ev else 1.415,d,3.274):
            log('接驳车定位避让',X,Y)
            continue
        z=level(X,Y,A,[(.922*s,t*d*.464)for s in [-1,1]for t in [-1,1]])
        if z is None:continue
        with place('海格型 · 28 座' if ev else '宇通型 · 50 座',X,Y,A,z) as o:
            o['来源']='后勤集团 2023-10-11 R388 校车组图。简化造型，停车情景与牌照均为示意。'
            motor.coach(ev)
        for i in range(-4,5):addcircle(*off(X,Y,A,0,i*(d-1)*.25),1.244)
        stats['校车']+=1
def build(after=None):
    global static
    cyclespot.palette_bike()
    index()
    collection('10 · 街景/校车')
    parked_coaches()
    collection('10 · 街景/机动车')
    park_cars()
    collection('10 · 街景/两轮车')
    # WMC19. Parked two-wheelers gather along the side of the station.
    seed('学院桥站外')
    for y,n in ((-231.844,5),(-237.696,5),(-243.213,6),(-216.723,6)):
        lots.cycles(398.121,y,n,pi/2,.718,.117,.528,.917)
    park_cycles()
    log('场地车位',len(lots.car_spots),len(lots.bike_spots),dict(stats))
    if after:after()
    static=None
