"""Three anonymous adult riders on the east-west avenue (site key 302).

Built after people and traffic. Bicycle coordinates are metres, +Y forward
and +X to the rider's right. The rear axle follows a curve parameterised
by distance. The crank cadence and gear ratio set the speed. Absolute shape
keys drive the pedal strokes. A Hook modifier keeps both hands on the grips
as the fork turns. All animation is native. The riders and trips are staged.
"""
from core import *
import campus as ca
import people as person
import cyclespot,lighting,transmission
from edition import FPS
from itinerary import takes,source_takes,RIDE
from life import thin
import rideclock
from traffic import fcurve
from people import _X,_Y,_Z,_rx,_ry,_rz,_axis,_frame,_ik,_half

# A lead and a tail keep the trajectories live throughout both shutters.
TAIL=ceil(source_takes[-1].end/FPS)+3

# Radius, wheelbase, teeth, frames per turn, crank phase at frame one.
# Base cadence. Keep both crossings at their surveyed positions,
# allowing for the different time interval between daylight and night.
anchor=next(t.start for t in source_takes if t.code=='pedal')-1
phase=(.16+(1715.-anchor/RIDE)/26.4)%1.
designs=((.336,1.078,38,26.4*RIDE,phase),(.326,1.046,39,27.7*RIDE,.534))
x0=360.+(anchor/RIDE-1715.)*tau*.336*38/(26.4*22)
x2=-102.4-(anchor/RIDE-1715.)*tau*.326*39/(27.7*26)
assert 320.<x0<379. and -160.<x2<-60.,(x0,x2)

# Model, sprocket teeth, direction, start X at rear axle, clothes and enamel.
trips=((0,22,-1,x0,2,'深蓝漆'),(1,22,-1,387.8,1,'海水蓝'),(1,26,1,x2,4,'共享黄'))

def speed(j):
    k,n=trips[j][:2]
    r,_,gear,period,_=designs[k]
    return tau*r*FPS*gear/(period*n)

def ease(x,a,b):
    v=np.clip((x-a)/(b-a),0.,1.)
    return v*v*v*(10+v*(-15+6*v))

def track(j,x):
    """Keep right. Use the marked outside lane in the west, passing
    pedestrians at breaks in the low railing. No crossing of the centre line.
    """
    _,_,sign=trips[j][:3]
    X,Y=np.array(ca.roads[302][1]).T
    # Smooth every survey vertex over several metres. Blending each
    # change in slope gives a twice differentiable curve for the lean.
    m=np.diff(Y)/np.diff(X)
    y=Y[0]+m[0]*(x-X[0])
    for u,q in zip(X[1:-1],np.diff(m)):
        y+=q*2.24*np.logaddexp(0,(x-u)/2.24)
    # Inspection covers run 2.335 m north of the centre line.
    a=(1.665 if sign<0 else 2.18)+.073*np.sin(.095*x+j*1.69)+.049*np.cos(.041*x-j)
    if sign<0:
        # Cross between the two northerly posts at the Zhongbei intersection.
        b=3.91+.037*np.cos(.141*x-j)
        if j==0:
            u=(ease(x,10,-5)-ease(x,-69,-81)+ease(x,-91,-102)
                  -ease(x,-135,-147)+ease(x,-204,-218))
        else:
            u=ease(x,-23,-38)-ease(x,-79,-95)+ease(x,-135,-147)
    else:
        # At the same four posts take the gap south of the yellow line.
        b=3.921+.039*np.sin(.144*x)
        u=ease(x,-78,-96)
        a+=(.694-a)*np.exp(-((x-13.012)/11.72)**2)
        # Clear the transverse drain at the mouth of the side street.
        a+=(2.66-a)*np.exp(-((x-280.79)/8.6)**2)
    return y-sign*(a+(b-a)*u)

def strip_rise(x,y,r):
    """Vertical envelope of a rolling tyre on roadkit.hump's six slopes."""
    h=np.zeros_like(x)
    for k in (-257.126,-113.231):
        ids=abs(x-k)<1.
        if not ids.any():continue
        u,v,a=ca.along(302,k)
        d=(x[ids]-u)*cos(a)+(y[ids]-v)*sin(a)
        z=np.zeros_like(d)
        for i in range(6):
            edge=.083*(i-3)
            low=.003+.039*sin(pi*i/6)
            slope=(.003+.039*sin(pi*(i+1)/6)-low)/.083
            q=np.clip(d+r*slope/hypot(1,slope),edge,edge+.083)
            z=np.maximum(z,low+slope*(q-edge)+np.sqrt(np.maximum(0,r*r-(q-d)**2))-r)
        h[ids]=z
    return h

def rake(k):
    r,L=designs[k][:2]
    return atan2(.5*L-.329,.86-r)

def motion(j):
    """Rear axle pose, then steer and rolling angles for both wheels."""
    k,_,direction,x0=trips[j][:4]
    r,L=designs[k][:2]
    v=speed(j)
    X=x0+direction*np.arange(-2.,v*TAIL+2.,.05)
    weight=np.exp(-.5*(np.arange(-54,55)/17)**2)
    Y=np.convolve(track(j,X[0]+direction*(np.arange(-54,len(X)+54)*.05)),weight/weight.sum(),'valid')
    # Follow distances measured on the path. The same interval covers
    # the cut, the shutter on both sides and the end of the last shot.
    s=np.r_[0.,np.cumsum(np.hypot(np.diff(X),np.diff(Y)))]
    s-=np.interp(0,(X-x0)*direction,s)
    yaw=np.unwrap(np.arctan2(-np.gradient(X),np.gradient(Y)))
    curve=np.gradient(yaw,s)
    times,ratios=rideclock.timeline(1+s*(FPS/v))
    bank=-np.arctan((v*ratios)**2*curve/9.81)
    turn=L*curve
    # Denser samples only around transverse strips so the wheel height
    # is not averaged over a whole frame as it passes a sharp edge.
    band=(abs(X+113.231)<2.)|(abs(X+257.126)<2.)
    if band.any():
        band[-1]=False
        v0=np.arange(len(X))
        t=np.sort(np.concatenate([v0]+[v0[band]+a/5 for a in range(1,5)]))
        X,Y,s,yaw,bank,turn=(np.interp(t,v0,a) for a in (X,Y,s,yaw,bank,turn))
    # Front and back wheels rise successively over the speed strip.
    h=strip_rise(X,Y,r)
    rise=strip_rise(X-L*np.sin(yaw),Y+L*np.cos(yaw),r)
    # The front assembly steers on its inclined axis. Correct for the
    # projected angle and small camber-induced change in rolling height.
    Z=.023+r+h-(r-.021)*(1-np.cos(bank))
    pitch=np.arcsin((rise-h)/(L*np.cos(bank)))
    for _ in range(3):
        a=rake(k)+pitch
        steer=np.arctan2(turn*np.cos(bank),np.cos(a)-turn*np.sin(bank)*np.sin(a))
        normal_z=np.cos(bank)*np.sin(a)*np.sin(steer)-np.sin(bank)*np.cos(steer)
        fz=.023+.021+rise+(r-.021)*np.sqrt(1-normal_z*normal_z)
        pitch=np.arcsin((fz-Z)/(L*np.cos(bank)))
    # The front wheel travels further on bends. Counter-rotate both
    # wheel meshes by the transient chassis pitch over the speed strip.
    fx=X+L*(np.sin(bank)*np.sin(pitch)*np.cos(yaw)-np.cos(pitch)*np.sin(yaw))
    fy=Y+L*(np.sin(bank)*np.sin(pitch)*np.sin(yaw)+np.cos(pitch)*np.cos(yaw))
    def roll(x,y,z):
        dist=np.r_[0.,np.cumsum(np.sqrt(np.diff(x)**2+np.diff(y)**2+np.diff(z)**2))]
        return -(dist-np.interp(0,s,dist))/r-pitch
    return (rideclock.timeline(1+s*(FPS/v))[0],np.array([X,Y,Z,pitch,bank,yaw,steer,roll(X,Y,Z),roll(fx,fy,fz)]))

# Crank position and length, hip joint Y/Z, grip Y/Z. The two build sizes
# inherit their stature, shoes, autumn clothes and bags from people.py.
fits=((.036,.307,.167,-.157,1.064,.403,1.041),
      (.041,.301,.16,-.133,1.017,.369,1.015))
PEDAL=.158
GRIP=.242

def ankle_pitch(a):
    return -.127+.159*cos(a-.36)

class Cyclist(person._Suit):
    def __init__(self,k):
        super().__init__(k,'ride')
        self.trousers()
        self.sit=True
        self.torso()
        self.sit=False
        self.carry()
        self.head()
        for s in (-1,1):self.grasp(s)
        self.helmet()
        self.prepare()

    def trousers(self):
        if self.i:return super().trousers()
        self.shape('hip',[(0,-.008,-.088,.09,.064),(0,-.011,-.078,.128,.089),
                  (0,-.012,-.065,.151,.104),(0,-.012,-.034,.174,.12),
                  (0,-.011,.006,.179,.122),(0,-.006,.051,.173,.114),
                  (0,0,.099,.157,.102)],self.leg,28,.836)
        # The cuff and thigh are in one sleeve. Distance along the leg
        # is measured from the knee, with negative distances toward the shoe.
        n=24
        seam='秋衣 · 裤缝 · 铁青'
        if seam not in mats:person._cloth('裤缝 · 铁青','354e68')
        for s in (-1,1):
            self.shoe(s)
            key='denim',s
            rows=[]
            for j,(z,y,w,d,ruffle,tilt) in enumerate((
                    (-400,0,46,48,8,2),(-397,0,48,50,9,2),(-381,0,48,50,13,2),
                    (-377,1,49,51,16,2),(-373,2,54,57,51,2),(-365,3,56,61,55,4),
                    (-353,1,55,60,56,6),(-346,-3,48,53,34,7),(-339,-3,54,58,63,8),
                    (-326,-1,56,61,47,6),(-315,-1,52,56,32,5),(-289,-4,58,62,34,4),
                    (-244,-5,64,70,19,4),(-184,-8,69,73,26,5),(-145,-7,67,71,33,6),
                    (-116,-8,66,65,44,7),(-95,-8,64,65,43,8),(-81,-4,66,64,51,8),
                    (-70,-4,63,61,31,8),(-55,-3,65,65,49,9),(-43,-2,63,66,36,6),
                    (-23,2,65,65,32,4),(0,6,67,67,16,2),(21,8,68,69,19,4),
                    (42,8,67,72,33,6),(56,8,69,74,25,5),(73,10,70,75,38,6),
                    (98,11,71,78,21,6),(139,12,74,81,24,5),(174,12,77,85,21,4),
                    (215,11,82,92,17,5),(253,8,86,97,22,5),(283,7,88,103,26,4),
                    (298,6,89,105,23,4),(313,4,90,104,16,4),(341,1,92,106,14,4),
                    (376,-2,93,108,13,4),(412,-4,89,104,11,3),
                    (436,-3,83,92,11,3),(458,-3,66,73,9,2))):
                wave=.779*j+s*.61
                row=person._ring(.0014*sin(wave)*s,.001*y,.001*z,.001*w,.001*d,
                                  n,.939,.001*ruffle,wave,.001*tilt)
                rows.append((key,row))
            welt='秋衣 · 靛'
            self.loft(rows,[welt]*3+[self.leg]*(len(rows)-4))
            side=0 if s>0 else n//2
            self.tube(key,[row[side]for k,row in rows[3:35]],.00129,seam,6,ref=_Y)
            cuff=rows[2][1]
            self.loop(key,cuff,.00114,self.leg,5,_Z)
            # The sewn pocket and flap both follow the thigh's curvature.
            def edge(j,r,h):
                x,y,z=rows[j][1][(side+r)%n]
                a=tau*(side+r)/n
                return (x+h*cos(a),y+h*sin(a),z)
            for start,end,outset in [(29,33,.0043),(32,34,.0071)]:
                strip=[]
                for j in range(start,end+1):
                    # Taper the two bottom corners of the stitched panel.
                    def corner(r,h):
                        if j!=29:return edge(j,r,h)
                        return V(edge(j,r,h)).lerp(V(edge(j,int(r/2),h)),.42)
                    v=[corner(r,outset)for r in range(-2,3)]
                    v.extend(corner(r,-.003)for r in range(2,-3,-1))
                    strip.append((key,v))
                self.loft(strip,self.leg)
                self.tube(key,strip[0][1][:5],.00132,seam,5,ref=_Z)
            self.bead(key,edge(33,0,.007),.002,.0045,.0045,person._zip,10,4)

    def roll(self,q,s,v):
        # Bend the cloth around a fillet tangent to both lower and upper
        # leg axes. Restore the kneecap volume on the outside of the turn.
        lo=q['shin',s].to_3x3()@_Z
        hi=q['thigh',s].to_3x3()@_Z
        half=max(.0001,.5*lo.angle(hi))
        axis=_axis(lo+hi,lo.cross(hi))
        radius=max(.101,.064/tan(half))
        span=radius*tan(half)
        a=v.copy();y,z=v[:,1],v[:,2]
        pivot=np.clip(z,-span,span)
        c=np.cos(half*pivot/span);b=np.sin(half*pivot/span)
        a[:,1]=(radius+y)*c-radius/cos(half)-(z-pivot)*b
        a[:,2]=(radius+y)*b+(z-pivot)*c
        fold=np.maximum(0.,1.-(z/span)**2)**2
        a[:,1]+=radius*(1./cos(half)-1.)*fold*ease(y,-.071,.061)
        pts=(a*self.scale)@np.asarray(axis).T+np.asarray(q['knee',s].translation)
        _,_,_,cy,cz,*_=fits[self.i]
        # Shape the inner thigh around the saddle nose at the bottom
        # of the stroke. Keep the seat correction above the knee.
        pressure=ease(z,.116,.246)*ease(z,.414,.303)
        pts[:,0]+=s*.034*pressure*ease(-s*v[:,0],.026,.092)
        w=np.clip((.16-abs(pts[:,1]-cy))/.075,0,1)*np.clip((.141-abs(pts[:,0]))/.049,0,1)
        pts[:,2]+=w*ease(z,.136,.25)*np.maximum(0.,cz-.083*self.scale-pts[:,2])
        return pts

    def shoe(self,s):
        if self.i:return super().shoe(s)
        # Millimetre sections from heel to toe. The platform touches
        # the gum tread at y=130 and its contact patch stays on z=0.
        foot=('foot',s)
        sections=(
            # y, centre, half width, tread, welt, collar
            (-78,0,11,11,42,75),(-75,0,22,7,40,87),(-69,0,31,3,39,93),
            (-60,0,38,0,37,96),(-44,1,42,0,36,98),(-21,1,45,0,35,100),
            (1,1,45,1,33,104),(19,1,44,3,32,115),(34,1,45,3,31,125),
            (47,1,47,2,30,120),(60,1,49,1,28,109),(74,1,51,0,27,98),
            (88,0,53,0,26,87),(102,0,55,0,26,77),(116,0,56,0,26,69),
            (130,0,56,0,26,65),(145,-1,55,0,26,63),(158,-2,53,0,26,61),
            (173,-4,49,4,28,59),(184,-5,43,7,31,56),(192,-6,34,11,35,54),
            (197,-6,23,14,39,51),(199,-6,10,16,43,48))
        dims=np.asarray(sections,float).T
        def section(y):
            _,x,w,h,z,top=[float(np.interp(y,dims[0],c)) for c in dims]
            return x*s,w,h,z,top
        def frame(y):return foot if y<=130 else ('toe',s)
        def edge(y,z0,z1):
            x,w,*_=section(y)
            side=[(-.848,0),(.848,0),(.952,.064),(1,.254),(.992,.826),
                  (.965,.973),(.897,1),(-.897,1),(-.965,.973),(-.992,.826),
                  (-1,.254),(-.952,.064)]
            return frame(y),[((x+w*a)*.001,y*.001,(z0+(z1-z0)*b)*.001)for a,b in side]
        # Recesses between moulded lugs catch the light from underneath.
        lugs={a+b:h for a in (-51,-34,-17,2,23,44,64,81,98,115,135,152,169,184)
              for b,h in ((-1,0),(0,3),(3,3),(4,0))}
        rows=[]
        for y in sorted(set(lugs)|set(dims[0]),reverse=True):
            h=section(y)[2]
            rows.append(edge(y,h+lugs.get(y,0),h+8))
        self.loft(rows,'秋衣 · 底')
        self.loft([edge(y,h+7.4,z)for y,x,w,h,z,t in sections[::-1]],person._light)

        # Bind every strip, eyelet and lace to the upper's own surface.
        def upper(d,y,j,lift=0.):
            x,w,h,z,top=section(y)
            a=j*pi/16
            c=cos(a);b=sin(a)
            dx=.964*w*max(c,0.)**.812+lift*c
            dz=(top-z+1.3)*b**1.62-1.3+lift*b
            return V((.001*(x+d*dx),.001*y,.001*(z+dz)))
        rows=[]
        for y in dims[0,::-1]:
            row=[upper(1,y,j)for j in range(9)]
            row.extend(upper(-1,y,j)for j in range(7,-1,-1))
            rows.append((frame(y),row))
        self.loft(rows,[self.trim if y< -59 else person._lining if y>=173
                        else person._light for y in dims[0,-2::-1]])
        for d in (-1,1):
            def panel(points,col,depth,steps=4):
                strips=[]
                for y,a,b in points:
                    bands=[upper(d,y,a+(b-a)*i/steps,depth)for i in range(steps+1)]
                    bands.extend(upper(d,y,a+(b-a)*i/steps,-2.1)for i in range(steps,-1,-1))
                    strips.append((frame(y),bands[::d]))
                self.loft(strips[::-1],col)
            panel([(-69,.2,6.),(-60,.2,6.22),(-44,.2,5.),(-32,.2,3.7),(-21,.2,1.9),
                   (-13,.2,.63)],self.trim,1.9)
            panel([(-37,4.3,5.1),(-21,3.4,4.94),(1,1.7,4.02),(19,1.2,3.45),
                   (34,1.2,3.08),(47,1.3,3.22),(60,1.5,3.91),(74,2.,4.3),
                   (88,3.,4.38),(102,3.94,4.2)],self.trim,1.7)
            panel([(19,3.7,5.),(34,3.,5.64),(47,3.,5.66),(60,3.2,5.6),
                   (74,3.4,5.5),(88,3.4,5.5),(102,3.2,5.5),(109,4.2,5.)],
                   person._lining,2.3)
            self.tube(foot,[upper(d,y,j,1.92) for y,j in
                      ((-20,3.8),(1,2.27),(19,1.74),(34,1.7),(47,1.82),
                       (60,2.06),(74,2.6),(88,3.54))],.00084,person._lining,5,ref=_Z)
            self.tube(foot,[upper(d,y,.82,.54)for y in dims[0,5:-1]],
                      .00124,transmission.EDGE,6,ref=_Z)
            for j,y in enumerate((42,55,68,81,94)):
                p=upper(d,y,4.83,2.1)
                orient=_axis(V((d*.59,.436,.691)))
                self.bead(foot,p,.005,.005,.0022,transmission.DIN,9,4,orient)
                if j<4:
                    path=[p]
                    for a in range(6,11):
                        k=1 if a<=8 else -1
                        path.append(upper(d*k,y+13*(a-5)/6,min(a,16-a),3.5+d*1.09))
                    path.append(upper(-d,y+13,4.83,2.3))
                    self.tube(foot,path,.00266,person._light,6,.00179,_Y)
        # Tongue, padded ankle, woven heel pull and striped sock.
        self.tube(foot,[(0,.016,.104),(0,.03,.122),(0,.04,.118),
                       (0,.058,.101),(0,.087,.078)],
                  [.024,.026,.026,.027,.026],person._light,10,.006)
        self.tube(foot,[(0,-.077,.056),(0,-.079,.081),(0,-.074,.094),
                       (0,-.058,.103),(0,-.053,.095)],.009,transmission.EDGE,8,.0026)
        self.tube(foot,[(d*x,y,z)for d,x,y,z in [(-1,.026,-.012,.077),(-1,.034,-.03,.084),
                  (-1,.031,-.05,.084),(-1,.021,-.069,.089),(1,0,-.075,.09),
                  (1,.021,-.069,.089),(1,.031,-.05,.084),(1,.034,-.03,.084),(1,.026,-.012,.077)]],
                  .0064,self.trim,8,.0054,_Z)
        self.shape(('shin',s),[(0,0,q,.037,.039)for q in (-.026,.027,.037,.042,.1)],
                   [person._light,person._light,self.trim,person._light],16)

    def loop(self,k,points,r,m,n,ref):
        # Continuous welt or spectacle rim, no overlapping end caps.
        count=len(points)
        v=[]
        for j,p in enumerate(points):
            axis=_axis(V(points[(j+1)%count])-V(points[j-1]),ref)
            v.extend(V(p)+axis@V((r*x,r*y,0))for x,y in circle(n))
        self.note(k,len(verts),len(v))
        mesh(v,[tuple(i%len(v)for i in f)for j in range(count)for f in bridge(n,True,j*n)],m,True)

    def carry(self):
        super().carry()
        if self.i:return
        # A fabric placket behind the pocket's zipper and a metal slider.
        k='pack'
        self.shape(k,[(0,-.321,.182,.104,.009),(0,-.32,.186,.116,.013),
                      (0,-.32,.198,.116,.013),(0,-.32,.201,.104,.009)],
                   self.pack,18,.419)
        self.bar(k,(.088,-.334,.192),.019,.011,.008,person._zip)
        self.tube(k,[(-.109,-.329,.201),(0,-.33,.202),(.109,-.329,.201)],
                  .00182,self.trim,5,ref=_Z)

        # Plain leather lash tab, stitching and carrying handle.
        path=[]
        for x,z in [(-.037,-.005),(-.005,-.037),(.005,-.037),(.037,-.005),
                    (.037,.005),(.005,.037),(-.005,.037),(-.037,.005)]:
            path.append(V((x,-.293+.095*z,.335+z)))
        self.loft([(k,[p+_Y*d for p in path])for d in (.011,0.)],'秋衣 · 底')
        self.loop(k,[p.lerp(V((0,-.293,.335)),.108)for p in path],.00087,self.pack,5,_Y)
        for s in (-1,1):
            self.bar(k,(s*.0096,-.293,.335),.0058,.0024,.024,person._dark,_rx(-.095))
        self.tube(k,[(-.055,-.182,.446),(-.05,-.179,.471),(-.032,-.172,.489),
                   (0,-.17,.491),(.032,-.172,.489),(.05,-.179,.471),(.055,-.182,.446)],
                  .013,self.pack,8,.0047,_Y)
        self.tube(k,[(-.115,-.31,.142),(-.097,-.331,.108),(-.056,-.333,.102),
                     (0,-.333,.102),(.056,-.333,.102),(.097,-.331,.108),(.115,-.31,.142)],
                  .0028,self.trim,6,ref=_Y)
        self.shape(k,[(.173,-.229,z,.021,.021)for z in (.314,.318,.324)],
                   [person._dark,person._ash],16)

    def sleeve(self,s):
        super().sleeve(s)
        if self.i:return
        k='forearm',s
        self.shape(k,[(0,0,-.004,.04,.043),(0,0,0,.043,.046),
                      (0,0,.009,.043,.046),(0,0,.012,.043,.046),
                      (0,0,.025,.044,.048),(0,0,.029,.042,.046)],
                   [self.coat,self.coat,self.trim,self.coat,self.coat],18)
        self.tube(('arm',s),[(s*.054,-.021,-.245),(s*.06,-.024,-.215),
                          (s*.063,-.022,-.151),(s*.065,-.019,-.096),
                          (s*.067,-.016,-.062),(s*.066,-.013,-.018),
                          (s*.055,-.012,.018),(s*.04,-.011,.039)],
                  .00189,self.coat,6,ref=_Y)

    def tube(self,k,path,w,m,n=6,d=None,ref=_X):
        if not self.i and k=='chest' and m==self.coat and len(path)==3:
            # Sew the chest embroidery flush with the forward-leaning shell.
            path=[(x,y-.00387,z)for x,y,z in path]
        super().tube(k,path,w,m,n,d,ref)

    def grasp(self,s):
        # The ball of the thumb meets the rubber on the inboard side.
        k=('hand',s)
        self.bead(('forearm',s),(0,0,.002),.027,.029,.026,self.skin,9,5)
        self.tube(k,[(0,-.07,.036),(0,-.046,.033),(0,-.019,.031),(0,.006,.03)],
                  [.027,.036,.043,.039],self.skin,10,[.026,.024,.018,.014])
        for j in range(4):
            x=s*(.03-.0197*j)
            self.tube(k,[(x,-.007,.032),(x,.01,.029),(x,.025,.015),
                         (x,.027,-.008),(x,.016,-.023),(x,.004,-.025)],
                      [.011,.011,.011,.009,.008,.007],self.skin,6)
        self.tube(k,[(-s*.017,-.046,.026),(-s*.037,-.031,.013),
                     (-s*.046,-.02,-.008),(-s*.048,-.002,-.029)],
                  [.016,.017,.013,.009],self.skin,7)

    def helmet(self):
        k='head'
        self.shape(k,[(0,-.005,.145,.085,.112),(0,-.005,.154,.102,.128),
                      (0,-.005,.163,.106,.133),(0,-.008,.18,.106,.133),
                      (0,-.01,.217,.096,.12),(0,-.01,.248,.073,.094),
                      (0,-.009,.267,.04,.057),(0,-.008,.272,.012,.017)],
                   ['胎壁','玄']+['珠光白' if self.narrow else '铅银']*5,24)
        for s in (-1,1):
            # Narrow recessed vent strips and the chin harness.
            for x,y,z,ln,w in ((.088,-.009,.218,.049,.008),(.054,-.012,.252,.061,.007)):
                self.bead(k,(s*x,y,z),w,ln,.006,'铅灰',9,4,_ry(.63*s))
            self.tube(k,[(.082*s,.039,.163),(.078*s,.027,.094),(.073*s,.016,.047),
                         (.043*s,.033,.013),(0,.044,.003)],.005,'胎壁',5,ref=_Y)
            self.tube(k,[(.081*s,-.065,.163),(.085*s,-.044,.098),(.073*s,.016,.047)],
                      .0046,'胎壁',5)
        self.bar(k,(0,-.14,.173),.052,.006,.013,'尾灯')
        if not self.i:
            unit='人像 · 眼镜'
            for s in (-1,1):
                path=[]
                for a,b in circle(30):
                    x=.034+.028*person._pow(a,.72)
                    path.append((s*x,.105-.249*(x-.033),.117+.0198*person._pow(b,.69)))
                self.loop(k,path,.00226,unit,7,_Y)
                self.tube(k,[(s*.061,.098,.124),(s*.069,.091,.125),
                             (s*.079,.021,.124),(s*.078,-.011,.119)],.0027,unit)
                self.bar(k,(s*.069,.085,.125),.0046,.009,.0037,transmission.SILVER)
                for j in range(4):
                    self.bead(k,(s*.052,-.115+.008*j,.194+.009*j),
                              .008,.005,.004,'胎壁',8,4,_rx(-.66))
                self.tube(k,[(s*.012,-.142,.169),(s*.043,-.129,.172),
                             (s*.078,-.095,.173),(s*.098,-.053,.175),
                             (s*.107,-.011,.179),(s*.102,.034,.179)],
                             .0025,transmission.EDGE,6)
                self.bar(k,(s*.075,.014,.05),.009,.018,.014,'胎壁')
                self.bead(k,(s*.08,.014,.05),.002,.004,.004,transmission.BOLT,8,4)
            self.tube(k,[(-.006,.112,.121),(0,.114,.124),(.006,.112,.121)],.0022,unit,ref=_Z)

    def pose_at(self,t):
        # Seat and grip positions are fixed in the bicycle. Only the
        # shoulders, pelvis, bag, hair and head follow the changing load.
        k=self.i
        h=self.scale
        by,bz,r,hy,hz,gy,gz=fits[k]
        u=tau*t
        transfer=sin(u-.21)
        load=sin(2*u-.45)
        hip=V((.004*transfer,hy+.002*load,hz+.0016*load))
        belt=_rz(.029*transfer)@_ry(-.019*transfer)
        spine=_rz(-.026*transfer)@_rx(-(.404 if k==0 else .337)-.014*load)@_ry(.024*transfer)
        neck=_rz((-.042 if k else .053)-.012*transfer)@_rx(-.11-.011*load)@_ry(.017*transfer)
        pose={'hip':_frame(hip,belt),'chest':_frame(hip,spine),
              'head':_frame(hip+spine@V((0,.019*h,.567*h)),neck)}
        for name,bone,pivot,a in [('fall','head',(0,-.115,.156),.054),('pack','chest',(0,-.15,.429),.015)]:
            turn=_ry(a*sin(u-.38))@_rx(.61*a*cos(2*u))
            p=V(pivot)*h
            pose[name]=pose[bone]@_frame(p-turn@p,turn)
        for s in (-1,1):
            # Cranks differ by exactly half a turn. Rotation is about
            # the pedal spindle, with the forefoot on the upper platform.
            a=pi/2-u+(pi if s<0 else 0)
            foot_r=_rx(ankle_pitch(a))
            centre=V((s*PEDAL,by+r*cos(a),bz+r*sin(a)))
            foot=centre+foot_r@V((0,-person._BALL*h,.013))
            pivot=pose['hip']@V((s*person._HIP*h,0,0))
            ankle=foot+foot_r@(_Z*(person._ANKLE*h))
            thigh=person._THIGH*h;shin=person._SHIN*h
            check((pivot-ankle).length<thigh+shin)
            knee=_ik(pivot,ankle,V((s*.138,1,.05)),thigh,shin)
            up=_axis(pivot-knee,belt@_X);low=_axis(knee-ankle)
            pose['thigh',s]=_frame(pivot,up)
            pose['knee',s]=_frame(knee,_half(up,low))
            pose['shin',s]=_frame(ankle,low)
            pose['foot',s]=pose['toe',s]=_frame(foot,foot_r)
            shoulder=pose['chest']@V((s*.189*self.width*h,-.005*h,person._SHOULDER*h))
            grip=V((s*GRIP,gy,gz))
            wrist=grip+V((0,-.07*h,.036*h))
            check((shoulder-wrist).length<(person._UPPER+person._LOWER)*h)
            elbow=_ik(shoulder,wrist,V((s*.59,-1,-.427)),person._UPPER*h,person._LOWER*h)
            up=_axis(shoulder-elbow);low=_axis(elbow-wrist)
            pose['arm',s]=_frame(shoulder,up)
            pose['elbow',s]=_frame(elbow,_half(up,low))
            pose['forearm',s]=_frame(wrist,low)
            pose['hand',s]=_frame(grip)
        return pose

    def at(self,t):
        pose=self.pose_at(t%1)
        coords=np.empty_like(self.raw,dtype=np.float32)
        for key,idx,v in self.groups:
            if key[0]=='denim':
                coords[idx]=self.roll(pose,key[1],v)
                continue
            m=np.asarray(pose[key])
            q=(v*self.scale)@m[:3,:3].T+m[:3,3]
            if key in ('hip',('thigh',1),('thigh',-1)):
                # Soft compression of the trousers close to the saddle.
                _,_,_,y,z,*_=fits[self.i]
                w=np.clip((.16-abs(q[:,1]-y))/.075,0,1)*np.clip((.141-abs(q[:,0]))/.049,0,1)
                q[:,2]+=w*np.maximum(0.,z-.083*self.scale-q[:,2])
            if self.i and isinstance(key,tuple) and key[0] in ('shin','knee','thigh'):
                # On the upstroke compress the cloth behind a bent knee.
                part,s=key
                knee=np.asarray(pose['knee',s])
                p=(q-knee[:3,3])@knee[:3,:3]/self.scale
                w=ease(-p[:,1],.014,.066)
                if part=='knee':
                    p[:,2]*=1-.63*w
                elif part=='shin':
                    p[:,2]=np.minimum(p[:,2],-.075+.039*w)
                else:
                    p[:,2]=np.maximum(p[:,2],.063-.034*w)
                q=self.scale*p@knee[:3,:3].T+knee[:3,3]
            if self.narrow and key in (('shin',1),('shin',-1)):
                # Draw in the loose cuffs at the crank.
                side=key[1]
                mask=np.clip((.545-q[:,2])/.104,0.,1.)
                q[:,0]+=side*mask*np.maximum(.103-side*q[:,0],0.)*.8
            coords[idx]=q
        return coords

def rider(k):
    suit=Cyclist(k)
    # Blend the steering correction down the sleeves. Hands follow the
    # grips rigidly, with no correction at the shoulder. Both jackets of
    # the smaller size share the weights but have different hook targets.
    weights={}
    for key,idx,v in suit.groups:
        if not isinstance(key,tuple):continue
        if key[0]=='hand':w=np.ones(len(v))
        elif key[0]=='forearm':w=1-.721*ease(v[:,2],.007,.245)
        elif key[0]=='elbow':w=np.full(len(v),.279)
        elif key[0]=='arm':w=.279*ease(-v[:,2],.032,.29)
        else:continue
        for j,f in zip(idx,np.round(w,4)):
            if f>0:weights.setdefault(float(f),[]).append(int(j))
    n=28
    verts[:]=suit.at(-1/n)
    me=flush('骑行者 · '+('连帽衫' if not k else '短外套'),True)
    period,phase=designs[k][-2:]
    person._bake(me,suit,period,phase,n=n)
    keys=me.shape_keys
    keys.name='踩踏 · '+me.name
    for i,key in enumerate(keys.key_blocks[1:-1]):
        key.name='右踏板上止点' if i==0 else '左踏板上止点' if 2*i==n else '转过 %03d°'%round(360*i/n)
    keys.animation_data.action.name='曲柄一周 · '+me.name
    rideclock.animate(keys)
    me['匀速段每圈帧数']=period
    me['起始相位']=phase
    return me,weights

# Wheels and transmission are independently editable around their own axes.
def wheel(k):
    r=designs[k][0]
    transmission.paint()
    transmission.rim(r,k==0)
    toroid(0,0,0,r-.021,.021,'轮胎','x',96,8)
    toroid(0,0,0,r-.044,.012,'轮圈','x',64,6)
    for s in (-1,1):
        toroid(.017*s,0,0,r-.034,.0023,'象牙','x',56,4)
        rod((.028*s,0,0),(.032*s,0,0),.026,'深铝',14)
        rod((.058*s,0,0),(.067*s,0,0),.012,'铅灰',6)
    rod((-.06,0,0),(.06,0,0),.009,'轮圈',8)
    rod((-.03,0,0),(.03,0,0),.017,'铅灰',12)
    for j in range(28):
        a=tau*j/28
        rod((.03*(-1)**j,*circ(0,0,.022,a+.47*(-1)**(j//2))),
            (0,*circ(0,0,r-.053,a)),.0017,'铅灰',4,caps=False)
    # The two spoke reflectors and the valve turn with the tyre.
    for s in (-1,1):
        box(0,(r-.101)*s,0,.014,.029,.077,'转向')
        box(0,(r-.105)*s,0,.015,.004,.06,'黄砂')
    rod((0,0,r-.074),(0,0,r-.055),.004,'胎壁',6)
    return flush('单车 · '+('通勤' if k==0 else '城市')+'轮组',True)

def fender(y,r,a,b,m):
    pts=[]
    for j in range(33):
        t=mix(a,b,j/32)
        # Taper at the skirt, leaving space for the moving crank arms.
        span=1-.226*float(ease(t,2.37,2.95))
        pts.extend([(span*x,*circ(y,r,r+h,t)) for x,h in
                   [(-.032,.013),(-.029,.023),(0,.029),(.029,.023),(.032,.013)]])
    mesh(pts,[(i+5,i+6,i+1,i) for j in range(32) for i in range(5*j,5*j+4)],m,True)

def frame(k,paint,n):
    r,L,front,_,_=designs[k]
    by,bz,_,hy,hz=fits[k][:5]
    z=hz-.083*person.height(k)/person._H
    w=L/2
    P=V((0,by,bz));H=V((0,hy,z-.038));U=P.lerp(H,.749)
    Q=(0,w-(.73-r)*tan(rake(k)),.73);T=(0,.329,.86)
    rod(P,U,.026,paint,10,.019)
    rod(Q,T,.024,paint,10)
    rod(P,Q,.026,paint,10,.031)
    if k:
        bar(P.lerp(H,.156),(0,.339,.807),.041,.053,paint)
        for s in (-1,1):
            bar((s*.022,.078,.488),(s*.022,.21,.641),.006,.024,'珠光白')
    else:
        rod(U,T,.018,paint)
        rod((0,.224,.839),T,.0185,'灰白')
    rod(U,H,.014,'轮圈',10)
    rod(U,U.lerp(H,.118),.023,'铁艺',10)
    rod((-.041,by,bz),(.041,by,bz),.028,'铁艺',12)
    for s in (-1,1):
        hub=(s*.058,-w,r)
        reach=V(hub).lerp(U,.69)
        reach.x=s*.049
        cyclespot.trimline([hub,reach,U],.012,paint)
        cyclespot.trimline([hub,(s*.044,-.194,r-.013),(s*.012,by,bz)],.013,paint)
        rod(hub,(s*.026,*circ(-w,r,r+.021,2.65)),.004,'铅灰',5)
        if not k:
            rod(hub,(.079*s,-w-.118,.749),.009,'铁艺')
            rod((.08*s,-w-.208,.749),(.08*s,-w+.266,.749),.011,'铁艺')
            rod((.08*s,-w+.261,.749),U,.009,'铁艺')
    if not k:
        for j in range(6):box(0,-w-.176+j*.083,.748,.156,.01,.016,'铁艺')
    else:
        # Horseshoe lock and its bridge over the rear mudguard.
        box(0,-w+.016,.681,.133,.113,.017,'胎壁')
        for s in (-1,1):
            box(.049*s,-w+.018,.624,.041,.132,.104,'胎壁')
            box(.071*s,-w+.011,.622,.011,.082,.056,'轮圈')
    # Channel-section mudguards and tail reflector.
    fender(-w,r,.15,pi*1.035,paint if k else '深铝')
    box(0,-w-.271,r+.26,.082,.037,.041,'车玻边')
    box(0,-w-.293,r+.26,.073,.012,.032,'红光灯')
    # A rounded saddle, narrow at the front, with two rails underneath.
    for s in (-1,1):
        rod((.031*s,hy-.077,z-.04),(.023*s,hy+.068,z-.039),.006,'轮圈',6)
    blob(0,hy-.019,z-.03,.086,.105,.033,'坐垫',16,8)
    blob(0,hy+.066,z-.031,.036,.091,.028,'胎壁',14,6)
    # Chain runs against two pitch circles. The hub sprocket and the
    # five-arm crank spider each turn at their own angular velocity.
    for s in ((-1,1) if k else ()):
        rod((.055,by,bz+s*front*.0127/tau),(.049,-w,r+s*n*.0127/tau),.0045,'黑钢',6)
    return flush('单车 · 车架 · '+paint,True)

def fork(k,paint):
    r,L=designs[k][:2]
    gy,gz=fits[k][-2:]
    w=.5*L
    Q=(0,w-(.73-r)*tan(rake(k)),.73);T=(0,.329,.86)
    fender(w,r,.448,pi*1.129,paint if k else '深铝')
    for s in (-1,1):
        cyclespot.trimline([(.058*s,w,r),(.062*s,w-.042,r+.151),(.062*s,.416,r+.282),
                            (.057*s,.386,r+.355),(.033*s,Q[1],.722)],.014,paint)
        rod((.041*s,Q[1],.722),Q,.016,'深铝')
        eye=(.062*s,*circ(w,r,r+.025,.573))
        rod((.058*s,w,r),eye,.004,'铅灰',5)
        rod(eye,(.025*s,eye[1],eye[2]),.004,'铅灰',5)
    # Handlebar, grips, brake levers, cables, carrier straps and lamp.
    G=(0,gy+.054,gz-.043)
    stem=(0,w-(gz-.045-r)*tan(rake(k)),gz-.045)
    rod(T,stem,.016,'轮圈',10)
    rod(stem,G,.015,'铅灰',8)
    cyclespot.trimline([(-.19,gy,gz),(-.093,gy+.054,gz-.044),
                        G,(.093,gy+.054,gz-.044),(.19,gy,gz)],.013,'铅灰')
    for s in (-1,1):
        rod((s*.175,gy,gz),(s*.309,gy,gz),.018,'胎壁',10)
        rod((s*.299,gy,gz),(s*.313,gy,gz),.02,'轮圈',10)
        rod((s*.186,gy,gz),(s*.199,gy,gz),.023,'铅灰',8)
        cyclespot.trimline([(s*.18,gy,gz),(s*.166,gy+.037,gz-.019),
                            (s*.213,gy+.048,gz-.036),(s*.278,gy+.041,gz-.033)],.007,'铁艺',7)
        cyclespot.trimline([(s*.166,gy+.037,gz-.014),(s*.083,gy+.096,gz-.066),
                            (-s*.058,gy+.066,gz-.12),(-s*.064,.376,.791),(-s*.018,.353,.736)],
                           .003,'车玻边',5)
    if k:
        cyclespot.basket(.626,.716,'深铝',.282,.356,.235)
        for s in (-1,1):
            rod((s*.069,w,r),(s*.098,.633,.716),.006,'铅灰',5)
            rod((s*.131,.5,.733),(0,.344,.808),.007,'铅灰',5)
        box(0,.767,.838,.081,.012,.029,paint)
    y=.772 if k else .438
    if not k:rod((0,.343,.812),(0,.43,.83),.012,'黑漆')
    rod((0,y-.011,.826),(0,y+.039,.826),.026,'铁艺',12)
    # Machined bezel, diffuser and the centre of the lamp. Separate the
    # headlight's own radiance from that of the overhead street lighting.
    if '骑行 · 灯芯' not in mats:
        from materials import mat
        mat('骑行 · 灯芯','fff7d9',.153,.117,1.,coat=.196)
    rod((0,y+.034,.826),(0,y+.047,.826),.027,'拉丝钢',24,.026)
    rod((0,y+.046,.826),(0,y+.048,.826),.024,'铁艺',24)
    rod((0,y+.047,.826),(0,y+.049,.826),.022,'冷灯',24,.019)
    rod((0,y+.048,.826),(0,y+.052,.826),.015,'骑行 · 灯芯',24,.012)
    for j in range(6):
        a=j*tau/6
        x,z=.017*cos(a),.826+.017*sin(a)
        rod((x,y+.048,z),(x,y+.05,z),.0013,'骑行 · 灯芯',7)
    return flush('单车 · 前叉与车把 · '+paint,True)

def pinion(n):
    r=n*.0127/tau
    rod((.042,0,0),(.052,0,0),r-.003,'深铝',n)
    for j in range(n):
        a=tau*j/n
        rod((.049,*circ(0,0,r-.006,a)),(.049,*circ(0,0,r+.001,a)),.004,'铅灰',5)
    rod((.034,0,0),(.054,0,0),.018,'轮圈',12)
    return flush('单车 · 飞轮 %d'%n,True)

def crank(k):
    _,_,gear,_,_=designs[k]
    length=fits[k][2]
    r=gear*.0127/tau
    if k:
        toroid(.054,0,0,r,.007,'轮圈','x',36,6)
        toroid(.065,0,0,r+.001,.005,'深铝','x',36,5)
    else:transmission.crown(r,gear)
    for j in range(5):
        t=tau*j/5
        bar((.057,0,0),(.057,*circ(0,0,r,t)),.016,.017,'铅灰')
        rod((.064,*circ(0,0,r-.013,t)),(.069,*circ(0,0,r-.013,t)),.004,'轮圈',6)
    rod((-.085,0,0),(.085,0,0),.018,'轮圈',10)
    for s in (-1,1):
        rod((s*.075,0,0),(s*.087,s*length,0),.012,'深铝',8,.0085)
        rod((s*.084,s*length,0),(s*PEDAL,s*length,0),.008,'轮圈',8)
    return flush('单车 · 牙盘与曲柄 %d'%gear,True)

def pedal():
    box(0,0,.002,.104,.072,.022,'胎壁')
    for s in (-1,1):
        box(0,s*.033,0,.096,.009,.026,'玄')
        box(0,s*.038,0,.068,.004,.012,'转向')
    return flush('单车 · 脚踏',True)

assets={}

def channel(ob,path,axis,points):
    fcurve(ob,path,axis,points)
    if len(ob.animation_data.action.fcurves)==1:
        ob.animation_data.action.name='骑行 · '+ob.name

def assembly(j,moving=True):
    transmission.paint()
    k,n,direction,_,cloth,paint=trips[j]
    r,L,_,period,phase=designs[k]
    by,bz,length,*_=fits[k]
    if k not in assets:assets[k]=rider(k),wheel(k),crank(k)
    if 'platform' not in assets:assets['platform']=pedal()
    (model,weights),rim,spider=assets[k]
    roots='摇篮路 · 骑行 %02d · '%(j+1)+('西行' if direction<0 else '东行')
    root=empty(roots,(0,-L/2,r))
    root['说明']='原创校园配景。运动原点位于后轴。前后轮、曲柄和脚踏可分别编辑。'
    root['设计速度 (m/s)']=round(speed(j),4)
    root['普通踏频 (rpm)']=round(60*FPS/period,3)
    root['近景车速 (m/s)']=round(speed(j)*RIDE,4)
    root['近景踏频 (rpm)']=round(60*FPS*RIDE/period,3)
    root['加速段']='日间近景的控速曲线在动作剪辑的 NLA 时间中，车轴和转角以同一曲线计算。'
    root['齿比']='%d / %d'%(designs[k][2],n)
    root.empty_display_size=.17
    def part(me,loc,parent=root):
        ob=put(me,loc);ob.parent=parent
        return ob
    chassis=part(frame(k,paint,n),(0,L/2,-r))
    if not k:
        chain=transmission.chain(L/2,r,by,bz,designs[k][2],n,period,phase)
        rideclock.animate(chain.shape_keys)
        part(chain,(0,0,0),chassis)
    turn=empty('前叉轴 · '+paint,(0,L,0))
    turn.parent=root
    turn['转向']='绕头管轴旋转。车把、前叉、前灯和双手随动。'
    turn.empty_display_size=.071
    turn.rotation_mode='AXIS_ANGLE'
    turn.rotation_axis_angle=(0,0,-sin(rake(k)),cos(rake(k)))
    yoke=part(fork(k,paint),(0,-L/2,-r),turn)
    cyclist=person.recolor(part(model,(0,0,0),chassis),cloth)
    cyclist.name=model.name+' · %02d'%(j+1)
    cyclist['动作']='形态键控制踩踏与身体重心。修改器将手和衣袖连到前叉轴。'
    group=cyclist.vertex_groups.get('转把 · 双手与衣袖')
    if group is None:
        group=cyclist.vertex_groups.new(name='转把 · 双手与衣袖')
        for w,idx in weights.items():group.add(idx,w,'REPLACE')
    hook=cyclist.modifiers.new('握把随前叉转动','HOOK')
    hook.object=turn
    hook.vertex_group=group.name
    hook.matrix_inverse=Matrix.Translation((0,-L/2,-r))
    hook.falloff_type='NONE'
    # Three headlights share one spot lamp datablock on the street lighting schedule.
    y=.772 if k else .438
    light=lighting.practical('单车 · 近光灯',(0,y+.064,.826),83.,(1.,.887,.757),.026,
                             aim=(0,y+2.903,0),spread=32,range_m=9.65)
    light.parent=yoke
    rear=part(rim,(0,0,0))
    front=part(rim,(0,0,0),turn)
    rear.name='单车 · 后轮组 · '+paint
    front.name='单车 · 前轮组 · '+paint
    if n not in assets:assets[n]=pinion(n)
    part(assets[n],(0,0,0),rear)
    if moving:
        f,P=motion(j)
        for d,key,values,tol in [
                (root,'location',P[:3],.00022),(root,'rotation_euler',P[3:6],.00017)]:
            for axis,q in enumerate(values):channel(d,key,axis,thin(f,q,tol))
        channel(turn,'rotation_axis_angle',0,thin(f,P[6],.00019))
        for ob,axis,q,tol in [(rear,0,P[7],.00042),(front,0,P[8],.00042)]:
            channel(ob,'rotation_euler',axis,thin(f,q,tol))
    else:
        # Local preview with the frame held on a stand.
        rear.rotation_euler.x=front.rotation_euler.x=0.
    drive=part(spider,(0,by,bz),chassis)
    first=1-period*phase
    knots=[(t,pi/2-tau*(t-first)/period) for t in (-FPS,TAIL*FPS+16)]
    channel(drive,'rotation_euler',0,knots)
    rideclock.animate(drive)
    for s in (-1,1):
        side=('右' if s>0 else '左')+' · '+paint
        centre=empty('脚踏轴 · '+side,(s*PEDAL,s*length,0))
        centre.empty_display_size=.046
        centre.parent=drive
        channel(centre,'rotation_euler',0,[(t,-v) for t,v in knots])
        rideclock.animate(centre)
        platform=part(assets['platform'],(0,0,0),centre)
        platform.name='单车 · 脚踏 · '+side
        channel(platform,'rotation_euler',0,[(first+period*q,ankle_pitch(pi/2-tau*q+(pi if s<0 else 0)))
                                           for q in np.linspace(0,1,49)])
        platform.animation_data.action.fcurves[0].modifiers.new('CYCLES')
        rideclock.animate(platform)
    return root

def build():
    person.init()
    if '共享黄' not in mats:cyclespot.palette_bike()
    collection('12 · 师生/摇篮路 · 骑行')
    for j in range(len(trips)):assembly(j)
    log('摇篮路 · 骑行',len(trips),'组，速度 (m/s)',[round(speed(j),3) for j in range(len(trips))])
