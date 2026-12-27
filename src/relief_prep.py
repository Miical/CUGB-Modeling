"""Optional offline reduction of four public Skadi SRTM files (NumPy).

Input folder contains N{39,40}E{115,116}.hgt, 1 arcsecond, BE int16,
3601×3601 samples. No downloads occur during a Blender build.
"""
import argparse,gzip,json
from pathlib import Path
import numpy as np
from math import pi
def run(source,output):
    centre=(116.342,39.99)
    def tile(n,e):
        p=source/f'N{n}E{e}.hgt'
        a=np.memmap(p,mode='r',dtype='>i2',shape=(3601,3601))
        return a[:-1,:-1]
    d=np.block([[tile(n,e) for e in [115,116]]for n in [40,39]])
    # Polar sampling keeps angular edge detail and decimates the flat plain.
    rings,n=158,1856
    radius=np.linspace(6250,54100,rings)
    theta=np.arange(n)*2*pi/n+np.deg2rad(2.)
    x=radius[:,None]*np.cos(theta)
    y=radius[:,None]*np.sin(theta)
    lat=centre[1]+y/111035
    lon=centre[0]+x/(111320*np.cos(np.deg2rad(lat)))
    col=np.rint((lon-115)*3600).astype(int)
    row=np.rint((41-lat)*3600).astype(int)
    assert min(col.min(),row.min())>=0 and max(col.max(),row.max())<7200
    # Surface height is relative to a local sample, with a curvature drop.
    centre_z=np.median(d[3629:3643,4826:4837])
    h=d[row,col].astype(np.float32)
    h[h<-420]=centre_z
    z=h-centre_z-radius[:,None]**2/(2*7.4e6)
    z=np.minimum(z, np.maximum(32.,(radius[:,None]-6750)*.312))
    p={'origin':centre,'reduced_dsm_m':float(centre_z),'sectors':n,
       'radii':np.round(radius,2).tolist(),'z':np.rint(z).astype(int).tolist()}
    payload=json.dumps(p,separators=(',',':')).encode()
    output.write_bytes(gzip.compress(payload,mtime=0))
    print('relative to',centre_z,'height range',int(z.min()),int(z.max()),'m, bytes',output.stat().st_size)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('folder',type=Path)
    ap.add_argument('--out',type=Path,default=Path(__file__).resolve().parents[1]/'data'/'relief.json.gz')
    opt=ap.parse_args()
    run(opt.folder,opt.out)
