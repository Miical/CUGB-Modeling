"""Optional offline clipping. Both sources stay in their own files.

python city_prep.py INPUT_DIRECTORY
INPUT_DIRECTORY/region.osm.pbf and glo/{2292,2350}*.zip are external.
All data needed in Blender are already in ../data. See docs/AUDIT.md.
"""
import gzip, json, math, struct, sys, zipfile
from pathlib import Path
from collections import Counter
import numpy as np
import shapely
from shapely.geometry import Polygon,box,LineString
from shapely.geometry.polygon import orient
D=Path(__file__).resolve().parents[1]/'data'
inner=box(-1065,-799,965,749)
outer=box(-8090,-7930,8070,7950)
def project(lon,lat):
    x=(lon-116.342)*85400;y=(lat-39.99)*111035
    return round(.99939*x+.0349*y,2),round(.99939*y-.0349*x,2)
def save(name,d):
    file=D/(name+'.json.gz')
    file.write_bytes(gzip.compress(json.dumps(d,separators=(',',':'),ensure_ascii=False).encode(),8,mtime=0))
    print(file.name, file.stat().st_size,flush=True)

def extract_pbf(src):
    import osmium
    class Cut(osmium.SimpleHandler):
        def __init__(self):
            super().__init__()
            self.features=[]
        def way(self,w):
            if len(w.nodes)<2:return
            t=w.tags
            cat=next((typ for typ in ('building','highway','railway','water','waterway','landuse','natural','leisure','amenity') if typ in t),None)
            if not cat:return
            to=w.nodes[0].location
            if not to.valid() or not(116.237<to.lon<116.448 and 39.907<to.lat<40.075):return
            if cat=='highway' and t[cat] in ('footway','path','steps','construction','cycleway','proposed','platform','sidewalk','pedestrian'):return
            if cat=='railway' and t[cat] not in ('rail','subway','light_rail'):return
            if cat=='railway' and (t.get('tunnel')=='yes' or t.get('layer','0').startswith('-')):return
            if cat=='amenity' and t[cat] not in ('university','school','college','hospital','parking'):return
            if cat=='natural' and t[cat] not in ('water','wood','grassland'):return
            if cat=='leisure' and t[cat] not in ('park','pitch','track','stadium','sports_centre','garden'):return
            if cat=='landuse' and t[cat] not in ('forest','farmland','grass','residential','commercial','industrial','military','construction'):return
            out=[]
            for e in w.nodes:
                if not e.location.valid():return
                out.append(project(e.location.lon,e.location.lat))
            lo=math.hypot(*out[0])
            if lo>7560 and cat=='building':return
            attributes={k:t[k] for k in ('building:levels','height','min_height','building:part','sport','levels','layer','bridge','tunnel','service','lanes') if k in t}
            self.features.append([w.id,cat,t[cat],attributes,out])
    c=Cut()
    c.apply_file(str(src/'region.osm.pbf'),locations=True)
    return c.features

def parts(s,typ='Polygon'):
    if s.is_empty:return
    if s.geom_type==typ:yield s
    elif hasattr(s,'geoms'):
        for t in s.geoms:yield from parts(t,typ)
def outline(s,t=.4):
    if not s.is_valid:s=s.buffer(0)
    if s.geom_type!='Polygon':s=max(parts(s),key=lambda p:p.area,default=None)
    if s is None or s.is_empty:return []
    return [(round(x,2),round(y,2))for x,y in orient(s.simplify(t),1).exterior.coords][:-1]
def num(s,default=0):
    try:return float(s)
    except (ValueError,TypeError):return default
def map_data(src):
    # The two OSM extracts overlap. Exclude near outlines by way id
    # instead of clipping the buildings themselves to a rectangle.
    site=json.loads((D/'site.json').read_text());sur=json.loads((D/'surface.json').read_text())
    already={int(site[str(j)][0])for j in sur['inside']+sur['outside']}
    build=[];roads=[];land=[];rail=[]
    widths={'motorway':15.6,'motorway_link':7.5,'primary':12.4,'secondary':8.25,'tertiary':8.3,
        'residential':5.85,'living_street':4.4,'service':4.4,'unclassified':7.05,
        'trunk':15,'trunk_link':6,'secondary_link':5.7,'primary_link':5.7,'tertiary_link':5.35}
    other=outer.difference(inner.buffer(-1.5))
    known=set()
    for i,cat,t,at,p in extract_pbf(src):
        r=math.hypot(*p[0])
        if cat=='building':
            if i in already or len(p)<4 or p[0]!=p[-1] or t in ('roof','construction','ruins','no','demolished','greenhouse'):continue
            s=Polygon(p)
            if s.area<32+.013*r:continue
            if inner.contains(s.centroid):continue
            lev=num(at.get('building:levels',at.get('levels')))
            h=num(str(at.get('height','')).rstrip('m '))
            if h>332:h=0
            k=tuple(round(v,1) for v in s.bounds)
            if k in known:continue
            known.add(k)
            pts=outline(s,min(1.75,.123+r/4345))
            if len(pts)>2:build.append([i,t,lev,h,pts])
        elif cat in ('highway','railway','waterway'):
            if r>5700 and t in ('service','residential','living_street'):continue
            if at.get('tunnel')=='yes' or num(at.get('layer'))<0:continue
            s=LineString(p)
            if cat=='railway':
                if r<5010 and (t=='rail' or at.get('bridge') or num(at.get('layer'))>0):
                    rail.append([i,t,int(num(at.get('layer'))),p])
                continue
            if cat=='highway' and t not in widths:continue
            if cat=='waterway':
                if t not in ('canal','river','stream'):continue
                w={'canal':14,'river':22,'stream':6}[t];t='water'
            else:
                w=widths[t]
                if w>=8.25:w=max(w,min(30,3.48*num(at.get('lanes'))))
            for seg in parts(s.intersection(other),'LineString'):
                if seg.length<.2:continue
                q=[[round(x,2),round(y,2)]for x,y in seg.simplify(.64).coords]
                roads.append([i,t,round(w,2),int(num(at.get('layer'))),q])
        elif cat in ('water','natural','landuse','leisure'):
            l='water' if cat=='water' else t
            if l not in ('park','garden','pitch','track','water','wood','grassland','forest','grass','construction','commercial','residential','industrial'):continue
            if len(p)<4 or p[0]!=p[-1]:continue
            s=Polygon(p).buffer(0)
            if s.area<300:continue
            mask=box(-658,-275,407,190) if l in ('pitch','track') else inner
            for seg in parts(s.intersection(outer).difference(mask)):
                if seg.area<300 or seg.interiors:continue
                q=outline(seg,1.21)
                if len(q)>2:land.append([i,l,q])
    print('OSM buildings, roads, land, rails',len(build),len(roads),len(land),len(rail),flush=True)
    save('osmbj',dict(blocks=build,roads=roads,land=land,rail=rail))

def layer(src,id):
    """Clip the CC BY files. Keep WGS84-ring order and a source row index.
    The first polygon part only is used for the distant silhouettes."""
    z=zipfile.ZipFile(next((src/'glo').glob(str(id)+'*.zip')))
    def fetch(ext):return z.read(next(t for t in z.namelist()if t.endswith('.'+ext)))
    shp,dbf,shx=map(fetch,('shp','dbf','shx'))
    assert dbf[8:12]==b'a\x001\x00' and dbf[64:70]==b'Height'
    offsets=np.frombuffer(shx,dtype='>i4',offset=100)[::2].astype('i8')*2
    xs=np.frombuffer(shp,dtype='u1')
    xs=np.lib.stride_tricks.as_strided(xs[12:20].view('<d'),shape=((len(shp)-12)//4-8,4),strides=(4,8))
    x,y,X,Y=xs[offsets//4].T
    select=(x<116.4315)&(y<40.060)&(X>116.253)&(Y>39.92)
    out=[]
    for j in np.flatnonzero(select):
        q=int(offsets[j]);tp=struct.unpack_from('<I',shp,q+8)[0]
        if tp!=5:continue
        nparts,n=struct.unpack_from('<II',shp,q+44)
        if nparts>1:n=struct.unpack_from('<I',shp,q+56)[0]
        if n<4:continue
        tag=97+49*int(j)
        h=float(dbf[tag+25:tag+49])
        if not 0<h<182:continue
        loc=struct.unpack_from('<'+'dd'*n,shp,q+52+4*nparts)
        pts=[project(lon,lat)for lon,lat in zip(loc[::2],loc[1::2])]
        r=math.hypot(*pts[0])
        if r>7540:continue
        if -653<pts[0][0]<413 and -278<pts[0][1]<195:continue
        s=Polygon(pts)
        if s.area<71+.024*r:continue
        ring=outline(s,.80+r/4235)
        if len(ring)>2:out.append([int(j),round(h,1),ring])
    print('3D-GloBFP',id,len(out),flush=True)
    return out
if __name__=='__main__':
    source=Path(sys.argv[1])
    if 'no-osm' not in sys.argv:map_data(source)
    if 'no-glo' not in sys.argv:save('globfp',{i:layer(source,i) for i in (2292,2350)})
