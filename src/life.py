"""People along the walks, on the track, and in the six gardens.

Original, anonymous background figures. Routes are staged for the film.
They are baked as position, heading and absolute shape-key curves. One
step cycle advances by the distance given by the two planted feet in people.py.
"""
from core import *
import campus as ca
import people,park,mobility as mv
from traffic import fcurve
from collections import Counter

# Motion continues a little beyond the last possible shutter sample.
from itinerary import takes,source_takes
# Keep the long rehearsal as the motion envelope, so the population and
# its routes are independent of picture trims and there are handles to edit.
MAX_FRAME=max(takes[-1].end,source_takes[-1].end)+12
duration=MAX_FRAME/24
samples=np.arange(-.5,duration+.6,.125)
traces=[]
standing=[]
counts=Counter()
# Period, frame-one phase. A different gait for each of the twelve outfits.
cadence=[(25,.39),(28,.18),(30,.73),(25,.41),(26,.073),(30,.886),
         (28,.616),(26,.131),(29,.949),(31,.347),(24,.066),(27,.219)]

def name(kind,zone):
    counts[kind]+=1
    return '%s · %s %02d'%(zone,kind,counts[kind])
def distance(line):
    return np.r_[0,np.cumsum(np.linalg.norm(np.diff(line[:,:2],axis=0),axis=1))]
def sample(line,s,t):
    return np.array([np.interp(t,s,c)for c in line.T]).T
def smooth(points,r):
    # Metric smoothing across map vertices. Straight runs remain linear.
    p=np.asarray(points,float)
    cum=distance(p)
    s=np.linspace(0,cum[-1],int(cum[-1]*2.8)+1)
    q=sample(p,cum,s)
    if r:
        t=np.linspace(-r,r,ceil(2.8*r)*2+1)
        yd=np.exp(-4*(t/r)**2);yd/=yd.sum()
        q=np.stack([np.convolve(np.pad(col,len(t)//2,mode='edge'),yd,'valid')for col in q.T],axis=1)
    return q
def thin(s,v,eps):
    # Linear key reduction, preserving distance in time, angle and position.
    ids=[0]
    def cut(a,b):
        if b-a>1:
            p=v[a]+(v[b]-v[a])*((s[a+1:b]-s[a])/(s[b]-s[a]))
            e=abs(v[a+1:b]-p)
            i=int(e.argmax())
            if e[i]>eps:
                cut(a,a+1+i);cut(a+1+i,b);return
        ids.append(b)
    cut(0,len(s)-1)
    return [(s[i],v[i])for i in ids]

def street(j,offset):
    if j==302:
        # P033. Pass through the gaps between the four short rubber
        # bollards, rejoining the cycle-side verge beyond the junction.
        start,end=-389,387;ctr=13
        def points(c):
            t=clamp((12-abs(c-ctr))/9)
            d=offset
            if t:
                goal=-3.317 if d<0 else 2.25
                d=mix(d,goal,t*t*(3-2*t))
            return ca.along(j,c,d)[:2]
    else:
        start,end={177:(-126,174),452:(15.35,230.41)}[j]
        def points(c):return ca.along(j,c,offset)[:2]
    return smooth([points(t)for t in np.linspace(start,end,int(end-start)+1)],2.233)

def stadium(lane):
    x=103.621;y=-149.9;r=36.50+1.22*(lane-.5);d=42.195
    circ0=lambda q,k:circ(x,y+d*k,r,q)
    p=[(x+r,y-d)]
    p.extend(circ0(a,1)for a in np.linspace(0,pi,182))
    p.extend(circ0(a,-1)for a in np.linspace(pi,tau,182)[0:-1])
    return smooth(p*3+[p[0]],.39)
def rim():
    # Inside lane, following the winter square, with radiused turns at
    # the north and south vertices of the island.
    p=np.array([(310.81,-85.8),(348.78,-134.26),(348.78,-165.61),
                (311.53,-211.94),(309.97,-150.26)])
    # The outer bends at the two narrow tips are too tight for simple
    # vertex averaging. Trim each straight and insert a tangent arc.
    path=[]
    for k,r in enumerate([2.551,5.133,5.131,2.607,27.53]):
        q=p[k];u=q-p[k-1];v=p[(k+1)%len(p)]-q
        u=u/np.linalg.norm(u);v=v/np.linalg.norm(v)
        t=acos(float(np.dot(u,v)))
        a=q-u*(r*tan(t/2))
        n=np.array([-u[1],u[0]])*(1 if u[0]*v[1]>u[1]*v[0] else -1)
        for theta in np.linspace(0,t,max(3,ceil(r*t/.112))):
            path.append(a+r*(sin(theta)*u+(1-cos(theta))*n))
    return smooth(path*4+[path[0]],.422)

def attitude(P):
    u=np.gradient(P,axis=0)
    return np.unwrap(np.arctan2(-u[:,0],u[:,1]))
def fit_route(P,origin,velocity):
    c=distance(P)
    if origin-.63<0 or origin+velocity*(duration+.59)>c[-1]:return None
    out=P[(c>=origin-.628)&(c<=origin+velocity*(duration+.58))]
    s=c[(c>=origin-.628)&(c<=origin+velocity*(duration+.58))]-origin
    return out,s
def check_surface(P,angles,z0,step=.36):
    # Ray checks on both soles and the walking envelope include cars,
    # tree proxies, bike handles and traffic-control hardware.
    d=distance(P);n=max(1,ceil(d[-1]/step))
    Q=sample(np.c_[P,angles],d,np.linspace(0,d[-1],n+1))
    for x,y,a in Q:
        z=mv.static.ray_cast((x,y,.347),(0,0,-1),.397)[0]
        if z is None or abs(z.z-z0)>.054 or not mv.clear(x,y,a,z0,.444,.56,1.833):
            return (round(float(x),2),round(float(y),2),None if z is None else round(z.z,3))

def walk(zone,route,origin,i,color,scale=1.,j=0,direction=1,report=True):
    i=i%12;period,phase=cadence[i]
    speed=people.stride(i)*scale*24/period
    def fail(reason):
        if report:log('步道避让',zone,origin,i,reason)
        return False
    run=fit_route(route if direction==1 else route[::-1],origin,speed)
    if run is None:return fail('长度')
    P,s=run;t=s/speed;a=attitude(P)
    z=.155 if j==-1 else .023
    # Two low rubber speed strips on each of the main avenues. A
    # short smooth rise keeps the foot clear near the crown of the strip.
    Z=np.full_like(s,z)
    for pos in {302:[-257.126,-113.231],177:[1.311,57.956]}.get(j,[]):
        Z+=.031*np.exp(-((P[:,int(j==177)]-pos)/.372)**2)
    probe=sample(P,t,samples)
    for other,old in traces:
        d=np.linalg.norm(probe-old,axis=1)
        # At the track neighbouring lanes are 1.22 m apart. A
        # maximum .418 m half-width was measured across walk cycles.
        if d.min()<(1.11 if j==-1 and other.startswith('西操场') else 1.282):return fail(('相遇',other,round(float(d.min()),2)))
    stop=check_surface(P,a,z)
    if stop:return fail(('障碍',stop))
    key=name('散步' if j==-1 else '步行',zone)
    traces.append((key,probe))
    mode=people.prototype(i,'walk',period,phase)
    ob=people.recolor(put(mode,(*P[0],Z[0]),float(a[0]),scale,key),color)
    frames=1+t*24
    for axis,col in enumerate((*P.T,Z)):
        fcurve(ob,'location',axis,thin(frames,col,.00072 if axis==2 else .0013))
    fcurve(ob,'rotation_euler',2,thin(frames,a,.00098))
    ob['行进速度 (m/s)']=round(speed,4)
    return True
def walks():
    collection('12 · 师生/摇篮路')
    # Stagger opposing groups, keep speeds consistent with the poses.
    for direction in (1,-1):
        for k,origin in enumerate(([29,113,192,231,263,318,376,432,517,554] if direction>0 else [17,69,139,196,229,301,368,406,466,520])):
            i=(k*5+3+direction)%12
            for shift in [0,5,-5,11,-10,15,24]:
                if origin+shift<1:continue
                off0=direction*(-3.939+u(-.124,.121))
                if walk('摇篮路',street(302,off0),origin+shift,i,(2*k+direction)%8,u(.966,1.019),302,direction,shift==24):
                    break
            else:log('取消',302,origin)
    collection('12 · 师生/中北路与求真路')
    for k,(j,shift,origin,i,direction,scale) in enumerate([
        (177,6.62,6,8,1,.992),(177,6.68,49,7,1,.978),(177,6.243,84,1,1,.987),
        (177,4.179,59,5,-1,.976),
        (452,-1.46,4,9,1,1.01),(452,-1.57,20,5,1,.994),
        (452,-.035,6,9,-1,.991)]):
        P=street(j,shift)
        for d in [0,4,-3,9,-6,13]:
            if walk('中北路' if j==177 else '求真路',P,origin+d,i,4+k,scale,j,direction,d==13):break
        else:log('取消',j,i,origin)
    collection('12 · 师生/冬旭广场')
    P=rim()
    for k in range(5):
        for h in [0,3,9,-11]:
            if walk('冬旭环路',P,34+k*54+h,(k*7+3)%12,5-k,.989,0,1,h==-11):break
    collection('12 · 师生/西操场')
    for k,(lane,s,i)in enumerate([(2,56,6),(3,56.38,8),(7,105,4),(8,103.7,0),(4,207,10),(6,292,3),(7,291.3,11),(2,344,2)]):
        walk('西操场',stadium(lane),s,i,k%8,.988+.005*k,-1)

def occupied(x,y,r):
    for _,X,Y,d in standing:
        if (x-X)**2+(y-Y)**2<(d+r+.1)**2:return True
    for _,walk in traces:
        if np.min(np.sum((walk-(x,y))**2,axis=1))<(r+.743)**2:return True
    return False

def site(x,y,a=0,pose='stand'):
    r=.576 if pose=='chat' else .55
    if occupied(x,y,r):return
    # Reject seat tops, steps, slopes, low ceiling obstructions and
    # rockwork. Horizontal pairs are chosen only on a common level.
    gs=[]
    for t,d in [(0,0),(-.168,0),(.168,0),(-.116,-.127),(.121,.158)]:
        xx,yy=off(x,y,a,t,d)
        p,n,*_=mv.static.ray_cast((xx,yy,2.025),(0,0,-1),2.113)
        if p is None or abs(n.z)<.989 or p.z<.011 or p.z>1.017:return
        gs.append(p.z)
    z=float(np.mean(gs))
    if max(gs)-min(gs)>.011 or z<.05 or not mv.clear(x,y,a,z,.422,r,1.801):return
    # Close to ground level, a raised base is acceptable only if there
    # is also standing room all the way around it, e.g. a large landing.
    for t,d in [(-.33,0),(.33,0),(0,.39),(0,-.285)]:
        xx,yy=off(x,y,a,t,d)
        p=mv.static.ray_cast((xx,yy,z+.16),(0,0,-1),.246)[0]
        if p is None or abs(p.z-z)>.059:return
    return z

def _rest(i,pose):
    # Share one performance per outfit. Stagger the two sides of the
    # conversations seen up close, especially 06 and 11 at the east gate.
    i%=12
    if pose=='chat':
        reply=.5 if i in (0,1,2,6,8,10,11) else 0.
        phase=.905+reply+.024*sin((i-5)*1.53)
        return people.prototype(i,pose,207,phase,idle=True)
    # These profiles reach the foreground. The remaining small background
    # figures and every seated figure retain the inexpensive fixed poses.
    if i in {'stand':(2,3,5,8,9),'phone':(6,7,11),'read':(2,)}.get(pose,()):
        return people.prototype(i,pose,183+17*i%37,.123+.17*i,idle=True)
    return people.prototype(i,pose)

def add(zone,x,y,z,a,i,pose,color,sc):
    key=name(dict(sit='休憩',read='阅读',stand='驻足',phone='等候',chat='交谈')[pose],zone)
    me=_rest(i,pose)
    # Two near-camera figures appear beside the same profile in another pose.
    # Keep the generated placement and change only instance material slots.
    hair=None
    if pose=='stand':
        if zone=='东门' and i%12==5:color=2;hair=1
        if zone=='金石坪' and i%12==3:hair=1
    ob=people.recolor(put(me,(x,y,z),float(a),sc,key),color,hair=hair)
    standing.append((key,x,y,.712 if pose=='sit' else .58))
    return ob

def seats():
    collection('12 · 师生/林下长椅')
    for j,(parent,x,y,z,a,w,full) in enumerate(park.seats):
        seed(('读书',round(x,2),round(y,2)))
        if R.random()>.373:continue
        if parent:
            x,y,z=parent.matrix_world@V((x,y,z))
            a+=parent.matrix_world.to_euler().z
        a+=pi
        t=u(-.486,.49)*w*.51
        x,y=off(x,y,a,t,.034)
        base=z+park.seat_height[bool(full)]
        if occupied(x,y,.811):continue
        g=mv.static.ray_cast((x,y,base+1.32),(0,0,-1),1.441)[0]
        if g is None or abs(g.z-base)>.01:continue
        # Facing away from the backrest. Check torso and knees against
        # both the bench supports and the rest of the campus.
        if not mv.clear(*off(x,y,a,0,.209),a,base,.319,.315,1.088):continue
        k=off(x,y,a,0,.531)
        if not mv.clear(*k,a,z,.211,.186,.571):continue
        p=mv.static.ray_cast((*k,base),(0,0,-1),.585)[0]
        if p is None or abs(z-p.z)>.067:continue
        i=R.randrange(12)
        scale=clamp((base-p.z)/.44,.951,1.058)
        tag=parent.name.split(' · ')[0] if parent else '长椅'
        if tag.isdecimal():tag='宿舍区'
        add(tag,x,y,base-.44*scale,a,i,'sit',j,scale)

# Principal forecourts and path junctions. Coordinates are convenient
# staging areas, not observations of any individual's location or routine.
stops={
 '东门':[(383.921,-146.22),(383.66,-154.31),(376.33,-141.161),(376.98,-158.67)],
 '主楼':[(301,-142),(302,-157),(298,-133.9),(306,-185.7),(315.88,-150),(344,-150)],
 '垚园':[(354,-82),(373,-88),(349,-108),(373,-115.3)],
 '逸夫':[(378.9,-72.91),(354.62,-76.2),(333.91,-74.1),(320.4,-54)],
 '北院':[(378.2,22.9),(337.3,18.33),(343.1,25.7),(318.4,26.5),(267.1,123),(304.85,125),(290.31,69),(279.42,89),(302.9,109)],
 '综合楼':[(188,68.6),(218.4,70.8),(226,94.3),(197.9,108.4),(243.6,19.5)],
 '求真路':[(139.29,122),(104,124.7),(159.4,129),(177.43,128.1),(62.9,125.2),(76,130.45)],
 '晶园':[(263.34,-51),(263.23,-109.5),(263.55,-184.11),(269,-216)],
 '南翼':[(365,-214.7),(343,-217.3),(379.8,-213.4),(316,-219.1)],
 '教十一':[(254.7,-221.87),(226.7,-220.53),(269.3,-248.15)],
 '秋实':[(273,-15.25),(242.8,-18.3),(218.2,-19.6),(202,-17.78),(188.7,-20.46)],
 '金石坪':[(80.132,-36.246),(130.29,-35.88),(163.2,-36.11),(211.53,-35.9),(240.74,-35.1)],
 '图书馆':[(126.093,-4.423),(126.78,-11.356),(143.94,-10.121),(155.36,-12.956),(113.09,-13.149),(166.965,3.013),(128.112,-16.282)],
 '行政楼':[(71.3,-19.31),(89.7,-20.42),(93.141,16),(106,49.372),(135,70.324),(154.832,69.3)],
 '中北路':[(25.7,-9.3),(24.1,8.46),(26.22,42.3),(22,130.4),(33,175),(10,165.8),(3.3,87)],
 '宿舍':[(80,149.9),(61.841,152.9),(47.18,127),(38.3,132),(-9.55,-21.8),(-46,48),(-32,90.66),(-73,121),(-26.8,117.74)],
 '夏日广场':[(-145.6,47.2),(-131,57.64),(-148.74,61.9),(-140.5,75),(-143.01,30),(-132.34,16.8),(-162,51.1),(-121.74,24.1)],
 '鑫园':[(-151,96.16),(-131,97.12),(-94,90.71),(-184.6,113.44),(-166.8,96.3)],
 '餐饮中心':[(-163.41,41),(-162.825,57.5),(-189.7,85),(-193.6,20.66),(-187.19,15),(-215.3,18.2)],
 '国际会议中心':[(-280,25.61),(-286,7.73),(-282.1,44.09),(-253.1,-17.7)],
 '家属区':[(-224,91.832),(-236.9,119.33),(-248,119),(-313.35,122.25),(-324,145.01),(-292.1,65.01)],
 '春晖广场':[(-305,14.2),(-310,-4.43),(-328.9,7.1),(-316,14.2),(-338.19,22.3),(-344.4,21.92)],
 '体育馆':[(-121.2,-36.49),(-161.8,-41.08),(-171.74,-37.9),(-196.4,-36.64),(-105,-95),(-149.73,-103.24)],
 '磊园':[(-73.23,-47.906),(-71.63,-51.668),(-53,-72.4),(-44.2,-62.3),(-36.7,-77.4)],
 '操场':[(67,-127.2),(90,-146),(88.8,-167.4),(115,-192.8),(112.6,-153),(46.3,-89),(66.7,-77.23),(133.631,-72.79),
    (134.68,-224),(63.78,-216),(125.61,-232.769),(103,-247.32),(73.14,-237.21),
    (180,-87.314),(203,-99.2),(216.1,-127.48),(177,-191.43),(187,-187.2),(176.38,-165.3),(228.59,-196.8),(204.37,-214.5)]
}

def idle():
    collection('12 · 师生/庭院与场边')
    for zone,points in stops.items():
        for k,(x,y) in enumerate(points):
            seed(('课间',zone,k))
            pair=R.random()<.469
            face=pi-.027 if zone=='金石坪' else u(-pi,pi)
            if zone=='金石坪':pair=False
            i=R.randrange(12);ic=R.randrange(8)
            pose='chat' if pair else ('stand' if zone in ('操场','金石坪') else choice(['stand','stand','phone','phone','read']))
            for trial in range(28):
                r=.0 if not trial else .472*sqrt(trial)
                X,Y=circ(x,y,r,u(0,tau))
                a=face+u(-.15,.15)
                z=site(X,Y,a,pose)
                if z is None:continue
                if pair:
                    axis=a+u(-.374,.35);b=axis+pi+u(-.297,.277)
                    X2,Y2=off(X,Y,axis,0,u(1.284,1.624))
                    z2=site(X2,Y2,b,'chat')
                    if z2 is None or abs(z2-z)>.013:continue
                    add(zone,X2,Y2,z2,b,i+choice([3,4,7,11]),'chat',ic+choice([2,3,5,7]),u(.946,1.015))
                add(zone,X,Y,z,a,i,pose,ic,u(.944,1.014))
                break
def activate():
    seed(71325)
    walks()
    seats()
    idle()
    log('校园配景',dict(counts),'走动',len(traces),'驻留',len(standing))
def build():
    mv.build(activate)
