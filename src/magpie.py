"""A morning on the lawn. Body, vanes and feather patches are original meshes.
Absolute key blocks let a shot be retimed without a simulation or a driver.
Anatomy and movement are approximations. The sighting is a dramatisation.
"""
from core import *
import core as C
from materials import mat
from dawnpath import X,Y,Z,SPRING,flight,u as ease
from itinerary import takes
from campus_cast import cast_window
Rz=lambda r:Matrix.Rotation(r,3,'Z')
Ry=lambda r:Matrix.Rotation(r,3,'Y')
Rx=lambda r:Matrix.Rotation(r,3,'X')
def bell(t,c,r):return exp(-((t-c)/r)**2)
def palette():
    for name,col,r,m in [
            ('墨翎','191b20',.653,.031),('燕青','222433',.371,.222),
            ('颈羽','172128',.531,.159),('绒','dfdfd7',.631,.014),
            ('雪','ebeae2',.566,.011),('银翼','b1b9c4',.643,.103),
            ('翼黑','141725',.36,.317),('靛羽','20365b',.283,.466),
            ('翠羽','174555',.259,.446),('羽轴','253334',.464,.092),
            ('羽缘','31434a',.411,.17),('喙','1e2325',.321,.129),
            ('瞳','050303',.145,.011),('眼','44352c',.16,.044),
            ('脚','262426',.463,.027),('趾','4a4441',.404,.03),
            ('栗','985939',.552,.031),('眉','e2d7c1',.642,.014),('麻','614031',.484,.124),
            ('背','563826',.572,.063),('茸','b8a385',.578,.037),('苇','957550',.647,.016)]:
        b=mat('晨鸟 · '+name,col,r,m,coat=.312 if name in ('瞳','眼','喙') else 0.).node_tree.nodes['Principled BSDF']
        if name in ('靛羽','翠羽','燕青','颈羽','翼黑'):
            b.inputs['Coat Weight'].default_value=.072
            b.inputs['Coat Tint'].default_value=rgb('93dbef')
            b.inputs['Coat Roughness'].default_value=.237
            if 'Thin Film Thickness' in b.inputs:
                b.inputs['Thin Film Thickness'].default_value=458. if name=='翠羽' else 387.
                b.inputs['Thin Film IOR'].default_value=1.524

def m(x):return '晨鸟 · '+x

def skin(rows,col,n=20):
    # Longitudinal profiles around the breast, nape and bill.
    v=[];f=[];mid=[]
    for i,(y,z,w,h) in enumerate(rows):
        v.extend((w*a,y,z+h*b)for a,b in circle(n))
        if not i:continue
        for j in range(n):
            k=(i-1)*n+j;r=(i-1)*n+(j+1)%n
            f.append((k,k+n,r+n,r))
            mid.append((i-1,j))
    f+=[tuple(range(n)),tuple(reversed(range(len(v)-n,len(v))))]
    mid.extend([(0,0),(len(rows)-2,0)])
    if isinstance(col,str):mesh(v,f,m(col),True);return
    k=len(C.verts);C.verts.extend(v)
    for pts,(i,j) in zip(f,mid):
        material=m(col(i,sin(tau*(j+.5)/n)))
        C.indices.setdefault(material,len(C.indices));C.slots.append(C.indices[material])
        C.smooth.append(len(C.faces));C.faces.append(tuple(k+a for a in pts))

def plume(a,b,w,up=(0,0,1),curve=.002):
    a=V(a);b=V(b)
    d=(b-a).normalized()
    side=V(up).cross(d).normalized()
    out=d.cross(side)
    v=[]
    for l,f in ((0,.321),(.23,.882),(.49,1.),(.762,.873),(.914,.583),(1.,.057)):
        p=a.lerp(b,l)+out*(sin(l*pi)*curve)
        v.extend([p+side*(w*f*j)+out*((1-j*j)*w*.137) for j in (-1.,-.33,.06,.57,1.)])
    return np.asarray(v,dtype=np.float32)
def vane(v,col):
    pts=[];ids=[];mid=[]
    for i in range(5):
        for j in range(4):
            k=i*5+j
            pts.append((k,k+5,k+6,k+1))
            mid.append(i)
    base=len(C.verts)
    C.verts.extend(v)
    for pts1,i in zip(pts,mid):
        material=m(col if isinstance(col,str) else col[i])
        C.indices.setdefault(material,len(C.indices));C.slots.append(C.indices[material])
        C.smooth.append(len(C.faces));C.faces.append(tuple(base+j for j in pts1))
def keel(a,b,w,p):
    # Paired half mandibles, nostril and a small catch light per eye.
    skin([(a,.002,.009,.009),(a+.015,.001,.011,.008),(b-.008,-.004,.004,.004),(b,-.007,.0009,.001)],'喙',14)
    skin([(a,-.008,.009,.007),(a+.014,-.008,.01,.005),(b-.008,-.008,.004,.002),(b-.002,-.008,.001,.001)],'脚',14)
    for s in [-1,1]:
        blob(s*.0101,a+.012,.002,.0009,.00265,.00129,m('瞳'),9,4)
        blob(s*w,p,.008,.0049,.00774,.0074,m('颈羽'),16,9)
        blob(s*(w+.0018),p,.008,.0045,.0063,.0065,m('眼'),16,9)
        blob(s*(w+.0043),p+.001,.008,.0026,.0049,.0051,m('瞳'),15,8)
        blob(s*(w+.0063),p+.00371,.0109,.00057,.00089,.0009,m('雪'),8,5)

def shoulder(s):
    """Primary fan on the wrist, and short secondaries out from the ulna.
    Supply two sets of matching control points for the folded and open poses.
    The wing root remains attached through roll, lift and the recovery stroke.
    """
    parts=[]
    def fan(c,o,w,outward,coat):
        a,b=c;p,q=o
        folded=plume(a,b,w[0],outward,.0019)
        opened=plume(p,q,w[1],(0,0,1),.0044)
        vane(folded,coat)
        parts.append(opened)
    normal=(s*.892,0,.454)
    for j in range(10):
        t=j/9
        a=(s*(.048-.003*t),.007-.032*t,-.003+.005*t)
        b=(s*(.018+.014*t),-.169+.069*t*t,.012-.016*t)
        p=(s*(.171-.018*t),.052-.043*t,.003+.003*t)
        q=(s*(.306+.009*sin(pi*t)-.082*t*t),.032-.172*t+.005*sin(t*5),-.006-.031*t)
        # White immediately behind the leading dark band, black wing tips.
        fan((a,b),(p,q),(.0098,.0148),normal,('燕青','雪','雪' if j>=3 else '靛羽','翼黑','翼黑' if j%2 else '燕青'))
    for j in range(12):
        t=j/11
        a=(s*(.03+.022*t),-.027+.045*t,.021+.003*t)
        b=(s*(.014+.026*t),-.109-.011*t,.037-.032*t)
        p=(s*(.032+.139*t),.008+.021*t,.006+t*.006)
        q=(s*(.044+.186*t),-.109-.037*t,-.021+.007*t)
        fan((a,b),(p,q),(.009,.0139),normal,('燕青','燕青','翠羽' if j<5 else '靛羽','靛羽','翼黑' if j%3==0 else '靛羽'))
    for j in range(18):
        t=j/17
        a=(s*(.027+.018*t),.036-.012*t,.029-.017*t)
        b=(s*(.022+.029*t),-.063-.009*t,.045-.051*t)
        p=(s*(.022+.151*t),.043+.017*t,.018+.004*t)
        q=(s*(.036+.163*t),-.078-.007*t,-.006+.004*t)
        col='绒' if j<10 else ('燕青' if j%2 else '靛羽')
        fan((a,b),(p,q),(.008,.011),normal,('绒','绒' if j<13 else '燕青',col,col,'翠羽' if j>=10 else '绒'))
    for j in range(19):
        t=j/18
        a=(s*(.013+.027*t),.052-.011*t,.034-.012*t)
        b=(s*(.023+.031*t),-.024+.018*t,.044-.057*t)
        p=(s*(.018+.148*t),.044+.036*t,.017+.012*t)
        q=(s*(.032+.16*t),-.031+.023*t,.011-.016*t)
        fan((a,b),(p,q),(.0085,.011),normal,'绒' if j<13 else '颈羽' if j%3 else '燕青')
    # The white scapulars overlap the blue coverts when the wing is folded.
    # Stagger the margins by a few millimetres between neighbouring vanes.
    for j in range(16):
        t=j/15
        a=(s*(.021+.024*t),.048-.024*t,.034-.012*t)
        b=(s*(.022+.032*t),-.037-.046*sin(pi*t)**.78+.004*sin(11.7*t),.046-.033*t-.003*sin(t*pi))
        p=(s*(.019+.058*t),.047+.005*t,.026+.002*t)
        q=(s*(.037+.062*t),-.018-.052*sin(pi*t),.019-.009*t)
        fan((a,b),(p,q),(.006,.007),normal,'雪' if j%4 else '绒')
    for j in range(12):
        t=j/11
        a=(s*(.027+.028*t),-.061+.025*t,.044-.038*t)
        b=(s*(.015+.018*t),-.149+.056*t**2+.004*sin(t*19),.026-.024*t)
        p=(s*(.092+.072*t),-.006-.002*t,.009+t*.004)
        q=(s*(.11+.114*t),-.123-.015*t,-.009-.001*t)
        fan((a,b),(p,q),(.006,.0088),normal,'靛羽' if j%3 else '翠羽')
    return np.vstack(parts)

def tail():
    skin([(-.334,-.045,.0055,.0012),(-.303,-.038,.017,.003),(-.249,-.029,.027,.006),(-.161,-.002,.033,.008),(-.077,.021,.02,.006)],'翼黑',18)
    for j in sorted(range(10),key=lambda j:-abs(j-4.5)):
        a=(j-4.5)/4.5
        end=(.033*a,-.344+.102*abs(a)**1.7,-.045-.006*abs(a))
        origin=(.017*a,-.064,.026-.012*abs(a))
        vane(plume(origin,end,.0136,(.32*a,0,1),curve=.0044),('墨翎','燕青','靛羽' if j%2 else '翠羽','翠羽','翼黑'))
        rod(origin,(end[0]*.941,end[1]+.017,end[2]+.006),.00088,m('羽轴'),5,.00039)

def legs(s):
    blob(.019*s,-.008,-.028,.014,.018,.023,m('银翼'),12,8)
def foot(s):
    blob(0,0,.006,.0047,.0084,.0041,m('脚'),10,5)
    for j,(dx,dy) in enumerate([(-.016,.021),(.002,.032),(.018,.027),(-.007,-.019)]):
        p=(0.,.002,.006)
        for i,(t,h) in enumerate(((.381,.003),(.756,.004),(1.,.0023),(1.131,.00088))):
            q=(s*dx*t,dy*t,h)
            rod(p,q,.0022 if i<2 else .0016,m('脚' if i<3 else '趾'),7,.00059 if i==3 else .0017);p=q

def transform(v,p,R=None):
    return (v@np.array(R,np.float32).T if R is not None else v)+np.asarray(p,np.float32)
class Bird:
    def __init__(self):
        self.parts={};self.opened={}
        self.start=0
        skin([(-.119,.019,.006,.011),(-.108,.013,.023,.021),(-.079,.003,.034,.036),
              (-.045,-.001,.042,.043),(-.005,0.,.047,.047),(.024,.003,.045,.048),
              (.047,.012,.038,.042),(.064,.023,.027,.031),(.069,.038,.014,.019)],
             lambda i,h:('墨翎' if i<2 or h>.445 or i>=6 else '颈羽' if h>.165 else '雪'),32)
        for s in [-1,1]:legs(s)
        self.end('body')
        tail();self.end('tail')
        for s in [-1,1]:
            self.opened[s]=shoulder(s)
            self.end(('wing',s))
        skin([(-.042,-.008,.005,.012),(-.035,-.003,.021,.028),
            (-.026,-.001,.028,.034),(-.015,.0008,.0318,.0356),(-.008,.001,.033,.035),(.004,.001,.033,.0346),(.012,.001,.03,.032),
            (.026,.0,.022,.025),(.033,-.006,.012,.016),(.034,-.009,.006,.008)],
            lambda i,h:'颈羽' if h<-.435 else '墨翎',26)
        keel(.024,.076,.0296,.007)
        self.end('head')
        for s in [-1,1]:
            foot(s);self.end(('foot',s))
        # Unit segments mapped to skeletal connections at every sample.
        for key,r,m0 in [('high',.0053,'墨翎'),('shank',.0034,'脚'),('high',.0053,'墨翎'),('shank',.0034,'脚'),('neck',.032,'颈羽')]:
            rod((0,0,0),(0,0,1),r,m(m0),10 if m0=='脚' else 24,r*.91)
            self.end(key)
    def end(self,k):
        self.parts[k]=np.array(C.verts[self.start:],np.float32)
        self.start=len(C.verts)
    def link(self,k,p,q):
        d=q-p
        A=self.parts[k].copy()
        A[:,2]*=d.length
        return transform(A,p,d.to_track_quat('Z','Y').to_matrix())
    def pose(self,f):
        px,py,z,angle,glide=flight(f)
        x,y=px-X,py-Y
        h=z-Z-.022*bell(f,2.,3.743)
        t=max(0,(f-SPRING)/24)
        peek=.67*bell(f,11.8,3.33)-.18*bell(f,4.,1.78)
        jump=ease(f,20,26)
        openwing=ease(f,18,24)
        # A moment of compression before both legs extend. Head and chest
        # lead the change in angle, the long tail follows with some lag.
        pitch=.246-.831*bell(f,2.,3.363)-.391*bell(f,20,2.68)+.339*bell(f,24.2,3.2)
        pitch+=(-.183+.034*sin(angle)*(1-glide))*ease(f,25,33)
        az=2.99-.293*ease(f,16,24)-1.066*ease(f,21,43)-.229*ease(f,44,68)
        roll=.116*sin(pi*ease(f,26,53))
        base=V((x,y,h))
        local=Rz(az)
        spin=local@Rx(pitch)@Ry(roll)
        pts=[transform(self.parts['body'],base,spin)]
        tr=V((0,-.069,.017))
        fan=Rx(-pitch*.702+.125*bell(f,18,3.6)+.092*sin(angle-.464)*jump*(1-glide))
        pts.append(transform(self.parts['tail']-tr,base+spin@tr,spin@fan))
        for s in [-1,1]:
            closed=self.parts['wing',s];open_=self.opened[s]
            w=openwing*(1-.207*(1-glide)*(.5-.5*cos(angle-.767))*jump)
            v=closed*(1-w)+open_*w
            a=V((s*.032,.035,.021))
            theta=(1.-glide)*(.169+1.003*cos(angle))+.159*glide
            theta*=ease(f,18,22)
            # The outboard vanes trail the elbow and bend on the recovery.
            dv=np.maximum(0,np.abs(v[:,0])-.147)
            v[:,2]+=.76*dv*sin(angle-.317)*jump*(1-glide)
            v[:,1]-=.176*dv*(1-cos(angle-.337))*jump
            pts.append(transform(v-a,base+spin@a,spin@Ry(-s*theta)))
        chin=V((.001,.069+.022*ease(f,21,36),.064-.02*jump-.015*bell(f,20,2.)))
        look=spin@Rz(peek)@Rx(.029-.893*bell(f,2.,3.26)-pitch*.593-.178*jump)
        head=base+spin@chin
        pts.append(transform(self.parts['head'],head,look))
        toe={}
        for s in [-1,1]:
            tuck=ease(f,23,31+s)
            on_ground=V((s*.021,.011*s+.002,.0))
            catch=V((s*.018,-.102,-.041))
            toe[s]=base+local@on_ground.lerp(catch,tuck)
            toe[s].z-=h*(1-ease(f,23,25.5))
            pts.append(transform(self.parts['foot',s],toe[s],local@Rz(-.153*s)@Rx(-2.274*tuck)))
        # A small pair of struts for each shank, pivoting under the belly.
        for s in [-1,1]:
            hip=base+spin@V((s*.021,.006,-.024))
            joint=(hip+toe[s]+local@V((.0,-.071,-.004)))*.5
            pts.extend([self.link('high',hip,joint),self.link('shank',joint,toe[s]+local@V((0.,0.,.005)))])
        pts.append(self.link('neck',base+spin@V((0,.027,.0)),head-look@V((0,.008,.002))))
        return np.vstack(pts).astype(np.float32)


class Sparrow(Bird):
    def __init__(self,k):
        self.k=k;self.start=0;self.parts={}
        skin([(-.043,.0,.007,.008),(-.029,.0,.016,.014),(-.008,.0,.022,.021),
            (.003,0,.025,.023),(.018,.001,.021,.022),(.033,.009,.012,.014)],
            lambda i,z:'茸' if z<.286 else '背',16)
        for s in [-1,1]:
            blob(.015*s,-.01,.006,.009,.028,.014,m('麻'),13,7)
            for j in range(7):
                a=(s*(.019+.004*sin(.53*j)),.008,.009-j*.0021)
                b=(s*(.008+j*.0015),-.051+.0016*j,.012-.0018*j)
                vane(plume(a,b,.0046,(s,0.,.4)),('麻','眉','背','栗','背'))
            blob(s*.012,.02,.013,.008,.012,.007,m('眉'),12,5)
        for j in range(8):
            vane(plume(((j-3.5)*.001,-.022,.006),((j-3.5)*.003,-.089,.008),.0036),'背')
        self.end('body')
        skin([(-.021,0,.007,.008),(-.015,0,.016,.014),(-.004,.001,.019,.019),
            (.008,.0,.018,.018),(.016,.0,.012,.014),(.021,-.002,.007,.009)],
             lambda i,z:'栗' if z>.14 else '眉' if i<3 else '墨翎',14)
        for s in [-1,1]:
            blob(.018*s,-.003,-.004,.0029,.0056,.005,m('墨翎'),10,6)
            blob(.0168*s,.01,.004,.0027,.0038,.0034,m('瞳'),12,6)
        rod((0,.018,0),(0,.033,-.005),.0055,m('喙'),9,.00046)
        self.end('head')
        for s in [-1,1]:
            rod((.011*s,0,-.013),(.011*s,-.009,-.028),.0021,m('麻'),7)
            rod((.011*s,-.009,-.028),(.011*s,.007,-.039),.0014,m('苇'),7)
            rod((.011*s,.007,-.039),(.011*s,.019,-.039),.0013,m('苇'),6)
        self.end('legs')
    def pose(self,f):
        b=self.k
        sec=max(0,min(1,(f-(13 if b else 3))/(4.64 if b else 5.1)))
        az=(.668 if b else 2.871)+(.18 if b else -.335)*sec
        hop=(.105 if b else .159)*sec
        reach=(.114 if b else .182)*sec
        z=.04+4.905*((4.64 if b else 5.1)/24)**2*sec*(1.-sec)
        pivot=V(((-.834 if b else -1.632)-hop,(.627 if b else -.839)+reach*(1 if b else -1),z))
        a=bell(f,5.0 if b else 15.4,2.363)+.25*bell(f,26,2.96)
        R=Rz(az);flank=R@Rx(.25-.825*a+.09*sin(.702*f))
        p=pivot+flank@V((0,.027,.019))
        return np.vstack([transform(self.parts['body'],pivot,flank),
            transform(self.parts['head'],p,flank@Rz(.31*sin(.541*f))@Rx(-.235-.584*a)),
            transform(self.parts['legs'],pivot,R)]).astype(np.float32)


def animate(name,bird,count=212):
    t=next(t for t in takes if t.code=='court')
    n=count+8
    for i,f in enumerate(np.linspace(-2.5,t.length+1.5,n+1)):
        raw=bird.pose(f)
        if i==0:
            assert raw.shape==(len(C.verts),3),(name,raw.shape,len(C.verts))
            C.verts[:]=raw
            ob=flush(name,origin=(X,Y,Z));ob.data.name=name
        kb=ob.shape_key_add(name='振翅 %03d'%i,from_mix=False)
        kb.interpolation='KEY_CATMULL_ROM'
        if i:kb.data.foreach_set('co',raw.ravel())
        else:
            keys=ob.data.shape_keys;keys.use_relative=False
    for i,f in ((0,t.start-2.5),(n,t.end+2.5)):
        keys.eval_time=keys.key_blocks[i].frame
        keys.keyframe_insert('eval_time',frame=f)
    for p in keys.animation_data.action.fcurves[0].keyframe_points:p.interpolation='LINEAR'
    cast_window(ob,t.start,t.end)
    ob['动作']='草坪觅食、回头与振翅。为影片安排的表演，体型与姿势为估算。'
    return ob
def build():
    collection('06 · 植物/冬旭 · 秋晨草地')
    palette()
    animate('喜鹊 · 初飞',Bird())
    for j in range(2):animate('树麻雀 · 跳步 '+str(j+1),Sparrow(j),106)
