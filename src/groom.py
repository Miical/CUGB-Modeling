"""Fine silhouette details of the petrography student.

All coordinates are in the rest space of the existing skull, ponytail,
or jacket. The swept lines are geometry, interpolated by the same shape
keys as their roots. No simulations, runtime rig, or face textures.
"""
from core import *
from materials import mat,new
from people import _X,_Y,_Z,_rx

INK=('细发 · 近墨','细发 · 栗色','细发 · 茶褐','细发 · 暖灰')
def palette():
    if INK[0] in mats:return
    for name,col in zip(INK,('19151a','29201f','402a21','493329')):
        hair=mat(name,col,.409,spec=.245)
        hair.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.12
    mat('镜腿 · 细铜','ad8357',.35,.71)
    mat('实习 · 外耳廓','d29a78',.583,spec=.291)
    mat('实习 · 耳窝','ac6656',.639,spec=.254)
    mat('衣领 · 明线','dc8957',.757)
    # A shallow meniscus, mainly transparent with a faint, cool reflection
    # that depends on incidence. Do not magnify the eye.
    glass=mat('实习 · 镀膜镜片','b4d6ea',.047,1.)
    nt=glass.node_tree;links=nt.links.new
    nt.nodes['Material Output'].location=(703,100)
    clear=new(nt,'BsdfTransparent',14,-36)
    clear.inputs[0].default_value=(.972,.987,.996,1)
    f=new(nt,'Fresnel',-409,440)
    f.inputs['IOR'].default_value=1.35
    q=new(nt,'Math',-218,439);q.operation='MULTIPLY_ADD'
    q.inputs[1].default_value=.547;q.inputs[2].default_value=.020
    b=new(nt,'MixShader',435,137)
    links(f.outputs[0],q.inputs[0]);links(q.outputs[0],b.inputs[0])
    links(clear.outputs[0],b.inputs[1])
    links(nt.nodes.get('Principled BSDF').outputs[0],b.inputs[2])
    links(b.outputs[0],nt.nodes['Material Output'].inputs[0])

def _cubic(x):
    j=floor(x);f=x-j
    return [(j-1,(1-f)**3/6.),(j,(4-6*f*f+3*f**3)/6.),
            (j+1,(1+3*f+3*f*f-3*f**3)/6.),(j+2,f**3/6.)]
def _sample(net,u,v):
    """One regular Catmull-Clark patch. Wrap the column at the part."""
    p=V((0.,0.,0.));n=len(net[0])
    for i,a in _cubic(u):
        row=net[min(len(net)-1,max(0,i))]
        for j,b in _cubic(v):p+=row[j%n]*(a*b)
    return p
def _streak(suit,rng,k,path,radius,col):
    n=len(path)-1
    thick=[radius*(.065+.935*sin(pi*j/n)**.41)*(1.-.462*(j/n)**3) for j in range(n+1)]
    suit.tube(k,path,thick,col,4,ref=V((.667,.553,-.238)))
def striae(suit,surfaces):
    r=random.Random(13617)
    for no,rows in enumerate(surfaces):
        k=rows[0][0];net=[[V(p)for p in row]for _,row in rows]
        n=len(net[0]);h=len(net)-1
        long=k=='fall'
        # The scalp itself has an extra ring tucked under the hairline.
        if n==40:
            crown(suit,net,r)
            continue
        primary=h==20 or n==17
        count=(42 if primary else 7 if long else 5)
        for j in range(count):
            a=n*(j+r.random()*.746)/count
            wave=r.uniform(.076,.36)
            slip=r.uniform(-.363,.364)
            phase=r.random()*tau
            intervals=h
            length=r.uniform(.4,1.2) if h>10 else r.uniform(.2,.81)
            start=r.uniform(.256,1.588) if h>10 else .37
            fly=primary and r.random()<.127
            lift=r.uniform(.0014,.0033) if fly else r.uniform(.00008,.00056)
            path=[]
            for i in range(intervals+1):
                f=i/intervals;u=mix(start,h-length,f)
                v=a+sin(phase+f*6)*wave+slip*f
                p=_sample(net,u,v)
                t=_sample(net,u+.05,v)-_sample(net,u-.05,v)
                d=_sample(net,u,v+.05)-_sample(net,u,v-.05)
                normal=d.cross(t).normalized()
                delta=lift+.00039*sin(f*4.+phase)-.00146*(1.-sin(pi*f)**.47)
                path.append(p+delta*normal)
            _streak(suit,r,k,path,r.uniform(.00029,.00071),r.choice(INK))
def crown(suit,net,r):
    # Follow sparse guide arcs from the forehead and temples to the tie.
    # The columns of the cap are polar and have an uneven hairline.
    centre=V((0,-.008,.142))
    for s in (-1,1):
        for j in range(59):
            f=(j+r.uniform(.012,.96))/59.
            start=10.981-12.334*f
            peak=10.764-8.28*f**1.23
            fall=r.uniform(1.86,2.95)
            wave=r.uniform(.21,.59)
            phase=r.uniform(-pi,pi)
            halo=(j%13==1)
            lift=r.uniform(.0014,.00277) if halo else r.uniform(.00022,.00089)
            path=[]
            for i in range(21):
                v=i/20.;b=sin(pi*v)
                a=mix(start,-9.63,.5-.5*cos(pi*v))+wave*sin(v*5+phase)*b
                q=mix(.891,fall,v)+(peak-(fall+.891)*.5)*b**.88
                p=_sample(net,q,10+s*(a-10))
                delta=lift+.00024*sin(v*8.15+phase)-.00138*(1.-b**.33)
                path.append(p+(p-centre).normalized()*delta)
            _streak(suit,r,'head',path,r.uniform(.00032,.00065),r.choice(INK))

def temples(suit,width):
    palette()
    r=random.Random(21265)
    k='head'
    for s in (-1,1):
        # Four ascending rims, a curved clear lens and a tiny hinge.
        rings=[]
        for p in (.034,.325,.656,.887,.997):
            pts=[]
            for a,b in circle(36):
                x=.033+p*.0264*a
                pts.append((s*x,.102-.186*(x-.033)+.00251*(1.-p*p),.118+.01843*p*b))
            rings.append((k,pts))
        suit.loft(rings,'实习 · 镀膜镜片',caps=False)
        suit.bead(k,(s*.0631,.0946,.1227),.00221,.00357,.0021,'镜腿 · 细铜',10,4)
        suit.bead(k,(s*.0673,.0911,.1238),.0021,.0021,.0021,'人像 · 眼镜',8,5)
        suit.tube(k,[(s*.068,.092,.1241),(s*.069,.087,.124),(s*.0695,.0837,.124)],
                  [.0017,.00184,.00167],'镜腿 · 细铜',7,ref=_Z)
        def ear(pts,rads,m):
            path=[(.001*s*(width*83+x),.001*y,.001*z)for x,y,z in pts]
            suit.tube(k,path,[v*.001 for v in rads],m,n=8)
        ear([(0,10,107),(0,6,118),(-2,-4,122),(-2,-15,121),(-1,-20,110),
             (1,-18,97),(2,-10,83),(0,-4,77)],
            [1.1,2.2,3.2,3.3,3.6,3.2,2.2,.5],'实习 · 外耳廓')
        ear([(2,1,82),(5,-6,89),(6,-8,101),(5,-6,107),(5,2,109),(4,6,106)],
            [1.3,2.4,2.8,2.5,2.1,.5],'实习 · 外耳廓')
        ear([(4,-10,112),(5,-6,107),(5,-7,104)],[.55,2.2,1.3],'实习 · 外耳廓')
        suit.bead(k,(s*.087*width,.001,.095),.0031,.0062,.0076,'实习 · 耳窝',8,5,_rx(.51))
        suit.bead(k,(s*.088*width,.007,.093),.0039,.0046,.0064,'实习 · 外耳廓',9,6)
        # Finer, tapered strands below the edge of the gathered temple.
        for j in range(13):
            delta=r.uniform(-.0039,.0039)
            q=r.random()
            points=[(.061,.064,.181),(.074,.043,.151),(.080,.03,.129),(.08,.024,.109),
                    (.078,.023+delta,.098),(.075+delta,.024+delta,.089-.006*q),
                    (.073+delta,.026+delta,.086-.019*q)]
            path=[V((s*(x+(.00157+delta)*sin(i*pi/6)),y+delta*.284,z))for i,(x,y,z) in enumerate(points)]
            _streak(suit,r,k,path,r.uniform(.000189,.000479),r.choice(INK))
def stitches(suit):
    palette()
    # Upper welt, topstitch, and individual dashes on the folded hem.
    def at(t,offset,raised=0.):
        return ((.0941+raised)*cos(t),(.0901+raised)*sin(t),.5465-.0051*sin(t)-offset)
    k='chest'
    arc=np.linspace(pi*.5+.611,pi*2.5-.611,88)
    suit.tube(k,[at(t,0.)for t in arc],.00097,'秋衣 · 拼边 · 茶褐',6,ref=_Z)
    for t,u in zip(arc,arc[1:]):
        suit.tube(k,[at(mix(t,u,f),.00318,.00016)for f in (.0,.222,.695,.84)],
                  [.00021,.00041,.00041,.00021],'衣领 · 明线',4,ref=_Z)

def lids(suit,path):
    # Upper lashes and fine, individually tapered brow hairs.
    # Use the original lid and brow material roles for the blink deform.
    k='head'
    if len(path) not in (6,9):return
    s=copysign(1.,path[-1][0])
    r=random.Random(21177+int(s))
    if len(path)==9:
        for j in range(16):
            t=(j+4.2)*.38
            p=V(path[int(t)]).lerp(V(path[int(t)+1]),t%1)
            l=.6+.41*sin(pi*j/16.)
            q=p+V((s*(.00024+.00114*t/8.),.00145*l,.00041))
            h=q+V((s*(.0004+.00081*t/8.),.00137*l,.00131*l))
            suit.tube(k,[p,q,h],[.000339,.000265,.00007],'人像 · 睑',4,ref=_Z)
    else:
        for j in range(28):
            t=(j+.2)*4.75/28.
            p=V(path[int(t)]).lerp(V(path[int(t)+1]),t%1)
            p+=V((0,.00073,-r.uniform(.0001,.00189)))
            h=sin(pi*(j+3)/34.)
            q=p+V((s*.00184,.00006,.0015*h))
            tip=q+V((s*.00275,-.00041,.00163*h+r.uniform(-.00075,.00057)))
            suit.tube(k,[p,q,tip],[.000167,.000352,.000117],'人像 · 睑',4,ref=_Y)
