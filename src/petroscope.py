"""A crossed-polar field, generated from grain parameters, never a photograph.

The ocular, stop and fiducial are fixed. The thin section underneath turns
about Z with the graduated stage. The local direction of the incident light
analyser is evaluated by Cycles from the actual object transform, including
shutter samples. A packed RGB data field supplies optical path retardation,
crystal direction and local transmittance. Colours are approximate camera
bands integrated for a 30 micrometre study section, not identification data.
"""
from core import *

def spectral():
    wave=np.arange(395,705,4)[None,:]
    diff=np.arange(0,1441)[:,None]
    bands=np.exp(-.5*((wave.T-np.array([619,541,452]))/np.array([26,23,21]))**2)
    bands=bands/bands.sum(0)
    col=(np.sin(pi*diff/wave)**2)@bands
    # Daylight-balanced, saturated, slight blue leakage in deep extinction.
    col=np.clip((col-(col.max(1)[:,None]*.164))/.836,0,1)**1.32
    return col*np.array([1.,.941,.89])

def noise(x,y,table):
    i=np.floor(x).astype('int32');j=np.floor(y).astype('int32')
    a=x-i;b=y-j
    a=a*a*(3.-2.*a);b=b*b*(3.-2.*b)
    def g(q):return table[q&511,i&511]*(1.-a)+table[q&511,(i+1)&511]*a
    return (g(j)*(1.-b)+g(j+1)*b).astype('float32')

def granules(n):
    """Jittered power cells, independent finer alteration and fracture fronts.
    Coordinates are fractions of the width of the prepared study plate.
    Compute strips to keep the transient memory footprint small."""
    seed=310354
    gen=np.random.default_rng(seed)
    table=gen.uniform(-1.,1.,(512,512)).astype('float32')
    # Seed the large and small grains. Central and upper-right crystals
    # are deliberately registered to the metallic barrel and the next cut.
    pitch=11
    D=48
    lattices=[gen.uniform(-.37,.37,(D,D)).astype('float32') for i in range(9)]
    xs,ys,rad,ori,ret,cls,ang,pores,morph=lattices
    xs[0,0]=.031;ys[0,0]=-.033;rad[0,0]=.66
    def at(j,i,x,y,w):
        xs[j,i]=x-i;ys[j,i]=y-j;rad[j,i]=w
    at(2,-1,-1.217,1.946,-.115)
    colours=np.array([365,440,471,521,575,641,712,796,859,904,942,1019,1080,1189],dtype='float32')
    retard=colours[gen.integers(0,len(colours),size=(D,D))]+ret*74
    low=(cls<-.165)
    retard[low]=np.abs(ret[low])*451+87
    # Untwinned olivine-like highlights at two focal points. Allow the
    # warm detail near the upper right to catch the eye at the final tilt.
    low[0,0]=low[2,-1]=False
    retard[0,0]=883.;retard[2,-1]=410.
    pores[2,-1]=0.
    theta=(ori+.37)*2.114
    theta[0,0]=radians(79.7);theta[2,-1]=radians(36.5)
    for j,i in ((2,-2),(1,-1),(2,0),(3,-1),(1,-2),(3,-2)):
        theta[j,i]=radians(83+i*4-j)
        if not low[j,i]:retard[j,i]=612+j*19
    for j,i in ((-1,-2),(-2,-1),(-1,0),(-1,1)):
        if low[j,i]:theta[j,i]=radians(71+7*i)
    for j,i in ((-2,1),(-2,2),(-1,1),(1,1),(-1,2)):
        theta[j,i]=radians(84+4*i)
        if low[j,i]:morph[j,i]=-.368
        retard[j,i]=616. if low[j,i] else retard[j,i]
    return table,(xs,ys,rad,theta,retard,low,ang,pores,morph),pitch

def field(n):
    table,(xs,ys,rad,theta,retard,low,ang,pores,morph),pitch=granules(n)
    gen=np.random.default_rng(202612)
    tex=np.ones((n,n,4),'float32')
    for y0 in range(0,n,144):
        j2=min(n,y0+144)
        x=((np.arange(n,dtype='float32')[None,:]+.5)/n-.5)*pitch
        y=((np.arange(y0,j2,dtype='float32')[:,None]+.5)/n-.5)*pitch
        a=noise(x*4.53+6,y*4.53,table);b=noise(x*3.77,y*3.77-.615,table)
        c=noise(x*19.2+1,y*19.2,table)
        d=noise(x*48.7,y*48.7-2,table);e=noise(x*109.9+7,y*109.9,table)
        w=noise(x*1.3+27,y*1.3,table)
        dust=gen.normal(0,1,(j2-y0,n)).astype('float32')
        X=x+.047*a+.016*c+.006*d+.003*e+.041*w
        Y=y+.052*b+.017*noise(x*14.9,y*14.9,table)-.007*d+.003*e-.041*w
        ix=np.rint(X).astype('int32');iy=np.rint(Y).astype('int32')
        near=far=np.full(ix.shape,100.,'float32')
        I=J=ix
        for i in (-1,0,1):
            for j in (-1,0,1):
                r,s=ix+i,iy+j
                dx=X-r-xs[s,r];dy=Y-s-ys[s,r]
                L=(dx*dx+dy*dy*.916+.26*dx*dy-.49*rad[s,r]).astype('float32')
                test=L<near
                far=np.minimum(far,np.maximum(L,near))
                I=np.where(test,r,I);J=np.where(test,s,J)
                near=np.minimum(near,L)
        u=ang[J,I]*6.92;p=x*np.cos(u)+y*np.sin(u);q=x*np.sin(u)-y*np.cos(u)
        rim=(far-near)*.411
        # Networks of partial cracks and trapped opaque inclusions.
        t=p+.028*a+.018*b+.006*c+.0023*d+.0013*e
        lines=noise(t*4.51+7.1,q*.95,table)
        other=noise((q+.045*c+.014*b)*2.65,t*1.75-.07,table)
        fiss=np.minimum(abs(lines)*.316,np.where((b>.01)&(w<.47),abs(other)*.24,.25))
        frag=noise(x*24.51,y*24.51+18,table)
        clay=(d*.018+c*.031+.018*e+.036*frag)
        tiny=np.maximum(0.,.94-(np.abs(noise(x*13.31,y*13.31,table))+.394*abs(frag))*2.14)
        trace=np.minimum(fiss*1.7,rim)+.0009*dust
        alter=trace<(.0097+.015*w+clay*.7)
        mica=trace<(.0031+.0016*d+.0014*a+.00088*e)
        inc=(tiny>.84)&(a+.24*c>.318)
        twins=low[J,I] & (morph[J,I]>-.19)
        stripe=np.sin((p+.0021*b)*132.742)
        twinned=(stripe>.091)&twins
        direction=theta[J,I]+.044*w+.026*b+.012*c+.008*d+.003*e
        direction=np.where(twinned,direction+.553,direction)
        pol=np.where(alter,(.6*frag+.21*c+.22*d+.5)*1.571,direction)
        delay=retard[J,I]+13.*a+16.2*b+33.4*w+9.*c+4.73*d+3.28*e+2.3*dust
        delay=np.where(twinned,delay+62.,delay)
        delay=np.where(alter,154.+111*frag+61.*d+54.*c,delay)
        trans=np.clip(.933+.035*a+.023*b+.021*c+.024*d+.041*e+.022*dust-.26*tiny**3,.02,1.)
        trans*=np.where(alter,.35+.21*frag,.98)
        trans*=np.clip(.129+trace*32.,0,1.)
        trans*=.899+.093*np.cos(3.*a+.642*e+.33*w)
        trans=np.where((J==2)&(I==-1),trans*1.49,trans)
        trans*=np.where(mica|inc,.048,1.)
        trans*=np.where(pores[J,I]<-.355,.081,1.)
        tex[y0:j2,:,0]=np.clip(delay/1440.,0.,1.)
        tex[y0:j2,:,1]=pol/pi+.152
        tex[y0:j2,:,2]=trans
    return tex

def packed(name,tex):
    im=DB.images.new(name,width=tex.shape[1],height=tex.shape[0],float_buffer=True,alpha=True,is_data=True)
    im.pixels.foreach_set(tex.ravel());im.update();im.file_format='OPEN_EXR';im.pack()
    return im

def studyglass(n):
    name='晶体光学 · 正交偏光'
    m=mats[name]=DB.materials.new(name);m.use_nodes=True;m.cycles.emission_sampling='NONE'
    t=m.node_tree;t.nodes.clear();link=t.links.new
    def add(kind,x,y,label):
        a=t.nodes.new('ShaderNode'+kind)
        a.label=label;a.location=(x,y);return a
    def arg(at,v):
        if isinstance(v,(float,int)):at.default_value=v
        else:link(v,at)
    def math(k,x,y,name,a,b=0.):
        r=add('Math',x,y,name);r.operation=k
        arg(r.inputs[0],a);arg(r.inputs[1],b)
        return r.outputs[0]
    def sep(p,x,y,lab):
        r=add('SeparateXYZ',x,y,lab);link(p,r.inputs[0])
        return r.outputs
    tex=add('TexImage',-1841,704,'薄片 · 延迟、取向、透射率')
    tex.image=packed('岩石切片 · 晶粒场',field(n))
    tc=add('TexCoord',-2077,699,'随样品转动');link(tc.outputs['Generated'],tex.inputs[0])
    delay,axis,light=sep(tex.outputs[0],-1523,689,'光程差 / 方位 / 明度')
    # Evaluate a linear-colour transmittance table against the optical
    # delay, rather than interpolating a list of artist-selected hues.
    bands=np.ones((3,1441,4),'float32')
    bands[:,:,:3]=spectral()
    ramp=add('TexImage',-909,741,'白光干涉 · 0–1440 nm')
    ramp.image=packed('干涉色色阶 · 三波段',bands)
    ramp.extension='EXTEND'
    xyz=add('CombineXYZ',-1182,734,'按光程差取色')
    link(delay,xyz.inputs[0]);xyz.inputs[1].default_value=.5
    link(xyz.outputs[0],ramp.inputs[0])
    # Transform the slide's local x-axis. A material driver or keyframes
    # would fail to match changes made by the artist to the stage angle.
    tr=add('VectorTransform',-1932,-49,'物台方向')
    tr.convert_from='OBJECT';tr.convert_to='WORLD';tr.vector_type='VECTOR'
    tr.inputs[0].default_value=(1,0,0)
    x,y,_=sep(tr.outputs[0],-1689,-73,'朝向')
    yaw=math('ARCTAN2',-1479,-64,'转角',y,x)
    theta=math('SUBTRACT',-1312,289,'角度偏置',axis,.152)
    phase=math('MULTIPLY',-1126,285,'晶轴',theta,pi)
    beta=math('ADD',-904,62,'夹角',yaw,phase)
    w=math('MULTIPLY',-702,36,'二倍角',beta,2.)
    v=math('SINE',-506,37,'振幅',w)
    power=math('MULTIPLY',-304,53,'消光',v,v)
    g=math('MULTIPLY',-74,196,'透射率',power,light)
    g=math('ADD',119,193,'漏光',g,.008)
    # A fixed field stop, soft rim and cross hairs stay still as the
    # crystals move underneath them.
    pos=add('NewGeometry',-1883,-523,'成像平面')
    a,b,_=sep(pos.outputs['Position'],-1618,-548,'目镜平面')
    ab=add('CombineXYZ',-1370,-551,'垂直光轴')
    link(a,ab.inputs['X']);link(b,ab.inputs['Y'])
    rad=add('VectorMath',-1146,-537,'视场半径')
    rad.operation='LENGTH';link(ab.outputs[0],rad.inputs[0])
    rim=add('MapRange',-851,-471,'镜筒边缘')
    rim.interpolation_type='SMOOTHERSTEP'
    for i,q in enumerate([rad.outputs['Value'],.209,.248,.998,.003]):arg(rim.inputs[i],q)
    haze=math('MULTIPLY',-638,-380,'渐暗',rad.outputs['Value'],2.082)
    fac=math('SUBTRACT',-417,-390,'透光',1.042,haze)
    stop=math('MULTIPLY',-177,-392,'视场',rim.outputs[0],fac)
    luminance=math('MULTIPLY',347,61,'亮度',g,stop)
    # 1.51 corresponds to relative lamp power for this section.
    amp=math('MULTIPLY',569,110,'灯室',luminance,1.51)
    node=add('Emission',799,381,'白光透射')
    link(ramp.outputs[0],node.inputs[0]);link(amp,node.inputs[1])
    out=add('OutputMaterial',1060,401,'成像');link(node.outputs[0],out.inputs[0])
    return name

def build(n=2688):
    from materials import mat
    from polarizer import motion
    collection('02 · 教学与科研/科研楼/显微 · 干涉色')
    # At a macro rig below the terrain the data are expanded so 200 µm
    # inclusions in the close shot don't approach the numerical tolerance.
    z=-12.5
    key=studyglass(n)
    box(0,0,z-.002,.654,.654,.004,key)
    plate=flush('岩片 · 光程差与晶轴',origin=(0,0,z))
    plate['说明']='程序构造岩片，转动 Z 轴可见正交消光。教学示意，并非标本目录。'
    motion(plate)
    black=mat('目镜十字丝','0b0d11',.84)
    tree=black.node_tree
    node=tree.nodes.new('ShaderNodeEmission')
    node.inputs[0].default_value=(.003,.0031,.0038,1.)
    tree.links.new(node.outputs[0],tree.nodes['Material Output'].inputs[0])
    tree.nodes.remove(tree.nodes['Principled BSDF'])
    box(0,0,z-.012,1.37,1.37,.01,'目镜十字丝')
    box(0,0,z+.001,.588,.000484,.000128,'目镜十字丝')
    box(0,0,z+.001,.000484,.44,.000128,'目镜十字丝')
    flush('上偏光镜 · 十字丝')
