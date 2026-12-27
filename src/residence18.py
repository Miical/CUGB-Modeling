"""学十八楼。

P017b、P018l、P019r 确认十二跨主楼与六跨侧翼、端部转角挑台。
P121 南门两层通高，门斗纵深按四跨宽度作透视估算。R112、R242 bg25
为较早的北庭照片，R612 明确学十八楼地上十六层。保留旧照的北庭
玻璃梯间并参考新全景的黄墙、白框、外加栏杆。侧翼西端及顶面为估计。
"""
from dormkit import *
import lots

X=-255.821
Y=129.583
BAY=3.435
STOREY=3.184
FLOOR=.136
PAVE=.127
LANDING=PAVE+7*.144
WHITE='十八白框'
LATTICE='十八护栏'
PANEL='十八门套'
WINGS=[(-271.316,10.23,-1),(-239.367,8.312,1)]

def balcony(k):
    # One full-depth bay, measured from its back wall. The divider and
    # horizontal slab are independent continuous runs in outer().
    window(.593,-.071,1.933,1.725,1.556,0,'band','白铝',detail=2,embed=.11)
    door(-.969,-.042,.216,.991,2.425,0,1,'铝边',full=False)
    for i in range(5):
        box(0,-1.587,.349+i*.203,BAY,.054,.041 if i<4 else .068,LATTICE)
    for t in (-1.017,-.024,1.02):
        box(t,-1.578,.748,.042,.044,.959,LATTICE)
    if k==0:
        box(0,-1.601,.562,BAY-.11,.095,.641,'铅灰')
        for i in range(16):
            x=(i-7.5)*.201
            box(x,-1.574,2.11,.039,.061,1.943,'深铝')
            for j in (-1,1):
                z=2.09+j*.916
                bar((x-.102,-1.576,z),(x,-1.579,z-j*.163),.034,.032,'铅灰')
                bar((x+.101,-1.576,z),(x,-1.579,z-j*.163),.032,.032,'铅灰')
    else:
        # Narrow vertical bars and mid rail run to the ceiling all the way
        # up in P017 and P121. Service screens remain behind the bronze rails.
        for i in range(25):
            box((i-12)*.133,-1.529,2.11,.019,.019,1.917,'白钢网')
        for z in [1.191,2.166,3.027]:box(0,-1.532,z,BAY-.116,.033,.036,'白铝')
        if k not in (4,8):
            t=.721 if k%3 else -.777
            box(t,-1.226,.712,1.373,.474,.867,'烟')
            # Two saddles stand on the outer slab and carry the screen.
            for i in (-1,1):box(t+.513*i,-1.226,.246,.104,.307,.123,'铝窗')
            for i in range(7):box(t,-1.494,.344+i*.118,1.372,.072,.052,'铝窗')
            if k%2:box(t,-1.486,.567,1.447,.075,.626,'银灰')
        rod((-BAY*.5,-1.123,2.65),(BAY*.5,-1.123,2.65),.019,'铝边',6)
        fabrics=['象牙','深蓝','灰粉刷','烟','天蓝漆','红漆','藏青','杏','碳黑']
        if k in (1,2,5,6,7,9,10):
            for j in range((2,3,1,2)[k%4]):
                clothing(-.719+.76*j+u(-.154,.085),-1.122,2.469,u(.387,.534),
                         u(.569,.94),choice(fabrics))
        if k in (4,8):
            fabric(u(-.503,.541),-1.597,1.191,1.137,.665,choice(fabrics))
    return flush('学十八 · '+('首层折格' if not k else '挂衣阳台 %02d'%k),True)

def outer(assets,x,y,a,n,main=False):
    p,B=frames(x,y,a)
    pitch=BAY if main else 17.744/n
    w=pitch*n
    depth=1.741 if main or a<0 else 1.414
    scale=depth/1.741
    for j in range(16):
        z=FLOOR+j*STOREY
        for i in range(n):
            if j<2 and main and 4<=i<8:continue
            t=(i+.5-n/2)*pitch
            put(choice(assets[1:]) if j else assets[0],(*p(t,.024),z),a,(pitch/BAY,scale,1))
        spans=[(s*4*pitch,4*pitch) for s in (-1,1)] if main and j<=2 else [(0,w)]
        for t,width in spans:
            B(t,depth*.47,z+.091,width+.091,depth*1.069,.234,WHITE)
            B(t,depth-.068,z+.044,width+.123,.171,.322,WHITE)
        for s in [-1,1]:
            t=s*(w/2-.048)
            for k in range(5):
                B(t,depth*.48,z+.341+.203*k,.048,depth-.116,.042 if k<4 else .067,LATTICE)
            B(t,depth-.147,z+.683,.049,.062,1.028,LATTICE)
            for k in range(10):
                B(t-s*.024,depth*(k+.67)/11.16,z+2.097,.023,.024,1.946,'白钢网')
            for h in [1.198,2.166,3.027]:B(t,depth*.47,z+h,.034,depth-.101,.036,'白铝')
    for i in range(1,n):
        t=(i-n/2)*pitch
        low=6.813 if main and 4<i<8 else .049
        high=51.351
        z=(low+high)*.5
        B(t,depth*.426,z,.182,depth*.962,high-low,WHITE)
        B(t,depth-.127,z,.419 if i%2 else .227,.324,high-low,WHITE)
        if not i%2 and low<4 and not (main and i in (4,8)):
            for j in [0,1]:
                bottom=FLOOR+j*STOREY+.26
                B(t,depth+.044,bottom+.435,.425,.117,.934,'银灰')
                for k in range(6):B(t,depth+.114,bottom+.136*k,.435,.047,.05,'烟')
    B(0,depth*.446,51.342,w+.174,depth+.409,.613,WHITE)
    B(0,depth+.118,51.587,w+.219,.107,.168,'白铝')
    flush('学十八 · '+('南侧十二跨' if main else '六跨侧翼')+'及敞开转角')

def lobby():
    # Only the sightline behind the two sets of doors in P121 is modeled.
    # Keep a single closed interior wall behind the white waiting area.
    p,B=frames(X,Y,0)
    lo=LANDING
    w=12*BAY
    for s in (-1,1):
        base(X+s*(w*.25+1.439),136.452,.031,w*.5-2.878,13.738,3.648,'十八赭')
    base(X,138.341,.031,5.759,9.96,3.648,'十八赭')
    base(X,136.452,3.673,w,13.738,47.585,'十八赭')
    B(0,-1.543,(lo+.121)/2,5.783,4.476,lo-.12,'灰白')
    B(0,-1.807,lo+.003,5.826,4.096,.023,'院铺')
    B(0,-1.771,3.579,5.816,4.267,.222,'白铝')
    B(0,-3.713,2.329,5.782,.211,2.605,'灰白')
    B(0,-3.571,2.219,2.071,.242,2.241,'银灰')
    for s in (-1,1):
        B(s*2.812,-1.741,2.346,.21,4.171,2.647,'白铝')
        B(s*2.762,-1.722,1.264,.143,4.246,.263,'铅灰')
        B(s*.474,-3.416,2.224,.929,.144,2.216,'深铝')
        B(s*.474,-3.327,2.394,.807,.043,1.765,'十八灰玻')
        B(s*1.585,-1.792,3.467,.611,1.124,.032,'十八厅灯')
        light=practical('学十八 · 厅内方灯',(*p(s*1.493,-1.943),3.122),31,
                        (.914,.954,1),.336,range_m=5.96)
        light.data['常亮瓦']=44
    for j in range(3):
        B(-2.284,-.824-j*.694,1.555,.428,.612,.095,'铝窗')
        B(-2.493,-.824-j*.694,1.84,.073,.598,.609,'深铝')
        B(-2.241,-.824-j*.694,1.337,.086,.359,.404,'银灰')
    B(2.367,-2.206,1.615,.577,1.942,1.005,'银灰')
    B(2.298,-2.22,2.136,.772,2.145,.068,'灰粉刷')
    flush('学十八 · 南门可见前厅')

def clear_pane():
    # A single plane avoids internal refraction and gives the thin leaf
    # a stable, lightly tinted view of the shallow modeled lobby.
    m=mat('十八门玻','8ba09f',.064,.611,coat=.332)
    nt=m.node_tree
    out=nt.nodes.get('Material Output')
    surf=nt.nodes.get('Principled BSDF')
    mix=nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=.583
    clear=nt.nodes.new('ShaderNodeBsdfTransparent')
    clear.inputs[0].default_value=(.943,.98,.966,1)
    clear.location=(92,-421)
    mix.location=(435,166)
    out.location=(647,166)
    nt.links.new(surf.outputs[0],mix.inputs[1])
    nt.links.new(clear.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],out.inputs[0])

def glass():
    p,B=frames(X,Y,0)
    lo=LANDING
    hi=6.491
    # Rear glass wall, paired door leaves, side door, and the small opening
    # in the eastern pane. Interior fittings and notices are schematic.
    for a in (-1,1):B(a*4.796,.178,(lo+hi)*.5,4.066,.259,hi-lo,'深铝')
    B(0,.178,5.074,5.734,.259,2.882,'深铝')
    bounds=[-6.746,-6.077,-4.507,-2.737,-.911,.911,2.737,4.507,6.077,6.746]
    levels=[lo,2.473,3.753,5.228,hi]
    for j,(t,b) in enumerate(zip(bounds,bounds[1:])):
        B(t,.39,(lo+hi)*.5,.038,.068,hi-lo,'黑钢')
        for k,(l,h) in enumerate(zip(levels,levels[1:])):
            if j in (1,3,4,5) and k<2:continue
            B((t+b)/2,.329,(l+h)/2,b-t-.028,.041,h-l-.022,
              choice(['十八青玻','十八青玻','隔光玻璃','十八灰玻']))
    for z in levels:
        if z==2.473:
            for s in [-1,1]:B(s*4.653,.39,z,4.114,.073,.036,'深铝')
        else:B(0,.39,z,13.671,.083,.046,'深铝')
    B(0,.41,2.361,1.792,.143,2.51,'十八灰玻')
    for s in [-1,1]:
        B(s*2.828,.501,2.427,.272,.293,2.703,'十八拉丝')
        for k in [-1,1]:
            t=s*1.795+k*.448
            face([(*p(t+dx,.467),h) for dx,h in [(-.442,lo),(.442,lo),(.442,3.467),(-.442,3.467)]],'十八门玻')
            B(t,.511,1.141,.891,.079,.077,'拉丝钢')
            B(t,.516,3.438,.895,.069,.193,'铝窗')
            B(t,.487,2.301,.898,.022,.096,'铝边')
            B(t-.131,.503,2.301,.199,.019,.029,'海蓝')
            x=X+t-k*.364
            pole(x,Y-.681,1.857,1.046,.023,'亮钢',10)
            for l in [1.883,2.863]:rod((x,Y-.687,l),(x,Y-.462,l),.021,'拉丝钢')
    B(0,.525,3.618,5.954,.279,.272,'十八拉丝')
    door(*p(-5.542,.34),lo,1.023,2.26,0,1,'铅灰')
    B(-4.764,.374,2.339,.517,.056,2.471,'十八灰玻')
    B(5.318,.458,2.456,1.666,.108,.984,'黑钢')
    B(5.318,.532,2.456,1.535,.071,.844,'十八灰玻')
    B(5.319,.578,2.461,.037,.035,.866,'深铝')
    B(5.318,.606,1.981,1.749,.245,.072,'深铝')
    B(3.239,.431,2.694,.432,.049,.654,'深蓝漆')
    for i in range(11):B(3.237,.465,2.948-i*.049,.343,.022,.018 if i%4==0 else .008,'银灰')
    pole(X-6.131,Y-.713,lo,.702,.179,'深铝',14)
    pole(X-6.131,Y-.713,lo+.654,.052,.181,'铝窗',14)
    pole(X-6.131,Y-.713,lo+.703,.009,.112,'玄',14)
    flush('学十八 · 双扇门、值班窗与深色玻璃格')

def portal():
    p,B=frames(X,Y,0)
    lo=LANDING
    hi=6.491
    # The piers recede at the bottom, but remain vertical in front view.
    # Clad using individual trapezoids with recessed horizontal joints.
    def dist(z):
        return 2.676+.942*(z-lo)/(hi-lo)
    panel_end=3.624
    for s in (-1,1):
        t=s*6.879
        levels=[lo-.027,1.941,3.036,4.381,5.464,hi+.008]
        for bottom,top in zip(levels,levels[1:]):
            for j in range(3):
                t0,t1=t-.179,t+.179
                group=[]
                for z in [bottom+.005,top-.005]:
                    v=.214+j*.957
                    f=dist(z) if j==2 else v+.944
                    group.extend([(*p(b,d),z) for b,d in [(t0,f),(t1,f),(t1,v),(t0,v)]])
                mesh(group,boxfaces,PANEL)
        B(t,1.187,(lo+hi)*.5,.318,2.339,hi-lo+.024,'深铝')
    # Four recessed light wells, two rows of small downlights.
    for i in range(9):
        t=(i-4)*1.578
        for j in range(4):
            d=.282+(j+.5)*.831
            if i%2 and j in [1,2]:continue
            B(t,d,6.626,1.565,.818,.273,PANEL)
            if i%2:pole(*p(t,d),6.477,.017,.122,'冷灯',12)
        if i%2:
            B(t,1.944,6.803,1.573,1.657,.109,'铝边')
            for k in [1,-1]:
                B(t+k*.763,1.945,6.628,.041,1.635,.265,'灰白')
                B(t,1.945+k*.812,6.617,1.563,.041,.247,'灰白')
        B(t,panel_end,6.655,1.566,.127,.339,PANEL)
    B(0,1.814,6.814,14.279,3.861,.114,'防水')
    B(0,3.638,6.863,14.238,.111,.123,'铝边')
    deck=2.914
    B(0,(deck-.06)*.5,(lo+.055)*.5,14.852,deck+.075,lo-.055,'花岗灰')
    for i in range(7):
        top=lo-.144*i
        d=deck+(.5+i)*.328
        B(0,d,(.062+top)*.5,14.856,.329,top-.062,'十八阶石')
        B(0,d+.16,top-.029,14.869,.064,.052,'花岗灰')
        B(0,d+.113,top+.001,14.844,.023,.008,'檐口')
    for s in (-1,1):
        x=X+s*7.114
        for j in (0,3,6):
            d=deck+(.423+j)*.328
            z=lo-.144*j
            pole(x,Y-d,z-.028,.974,.031,'亮钢')
            pole(x,Y-d,z,.044,.073,'不锈钢')
        for height in (.276,.631,.944):
            r=.037 if height>.7 else .021
            rod((x,Y-deck-.139,lo+height),(x,Y-deck-2.102,lo+height-.86),r,'亮钢',10)
    for dx in (-3.161,3.161):
        practical('学十八 · 雨篷筒灯',(*p(dx,1.987),6.396),107)
    flush('学十八 · 七级台阶、斜包板与四个灯井')
    glass()

def courtwall(x,y,a,w,n,center=False,end=0):
    p,B=frames(x,y,a)
    pitch=w/n
    B(0,.081,3.278,w+.116,.25,6.417,'办公基墙')
    B(0,.132,28.916,w+.064,.268,44.942,'十八赭')
    for j in range(16):
        z=FLOOR+1.715+STOREY*j
        if j>0:
            B(0,.229,z+1.452,w+.097,.267,.193,WHITE)
        if end:
            window(*p(end*(w*.5-1.338),.29),z+.083,1.211,1.918,a,'band','白铝',detail=1,embed=.091)
            if j<2:
                for k in [0,1]:
                    B(w*(-.172+k*.227),.238,z,.023,.078,3.194,'烟')
            continue
        for i in range(n):
            if center and i in (n//2,n//2-1):continue
            t=(i+.5-n/2)*pitch
            window(*p(t,.293),z+.097,1.636 if w<14 else 1.732,1.639,a,'band','铝边',detail=1,embed=.093)
    if center:
        curtain(*p(0,.391),6.141,2.319*pitch,45.184,5,28,a,.013)
        for s in (-1,1):
            B(s*1.161*pitch,.567,28.879,.291,.533,45.348,WHITE)
        # R112: shaded two-storey portal at the foot of the glazed stair.
        B(0,1.134,3.374,9.176,1.986,6.182,'深铝')
        curtain(*p(0,2.142),.295,9.073,6.013,6,4,a,0)
        for s in [-1,1]:
            curtain(*p(s*4.591,1.287),.296,1.788,6.014,2,4,a+s*pi/2,0)
            B(s*4.491,2.204,3.27,.209,.352,6.25,'铅灰')
        B(0,1.337,6.492,9.802,2.594,.299,'檐口')
        door(*p(0,2.322),1.214,5.819,2.927,a,6)
        platform(*p(0,2.458),a,8.698,7,.834,True,dz=.156,dy=.314)
        practical('学十八 · 内庭门厅',(*p(0,2.641),5.997),161)
    B(0,.168,51.437,w+.123,.429,.543,WHITE)
    flush('学十八 · '+('北向玻璃梯间' if center else '北端窄窗' if end else '内庭侧墙'))

def roof_deck():
    # The warm-coloured box rises about two metres above the white frame
    # in the centre of R302_001. Its width and hidden back are estimates.
    cx=-254.963
    cy=136.406
    slab(X,136.464,51.331,12*BAY-.113,13.613,.159,'天台砖')
    base(cx,cy,51.292,16.318,7.866,5.376,'十八赭')
    slab(cx,cy,56.786,16.462,8.057,.153,WHITE)
    slab(cx,cy,56.812,16.148,7.756,.056,'屋面')
    grille(cx+8.169,cy+.147,54.386,2.738,1.841,13,'铅灰',pi/2)
    door(cx,cy+3.956,51.347,1.353,2.21,pi,2,'铅灰')
    for i in range(3):
        put(units['hvac1'],(cx+.412+2.192*i,141.946,51.323),pi)
    box(cx+2.604,141.103,51.633,6.886,.314,.312,'银灰')
    for d in (-3.064,-1.121,1.121,3.064):
        base(cx+2.604+d,141.103,51.316,.117,.329,.183,'铅灰')
    for s in [-1,1]:
        for j in range(2):put(units['vent'+str(j)],(cx+s*13.134,132.093+j*6.173,51.324),scale=.89)
    flush('学十八 · 主楼屋顶及凸起机房')

def roofs():
    roof_deck()
    for x,w,s in WINGS:
        roof(x,148.842,51.342,w-.081,11.013,0)
        base(x,149.232,51.281,w-.913,4.685,2.559,'十八赭')
        slab(x,149.232,53.976,w-.595,4.934,.166,WHITE)
        grille(x,146.875,52.524,1.831,1.761,13)
        # Frame turns up at both corners and continues past the lower stair roof.
        for y in (129.786,137.012,145.097,154.238):
            for a in (-1,1):
                box(x+a*(w*.5-.201),y,52.711,.381,.366,3.299,WHITE)
        for a in (-1,1):
            box(x+a*(w*.5-.201),142.03,54.163,.376,24.661,.628,'白铝')
            box(x,a*12.217+142.016,54.183,w,.414,.641,'白铝')
        for y in (132.241,140.187,147.255,152.771):
            pt=x+s*(w*.5-.21)
            rod((pt,y,54.126),(pt+s*1.143,y,54.741),.023,'深铝')
            rod((pt,y,53.874),(pt+s*.927,y,54.625),.023,'锈钢')
    for y in (129.791,143.131):
        for j in range(1,5):box(-266.202+j*4.536,y,52.74,.391,.367,3.301,WHITE)
        box(-254.861,y,54.162,22.984,.416,.64,'白铝')
    for j in range(2):put(units['hvac1'],(-239.367+2.106*(j-.5),148.982,53.971),scale=.866)
    flush('学十八 · 透空顶框与机房')

def returning(x,s):
    a=s*pi/2
    p,B=frames(x,132.943,a)
    B(0,.083,3.27,6.861,.216,6.446,'十八下墙')
    for j in range(16):
        z=FLOOR+1.679+STOREY*j
        if j>0:B(0,.076,z+1.455,6.862,.24,.202,WHITE)
        if j or s>0:
            window(*p(s*2.168,.217 if j<2 else .024),z+.059,1.257,1.961,a,'band','铝边',detail=1,embed=.031)
        else:
            door(*p(0,.232),.283,3.378,2.527,a,4)
            B(0,.849,3.085,4.439,1.763,.247,'办公基墙')
            B(0,.736,.182,4.296,1.417,.208,'花岗灰')
    plaque(18,*p(-s*2.079,.219),5.234,a)
    B(-s*2.084,.238,4.39,1.253,.134,.693,'铅灰')
    for j in range(8):B(-s*2.084,.329,4.096+j*.081,1.253,.074,.046,'烟')
    B(0,.074,51.402,6.887,.242,.612,WHITE)
    flush('学十八 · 翼楼山墙')

def square():
    # P121, facing the clinic: unmarked paving at grade between the two
    # buildings. Preserve a continuous clear east-west path behind the trees.
    slab(-256.447,124.946,PAVE,44.978,9.957,.174,'十八大板')
    slab(-256.482,115.541,.124,45.048,8.865,.146,'防滑砖')
    slab(-254.924,149.164,.124,23.348,11.787,.191,'通砖')
    slab(-280.864,140.289,.124,6.411,28.887,.197,'石径')
    slab(-234.118,141.283,.128,1.739,26.652,.174,'石径')
    for s in (-1,1):
        x=X+s*14.174
        slab(x,126.389,.363,13.163,2.274,.314,'中灰')
        slab(x,126.389,.399,13.309,2.337,.083,'花岗灰')
        slab(x,126.389,.406,12.966,2.051,.107,'种植土')
        for y in (146.183,154.092):
            x=-254.873+s*7.114
            pole(x,y,.121,2.953,.061,'深铝',10)
            pole(x,y,.121,.325,.117,'深铝')
            pole(x,y,3.02,.283,.171,'暖灯',10)
            pole(x,y,3.278,.062,.204,'铅灰',10)
    lots.cycles(-263.745,149.276,7,pi/2,z=.126)
    lots.cycles(-245.941,149.276,7,-pi/2,z=.126)
    lots.cycles(-281.639,144.358,22,pi/2,z=.13)
    pits=[(-5.969,121.36,15.277),(-12.246,119.325,13.38),(-19.417,119.514,11.012),
          (10.542,121.231,14.737),(17.901,120.039,12.931)]
    for dx,y,h in pits:
        x=X+dx
        slab(x,y,.135,1.564,1.579,.067,'种植土')
        for k in (-1,1):
            box(x+k*.757,y,.132,.059,1.589,.021,'花岗灰')
            box(x,y+k*.758,.132,1.569,.059,.021,'花岗灰')
            for j in range(8):
                t=.751-j*.103
                u=.367 if j>3 else .761
                box(x+k*t,y,.137,.024,2*u,.021,'檐口')
                box(x,y+k*t,.135,1.495,.024,.024,'亚麻')
    for dx,y in [(5.24,122.935),(6.753,121.478),(-6.601,123.176)]:
        pole(X+dx,y,.117,.014,.347,'铅灰',24)
        pole(X+dx,y,.128,.009,.296,'烟',24)
        arc(X+dx,y,.138,.237,.017,'铁艺',n=24)
        for k in [-1,1]:box(X+dx+.194*k,y,.139,.026,.066,.006,'玄')
    flush('学十八 · 北庭、南入口、铺装与检修盖')
    for s in (-1,1):
        x=X+s*14.174
        hedge(x-6.019,126.419,x+6.019,126.419,.481,1.286,.391)
    for dx,y,h in pits:
        tree('国槐',X+dx,y,h,.599 if h>14 else .773,.131)

def build():
    factory();seed('学十八')
    mat('十八赭','dfa64f',.638,grain=(5.147,.144,.007))
    mat(WHITE,'f3f1e9',.593,grain=(3.451,.072,.004))
    mat(LATTICE,'654839',.366,.433)
    mat(PANEL,'a69d8c',.365,.178,grain=(15.6,.061,.002))
    mat('十八拉丝','cec4ad',.211,.542,grain=(54.3,.109,.002))
    mat('十八青玻','748282',.059,.528,.073,coat=.414)
    mat('十八厅灯','ddecfa',.402,glow=2.194)
    clear_pane()
    mat('十八灰玻','73807c',.106,.417,.096,coat=.263)
    mat('十八阶石','918781',.577,grain=(18,.317,.002))
    grid('十八下墙','c6c3b5','c1bcad','999890',.796,1.364,.011,.506,vertical=True)
    grid('十八大板','c5bfb2','bcb5ab','736d62',2.623,3.594,.014,.704)
    collection('07 · 学生公寓/学十八楼')
    with place('学十八楼 · 北庭玻璃楼梯',way=296) as ob:
        ob['外观依据']='P017、P018、P019、P121、R612。十六层及顶框。北面据较早 R112、R242 bg25；屋顶中部高出白框的机房据 R302。西侧细部与设备推定。'
        assets=[balcony(j) for j in range(11)]
        lobby()
        for x,w,s in WINGS:
            base(x,148.815,.018,w,11.098,51.247,'十八赭')
        flush('学十八 · 凹形体量')
        outer(assets,X,Y,0,12,True)
        portal()
        for x,w,s in WINGS:
            outer(assets,x+s*w/2,145.224,s*pi/2,6)
            returning(x+s*w/2,s)
            courtwall(x-s*w/2,148.796,-s*pi/2,11.12,3)
            courtwall(x,154.379,pi,w,2,end=s)
        courtwall(-254.863,143.334,pi,22.681,6,True)
        roofs()
        square()
