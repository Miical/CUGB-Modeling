"""暮色西操场。沿第一、第五道逆时针训练的人物和看台配景均属原创调度。

相邻两次同脚着地的距离决定运动周期。直道匀速，弯道按相应道次的
中心弧长计时。肢体以绝对形态键保存，轨迹与朝向为物件原生 F 曲线。
"""
from craft import *
from people import _X,_Y,_Z,_rx,_ry,_rz,_frame,_ring
import people as P
import ascent as A
from life import thin,_rest
from traffic import fcurve

# 与 sport.track 采用同一组中心、直道长和分道宽度。
_XC,_YC=103.621,-149.9
_L=84.39          # Length of one straight, metres.
_D=.212           # Contact duration as a fraction of two steps.
_STEP=3.926       # Double step of the leading runner at reference stature.

def _plant(p,step):
    # The planted shoe rolls on the lower convex hull of its actual
    # sole. Preserve the length walked off the rounded toe at each pivot.
    a=-1.11*(p/_D)**2.1
    y,z=P._FOOT[7]
    arc=y
    for yy,zz in P._FOOT[8:]:
        if -a<atan2(zz-z,yy-y):break
        arc+=hypot(yy-y,zz-z)
        y,z=yy,zz
    return V((.199+arc-step*p,0.,a))+V((-y*cos(a)-(P._ANKLE-z)*sin(a),
                                         -y*sin(a)+(P._ANKLE-z)*cos(a),0.))

def _recovery(step):
    last=_plant(_D,step)
    nodes=[(_D,*last),(.27,-.532,.292,-1.424),(.335,-.606,.445,-1.64),
           (.414,-.575,.627,-1.697),(.51,-.407,.645,-1.43),(.596,-.186,.504,-.891),
           (.682,.106,.337,-.408),(.772,.32,.245,-.068),(.836,.385,.231,.068),
           (.892,.38,.191,.135),(.944,.322,.141,.079),(1.,.199,.086,0.)]
    # Cubic Hermite derivative matching at landing, toe-off and the
    # intermediate landmarks. The ankle stays C2 within the flight.
    times=np.asarray([p[0]for p in nodes])
    positions=np.asarray([p[1:]for p in nodes])
    positions[1:,0]*=step/_STEP
    positions[-1,0]=.199
    n=len(nodes)
    roots=np.eye(n)
    rhs=np.zeros((n,3))
    rhs[0]=(last-_plant(_D-.0001,step))/.0001
    rhs[-1]=(-step,0.,0.)
    for i in range(1,n-1):
        a,b=times[i]-times[i-1],times[i+1]-times[i]
        roots[i,i-1:i+2]=b,2*(a+b),a
        rhs[i]=3*((positions[i]-positions[i-1])*(b/a)+(positions[i+1]-positions[i])*(a/b))
    slopes=np.linalg.solve(roots,rhs)
    return [(float(t),V(v),V(d))for t,v,d in zip(times,positions,slopes)]

_STRIDES={1:_STEP,6:3.61}
_FLIGHT={d:_recovery(d) for d in _STRIDES.values()}

def _stride(t,period,h,width,step):
    t%=1.
    c=tau*t
    contact=period*_D/24.
    air=period*(.5-_D)/24.
    # Match the take-off and landing velocities to a ballistic flight.
    g=9.81/h
    u=t%.5*period/24.
    z=.873
    if u<contact:z-=.5*g*air*u*(1.-u/contact)
    else:z+=.5*g*(u-contact)*(air-u+contact)
    root=V((.016*sin(c+.36),0.,z))
    hips=_rz(.124*cos(c+.45))@_ry(-.029*sin(c))
    spine=_rz(-.153*cos(c+.45))@_rx(-.151-.016*cos(2*c))@_ry(.029*sin(c))
    feet={}
    for s in (-1,1):
        p=t if s==1 else (t+.5)%1
        y,z,a=_plant(p,step) if p<=_D else P._profile(p,_FLIGHT[step])
        ankle=V((s*(.065+.015*sin(pi*max(p-_D,0.)/(1.-_D))**2),y,z))
        # Let the swinging leg bend to accommodate the ballistic pelvis.
        # The transition is smooth and stays inactive on the planted leg.
        hip=root+hips@(_X*(P._HIP*s))
        distance=(ankle-hip).length
        if distance>.824:
            length=.824+.011*tanh((distance-.824)/.011)
            ankle=hip+(ankle-hip)*(length/distance)
        feet[s]=ankle,a
    q={'hip':_frame(root,hips),'chest':_frame(root,spine)}
    q['head']=_frame(root+spine@V((0,.022,.548)),_rz(-.02*cos(c))@_rx(-.081))
    tie=V((0,-.117,.162))
    swing=_rx(-.449+.279*sin(2*c-1.16))@_ry(.16*sin(c-.31))
    q['fall']=q['head']@_frame(tie-swing@tie,swing)
    for s,(ankle,a) in feet.items():
        A._leg(q,s,q['hip']@(_X*(P._HIP*s)),ankle,V((s*.055,1,.09)),1.)
        q['foot',s]=_frame(ankle-_rx(a)@(_Z*P._ANKLE),_rx(a))
        q['toe',s]=q['foot',s].copy()
        r=s*cos(c+.56)
        upper=-.294-.749*r
        flex=1.62-.23*r
        arm=q['chest']@V((s*.193*width,-.005,P._SHOULDER))
        hum=spine@_ry(-s*(.235+.169*exp(-5*(r-.35)**2)))@_rx(upper)
        fore=spine@_rz(s*(.161-.154*r))@_ry(-s*.106)@_rx(upper+flex)
        elbow=arm-hum@(_Z*P._UPPER)
        wrist=elbow-fore@(_Z*P._LOWER)
        A._arm(q,s,arm,wrist,elbow-arm,1.)
        q['hand',s]=_frame(wrist,q['forearm',s].to_3x3()@_rz(s*.466)@_rx(-.08))
    for m in q.values():m.translation*=h
    return q

class _Runner(A._Athlete):
    def __init__(self,i,pace):
        P._Suit.__init__(self,i,'sprint')
        self.lead=True
        self.step=_STRIDES.get(i,_STEP)
        self.period=24*self.step*self.scale/pace
        self.coat,self.trim,self.leg=(
            ('秋衣 · 衣身晨橙','秋衣 · 拼色丹红','秋衣 · 长裤夜蓝') if i==1 else
            ('秋衣 · 衣身天青','秋衣 · 拼色深湖','秋衣 · 长裤玄灰'))
        self.tights()
        self.jersey()
        self.head()
        self.prepare()
        self.gaze()

    def haircut(self,width):
        super().haircut(width)
        if self.i!=1:return
        # The tie is fixed to the skull; the tail tapers and trails in flight.
        centre=[(0,-.124,.165),(.001,-.146,.171),(.003,-.162,.161),
                (.004,-.171,.139),(.004,-.177,.105),(.003,-.181,.064),
                (0,-.19,.026),(-.004,-.203,-.004),(-.009,-.216,-.028),
                (-.014,-.234,-.047)]
        self.tube('fall',centre,[.019,.029,.034,.037,.038,.035,.03,.025,.018,.004],self.hair,18,
                  [.018,.025,.027,.029,.032,.03,.026,.019,.012,.003])
        for k in range(5):
            strand=[(x+(.007+.004*j/9)*(k-2),y-.012-.006*sin(.76*j+k),
                     z-.006+.008*cos(.67*j+k))for j,(x,y,z) in enumerate(centre)]
            self.tube('fall',strand,[.004,.008,.013,.014,.014,.014,.011,.009,.006,.001],self.hair,8)
            if k in (1,3):self.tube('fall',strand[1:-1],.0011,'人像 · 丝',5)

    def arm(self,s):
        lo,hi,mid,k=('forearm',s),('arm',s),('elbow',s),('hand',s)
        rows=[];colors=[]
        # Running shirt, watch, forearm and hand held in a loose curl.
        for key,z,w,d,c in (
                (lo,-.008,.029,.031,None),(lo,.028,.028,.033,None),
                (lo,.08,.032,.039,None),(lo,.137,.044,.047,None),
                (lo,.194,.045,.049,None),(lo,.218,.044,.046,None),
                (mid,-.008,.044,.046,None),(mid,.021,.046,.047,None),
                (hi,-.244,.046,.048,None),(hi,-.199,.049,.053,None),
                (hi,-.173,.055,.057,None),(hi,-.177,.067,.069,self.trim),
                (hi,-.164,.068,.069,self.trim),(hi,-.121,.067,.072,self.coat),
                (hi,-.103,.071,.072,self.coat),(hi,-.094,.069,.069,self.coat),
                (hi,-.056,.075,.076,self.coat),(hi,-.021,.072,.078,self.coat),
                (hi,.014,.067,.072,self.coat),(hi,.038,.054,.056,self.coat),
                (hi,.052,.023,.03,self.coat)):
            rows.append((key,_ring(0,0,z,w*self.width,d*self.width,22,.984,
                                   .036 if c else .005,len(rows)+s,.003 if c else 0)))
            if len(rows)>1:colors.append(c or self.skin)
        self.loft(rows,colors)
        if s<0:
            self.shape(lo,[(0,0,z,.031,.035)for z in (.015,.037)],A._DARK,22)
            self.bead(lo,(-.03,0,.026),.005,.021,.021,A._METAL,18,8)
            self.bead(lo,(-.035,0,.026),.003,.019,.019,'人像 · 屏',18,8)
        self.shape(k,[(s*x,0,z,w,d)for x,z,w,d in (
            (-.007,-.094,.012,.029),(-.004,-.083,.019,.038),
            (0,-.062,.023,.041),(0,-.031,.024,.037),
            (0,-.016,.025,.032),(0,.009,.024,.026))],self.skin,18,.87)
        for j in range(4):
            y=.0295-j*.019
            z=-.095+.006*max(j-1,0)
            self.tube(k,[(s*.006,y,z+.02),(s*.002,y,z+.001),
                         (-s*.009,y,z-.009),(-s*.029,y,z-.008),
                         (-s*.045,y,z+.001),(-s*.047,y,z+.02),
                         (-s*.038,y,z+.028)],
                      [.011,.011,.01,.01,.009,.009,.006],self.skin,9,ref=_Y)
        self.tube(k,[(-s*.011,.019,-.029),(-s*.021,.035,-.045),
                     (-s*.036,.04,-.061),(-s*.053,.029,-.072),
                     (-s*.056,.012,-.081)],
                  [.017,.016,.014,.012,.008],self.skin,11,ref=_Z)

    def tube(self,k,path,w,*args,**kw):
        if k=='fall' and self.i==1 and len(path)==6:return
        if isinstance(k,tuple) and k[0]=='foot' and w==.0025:
            path=[(x,y,z-.0024) for x,y,z in path]
        super().tube(k,path,w,*args,**kw)

    def tights(self):
        w=self.width
        self.shape('hip',[(0,y,z,b*w,d)for y,z,b,d in
            ((0,-.077,.107,.068),(-.007,-.05,.137,.095),
             (-.009,.007,.161,.119),(0,.063,.145,.095),
             (0,.091,.134,.085),(0,.128,.127,.08))],self.leg,26)
        for s in (-1,1):
            self.shoe(s)
            self.shape(('shin',s),[(0,0,.049,.04,.043),(0,0,.055,.04,.043),
                                    (0,0,.06,.038,.042)],self.trim,16)
            k='leg',s
            profile=(
                (-.354,.046,.048,0),(-.341,.046,.048,0),(-.333,.046,.049,0),
                (-.316,.044,.048,-.002),(-.28,.043,.048,-.005),
                (-.192,.05,.061,-.009),(-.142,.057,.066,-.009),
                (-.091,.058,.063,-.003),(-.058,.055,.06,0),(-.033,.055,.061,0),
                (0,.059,.063,0),(.031,.055,.061,0),(.06,.061,.065,.004),
                (.128,.07,.076,.006),(.138,.071,.077,.006),
                (.132,.083,.086,.005),(.146,.083,.086,.005),
                (.178,.081,.086,.003),(.212,.083,.091,0),(.272,.09,.099,-.003),
                (.324,.096,.105,-.006),(.362,.099,.108,-.005),(.415,.092,.101,0),
                (.443,.071,.081,0))
            rows=[];colors=[]
            for j,(z,b,d,y) in enumerate(profile):
                rows.append((k,_ring(0,y,z,b*w,d,24,.943,.031 if j>14 else .009,
                                      .855*j,.004 if j>14 else .0014)))
                if j:colors.append(self.trim if j in (1,16) else self.leg)
            start=len(C.faces)
            self.loft(rows,colors)
            for j in range(16,len(rows)-1):
                for i in (-1,0):
                    C.slots[start+j*24+(i+(12 if s<0 else 0))%24]=C.indices[self.trim]

    def knee(self,q,s,v):
        # Fillet along the two limb tangents to keep cloth folds on the
        # compressed side of a deep bend clear of the rear of the knee.
        up=q['thigh',s].to_3x3()@_Z
        down=q['shin',s].to_3x3()@_Z
        half=max(.0001,.5*up.angle(down))
        radius=max(.084,.056/tan(half))
        span=radius*tan(half)
        t=v[:,2];y=v[:,1]
        p=np.clip(t,-span,span)
        b=np.sin(p*half/span);c=np.cos(p*half/span)
        a=v.copy()
        a[:,1]=(radius+y)*c-radius/cos(half)-(t-p)*b
        a[:,2]=(radius+y)*b+(t-p)*c
        cover=np.clip((.05+y)/.096,0.,1.)
        a[:,1]+=radius*(1./cos(half)-1.)*np.maximum(0.,1.-(t/span)**2)**2*cover**2*(3.-2.*cover)
        m=np.asarray(q['knee',s])
        return (a*self.scale)@m[:3,:3].T+m[:3,3]

    def pose_at(self,t):
        return _stride(t,self.period,self.scale,self.width,self.step)

    def at(self,t):
        pose=self.pose_at(t)
        result=np.empty_like(self.raw,dtype=np.float32)
        for key,idx,v in self.groups:
            if key[0]=='leg':
                result[idx]=self.knee(pose,key[1],v)
                continue
            if key[0] in ('arm','forearm','elbow'):
                bent=self.bend(pose,key,v)
                if key[0]=='arm' and pose[key].to_3x3().col[2].dot(pose['chest'].to_3x3().col[2])>0:
                    # Anchor the cap of each raglan sleeve on the chest.
                    y=np.clip((v[:,2:3]+.119)/.148,0.,1.)
                    p=np.asarray(pose['chest'])
                    a=v+np.array([.155*key[1]*self.width,-.008,.446])
                    target=(a*self.scale)@p[:3,:3].T+p[:3,3]
                    bent+=(target-bent)*(.802*y*y*(3-2*y))
                result[idx]=bent
                continue
            if key=='fall':
                v=v.copy()
                lag=np.clip((.162-v[:,2])/.218,0.,1.)**2
                v[:,1]-=.017*lag*sin(2*tau*t-1.7)
                v[:,0]+=.014*lag*cos(tau*t-1.)
            m=np.asarray(pose[key])
            q=(v*self.scale)@m[:3,:3].T+m[:3,3]
            if key=='chest':
                a=np.asarray(pose['hip'])
                u=np.clip((.314-v[:,2:3])/.183,0.,1.)
                q+=((v*self.scale)@a[:3,:3].T+a[:3,3]-q)*u*u*(3-2*u)
            result[idx]=q
        self.look(.131,result,pose)
        return result

def _path(s,lane):
    radius=36.5+(lane-.5)*1.22
    arc=pi*radius
    lap=2*(_L+arc)
    u=np.mod(s,lap)
    angle=(pi+tau*np.floor(s/lap)+np.clip((u-_L)/radius,0.,pi)
           +np.clip((u-2*_L-arc)/radius,0.,pi))
    x=_XC+radius*np.cos(angle)
    y=_YC+_L/2-np.clip(u,0.,_L)+np.clip(u-_L-arc,0.,_L)+radius*np.sin(angle)
    z=.153+.004*np.clip((np.abs(x-_XC)-36.5)/.54+.5,0.,1.)
    return x,y,z,angle

def _race(take,last):
    # Keep each training group at a fixed separation, even outside the
    # two featured shots. The lanes between them are used by life.py.
    # Outfit, lane, m/s, start Y, cycle phase at the first frame of the
    # stand shot, and offsets along the lane for the linked figures.
    for j,(i,lane,pace,y0,phase,offsets) in enumerate((
            (1,1,6.13,-152.1,.022,(0.,-81.,107.)),
            (6,5,5.43,-150.2,.67,(0.,-115.,129.)))):
        run=_Runner(i,pace)
        n=64
        C.verts[:]=run.at(-1/n)
        me=flush('跑步 · 第%d道'%lane,True)
        phase=(phase-(take.start-1)/run.period)%1
        P._bake(me,run,run.period,phase,n=n)
        me['双步距离 (m)']=run.step*run.scale
        me['双步帧数']=run.period
        me['起始相位']=phase
        frames=np.arange(-1.,last+2)
        for k,offset in enumerate(offsets):
            x,y,z,a=_path((_YC+_L/2-y0)+offset+pace*(frames-take.start)/24,lane)
            ob=put(me,(x[0],y[0],z[0]),name='西场 · 训练 %d-%d'%(lane,k+1))
            if k:_kit(ob,run,2*k+j*3)
            for d,value in enumerate((x,y,z,a)):
                fcurve(ob,'location' if d<3 else 'rotation_euler',d if d<3 else 2,
                       thin(frames,value,.00038 if d<3 else .00007))
            ob.animation_data.action.name=ob.name+' · 匀速绕场'
            ob['训练速度 (m/s)']=pace

class _Stretch(_Runner):
    """Two sustained side lunges on the apron, both soles planted."""
    def __init__(self,i):
        super().__init__(i,1.)
        self.idle=True

    def pose_at(self,t):
        c=tau*t
        transfer=.934*sin(c)-.066*sin(3*c)
        lean=self.i==4
        hip=V((.129*transfer,0.,.821-.035*transfer**2))
        torso=_ry(-.12*transfer if lean else .283*transfer)@_rx(-.292 if lean else -.058)
        q={'hip':_frame(hip,_ry(.041*transfer)),'chest':_frame(hip,torso)}
        head=hip+torso@V((0,.022,.548))
        q['head']=_frame(head,_rz(.143*sin(c-.47))@_ry(.132*transfer)@_rx(-.14 if lean else .037))
        q['fall']=q['head'].copy()
        for s in (-1,1):
            foot=V((s*.373,0.,0.))
            ankle=foot+P._ANKLE*_Z
            q['foot',s]=_frame(foot,_rz(-s*.378))
            q['toe',s]=q['foot',s].copy()
            A._leg(q,s,q['hip']@(_X*(P._HIP*s)),ankle,V((s*.734,1,.14)),1.)
            shoulder=q['chest']@V((s*.193*self.width,-.005,P._SHOULDER))
            if lean:
                wrist=q['hip']@V((s*.194,.099,.1))
                pole=V((s*.915,-.803,-.198))
                hand=_rz(s*.391)@_rx(-.244)
            else:
                wrist=q['chest']@V((s*.074,.072,.933))
                pole=torso@V((s,0.,.18))
                hand=torso@_rz(-s*.146)@_ry(s*(pi-.348))
            A._arm(q,s,shoulder,wrist,pole,1.)
            q['hand',s]=_frame(wrist,hand)
        for m in q.values():m.translation*=self.scale
        return q

def _apron():
    for i,period,phase,x,y,yaw,dye in (
            (4,142,.267,54.793,-147.149,-1.471,6),
            (7,187,.711,54.249,-145.583,-1.337,2)):
        athlete=_Stretch(i)
        n=24
        C.verts[:]=athlete.at(-1/n)
        me=flush('热身 · '+('侧弓步' if i==4 else '举臂拉伸'),True)
        P._bake(me,athlete,period,phase,n)
        ob=put(me,(x,y,.147),yaw)
        _kit(ob,athlete,dye)
    for j,(i,pose,x,y,yaw,dye) in enumerate((
            (6,'chat',54.91,-168.82,-2.632,4),(3,'chat',55.233,-169.92,-.127,3),
            (8,'stand',54.624,-170.39,-1.001,2),(11,'phone',54.647,-123.83,-1.705,6),
            (5,'stand',54.278,-123.02,-1.956,1))):
        me=_rest(i,pose)
        ob=put(me,(x,y,.147),yaw,name='西场 · 场边 %02d'%(j+1))
        P.recolor(ob,dye)

def _seat(i,tier,look):
    # The front row overlooks the landing, the remaining rows a narrow
    # tread between the riser and the seat backs. Turn the shoes out to
    # fit that space. Keep the seat top at local z = 0.44 m in either case.
    import stand
    suit=P._Suit(i,'sit')
    if look is not None:suit.pose='rest'
    suit.trousers();suit.torso();suit.props();suit.head();suit.prepare()
    h=suit.scale
    above=.121+(stand.HIGH if tier else stand.BOT-stand.DECK)
    front=.153 if tier else .111
    q=P._kinematics(i,'sit',0.)
    for s in (-1,1):
        toe=1.189 if tier else .147+.066*(i%3)
        ankle=.54 if tier else .632+.038*s*(-1 if i%2 else 1)
        ground=V((s*.136,(ankle-front)/h,(.44-above)/h))
        q['foot',s]=q['toe',s]=_frame(ground,_rz(-s*toe))
        A._leg(q,s,q['hip']@(_X*(P._HIP*s)),ground+_Z*P._ANKLE,V((s*.127,1,.29)),1.)
        if look is None:continue
        # Forearms rest immediately above the knees.
        shoulder=q['chest']@V((s*.189*suit.width,-.005,P._SHOULDER))
        wrist=q['knee',s].translation+V((-.026*s,-.083+.033*sin(i+s),.105))
        A._arm(q,s,shoulder,wrist,V((s*.46,-.73,-1)),1.)
        q['hand',s]=_frame(wrist,_rz(.244*s)@_rx(1.35)@_rz(s*1.38))
    if look is not None:
        q['head']=_frame(q['head'].translation,_rz(look)@_rx(-.094))
        q['fall']=q['head']
    C.verts[:]=suit.at_pose(q)
    return flush('看台 · '+('小坐' if look is None else '观赛'),True),front

def _terraces():
    import stand
    # Row and seat are zero based, numbered from the centre of the stand.
    slots=(
        (-1,0,0, 5, 3,-.563),(-1,0,0, 7, 8,.494),
        (-1,0,3,14,10,None),(-1,0,3,16, 4,.128),
        (-1,1,1, 2, 0,.062),(-1,1,1, 4, 5,.282),
        ( 1,0,2, 2, 1,None),( 1,0,2, 4, 6,-.508),
        ( 1,0,2, 6,11,-.325),( 1,0,6,15, 2,.182),
        ( 1,1,0, 9, 7,-.174),( 1,1,0,11, 9,-.326),
        ( 1,1,5,24, 4,None),( 1,2,3, 7, 6,.142),(1,2,3, 9,3,.417))
    dyes=(3,2,1,7,5,4,6,3,2,0,1,4,5,6,2)
    for j,(side,block,row,seat,i,look) in enumerate(slots):
        left,right=((12.829 if row<5 else (1.822 if row>=8 else .706),24.025),
                    (26.572,49.718),(51.612,75.197))[block]
        count=int((right-left)/.523)
        y=stand.Y0+side*mix(left,right,(seat+.5)/count)
        z=stand.BOT+row*stand.HIGH+.121
        x=stand.FIRST-row*stand.ROW
        me,bias=_seat(i,row,look)
        ob=put(me,(x+bias,y,z-.44),-pi*.5,name='西场 · 看台 %02d'%(j+1))
        P.recolor(ob,dyes[j])
        ob['席位']='%s%s区 %d 排 %d 座'%('南'if side<0 else'北','红黄蓝'[block],row+1,seat+1)

def _kit(ob,athlete,dye):
    for m,key in zip((athlete.coat,athlete.trim,athlete.leg),('衣身','拼色','长裤')):
        slot=ob.material_slots[ob.data.materials.find(m)]
        slot.link='OBJECT'
        slot.material=mats['秋衣 · '+key+str(dye%8+1)]

def build():
    """Call after sports, characters and palette initialization."""
    from itinerary import takes
    take=next(t for t in takes if t.code=='stand')
    A._palette()
    collection('12 · 师生/西场 · 训练')
    for name,c in (('衣身晨橙','ff9234'),('拼色丹红','cc3d25'),('长裤夜蓝','313957'),
                   ('衣身天青','47b2cd'),('拼色深湖','0c5278'),('长裤玄灰','393849')):
        P._cloth(name,c)
    _race(take,takes[-1].end)
    _apron()
    _terraces()
