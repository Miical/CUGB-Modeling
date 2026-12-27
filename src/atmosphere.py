"""Original daylight and sunset environments. All distances in kilometres.

Approximations for a film, not a meteorological reconstruction. Curved
atmosphere and single scattering are evaluated on a sky-dome LUT. A second
map stores slant columns towards the Sun for each altitude and elevation.
The optical-depth construction keeps the warm rim of the horizon and the
cool backscatter on the opposite side in the same environment.
"""
from math import sin,cos,radians,pi,sqrt,exp
import numpy as np

def fade(x):
    a=np.clip(x,0.,1.)
    return a*a*(3.-2.*a)

def mix(a,b,t):
    return (1.-t)*a+t*b

R=6371.
TOP=92.
# RGB sample bands in linear colour. Density scale heights are adjustable.
BETAR=np.array([.00583,.01365,.0318])
BETAM=np.array([1.147,.992,.856])
BETAZ=np.array([.00067,.00183,.000087])
F32=np.float32

def path(h,u,N):
    # Chords traverse concentric spherical shells. Closer layers receive
    # extra samples to resolve the boundary aerosol at glancing angles.
    q=(R+h)*u
    D=np.sqrt(q*q+(TOP-h)*(2*R+h+TOP))-q
    a=(np.arange(N+1,dtype=float)/N)**2
    s=D[...,None]*a
    ds=np.diff(s,axis=-1)
    s=(s[...,:-1]+s[...,1:])*.5
    alt=np.sqrt(((R+h)**2)[...,None]+s*(s+2.*q[...,None]))-R
    dr=np.exp(-np.maximum(0.,alt)*.125)*ds
    dm=np.exp(-np.maximum(0.,alt)/1.295)*ds
    oz=np.maximum(0.,1.-np.abs(alt-24.)/14.5)*ds
    return s,alt,(dr,dm,oz)

def bilinear(A,x,y):
    w=A.shape[1];h=A.shape[0]
    x=np.clip(x,0.,w-1.)
    y=np.clip(y,0.,h-1.)
    i=np.minimum(x.astype(np.int32),w-2)
    j=np.minimum(y.astype(np.int32),h-2)
    f=x-i;g=y-j
    return mix(mix(A[j,i],A[j,i+1],f),mix(A[j+1,i],A[j+1,i+1],f),g)

def unit(az,el):
    a,b=radians(az),radians(el)
    return cos(b)*sin(a),cos(b)*cos(a),sin(b)

def store_columns():
    nh,na=191,465
    h=(np.linspace(0.,1.,nh)[:,None]**1.55)*TOP
    a=np.linspace(-.185,1.,na)[None,:]
    _,_,col=path(h,a,84)
    return tuple(v.sum(axis=-1)for v in col)
# azimuth clockwise from north, altitude, aerosol scattering coefficient and
# colour multiplier. Negative solar altitude leaves the high atmosphere lit.
PRESETS=(
    (125.,35.,.0091,(17.,18.2,19.2)),
    (244.,18.8,.0117,(15.,16.9,18.7)),
    (253.,2.74,.0086,(19.,21.2,22.8)),
    (255.,-3.53,.0091,(104.,151.,228.)),
)
def make_lut(k,columns):
    az,el,aerosol,rgb=PRESETS[k]
    sz=sin(radians(el))
    z=np.linspace(0.,1.,213)[:,None]**2
    mu=np.linspace(-1.,1.,81)[None,:,None]
    s,h,col=path(np.asarray(.065),z,57)
    mu_s=(R*sz+mu*s)/(R+h)
    above=fade((mu_s+np.sqrt(1.-(R/(R+h))**2))/.009+.5)
    nh,na=columns[0].shape
    x=(mu_s+.185)*((na-1)/1.185)
    y=(h/TOP)**(1/1.55)*(nh-1)
    depth=[]
    for v,A in zip(col,columns):
        depth.append(bilinear(A,x,y)+np.cumsum(v,axis=-1)-.5*v)
    table=[]
    for j in range(3):
        extinction=BETAM[j]*aerosol/.899
        t=np.exp(-(BETAR[j]*depth[0]+extinction*depth[1]+BETAZ[j]*depth[2]))*above
        f=rgb[j]/(4.*pi)
        table.append(((t*col[0]).sum(axis=-1)*f*BETAR[j]).astype(F32))
        table.append(((t*col[1]).sum(axis=-1)*f*BETAM[j]*aerosol).astype(F32))
    return table

def ray(k,mu,z,lut):
    cos2=1.+mu*mu
    PR=.75*cos2
    g=.737
    PM=(1.5*(1-g*g)/(2.+g*g))*cos2*(1.+g*g-2.*g*mu)**-1.5
    nh,na=lut[0].shape
    u=(mu+1.)*((na-1)*.5)
    v=np.sqrt(np.maximum(z,0.))*(nh-1)
    for j in range(3):
        yield (PR*bilinear(lut[j*2],u,v)+PM*bilinear(lut[j*2+1],u,v)).astype(F32)

def noise(x,y,A):
    i=np.floor(x).astype(np.int32);j=np.floor(y).astype(np.int32)
    a=fade(x-i.astype(F32));b=fade(y-j.astype(F32))
    p=(i+1)&511;q=(j+1)&511;i=i&511;j=j&511
    return mix(mix(A[j,i],A[j,p],a),mix(A[q,i],A[q,p],a),b)

def vortex(x,y,A,n=6,t=.553):
    f=noise(x,y,A)-.5
    w=t
    for i in range(n-1):
        x,y=1.779*x+.994*y+43.6,1.779*y-.994*x+11.1
        f+=w*(noise(x,y,A)-.5)
        w*=t
    return f

def thickness(x,y,tex):
    """Regional cover to cumulus cores, with a folded fringe between."""
    u=x*1.137+.137;v=y*1.431+140.
    warp=vortex(u*1.19,v*.886,tex,5,.6)
    w=u+.227*warp;q=v-.162*warp
    a=vortex(w,q,tex,8,.613)
    a+=.55*vortex(w*.419,q*.421,tex,3)
    d=fade((a-.036)*1.736)
    # The outer wisps have less optical depth per unit vertical extent.
    return d*(.71+.29*fade(a*1.24))

def sheet(x,y,z,tex):
    # Projection of an upper-level sheet through finite altitudes.
    # The stretch along WNW makes the fallstreaks converge in perspective.
    den=np.maximum(.026,np.sqrt((z+.006)**2+.001786))
    u=(-.947*x+.321*y)/den
    v=(.321*x+.947*y)/den
    q=vortex(u*.806+154,v*.679-54,tex,5,.61)
    q+=.057*vortex(u*3.671,v*1.181,tex,4)
    a=vortex(u*.648+.135*q,v*3.016+.697*q,tex,7,.591)
    b=vortex(u*1.63+71,v*13.48+1.965*q,tex,7,.544)
    h=vortex(u*.282-18,v*.539+.434*q,tex,4,.556)
    f=fade((h*.383+a*.741+b*.523-.011)*1.624)
    G=fade((z-.008)*16.8)
    return f*G,fade((h*.576+a*.404+.123)*1.458)*G,b

def layers(x,y,z,tex):
    # One slanted observation through a bank of lower clouds. Sample the
    # bank in the direction of both keys to shade the side facing the sun.
    d=np.sqrt(z*z+.00127)
    u=x/d;v=y/d
    t=thickness(u,v,tex)
    sunlit=thickness(u+.174,v-.123,tex)
    warm=thickness(u-.257,v-.115,tex)
    # The sunward edge is brighter, the denser part casts a soft shadow.
    bright=fade(1.14-.827*sunlit-.266*t)
    copper=fade(1.21-.998*warm-.226*t)
    return (t,bright,copper,*sheet(x,y,z,tex))

def radiance(k,x,y,z,lut,clouds):
    az,el,_,_=PRESETS[k]
    sx,sy,sz=unit(az,el)
    mu=np.clip(sx*x+sy*y+sz*z,-1.,1.)
    t,lit,warm,plume,veil,mottle=clouds
    air=ray(k,mu,z,lut)
    d=np.maximum(0.,mu)
    near=d**103
    horizon=np.exp(-np.maximum(z,.0)*8.46)
    rim=fade((z-.014)*8.5)
    side=np.clip(.543-.439*x-.168*y,0.,1.)
    if k<2:
        power=1. if k==0 else .724
        b=lit if k==0 else warm
        # Distinct layers. Reduce low clouds after a dry morning, then
        # allow more of the high streaks to catch the low afternoon sun.
        depth=fade((t-(.29 if k==0 else .146))*1.914)*rim
        w=(.238 if k==0 else .399)*plume+.071*veil
        silver=(.81+.496*b)*(1.+d**5*.71+near*1.853)
        shade=(.68+.351*(1.-t))*silver
    else:
        level=fade((z-.036)*4.38)
        cover=fade((t-.213)*1.682)*fade((z-.031)*10.147)
        depth=(.89 if k==2 else .62)*cover
        w=(.867*plume+.143*veil)*(.79+.21*side)
        # Altitude and direction relative to the setting sun control
        # how red the under-lit bank can appear before entering shadow.
        bright=fade((warm+.416*(1.-t))*.843)
        hot=side**2.26*fade((.462-z)*3.12)
        back=np.maximum(0.,-mu)**3.1
    for j,R0 in enumerate(air):
        if k<2:
            # A softly blue multiple-scattering floor and slightly warmer
            # aureole bring out fine tendrils at a low angle to the sun.
            scatter=((.019,.061,.158)[j]+horizon*(.212,.248,.316)[j])*power
            diffuse=R0*(.961,1.14,1.643)[j]+scatter
            diffuse+=near*(1.729,1.495,1.05)[j]
            tint=(1.722,1.843,2.156)[j] if k==0 else (2.324,1.678,1.372)[j]
            wispy=mix(diffuse,tint*(.703+.322*lit+.31*near+.265*mottle),w)
            body=shade*((1.464,1.49,1.558) if k==0 else (1.417,1.084,.93))[j]
            body=body+(1.-b)*(.044,.141,.288)[j]
            sky=mix(wispy,body,depth)
            disk=(16.53,13.2,10.57)[j] if k==0 else (22.5,16.8,11.757)[j]
            ground=(.19,.189,.197)[j]
        else:
            if k==2:
                scatter=(.051,.135,.341)[j]+(.229,.295,.396)[j]*horizon
                base=R0*(.81,.827,.928)[j]+scatter
                base+=side**9*np.exp(-np.square((z-.043)*17.6))*(1.043,.317,.063)[j]
                base+=near*(.813,.412,.136)[j]
                high=mix((.574,.334,.557)[j],(2.682,.904,.51)[j],hot)
                high=high*(1.+.259*mottle+.463*warm+.52*d**7)
                body=mix((.226,.216,.357)[j],(1.379,.413,.224)[j],hot)
                body=body*(.37+1.674*bright+d**10)
                body+=side**5*d**4*(1.-t)**1.37*(.978,.457,.175)[j]
                disk=(54.,25.578,7.865)[j]
            else:
                base=R0*(.913,.852,1.136)[j]+(.028,.082,.264)[j]
                base+=horizon*(.376,.481,.683)[j]
                base+=side**4.2*np.exp(-np.square((z-.032)*15.87))*(1.176,.402,.159)[j]
                base+=back*np.exp(-np.square((z-.131)*9.54))*(.321,.117,.222)[j]
                high=mix((.144,.134,.334)[j],(1.989,.558,.321)[j],hot)
                high=high*(.813+.218*mottle+.542*warm+.427*d**6)
                body=mix((.123,.131,.283)[j],(.794,.239,.315)[j],hot)
                body=body*(.51+1.061*bright)
                disk=0.
            sky=mix(mix(base,high,w),body,depth)
            ground=(.095,.098,.126)[j]
        # Solar disk and aureole travel with the glossy reflection. The
        # separate Sun lamp carries direct energy for well-sampled shadows.
        fall=np.maximum(0.,1.-mu)
        disk_mask=fade((.000023-fall)*86224)+.115*np.exp(-fall*2873.)
        top=sky+disk*disk_mask*(1.-depth*.963)*(1.-w*.389)
        yield mix(ground,top,fade((z+.038)*25.)).astype(F32)

def evaluate(x,y,z,keys=None,luts=None):
    keys=list(range(4)) if keys is None else keys
    if luts is None:
        columns=store_columns()
        luts={k:make_lut(k,columns)for k in keys}
    tex=np.random.default_rng(314779).random((512,512),dtype=F32)
    C=layers(x,y,z,tex)
    return [np.stack(list(radiance(k,x,y,z,luts[k],C)),axis=-1)for k in keys]

NAMES=('秋高 · 朝向东南','金晖 · 西南斜照','晚霞 · 西山日落','暮蓝 · 华灯初上')
def bake(w,keys=None):
    """Generate floating-point environments, including the lower hemisphere.
    Evaluate the same direction on either side of the equirectangular seam.
    """
    h=w//2
    if keys is None:keys=range(len(PRESETS))
    columns=store_columns()
    luts={k:make_lut(k,columns)for k in keys}
    arrays=[]
    for k in keys:
        a=np.empty((h,w,4),dtype=F32)
        a[:,:,:3]=(.19,.189,.197) if k<2 else (.095,.098,.126)
        a[:,:,3]=1.
        arrays.append(a)
    az=((.5-(.5+np.arange(w,dtype=F32))/w)*(pi*2.))[None,:]
    for i in range(int(h*.484),h,92):
        j=min(i+92,h)
        el=((np.arange(i,j,dtype=F32)[:,None]+.5)/h-.5)*pi
        x,y,z=np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)
        rgb=evaluate(x,y,z,keys,luts)
        for v,out in zip(rgb,arrays):
            assert np.all(np.isfinite(v))
            out[i:j,:,:3]=np.maximum(v,0.)
    return arrays

def pack(w,keys=None):
    import bpy
    if keys is None:keys=range(len(PRESETS))
    arrays=bake(w,keys)
    result=[]
    for k,arr in zip(keys,arrays):
        im=bpy.data.images.new(NAMES[k],width=w,height=w//2,float_buffer=True,alpha=True)
        im.pixels.foreach_set(arr.ravel())
        im.update()
        im.file_format='OPEN_EXR'
        im.pack()
        result.append(im)
    return result
