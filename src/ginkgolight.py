"""Close ginkgo at first light. All modelling below uses millimetres.
Branch, fan, forked veins, stem and refracting drops are independent geometry.
Only the ginkgo crown at the head of the film carries these close details.
"""
from math import pi,cos,sin,exp,sqrt,radians
import random
from mathutils import Vector as V, Euler
from core import DB,collection,obj,empty,clamp
from materials import new,mat
import firstlight as light

def paints():
    leaf=mat('银杏 · 十月的光','EEA72D',.542,coat=.043)
    nt=leaf.node_tree;link=nt.links.new
    stem=nt.nodes['Principled BSDF'];stem.location=(136,330)
    stem.inputs['Coat Roughness'].default_value=.29
    uv=new(nt,'TexCoord',-1370,416,'跟随叶片')
    color=new(nt,'VertexColor',-1130,664,'叶绿素褪去');color.layer_name='黄栌'
    def noise(k,y,d,r=.57):
        n=new(nt,'TexNoise',-1130,y)
        n.inputs['Scale'].default_value=k;n.inputs['Detail'].default_value=d
        n.inputs['Roughness'].default_value=r
        link(uv.outputs['Object'],n.inputs[0])
        return n.outputs['Fac']
    def shade(k,y,source,palette,d):
        fac=noise(k,y,d)
        ramp=new(nt,'ValToRGB',-913,y);r=ramp.color_ramp
        for i,(t,col) in enumerate(palette):
            e=r.elements[i] if i<2 else r.elements.new(t)
            e.position=t;e.color=(*col,1.)
        link(fac,ramp.inputs[0])
        n=new(nt,'MixRGB',-514+(449-y)*.367,711-y*.255);n.blend_type='MULTIPLY'
        n.inputs[0].default_value=1.
        link(source,n.inputs[1]);link(ramp.outputs[0],n.inputs[2])
        return n.outputs[0]
    wash=shade(314.,438,color.outputs[0],[(.197,(.602,.432,.26)),(.6,(1.102,1.105,1.2)),(.84,(.921,1.34,1.35))],3.28)
    blot=shade(1244.,86,wash,[(.167,(.338,.162,.053)),(.326,(1.,1.,1.)),(.246,(.894,.671,.368)),(.77,(1.035,1.081,1.1))],1.65)
    cells=noise(9691.,-291,2.73,.67)
    bump=new(nt,'Bump',-384,-195,'表皮')
    bump.inputs['Strength'].default_value=.255
    bump.inputs['Distance'].default_value=.000034
    link(cells,bump.inputs['Height'])
    link(bump.outputs[0],stem.inputs['Normal'])
    link(blot,stem.inputs['Base Color'])
    thin=new(nt,'BsdfTranslucent',148,-272,'逆光')
    link(blot,thin.inputs['Color']);link(bump.outputs[0],thin.inputs['Normal'])
    mix=new(nt,'MixShader',457,209,'叶肉')
    mix.inputs[0].default_value=.665
    link(stem.outputs[0],mix.inputs[1]);link(thin.outputs[0],mix.inputs[2])
    out=nt.nodes['Material Output'];out.location=(710,205)
    link(mix.outputs[0],out.inputs[0])

    vein=mat('晨露 · 二歧叶脉','BC822C',.649,glow=.075,coat=.018)
    stalk=mat('晨露 · 长柄','B77227',.4,grain=(1084,.347,.00004))
    twig=mat('晨露 · 枝梗','6C3923',.66,grain=(422,.67,.00041))
    rain=mat('银杏 · 檐下雨','FAFFFF',.02)
    nt=rain.node_tree;link=nt.links.new
    stem=nt.nodes['Principled BSDF']
    stem.inputs['Transmission Weight'].default_value=1.
    stem.inputs['IOR'].default_value=1.333
    out=nt.nodes['Material Output'];out.location=(812,180)
    lp=new(nt,'LightPath',-324,-428)
    hole=new(nt,'BsdfTransparent',100,-465)
    m=new(nt,'MixShader',496,113,'透过雨珠的阳光')
    link(lp.outputs['Is Shadow Ray'],m.inputs[0])
    link(stem.outputs[0],m.inputs[1]);link(hole.outputs[0],m.inputs[2])
    link(m.outputs[0],out.inputs[0])
    return leaf,vein,stalk,twig,rain

def mm(x):
    return V(x)*.001

class Geo:
    def __init__(self):
        self.v=[];self.f=[];self.c=[]
    def out(self,parent,name,paint):
        m=DB.meshes.new(name)
        m.from_pydata([mm(p) for p in self.v],[],self.f)
        m.materials.append(paint)
        if self.c:
            col=m.color_attributes.new(name='黄栌',type='FLOAT_COLOR',domain='POINT')
            col.data.foreach_set('color',[x for v in self.c for x in v])
        m.polygons.foreach_set("use_smooth",[True]*len(m.polygons))
        m.update()
        ob=obj(name,m);ob.parent=parent
        ob.hide_render=False;ob.keyframe_insert('hide_render',frame=.5)
        ob.hide_render=True;ob.keyframe_insert('hide_render',frame=332.5)
        return ob
    def connect(self,k,n):
        for i in range(n):
            a=k+i;b=k+(i+1)%n
            self.f.append((a,b,b+n,a+n))
    def pipe(self,line,r,s=9):
        k=len(self.v)
        pre=None
        for i,x in enumerate(line):
            d=(line[min(len(line)-1,i+1)]-line[max(0,i-1)]).normalized()
            a=d.orthogonal().normalized() if pre is None else (pre-d.dot(pre)*d).normalized()
            b=d.cross(a)
            pre=a
            if i:self.connect(len(self.v)-s,s)
            for j in range(s):
                ang=j*2*pi/s
                self.v.append(x+(a*cos(ang)+b*sin(ang))*r[i])
        self.f.extend([tuple(range(k+s-1,k-1,-1)),tuple(range(len(self.v)-s,len(self.v)))])
    def drop(self,p,r,radial=1.,normal=None,n=20,lop=0.):
        # Parametric, closed droplet, optional slight pear shape.
        k=len(self.v);h=int(n*.65)
        q=V((0,-1,0)).rotation_difference(normal) if normal is not None else None
        self.v.append(p+(q@V((0,0,-radial*r)) if q else V((0,0,-radial*r))))
        for i in range(1,h):
            a=-.5*pi+pi*i/h
            if i>1:self.connect(len(self.v)-n,n)
            for j in range(n):
                b=2*pi*j/n
                w=cos(a)*(1-lop*sin(a))
                if n>64:
                    w*=1.+.009*sin(3*b+.711)*cos(a)+.006*sin(7*b+a*.816)*sin(a)
                v=r*V((w*cos(b),w*sin(b)*(.77 if normal is not None else 1.),radial*sin(a)))
                self.v.append(p+(q@v if q else v))
        m=len(self.v)
        self.v.append(p+(q@V((0,0,radial*r)) if q else V((0,0,radial*r))))
        for j in range(n):
            a=k+1+j;b=k+1+(j+1)%n
            self.f.extend([(k,b,a),(m,m-n+j,m-n+(j+1)%n)])

BASE=V((-15.5,1.,23.8))

def cut(u,f=0.):
    # rounded cleft between the lobes, a few smaller splits and an uneven rim
    x=u+.035
    r=57.+1.83*sin(6*u+f)+1.742*cos(4.45*u-f)+.785*sin(28*u+f)+.542*sin(56.66*u-f)+.21*sin(134*u)
    r-=10.48*exp(-abs(x*19.8)**1.38)+4.45*exp(-abs((u-.473)*43))
    r-=2.56*exp(-abs((u+.668)*67))+.96*exp(-abs((u+.28)*91))
    return r-14.2*abs(u)**4.48

def lamina(u,v,phase=0):
    a=u*1.263+.251-.048*sin(v*pi+2*u)+phase*.012
    r=.34+v*cut(u,phase)
    x=r*sin(a)
    z=-r*cos(a)
    h=v*(1.852*cos(11.*u-1.41*v+phase)+.66*sin(25.*u+v+phase)+.172*sin(57*u+2.*v))
    h+=v*v*(3.6*sin(6*u+1.-.45*v)+1.06*cos(19.*u+v))+2.8*v*u
    h+=2.36*max(0.,v-.71)**2*11.*sin(16.*u+phase)-1.15*v
    return V((x,h,z))

def blade(g,p,m,scale,c,d,n=24,rad=7):
    k=len(g.v)
    for j in range(rad+1):
        v=j/rad
        for i in range(n+1):
            u=2*i/n-1
            g.v.append(p+m@(lamina(u,v,d)*scale))
            u0=clamp((v-.025)*1.68)
            tip=clamp((v-.855)*6.24)
            glint=.89+.049*sin(6.*u+v*2.6)+.065*sin(29.*u-v*3.)+.034*sin(127*u)
            g.c.append((c[0]*(.536+.466*u0)*glint,c[1]*(.864+.13*u0-.36*tip)*glint,c[2]*(1.-.78*u0)*glint,1.))
            if i and j:
                a=k+j*(n+1)+i
                g.f.append((a-n-2,a-1,a,a-n-1))

def ribs(veins):
    # A true dichotomous venation, instead of radial spokes.
    levels=(.003,.125,.246,.403,.624,.823,.992)
    def fork(mid,w,i,from_u):
        start,end=levels[i:i+2]
        steps=9
        line=[];r=[]
        for k in range(steps+1):
            t=k/steps
            v=start+(end-start)*t
            u=mid+(from_u-mid)*(1.-t)**2+.0026*sin(mid*17.+i)*sin(t*pi)
            line.append(BASE+lamina(u,v)+V((0,-.008,0)))
            r.append(.118*.763**i*(1-.264*t))
        veins.pipe(line,r,6)
        if i+2<len(levels):
            for s in (-1,1):fork(mid+s*w*.25,w*.5,i+1,mid)
    for j in range(4):fork((j-1.5)*.496,.496,0,(j-1.5)*.411)

def bead(u,v):
    x,y=lamina(u+.0007,v)-lamina(u-.0007,v),lamina(u,v+.0007)-lamina(u,v-.0007)
    return BASE+lamina(u,v),y.cross(x).normalized()

def detail(root,paints,rng):
    leaf,vein,stalk,twig,rain=paints
    axis=V((-53.,-5.,76.))
    pivot=empty('一叶 · 随风',mm(axis));pivot.parent=root;pivot.empty_display_size=.004
    face=empty('一叶 · 叶座',mm(-axis));face.parent=pivot;face.empty_display_size=.003
    for f,z,x,y in [(-4,-.005,.002,-.003),(19,.005,.002,.002),(36,.01,-.006,.009),(47,.012,-.015,.004),
        (59,-.018,-.019,-.018),(73,.067,.079,.096),(88,-.048,.044,.052),
        (103,.003,-.036,-.099),(124,-.081,-.032,.039),(152,.054,.04,.062)]:
        pivot.rotation_euler=(x,y,z)
        pivot.keyframe_insert('rotation_euler',frame=f)
    g=Geo()
    blade(g,BASE,Euler().to_matrix(),1.,(.746,.631,.014),0,352,81)
    g.out(face,'一叶 · 复扇',leaf)
    st=Geo()
    st.pipe([axis.lerp(BASE,k/24)+V((-1.04,2.6,-.75))*sin(pi*k/24) for k in range(25)],
             [.74-.427*k/24+.265*exp(-((24-k)/2.66)**2) for k in range(25)],15)
    st.out(face,'一叶 · 长柄',stalk)
    veins=Geo();ribs(veins);veins.out(face,'一叶 · 分脉',vein)
    dew=Geo();used=[]
    def static(u,v,r):
        a,n=bead(u,v)
        if any((p-a).length<r*1.244+q for p,q in used):return
        dew.drop(a+n*(r*.377),r,1.122,n,n=44 if r>.69 else 16,lop=.105)
        used.append((a,r))
    static(-.31,.922,.673)
    static(-.395,.589,.995)
    static(-.617,.751,.738)
    static(.187,.706,.878)
    static(-.079,.37,.485)
    static(.36,.842,.744)
    for i in range(167):
        static(rng.uniform(-.94,.94),rng.triangular(.176,.993,.933),.067+.378*rng.random()**4)
    dew.out(face,'晨露 · 折光',rain)
    # One drop on the lower lobe. Let go at the end of the leaf's downstroke.
    drip=Geo();drip.drop(V((0,0,0)),2.616,1.118,n=96,lop=.137)
    drop=drip.out(face,'晨露 · 叶尖',rain)
    drop.shape_key_add(name='脱落')
    neck=drop.shape_key_add(name='张力')
    for j,pt in enumerate(drip.v):
        h=clamp((pt.z-.462)/2.465)
        x=1.-.384*h*h
        neck.data[j].co=mm((pt.x*x-.129*h**3,pt.y*x,pt.z+.413*h**4))
    for f,w in [(0,.498),(25,.47),(43,.626),(55,1.),(58,0.)]:
        neck.value=w;neck.keyframe_insert('value',frame=f)
    for f in range(0,98):
        dy=max(0.,(f-55)/24.*.339)
        stretch=1.072+.049*sin(f*.141-.81)+.399*exp(-((f-55.)/4.64)**2)
        if f>55:stretch=.928+.505*cos((f-55)*1.148)*exp(-(f-55)*.341)
        h=min((stretch*2.927-.47),3.844) if f<=55 else 3.844
        p=V((-15.165+.237*sin(.12*f-.546),-5.801,-34.18-h))+V((24.*dy,72.*dy,-81.*dy-4905.*dy**2))
        drop.location=mm(p);drop.keyframe_insert('location',frame=f)
        drop.scale=(1./sqrt(stretch),1./sqrt(stretch),stretch)
        drop.keyframe_insert('scale',frame=f)
    return axis

def orchard(root,paints,rng,axis):
    leaves,veins,stems,bark,water=paints
    body=Geo()
    rand=rng.uniform
    spray=Geo();petiole=Geo()
    def cluster(p,count,rot,sz,near=False):
        for k in range(count):
            roll=rot+rand(-1.05,1.05)
            m=Euler((rand(-1.065,1.251),roll,rand(-1.421,1.41))).to_matrix()
            scale=sz*rand(.683,1.159)
            end=p+m@V((rand(-14,17),rand(-26,30),-rand(29,56)))*scale
            line=[p.lerp(end,t/5)+m@V((0,-2.,5.4))*sin(t*pi/5.) for t in range(6)]
            petiole.pipe(line,[.687,.534,.432,.398,.347,.286],6)
            c=rng.choice([(.253,.526,.024),(.88,.724,.095),(.214,.443,.027),(.694,.768,.067),(.964,.562,.082)])
            blade(spray,end,m,scale,c,rand(-2,2),52 if near else 21,11 if near else 6)
    def branch(ps,width):
        points=list(map(V,ps))
        body.pipe(points,width,12)
        return points
    # Twig leading back to the crown. Keep a clean sightline into first light.
    limb=branch([axis,(-118,32,106),(-215,92,104),(-341,64,93),(-498,19,-43),
                 (-599,11,-283),(-672,8,-614),(-547,11,-1121),(-242,-36,-1609)],
                 [1.71,2.66,4.32,5.73,9.98,14.,20.,29.,41.])
    for v in limb[1:5]:cluster(v,6,.88,1.13,True)
    vine=branch([(-344,65,93),(-240,251,162),(-108,283,165),(61,285,143),(178,216,116),(279,159,75)],
                 [5.74,4.92,3.68,3.35,2.4,1.91])
    for i in (1,2,4,5):cluster(vine[i],7,-.185,1.13,True)
    for idx in (4,5,6,7):
        for s in (-1,1):
            if s==-1 and idx==4:continue
            base=limb[idx];side=rand(-320,440)
            arm=branch([base,base+V((146,side*.53,107)),base+V((496,s*332,184)),
                        base+V((718,s*361,242)),base+V((953,s*267,312)),base+V((1137,s*224,429))],
                       [11.9,8.,6.2,4.1,3.26,1.86])
            for j,v in enumerate(arm[1:]):
                if s==-1 and j in (1,2) and idx==5:continue
                cluster(v,8,-.413,1.089)
                for k in range(2):
                    tail=branch([v,v+V((rand(-115,116),rand(-92,149),rand(16,135))),
                             v+V((rand(-134,165),rand(-162,149),rand(128,218)))],[3.05,2.01,.94])
                    cluster(tail[-1],6,-.316,1.23)
    body.out(root,'银杏 · 向阳枝',bark)
    petiole.out(root,'银杏 · 叶柄',stems)
    spray.out(root,'银杏 · 云间',leaves)

def build():
    collection('13 · 光影与镜头/一叶 · 银杏')
    root=empty('东门内 · 银杏高枝',light.P,-light.ANGLE)
    root.empty_display_size=.028
    rng=random.Random(271025)
    colors=paints()
    axis=detail(root,colors,rng)
    orchard(root,colors,rng,axis)
    for name,xyz,power,w,h,col in (
      ('晨露 · 暖边',(-.047,.076,.012),.009,.061,.033,(1.,.746,.432)),
      ('晨露 · 天光',(.119,-.113,.127),.142,.048,.116,(.419,.637,1.)),
      ('晨露 · 蓝隙',(.066,-.037,.012),.123,.046,.018,(.27,.659,1.)),
      ('晨露 · 穿枝',(-.095,.014,-.009),.084,.011,.014,(1.,.888,.563)),
      ('晨露 · 光点',(-.061,-.129,.052),.109,.019,.019,(1.,.798,.623))):
        data=DB.lights.new(name,'AREA')
        data.shape='ELLIPSE';data.size=w;data.size_y=h
        data.color=col
        data.energy=power;data.cycles.max_bounces=2
        o=obj(name,data);o.parent=root;o.location=xyz
        o.visible_transmission=False
        if name in ('晨露 · 蓝隙','晨露 · 穿枝'):
            o.visible_diffuse=False;o.visible_volume_scatter=False
            o.rotation_euler=(V((-.015,-.0058,-.037))-V(xyz)).to_track_quat('-Z','Y').to_euler()
        else:
            o.rotation_euler=(-V(xyz)).to_track_quat('-Z','Y').to_euler()
        o.hide_render=False;o.keyframe_insert('hide_render',frame=.5)
        o.hide_render=True;o.keyframe_insert('hide_render',frame=332.5)
    import wildgeese
    collection('13 · 光影与镜头/一叶 · 银杏/西山 · 归雁')
    wildgeese.build()
