"""Cool rain clearance under the first low sunlight, kg/km coefficients like atmosphere.py."""
import numpy as np,math
from pathlib import Path
import atmosphere as at
from atmosphere import fade,mix,ray,F32
def tone(x,y,z,P,raw):
    ca,lit,soft,shelf=raw[:,:,0],raw[:,:,1],raw[:,:,2],raw[:,:,3]
    sx,sy,sz=at.unit(124.,14.3)
    mu=np.clip(x*sx+y*sy+z*sz,-1.,1.)
    bright=np.maximum(0.,mu)
    away=np.maximum(0.,-mu)
    warm=bright**3
    sundog=bright**128
    near=bright**24
    horizon=np.exp(-z*8.7)
    # Keep aerial perspective between distant grey decks. On the side opposite
    # the sun below the retreating cloud, a pink band above the mountains.
    trace=np.exp(-((z-.063)*10.68)**2)
    height=fade((z-.011)*5.422)
    zenith=fade(z*2.72)
    glow=away**4*np.exp(-((z-.087)*8.37)**2)
    cir,veil,b=at.sheet(x,y,z,np.random.default_rng(314779).random((512,512),dtype=F32))
    tail=cir*.214+veil*.119
    rawsky=list(ray(0,mu,z,P))
    fall=np.maximum(0.,1.-mu)
    solar=fade((.000026-fall)*72166)+.14*np.exp(-fall*2665.)
    for i,s in enumerate(rawsky):
        floor=(.019,.084,.217)[i]+horizon*(.257,.184,.209)[i]
        # Mostly blue still in the zenith, first warmth at the lower edge.
        air=s*(.636,.944,1.224)[i]+floor
        air+=glow*(.57,.126,.057)[i]+trace*(.312,.104,.092)[i]
        air+=warm*(.687,.312,.043)[i]+sundog*(4.836,2.678,1.023)[i]
        thin=(1.986,1.178,.889)[i]*(1.+.742*b+.472*warm+.375*near)
        base=mix(air,thin,tail)
        # Weakly directional sky, warm direct scattering and higher orders.
        ambient=(.157,.317,.583)[i]*shelf*(1.+.328*near)
        second=(.829,.438,.271)[i]*soft
        key=(3.222,1.628,.635)[i]*(1.+.443*away+.561*warm+.718*near+2.573*sundog)
        body=ambient+(second+key*lit)
        # Lose contrast towards the hori­zon and maintain the clear-air aureole.
        amount=fade((z-.019)*11.87)*(.811+.189*height)
        sky=base*(1.-amount*ca)+amount*body
        sky+=solar*(32.,22.976,14.292)[i]*(1.-.969*ca)
        yield np.maximum(0.,sky).astype(F32)
def build(data):
    h,w,d=data.shape
    old=at.PRESETS
    at.PRESETS=((124.,14.3,.01391,(15.623,15.2,15.27)),)+at.PRESETS[1:]
    P=at.make_lut(0,at.store_columns())
    at.PRESETS=old
    out=np.empty((2*h,w,4),F32);out[:,:,:3]=(.197,.179,.16);out[:,:,3]=1.
    az=((.5-(.5+np.arange(w,dtype=F32))/w)*(math.pi*2.))[None,:]
    for j in range(0,h,52):
        n=min(j+52,h)
        el=(np.arange(j,n,dtype=F32)[:,None]+.5)*2*math.pi/w
        x,y,z=np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)
        out[h+j:h+n,:,:3]=np.stack(list(tone(x,y,z,P,data[j:n].astype(F32))),axis=-1)
    return out
def read(path):
    d=np.fromfile(path,dtype=np.float32);w=int(len(d)**.5)
    return d.reshape(w//4,w,4)
def pack(path):
    import bpy
    a=build(np.load(str(path))['cloud'])
    h,w,_=a.shape
    im=bpy.data.images.new('雨过 · 层积云',width=w,height=h,float_buffer=True,alpha=True)
    im.pixels.foreach_set(a.ravel());im.update();im.file_format='OPEN_EXR';im.pack()
    return im
