"""Beijing background for the Xueyuan Lu campus, with two optional layers.

osmbj comes from OSM ways. globfp supplies rough neighbourhood heights
and a limited set of infill masses outside the near box. There are no
generated campus buildings in this module. All heights in metres.
"""
from core import *
from materials import mat,new
from collections import defaultdict
import gzip

basewall=['b7b4ad','aba79f','9c9d9b','aa8876','b3a38b','b1a58e','9da3a9','55677a']
def bays(i):
    # Procedural storefronts from projection onto a wall tangent. Horizontal
    # roofs have a zero tangent and are assigned separate roof materials.
    k='远景楼面 '+str(i)
    m=mat(k,basewall[i],.528)
    nt=m.node_tree;connect=nt.links.new
    surf=nt.nodes['Principled BSDF']
    surf.location=(1134,337)
    nt.nodes['Material Output'].location=(1450,320)
    p=new(nt,'NewGeometry',-1502,320)
    e=new(nt,'VectorMath',-1305,274);e.operation='CROSS_PRODUCT'
    e.inputs[1].default_value=(0,0,1)
    connect(p.outputs['Normal'],e.inputs[0])
    dot=new(nt,'VectorMath',-1126,493);dot.operation='DOT_PRODUCT'
    connect(e.outputs[0],dot.inputs[0]);connect(p.outputs[0],dot.inputs[1])
    pos=new(nt,'SeparateXYZ',-1250,12);connect(p.outputs[0],pos.inputs[0])
    def f(x,y,op,a,b=None):
        node=new(nt,'Math',x,y);node.operation=op
        connect(a,node.inputs[0])
        if isinstance(b,(int,float)):node.inputs[1].default_value=b
        elif b is not None:connect(b,node.inputs[1])
        return node.outputs[0]
    coords=new(nt,'CombineXYZ',-92,-252)
    w=[]
    for j,(v,scale,half) in enumerate([(dot.outputs['Value'],3.41+.148*(i%3),.452 if i==7 else (.32,.25,.276,.394)[i%4]),
                                       (pos.outputs['Z'],3.05 if i<5 else 3.63,.261 if i<6 else .349)]):
        y=681-j*389
        z=f(-901,y,'MULTIPLY',v,1/scale)
        frac=f(-701,y,'FRACT',z);ofs=f(-518,y,'SUBTRACT',frac,.511)
        w.append(f(-124,y,'LESS_THAN',f(-317,y,'ABSOLUTE',ofs),half))
        connect(f(-655,-124-j*180,'FLOOR',z),coords.inputs[j])
    rnd=new(nt,'TexWhiteNoise',95,-232);rnd.noise_dimensions='2D';connect(coords.outputs[0],rnd.inputs[0])
    v=f(323,68,'LESS_THAN',rnd.outputs[0],.242 if i<6 else .361)
    win=f(103,494,'MULTIPLY',*w)
    b=new(nt,'MixRGB',706,562)
    b.inputs[1].default_value=rgb(basewall[i]);b.inputs[2].default_value=rgb('495760' if i<5 else '2e4056' if i==7 else '384b58')
    connect(win,b.inputs[0]);connect(b.outputs[0],surf.inputs[0])
    surf.inputs['Emission Color'].default_value=rgb(('fbb258','ffce96','f4d17f','ebcf9e')[i%4])
    lit=f(492,13,'MULTIPLY',v,win)
    a=f(764,42,'MULTIPLY',lit,0)
    a.node.name='薄暮开窗'
    connect(a,surf.inputs['Emission Strength'])
    m.cycles.emission_sampling='NONE'
    return k

def load(name):
    with gzip.open(DATA/(name+'.json.gz'),'rt',encoding='utf8') as fd:return json.load(fd)
def roads(d):
    import nightscape
    nightscape.surface()
    # Foreground patches in campus.py are raised above this datum.
    collection('11 · 城市背景/公园与路网')
    for k,h in [('城区','767a65'),('街区','8a8a78'),('远林','4e673e'),('土黄','a18d71'),('河面','486b78')]:
        mat(k,h,.78,grain=(.061,.427,0))
    slab(0,0,-.181,20840,20840,.82,'城区')
    # Keep the ground data behind the closer slabs.
    for x,y,X,Y in [(-8190,-8010,8123,-799),(-8190,749,8123,8016),
                      (-8190,-799,-1065,749),(965,-799,8123,749)]:
        slab((x+X)/2,(y+Y)/2,-.02,X-x,Y-y,.182,'城区')
    flush('华北平原 · 底色')
    styles={'forest':'远林','grass':'国槐','wood':'远林','grassland':'苔','park':'远林','garden':'国槐',
            'pitch':'草场深','track':'跑道','water':'河面','construction':'土黄'}
    for n,(i,l,p) in enumerate(d['land']):
        # Ground-cover layers of the municipal map can overlap each other.
        k=styles.get(l,'街区')
        z={'街区':-.01,'土黄':.002,'远林':.005,'苔':.007,'国槐':.008,'河面':.015,'跑道':.013,'草场深':.014}[k]
        face([(x,y,z+.00094*(n%31)/31)for x,y in p],k)
    flush('城市公园 · 邻校操场与水面')
    for i,t,w,l,p in d['roads']:
        k=nightscape.pavement(i,t,w)
        z=.028 if not l else 4.23*min(3,l)+.828
        for j,((x,y),(X,Y)) in enumerate(zip(p,p[1:])):
            dx=X-x;dy=Y-y;L=hypot(dx,dy)
            if L<.5:continue
            rx=dx/L;ry=dy/L
            w0=w*.5
            def cover(b,a,h,c):
                b-=.083;a+=.083
                quad((x-ry*b-rx,y+rx*b-ry,h),(X-ry*b+rx,Y+rx*b+ry,h),
                     (X-ry*a+rx,Y+rx*a+ry,h),(x-ry*a-rx,y+rx*a-ry,h),c)
            H=z+.00035*(j%2)+.000076*(i%7)
            cover(-w0,w0,H,k)
            if k!='河面' and w>=8:
                for s in [-1,1]:
                    cover(s*w0-.149,s*w0+.149,H+.0011,'银灰')
                if w>12 or l:
                    if l:strip(x,y,X,Y,z-.74,w-.15,1.47,'远台')
                    for s in [-1,1]:cover(w0*s-.077,w0*s+.077,(z+.412 if l else H+.00231),'远楼')
        if ndata()>109000:flush('学府街区 · 道路')
    flush('北京 · 道路')
    collection('11 · 城市背景/铁路线')
    for i,t,l,p in d['rail']:
        H=9.935 if l else .345
        for (x,y),(X,Y) in zip(p,p[1:]):
            if hypot(X-x,Y-y)<.01:continue
            strip(x,y,X,Y,H-.835,4.52,1.61,'远台')
            a=atan2(Y-y,X-x)
            for k in [-1,1]:
                strip(*off(x,y,a,0,k*2.132),*off(X,Y,a,0,k*2.132),H+.186,.121,.844,'女儿墙')
                strip(*off(x,y,a,0,k*.724),*off(X,Y,a,0,k*.724),H+.115,.146,.239,'铅灰')
            if l:
                dist=hypot(X-x,Y-y);N=ceil(dist/31)
                for j in range(N):
                    xx,yy=off(x,y,a,(j+.5)/N*dist,0)
                    if -918<xx<-802 and 173<yy<236:continue
                    box(xx,yy,4.287,2.42,2.2,8.892,'裸砼',a)
                    box(xx,yy,H-1.978,2.511,4.15,.903,'水泥',a)
    flush('京张走廊 · 高架桥与铁轨')
def ndata():return len(verts)

class Grid:
    """A lookup table of locally observed height proxies, in the scene only."""
    def __init__(self,g):
        self.points=defaultdict(list)
        for row,pieces in g.items():
            for j,h,p in pieces:
                x,y,w,d=extent(p)
                if not 5<h<128:continue
                self.points[floor(x/45),floor(y/45)].append((x,y,h))
    def fetch(self,x,y):
        e=floor(x/45);n=floor(y/45)
        neighbors=[]
        for dx in [-1,0,1]:
            for dy in [-1,0,1]:
                for xx,yy,h in self.points.get((e+dx,n+dy),()):
                    d=hypot(x-xx,y-yy)
                    if d<48:neighbors.append((d,h))
        if not neighbors:return None
        near=sorted(neighbors)[:3]
        if near[0][0]<11:return near[0][1]
        return sum(h/(d+4)for d,h in near)/sum(1/(d+4)for d,h in near)
def estimate(g,x,y,w,d,t,n,h=0):
    scale=3.05 if t not in ('university','college','commercial','office','school','hospital') else 3.63
    if h>1:return h
    if n>0:return scale*n+.60
    if t in ('garage','garages','kiosk','hut','bungalow','shed','toilets','service') or w*d<80:
        return u(3.26,4.73)
    H=g.fetch(x,y)
    if H:
        if min(w,d)<9:H=min(H,10.9)
        elif w*d<244:H=min(H,18)
        return scale*clamp(round(H/scale),1,42)+u(.113,.642)
    return scale*choice([2,2,3,4] if w*d<343 else [4,5,5,6,6,6,7,8,9,11,12,16])+.5

def batches(d,g,grid):
    # Conservative infill suppression. Occupancy boxes deliberately err on
    # the side of leaving empty land. Never infill CUGB from an older map.
    layers=defaultdict(list)
    cells=np.zeros((4166,4166),np.uint8)
    def cells_at(x,y,w,d,pad):
        a=max(0,int((x-w*.5-pad)/4)+2080);b=max(0,int((y-d*.5-pad)/4)+2080)
        c=max(0,int((x+w*.5+pad)/4)+2081);e=max(0,int((y+d*.5+pad)/4)+2081)
        return cells[a:c,b:e]
    cells_at(-48,-24,2048,1565,0)[:]=1
    for i,t,p in d['land']:
        if t in ('park','pitch','track','water','construction','wood','forest'):cells_at(*extent(p),0)[:]=1
    for i,t,w,l,p in d['roads']+[[i,t,5,l,p]for i,t,l,p in d['rail']]:
        for a,b in zip(p,p[1:]):cells_at(*extent((a,b)),w*.4)[:]=1
    for i,t,n,h,p in d['blocks']:
        x,y,w,u0=extent(p);cells_at(x,y,w,u0,.1)[:]=1
        H=estimate(grid,x,y,w,u0,t,n,h)
        if H>1:layers[(floor(x/780),floor(y/780),'路网')].append([p,H,i])
    for id,pieces in g.items():
        for j,h,p in pieces:
            x,y,w,d0=extent(p)
            if min(w,d0)<6 or w*d0<235 or min(w,d0)>154 or h<5.9:continue
            area=cells_at(x,y,w,d0,-1.29)
            if area.size==0 or area.max():continue
            area[:]=1
            layers[(floor(x/780),floor(y/780),'补景')].append([p,min(h,115),None])
    return layers
# Negative OSM layer tags carried across from the matching Geofabrik
# extraction. The urban compact file retains way IDs but omits layers
# for buildings. In particular, the 159 m slab across Xueyuan Road at
# Liudaokou (595098576) is a subway station, not an elevated crossing.
# Storey order is known, the modelled underground depths are indicative.
station_layers={121375732:-1,121375738:-2,121375739:-2,121375744:-3,
    121777668:-4,121777669:-4,126857009:-3,126857012:-4,126857013:-4,
    136979564:-4,136988139:-4,156346950:-4,200325772:-4,330888079:-1,
    595098576:-1,1027279344:-1,1027334355:-1}

plaza={136728288:'B 座',136728289:'A 座',625700201:'会展圆厅',
       239267084:'南侧 D 座',1354626427:'南侧 C 座'}

def tongfang(i,p,glass):
    # R302_001, R878_001, R887–889. A and B face different ways. Their
    # broader fronts have a four-storey recess below a silver roof screen.
    # R884 counts 26 floors, R882 reports 109 m. Roof profile in R302
    # fits about 98 m on the flat scene datum. Keep that visible profile
    # within 3 m rather than inventing a mast for the quoted total.
    if i==625700201:
        # NW round hall. The independent 2020 height estimate samples the
        # adjacent towers here. Only the tagged hall outline is extruded.
        x,y,w,d=extent(p)
        extrude(p,-.25,21.72,'灰蓝')
        for z in (4.83,8.69,12.55,16.41,20.27):
            pole(x,y,z,.213,16.687,'铅灰',36)
        for k in range(12):
            pole(*circ(x,y,15.76,k*tau/12),21.31,2.09,.274,'银灰',6)
        lathe(x,y,[(23.31,14.66),(23.31,18.81),(24.27,18.81),
                   (24.27,14.66),(23.31,14.66)],'铅灰',36)
        return
    high=i in (136728288,136728289)
    eave=93.66 if high else 69.75
    cap=100.73 if high else 75.92
    # A recessed glass core, infilled curtain wall panels and piers.
    # Leave the outer silhouette on the original four OSM corners.
    q=[]
    for j,v in enumerate(p):
        back=norm(v,p[j-1]);front=norm(v,p[(j+1)%4])
        q.append(tuple(V(v)+(back+front)*1.96))
    extrude(q,-.25,eave+.36,'灰蓝')
    extrude(p,eave-.071,cap-eave+.071,'蓝灰' if high else '远窗')
    extrude(q,cap-.036,.31,'铅灰')
    for a,b in zip(p,p[1:]+p[:1]):
        x,y=a
        angle=atan2(b[1]-y,b[0]-x)
        L=hypot(b[0]-x,b[1]-y)
        c=L*.5
        width=L-4.26
        def band(s,z,w,h,m,outer=.07,inner=.13):
            box(*off(x,y,angle,s,(inner-outer)*.5),z,w,inner+outer,h,m,angle)
        # The main strips are centred on the core, with a shaded reveal.
        def panel(start,end,lo,hi):
            band((start+end)*.5,(lo+hi)*.5,end-start,hi-lo,glass,-.038,2.13)
        pier=2.19
        band(pier*.5,eave*.5,pier,eave+.045,'铅灰' if high else '蓝灰',.018,pier)
        band(c,cap-.367,L,.571,'铅灰')
        band(c,eave-.073,L,.389,'深铝')
        band(c,eave+.61,L,.674,'远窗')
        band(c,eave+2.271,L,2.377,'铅灰',.021)
        recess=high and L>39
        if recess:
            mid=68.848
            room=7.19
            panel(2.13,L-2.13,-.174,mid-7.16)
            panel(2.13,L-2.13,mid+7.16,eave)
            for sign in (-1,1):
                u0=c+sign*(room+width*.5)*.5
                panel(u0-(width*.5-room)*.5,u0+(width*.5-room)*.5,mid-7.21,mid+7.21)
                band(c+sign*room,mid,1.085,15.58,'银灰',.497,2.13)
                band(c,mid+sign*7.25,14.62,1.02,'银灰',.456,2.13)
            band(c,mid+4.6,13.627,4.932,'蓝灰',-1.814,2.012)
            for k in (-1,0,1):
                band(c,mid+3.6*k,14.44,.416,'铅灰',-1.754,2.05)
        else:
            panel(2.13,L-2.13,-.174,eave)
        if high and not recess:
            for k in range(1,9):
                band(2.13+k*width/9,eave*.5,.364 if k%3 else .762,eave,'远窗',.093)
        step=10.8 if high and not recess else 3.6
        for z in np.arange(eave-3.6,6.1,-step):
            if not recess or abs(z-mid)>7.5:
                band(c,z,width,.491 if high else .683,'深铝')
            else:
                for sign in (-1,1):
                    band(c+sign*(room+width*.5)*.5,z,width*.5-room,.491,'深铝')
        if not high and L>50:
            band(c+2.45,eave*.5,5.143,eave,'玄',.227)
            band(c+2.45,eave+2.67,5.143,5.88,'烟',.257)

park_towers={207890263:'A',207890269:'B',84729855:'C',207890265:'D'}
forestry_halls={303419010:7,303419011:10}

def tuspark(p,glass):
    # R898–899, R901–902 describe four equal towers. R302_001, (1240,1145).
    # exposed perimeter and grouped horizontal bands above the grey podium.
    # The visible eaves are fitted to the aerial. Quoted total height 110 m.
    h=97.08
    extrude(p,-.25,h+.25,glass)
    x,y,w,d=extent(p)
    base(x,y,h-.05,11.36,8.42,3.016,'远窗')
    corner=max(p,key=lambda v:hypot(v[0]+1465,v[1]-312))
    for (x,y),(X,Y) in zip(p,p[1:]+p[:1]):
        a=atan2(Y-y,X-x);L=hypot(Y-y,X-x)
        for j in range(5):
            box(*off(x,y,a,L*j/5,0),h/2,.472,.677,h,'蓝灰',a)
        for j in range(25):
            band=j%3==0
            strip(x,y,X,Y,h-.389-j*3.806,.977 if band else .462,
                  1.064 if band else .429,'远窗' if band else '蓝灰')
        # The corner frames mirror one another around the four-tower court.
        if corner==[x,y] or corner==[X,Y]:
            t=4.142 if corner==[x,y] else L-4.142
            for j in range(8):
                box(*off(x,y,a,t,-.032),h-5.644-j*11.411,6.792,.559,9.386,'玄',a)
                box(*off(x,y,a,t,-.292),h-7.221-j*11.411,5.247,.128,5.833,'远窗',a)

def forestry(p,wall):
    # OSM tags 7# as a school, leading to a classroom-height estimate.
    # R900 and the map identify it and nearby 10# as 24-floor residences.
    h=69.713
    extrude(p,-.25,h+.25,wall)
    x,y,w,d=extent(p)
    base(x,y-5.545,h-.052,25.884,15.16,5.649,'灰白')
    base(x,y-5.545,h+5.428,26.31,15.47,.461,'女儿墙')
    for (x,y),(X,Y) in zip(p,p[1:]+p[:1]):
        a=atan2(Y-y,X-x);L=hypot(Y-y,X-x)
        strip(x,y,X,Y,h-.271,.429,.935,'灰白')
        if L<15:continue
        n=round(L/3.41)
        for j in range(n+1):
            box(*off(x,y,a,L*j/n,-.071),h/2,.577,.513,h,'灰白',a)

def mass(layers):
    walls=[bays(i)for i in range(8)]
    counts=defaultdict(int)
    for (e,n,s),batch in sorted(layers.items()):
        collection('11 · 城市背景/北京街区 · '+s)
        custom=[]
        for p,h,i in batch:
            x,y,w,d=extent(p)
            m=choice(walls[:5]if h<31 else walls)
            roof=choice(['远台','灰影','灰影','银灰','楼道'])
            counts[s]+=1
            if i in station_layers or i in plaza or i in park_towers or i in forestry_halls:
                custom.append((i,p))
                continue
            k=len(p)
            mesh([(X,Y,Z) for Z in (-.25,h)for X,Y in p],bridge(k),m)
            faces.append(tuple(range(len(verts)-k,len(verts))))
            slots.append(indices.setdefault(roof,len(indices)))
            if h>26 and min(w,d)>12 and hypot(x,y)<3315 and inside(x,y,p+p[:1]):
                box(x,y,h+1.5,min(w*.31,11),min(8,d*.31),3.07,'远楼')
        total=len(batch)-len(custom)
        ob=flush('街区 X%+03d Y%+03d · %d 楼廓'%(e,n,total))
        if ob:
            ob['来源']='© OpenStreetMap contributors | 层高与材质为估算' if s=='路网' else '3D-GloBFP 2020 / Che et al. / CC BY 4.0'
            ob['楼廓数']=total
            ob.visible_volume_scatter=False
        for i,p in custom:
            if i in station_layers:
                layer=station_layers[i]
                extrude(p,5*layer-1.9,4.2,'楼道')
                ob=flush(('六道口' if i==595098576 else str(i))+' · 地铁站体')
                ob['OSM layer']=layer
                ob['来源']='© OpenStreetMap contributors | 地下站体，深度示意'
            elif i in park_towers:
                tuspark(p,walls[7])
                ob=flush('启迪科技大厦 · '+park_towers[i]+' 座')
                ob['来源']='© OpenStreetMap contributors | R302、R898–899、R901–902，同高塔楼，立面与可见高度估算'
            elif i in forestry_halls:
                forestry(p,walls[0])
                ob=flush('北京林业大学 · %d 号学生公寓'%forestry_halls[i])
                ob['来源']='© OpenStreetMap contributors | R302、R900，24 层，层高及外立面估算'
            else:
                tongfang(i,p,walls[7])
                ob=flush('清华同方科技广场 · '+plaza[i])
                ob['来源']='© OpenStreetMap contributors | R302、R878、R882、R884、R887–889，体量与立面为估算'
            ob['OSM way']=i
            ob['楼廓数']=1
            ob.visible_volume_scatter=False
    log('building counts',dict(counts))
def build():
    seed('北京 · 远景')
    d=load('osmbj');g=load('globfp')
    grid=Grid(g)
    roads(d)
    mass(batches(d,g,grid))
