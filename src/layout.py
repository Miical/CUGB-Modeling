"""Optional offline preparation of continuous road sheets from data/site.json.

Already evaluated in data/surface.json for the Blender importer. The horizontal
snap is 2 mm. Course and width adjustments are artistic estimates in metres.
"""
import json
from pathlib import Path
from math import hypot
from random import Random
import numpy as np
from shapely import make_valid,set_precision,prepare,contains_xy
from shapely.ops import unary_union
from shapely.geometry import LineString,Polygon,box,Point
from mapbox_earcut import triangulate_float64

data=Path(__file__).resolve().parents[1]/'data'
ways={int(k):v for k,v in json.loads((data/'site.json').read_text()).items()}
uni=Polygon(ways[303][2]).buffer(0)
region=box(-1065,-799,965,749)
roads=[];paving=[];large=[];outside=[];streets=[];curb_masks=[]
# Keep east access around the gatehouse. Model the near end of the avenue
# independently of the outdated mapper's pedestrian loop inside the plinth.
adjust={
  449:[(276,-27.6),(284,-39),(303,-71),(311,-83),(344,-126),(349.7,-133.9),(349.7,-166.1),(312,-213),(292,-249),(280,-267)],
  1791:[(389,-141.2),(381,-137),(361,-137),(350,-137)],
  1792:[(389,-158.8),(381,-163),(361,-163),(350,-163)],
  689:[(311,-83),(310.5,-121),(310,-151),(311,-186),(312,-213)],
  451:[(286.3,20.96),(231.8,20.96),(231.8,120)],
  690:[(231.8,20.96),(180,20.96)],
  1067:[(303,-71),(321,-65),(364,-65)],
  1745:[(49.3,-28.5),(49.3,50.75)],
  760:[(284,-39),(268,-41),(263,-56),(263,-101),(261.2,-141),(263,-193),(268,-213)],
  691:[(231.8,119.8),(229.6,177.3),(229.6,200.6)],
}
widths={'path':1.6,'footway':1.87,'residential':5.8,'living_street':4.4,'service':4.4,
        'unclassified':7.05,'trunk':15,'primary':12.4,'secondary':8.25,'tertiary':8.3,
        'trunk_link':6,'secondary_link':5.7,'primary_link':5.7,'tertiary_link':5.35,'pedestrian':3.3,
        'cycleway':2.7,'steps':1.8,'construction':3.55}
byid={177:15.6,302:9.65,452:7.56,449:6.8,689:6.72,21:8.5,1791:6.32,1792:6.32,451:4.7,
      450:7.8,455:6.7,453:6.15,1745:4.3,690:4.3,1666:7.62,760:2.47,1067:4.62,691:6.7,1708:5.14,
      1706:8.9,626:6.7,627:6.0,1734:5.04,1735:5.04,692:6.7,625:5.65,787:5.28}
def line(points,width):
    return LineString(points).buffer(width/2,quad_segs=6)
for j,(oid,t,p) in ways.items():
    if j in (297,1793,1794,1795,1796,1076,1077):continue
    if len(p)<2 or 'highway' not in t:continue
    typ=t['highway'];pts=adjust.get(j,p)
    if typ not in widths:continue
    width=byid.get(j,widths[typ])
    surf=line(pts,width)
    if not region.intersects(surf):continue
    if typ in ('footway','path','steps','pedestrian'):paving.append(surf)
    else:
        roads.append(surf)
        if j in (302,177,452,449,691) or typ in ('trunk','secondary','primary','tertiary'):
            large.append(surf)
        if j in (302,177,452,691,626,627,21,692,453,455,625,787,1666,449,689):
            curb_masks.append(surf)
        if width>5.1:streets.append([j,width,pts])
# Connect to adjoining ways, round corners and preserve the central lawn.
for pts,w in [
    ([(305,-148),(305,-152)],6),
    ([(252,-260),(252,-266),(407,-268)],5.5),
    ([(398,-269),(397,-198),(397,-166)],4.8),
    ([(396,-132),(396,-26)],4.2),
    ([(347,-171),(353,-186),(353,-212),(395,-212)],4.85),
    ([(276,-214),(307,-214)],4.15),
    ([(340.36,20.96),(340.47,57.55),(337,69),(337,145),(326,145)],4.41),
    ([(286.1,20.96),(361,20.96),(390,21.15)],5.1),
    ([(231,119),(337,119)],4.92),
    ([(25,-263),(25,-49),(25,-28)],4.16),
    ([(286.2,14),(286.15,-30)],6.5),
    ([(49,-20),(91,-20)],4.16),
    ([(22,119),(86,119)],5.5),
    ([(17.2,180),(18,201.2)],13.1),
    ([(385,-26.6),(395,-26)],5.2),
    ([(-206,-268),(-200,-268),(13,-271)],4.42),
]:
    roads.append(line(pts,w))
roads.extend([box(349,-158.3,389.7,-141.7),box(300,-159.2,310.84,-140.8),box(298,-134,309.15,-129.4),box(298,-170.6,309.15,-166)])
# Pairs are (geometric envelope, finish). Parcel-specific built pavements.
for p,w in [
    ([(124,-26),(124,13)],3.4), ([(154,-26),(154,13)],3.4),
    ([(62,-33),(62,-62)],3.44), ([(245,-32),(245,-41)],3.4),
    ([(344,-76),(344,-64)],2.35),
    ([(232.441,-9),(232.441,-27)],4.22), ([(368.824,-8),(368.824,-28)],4.22),
    ([(300,-202),(313,-201)],3.72), ([(290,-208),(286,-192)],2.46),
    ([(242,118),(242,62),(239,46)],2.27),
    ([(283,54),(283,67)],4.4), ([(284,135),(284,116)],4.38),
    ([(158,53),(163,71)],2.45), ([(55,-38),(52,-178),(54,-223)],2.53),
]:
    paving.append(line(p,w))
building=[]
outside_buildings=[];inside_buildings=[]
for j,(oid,t,p) in ways.items():
    if not 'building' in t or len(p)<4 or p[0]!=p[-1]:continue
    s=Polygon(p).buffer(0)
    if s.area<10 or not region.intersects(s):continue
    if uni.contains(s.centroid):
        inside_buildings.append(j)
    elif s.area>28:
        outside_buildings.append(j)
    if j!=1279:building.append(s)  # R315 and R302, now the magnolia garden
# Fill the interior of the large signalized junctions. Multiple centre
# lines intersect at different nodes and leave tiny lens-shaped holes.
roads.extend([box(398.58,186.9,463.917,218.153),
              box(-666.66,190.01,-649.232,214.626),
              box(-409.021,195.195,-397.932,210.138),
              box(10.252,194.671,24.821,214.274)])
houses=unary_union(building)
road=unary_union(roads).intersection(region).buffer(1.82,quad_segs=6).buffer(-1.82,quad_segs=6)
# In two historic obliques the east lawn is continuous around the plinth.
# Current panos 056,058,059 show the same side curbs.
eastplot=Polygon([(311,-83),(349.7,-133.9),(349.7,-166.1),(312,-213),(310.15,-150)])
lawn=eastplot.buffer(-6.4,quad_segs=10).buffer(3.2,quad_segs=10)
road=road.difference(lawn)

curbs=road.boundary.buffer(.132,quad_segs=3)
# Keep the main avenues broad, with a separate band of paving.
foot=unary_union([*paving,road.buffer(1.25,quad_segs=4),
                  unary_union(large).buffer(3.52,quad_segs=5),
                  unary_union(curb_masks).buffer(2.18,quad_segs=5),
                  houses.buffer(1.46,quad_segs=4),
                  box(-237,-107,-88,-32),box(-222,17,-164,93),box(-285,-21,-219,95),
                  # P033. Continuous brick apron around both drains
                  # outside the rounded verge at the NW corner.
                  box(-41.8,-22.85,4.31,-19.31),box(-1.91,-22.15,4.91,-14.05),
                  box(96,-22,175,21),box(-165,15,-117,94),box(233,69,244,114),
                  box(308,-75,379,-54),box(49,-24,91,-9),box(53,-247,155,-45),
                  box(155,-267,256,-40),box(27,-254,57,-46),box(21,-60,35,-29),
                  box(286,-215,308,-192),box(286,-107,308,-95),
                  box(-4,-114,23,-106),box(-287,-26,-228,-16),box(81,66,180,74)])
# A campus forecourt can have paving over a carriageway but not vice versa.
foot=foot.difference(road).difference(box(389,-171,410,-129))
foot=foot.intersection(region).difference(lawn)
# Stations for annotations and trees. Sample only after all exclusions.
result={'inside':inside_buildings,'outside':outside_buildings,'lines':streets,'meshes':{}}
def polygons(s):
    if s.geom_type=='Polygon':
        if s.area>.006:yield s
    elif hasattr(s,'geoms'):
        for child in s.geoms:yield from polygons(child)
def emit(group,s):
    # Disjoint sheets, consistently upward faces, optional vertical edges.
    out=result['meshes'][group]=[]
    s=set_precision(s.buffer(0),.002).simplify(.022,preserve_topology=True)
    for p in polygons(s):
        loops=[list(r.coords)[:-1] for r in [p.exterior,*p.interiors]]
        flat=np.asarray(sum(loops,[])).round(3)
        ends=np.cumsum(list(map(len,loops)),dtype=np.uint32)
        if len(flat)<3:continue
        tris=triangulate_float64(flat,ends).reshape((-1,3))
        pts=flat[tris]
        a=pts[:,1]-pts[:,0];b=pts[:,2]-pts[:,0]
        area=np.cross(a,b)*.5
        assert abs(p.area-np.abs(area).sum())<.02*max(1,p.area),(group,p.bounds)
        triangles=tris[area>.0000001].tolist()
        out.append((flat.tolist(),triangles,ends.tolist()))
    print(group,len(out),sum(len(f) for v,f,e in out),flush=True)
emit('asphalt',road)
emit('walk',foot)
emit('curb',curbs)
mask=unary_union(curb_masks[:]).buffer(2.6)
mask=mask.difference(box(306,-215,412,-82))
emit('yellow',road.buffer(-.355,quad_segs=4).boundary.buffer(.063,quad_segs=3).intersection(mask))
emit('winter',lawn)
emit('winter_rim',lawn.boundary.buffer(.123,quad_segs=4))
emit('winter_line',lawn.buffer(.43).boundary.buffer(.076,quad_segs=4).difference(box(311,-151.64,349,-148.36)))
emit('renewal',Polygon(ways[1815][2]))
emit('court',box(-400,-270,-6,181).difference(unary_union([road,foot,box(-337,-112,-7,-32),box(-169,11,-36,160),box(-317,-28,-165,100),box(-364,35,-281,161)])).buffer(-1.0).buffer(.81))
# Place a dispersed population of urban trees away from all footprints.
rng=Random(9060)
avoid=unary_union([houses.buffer(2.35),road.buffer(1.18),unary_union(paving).buffer(.6),
                   box(-291,-115,410,187),box(-87,-270,405,-75),box(-417,-32,417,184),
                   box(-690,-14,-410,186),box(-253,-280,-5,-100),box(-423,-360,-206,-184)])
for j,(oid,t,p) in ways.items():
    if 'sport' in t and len(p)>3 and p[0]==p[-1]:
        avoid=avoid.union(Polygon(p).buffer(.6))
green=region.difference(avoid);prepare(green)
trees=[]
for x in np.arange(-1030,941,9.8):
    for y in np.arange(-796,709,9.8):
        xx=round(x+rng.uniform(-3.7,3.7),2);yy=round(y+rng.uniform(-3.7,3.7),2)
        if rng.random()<.49 and contains_xy(green,xx,yy):trees.append([xx,yy])
result['context_trees']=trees
print(len(trees),'trees,',len(inside_buildings),len(outside_buildings),'bldgs')
(data/'surface.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')))
