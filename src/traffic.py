"""Street vehicles. The blue/silver low-platform coach uses R417_008.
The other livery and the passing traffic use P057b,r and R302_001.
Vehicles are original mass models, without badges, ads or registrations.
"""
from motor import *
from motor import palette as vehicle_paints
import corridor as route
from corridor import at
import mobility
import campus as ca
from itinerary import takes,source_takes

fleet={}
def buses():
    vehicle_paints()
    for n,c,r,m in [('公交蓝','239add',.242,.292),('公交灰','b7baba',.245,.367),
                  ('公交黄','dfbe48',.28,.24),('公交青','276177',.262,.269),
                  ('公交内','9bada3',.417,.083),('公交椅','425c64',.322,.141)]:
        mat(n,c,r,m,coat=.263)
    mat('橙屏','ffae38',.214,.097,1.421)
    for alt in [False,True]:
        fleet[alt]=body(alt)

def body(alt):
    components=[]
    def save(title):
        components.append(flush('公交 · '+title,True))
    L=11.656 if not alt else 11.874
    l=L*.5
    paint='公交蓝' if not alt else '公交黄'
    pale='公交灰' if not alt else '公交青'
    H=3.019;W=1.242;R=.458;B=-l*.491;F=l*.493;low=.276
    def skin(y):
        t=y/l
        cut=max(0,abs(t)-.943)**2*71
        d=min(abs(y-F),abs(y-B));r=R+.077
        z=(sqrt(max(0,r*r-d*d))+R if d<r+.0005 else low)
        w=W-cut
        cross=[(w-.219,z+.082),(w-.062,z),(w-.018,z+.018),(w-.002,z+.067),
               (w,1.084),(w-.056,1.181),(w-.064,H-.294),(w-.107,H-.115),
               (w-.201,H-.038),(w-.316,H-.009)]
        return [(s*x,y-k*.091*max(0,zz-2.74),zz) for k in [max(0,t)]for s,pts in [(-1,cross),(1,reversed(cross))]for x,zz in pts]
    knots=[-l,-l+.093,-l+.187,-l+.37,-l+.72,B-1,0,F+1,l-.72,l-.37,l-.174,l-.095,l]
    for y in [F,B]:knots.extend([y+(R+.077)*cos(j*pi/16)for j in range(17)]+[y-R-.081,y+R+.081])
    loft([skin(y)for y in sorted(knots)],paint)
    save('车身')
    # Roof cap, two large insulated pods and the pair of radial fans.
    box(0,0,H-.082,2.112,L-.305,.162,'公交灰' if not alt else '灰白')
    for x in [-.91,.91]:box(x,-.478,H+.01,.054,9.714,.074,'灯箱铝')
    for y,length in [(-3.982,2.123),(1.249,2.237)]:
        box(0,y,H+.082,1.906,length,.206,pale)
        box(0,y,H+.211,1.861,length-.054,.108,'铝边')
        for i in range(8):
            for s in [-1,1]:box(.951*s,y-.68+.194*i,H+.133,.033,.082,.075,'铅灰')
    y=-1.077
    box(0,y,H+.086,1.859,1.161,.204,'公交灰')
    for x in [-.461,.461]:
        pole(x,y,H+.178,.03,.407,'轮胎',22)
        for i in range(4):toroid(x,y,H+.211,.12+.083*i,.011,'银灰',n=20,k=4)
        for j in range(4):
            t=j*tau/4
            rod((x,y,H+.215),(x+.403*cos(t),y+.403*sin(t),H+.215),.016,'铝窗',6)
    save('车顶设备')
    for s in [-1,1]:
        for y in [F,B]:
            wheel(s*(W-.147),y,R,.274,s,10,cap=True,coach=True)
            loop(s*(W+.016),y,R,R+.065,.043,'车玻边',24,'x',0,pi)
            if y==B:box(s*(W-.166),B-R-.139,.31,.287,.046,.374,'轮胎')
        save('车轮与轮眉')
        # Low floor, interrupted by the wheel wells and the two doors.
        for y0,y1 in [(-l+.409,B-R-.112),(B+R+.112,F-R-.112),(F+R+.112,l-.44)]:
            t=(y1+y0)*.5
            box(s*W,t,.352,.043,y1-y0,.094,'深铝')
            box(s*(W+.016),t,.776,.015,y1-y0,.014,'车门缝')
            n=round((y1-y0)/.763)
            for k in range(n):
                q=mix(y0,y1,(k+.292)/n)
                box(s*(W+.031),q,.545,.014,.019,.411,'车门缝')
                box(s*(W+.038),q+.162,.657,.011,.131,.029,'银灰')
            box(s*(W+.04),y0+.312,.373,.017,.106,.055,'转向')
        box(s*(W-.009),0,1.117,.076,L-.637,.162,pale)
        box(s*(W-.035),0,1.895,.065,L-.578,1.494,'车玻边')
        box(s*(W-.028),0,H-.177,.105,L-.492,.233,paint if alt else '公交灰')
        box(s*(W-.015),0,H-.031,.031,L-.643,.042,'玻罩')
        stops=[-l+.376,-3.885,-2.431,-.905,.588,2.153,3.724,l-.321]
        for j,(a,b)in enumerate(zip(stops,stops[1:])):
            q=(a+b)*.5;D=b-a
            if s==1 and j in [3,6]:
                save('窗带')
                q+=(.092 if j==6 else 0)
                box(s*(W+.04),q,1.483,.094,D-.047,2.411,'车玻边')
                box(s*(W+.071),q,.325,.114,D,.083,'铅灰')
                for t in [-1,1]:
                    y=q+t*(D-.087)/4
                    box(s*(W+.086),y,1.518,.049,D*.5-.099,2.234,'车玻')
                    box(s*(W+.092),y,1.093,.065,D*.5-.063,.082,'公交灰')
                    box(s*(W+.116),y,2.412,.041,D*.5-.079,.109,'公交青')
                    for k in [-1,1]:box(s*(W+.103),y+k*(D*.25-.044),1.476,.044,.051,2.347,'车玻边')
                    trimline([(s*(W+.112),y+.041*t,h)for h in [.706,1.837]],.014,'铝窗',6)
                save('前门' if j==6 else '中门')
                continue
            h=1.431 if j==6 else 1.369
            box(s*(W+.015),q,1.944,.047,D-.051,h,'车玻')
            box(s*(W+.041),q,2.681,.016,D,.111,'车玻边')
            for k in [-1,1]:box(s*(W+.049),q+k*(D*.5-.031),1.95,.017,.064,h+.107,'车玻边')
            if j in (2,4,6):
                box(s*(W+.037),q,2.293,.042,D-.07,.047,'车玻边')
                box(s*(W+.041),q,2.419,.038,.039,.384,'车玻边')
            # Shallow relief silhouettes underneath a tinted outer skin.
            for t in [-.41,.397]:
                y=q+t
                bar((s*(W+.057),y,1.31),(s*(W+.057),y-.139,1.832),.033,.197,'公交椅')
                box(s*(W+.058),y-.069,1.865,.016,.142,.066,'公交内')
            box(s*(W+.057),q-D*.391,1.936,.017,.026,1.272,'公交黄')
            for t in [-.254,.146]:
                yc=q+t
                bar((s*(W+.051),yc,2.518),(s*(W+.051),yc,2.343),.011,.025,'公交灰')
                for k in [-1,1]:
                    rod((s*(W+.056),yc,2.343),(s*(W+.056),yc+.061*k,2.251),.009,'公交黄',5)
                rod((s*(W+.056),yc-.062,2.251),(s*(W+.056),yc+.062,2.251),.009,'公交黄',5)
            box(s*(W+.079),q,1.947,.009,D-.043,h-.004,'旅行车玻璃')
            if j==5 and s==1:
                box(s*(W+.089),q,2.312,.024,D-.109,.329,'灯暗')
                for c in range(16):box(s*(W+.104),q+(c-7.5)*.079,2.324,.012,.038,.077,'橙屏')
            box(s*(W+.02),q,1.167,.038,D+.006,.065,'玻罩')
        for i in range(7):
            box(s*(W+.048),-l+.923,.477+i*.057,.048,.914,.031,'铅灰')
        box(s*(W+.022),1.594,.896,.066,.276,.148,'灯眉')
        for a,b in [(-l+.484,-1.198),(.827,3.41)]:
            for k in range(2):
                trimline([(s*(W+.053),mix(a,b,t),1.023-.137*t+.034*k+.032*cos(7*t))for t in np.linspace(0,1,16)],.012,'公交灰' if k else '灯布',6)
        save('窗框与玻璃')
    # Front glass, wipers and blue chin; back is vented.
    for s in [-1,1]:
        def A(k,t):
            x=k*1.193
            y=s*(l+.159-.137*k*k-.063*t-.072*max(0,t-.817)**2)
            z=1.026+.231*abs(k)+t*(1.814-.231*abs(k))
            return (x,y,z)
        for q,Q,color in [(0,.034,'车玻边'),(.034,.149,pale),(.149,.169,'车玻边'),(.169,.829,'前风挡'),(.829,1,'车玻边')]:
            points=[A(i/10,t)for t in [q,Q]for i in range(-10,11)]
            fs=[(i,21+i,22+i,i+1)for i in range(20)]
            mesh(points,fs if s>0 else [tuple(reversed(f))for f in fs],color,True)
        box(0,s*(l+.051),.711,2.133,.228,.862,paint)
        for k in [-1,1]:
            trimline([A(k,t/10)for t in range(11)],.068,'车玻边',9)
            trimline([A(k*i/8,.031)for i in range(9)],.047,pale,8)
            if s==1:
                trimline([(x,y+.025,z) for x,y,z in [A(k*.641,.174),A(k*.183,.208)]],.019,'黑钢')
                save('端部风挡及灯组')
                pts=[(k*1.087,l-.28,2.757),(k*1.433,l+.034,2.812),(k*1.453,l+.364,2.743),(k*1.439,l+.371,2.437)]
                trimline(pts,.048,'车玻边')
                blob(k*1.436,l+.366,2.346,.149,.104,.237,'车玻边',13,7)
                blob(k*1.436,l+.292,2.34,.11,.046,.201,'镜银',12,8)
                save('右后视镜' if k>0 else '左后视镜')
                box(.911*k,l+.158,.762,.409,.083,.271,'车玻边')
                for i in range(3):
                    x=k*(.772+.121*i);z=.747+.036*i
                    rod((x,l+.188,z),(x,l+.223,z),.062,'灯眉',14)
                    rod((x,l+.222,z),(x,l+.23,z),.038,'示宽',12)
                trimline([(.71*k,l+.208,.671),(.984*k,l+.197,.719),(1.121*k,l+.188,.853)],.018,'镜银')
                box(.959*k,l+.185,.522,.184,.068,.074,'镜银')
            else:
                box(k*.955,-l-.149,.836,.181,.094,.662,'车玻边')
                for i in range(4):rod((k*.952,-l-.179,.611+i*.139),(k*.952,-l-.218,.611+i*.139),.067,'尾灯' if i!=2 else '转向',10)
        if s>0:
            rod((0,l+.194,.806),(0,l+.236,.806),.117,'灯眉',24)
            rod((0,l+.231,.806),(0,l+.251,.806),.093,'公交青',24)
            for k in range(3):
                y=l+.197
                for sign in [-1,1]:
                    rod((sign*.154,y,.726+.052*k),(sign*.608,y-.014,.751+.065*k),.008,'铝边',6)
            for k in [-1,1]:
                q=A(.548*k,.622)
                box(q[0],q[1]+.021,q[2],.008,.022,.429,'公交灰')
                trimline([(x,y+.055,z)for x,y,z in [A(k*.571,.162),A(k*.231,.257)]],.016,'车玻边',7)
        if s<0:
            for i in range(8):box(0,-l-.188,.726+.065*i,1.342,.056,.033,'铅灰')
        box(0,(l+.171)*s,.457,.552,.037,.178,'车玻边')
        box(0,(l+.198)*s,.457,.51,.031,.152,'绿牌')
        box(0,(l+.13)*s,2.674,1.711,.076,.357,'灯暗')
    save('灯组与散热栅')
    return components

def bus(j,c,number,label,alt=False,r=None):
    x,y,a=at(j,c,r if r is not None else ca.roads[j][0]*.5-1.884)
    with place(str(number)+'路 · 靠站示意',x,y,a-pi/2,.024)as root:
        root['说明']='低地板公交车型据 R417_008 与 P057。班次和停靠时刻由场景设定，车牌留空。'
        for me in fleet[alt]:put(me,(0,0,0))
        l=11.874/2 if alt else 11.656/2
        text(str(number),.509,l+.178,2.672,.418,.207,'橙屏',pi,.005,bevel=.00071)
        text(label,-.245,l+.178,2.672,.908,.153,'橙屏',pi,.005,bevel=.00053)
        text(str(number),0,-l-.178,2.674,.473,.224,'橙屏',0,.005,bevel=.00067)
    return root
def build():
    seed('靠站公交')
    collection('10 · 街景/城市公交')
    buses()
    bus(208,201.227,307,'龙域北街东口')
    bus(207,-303.912,86,'航天桥北',True)
    bus(184,-94.811,375,'北京北站',True)
    bus(199,-67,375,'东北旺中路',False)
    parked()
    collection("10 · 街景/学院路 · 主路车流")
    # Preserve the population in all six lanes even if the edit is shorter.
    flow(max_frame=max(takes[-1].end,source_takes[-1].end)+300)

# Sample the main road by northing (Y). A long trajectory contains only
# smooth changes of heading. Camera changes do not restart vehicle motion.
def axis(s):
    keys=[1135,12,224,218,7,1284,199,1222,194]if s>0 else [13,217,225,14,1102,184,1286,62]
    coords=sorted(set((y,x)for j in keys for x,y in ways[j][2]))
    def station(y):
        i=max(1,min(len(coords)-1,np.searchsorted(Y,y)))
        return mix(X[i-1],X[i],(y-Y[i-1])/(Y[i]-Y[i-1]))
    Y,X=zip(*coords)
    def slope(y):return (station(y+7.46)-station(y-7.46))/14.92
    return station,slope,Y

def car_model():
    key=R.choices(mobility.cars,mobility.weights)[0]
    if key[0] in ['高顶','旅行'] and R.random()>.538:key=choice(mobility.cars[:3])
    return mobility.asset(('car',*key))
def fcurve(o,prop,index,points,interpolation='LINEAR'):
    if not o.animation_data:
        o.animation_data_create()
    if not o.animation_data.action:
        o.animation_data.action=DB.actions.new(o.name+' · 学院路')
    act=o.animation_data.action
    fc=act.fcurves.new(data_path=prop,index=index)
    ks=fc.keyframe_points
    ks.add(len(points))
    ks.foreach_set('co',np.asarray(points,np.float32).ravel())
    for k in ks:k.interpolation=interpolation
    fc.update()
    if not o.animation_data.action_slot and act.slots:o.animation_data.action_slot=act.slots[0]

_SOUTH,_NORTH=-687.,706.

def _north_end(s,t,speed,station,offset):
    """Carry the northern end of a lane past the aerial framing if needed."""
    event=ceil(t)-int(s>0)  # Last visible frame northbound, first southbound.
    shot=next((q for q in takes if q.code in ('overview','whole')
               and q.start<=event<=q.end),None)
    if shot is None or (s<0 and event==shot.start):return _NORTH
    # The road sheet reaches Y=749. Test increasingly long sections within
    # that sheet. Leave a margin for the body, shutter and camera movement.
    for y in (_NORTH,714.,722.,730.,738.,742.):
        f=t+s*(y-_NORTH)*24/speed
        if f>takes[-1].end+.5:return y
        if not shot.start<=f<=shot.end:break
        eye,target=map(V,shot.at((f-shot.start)/(shot.length-1)))
        forward=(target-eye).normalized()
        right=forward.cross(V((0,0,1))).normalized()
        up=right.cross(forward)
        p=V((station(y)+s*offset,y,.85))-eye
        w=p.dot(forward)*18/shot.lens  # 36 mm horizontal gate at 16:9
        if abs(p.dot(right))>w+9 or abs(p.dot(up))>w*9/16+9:return y
    return _NORTH

def flow(max_frame):
    # Three lanes in each direction, space reserved for waiting buses.
    # Vehicles continue beyond the background before being culled. There is
    # no return teleport, dependency on drivers or reset during a shot.
    count=0
    for s in [-1,1]:
        station,slope,Y=axis(s)
        y0,y1=(_SOUTH,_NORTH) if s>0 else (_NORTH,_SOUTH)
        for lane,(speed,density) in enumerate([(12.167,41.71),(10.439,31.874),(8.914,44.156)]):
            t0=-abs((y1-y0)/speed)+u(.2,1.431)
            while t0*24<=max_frame+10:
                mesh=car_model();count+=1
                offset=(lane-1.5)*3.1+u(-.119,.119)
                def when(y):return 24*(t0+(y-y0)/(speed*s))
                north=_north_end(s,when(_NORTH),speed,station,offset)
                # The south-gate camera sees farther along the road. Give the
                # northbound car an extra 8 m of the surveyed lane before it
                # leaves view. Keep the sampled positions over the old interval.
                if count==364:
                    assert 4574<=when(_NORTH)<4576 and s>0
                    north=714.
                # Keep the original Y=706 key so all existing active frames
                # retain their exact interpolation as the lane is extended.
                anchors=sorted({y0,y1,north},reverse=s<0)
                ys=sorted(set(anchors+[y for y in Y if _SOUTH<y<north]),reverse=s<0)
                t=when(ys[0]);T=when(ys[-1])
                o=put(mesh,(station(ys[0])+s*offset,ys[0],.023),name='学院路 · '+('北行'if s>0 else '南行')+'%03d'%count)
                # With this rotation zero faces north; no branch cut through -pi.
                fcurve(o,'location',0,[(when(y),station(y)+s*offset)for y in ys])
                fcurve(o,'location',1,[(when(y),y)for y in anchors])
                fcurve(o,'rotation_euler',2,[(when(y),(pi if s<0 else 0)-atan(slope(y)))for y in ys])
                # Park spare instances beneath the two distant ends of the
                # road outside their active interval. Visibility is keyed
                # separately so there is no streak across a cut.
                fcurve(o,'location',2,[(t-40,-6),(t-7,.023),(T+7,.023),(T+40,-6)])
                # After the elevated turn a small number of long-range entry
                # and exit points were inside the shot. Move their visibility
                # keys into the blind side of the turn. The heights, motion,
                # road speed, and all other shots retain their own keys.
                a=t+{202:51,395:52,523:32}.get(count,0)
                b=T-{49:44,164:17}.get(count,0)
                if a!=t:assert 4383<t<a<4844
                if b!=T:assert 4383<b<T<4844
                fcurve(o,'hide_render',0,[(t-11,1),(a,0),(b,1)],'CONSTANT')
                t0+=density*u(.412,1.744)/speed
    log('学院路 · 直行车',count)
def parked():
    collection('10 · 街景/路口 · 等待通行')
    for j,start,offset,inc,n in [(208,382.127,-1.733,-1,8),(208,378.71,1.886,-1,7),
                                (205,473.619,1.791,1,11),(205,471.019,-1.814,1,6),
                                (207,-636.161,1.739,1,4),(207,-635.614,-1.647,1,8),
                                (29,175.308,1.844,1,1),(132,180.638,-1.724,-1,7),
                                (132,178.02,1.92,-1,6)]:
        for i in range(n):
            x,y,a=at(j,start,offset+u(-.114,.127))
            put(car_model(),(x,y,.024),a-pi*.5+u(-.022,.022))
            start+=inc*u(6.012,9.036)
