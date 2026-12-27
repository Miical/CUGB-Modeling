"""Construction in the NW residential block.

Activity as shown in the 2026-12-17 university release. 1815 represents
the working area in OSM. The tender uses a separate land boundary.
R148_006 and R148_007 guide reinforcement, edge protection and materials.
The worksite layout, temporary installation sizes, machinery details,
surface wear and anonymous workers are illustrative.
"""
from craft import *
from materials import mat,new
import lots

def init():
    names={'塔黄':('e6a028',.34,.56),'吊箱':('ebbf51',.349,.363),
      '平板':('b3aca0',.78,.1),'蓝边':('1e597c',.571,.433),'工地蓝顶':('4c829b',.538,.258),
      '场内网':('32645a',.883,.064),'青网边':('518273',.672,0),'带肋筋':('6b4635',.336,.422),
      '彩钢围挡':('587e84',.591,.378),'暗槽':('342e30',.687,.143),'旧模板':('92745b',.83,.062)}
    for k,(c,r,m) in names.items():mat(k,c,r,m,grain=(6,.24,.003) if k in ('平板','旧模板','场内网') else (1.86,.153,.0011) if k in ('塔黄','吊箱') else None)
    concrete()
    mat('井道板','877e71',.792,.113,grain=(6,.61,.026))

def truss():
    # Square mast module; the four diagonals meet at the mid-rails.
    for s in (-1,1):
        for j in (-1,1):box(.813*s,.813*j,1.473,.125,.125,2.946,'塔黄')
        for a in (0,pi/2):
            def f(t,z):return (*off(0,0,a,t,s*.813),z)
            for z in (.056,1.479):bar(f(-.816,z),f(.816,z),.089,.089,'塔黄')
            for j in [-1,1]:bar(f(s*.816,1.474+j*1.462),f(-s*.816,1.474),.077,.077,'塔黄')
    for s in [-1,1]:pole(s*.237,.206,0,2.946,.019,'亮钢',5)
    for i in range(9):rod((-.229,.206,.327*i),(.229,.206,.327*i),.016,'亮钢',5)
    return flush('塔身 · 格构节',True)

def head():
    # Outrigger and counterweight. The long jib scales separately along X.
    pole(0,0,0,.925,.984,'塔黄',16)
    pole(0,0,.122,.253,1.141,'铅灰',18)
    slab(-.379,-.318,.153,3.87,3.43,.229,'塔黄')
    base(.351,-1.545,.147,1.683,1.073,2.292,'白涂层')
    box(.655,-1.577,1.59,1.201,1.078,1.354,'深铝')
    box(.74,-1.632,1.606,.888,1.106,1.229,'玻1')
    box(.517,-1.519,2.454,2.281,1.284,.174,'塔黄')
    for s in [-1,1]:
        rail(-2.233,s*1.263-.308,-1.409,s*1.263-.308,.143,1.009,1.5,'塔黄')
        box(-6.289,.846*s,1.312,14.416,.208,.351,'塔黄')
        box(-6.337,s*.996,1.571,14.489,.202,.204,'吊箱')
        rail(-13.533,.987*s,-.32,.987*s,1.609,.966,1.612,'塔黄',1)
        for i in range(7):
            q=-2.03*i
            bar((q,.862*s,1.355),(q-.998,.862*s,2.746),.104,.094,'塔黄')
            bar((q-.998,.862*s,2.746),(q-2.03,.862*s,1.355),.094,.094,'塔黄')
        box(-6.761,.844*s,2.756,14.92,.143,.143,'塔黄')
        box(-6.785,.957*s,2.166,6.238,.078,.866,'吊箱')
    for j in range(8):
        box(-13.748+j*.44,0,1.197,.421,1.611,2.655,'平板')
        rod((-13.748+j*.44,-.697,2.524),(-13.748+j*.44,.697,2.524),.018,'旧铁')
    for z,r in [(2.1,.481),(2.4,.329)]:rod((-7.171,-.59,z),(-7.171,.59,z),r,'铅灰',12)
    slab(-7.028,0,2.889,4.619,2.176,.144,'塔黄')
    return flush('回转平台 · 耳房、卷扬与配重',True)

def jib():
    for i in range(23):
        x=i*2.132
        h=mix(1.562,.652,i/22)
        H=mix(1.562,.652,(i+1)/22)
        for s in [-1,1]:
            y=.675*s
            bar((x,y,0),(x+2.132,y,0),.141,.101,'塔黄')
            rod((x,y,0),(x+1.066,0,h),.052,'吊箱',6)
            rod((x+1.066,0,h),(x+2.132,y,0),.052,'塔黄',6)
        bar((x+1.066,0,h),(x+3.198,0,H),.156,.147,'塔黄')
        rod((x,-.655,0),(x+2.132,.655,0),.056,'塔黄',5)
        rod((x,-.681,0),(x,.681,0),.038,'塔黄',5)
    v=49.037
    box(v,0,.24,.196,1.526,.631,'吊箱')
    bar((0,0,1.557),(1.066,0,1.562),.163,.149,'塔黄')
    for y in (-.312,.312):
        rod((-7.03,y,1.016),(v,y,.011),.024,'铅灰')
        rod((.061,y,-.032),(v,y,-.067),.017,'铁艺')
    pole(v,0,.298,.381,.061,'白涂层',8)
    return flush('减截面水平臂 · 钢索',True)

def crane(no,x,y,n,a,length,mast,body,arm):
    with place(f'西改 · 塔吊 {no:02d}',x,y,a)as ob:
        ob['说明']='依据 R148_007 远景示意，几何和布置不代表施工方案。'
        h=2.946*n
        for i in range(n):put(mast,(0,0,i*2.946))
        put(body,(0,0,h))
        put(arm,(0,0,h+1.4),scale=(length/49,1,1))
        t=u(length*.42,length*.83)
        z=h+1.293;low=u(8.2,h*.776)
        box(t,0,z,1.424,1.656,.437,'塔黄')
        for d in [-.245,.245]:
            rod((t,d,z),(t,d,low),.017,'铅灰',6)
        box(t,0,low,.326,.832,.557,'塔黄')
        pole(t,0,low-.527,.357,.067,'旧铁',8)
        toroid(t,0,low-.64,.18,.052,'旧铁','y',n=12)
        for k in range(3):
            box(0,0,h-1.422-k*.729,2.013,2.013,.192,'塔黄')
            for i in [-1,1]:box(i*.944,0,h-1.421-k*.728,.168,1.917,.593,'塔黄')
        box(0,0,h-3.26,3.162,3.161,.154,'塔黄')
        for i in range(4):
            P=lambda t:(*off(0,0,i*pi/2,t,-1.476),h-3.26)
            rail(*P(-1.471)[:2],*P(1.471)[:2],h-3.234,.983,1.227,'塔黄',2)
        near_hardware(no,h)
        if no==3:
            # R148_007. The 3 is circled and sits above the two characters.
            box(0,-.917,7.43,1.592,.142,1.521,'红座')
            toroid(0,-.991,7.739,.278,.028,'白字','y',n=28,k=6)
            text('3',0,-.996,7.741,.292,.361,'白字',depth=.012)
            text('号塔',0,-.995,7.109,1.013,.358,'白字',depth=.011)
        flush('挂钩与护栏')

def formwork():
    slab(0,0,.586,4.304,.429,.596,'井道板')
    for i in range(23):
        for j in [-1,1]:
            x=i*.187-2.057
            pole(x,.135*j,.441,u(2.174,3.42),.017,'带肋筋',5)
            if i%3==0:box(x,j*.223,.349,.086,.076,.671,'暗槽')
    for k in range(10):
        for s in [-1,1]:rod((-2.118,.143*s,.653+.226*k),(2.118,.143*s,.653+.226*k),.013,'带肋筋',5)
    return flush('待浇墙肢 · 钢筋',True)

def stacks():
    for j in range(7):
        box(0,0,.084+j*.134,4.111,1.547,.112,'旧模板')
        for k in range(3):
            box(0,(k-1)*.574,.086+j*.134,4.168,.182,.06,'平板')
    for s in [-1,1]:box(1.269*s,0,.473,.042,1.578,.971,'铁艺')
    for j in (-1,1):box(j*1.53,0,.024,.19,1.553,.052,WOOD)
    return flush('层叠模板',True)

DECK=.193
CEMENT='施工平台'
STAINS='表面 · 浮浆与泥痕'
STEEL='西改 · 铝模板'
WRAP='西改 · 防水层'
WHITE='西改 · 浅灰方管'
BLADE='西改 · 槽影'
BLUE='西改 · 卷边'
WOOD='西改 · 木楞'
GUARD='西改 · 警示漆'
GRIT='西改 · 堆土'
FRESH='西改 · 现浇区'
DEEP='西改 · 暗缝'
TARP='西改 · 绿毡'

def concrete():
    # Work from independent pigment, mottling and surface-finish terms.
    # The large marks live on the deck mesh. They remain editable in
    # vertex paint, travel with the assembly and need no image textures.
    for k,h,r,t in [(STEEL,'b8bdbb',.493,.473),(WHITE,'dadad1',.521,.194),
            (BLADE,'4c4f51',.627,.31),(BLUE,'539bbc',.463,.082),
            (GUARD,'af3828',.425,.237),(DEEP,'45433f',.94,.018)]:
        mat(k,h,r,t,grain=(3.214,.269,.0014) if k==STEEL else None)
    for k,h,mix_,scale in [(WRAP,'3e4447',.21,1.661),(WOOD,'ae8755',.36,2.46),
            (GRIT,'987659',.64,1.613),(FRESH,'888982',.45,2.27),
            (TARP,'478c7b',.418,4.16)]:
        mat(k,h,.814,grain=(scale,mix_,.016 if k==GRIT else .004))
    o=mat(CEMENT,'a39d92',.76,spec=.307)
    nt=o.node_tree
    wire=nt.links.new
    pr=nt.nodes['Principled BSDF'];pr.location=(390,100)
    nt.nodes['Material Output'].location=(720,93)
    a=new(nt,'Attribute',-846,647,STAINS)
    a.attribute_name=STAINS
    coord=new(nt,'TexCoord',-1415,112)
    paint=a.outputs['Color']
    for j,(freq,tint) in enumerate(((.284,.321),(5.82,.224))):
        y=386-511*j
        grain=new(nt,'TexNoise',-1137,y,'养护色差' if j==0 else '细骨料')
        wire(coord.outputs['Object'],grain.inputs[0])
        grain.inputs['Scale'].default_value=freq
        grain.inputs['Detail'].default_value=4.23 if not j else 2.91
        grain.inputs['Roughness'].default_value=.632
        grain.inputs['Distortion'].default_value=.329 if not j else .118
        band=new(nt,'ValToRGB',-791,y)
        for e,t,p in zip(band.color_ramp.elements,(.251,.752),(1-tint,1+tint)):
            e.position=t;e.color=(p,p,p,1)
        wire(grain.outputs['Fac'],band.inputs[0])
        mod=new(nt,'MixRGB',-456+263*j,471-j*128,'分区浇筑')
        mod.blend_type='MULTIPLY';mod.inputs[0].default_value=1.
        wire(paint,mod.inputs[1]);wire(band.outputs[0],mod.inputs[2])
        paint=mod.outputs[0]
    wire(paint,pr.inputs['Base Color'])
    relief=new(nt,'Bump',46,-337)
    relief.inputs['Strength'].default_value=.33;relief.inputs['Distance'].default_value=.009
    wire(grain.outputs['Fac'],relief.inputs['Height']);wire(relief.outputs[0],pr.inputs['Normal'])

# Approximate pigment trails from each gate and towards the working bays.
# Neither these paths nor the distribution of equipment are surveyed data.
LANES=[
    [(-625,30),(-612,24),(-535,14),(-486,16),(-474,23),(-471,56),(-478,63),(-530,65),(-549,72),(-559,99),(-553,108),(-544,124),(-540,146),(-532,162)],
    [(-624,50),(-618,69),(-573,69),(-549,72)],
    [(-612,24),(-615,41),(-608,43),(-554,45),(-545,54),(-549,72)],
    [(-572,69),(-570,85),(-574,95),(-583,102),(-614,108),(-624,120)],
    [(-570,85),(-559,99),(-536,97),(-521,95),(-486,94),(-468,101),(-455,119),(-425,132)],
    [(-540,146),(-531,136),(-523,126),(-500,121),(-470,122),(-455,119)]]
def patina(points):
    x,y,unused=points.T
    nearest=np.full(len(x),300.)
    for route in LANES:
        for (cx,cy),(tx,ty) in zip(route,route[1:]):
            a,b=tx-cx,ty-cy
            q=np.clip(((x-cx)*a+(y-cy)*b)/(a*a+b*b),0,1)
            d=np.hypot((x-cx)-a*q,(y-cy)-b*q)
            nearest=np.minimum(nearest,d)
    # Irregular transfer near piles and shuttering. A lighter lime band
    # beside the dusty marks stops the lanes reading as painted roads.
    dry=np.ones(len(x))
    for cx,cy,w,d in [(-581,139,21.,9.),(-488,152,23.,7.),(-463,85,9.,14.),
             (-507,43,22.,8.),(-598,51,22.,9.),(-562,112,8.,6.),
             (-580,85,15.,7.),(-498,73,13.,7.),(-537,116,9.,5.),
             (-531,84,17.,14.),(-578,101,15.,7.),(-566,60,13.,11.)]:
        r=((x-cx)/w)**2+((y-cy)/d)**2
        dry=np.minimum(dry,1.-.32*np.exp(-r*r*.51))
    k=np.cos(x*.414+y*.233)
    trace=np.exp(-((nearest-1.008-.13*k)/.549)**2)
    lane=np.exp(-(nearest/2.44)**2)
    edge=np.exp(-((nearest-2.422)/1.27)**2)
    variation=.84+.13*k+.078*np.sin(x*.542-y*.33)
    shade=dry*(1.+.068*edge-.186*lane*variation-.329*trace*variation)
    earth=.18*(1.-dry)+.091*lane
    return np.column_stack((shade+earth,shade,shade-.99*earth,np.ones(len(x))))

def platform():
    # A single deck with shallow recessed joints. Use the same
    # per-bay random sequence as the original build so the masts,
    # temporary site huts and separate parking pass keep their layout.
    pigments=[]
    nx,ny=58,47
    i0,j0=np.meshgrid(np.arange(nx+1),np.arange(ny+1))
    idx=(j0*(nx+1)+i0)[:-1,:-1].ravel()
    quads=np.column_stack((idx,idx+1,idx+nx+2,idx+nx+1)).tolist()
    lo,hi=-622.716,-428.656
    a0,a1=4.287,161.697
    # A dark seam bed and edge plate, below the adjacent worn surface.
    slab((lo+hi)/2,(a0+a1)/2,.17,hi-lo,a1-a0,.106,DEEP)
    flush('后浇带 · 分缝底')
    for j in range(5):
        for i in range(5):
            pigment=choice(('a39d94','aaa8a1','ada698'))
            if R.random()<.5:
                # The same two independent variations once placed covers
                # at random. Reserve their positions explicitly below.
                grain=u(.873,1.033);temperature=u(.938,1.032)
            else:grain=1.;temperature=1.
            variant=np.array(rgb(pigment))*[grain*temperature,grain,grain/temperature,1.]
            x0=lo+i*(hi-lo)/5
            x1=x0+(hi-lo)/5
            y0=a0+j*(a1-a0)/5
            y1=y0+(a1-a0)/5
            x0+=(.077 if i in (2,4) else .035)
            x1-=(.081 if i in (1,3) else .035)
            y0+=(.094 if j in (1,3) else .032)
            y1-=(.092 if j in (0,2) else .032)
            pos=np.column_stack(((x0+(x1-x0)*i0/nx).ravel(),
                                 (y0+(y1-y0)*j0/ny).ravel(),
                                 np.full(i0.size,DECK)))
            outer=list(i0[0,:-1])+[j_*(nx+1)+nx for j_ in range(ny)]
            outer+=[ny*(nx+1)+i_ for i_ in range(nx,0,-1)]
            outer+=[j_*(nx+1) for j_ in range(ny,0,-1)]
            rim=pos[outer].copy();rim[:,2]=.165
            count=len(pos)
            pos=np.vstack((pos,rim))
            side=[]
            for it,pt in enumerate(outer):
                nt=(it+1)%len(outer)
                side.append([pt,count+it,count+nt,outer[nt]])
            mesh(pos.tolist(),quads+side,CEMENT)
            pigments.append(patina(pos)*variant)
    top=flush('地库顶板 · 分仓、泥印和养护斑')
    col=top.data.color_attributes.new(STAINS,'FLOAT_COLOR','POINT')
    col.data.foreach_set('color',np.vstack(pigments).astype(np.float32).ravel())
    # Partially infilled bays and a few battens over the recessed joints.
    for j in (1,3):
        y=a0+j*(a1-a0)/5
        for i in range(16):
            x=lo+5.78+i*12.117
            if (i*7+j)%5>1:
                box(x,y,.178,11.444,.144,.025,FRESH if i%2 else '井道板')
            else:
                for q in range(4):
                    box(x+q*2.87-4.32,y,.184,2.829,.166,.036,WOOD)
    for i in (2,4):
        x=lo+i*(hi-lo)/5
        for j in range(5):
            y=a0+(j+.5)*(a1-a0)/5
            box(x,y,.178,.144,28.98,.024,FRESH if (i+j)%3 else '井道板')
    flush('浇筑分区 · 保护条')

def deck():
    collection('09 · 社区与配套/西北区 · 地库顶板')
    cor=ways[1815][2]
    with place('西改施工区 · 2026年12月',way=1815)as ob:
        ob['进度']='校网 53102（2026-12-17）地下结构施工已完成，地上主体起步。五座规划高楼未按建成表示。'
        ob['范围']='只取 OSM 当前施工场地。用地和建筑面积另见招标、勘察公告，口径不同。'
        ob['季节']='全园统一秋日外观。施工形态取年末，未模拟降雪。'
        ob['依据']='R148_006、007。首层工作面、构件、工人、材料、临设、板缝与车辙按照片类型示意，数量、位置和色彩非实测。'
        extrude(cor,.023,.059,'旧道')
        slab(-525.752,83.016,.134,194.672,157.428,.16,'平板')
        for s in [-1,1]:
            box(-525.752+s*97.123,83.019,.233,.44,157.41,.263,'井道板')
            box(-525.752,83.017+s*78.495,.237,194.274,.45,.262,'井道板')
        flush('地库边梁')
        platform()
        openings()

def segment(x,y,X,Y):
    w=hypot(X-x,Y-y)
    a=atan2(Y-y,X-x)
    def P(t,d=0):return off(x,y,a,t,d)
    count=max(1,round(w/3.124))
    unit=w/count
    strip(x,y,X,Y,.253,.298,.512,'井道板')
    strip(x,y,X,Y,1.666,.08,2.518,'彩钢围挡')
    strip(x,y,X,Y,3.017,.236,.175,'蓝边')
    for j in range(count):
        box(*P(unit*j),1.591,.186,.184,3.053,'白涂层',a)
        if j%3==1:
            box(*P(unit*(j+.5)),1.729,unit-.18,.161,1.414,'蓝边',a)
            for i in range(2):
                # Abstract site board, without reproducing an architectural rendering.
                box(*P(unit*(j+.294+i*.411)),1.728,unit*.369,.178,1.208,'灰白',a)
        else:
            for i in range(1,9):
                box(*P(unit*(j+i/9)),1.703,.048,.107,2.418,'工地蓝顶',a)

def hoarding():
    collection('09 · 社区与配套/西北区 · 围挡与场地')
    with place('西改 · 蓝边围挡'):
        pts=ways[1815][2]
        for i,((x,y),(X,Y)) in enumerate(zip(pts,pts[1:])):
            if i==0:
                segment(x,y,-415.246,137.581);segment(-415.106,124.644,X,Y)
            elif i==5:
                segment(x,y,-641.69,24.293);segment(-641.69,36.62,X,Y)
            elif i==7:
                segment(x,y,-539.05,183.613);segment(-523.331,183.246,X,Y)
            else:segment(x,y,X,Y)
        for x,y,a,w in [(-415.21,131.14,pi/2,12.921),(-641.63,30.459,-pi/2,12.232),(-531.17,183.42,pi,15.671)]:
            for s in [-1,1]:
                base(*off(x,y,a,s*w*.5,0),.012,1.022,.954,5.316,'蓝边',a)
                base(*off(x,y,a,s*w*.5,0),.01,1.076,.992,1.116,'平板',a)
            box(x,y,5.864,w+1.056,.971,1.369,'蓝边',a)
            box(*off(x,y,a,0,-.489),6.382,w+.92,.019,.085,'白铝',a)
            text('中国地质大学（北京）危旧房改造项目',*off(x,y,a,0,-.507),5.747,w-.45,.62,'白字',a,.018)
            for i in range(18):
                t=-w*.435+i*.153
                for s in [-1,1]:pole(*off(x,y,a,t,s*.241),.011,1.237,.021,'不锈钢',6)
                box(*off(x,y,a,t,0),1.26,.111,.555,.047,'白铝',a)
            slab(*off(x,y,a,0,3.426),.123,w-1.041,11.926,.146,'水泥',a)
        flush('入口门架、伸缩栅与施工围挡')
    # Temporary modules. Number, length, doors and locations approximate.
    for x,y,a,n in [(-478.214,173.012,pi,9),(-586.96,170.99,pi,8),(-423.0,64.57,pi*.5,9),
                    (-635.118,92.115,-pi/2,8),(-539.22,-3.177,0,9)]:
        with place('工地 · 浅色组合房',x,y,a):
            W=n*5.626
            for j in range(2):
                z=2.852*j+.139
                base(0,0,z,W,4.968,2.833,'白涂层')
                slab(0,-.702,z+2.894,W+.291,6.489,.152,'工地蓝顶')
                for i in range(n):
                    t=5.626*(i+.5-n*.5)
                    door(t-1.591,-2.564,z+.073,.884,2.257,0,1)
                    window(t+.739,-2.515,z+1.495,1.713,1.415,0,'plain','白铝',detail=0)
                    window(t-.685,2.502,z+1.59,1.638,1.372,pi,'band','白铝',detail=0)
                    box(t-2.768,-3.82,z+1.41,.106,.106,2.829,'蓝边')
                if j==1:rail(-.495*W,-3.815,.495*W,-3.815,z,1.077,1.391,'蓝边',4)
            slab(0,-.849,.143,W+.661,7.35,.12,'石灰')
            steps(W*.5+.673,-.607,.102,1.137,16,.238,.184,0,'蓝边')
            box(W*.5+.651,-.044,3.014,1.413,1.377,.13,'工地蓝顶')
            flush('轻钢临时用房')
        lots.parking(*off(x,y,a,0,-6.714),int(n*.739),a,z=.085,p=.596,lines=False)

def build():
    seed('冬季施工')
    init();deck();hoarding()
    collection('09 · 社区与配套/西北区 · 塔吊')
    lifts=[(-581.71,127.78,11,-.544,50),(-488.92,140.66,9,-2.791,45),
           (-451.36,88.474,13,-2.688,51),(-506.61,31.63,10,.484,48),(-596.632,41.541,8,.841,49)]
    m,b,a=truss(),head(),jib()
    for i,args in enumerate(lifts):crane(i+1,*args,m,b,a)
    collection('09 · 社区与配套/西北区 · 现场材料')
    wall=formwork()
    stack=stacks()
    covers=[tarpaulin(i) for i in range(3)]
    with place('地上起步 · 墙段、覆盖网与模板'):
        for n,(x,y,*_) in enumerate(lifts):
            pa=0 if n!=2 else pi/2
            p=lambda t,d:off(x,y,pa,t,d)
            count=7 if n!=2 else 5
            centre=(count-7)*3.092
            # R148: reinforcing steel, low black waterproofing and
            # shuttering in progress, without completed tower floors.
            slab(*p(centre,11.996),.252,count*6.184,15.31,.075,FRESH,pa)
            for s in (-1,1):
                box(*p(centre,11.996+s*7.61),.296,count*6.184,.144,.219,WRAP,pa)
            for j in range(3):
                for i in range(count):
                    t=(i-3)*6.184
                    d=6.261+j*5.746
                    A,B=p(t,d)
                    if R.random()<.236:
                        width=choice([3.494,4.93])
                        box(A,B,1.668,width,.492,3.07,'井道板',pa)
                        if i%3==2:
                            reach=2.861 if n==1 and j==2 else 4.462
                            box(*p(t-1.629,d+reach*.5),1.67,.541,reach,3.111,'平板',pa)
                        if (i+j+n)%3!=2:
                            shutters(A,B,pa,width,1 if j!=0 else -1)
                    elif R.random()<.76:
                        put(wall,(A,B,.241),pa,scale=(u(.772,1.28),1,u(.678,1.025)))
                    if j!=2 and i%2==0:
                        put(wall,(*p(t-2.973,d+2.883),.238),pa+pi/2,(.912,1,.871))
            # A few connected scaffold bays between the steel runs.
            stage(*p(centre-8.05,4.884),pa,4 if n!=2 else 3)
            stage(*p(centre+9.14,16.289),pa,3)
            if n in (2,4):
                placing_boom(*p(centre-3.12,10.184),pa+n*.12)
            flush('首层施工 · 基座及待装模工作面 %d'%(n+1))
            for i in range(7):
                t=(i-3)*6.251
                if R.random()<.733:put(stack,(*p(t,-5.023),.188),pa+u(-.066,.066))
            for k in [-1,1]:
                for j in range(4):
                    t=k*(12.317+3.064*j)
                    if n==2 and j==3:continue
                    asset=covers[(n*2+j+k)%3]
                    put(asset,(*p(t,-10.119),.192),pa+(pi if (j-n)%2 else 0),(1,1,.874+.086*((4*j+k+n)%5)))
        # Short starter-bar bundles at the ends of the active wall
        # strips, instead of isolated full-height columns on the slab.
        for j in range(8):
            for k in range(6):
                h=u(.619,2.546)
                idx=(k+6*j)%5
                x,y=lifts[idx][:2]
                pa=pi/2 if idx==2 else 0
                q=(k+6*j)//5
                sign=1 if q%2 else -1
                t=sign*(22.134 if idx!=2 else 15.968)-(6.184 if idx==2 else 0)
                s=5.73+(q//2)*3.039
                if idx==4 and sign<0:continue
                X,Y=off(x,y,pa,t,s)
                base(X,Y,.184,.69,.671,.384,FRESH,pa)
                for l in (-1,1):
                    for w in (-1,1):
                        pole(*off(X,Y,pa,l*.213,w*.213),.485,h,.023,'带肋筋',5)
                    box(*off(X,Y,pa,l*.217,0),1.008,.031,.47,.041,'带肋筋',pa)
                    box(*off(X,Y,pa,0,l*.217),1.012,.472,.033,.042,'带肋筋',pa)
        flush('墙端 · 预留短筋')
    stockyard()
    furnishings()

def stockyard():
    collection('09 · 社区与配套/西北区 · 钢材与模板场')
    seed(1815)
    for i in range(4):
        for j in range(5-i):
            y=(j*.236+i*.118)-.465
            z=.142+i*.206
            rod((-3.116,y,z),(3.116,y,z),.107,'带肋筋',7)
    for t in [-1.85,1.85]:
        box(t,0,.442,.044,1.168,.852,'铅灰')
        box(t,0,.031,.228,1.245,.068,WOOD)
    lengths=flush('工地 · 堆料',True)
    for k in range(5):toroid(0,0,.088+.17*k,.842,.099,'带肋筋',n=14,k=5)
    coils=flush('盘条',True)
    # Shift a small western stockpile clear of the columns of a canopy.
    for x,y,a,n in [(-599.74,96.936,.013,3),(-537,116.883,.016,4),(-517.822,87.514,pi/2,4),
                    (-485.618,79.558,.035,5),(-612.782,23.517,.057,4),(-459.36,28.16,pi/2,5),
                    (-549.6,45.296,-.044,4),(-561.298,111.673,-.022,3),(-571.514,85.448,-.03,3)]:
        for j in range(n):
            t=j*1.667-n*.893
            put(lengths,(*off(x,y,a,u(-.321,.389),t),.193),a+u(-.026,.024),(u(.83,1.367),1,u(.57,1.27)))
        for i in range(2):
            put(coils,(*off(x,y,a,-6.451,i*2.374-.893),.193),a)
        box(*off(x,y,a,.342,n*.765),.493,9.116,.241,.649,'青网边',a)
    for j,(x,y,a,n) in enumerate([(-490.174,70.175,0,4),(-534.029,128.696,pi/2,2),
                      (-587.614,84.513,0,4),(-490.421,114.715,0,4),
                      (-529.74,60.439,pi/2,2),(-517.265,104.416,pi/2,2)]):
        bench(x,y,a,n,j)
    flush('钢筋棚 · 作业架与台钳')
    for i in [-1,1]:
        for j in range(9):
            x=-525.613+i*97.179
            y=11.761+17.471*j
            if i>0 and j==7:continue
            rail(x,y-8.654,x,y+8.659,.309,1.189,2.883,'校名红')
        for j in range(11):
            x=-613.878+j*17.604
            y=83.34+i*78.325
            if 4<=j<=5:continue
            if i<0:box(x,y,.268,17.186,.212,.174,FRESH)
            rail(x-8.543,y,x+8.533,y,.337,1.144,2.811,'塔黄')
    flush('临边护栏')

def bench(x,y,a,n,k):
    def p(i,j):return off(x,y,a,i,j)
    def B(i,j,z,w,d,h,m):box(*p(i,j),z,w,d,h,m,a)
    shade=('蓝边',WHITE,GUARD,'蓝边',GUARD,WHITE)[k]
    roof=('工地蓝顶','白钢顶','白钢顶','工地蓝顶','白钢顶','工地蓝顶')[k]
    half=n*2.006
    B(0,0,3.618,n*4.011,5.194,.207,shade)
    B(0,0,3.739,n*3.991,5.167,.068,roof)
    for i in range(n*8+1):
        B(i*.496-half+.067,0,3.788,.042,5.172,.061,roof)
    for i in range(n+1):
        t=(i-n/2)*4.011
        for s in (-1,1):
            base(*p(t,s*2.196),.177,.114,.114,3.476,shade,a)
            bar((*p(t,s*2.196),2.988),(*p(t,s*1.586),3.621),.085,.085,'白铝')
            for z in (.389,.944):B(t,s*2.196,z,.139,.139,.259,WHITE if shade!=WHITE else GUARD)
    for s in (-1,1):
        for u_ in range(n*7):
            B((u_+.5-n*3.5)*.571,s*2.602,3.58,.568,.031,.249,GUARD if (u_+k)%2 else WHITE)
        B(s*(half-.263),0,.811,.321,3.721,1.242,'青网边')
        for t in (-1.42,1.396):B(s*(half-.263),t,1.47,.372,.393,.088,BLADE)
    for i in range(n):
        t=(i+.5-n*.5)*4.011
        if (i+k)%4==3:continue
        for s in (-1,1):
            B(t+s*1.293,.384,.63,.166,1.037,.912,shade)
            B(t+s*1.293,.384,1.077,.269,1.168,.152,'铅灰')
        B(t,.384,1.118,3.861,1.166,.126,WOOD)
        for j in range(6):
            rod((*p(t-1.798,-.08+j*.128),1.197),(*p(t+1.771,.017+j*.142),1.197),
                .027,'带肋筋',6)
        if (i+k)%2==0:
            B(t+.796,.68,1.364,.796,.641,.376,'蓝边')
            pole(*p(t+.828,.589),1.521,.122,.246,STEEL,9)
            pole(*p(t+.846,.588),1.602,.117,.105,WRAP,8)

def openings():
    # R148_007: pale box-section frames over low waterproofed curbs.
    # Use the known type, but make no claim about underground interiors.
    # The footprints avoid the original reinforcement bundles and masts.
    groups=[(-558.68,82.863,.007,3),(-545.281,104.441,-.012,2),
            (-495.387,103.916,0,3),(-476.209,54.479,pi/2,2),
            (-597.752,75.683,.003,2),(-550.272,134.613,pi/2,2)]
    for k,(x,y,a,n) in enumerate(groups):
        unit=3.119
        w=unit*n;d=4.17
        def p(i,j):return off(x,y,a,i,j)
        def B(i,j,z,width,depth,h,m):base(*p(i,j),z,width,depth,h,m,a)
        z=DECK-.004
        B(0,0,z,w+.334,d+.341,.565,WRAP)
        B(0,.071,z+.563,w-.371,d-.48,.016,DEEP)
        for s in (-1,1):
            B(0,s*d/2,z+.553,w+.146,.163,.144,'裸砼')
            B(w*s/2,0,z+.553,.162,d,.144,'裸砼')
            # A few pale diagonal laps on the dark turned-up membrane.
            for i in range(3*n):
                j=-w*.5+i*1.031+.24
                bar((*p(j,s*(d/2+.176)),z+.103),(*p(j+.364,s*(d/2+.176)),z+.456),
                    .022,.058,'铅灰')
            for i in range(n+1):
                j=-w*.5+i*unit
                B(j,s*d*.5,z+.689,.172,.173,2.29,WHITE)
                B(j,s*d*.5,z+.653,.243,.258,.107,'灰白')
                B(j,s*d*.5,z+2.824,.224,.217,.24,WHITE)
                if i<n:
                    for t in (.149,.591,.954):
                        B(j+unit/2,s*(d*.5-.076),z+.686+t,unit,.042,.033,'铅灰')
                    if (k+i)%2==0:
                        bar((*p(j+.122,s*(d*.5-.106)),z+.86),
                            (*p(j+unit-.124,s*(d*.5-.106)),z+1.63),.027,.032,'铅灰')
            for t in (.149,.591,.954):
                B(s*(w/2-.064),0,z+.687+t,.042,d-.095,.032,'铅灰')
            B(0,s*d/2,z+2.922,w+.225,.188,.218,WHITE)
        for i in range(n+1):
            B(-w*.5+i*unit,0,z+2.913,.169,d+.136,.231,WHITE)
        for i in range(n):
            B(-w*.5+(i+.5)*unit,0,z+3.131,unit-.011,d+.237,.062,'白钢顶')
        for s in (-1,1):
            B(0,s*(d/2+.135),z+3.109,w+.284,.076,.095,WHITE)
        # Visible rolls and pale blue flashing in the same photo.
        if k in (0,2,3):
            for i in range(3):
                X,Y=p(-w*.5+1.49+2.98*i,-d/2-.486)
                rod((*off(X,Y,a,-1.392,0),DECK+.184),(*off(X,Y,a,1.392,0),DECK+.184),.196,BLUE,9)
        if k==0:
            for i in range(2):
                B(w/2+.483+i*.366,.352,DECK-.003,.315,2.173,.118,TARP)
    flush('顶板开口 · 黑色上翻、白色轻架和临时栏')
    for j,(x,y) in enumerate([(-611.44,16.73),(-441.593,12.749),(-526.052,112.199),
                               (-476.765,112.638),(-449.597,107.908),(-534.387,56.198)]):
        w,d=(4.143,4.961) if j%2 else (4.677,3.739)
        base(x,y,.189,w+.17,d+.174,.146,WRAP)
        for i in range(6):
            box(x+(i-2.5)*w/6,y,.345,w/6-.018,d,.025,'井道板' if j%3==2 else WOOD)
        for s in (-1,1):
            rail(x-w/2,y+s*d/2,x+w/2,y+s*d/2,.314,1.109,1.651,GUARD)
            rail(x+s*w/2,y-d/2,x+s*w/2,y+d/2,.316,1.131,1.69,'塔黄')
            box(x,y+s*(d/2+.023),.437,w+.132,.067,.189,GUARD)
            box(x+s*(w/2+.024),y,.445,.068,d+.101,.183,'塔黄')
            for i in range(5):
                box(x+(i-2)*w/5,y+s*(d/2+.061),.437,.395,.015,.169,'白涂层')
    flush('顶板盖板 · 防护栏和踢脚板')

def tarpaulin(k):
    # Low piles covered with bound and sagging dust cloth.
    nx,ny=9,11
    v=[];f=[]
    for j in range(ny):
        y=(j/(ny-1)-.5)*5.82
        for i in range(nx):
            x=(i/(nx-1)-.5)*2.941
            tied=abs(i-4)==3
            z=.59+.093*k+.076*sin(j*.971+i*.72+k)+.047*sin(j*2.23-i*1.21)
            if tied:z-=.119
            if i in (0,nx-1) or j in (0,ny-1):z=.183+.081*sin(j*.811+i*2.674)
            v.append((x,y,z))
            if j and i:
                q=j*nx+i
                f.append((q-nx-1,q-nx,q,q-1))
    rim=list(range(nx-1))+[j*nx+nx-1 for j in range(ny-1)]
    rim+=[nx*(ny-1)+i for i in range(nx-1,0,-1)]+[j*nx for j in range(ny-1,0,-1)]
    low=len(v)
    for i,j in enumerate(rim):
        v.append((*v[j][:2],0.))
        corner=(i+1)%len(rim)
        f.append((j,low+i,low+corner,rim[corner]))
    f.append(tuple(range(low+len(rim)-1,low-1,-1)))
    mesh(v,f,TARP if k==1 else '场内网',True)
    for i in (1,nx-2):
        for j in range(ny-1):
            a,b=v[i+j*nx],v[i+j*nx+nx]
            bar(a,b,.061,.026,'青网边')
    return flush('堆场 · 防尘布 %d'%(k+1),True)

def shutters(x,y,a,w,s):
    def p(i,d):return off(x,y,a,i,s*d)
    n=max(1,round(w/.583))
    for i in range(n):
        t=w*((i+.5)/n-.5)
        box(*p(t,.277),1.686,w/n-.027,.103,2.861,STEEL,a)
        box(*p(t,.339),1.736,w/n-.109,.067,2.721,'铅灰',a)
    for z in (.766,1.749,2.751):
        box(*p(0,.399),z,w+.183,.083,.114,WOOD,a)
    for s_ in (-1,1):
        A=p(w*.33*s_,.429);B=p(w*.33*s_,1.719)
        bar((*A,2.772),(*B,.294),.079,.1,'塔黄')
        box(*B,.274,.291,.488,.078,WOOD,a)

def stage(x,y,a,n):
    # R148_006: yellow-brown pipe scaffold with a silver handrail.
    def p(i,j):return off(x,y,a,i,j)
    pitch=1.827
    w=n*pitch
    for s in (-1,1):
        j=.413*s
        for i in range(n+1):
            t=(i-n*.5)*pitch
            pole(*p(t,j),.238,2.886,.039,'塔黄',5)
            box(*p(t,j),.288,.169,.173,.114,'旧铁',a)
            if i<n and s==-1 and i%2:
                bar((*p(t,j),.534),(*p(t+pitch,j),2.564),.058,.065,'旧铁')
        for z in (.571,1.767,2.546,3.057):
            rod((*p(-w*.5-.124,j),z),(*p(w*.5+.124,j),z),.045,'塔黄' if z<2 else '亮钢',6)
    box(x,y,1.742,w+.164,.884,.093,WOOD,a)
    box(*p(0,-.438),1.828,w+.141,.037,.163,GUARD,a)
    for i in range(n):
        box(*p((i+.5)*pitch-w*.5,-.464),1.837,.449,.017,.138,WHITE,a)

def placing_boom(x,y,a):
    # A blue placing pipe with a trussed elbow in R148_006.
    # The free end curves down to the wall. It is not a sixth tower.
    def p(t,w,z):return (*off(x,y,a,t,w),z)
    for s in (-1,1):
        for t in (-1,1):
            A=p(t*.961,s*.928,.284)
            bar(A,p(0,0,3.51),.139,.152,'工地蓝顶')
            box(*A,.584,.478,.173,'铅灰',a)
    pole(x,y,2.843,1.277,.267,'蓝边',9)
    rod(p(-2.132,0,4.153),p(7.864,0,4.153),.123,'工地蓝顶',10)
    box(*p(-1.756,0,3.841),1.552,.863,.559,'工地蓝顶',a)
    for s in (-1,1):
        bar(p(0,.206*s,3.591),p(7.832,.206*s,3.781),.101,.112,'工地蓝顶')
        for i in range(5):
            t=i*1.553
            rod(p(t,.206*s,3.603+t*.024),p(t+.817,0,4.153),.043,'工地蓝顶',6)
            rod(p(t+.817,0,4.153),p(t+1.553,.206*s,3.646+t*.024),.043,'工地蓝顶',6)
    for t in (.412,3.471,7.291):rod(p(t,0,4.153),p(t+.133,0,4.153),.156,GUARD,8)
    path([p(7.789,0,4.153),p(7.996,0,4.131),p(8.193,0,3.922),
          p(8.21,0,3.199),p(8.026,0,2.368)],.117,'铁艺',9)

def crew_member(i,x,y,a,scale):
    # Distant figures in the hard hats and vests in R148. No attempt
    # to identify the people in the photographs. Hands, head and jacket
    # can move without sliding either boot over the slab.
    m=('蓝灰','深蓝','玄','灰白')[i%4]
    hat='白字' if i in (0,3,4,6) else GUARD
    vest='伞红' if i not in (1,3,5) else m
    point=i in (1,2,5)
    skin='西改 · 面颊'
    for s in (-1,1):
        A=(s*.121,.044*s,.113)
        B=(s*.097,.035+.038*s,.494)
        H=(s*.101,0,.9)
        box(s*.121,.063+.044*s,.053,.131,.262,.107,'玄',-.13*s)
        blob(*A,.068,.106,.069,'玄',8,4)
        rod(A,B,.073,'深蓝',8,.083)
        blob(*B,.081,.084,.081,'深蓝',8,4)
        rod(B,H,.092,'深蓝',9,.108)
    blob(0,0,.916,.19,.151,.173,'深蓝',10,5)
    torso=len(verts)
    def jacket(z,w,d,h,p):
        v=[(u*w,t*d+.032*(f-.939),f)for f in (z,z+h)for u,t in circle(10)]
        mesh(v,bridge(10)+[tuple(range(9,-1,-1)),tuple(range(10,20))],p)
    jacket(.832,.197,.153,.192,m)
    jacket(.998,.207,.159,.364,vest)
    jacket(1.051,.211,.163,.039,WHITE if vest=='伞红' else '铅灰')
    blob(0,.018,1.347,.222,.153,.102,vest,10,5)
    for s in (-1,1):
        if vest=='伞红':
            for t in (-1,1):
                bar((s*.086,.014+t*.144,1.078),(s*.111,.022+t*.124,1.383),.031,.021,WHITE)
    for s in (-1,1):
        if s>0:index=len(verts)
        A=(s*.177,.012,1.339)
        B=(s*.223,.079,1.105) if s<0 or not point else (s*.267,.187,1.246)
        D=(s*.197,.143,.899) if s<0 or not point else (s*.286,.4,1.253)
        rod(A,B,.087,m,8,.071)
        blob(*B,.074,.078,.081,m,8,4)
        rod(B,D,.075,m,8,.049)
        blob(*D,.051,.069,.081,'铁艺',8,4)
    head=len(verts)
    pole(0,.01,1.374,.21,.079,m,8)
    blob(0,.028,1.553,.094,.097,.129,skin,9,5)
    blob(0,-.016,1.584,.098,.081,.096,'玄',9,5)
    pole(0,.055,1.612,.026,.134,hat,12)
    blob(0,.022,1.638,.119,.121,.099,hat,12,5)
    pole(0,.021,1.621,.025,.118,hat,12)
    ob=put(flush('西改 · 现场工人 %02d'%(i+1),True),(x,y,DECK),a,scale)
    ob.shape_key_add(name='原位',from_mix=False)
    key=ob.shape_key_add(name='查看进度',from_mix=False)
    coords=np.empty(len(key.data)*3,np.float32)
    key.data.foreach_get('co',coords)
    pts=coords.reshape(-1,3)
    def pose(indices,pivot,angle,axis):
        R=np.asarray(Matrix.Rotation(angle,3,axis))
        pts[indices]=(pts[indices]-pivot)@R.T+pivot
    side=1 if i%2 else -1
    pose(slice(head,None),(0.,.01,1.448),side*.371,'Z')
    pose(slice(head,None),(0.,.01,1.448),-.128,'X')
    pose(slice(index,head),(.177,.012,1.339),(.643 if point else .067),'X')
    pose(slice(torso,None),(0.,0.,.874),side*.099,'Z')
    pose(slice(torso,None),(0.,0.,.874),-.056,'X')
    key.data.foreach_set('co',coords)
    for t,v in ((0,0.),(28+i,1.),(42+i,1.),(83,0.),(103,0.)):
        key.value=v;key.keyframe_insert('value',frame=t-13*i)
    action=ob.data.shape_keys.animation_data.action
    action.name=ob.name+' · 动作'
    action.fcurves[0].modifiers.new('CYCLES')

def staff():
    mat('西改 · 面颊','b37a5a',.683)
    for i,row in enumerate([(-583.372,88.472,-1.134,.991),(-581.96,89.008,1.947,1.012),
            (-558.87,87.291,-1.313,.975),(-557.255,87.651,2.09,1.019),
            (-557.849,86.499,.406,.994),(-504.882,108.201,-1.695,.996),
            (-503.569,107.798,1.132,.969)]):
        crew_member(i,*row)

def panel_stack(n):
    # Profile and fixing holes suggested by R148_006. Simplify the end
    # shadows to small facets; only the top tray has an open recess.
    w,d=2.694,.661
    for t in (-.971,.971):box(t,0,.058,.142,d+.029,.12,WOOD)
    for i in range(n):
        z=.118+i*.119
        delta=.056*cos(i*.647+n*.341)
        box(delta,0,z+.059,w,d,.122,STEEL)
        # Shadow at the rolled lip, with recesses a little darker
        # than the exposed edge. Avoid a monolithic block at distance.
        for t in (-1,1):
            box(delta,t*(d/2-.002),z+.112,w+.011,.021,.026,'铅灰')
            box(delta+t*(w/2-.006),0,z+.112,.029,d,.026,'铅灰')
        for s in (-1,1):
            xx=delta+s*(w*.5+.0013)
            for k in range(4):
                y=(k-1.5)*.149
                face([(xx+s*(.0019*sin(t*pi/3)),y+.026*cos(t*pi/3),z+.058+.026*sin(t*pi/3))
                    for t in (range(6) if s>0 else range(5,-1,-1))],BLADE)
            if i%2==0:
                for k in range(9):
                    x=(k-4)*.283+delta
                    yy=s*(d/2+.0013)
                    face([(x+.026*cos(t*pi/3),yy+s*(.0019*sin(t*pi/3)),z+.058+.026*sin(t*pi/3))
                        for t in (range(6) if s<0 else range(5,-1,-1))],BLADE)
    z=.118+n*.119
    for s in (-1,1):
        box(s*w*.5,0,z+.057,.032,d,.119,STEEL)
        box(0,s*d*.5,z+.057,w+.044,.044,.119,STEEL)
    box(0,0,z+.012,w-.031,d-.039,.039,'铅灰')
    for u_ in (-.631,.631):box(u_,0,z+.053,.026,d,.091,STEEL)
    return flush('周转料 · 铝模 %02d'%n,True)

def lean_frame(x,y,a):
    # Cut panels set on edge and leaning into a scaffold rack.
    def p(j,k,z):return (*off(x,y,a,j,k),z)
    box(*p(0,0,.286),4.512,1.987,.212,WOOD,a)
    for s in (-1,1):
        t=1.619*s
        for j in (-1,1):
            bar(p(t,j*.966,.304),p(t,0,2.239),.104,.116,'蓝边')
        bar(p(1.824*s,0,.301),p(1.824*s,0,2.734),.126,.124,'蓝边')
    bar(p(-1.961,0,2.217),p(1.961,0,2.217),.155,.141,'蓝边')
    for j in range(7):
        for s in (-1,1):
            if j==6 and s<0:continue
            t=(j-3)*.627
            z=(2.721,2.41,2.816)[j%3]
            bar(p(t,.906*s,.374),p(t,.167*s,z),.571,.101,STEEL)
            for i in (-1,1):
                bar(p(t+i*.215,1.012*s,.364),p(t+i*.215,.259*s,z),.054,.139,'铅灰')
            for k in (.21,.52,.84):
                d=mix(1.018,.271,k)
                bar(p(t-.264,d*s,mix(.351,z,k)),p(t+.264,d*s,mix(.351,z,k)),.129,.056,WHITE)

def soil(x,y,a,w,d,h):
    # Low spoil pile close to the hut in R148_007. Keep away from
    # gates, building footprints, fences and the tower slewing envelope.
    for k in range(4):
        xx,yy=off(x,y,a,(k-1.414)*w*.177,d*.063*cos(k*4.32))
        v=[];n=15
        for t in range(4):
            for j in range(n):
                phase=j*tau/n
                r=(1-.272*t)*(1+.137*sin(k+j*4.22+t*.86))
                X,Y=off(xx,yy,a,w*.23*cos(phase)*r,d*.444*sin(phase)*r)
                z=DECK-.038+h*(.904+.157*sin(k*.773))*(t/3)*(1+.101*cos(j*1.816))
                v.append((X,Y,z))
        mesh(v,[f for i in range(3) for f in bridge(n,True,i*n)]+[tuple(range(3*n,4*n))],GRIT)

def steel_rack(x,y,a,size):
    def p(t,d,z):return (*off(x,y,a,t,d),z)
    for t in (-.349*size,0,.349*size):
        box(*p(t,0,.276),.174,2.753,.209,WOOD,a)
        for i in range(4):box(*p(t,(i-1.5)*.823,.862),.122,.117,1.398,GUARD,a)
    for k in range(3):
        d=(k-1)*.823
        n=2+(k+1)%3
        for j in range(n):
            for i in range(3):
                t=d+(i-1)*.191
                z=.454+.172*j
                rod(p(-.494*size+.096*sin(k*4+i),t,z),
                    p(.492*size+.127*cos(j*3+k),t,z),.093,GUARD if (k+j)%3==1 else STEEL,7)
        for t in (-.23*size,.234*size):
            box(*p(t,d,.339+n*.086),.054,.641,n*.176+.114,WRAP,a)

def furnishings():
    collection('09 · 社区与配套/西北区 · 周转料与作业')
    assets=[panel_stack(i)for i in (7,11,15)]
    with place('地上起步 · 打孔铝模与布料管') as ob:
        ob['说明']='R148_006、007 所示构件。以同类临时堆场和工作姿态表达，场内位置为推定。'
        for k,(x,y,a,n) in enumerate([(-549.854,80.41,.013,6),(-580.74,92.62,pi/2-.03,4),
                (-568.61,70.801,-.059,4),(-518.457,78.072,pi/2,5),(-508.053,104.72,.019,3),
                (-476.46,94.44,pi/2,4),(-505.849,62.01,.052,5),(-552.72,53.924,-.018,4),
                (-573.612,107.682,pi/2+.026,3),(-544.983,127.629,.035,3)]):
            for i in range(n):
                p=off(x,y,a,.14*sin(i*2.81+k),.842*(i-(n-1)/2))
                asset=assets[(i*4+k+(i%2))%3]
                put(asset,(*p,DECK),a+.026*cos(i+k*1.46))
        for x,y,a in [(-551.038,86.138,.043),(-578.398,78.471,-.067),
                   (-518.121,73.43,pi/2),(-502.662,110.184,.021),
                   (-475.922,83.473,pi/2),(-558.491,47.063,pi/2-.072),
                   (-552.415,106.952,0)]:
            lean_frame(x,y,a)
        flush('靠架 · 立放金属模板')
        for x,y,a,w in [(-589.45,75.067,-.048,6.832),(-547.314,92.771,.014,7.93),
                         (-538.573,48.566,.043,8.916),(-498.211,84.181,0,8.917),
                         (-450.217,57.131,-.026,8.236),(-564.142,103.674,-.009,7.418)]:
            steel_rack(x,y,a,w)
        flush('周转料 · 管材分格架')
        for x,y,a,w,d,z in [(-440.121,146.945,0,17.546,5.81,1.291),
                           (-566.851,153.84,.03,11.485,5.946,.911),
                           (-605.613,11.195,-.02,13.365,6.379,1.084)]:
            soil(x,y,a,w,d,z)
        flush('临时土堆')
        sorting()
        staff()

def near_hardware(no,h):
    # Retain all axes, boom azimuths and hooks. The counterweight shoe
    # and upper return rail close gaps in the stylised crane assembly.
    for s in (-1,1):
        box(-12.138,.817*s,h+1.343,3.955,.214,.247,'吊箱')
        box(-12.112,.818*s,h+2.517,3.934,.181,.104,'塔黄')
        for j in range(2):
            x=-13.881+j*3.548
            box(x,s*.83,h+1.321,.133,.116,2.534,'塔黄')
    box(-7.171,0,h+1.404,.677,1.812,.144,"塔黄")
    for s in (-1,1):box(-7.171,s*.579,h+1.872,.334,.155,1.074,"塔黄")
    if no!=1:return
    # Finer model for the crane nearest the travelling lens.
    for s in (-1,1):
        for j in range(8):
            t=-13.748+j*.44
            box(t,.809*s,h+1.743,.193,.027,.052,'铅灰')
            box(t,.81*s,h+.154,.174,.029,.061,'铅灰')
        for j in range(9):
            t=-1.579-j*1.344
            for z,q in ((1.581,1.096),(2.752,.916)):
                rod((t,(q-.034)*s,h+z),(t,(q+.023)*s,h+z),.061,'吊箱',10)
                rod((t,(q+.011)*s,h+z),(t,(q+.041)*s,h+z),.044,'铅灰',6)
        for z in (h-2.714,h-1.316,h-.933):
            rod((-.961,.847*s,z),(.963,.847*s,z),.049,'旧铁',6)
    # Paired cable drums behind the cab and their end flanges.
    for z,r in ((2.1,.481),(2.4,.329)):
        for y in (-.601,.601):
            rod((-7.171,y-.056,h+z),(-7.171,y+.056,h+z),r+.067,'吊箱',14)
        for j in range(11):
            y=-.543+j*.106
            rod((-7.171,y,h+z),(-7.171,y+.046,h+z),r+.017,'铁艺',14)
    box(.792,-2.17,h+1.713,1.044,.106,1.158,'玻1')
    for j in (-1,1):
        box(.787+j*.513,-2.24,h+1.697,.055,.081,1.284,'白铝')
        box(.794,-2.232,h+1.716+j*.589,1.084,.093,.067,'白铝')
    box(.553,-2.241,h+1.787,.041,.058,1.164,'深铝')
    for k in range(2):
        x=.211+k*.721
        box(x,-2.066,h+2.628,.27,.217,.201,'玄')
        box(x,-2.181,h+2.628,.227,.051,.152,'白钢顶')

    # The access-door side, sill, and roof of the near cab appear
    # in the foreground as the eye rises above the return jib.
    box(-.501,-1.543,h+1.227,.064,.823,1.923,'深铝')
    box(-.534,-1.545,h+1.228,.035,.741,1.855,WHITE)
    box(-.554,-1.544,h+1.649,.029,.612,.796,'铁艺')
    box(-.571,-1.544,h+1.651,.023,.555,.742,'玻2')
    box(-.584,-1.319,h+1.183,.089,.192,.052,'铅灰')
    for k in range(5):
        box(-.554,-1.529,h+.432+k*.059,.034,.491,.026,'铅灰')
    for j in (-1,1):
        box(-.558,-1.192,h+1.23+.681*j,.069,.047,.179,STEEL)
        box(-.654,-1.414+j*.491,h+.738,.051,.051,1.228,'塔黄')
        box(-.582,-1.414+j*.491,h+1.346,.201,.049,.052,'塔黄')
    box(.231,-1.588,h+2.554,1.209,.761,.061,WHITE)
    for i in range(5):box(-.18+i*.187,-1.587,h+2.591,.09,.511,.034,'铅灰')
    # Heel plate, lifting yokes and two dark slots in the sheave cover.
    for s in (-1,1):
        box(-13.957,s*.49,h+1.188,.066,.163,2.409,'井道板')
        for z in (.432,1.875):
            rod((-14.026,s*.49,h+z),(-13.959,s*.49,h+z),.094,'旧铁',10)
            rod((-14.029,s*.49,h+z),(-14.012,s*.49,h+z),.051,STEEL,8)
        for j in range(4):
            x=-13.701+j*.863
            loop(x,s*.414,h+2.515,.102,.023,'旧铁',10,'y',0,pi)
        for j in range(2):
            x=-8.236+j*2.421
            box(x,s*.731,h+2.89,1.346,.374,.027,'吊箱')
            box(x,s*.731,h+2.91,.976,.224,.027,'旧铁')
            for k in range(8):
                box(x-.439+k*.125,s*.731,h+2.937,.082,.237,.042,'塔黄')
    for s in (-1,1):
        box(-7.014,s*1.053,h+2.92,4.413,.045,.111,'吊箱')
    for i in range(5):
        box(-8.822+i*.893,0,h+2.907,.05,1.027,.053,'吊箱')
    # Window-side narrow service step and turntable fasteners.
    box(-1.066,-1.876,h+.181,.834,.602,.078,'井道板')
    for j in range(8):
        box(-1.444+j*.111,-1.883,h+.227,.024,.552,.028,STEEL)
    for k in range(19):
        x,y=circ(0,0,1.081,tau*k/19)
        pole(x,y,h+.353,.102,.049,'旧铁',6)
    for i in range(3):
        z=h-1.42-.729*i
        for j in (-1,1):
            for k in (-1,1):
                x=.959*j
                rod((x,.729*k,z),(x+j*.139,.729*k,z),.079,'吊箱',8)
                rod((x+j*.117,.729*k,z),(x+j*.156,.729*k,z),.042,'铅灰',6)
    # Two small hoist guides on the back walkway.
    for s in (-1,1):
        box(-2.183,.756*s,h+2.212,.785,.381,.541,'吊箱')
        for j in range(5):
            box(-2.569,s*.752,h+2.023+j*.088,.051,.294,.027,'井道板')
        rod((-2.14,s*.756,h+1.418),(-2.14,s*.756,h+2.103),.128,'塔黄',8)
        path([(-2.119,s*.756,h+2.039),(-1.816,s*.72,h+1.817),
              (-1.236,s*.65,h+1.041),(-.751,s*.55,h+.833)],.037,'铁艺',6)

def loose_panels(x,y,a,n,seed_):
    # Some turnover stock in R148_006 is only partially nested.
    # Hand-place short packets, leaving the adjacent work alleys free.
    for i in range(n):
        z=DECK-.002+i*.136
        A=a+.217*sin(i*3.711+seed_)
        cy=.066*sin(i*1.76+seed_)
        cx=(.364 if i==n-1 else .114)*cos(i*5.652+seed_)
        X,Y=off(x,y,a,cx,cy)
        w=(1.317,1.762,1.978,1.522)[(i+seed_)%4]
        d=.519
        def P(t,l):return off(X,Y,A,t,l)
        box(X,Y,z+.022,w,d,.044,'铅灰' if i%2 else STEEL,A)
        for k in (-1,1):
            box(*P(0,k*d*.5),z+.08,w,.041,.118,STEEL,A)
            box(*P(k*w*.5,0),z+.078,.047,d+.032,.107,STEEL,A)
            box(*P(k*w*.237,0),z+.068,.031,d,.072,STEEL,A)
        if i+1==n and seed_%3!=0:
            box(*P(.037,0),z+.166,w*1.09,.118,.075,WOOD,A+.066)

def sorting():
    # A little spillover near selected racks and a short course of
    # pale flashing near a white frame. R148_006 and R148_007 indicate
    # which types are present, not every storage position.
    for k,(x,y,a,n) in enumerate([
            (-547.353,81.517,1.346,3),(-547.069,78.844,.199,1),
            (-549.261,83.571,-.097,4),(-552.437,80.169,1.731,6),
            (-578.873,95.003,.281,3),(-579.548,90.229,-.224,2),
            (-570.994,71.288,1.743,5),(-566.203,70.736,1.288,2),
            (-515.232,76.174,-.121,3),(-515.467,78.439,1.313,3),
            (-506.494,103.017,.289,6),(-508.344,102.134,-.241,1),
            (-475.899,92.019,.113,5),(-478.94,94.636,1.332,2),
            (-508.526,62.021,1.425,4),(-504.326,59.131,.17,2),
            (-550.164,54.308,1.794,3),(-553.011,56.247,-.162,6),
            (-572.209,110.241,.235,4),(-574.086,105.327,-.181,2),
            (-542.336,128.034,1.197,5)]):
        loose_panels(x,y,a,n,k)
    flush('周转料 · 散放与清点的短板')
    for x,y,a,n in [(-561.488,85.911,.015,2),(-545.911,107.345,-.036,1),
                     (-498.848,100.302,.031,2)]:
        for j in range(n):
            X,Y=off(x,y,a,0,j*.444)
            rod((*off(X,Y,a,-1.937,0),DECK+.182),(*off(X,Y,a,1.965,0),DECK+.182),.194,BLUE,12)
            for i in (-1,1):
                rod((*off(X,Y,a,i*1.246-.049,0),DECK+.182),
                    (*off(X,Y,a,i*1.246+.052,0),DECK+.182),.206,'铅灰',12)
    flush('周转料 · 盖片和卷带')
