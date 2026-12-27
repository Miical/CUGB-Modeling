"""Base grading, road markings and sidewalk hardware."""
from core import *
import materials
surface=json.loads((DATA/'surface.json').read_text())
roads={i:(w,p) for i,w,p in surface['lines']}

def sheet(key,z,m,depth=0):
    for pts,tri,loops in surface['meshes'][key]:
        if not tri: continue
        v=[(x,y,z) for x,y in pts];f=tri[:]
        if depth:
            n=len(pts);v+=[(x,y,z-depth) for x,y in pts]
            s=0
            for e in loops:
                for i in range(s,e):
                    j=i+1 if i<e-1 else s
                    f.append((i,j,j+n,i+n))
                s=e
        mesh(v,f,m)
def along(j,coord,offset=0,dim=None):
    p=roads[j][1]
    if dim is None:dim=int(abs(p[0][0]-p[-1][0])<abs(p[0][1]-p[-1][1]))
    for a,b in zip(p,p[1:]):
        if min(a[dim],b[dim])<=coord<=max(a[dim],b[dim]):
            t=(coord-a[dim])/(b[dim]-a[dim] or .001)
            return (mix(a[0],b[0],t)+dim*offset,mix(a[1],b[1],t)+(1-dim)*offset,
                    atan2(b[1]-a[1],b[0]-a[0]))
    raise ValueError((j,coord,p[0],p[-1]))
def positions(j,step,start=0,stop=0,offset=0):
    w,p=roads[j]
    length=sum(hypot(r[0]-q[0],r[1]-q[1]) for q,r in zip(p,p[1:]))
    s=start;l=0
    for q,r in zip(p,p[1:]):
        a=atan2(r[1]-q[1],r[0]-q[0]);d=hypot(r[0]-q[0],r[1]-q[1])
        while s<=min(length-stop,l+d):
            yield (*off(*q,a,s-l,offset),a)
            s+=step
        l+=d
def hatch(x,y,a,w,d,m='斑马线白',z=.027):
    p=[(*off(x,y,a,w*s*.5,d*t*.5),z) for s,t in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    face(p,m)
def crosswalk(x,y,a,L,W=3.9,n=None,stop=1):
    n=n or max(5,round(L/.931))
    for i in range(n):
        hatch(*off(x,y,a,0,L*((i+.5)/n-.5)),a,W,L/n*.48,'斑马线白',.0283)
    if stop:
        hatch(*off(x,y,a,-stop*(W/2+1.272),-stop*L/4),a,.345,L*.48,'斑马线白',.0293)
def manhole():
    pole(0,0,0,.013,.366,'旧铁',24)
    pole(0,0,.004,.012,.317,'铁盖',24)
    arc(0,0,.017,.279,.011,'铁艺',n=28)
    for i in range(-5,6):
        for j in range(-5,6):
            if 2<i*i+j*j<30:
                box(i*.047,j*.047,.017,.026,.007,.004,'旧铁',(i+j)%2*pi/2)
    for i in [-1,1]:hatch(i*.302,0,0,.018,.061,'玄',.018)
    return flush('球墨铸铁检修盖',asset=True)
def drain():
    box(0,0,0,.589,.364,.016,'铁盖')
    box(0,0,.01,.515,.319,.01,'碳黑')
    for i in range(10):
        box(.051*i-.229,0,.017,.021,.342,.009,'旧铁')
    box(0,0,.017,.548,.026,.015,'旧铁')
    return flush('雨水箅',asset=True)

def markings():
    for x in range(-389,393,10):
        if min(abs(x-q) for q in (-326,-286,-238,-216,-93,-77,-30,49,90,180,276,287))<4.12 or min(abs(x-q) for q in (-209,-84,55,174,268))<3.1 or -5<x<30:continue
        xx,yy,a=along(302,x)
        hatch(xx,yy,a,4.037,.152,'道黄')
    for y1,y2 in [(-265,-38.5),(-18.5,43),(53,108.03),(131.17,165.6)]:
        for k in [-1,1]:
            for dx,d,col in [(.183,.151,'道黄'),(.579,.168,'斑马线白'),(5.062,.119,'斑马线白')]:
                start=along(177,y1,k*dx)[:2]
                for y in [t for t in [-158,-104,48,52,114,120] if y1<t<y2]+[y2]:
                    end=along(177,y,dx*k)[:2];strip(*start,*end,.0247,d,.005,col)
                    start=end
    for x,a in [(-.5,1),(26.68,-1)]:crosswalk(x,-28.585,0,9.21,4.12,10,a)
    for y,s in [(-36,1),(-21,-1),(54.751,0),(128,0),(168,1)]:
        x=along(177,y)[0];crosswalk(x,y,pi/2,15.02,3.61,17,s)
    for x in [-209,-84,55,174,268]:
        crosswalk(x,along(302,x)[1],0,9.27,3.15,10,0)
    for y in [-186,161]:
        p=along(177,y)
        for n in range(17):
            hatch(p[0]+.86*(n-8),p[1],0,.75,.325,'玄',.039)
            hatch(p[0]+.86*(n-8),p[1],0,.577,.278,'道黄' if n%2 else '烟',.041)
    for x in [-58,-42,42,167,253,315]:
        xx,yy,a=along(302,x)
        for s in (-1,1):
            # Four small projected reflective cat's eyes.
            for i in range(4):slab(*off(xx,yy,a,-1+i*.647,4.45*s),.047,.089,.106,.023,'金黄',a)
    flush('摇篮路 · 中北路 · 中线与斑马线')
    # Only the main city roads get longitudinal stripes.
    for j,(w,p) in roads.items():
        typ=ways[j][1].get('highway')
        if typ not in ('primary','secondary','tertiary','trunk'): continue
        n=round(w/3.4)
        for i in range(1,n):
            for x,y,a in positions(j,7.5,3,3,w*(i/n-.5)):
                if 392<x<466 and 183<y<222:continue
                if -671<x<-642 and 187<y<216:continue
                if 190<y<218 and (-415<x<-391 or 5<x<29 or 220<x<235):continue
                if 404<x<465 and min(abs(y-y0) for y0 in (-248.263,161.381))<4.276:continue
                if -1080<x<960 and -790<y<735:
                    hatch(x,y,a,3.25,.156,'停车线',.0272+.00001*(j%19))
    flush('学院路与成府路 · 车道标线')
def build():
    seed('街道')
    for n,k,r,h in [('斑马线白','f1eedd',.638,0),('道黄','e6b147',.58,0),('旧铁','534c43',.61,.67),('铁盖','71675b',.64,.52)]:
        materials.mat(n,k,r,h)
    collection('00 · 地形与街道/道路与铺地')
    slab(0,0,-.105,13500,13500,.82,'林阴');slab(-40,-28,-.066,4436,3385,.067,'苔')
    slab(-42,-30,-.028,2121,1646,.065,'草地底' if '草地底' in mats else '地被')
    extrude(boundary,-.04,.052,'短草')
    flush('学院路校区 · 地块')
    with place('路网 · 机动车道与人行道'):
        for k,h,m,t,name in [('court',.018,'灰面',0,'家属区 · 院落'),
                      ('asphalt',.023,'道路',.058,'主次干道'),
                      ('walk',.098,'通砖',.135,'通铺步道'),
                      ('curb',.115,'水泥',.129,'道路边石'),
                      ('yellow',.026,'道黄',0,'黄色缘线'),
                      ('renewal',.04,'种植土',.06,'西北区改造 · 场地')]:
            sheet(k,h,m,t);flush(name)
    collection('00 · 地形与街道/路面划线')
    markings()
    collection('00 · 地形与街道/排水与检修')
    h=manhole();d=drain()
    put(h,(18.217,127.413,.0226),.348)
    for j in [302,177,452,453,455,626,692,627,449,689,691]:
        w,p=roads[j]
        for side in (-1,1):
            for x,y,a in positions(j,26.13,u(3,18),3,side*(w/2-.48)):
                put(d,(x,y,.0271),a)
        for x,y,a in positions(j,34.72,8.74,3,.242*w):
            put(h,(x,y,.0225),a)
