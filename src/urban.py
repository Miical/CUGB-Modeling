"""Adjoining plots and near context. These are deliberately less detailed than
teaching areas. Names are OSM map labels. Heights without a level tag, storey
divisions, roofs and openings are approximate. See docs/AUDIT.md."""
from craft import *
import city,campus,materials,southquarter
# South of the campus but inside a very broad OSM polygon. Include as context.
adjoining=[134,135,142,143,684,685,695,*range(713,720),*range(810,814),
           *range(883,888),*range(996,1000),*range(1003,1016),1033,1034]
# Duplicate outlines, services inside a larger building or basement amenities.
omit=[334,532,1414,1415,1416,1426,1156]
# Floors, body height exclusive of rim, base colour and facade family.
# '学': general campus, '宅': housing, '廊': ribbons, '幕': glass,
# '栏': projecting loggias, '砖': south of Dida South Road.
variants={
    23:(10,43,'灰影','幕'),209:(1,5,'灰白','学'),333:(3,13.6,'灰白','廊'),
    337:(4,17.13,'浅米','学'),373:(9,34.5,'黄砂','学'),
    381:(28,81.9,'灰白','栏'),382:(28,81.9,'灰白','栏'),383:(15,45.6,'灰白','栏'),
    387:(7,27.5,'院砖','学'),402:(5,19.8,'银灰','学'),403:(10,35,'灰白','廊'),
    445:(4,14.6,'淡黄','学'),446:(4,14.8,'浅米','廊'),
    492:(4,16.33,'浅米','学'),493:(4,16.33,'浅米','学'),
    542:(5,19.7,'院砖','学'),543:(4,15.4,'灰白','学'),544:(3,13,'黄砂','学'),
    545:(3,13.5,'灰白','廊'),546:(7,26.4,'浅米','学'),
    556:(4,15.8,'灰白','廊'),558:(5,19.25,'淡黄','廊'),562:(4,14.5,'杏','学'),
    583:(6,20.33,'灰白','宅'),684:(8,30.12,'米粉刷','廊'),685:(4,15.84,'灰白','廊'),
    695:(10,29.92,'浅米','栏'),713:(6,18.21,'灰白','宅'),714:(6,23.72,'院砖','廊'),
    715:(5,16.56,'灰白','学'),716:(5,16.51,'灰白','学'),717:(6,19.23,'灰白','廊'),
    718:(4,13.24,'淡黄','学'),719:(6,20.53,'米粉刷','学'),
    789:(6,25.32,'灰白','幕'),883:(5,14.74,'院砖','宅'),884:(5,14.85,'浅米','宅'),
    885:(5,14.74,'院砖','宅'),886:(5,14.74,'院砖','宅'),887:(6,17.85,'浅米','栏'),
    996:(6,18.71,'灰白','宅'),997:(10,29.96,'浅米','栏'),998:(6,18.71,'灰白','宅'),
    999:(10,29.98,'浅米','栏'),1041:(5,15.1,'灰白','宅'),1042:(5,15.13,'杏','宅'),
    1043:(4,14.15,'褐玫','砖'),1045:(5,17.79,'砖墙红','宅'),1046:(5,16.631,'褐玫','砖'),
    1047:(5,17.15,'砖墙红','宅'),1066:(1,4.23,'灰白','廊'),
    1127:(4,15.1,'米粉刷','学'),1129:(3,11.821,'灰白','学'),1155:(19,70.3,'灰白','幕')
}
def dimensions(j,g):
    if j in variants:return variants[j]
    i,t,p=ways[j];x,y,w,d=extent(p)
    typ=t.get('building','yes')
    H=city.estimate(g,x,y,w,d,typ,number(t.get('building:levels')),number(t.get('height')))
    home=typ in ('residential','apartments','dormitory','house') or min(w,d)<18.2
    H=min(H,102.)
    n=clamp(round(number(t.get('building:levels')) or H/(3 if home else 3.69)),1,34)
    style='宅' if home else choice(['学','学','廊','幕' if n>7 else '学'])
    if n>9 and home:style='栏'
    if j in adjoining:style='宅'
    m=choice(['灰白','远楼','淡黄','浅米','女儿墙','院砖','石灰','白桦','浅红','灰白'])
    return n,round(H,2),m,style
def number(x):
    try:return float(x)
    except (ValueError,TypeError):return 0.
def pane(x,y,a,z,w,h,m):
    i=cos(a)*w/2;k=sin(a)*w/2
    quad((x-i,y-k,z-h/2),(x+i,y+k,z-h/2),(x+i,y+k,z+h/2),(x-i,y-k,z+h/2),m)
def glazing():
    return choice(['玻0','玻1','玻2','玻3','玻4','玻5','玻5','玻6','玻7','邻窗0','邻窗1','邻窗2'])
def wrap(j,p,H,n,m,sty,detail=True):
    # In plan the outside is on the right of each counter-clockwise edge.
    p=extrude(p,-.16,H+.16,m)
    mat='铝边' if j==1047 else '屋面' if detail else '远台'
    face([(x,y,H+.026)for x,y in p[:-1]],mat)
    capping=choice(['银灰','浅米','灰白','檐口'])if sty!='砖' else '门石'
    rim='灰白' if sty=='砖' else '砖墙红' if j in [685,718,719] else choice(['银灰','女儿墙','灰白','远楼'])
    size=H/n
    for (x,y),(X,Y) in zip(p,p[1:]):
        a=atan2(Y-y,X-x);L=hypot(X-x,Y-y)
        if L<.12:continue
        def P(t,b):return off(x,y,a,t,-b)
        def B(t,b,z,w,d,h,k):box(*P(t,b),z,w,d,h,k,a)
        def sheet(t,b,z,w,h,k):pane(*P(t,b),a,z,w,h,k)
        B(L*.5,.0,H+.337,L+.15,.238,.741,rim)
        if detail:
            B(L*.5,.102,H+.716,L+.188,.488,.124,capping)
            B(L*.5,.028,.517,L+.016,.079,1.11,'烟' if sty!='砖' else '门石')
        if L<2.15:continue
        if sty=='砖':
            hotel(j,P,B,L,H,n,a)
            continue
        wing=sty in ('栏','宅') and (abs(sin(a))>.91) and L<19 and j not in (381,382)
        if wing and L>=11.75 and R.random()<.61:
            if detail:B(L-.635,.115,H/2,.106,.174,H,'铝边')
            continue
        rpt=choice([3.122,3.35,3.612,3.642,3.859]) if sty!='幕' else 2.234
        N=round((L-.58)/rpt)
        if wing:N=1 if L<11 else 2
        if N<1:continue
        pitch=(L-.38)/N
        service=j==1047 and sin(a)>.96
        trim=choice(['门石','银灰','远楼','灰白'])
        if service:
            # R302_001 left edge. Short window openings, dark drip edge,
            # pale base and a small downpipe at the end of the brick wall.
            B(L*.5,.049,1.292,L,.141,2.311,'石灰')
            B(L*.5,.106,H-.206,L+.137,.283,.415,'烟')
            B(L-.349,.093,H*.496,.112,.237,H*.992,'门石')
        for r in range(n):
            z=r*size
            v=z+size*.548
            if sty in ('廊','幕'):
                sheet(.5*L,.051,v,L-.181,size*.601,'玻4' if sty=='幕' else '深铝')
                B(.5*L,.068,z+size*.23,L,.284,.123,trim)
            if sty=='栏' and not r%4:
                B(L*.5,.063,z+.051,L+.172,.294,.182,capping)
            for f in range(N):
                t=.19+(f+.5)*pitch
                glass=glazing()
                if r==0 and not wing and (f==N//2 or sty in ('宅','栏') and f%6==3) and N>=3:
                    sheet(t,.073,1.233,min(2.5,pitch*.814),2.45,'玄')
                    B(t,.695,2.614,min(3.57,pitch),1.51,.202,'檐口')
                    continue
                if sty=='幕':
                    sheet(t,.059,v,pitch-.14,.798*size,glass)
                    if detail and not f%2 and r==0:B(t-pitch/2,.166,H/2,.171,.37,H,trim)
                    continue
                if sty=='栏' and f%4 in (0,1) and not wing or sty=='宅' and f%5 in (0,1) and not wing and N>4:
                    if service:
                        sheet(t,.083,v,1.338,1.471,glass)
                        B(t,.062,v-.74,1.459,.217,.117,'浅米')
                        continue
                    # The glazed balcony is a modeled box, the window is a quad.
                    b=.75 if sty=='栏' else .53
                    B(t,b/2,z+.51*size,pitch-.044,b,size,'远窗')
                    B(t,b*.502+.01,z+.153*size,pitch+.022,b+.094,.306*size,trim)
                    sheet(t,b+.02,z+.623*size,pitch-.242,.57*size,glass)
                    if detail:B(t,b+.045,z+.643*size,.081,.134,.623*size,'银灰')
                    continue
                w=min(pitch*.52,2.085) if sty!='廊' else pitch*.855
                h=min(size*.542,2.265)
                if service:w=1.32;h=1.452
                sheet(t,.083,v,w,h,glass)
                if detail:
                    if not service:sheet(t,.087,v,.089,h+.074,'白铝')
                    if sty!='廊':B(t,.128,v-h/2,w+.199,.266,.114,'灰白')
                    if R.random()<.265 and sty!='廊':
                        tone=choice(['白铝','石灰','玉白'])
                        if service:continue
                        B(t+.204,.208,v-h/2-.342,.816,.452,.528,tone)
                        B(t+.204,.434,v-h/2-.342,.469,.022,.43,'烟')
        if detail and sty in ('宅','学','栏') and L>=15:
            for t in [.374,L-.41]:B(t,.121,H*.498,.126,.173,H,'灰白')
    if sty!='砖' and j not in (556,685):roof(p,H,n,detail)
    if j in (684,685,714,715,716,717,718,719):southquarter.podium(j,p,H)
def roof(p,H,n,detail):
    x,y,w,d=extent(p);a=pi/2 if w<d else 0
    for i in range(max(1,round(max(w,d)/36))):
        xx,yy=off(x,y,a,(i+.5-round(max(w,d)/36)/2)*26 if max(w,d)>18.5 else 0,u(-1.26,1.26))
        if not all(inside(xx+t,yy+s,p) for t in [-2.6,2.6]for s in [-2.6,2.6]):continue
        ht=3.57 if n>9 else u(1.74,3.168)
        base(xx,yy,H,5.412,4.64,ht,'女儿墙',a)
        base(xx,yy,H+ht,5.87,5.12,.223,'灰影',a)
        box(*off(xx,yy,a,0,-2.328),H+ht*.54,1.6,.033,1.2,'烟',a)
        if n>14:pole(xx+.1,yy,H+ht,4.421,.065,'铝窗',6)
    for i in range(ceil(w*d/215)):
        xx=x+u(-.44,.44)*w;yy=y+u(-.44,.44)*d
        if not inside(xx,yy,p):continue
        if detail and i<10:put(units[choice(['vent0','vent0','vent1','hvac1'])],(xx,yy,H+.033),a)
        else:base(xx,yy,H,.911,1.019,.854,'水泥',a)

def hotel(j,P,B,L,H,n,a):
    # Two rose-coloured courtyards along the south edge in R302_001.
    if L<3.2:return
    N=round(L/3.679)
    if abs(a-pi/2)<.08 and 18<L<25:N=6
    if a<.01 and abs(a)<.03 and 13<L<16:N=4
    pitch=L/N
    for i in range(N+1):
        B(i*pitch,.114,H*.5,.663,.468,H+.165,'门石')
    B(L/2,.138,H-.403,L+.66,.446,.584,'门石')
    for r in range(n):
        sz=H/n;z=sz*r
        B(L/2,.112,z+.176,L+.57,.338,.357,'门石')
        for f in range(N):
            t=(f+.5)*pitch
            if f==0 and L<13 or R.random()<.081 and f in (0,N-1) and N!=6:continue
            wid=min(pitch-.833,1.195 if f in (0,N-1) and N==6 else 2.332)
            window(*P(t,.018),z+.627*sz,wid,1.784,a,'band','深铝',None,1)
            B(t,.062,z+.627*sz-.924,wid+.129,.193,.097,'门石')
            if r>=1 and R.random()<.78:put(units['small'],(*P(t,.285),z+.719),a)
def solar(x,y,z,n,m=1,az=0):
    w=1.14*n;d=1.881*m
    A=.293
    for r in range(m):
        v=(r+.5-m/2)*1.881
        for i in range(n):
            t=(i+.5-n/2)*1.14
            xx,yy=off(x,y,az,t,v*cos(A))
            a=z+.358+sin(A)*(v+d*.5)
            bar((*off(xx,yy,az,0,-.924*cos(A)),a-.924*sin(A)),
                (*off(xx,yy,az,0,.924*cos(A)),a+.924*sin(A)),1.116,.084,'蓝晶')
            for s in [-.55,.55]:
                bar((*off(xx,yy,az,s,-.924*cos(A)),a-.924*sin(A)+.037),
                    (*off(xx,yy,az,s,.924*cos(A)),a+.924*sin(A)+.037),.024,.012,'银灰')
    # Carrier rails tie the individual modules to the feet on the roof.
    for r in range(m):
        for s in (-1,1):
            v=(r+.5-m/2)*1.881+s*.554
            box(*off(x,y,az,0,v*cos(A)),z+.307+sin(A)*(v+d*.5),w-.044,.059,.089,'铝窗',az)
    for i in range(0,n+1,2):
        t=clamp(-w/2+i*1.14,-w/2+.181,w/2-.18)
        def support(v):
            return (*off(x,y,az,t,v*cos(A)),z+.259+sin(A)*(v+d*.5))
        bar(support(.367-d*.5),support(d*.5-.367),.064,.107,'铝边')
    for s in [-1,1]:
        v=s*(d/2-.37)
        for i in range(0,n+1,2):
            xx,yy=off(x,y,az,clamp(-w/2+i*1.14,-w/2+.181,w/2-.18),v*cos(A))
            pole(xx,yy,z-.062,.42+sin(A)*(v+d*.5),.041,'铝边',6)
            box(xx,yy,z+.064,.302,.338,.248,'裸砼')
def southside(j,H):
    if j==1046:
        # Western wing and bridge slab sit lower than the east head.
        h=14.214
        for y in [-305.411,-300.572,-294.854,-289.739]:
            solar(328.832,y,h+.042,6,2)
        for x in [338.454,353.896,362.941,372.395]:
            solar(x,-287.775,h+.047,7,2)
        for x in [342.443,354.997,367.58]:
            solar(x,-293.817,h+.053,9,2)
        solar(357.216,-298.366,h+.063,27)
        for x in [385.657,376.967]:
            # East-facing collector racks; long dimension is north-south.
            for k in range(3):
                for r in range(9):
                    xx=x+1.403*(k-1);yy=-300.663+(r-4)*1.692;z=H+1.321-.283*k
                    bar((xx-.674,yy,z+.137),(xx+.674,yy,z-.137),1.659,.079,'蓝晶')
                    box(xx+.651,yy,z-.093,.044,1.681,.064,'白铝')
                    if r%2==0:box(xx,yy,H+(z-H)*.5,.072,.072,z-H,'铝窗')
        # Service runs and vents among the three cylindrical tanks are
        # inferred from R302_001. No inventory or signage is implied.
        for X in (376.967,385.657):
            for k in range(3):
                box(X+1.403*(k-1),-300.663,H+1.265-.283*k,.101,15.164,.087,'铝窗')
        for y in (-298.298,-300.951,-305.824):
            box(380.166,y,H+.118,2.07,2.036,.236,'石板')
            rod((381.072,y,H+.499),(381.578,y,H+.499),.071,'银灰')
        rod((381.558,-305.852,H+.499),(381.558,-298.272,H+.499),.081,'银灰')
        for y in [-298.298,-300.951,-305.824]:
            pole(380.146,y,H+.034,.33,.753,'铅灰',18)
            pole(380.146,y,H+.359,2.19,.992,'铝边',24)
            for q in range(9):pole(380.146,y,H+.396+q*.253,.063,1.012,'铝窗',24)
            pole(380.146,y,H+2.535,.231,.984,'铝边',24,.51)
        for x,y in [(335,-306),(332,-286.77),(373,-294.81),(350,-295.3),(379,-308.127),(379,-292.72)]:
            put(units['hvac1'],(x,y,H+.03 if x>376 else h+.044))
        # Two-part podium. The shopfront turns the corner onto Dida South Road.
        h=7.22
        base(392.041,-301.5,-.12,5.01,21.01,h+.12,'大理石')
        base(392.041,-301.5,h,5.23,21.19,.272,'屋面')
        for h0 in (2.851,5.611,7.39):
            box(394.613,-301.506,h0,.185,21.237,.189,'灰白')
        for i in (-1,1):
            box(392.043+2.509*i,-301.499,7.648,.167,21.136,.423,'铅灰')
            box(392.043,-301.499+10.477*i,7.652,5.098,.161,.436,'铅灰')
        for y in [-309.38,-304.87,-300.36,-295.85]:
            window(394.567,y,3.329,3.249,3.234,pi/2,'band','深铝')
        for i in range(4):
            box(394.759,-309.384+i*4.509,3.349,.104,.092,3.291,'铝窗')
        for i in range(8):
            box(394.595,-310.674+i*2.612,6.52+i%2*.223,.109,2.531,.41,'灰白')
        base(384.086,-286.847,-.071,21.16,9.523,6.945,'灰粉刷')
        base(384.086,-286.847,6.854,21.537,9.623,.207,'屋面')
        # R302_001. A low landing under the blue fascia, glazed returns
        # and the shallow seams of the lower flat roof.
        for y in [-289.662,-286.633,-283.609]:
            window(394.682,y,2.237,2.85,3.212,pi/2,'band','深铝',embed=.054)
        for s in (-1,1):
            box(394.808,-286.633+s*.156,1.893,.231,.038,.626,'拉丝钢')
        for j in range(6):
            box(384.136,-291.031+j*1.614,7.07,21.357,.044,.041,'灰影')
        for j in range(12):
            box(374.63+j*1.739,-286.874,7.074,.041,9.534,.04,'灰影')
        box(394.832,-286.866,5.685,.448,9.68,2.175,'院砖')
        box(395.117,-286.871,5.583,.16,8.28,1.676,'蓝线')
        text('汉 庭 酒 店',395.207,-286.486,5.638,4.829,.926,'白字',pi/2)
        slab(395.234,-286.858,.647,1.339,10.375,.717,'门石')
        for i in range(4):
            slab(395.958+i*.379,-286.858,.642-i*.154,.419,10.375,.677-i*.154,'门石')
        for y in [-290.013,-286.716]:put(units['hvac1'],(388.38,y,7.061))
        for y in [-304,-296]:
            box(391.361,y,7.497,1.077,.686,.053,'石板')
            put(units['pipe'],(391.361,y,7.834))
    else:
        for x in [194.725,241.982]:
            for y in [-312.204,-306.344,-299.805]:
                solar(x,y,H+.031,5,2)
        for x in [201.75,210.873,219.352,228.416,236.681]:
            solar(x,-297.32,H+.031,5,2)
        solar(218.57,-301.35,H+.031,18)
def station():
    # At grade the avenue passes under the station. Do not close the road.
    x,y=-877.14,207.8
    with place('五道口站 · 13号线高架站房',x,y,-.0065,way=33):
        for j in (-1,1):
            base(0,j*46.3,-.157,19.85,44.032,9.82,'女儿墙')
            for t in [-60,-52,-44,-36,-28]:
                window(j*9.99,t,5,5.35,6.85,j*pi/2,'band','银灰',detail=0)
        base(0,0,8.28,20.62,139.22,1.37,'灰白')
        for s in (-1,1):
            base(s*7.875,0,9.62,5.086,139.01,1.392,'女儿墙')
            for j in range(-15,16):
                window(s*10.356,j*4.459,12.547,4.11,3.105,s*pi/2,'band','铝窗',detail=0)
                box(s*9.974,j*4.459+2.134,12.215,.985,.426,5.77,'铅灰')
        for i in range(-7,8):
            box(i*1.592,0,16.255-2.024*(i/7)**2,1.688,140.22,.272,'白钢顶')

def across():
    # View across Xueyuan Road. Gateway as in R476_007, wing and central
    # massing in R477_002/008. Only architecture and landscape are included.
    with place('学院路东侧 · 北科大西门与主楼',477.16,-148.41,-pi/2):
        for s in [-1,1]:
            for t,h in [(4.86,10.883),(12.86,8.853)]:
                for w in [-1,1]:
                    box((t+w*.336)*s,0,h/2,.167,1.53,h,'铝窗')
                box(t*s,0,h/2,.54,1.491,h,'烟')
                box(t*s,-.747,h/2,.178,.072,h,'深铝')
            for t in [6.48,7,7.53]:box(s*8.91,-.093,t,8.17,.21,.163,'铝窗')
            base(s*17,0,.021,7.488,5.83,4.475,'门石')
            window(s*16.751,-2.931,2.533,5.238,1.96,style='band')
        for t in [7.483,8.381,9.337]:box(0,-.204,t,9.68,.242,.211,'铝边')
        slab(0,-5,.253,8.71,3.22,.27,'苔')
        blob(0,-5,1.573,4.119,1.22,1.711,'片麻岩',17,7,jitter=.12)
        # High centre with an overhanging cornice
        base(2.22,173.15,16.79,37.892,18.266,4.43,'浅米')
        base(2.22,173.15,21.22,40.63,20.98,3.611,'象牙')
        for i in range(-4,5):
            window(2.22+4.15*i,162.619,23.22,1.899,2.633,detail=0)
            window(2.22+4.15*i,163.967,18.93,1.899,2.633,detail=0)
            base(2.22+4.15*i,162.429,24.141,.726,1.44,1.061,'院砖')
        base(2.22,173.15,24.819,43.524,23.893,.433,'黄砂')
        base(2.22,173.15,25.241,44.13,24.21,.32,'灰白')
        for k in (-1,1):box(2.22+19.877*k,162.36,21.13,1.242,2.21,8.148,'象牙')
def hall():
    # R478 lists the stage volume, not the overall auditorium dimensions.
    base(-65.183,288.257,15.69,47.425,20.795,8.334,'门石')
    base(-65.183,288.257,24.019,48.293,21.61,.392,'铅灰')
    for i in range(16):
        a=(i-7.5)*3.81
        box(-65.183+a,251.416,17.844-1.029*(a/29)**2,3.824,46.69,.431,'白钢顶')
    for i in [-1,1]:
        box(-65.183+29.62*i,251.416,16.716,.162,46.555,1.665,'银灰')
    for i in [-1,1]:
        box(-65.183,251.416+23.123*i,16.72,57.82,.146,1.58,'远楼')
def build():
    seed('街区近景')
    southquarter.init()
    for i in range(3):
        k='邻窗'+str(i)
        m=mats['亮'+str(i)].copy()
        m.name=k;mats[k]=m
    for m,c in [('褐玫','985751'),('砖墙红','993c31'),('蓝晶','2c4974')]:
        materials.mat(m,c,.33 if m=='蓝晶' else .66,.27 if m=='蓝晶' else 0.)
    # R302_001. A mix of stone and brick facades below the ridge.
    for k,c in enumerate(('afada6','b6aca0','a8a7a8','afa598')):
        materials.mat('街区粉刷'+str(k),c,.743,spec=.235)
    g=city.Grid(city.load('globfp'));count=0
    for j in adjoining+campus.surface['outside']:
        if j in omit:continue
        i,t,p=ways[j];x,y,w,d=extent(p)
        sector='东侧 · 学院路' if x>448 else '北侧 · 成府路' if y>200 else '西侧 · 五道口' if x<-663 else '南侧 · 地大南路与展春园'
        collection('11 · 城市背景/'+sector)
        count+=1
        if j==33:station();continue
        if j==336:tiangong();continue
        title=t.get('name','建筑 '+str(i))
        n,H,m,style=dimensions(j,g);n=int(n)
        detail=j in adjoining or -796<x<718 and -396<y<334
        if not detail and j not in variants and m in ('灰白','浅米','石灰','白桦','女儿墙'):
            m='街区粉刷'+str((j+j//5)%4)
        with place(sector[:2]+' · '+title,way=j) as o:
            o['模型层数']=n;o['檐高估算']=H
            o['信息']='简模 · 立面推断，非实测'
            if j==1046:
                west=[(322.968,-307.43),(323.085,-284.214),(375.942,-284.632),
                      (375.814,-299.542),(336.774,-299.268),(336.735,-307.62)]
                wrap(j,west,14.214,4,m,style)
                base(330.38,-309.613,0,12.28,4.62,13.451,'门石')
                base(330.38,-309.613,13.451,12.53,4.74,.249,'屋面')
                for f in range(4):
                    box(336.533,-309.744,11.574-f*3.215,.092,2.67,2.644,'褐玫')
                    window(336.791,-303.65,2.13+3.47*f,2.16,1.932,pi/2,'band','深铝',
                           '玻3',detail=0,embed=.143)
                    if f:put(units['small'],(337.054,-303.653,.816+3.47*f),pi/2)
                base(357.913,-300.629,0,39.21,3.05,13.948,'褐玫')
                for i in range(11):
                    x=339.668+3.464*i
                    box(x-1.697,-302.254,7.275,.737,.461,13.532,'门石')
                    for f in range(4):
                        box(x,-302.211,3.485*f+.319,3.495,.228,.446,'门石')
                        window(x,-302.248,3.485*f+2.011,2.156,1.812,0,'band','深铝',detail=0,embed=.112)
                        put(units['small'],(x,-302.484,3.485*f+.755))
                p=[(375.831,-290.86),(389.812,-290.971),(389.722,-309.227),(375.692,-309.094)]
                base(382.552,-311.216,.019,13.79,4.242,15.754,'褐玫')
                base(382.552,-311.216,15.773,14.066,4.531,.223,'屋面')
                for i in range(5):window(389.517,-311.218,1.72+3.096*i,2.623,1.777,pi/2,embed=.087)
            wrap(j,p,H,n,m,style,detail)
            if j in (1043,1046):southside(j,H)
            if j==556:hall()
    log('context',count,len(adjoining))
    collection('11 · 城市背景/东侧 · 学院路')
    across()

def tiangong():
    # R514_003 structural plan, R522 floor counts/column modules.
    # R516_002–003 and R521_003 show the skybridge and separate C block.
    with place('北科大 · 天工大厦 · A/B/C座',way=336) as root:
        root['参考']='R514、R515、R516、R521、R522。主体80 m，两幢21层，C座8层，裙楼三层。位置按斜视图近似。'
        wrap(336,ways[336][2],12.415,3,'远台','幕',False)
        def glazing_run(x,y,w,a,n,z0,N,step=3.7):
            def B(t,b,z,u,d,h,m):
                box(*off(x,y,a,t,-b),z,u,d,h,m,a)
            H=N*step
            for f in range(N):
                z=z0+(f+.5)*step
                B(0,.126,z+.449*step,w+.141,.337,.27,'铅灰')
                B(0,.139,z-.317*step,w+.039,.301,.39,'银灰')
                for j in range(n):
                    k=w/n*(j+.5-n*.5)
                    pane(*off(x,y,a,k,-.113),a,z+.224,w/n-.135,step*.69,choice(['玻1','玻3','玻4','玻4','玻5','邻窗0','玻4']))
            for j in range(0,n+1,2):
                B(w/n*(j-.5*n),.184,z0+H*.5,.147,.451,H+.365,'铝窗')
        for x,y in [(565.647,-365.617),(613.244,-369.836)]:
            for w,d in [(30.73,38.88),(25.212,43.14),(17.168,48.023)]:
                base(x,y,12.31,w,d,65.79,'蓝灰')
                base(x,y,78.096,w+.165,d+.165,.375,'铅灰')
            for i in [-1,1]:
                glazing_run(x+i*15.38,y,38.863,i*pi/2,23,12.41,18,3.65)
                glazing_run(x,y-24.016*i,17.16,pi/2-i*pi/2,10,12.41,18,3.65)
                for j in [-1,1]:
                    box(x+i*12.513,y+j*20.516,46.36,1.651,1.589,67.306,'银灰')
                    box(x+i*10.59,y+j*21.263,46.365,3.948,.87,67.343,'铅灰')
                box(x+i*15.386,y,79.116,.244,39.115,3.271,'远窗')
                for j in range(-15,16):
                    box(x+i*15.525,y+j*1.264,79.164,.32,.111,3.619,'铅灰')
                box(x,y-24.012*i,79.064,17.395,.342,3.693,'远窗')
            base(x,y,78.1,11.72,21.873,1.652,'深铝')
        base(589.57,-367.311,60.21,20.635,21.717,17.761,'蓝灰')
        for i in (-1,1):
            glazing_run(589.57,-367.311-10.87*i,17.093,pi/2-i*pi/2,12,60.233,5,3.545)
        base(554.227,-301.944,12.312,54.174,26.963,18.286,'蓝灰')
        for s in [-1,1]:
            glazing_run(554.227,-301.944-s*13.493,54.155,pi/2-s*pi/2,32,12.418,5,3.64)
            glazing_run(554.227+27.093*s,-301.944,26.899,s*pi/2,16,12.418,5,3.64)
        base(554.227,-301.944,30.592,54.22,27.123,.495,'银灰')
        base(554.227,-301.944,31.053,32.053,15.211,2.319,'远窗')
