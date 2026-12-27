"""Light and moisture over the ungraded Blender RGB renders.

The auxiliary pass is tied to the campus geometry, time and sun of the
camera. Atmospheric terms are scalar. Detail cleanup on shots 13, 27 and 37
uses only nearby samples and caps the original channel spread. White balance and
the lighting baked into building surfaces remain those of the source frame.
Shot 58 also diffuses distant detail in the low horizon haze.
No automatic exposure, RGB curves, tint or cross-frame filtering.
"""
from pathlib import Path
from functools import lru_cache
from dataclasses import dataclass,replace
import sys,ctypes as ct,json,zlib,hashlib
import numpy as np
import cv2
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from itinerary import takes
cv2.setNumThreads(1)

@dataclass(frozen=True)
class Weather:
    title:str
    # Coefficients of low moisture, distance veil, extent of cloud,
    # direct light through cloud, lens diffusion, and chroma retention.
    mist:float
    distance:float
    overcast:float
    sun:float
    soft:float
    retain:float

leaf    =Weather('清晨 · 檐下晨露',0.,0.,0.,0.,.032,.936)
early   =Weather('清晨 · 低云放晴',.34,.114,.21,.114,.051,.922)
rain    =Weather('阵雨过后 · 低层水汽',.476,.116,.255,.103,.059,.94)
avenue  =Weather('梧桐 · 晴隙',.283,.128,.224,.112,.036,.948)
noon    =Weather('午后 · 积云投影',.228,.126,.304,.147,.023,.948)
covered =Weather('庭院 · 云下',.146,.118,.283,.104,.039,.951)
lab     =Weather('室内 · 北窗',0.,0.,0.,0.,.022,.974)
optics  =Weather('镜下 · 干涉色',0.,0.,0.,0.,0.,1.)
pond    =Weather('淼园 · 水边的风',.243,.121,.114,.068,.037,.94)
grove   =Weather('竹林 · 疏影',.368,.095,.165,.095,.046,.934)
sport   =Weather('球场 · 高云',.165,.101,.125,.069,.021,.95)
plaza   =Weather('秋时 · 云间的日光',.28,.102,.269,.143,.041,.941)
brick   =Weather('下午 · 树后',.233,.111,.161,.077,.029,.931)
city    =Weather('午后 · 云掠过街区',.052,.048,.31,.26,.009,.963)
autumn  =Weather('傍晚 · 屋檐斜照',.35,.119,.183,.109,.051,.949)
cirrus  =Weather('傍晚 · 转向西山',.345,.138,.254,.128,.043,.946)
climb   =Weather('岩壁 · 背阴面',0.,0.,0.,0.,.023,.957)
sundown =Weather('日落 · 亮灯',.126,.083,.116,.036,.035,.946)
night   =Weather('夜 · 馆前灯雾',.026,.031,0.,0.,.041,.967)
book    =Weather('灯下 · 银杏',0.,0.,0.,0.,.023,.97)
hill    =Weather('暮色 · 远山',.038,.043,.044,.0,.019,.964)
palette={}
def use(a,b,preset,**kw):
    for i in range(a,b+1):palette[i]=replace(preset,**kw)
use(1,2,leaf)
use(3,4,early)
use(5,7,rain)
use(8,8,rain,mist=.258,distance=.092)
use(9,12,early)
use(13,13,rain,mist=.348)
use(14,16,avenue)
use(17,19,covered)
use(20,21,noon)
use(22,24,lab)
use(25,25,optics)
use(26,26,pond)
use(27,27,noon)
use(28,28,grove)
use(29,31,noon)
use(32,35,sport)
use(36,37,avenue)
use(38,39,plaza)
use(40,40,lab)
use(41,42,brick)
use(43,43,book)
use(44,44,city)
use(45,45,noon)
use(46,49,brick)
# The screen-filling line of white linen catches cloud shadow while
# the lighter end of the courtyard is still in raking afternoon sun.
use(48,48,brick,overcast=.302,retain=.923,sun=.048,distance=.091)
use(50,51,covered,mist=.212,overcast=.146)
use(52,53,brick)
use(54,57,autumn)
use(58,58,cirrus)
use(59,60,climb)
use(61,63,sundown)
use(64,65,night)
use(66,66,book)
use(67,67,hill)
assert set(palette)==set(range(1,len(takes)+1))
def ramp(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)
def phase(a,b,t):
    t=max(0.,min(1.,(t-a)/(b-a)))
    return t*t*(3.-2.*t)
def morph(a,b,t):
    return replace(b,**{k:getattr(a,k)+(v-getattr(a,k))*t for k,v in vars(b).items() if k!='title'})
def look(i,f):
    if i<=4:return morph(leaf,early,phase(103,188,f))
    if i==58:return morph(cirrus,climb,phase(4756,4834,f))
    if i==67:
        t=phase(5700,5858,f)
        return replace(hill,mist=hill.mist*(1.-t),distance=hill.distance*(1.-t),overcast=hill.overcast*(1.-t))
    return palette[i]
OMIT={1,2,3,22,23,24,25,33,34,36,40,43,59,60,66}
@lru_cache(maxsize=2)
def engine(path):
    obj=ct.CDLL(str(Path(path).resolve()))
    obj.develop.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,ct.c_void_p,ct.c_void_p]
    obj.develop.restype=None
    return obj
@lru_cache(maxsize=8)
def manifest(folder,i):
    j=json.loads((folder/f'{i:03}.json').read_text())
    assert j['shot']==i and j['code']==takes[i-1].code and (j['width'],j['height'])==(416,234)
    return dict(j['frames'])
def read(folder,i,f):
    raw=(folder/f'{f:04}.air').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==manifest(folder,i)[f]
    return np.frombuffer(zlib.decompress(raw),np.uint8).reshape(234,416,4).astype('f')/255.
def blur(a,n):
    return cv2.GaussianBlur(a,(0,0),n)
def skyline(air):
    # A 416-wide depth sample can miss a thin conductor on alternate
    # frames. Do not let the hit open a hole in the sky shadow ten pixels
    # wide. Estimate only the illumination behind unresolved silhouettes.
    # Their actual edges and highlights are preserved in the beauty frame.
    med=cv2.medianBlur(air,5)
    use=ramp((med[:,:,2]-.87)*13.)*ramp((med[:,:,2]-air[:,:,2]-.02)*9.)
    return air+(med-air)*use[:,:,None]
def protect(dst,img,iy,ix,q):
    a=dst[iy,ix].astype('f')
    limit=np.minimum(np.ptp(img[iy,ix],axis=1),np.ptp(a,axis=1))
    factor=np.minimum(1.,limit/np.maximum(np.ptp(q,axis=1),.001))
    neutral=q@np.float32([.2126,.7152,.0722])
    fixed=np.rint(neutral[:,None]+(q-neutral[:,None])*factor[:,None])
    dst[iy,ix]=np.minimum(fixed,fixed.min(1)[:,None]+limit[:,None]).astype(np.uint8)
def stipple(dst,img,mass,i):
    # Small, isolated dark samples in the out-of-focus patch of sunlit
    # vapour below the trees. Protect texture and the silhouette, and
    # never extend either the local or original pixel's channel range.
    med=cv2.medianBlur(dst,5)
    y=cv2.cvtColor(med,cv2.COLOR_RGB2GRAY)
    span=cv2.subtract(cv2.dilate(y,None),cv2.erode(y,None))
    fog=cv2.resize(blur(ramp((mass-.18)*3.72),2.4),dst.shape[1::-1])
    if i==13:
        # In transmitted morning light use neighbouring samples in the
        # same thin layer of mist. Leave geometry and lettering in focus.
        impulse=cv2.subtract(y,cv2.cvtColor(dst,cv2.COLOR_RGB2GRAY))
        rough=((impulse>=6)&(span<11)).astype('f')
        density=blur(cv2.boxFilter(rough,cv2.CV_32F,(19,19)),3.5)
        grain=ramp((density-.019)*14.)
        weight=fog*grain*(1.-ramp((span.astype('f')-3.)*.07))
        iy,ix=np.nonzero(weight>.04)
        if not len(iy):return
        smooth=cv2.bilateralFilter(dst,7,56.,1.63)
        a=dst[iy,ix].astype('f')
        q=a+.794*weight[iy,ix,None]*(smooth[iy,ix]-a)
        protect(dst,img,iy,ix,q)
        return
    r,g,b=cv2.split(cv2.subtract(med,dst))
    mask=(span<12)&(b>11)&(g>6)&(r>3)&(b>cv2.add(r,3))&(g<52)&(b<82)
    density=cv2.boxFilter(mask.astype('f'),cv2.CV_32F,(23,23))
    iy,ix=np.nonzero(mask & (density>.009))
    if not len(iy):return
    weight=ramp((density[iy,ix]-.009)*42.)*ramp((15.-span[iy,ix])*.18)*fog[iy,ix]
    a=dst[iy,ix].astype('f')
    q=a+weight[:,None]*(med[iy,ix]-a)
    protect(dst,img,iy,ix,q)
def leaves(dst,img,sky,f):
    # Isolated sub-pixel highlights as the nearest blurred fronds cross
    # the sky. No temporal blending of the scene or its moving leaves.
    m=cv2.medianBlur(dst,3)
    y=cv2.cvtColor(m,cv2.COLOR_RGB2GRAY)
    value=cv2.cvtColor(dst,cv2.COLOR_RGB2GRAY)
    e=cv2.subtract(value,y)
    s=cv2.subtract(cv2.dilate(y,None),cv2.erode(y,None))
    a=cv2.resize(blur(sky,3.8),dst.shape[1::-1])
    iy,ix=np.nonzero((e>14)&(s<24)&(a>.54))
    w=ramp((e[iy,ix].astype('f')-14.)*.115)*ramp((a[iy,ix]-.54)*3.9)
    origin=dst[iy,ix].astype('f')
    protect(dst,img,iy,ix,origin+(1.-phase(2020,2027,f))*w[:,None]*(m[iy,ix]-origin))
Y,X=np.mgrid[0:234,0:416].astype('f')
X=(X+.5)/416.;Y=(Y+.5)/234.
# Easting, northing, half-width, strength, metres/sec of the cloud edge.
# Build a broad broken strip of sunlight across each group of buildings.
# The 29-31 sequence shares one cloud. The gust crosses the south fields
# while the camera is over the roof, and follows the climb back into shade.
breaks={
  4:(218,-100,119,.24,2.6), 9:(305,-147,36,.17,1.1),10:(306,-147,36,.21,1.1),
  11:(366,-68,30,.24,2.),12:(358,-65,30,.29,2.),
  16:(276,50,46,.36,2.8), 20:(246,140,37,.322,-2.),
  27:(193,91,46,.36,2.),
  29:(303,-234,53,.37,2.),30:(307,-232,53,.4,2.),31:(311,-228,53,.44,2.),
  38:(139,25,29,.49,2.7),39:(143,23,29,.32,2.7),
  44:(-119,-86,230,.4,7.),45:(298,123,53,.39,-2.7),
  46:(27,115,53,.264,-2.), 47:(24,67,40,.29,-2.), 48:(-48,96,20,.35,2.),
  49:(-38,68,46,.38,-2.2),54:(-276,13,38,.29,2.),
  55:(-178,-114,67,.44,-3.6),
  57:(-136,-67,51,.28,3.6),58:(124,-91,104,.38,6.8),
  61:(128,-227,86,.29,3.2),63:(161,-213,106,.24,2.1)}
@lru_cache(maxsize=5)
def camera(folder,i):
    rays=json.loads((folder/f'{i:03}-rays.json').read_text())
    sun=json.loads((folder/f'{i:03}.json').read_text())['direction']
    return rays,sun
def cloud(folder,i,f,d,low):
    cx,cy,width,amount,speed=breaks[i]
    t=takes[i-1]
    tau=(f-(t.end+t.start)*.5)/24.
    records,(sx,sy,sz)=camera(folder,i)
    point,axis,horiz,vert=np.asarray(records[str(f)],'f')
    rx,ry,rz=[v+h*((X-.5)*416.)+u*((.5-Y)*234.) for v,h,u in zip(axis,horiz,vert)]
    # Finite-distance estimates of the hit on static architecture. Take
    # the shadow coordinates perpendicular to the light direction, so
    # the same cloud continues over the complete height of an elevation.
    hit=(108.*d/(1.-np.minimum(d,.955)))/np.sqrt(rx*rx+ry*ry+rz*rz)
    if i==44:
        # At a height of 700–850 m, use a continuous roof plane for
        # this broad shadow. The ground footprint of a cloud must not
        # step in 8-bit depth increments over the flat sports grounds.
        hit=(point[2]-13.)/np.maximum(-rz,.074)
    nx=(point[0]-cx+hit*rx)/width
    ny=(point[1]-cy+hit*ry)/width
    z=(point[2]+hit*rz-17.)/width
    across=(ny*sx-nx*sy)/(sx*sx+sy*sy)**.5-tau*speed/width
    along=(nx*sx+ny*sy)*sz-z*(sx*sx+sy*sy)
    ripple=.203*np.sin(1.56*along+.672*across)+.116*np.sin(2.93*across-2.72*along)
    ripple+=.086*np.sin(5.*along-.78*across)+.032*np.sin(11.21*across+7.3*along)
    r=np.abs(across+ripple+.124*along)
    opening=(1.-ramp((r-.226)*.85))*(1.-.77*ramp((abs(along)-.45)*.365))
    opening+=.55*np.exp(-1.3*(r-3.6)**2)
    # Modulate incident sunlight. Openings light faces all the way down a
    # facade and move in metres/second. Soften the penumbra, including the
    # region where fine moving branches meet the roof.
    return blur(np.minimum(1.,opening),1.96),amount/.36

def far_air(dst,img,folder,i,f,d):
    # A thin layer of haze near the apparent horizon of the low plain.
    # In the turn away from the mountains the view crosses a very long
    # path at almost zero elevation. Diffuse fine distant structure
    # through that air, weighting by static depth so foreground roofs,
    # lights and trees do not smear into the distance.
    rays,_=camera(folder,i)
    o,axis,right,up=np.asarray(rays[str(f)],'f')
    high=phase(54.,101.,float(o[2]))
    if not high:return
    rx,ry,rz=[a+b*((X-.5)*416.)+c*((.5-Y)*234.) for a,b,c in zip(axis,right,up)]
    # Below a steep horizon line the angle is negative. The centre
    # follows the camera height relative to a 16 km sight line.
    el=rz/np.sqrt(rx*rx+ry*ry+rz*rz)
    mid=(o[2]+13.)/16000.
    aperture=1.-ramp((np.abs(el+mid)-.001)*61.)
    extent=blur(ramp((d-.947)*48.),1.21)
    band=1.-ramp((np.abs(el+mid)-.024)*35.)
    weight=extent*band*high
    size=dst.shape[1::-1]
    alpha=cv2.resize(weight,size)
    iy,ix=np.nonzero(alpha>.006)
    if not len(iy):return
    end=min(len(dst),int(iy.max())+42)
    # Use the same scattering kernel for all channels, per frame.
    m=cv2.resize(extent,size)[:end]
    rgb=dst[:end].astype('f')
    k=size[0]*.00203
    nearby=blur(rgb*m[:,:,None],k)
    nearby/=np.maximum(.0001,blur(m,k))[:,:,None]
    fine=blur(rgb,1.39)
    core=cv2.resize(aperture,size)[iy,ix,None]
    scattered=fine[iy,ix]+(nearby[iy,ix]-fine[iy,ix])*.87*core
    edge=scattered-rgb[iy,ix]
    q=rgb[iy,ix]+edge*(.71+.195*core)*alpha[iy,ix,None]
    protect(dst,img,iy,ix,q)

def expose(img,folder,i,f,lib):
    p=look(i,f)
    assert img.dtype==np.uint8 and img.flags.c_contiguous
    if i==25:return img.copy()
    h,w,_=img.shape
    sm=cv2.resize(img,(416,234),interpolation=cv2.INTER_AREA).astype('f')/255.
    l=cv2.transform(sm,np.float32([[.2126,.7152,.0722]]))
    low=blur(l,3.23)
    bright=ramp((l-.624)*2.86)**2
    # Tight, achromatic diffusion of the brightest sources only.
    bloom=p.soft*(.67*blur(bright,1.91)+.33*blur(bright,8.47))
    illumination=np.zeros_like(l)
    extinction=np.zeros_like(l)
    inscatter=np.zeros_like(l)
    if i not in OMIT:
        raw=read(folder,i,f)
        rim=i in (8,10,27,30,38,39,46)
        if rim:
            raw=skyline(raw)
        lit,mass,d,mu=cv2.split(blur(raw,1.12))
        lit*=lit;mass*=mass
        forward=mu**7
        fresnel=mu**24
        rise=phase(169,209,f) if i==4 else 1.
        sky=ramp((d-.86)*10.)
        above=ramp((d-.602)*2.61)
        dcloud=(1.-ramp((d-.783)*7.)) if i!=44 else 1.-.45*sky
        if rim:
            # Compute the cloud and sky coverage before smoothing the
            # silhouette. An averaged depth can invent a band of shadow
            # in open sky against a parapet.
            z=raw[:,:,2]
            sky=blur(ramp((z-.86)*10.),1.12)
            above=blur(ramp((z-.602)*2.61),1.12)
            dcloud=blur(1.-ramp((z-.783)*7.),1.12)
        wind=1.
        if i in breaks:
            gap,strength=cloud(folder,i,f,raw[:,:,2],low)
            if i==4:strength*=phase(188,237,f)
            if i==58:strength*=phase(4425,4501,f)*(1.-phase(4730,4806,f))
            # The overcast affects direct light most. Leave reflected
            # light in deep shade and the brightest sun/glass visible.
            direct=blur(ramp((low-.11)*2.43),1.91)
            cloud_depth=((1.-gap)*p.overcast-gap*.57*p.sun)*strength
            illumination-=cloud_depth*dcloud*(.295+.705*direct)
            wind=1.-.46*(1.-gap)*min(1.,strength)
        # Mist in shade is denser than clear air. Near the sun, the
        # illuminated part of the path contributes much more forward light.
        # Tall air columns seen down from the final reveal have little mass.
        field=p.mist*rise
        vol=field*mass*(.222+.173*forward)
        distance=p.distance*rise*ramp((d-.328)*1.82)*(1.-.89*sky)
        if rim:
            distance=p.distance*rise*blur(ramp((z-.328)*1.82)*(1.-.89*ramp((z-.86)*10.)),1.12)
        amount=vol+distance
        extinction+=amount
        inscatter+=.293*vol+distance*(.407+.111*forward)
        inscatter+=field*wind*lit*(.118+.384*forward+.205*fresnel)*(1.-.913*sky)
        # Less sky contrast in the vapour immediately around the light.
        # At right angles to the sun give overcast skies their upper weight.
        illumination-=rise*p.overcast*above*(.229-.202*forward)
        illumination-=field*(mass-lit)*.73
        # Soft fill falls off under the same bank of cloud as the ground.
        illumination-=rise*p.overcast*(1.-sky)*(.205-.145*wind)
        inscatter+=sky*rise*p.distance*.112*fresnel
        if i in (58,62,63):
            # Sidelight through a high veil of ice and cloud. Reduce the
            # contrast between gaps of blue sky and the shaded pink bands.
            # Forward-looking sunlight already diffuses the near-sun cloud.
            thickness={58:.24,62:.47,63:.315}[i]
            if i==58:thickness*=1.-phase(4756,4834,f)
            cirro=sky*thickness*(1.-.79*forward)
            extinction+=cirro
            inscatter+=cirro*(.514+.047*forward)

    if i in (22,23,24,40):
        # Spill from the teaching windows. Preserve the fluorescent lights.
        k=.159 if i==22 else .101 if i==40 else .077
        side=ramp((X+.23*Y-.48)*1.69)
        illumination+=k*(1.13*side-.88)
        bloom+=k*.082*side*ramp((low-.408)*2.02)
    if i in (26,28):
        # Skylight in the opening over the pond / under bamboo.
        under=1.-ramp((low-.162)*3.79)
        illumination-=.058*under
    values=cv2.merge((illumination,extinction,inscatter,bloom))
    fields=np.ascontiguousarray(cv2.resize(values,(w,h),interpolation=cv2.INTER_LINEAR),np.float32)
    knobs=np.array([p.retain],np.float32)
    dst=np.empty_like(img)
    engine(lib).develop(img.ctypes.data,dst.ctypes.data,w,h,fields.ctypes.data,knobs.ctypes.data)
    if i in (13,37):stipple(dst,img,mass,i)
    if i==58:far_air(dst,img,folder,i,f,raw[:,:,2])
    if i==27 and f<2027:leaves(dst,img,sky,f)
    return dst
