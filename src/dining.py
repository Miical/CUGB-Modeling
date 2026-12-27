"""餐饮中心. R114_003 & R242_gif27 depict earlier cladding.
Use P012 to P020 for the current wrap, ribs, stair and two very
different entrances. Roof corrugations from R272_019.
"""
from civic import *
import park

L=4.068
Z=.608
H=Z+L*4+.296
def prepare():
    init();park.init()
    if '餐厅砂岩' not in mats:
        grid('餐厅砂岩','dedbd0','d5cfc4','a3988e',.805,.824,.011,.534,vertical=True)
        grid('餐厅陶板','994f38','895541','422922',.597,.61,.012,.642,vertical=True)
        grid('餐厅砖墙','995238','955441','9a7669',.083,.261,.0072,.77,.5,True)
        mat('肋板','818180',.414,.28)
        mat('餐厅玻璃','50616c',.116,.484,coat=.203)
        mat('楼梯玻璃','27766f',.163,.37,coat=.37)
        mat('店绿','649735',.486,.36)
        mat('彩钢','6e7b85',.51,.467)
sand='餐厅砂岩';red='餐厅陶板';br='餐厅砖墙'
def flute(x,y,z,w,h,a,m='肋板'):
    # narrow horizontal aluminium blades at the ends of the brick bays
    box(x,y,z,w,.147,h,'烟',a)
    for j in range(ceil(h/.109)):
        box(*off(x,y,a,0,-.101),z-h/2+j*.109,w,.109,.063,m,a)
def bands(x,y,w,a,n=4,length=7.71,detail=.73,levels=None):
    p,B=frames(x,y,a)
    N=ceil(w/length);d=w/N
    for j in (range(n) if levels is None else levels):
        z=Z+L*(j+.524)
        for i in range(N):
            t=(i+.5-N/2)*d
            window(*p(t,.021),z,d-.142,1.794 if n==4 or j!=2 else 2.648,a,'band','深铝',choice(['餐厅玻璃','玻3','亮2','玻1','餐厅玻璃','玻4']),embed=.127)
            if R.random()<detail:
                B(t,.251,z+1.014,d-.014,.539,.169,'花岗灰')
        B(0,.074,z-1.081,w,.291,.16,'铅灰')
def body():
    # Northeast hall, three level service block and south wing.
    plan=[(-211.39,29.975),(-175.886,29.975),(-170.328,33.955),(-170.328,76.269),(-211.39,76.269)]
    extrude(plan,0,H,sand)
    base(-198.9,42.354,.061,24.618,29.888,H-.028,sand)
    base(-196.84,52.91,.178,31.363,44.887,H-.396,br)
    base(-172.856,55.641,.115,5.617,42.643,H-.293,sand)
    # Leave a recess behind the north doors to a depth of about 3 m.
    base(-191.823,73.982,4.362,42.941,8.873,H-4.61,sand)
    for a,b in [(-213.294,-188.47),(-178.46,-170.353)]:
        base((a+b)*.5,73.982,.136,b-a,8.873,4.251,sand)
    extrude(plan,H-.05,.169,'灰白')
    base(-188.316,53.516,H,24.929,23.644,3.137,sand)
    for i in range(10):
        window(-175.834,43.243+2.215*i,H+1.671,1.994,1.912,pi/2,'band')
    for i in range(10):
        window(-198.556+2.171*i,41.669,H+1.668,1.919,1.533,0,'band')
    flush('四层基体与设备层')
    # folded standing seams alternating with deep roof ribs
    for x,y,w,d,z in [(-188.347,53.533,25.417,24.053,H+3.273),
            (-190.701,36.017,40.193,11.637,H+.113),(-191.318,71.689,39.671,12.45,H+.141),
            (-206.367,53.292,9.091,23.841,H+.127),(-172.926,53.149,5.204,23.433,H+.144)]:
        slab(x,y,z,w,d,.167,'彩钢')
        for k in range(int(w/.675)):
            x1=x+(k+.5)*.675-w/2
            box(x1,y,z+.063,.122,d,.088,'铅灰')
            box(x1+.163,y,z+.026,.037,d,.047,'铅灰')
            box(x1-.164,y,z+.026,.037,d,.047,'铅灰')
        for s in (-1,1):
            box(x+s*(w/2-.104),y,z+.148,.213,d,.405,'烟')
            box(x,y+s*(d/2-.159),z+.155,w,.317,.38,'铅灰')
        box(x,y,z+.134,w,.272,.075,'白钢顶')
    for i in range(7):
        x=-197.85+i*2.477
        slab(x,60.947,H+3.413,.972,.974,.169,'铅灰')
        put(units['vent'+str(i%2)],(x,60.947,H+3.464))
    for i in range(5):
        put(units['hvac2'],(-205.418,36.786+i*5.893,H+.21),pi/2)
    for j in [0,1,2]:
        path([(-199.517,.623*j+56.788,H+3.52),(-205.393,.623*j+56.778,H+3.52),(-205.393,.623*j+56.778,H+.736)],
             .186,'拉丝钢')
    flush('分段彩钢屋面与排烟风道')

def south_curve():
    x=-186.871;y=32.897;r=8.673
    # The transition at the SE corner reads differently from opposite
    # directions. In P013l the leading edge is above an open colonnade.
    start=-2.667;end=-.446;count=29;da=(end-start)/count
    p=[circ(x,y,r,start+i*da) for i in range(count+1)]+[(x+r*.922,y+5),(x-r*.965,y+5)]
    extrude(p,Z+3.173,H-Z-3.176,sand)
    for j in range(1,4):
        z=Z+L*(j+.428)
        for i in range(count):
            t=start+(i+.5)*da
            a=t+pi/2;X,Y=circ(x,y,r+.027,t)
            box(X,Y,z,.678,.086,2.127,choice(['餐厅玻璃','餐厅玻璃','烟灰玻璃','玻5','亮0']),a)
            pole(*circ(x,y,r+.111,t-da*.5),z-1.067,2.162,.025,'铝边',6)
            for h in [-1.032,.719,1.028]:
                box(*circ(x,y,r+.077,t),z+h,.687,.088,.054,'深铝',a)
        for h in [-.99,1.031]:
            arc(x,y,z+h,r+.155,.27,'铝边',start,end,count)
    for i in range(5):
        X,Y=circ(x,y,r-.754,start+.083+i*(end-start-.159)/4)
        pole(X,Y,Z-.027,3.342,.444,'石粉',22)
        pole(X,Y,Z-.093,.174,.498,'花岗灰',22)
    for i in range(3):
        r1=r+1.187-i*.428
        extrude([circ(x,y,r1,start+t*(end-start)/38) for t in range(39)]+[(x+8.426,y+1.114),(x-8.402,y+1.114)],
                .082+.168*i,.191,'花岗灰')
    base(x-.372,29.058,.537,13.512,4.565,3.377,sand)
    door(-188.954,26.732,Z,3.269,2.938,0,4,'深铝')
    # Shop sign from September 2026. Exact bay inferred.
    box(-188.954,26.397,3.349,3.362,.163,.487,'瓷白')
    box(-188.954,26.291,3.104,3.362,.07,.06,'店绿')
    text('好邻居',-188.805,26.291,3.36,1.717,.302,'店绿',depth=.013)
    for x1 in [-184.481,-182.352]:
        box(x1,26.443,1.632,1.728,.693,2.041,'铝窗')
        for i in range(15):box(x1,26.081,.759+i*.126,1.611,.041,.038,'深铝')
    for i in range(3):
        arc(x,y,.281+.168*i,r+1.139-.428*i,.062,'铅灰',start,end,43)
    flush('南门 · 浅色弧窗与架空层')
def south():
    base(-204.692,27.312,.114,19.831,6.788,13.474,br)
    base(-207.392,27.857,12.836,14.642,4.972,4.17,sand)
    for j in range(3):
        for i in range(2):
            window(-209.359+9.43*i,23.904,Z+L*(j+.49),8.173,1.88,0,'band','深铝')
    box(-204.778,23.639,6.93,.357,.724,13.491,'花岗灰')
    for x in (-213.674,-195.582):flute(x,23.851,6.841,1.521,13.614,0)
    base(-208.147,24.665,12.923,12.617,1.697,3.824,'铅灰')
    flute(-208.148,23.731,14.792,12.715,3.888,0)
    box(-208.162,23.622,14.824,10.297,.099,1.59,'烟')
    text('餐饮中心',-208.162,23.448,14.824,10.283,1.622,'白字',depth=.138,spacing=1.454,bevel=.015)
    box(-198.11,25.296,15.094,6.988,.281,3.162,'楼梯玻璃')
    rail(-204.652,23.911,-194.765,23.911,13.608,.793,1.27,'铝窗',8)
    # Southwest service rooms and the louvred corner.
    base(-214.636,30.552,.111,2.913,9.462,12.681,sand)
    for j in range(3):
        window(-214.726,25.813,2.618+j*4.073,1.016,1.819,0,'plain','深铝')
    door(-214.757,25.742,.137,1.967,3.012,0,2)
    slab(-214.692,24.846,4.183,3.541,2.226,.797,sand)
    base(-195.391,27.381,.066,1.647,5.941,17.604,sand)
    base(-178.867,30.458,0,1.271,4.441,17.635,sand)
    # The oblique connection continues with a side door and staggered step.
    x,y,a=-173.729,29.94,.538
    pos,B=frames(x,y,a)
    B(0,-2.412,6.971,12.347,4.756,13.582,br)
    bands(x,y,12.264,a,3,5.669,.0,[1,2])
    door(*pos(-3.215,.098),Z,4.198,3.001,a,4,'深铝')
    window(*pos(2.479,.11),2.289,4.775,2.214,a,'band','深铝',embed=.211)
    B(-3.09,.771,4.12,6.064,1.715,.669,sand)
    B(0,.554,.334,12.651,1.166,.566,'石板')
    steps(*pos(0,1.127),.102,12.746,3,.306,.172,a,hand=False)
    for i in range(3):B(0,1.367+.306*i,Z+.009-i*.172,12.77,.061,.021,'烟')
    for i in (-1,1):flute(*pos(i*5.781,.052),6.865,.661,13.474,a)
    flush('西南角 · 餐饮中心外墙字与红砖翼')
    south_curve()

def east():
    a=pi/2
    # South end projects sideways from the cladding. North half is masked
    # by rows of ginkgo and evergreens on the square.
    base(-170.124,39.557,.114,7.143,12.211,13.51,br)
    bands(-166.53,39.512,11.517,a,3,11.8,0)
    for y in [33.567,45.398]:flute(-166.462,y,6.827,.686,13.676,a)
    for i in range(2):
        for j in range(3):window(-167.841-i*2.028,45.67,Z+L*(j+.511),1.388,1.86,pi,'band','深铝')
        put(units['pipe'],(-169.504,45.985,4.247+i*L),pi)
    slab(-170.079,39.541,13.753,7.525,12.651,.287,'烟')
    roof(-170.152,39.503,13.802,7.241,12.328,0)
    bands(-170.042,43.46,17.396,a,4,8.981,.18)
    bands(-170.036,68.572,15.318,a,4,6.464,.19,[1,2,3])
    base(-170.431,76.339,.112,5.378,4.302,13.008,br)
    for i in range(3):
        window(-167.723,76.418,2.581+i*L,2.814,1.867,a,'band','深铝')
    slab(-170.538,76.326,13.337,6.04,4.86,.321,'铅灰')
    for i in range(4):
        z=Z+L*i
        slab(-168.275,51.501,z+3.516,3.715,3.343,.297,red)
        rail(-166.491,49.872,-166.491,53.171,z+3.515,.971,1.36,'铅灰',6)
        rail(-170.084,49.871,-166.48,49.871,z+3.52,.965,1.36,'铅灰',6)
        door(-169.968,51.435,z-.11,2.717,3.137,a,2)
    for n in (0,1):
        base(-169.535,64.217+n*7.102,.115,1.631,7.127,3.237,sand)
        slab(-168.812,64.217+n*7.102,3.592,3.093,7.082,.416,sand)
        for j in range(5):window(-168.703,61.562+n*7.102+1.359*j,2.011,1.266,2.117,a,'band','深铝')
    # Shelter and steps under the return stair screen
    slab(-168.114,56.66,Z,4.423,7.985,.497,'素石')
    steps(-165.899,56.632,.104,7.963,3,.333,.168,a,hand=False)
    base(-169.676,56.783,.095,5.351,7.897,H+3.858,red)
    base(-166.942,55.864,.231,.413,5.808,H+4.231,red)
    base(-166.911,60.269,.189,.321,1.377,H+4.226,red)
    base(-166.927,59.164,3.611,.317,.957,16.684,'楼梯玻璃')
    door(-166.668,58.945,Z,2.632,2.985,a,2,'深铝')
    for i in range(2):window(-168.994,60.821,7.149+i*7.209,2.873,6.992,pi,'band','深铝','楼梯玻璃')
    flush('东侧 · 红陶楼梯、转角挑廊、条窗')
    for j in range(4):
        x=-165.812;y=46.22+j*.751
        box(x,y,.631,.661,.716,1.128,'国槐' if j else '银灰')
        box(x,y,1.208,.733,.74,.104,'青' if j else '灰白')
        for k in (-1,1):pole(x-.334,y+k*.341,.257,.91,.032,'玄')
        box(x+.341,y,.824,.026,.32,.233,'白字')
    flush('分类垃圾箱')
def portico():
    # P019f: four pairs of folding doors, fixed sidelights and five
    # narrow dark profiles beneath the silver lettering. The room beyond
    # the second door line and temporary messaging are not reconstructed.
    mat('食堂 · 阳极铝','414146',.282,.55)
    mat('食堂 · 门楣字','efece7',.216,.624,.044,coat=.307)
    mat('食堂 · 门厅墙','c6bcaa',.638,.034,.054)
    mat('食堂 · 吊顶灯','ffe3b1',.351,.146,2.919)
    mat('食堂 · 内门','434444',.201,.533,.032,coat=.33)
    glass=mat('食堂 · 玻璃','afb8ba',.067,.576,.004,spec=.602,coat=.237)
    nt=glass.node_tree;sh=nt.nodes.get('Principled BSDF')
    out=nt.nodes.get('Material Output');out.location=(780,243)
    clear=nt.nodes.new('ShaderNodeBsdfTransparent');clear.location=(170,-166)
    clear.inputs['Color'].default_value=(.905,.957,.997,1)
    mix=nt.nodes.new('ShaderNodeMixShader');mix.location=(465,188)
    mix.inputs[0].default_value=.582
    nt.links.new(sh.outputs[0],mix.inputs[1]);nt.links.new(clear.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],out.inputs[0])
    frame='食堂 · 阳极铝';tr='食堂 · 玻璃'
    x=-183.464;y=79.785
    p,B=frames(x,y,pi)
    height=.698
    B(0,-1.668,.353,10.184,3.682,.698,'花岗灰')
    for j in range(4):
        top=height-.136*j
        B(0,.334+j*.306,.5*top,10.452+j*.116,.325,top,'花岗灰')
        B(0,.486+j*.306,top-.019,10.46+j*.116,.041,.036,'中灰')
    for sign in (-1,1):
        B(sign*5.002,-1.689,2.417,.197,3.538,4.22,'食堂 · 门厅墙')
        B(sign*4.98,-1.692,1.127,.208,3.574,.961,'灰面')
    B(0,-1.747,4.384,10.091,3.764,.184,'食堂 · 门厅墙')
    for i in (-1,0,1):
        for d in (-.579,-2.261):
            B(3.111*i,d,4.284,1.216,.586,.09,'白铝')
            B(3.111*i,d,4.23,1.131,.512,.042,'食堂 · 吊顶灯')
            gx,gy=p(3.111*i,d)
            lamp=practical('餐厅 · 前厅顶光',(gx,gy,4.133),42,
                           (1.,.783,.494),.283,(gx,gy+.713,1.02),103,5.413)
            lamp.data['常亮瓦']=27.4
            lamp.visible_glossy=False
    # Inner sliding bank and a lit information board are visible
    # between the outer leaves. These details are approximate.
    B(0,-3.39,2.422,9.997,.28,3.898,'食堂 · 门厅墙')
    for i in range(8):
        t=(i-3.5)*1.102
        B(t,-3.213,2.383,1.104,.179,3.396,frame)
        B(t,-3.112,2.274,1.015,.046,2.852,'食堂 · 内门')
        B(t,-3.059,2.845,1.025,.062,.063,frame)
        if i in (0,7):
            B(t,-3.074,2.091,.762,.076,1.065,'灰面')
            B(t,-3.037,2.443,.719,.022,.241,'地大蓝')
            for j in range(5):B(t,-3.032,2.223-.111*j,.51,.031,.014,'铅灰')
    # Ground floor. Keep a slight asymmetry in the angle of the doors.
    opening=[-4.094,-2.061,0,2.06,4.095]
    edges=[-4.911,*opening,4.911]
    for t in edges:B(t,.036,2.469,.114,.206,3.611,frame)
    for z in (3.279,4.214):B(0,.04,z,9.91,.191,.106,frame)
    def sheet(l,r,z,h):
        quad((*p(l,.068),z),(*p(r,.068),z),(*p(r,.068),h),(*p(l,.068),h),tr)
    for l,r in zip(edges,edges[1:]):
        sheet(l,r,3.311,4.192)
        if abs(l+r)>8:sheet(l,r,.691,3.302)
    for i in range(4):
        for j in (-1,1):
            t=opening[i+(j==1)]-j*.1
            a=pi*.5+j*[.113,.098,.057,.114][i]
            u,V=frames(*p(t,.023),a)
            # a near pi/2 points to y+, side of hinge nearest the street.
            quad((*u(-.927,0),.768),(*u(-.012,0),.768),(*u(-.012,0),3.169),(*u(-.927,0),3.169),tr)
            for d in (-.941,0):V(d,0,1.969,.072,.069,2.487,frame)
            for z in (.795,3.157):V(-.47,0,z,.943,.067,.118,frame)
            for z in (.914,2.906):
                rod((*p(t+j*.077,.036),z),(*u(-.028,0),z),.036,'铅灰')
            V(-.826,-j*.102,1.825,.028,.026,.816,'不锈钢')
            for z in (1.476,2.178):V(-.826,-j*.05,z,.031,.114,.034,'不锈钢')
    # Upper band and black slatted fascia. The strokes stand away from
    # the back-plate by a few centimetres on the ends of short studs.
    B(0,-.387,4.673,10.133,1.223,.844,'深铝')
    B(0,.283,4.673,9.9,.151,.781,'深铝')
    for i in range(6):B(0,.285,4.329+i*.13,10.143,.165,.059,'食堂 · 阳极铝')
    for t in range(6):
        for z in (4.476,4.816):B((t-2.5)*1.42,.374,z,.124,.071,.034,frame)
    text('地大餐饮中心',x,y+.41,4.662,7.894,.736,'食堂 · 门楣字',pi,.057,'书',spacing=1.38,bevel=.006)
    for i in range(13):
        B((i-6)*.781,-.647,5.615,.064,.147,1.412,frame)
    B(0,-.649,5.856,9.444,.152,.062,frame)
    B(0,-.601,6.311,9.44,.368,.132,'灰面')
    # Golden moveable queuing poles with bright red straps (P019f).
    for j,offset in enumerate((-2.92,.249,3.662)):
        y0=82.794+(j%2)*1.381
        for a in (-1,1):
            X=x+offset+a*1.049
            pole(X,y0,.146,.948,.031,'鎏金')
            pole(X,y0,.146,.064,.191,'鎏金',18,.144)
            pole(X,y0,1.016,.098,.051,'门铜',14)
            blob(X,y0,1.124,.051,.051,.041,'鎏金')
        box(x+offset,y0,1.038,2.079,.031,.086,'红漆')
    flush('北门 · 四对敞开的门扇与金属字')

def north():
    # P018b looks back at the north-west corner. Count the alternating
    # tapered piers on both sides of the entrance. Walking west into y+.
    base(-203.668,70.072,.044,23.437,17.468,13.16,br)
    for x,y,w,n,a in [(-205.932,78.844,18.948,6,pi),(-215.421,70.104,16.949,5,-pi/2),(-173.22,78.546,10.938,3,pi)]:
        p,B=frames(x,y,a)
        d=w/n
        for i in range(n+1):
            t=(i-n/2)*d
            B(t,.263,6.672,.943,.716,13.079,sand)
            B(t,.629,6.777,.105,.122,12.839,'灰粉刷')
            if i==n:break
            for j in range(3):
                window(*p(t+d/2,.041),Z+L*(j+.469),d-.971,1.812,a,'band','深铝')
                B(t+d/2,.116,Z+L*(j+.937),d-.879,.184,1.936,br)
        B(0,.49,13.216,w+.765,1.842,.338,'铅灰')
        for t in [-w/2,w/2]:flute(*p(t,.674),6.614,1.257,13.246,a)
    # Recessed northern entrance with the low word-mark on dark strips.
    base(-193.404,75.941,.064,7.314,7.237,H+3.351,red)
    base(-190.941,79.554,4.762,1.521,.121,13.516,'玻1')
    for i in range(3):box(-190.933,79.621,8.231+4.152*i,1.547,.238,2.214,'花岗灰')
    base(-183.463,75.834,4.314,11.433,6.187,H-4.438,br)
    for side in (-1,1):base(-183.463+5.341*side,75.834,.028,.752,6.187,4.396,br)
    bands(-183.36,78.979,10.822,pi,4,11.051,.133,[1,2])
    for i in range(5):window(-187.74+i*2.151,79.017,14.958,1.546,1.636,pi,'band','深铝',embed=.136)
    flush('北门上方窗列与两翼')
    portico()
    lots.cycles(-202.987,80.969,29,pi,ratio=.182,z=.149)
    flush('餐厅北侧停车场')
    for x in (-186.15,-181.192):
        practical('餐饮北门',(x,80.321,4.081),142,(1,.809,.525),.386,(x,82.535,.498),spread=112)
def west():
    # Roof vents on the cooking wing and paired duct stacks facing the hotel.
    base(-213.388,47.668,.08,4.788,29.497,H-.447,'办公基墙')
    for j in range(4):
        for i in range(6):
            y=35.442+4.633*i
            if i%3==2 and j==0:door(-215.866,y,.202,3.212,3.335,-pi/2,4)
            else:window(-215.806,y,2.657+j*L,2.947,1.686,-pi/2,'band','铝窗')
    for i in range(4):
        y=36.312+5.64*i
        x=-216.241
        pole(x,y,2.313,15.427,.697,'铅灰',18)
        for j in range(11):pole(x,y,2.948+j*1.443,.096,.756,'深铝')
        bar((x,y,2.578),(-214.847,y,2.57),1.338,1.279,'铅灰')
        bar((x,y,17.739),(-210.96,y,17.732),1.413,1.342,'拉丝钢')
        pole(x,y,17.662,.775,.738,'烟',16)
    slab(-213.915,47.974,H-.192,5.823,30.549,.389,'屋面')
    slab(-204.623,70.394,13.373,22.424,17.681,.327,'彩钢')
    for j in range(35):box(-214.896+j*.529,70.584,13.406,.164,17.254,.073,'铅灰')
    for j in range(6):put(units['hvac1'],(-214.381,34.857+j*4.257,H-.063))
    for i in [0,1]:
        visor(-215.887,45.143+i*13.534,3.643,5.642,2.022,-pi/2)
    flush('厨房西立面 · 灰肋与排烟')
def build():
    prepare();seed('餐饮')
    collection('08 · 会务与后勤/餐饮中心')
    with place('地大餐饮中心 · 四层',way=688) as ob:
        ob['校准']='校景 R114，现况 P012–020，屋面 R272_019。R252_036 便利店在学一南侧，外部标志位置推定。'
        body();east();north();west();south()
    with place('餐饮 · 南侧场地与北门通道'):
        slab(-193.177,22.396,.138,46.684,9.425,.146,'石径')
        slab(-191.778,84.541,.147,52.642,11.989,.162,'院铺')
        slab(-218.243,73.459,.122,3.148,20.671,.162,'通砖')
        for j in range(4):blob(-216.323,78.746+j*1.21,.469,.381,.381,.383,'石粉',14,8)
        lots.cycles(-209.565,20.691,18,z=.139)
        lots.cycles(-174.695,22.579,10,z=.139)
        lots.cycles(-217.576,68.673,9,pi/2,z=.124)
        flush('通路与拦车球')
