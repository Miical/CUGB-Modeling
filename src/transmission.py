"""Driven chain and close-up parts for the blue commuter bicycle.

Geometry units are metres. A closed pair of common tangents and circular
wraps determines pin positions. Each repetition advances by a full loop,
so identical pins at the join need no teleport, even at subframes.
"""
from core import *
from materials import mat
import core

SILVER='单车 · 不锈钢链片'
BLACK='单车 · 发黑轴钢'
BOLT='单车 · 镀铬铆钉'
TRIM='单车 · 牙盘滚花'
GUM='单车 · 胎肩'
DIN='单车 · 磨砂铝'
EDGE='单车 · 反光带'
REF='单车 · 蜂窝反光片'

def paint():
    if SILVER in mats:return
    for n,h,r,m,c in [
        (SILVER,'95998f',.391,.822,.108),(BLACK,'25292c',.428,.731,.06),
        (BOLT,'bcc7d1',.241,.939,.223),(TRIM,'616873',.313,.899,.117),
        (GUM,'252323',.695,.012,.018),(DIN,'55595e',.475,.777,.12),
        (EDGE,'ddd4b4',.291,.217,.426),(REF,'ee9336',.284,.296,.643)]:
        mat(n,h,r,m,grain=(1771,.117,.000048 if n!=GUM else .000126),spec=.487,coat=c)

class Circuit:
    idle=False
    def __init__(self,w,hub,by,bz,gear,n):
        self.y=-w;self.z=hub
        self.a=atan2(bz-hub,by+w)
        self.c=c=hypot(by+w,bz-hub)
        self.R=R=gear*.0127/tau
        self.r=r=n*.0127/tau
        self.t=t=acos((r-R)/c)
        self.straight=L=c*sin(t)
        self.Lc=2*t*R
        self.Lh=2*(pi-t)*r
        self.length=2*L+self.Lc+self.Lh
        self.N=2*round(self.length/(.0127*2))
        self.pitch=self.length/self.N

    def pins(self,s):
        D=self.straight;R=self.R;r=self.r;L=self.Lc;c=self.c;t=self.t
        u=(s+np.arange(self.N)/self.N)%1*self.length
        f=u-D;g=f-L;h=g-D
        a=t-f/R
        b=-t-h/r
        # Coordinates in the plane where the crank is due right of the hub.
        ca,sa=cos(t),sin(t)
        y=np.select([u<D,f<L,g<D],[r*ca+u*sa,c+R*np.cos(a),c+R*ca-g*sa],r*np.cos(b))
        z=np.select([u<D,f<L,g<D],[r*sa-u*ca,R*np.sin(a),-R*sa-g*ca],r*np.sin(b))
        x=.049+.005*np.clip(y/c,0,1)
        return np.column_stack((x,self.y+y*cos(self.a)-z*sin(self.a),self.z+y*sin(self.a)+z*cos(self.a)))

    def at(self,phase):
        p=self.pins(phase)
        d=np.roll(p,-1,axis=0)-p
        l=np.linalg.norm(d[:,1:],axis=1)
        q=np.column_stack((np.zeros(self.N),-d[:,2]/l,d[:,1]/l))
        # Local X is axle offset, Y is a fraction of pin spacing,
        # Z is in-plane normal distance from the link's chord.
        a=p[:,None,:]+self.px+d[:,None,:]*self.py+q[:,None,:]*self.pz
        return a.reshape(-1,3).astype(np.float32)

    def mesh(self):
        paint()
        count=len(core.verts)
        assert not count
        ref=0
        for j in range(self.N):
            # Alternating inner and outer cheek plates. Twelve points
            # describe the small waist and rounded ends of each plate.
            for k in (-1,1):
                x=k*(.00331+.00099*(j%2))
                contour=[(-.24,0),(-.149,-.00246),(0,-.0036),(.477,-.00278),
                         (1,-.0036),(1.149,-.00246),(1.24,0),(1.149,.00253),(1,.0036),
                         (.47,.00278),(0,.0036),(-.149,.00253)]
                v=[(a,y,z) for a in (x-.000471,x+.000471)for y,z in contour]
                mesh(v,bridge(12)+[tuple(range(11,-1,-1)),tuple(range(12,24))],SILVER if j%2 else DIN)
            # Define the pin as an actual regular cross section in millimetres.
            v=[(x,.00213*y/self.pitch,.00213*z) for x in (-.005216,.005216)for y,z in circle(7)]
            mesh(v,bridge(7),BLACK,True)
            mesh(v,[tuple(range(6,-1,-1)),tuple(range(7,14))],BOLT)
            if not j:ref=len(core.verts)
        raw=np.array(core.verts).reshape(self.N,ref,3)
        self.px=raw.copy();self.px[:,:,1:]=0
        self.py=raw[:,:,1:2]
        self.pz=raw[:,:,2:]
        core.verts[:]=self.at(-1/self.N)
        return flush('单车 · 活动链条',True)

def chain(w,hub,by,bz,gear,n,period,phase):
    from people import _bake
    loop=Circuit(w,hub,by,bz,gear,n)
    me=loop.mesh()
    pitch_time=period/gear
    _bake(me,loop,loop.N*pitch_time,phase*gear/loop.N,n=loop.N)
    keys=me.shape_keys
    keys.name='链节 · 随牙盘周转'
    for j,b in enumerate(keys.key_blocks):b.name='节位 %03d'%j
    keys.animation_data.action.name='链条 · 行进一周'
    me['链节数']=loop.N
    me['节距 mm']=round(loop.pitch*1000,4)
    me['每节帧数']=round(pitch_time,7)
    return me

def rim(r,main):
    for k in (-1,1):
        toroid(k*.0193,0,0,r-.028,.00127,EDGE,'x',96,5)
        toroid(k*.0201,0,0,r-.0178,.00111,GUM,'x',96,5)
        toroid(k*.0134,0,0,r-.0419,.00163,DIN,'x',96,5)
        for i in range(9):
            a=tau*i/9
            rod((k*.032,*circ(0,0,.019,a)),(k*.034,*circ(0,0,.019,a)),.0022,BOLT,6)
        for j in range(92 if main else 37):
            a=tau*j/(92 if main else 37)
            p=(k*.004,*circ(0,0,r-.00168,a))
            q=(k*.015,*circ(0,0,r-.006666,a+.026))
            rod(p,q,.001512,GUM,5)
        for h in range(3):
            for t in range(8):
                for side in (-1,1):box(k*.0078,side*(r-.11+.0083*h),-.027+t*.00771,.0018,.0068,.0066,REF if (h+t)%2 else '转向')
    for j in range(28):
        a=tau*j/28
        rod((0,*circ(0,0,r-.0617,a)),(0,*circ(0,0,r-.0521,a)),.003,BOLT,6)
    rod((0,0,r-.078),(0,0,r-.068),.0046,BLACK,10)
    for i in range(4):toroid(0,0,r-.0633+.0018*i,.0041,.00057,BOLT,n=8,k=4)

def crown(r,n):
    # An open ring around the spider, cut away between the tooth flanks.
    a=np.linspace(0.,tau,n*4+1)
    pts=[]
    for j,t in enumerate(a):
        r0=r-(.00325 if j%4 in (1,2) else .00856)
        for x in (.0522,.0558):
            for d in (r-.0179,r0):pts.append((x,d*cos(t),d*sin(t)))
    mesh(pts,[tuple(4*j+i for i in f)for j in range(len(a)-1)for f in
              [(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)]],TRIM)
    for i in range(5):
        t=tau*i/5
        v=circ(0,0,r-.0142,t)
        rod((.043,*v),(.069,*v),.00547,BOLT,8)
        rod((.0428,*v),(.0695,*v),.00265,BLACK,6)
    toroid(.0637,0,0,r+.0027,.00221,SILVER,'x',96,7)
    for k in (-1,1):
        rod((k*.086,0,0),(k*.088,0,0),.01321,SILVER,18)
        rod((k*.088,0,0),(k*.089,0,0),.00735,BLACK,6)
