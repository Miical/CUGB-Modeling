"""校医院：西侧门诊楼及东侧平房要分辨。P017b and R319_002
show a projecting east stair and a new entrance on the south. The older
R242_bg08 shows the corner before the glass wall. See lowhall for P018f.
"""
from civic import *
import park
def prepare():
    init();park.init()
    if '医青' not in mats:
        mat('网格黄','d5a344',.624,grain=(9.2,.586,.0014))
        mat('医青','009689',.349,.311,.122,coat=.22)
        mat('院玻','4c748e',.118,.604,coat=.23)
        mat('粉蓝玻','5883a0',.075,.445,coat=.25)
        mat('静蓝','316e85',.196,.515,coat=.188)
        mat('医疗檐','456156',.447,.257)
def plus(x,y,z,a=0,r=.62):
    p,B=frames(x,y,a)
    B(0,.037,z,r,.079,r,'医青')
    B(0,.094,z,r*.627,.049,r*.216,'白字')
    B(0,.095,z,r*.216,.051,r*.627,'白字')
    for j in (-1,1):bar((*p(j*r*.545,.063),z+.413*r),(*p(0,.063),z+.714*r),.074,.117,'医青')
def window_wall(x,y,w,n,a):
    p,B=frames(x,y,a)
    L=3.547
    p1=w/n
    front=not a and n==8
    for j in range(n+1):
        t=(j-n/2)*p1
        if front and (j in (1,3,4,7) or abs(t+x+254.335)<2.106):continue
        B(t,.093,5.578,.319,.327,10.922,'白石')
        B(t,.137,.395,.513,.411,.723,'灰粉刷')
    for j in range(n):
        t=(j+.5-n/2)*p1
        for i in range(3):
            if front and not i and abs(t+x+254.335)<2.691:continue
            width=1.612 if front else p1-.997
            window(*p(t,.016),2.359+i*L,width,1.946,a,'guard' if not i else 'band','铝窗',detail=1,embed=.106)
            if front and i>0 and (j>=5 if i==1 else j in (1,4,6,7)):
                for dx in ((-.624,.514) if i==1 else (.671,)):
                    B(t+dx,.057,1.121+i*L-.372,.661,.17,.137,'铝窗')
                    put(units['pipe'],(*p(t+dx,.263),1.121+i*L),a)
            elif i>0 and R.random()<.839:
                B(t-.374,.086,1.039+i*L-.371,.711,.233,.17,'铝窗')
                put(units['pipe' if i==1 else 'small'],(*p(t-.374,.375),1.039+i*L),a)
        if j%4==3 and (not front or j>3):
            pole(*p(t+.43*p1,.329),.38,10.689,.083,'灰白',9)
            rod((*p(t+.43*p1,.329),10.71),(*p(t+.43*p1,.72),11.227),.079,'铝边')
    for z in (.653,3.958,7.511,11.138):B(0,.09,z,w+.322,.357,.357,'灰白')
    B(0,.33,11.185,w+.931,.862,.295,'白石')
    B(0,.719,11.326,w+1.122,.144,.239,'医疗檐')
def north_wall():
    """P121 faces the clinic from 学十八楼. Share the window bay units but
    pair them between pilasters and place wall equipment below the sills."""
    x=-259.177
    y=111.169
    w=39.818
    p,B=frames(x,y,pi)
    pitch=w/12
    # Small diamond wire screens on the ground floor.
    flush('门诊楼 · 红砖墙与天台')
    for i in range(-12,13):
        lo=max(-.693,-.84+i*.119)
        hi=min(.693,.84+i*.119)
        if hi<=lo:continue
        for k in [-1,1]:
            bar((lo,0,k*(lo-i*.119)),(hi,0,k*(hi-i*.119)),.009,.009,'铝窗')
    for k in (-1,1):
        box(k*.69,.019,0,.027,.128,1.713,'铝窗')
        box(0,.023,k*.834,1.411,.124,.03,'铝窗')
    screen=flush('校医院 · 菱网',True)
    B(0,.052,.683,w,.178,1.263,'灰粉刷')
    B(0,.127,1.294,w+.049,.287,.136,'铅灰')
    for j in range(7):
        t=(j-3)*2*pitch
        B(t,.178,5.64,.261,.468,10.972,'白石')
        for k in range(8):B(t,.184,1.258+1.242*k,.266,.475,.016,'中灰')
    for z in (3.896,7.452):
        B(0,.132,z,w+.267,.377,.312,'灰白')
    B(0,.37,11.185,w+.693,1.145,.301,'白石')
    B(0,.949,11.342,w+.724,.101,.194,'医疗檐')
    for i in range(12):
        t=(i-5.5)*pitch
        for j in range(3):
            z=2.257+3.564*j
            window(*p(t,.026),z,1.489,1.941,pi,'plain','铝窗',detail=1,embed=.106)
            B(t,.067,z-.983,1.596,.28,.108,'旧红砖')
            B(t,.141,z+.422,1.455,.112,.071,'白铝')
            B(t,.14,z-.247,.058,.114,1.294,'铝窗')
            if j!=2:B(t,.13,z+1.093,1.795,.314,.086,'灰白')
            if j==0 or j==1 and i%4 in (0,1):
                put(screen,(*p(t,.209),z),pi)
            if j==0:continue
            shifts=([-.818,.42] if i in (0,1,3,7,10) else [.678] if i not in (2,9) else []) if j==1 else (
                [.716 if i%2 else -.82] if i not in (0,2,4,8,11) else [])
            for dx in shifts:
                dx=dx if j==1 else dx*.827
                B(t+dx,.029,z-1.557,.682,.267,.234,'铝窗')
                put(units['small'],(*p(t+dx,.287),z-1.219 if j==1 else z-1.15),pi)
                xp=t+dx+(.457 if dx>0 else -.457)
                zs=z-(1.23 if j==1 else 1.16)
                path([(*p(t+dx,.214),zs),(*p(xp,.197),zs-.101),
                      (*p(xp+.094,.167),zs+.207),(*p(xp+.094,-.075),zs+.483)],.024,'铝窗',6)
    for t in (-3*pitch,3*pitch):
        pole(*p(t,.337),.137,10.831,.079,'浅米',10)
        rod((*p(t,.337),10.881),(*p(t,.964),11.241),.088,'浅米',10)
        for z in (1.5,3.7,6.314,8.823):pole(*p(t,.337),z,.079,.099,'铅灰',10)
    for i in (-2,2):
        t=i*pitch+.393
        B(t,.008,1.951,.423,.148,.628,'静蓝')
        for j in (0,1):
            for k in range(6):
                B(t+(j-.5)*.115,.086,1.737+k*.084,.078,.016,.049,'铝窗')
    flush('门诊北立面 · 成对开窗、线脚、空调及雨落管')

def bike_lane():
    # The clinic and student housing share a paved service lane. Bicycle
    # numbers and tree species are impressions of the row in P121.
    slab(-256.504,112.561,.129,44.997,2.834,.131,'通砖')
    box(-256.212,113.951,.131,44.137,.056,.007,'白线')
    lots.cycles(-258.208,112.787,59,pi,step=.686,z=.131,ratio=.727,density=.995)
    lots.cycles(-236.181,112.877,4,pi,z=.131,ratio=.42,density=.986)
    for i in range(4):
        x=-271.887+i*9.619
        box(x,114.62,.126,.739,.378,.021,'铅灰')
        box(x,114.62,.137,.664,.312,.009,'玄')
        for j in range(12):box(x-.311+.056*j,114.621,.143,.016,.316,.009,'烟')
    flush('校医院北墙 · 非机动车泊位与箅子')
    x=-261.479
    slab(x,115.138,.129,1.539,1.499,.037,'种植土')
    for s in [-1,1]:
        box(x+s*.729,115.138,.135,.074,1.511,.02,'灰白')
        for i in range(13):box(x+s*.399,115.138+(i-6)*.106,.139,.687,.025,.014,'亚麻')
    flush('校医院北侧树池')
    tree('国槐',x,115.138,12.447,.58,.119)

def wings():
    x=-258.757;y=104.47;w=40.772;d=13.347
    base(x,y,.059,w,d,11.18,'旧红砖')
    base(-272.963,96.838,.128,12.454,8.141,11.18,'旧红砖')
    roof(x,y,11.312,w-.08,d-.06,0)
    west_roof()
    north_wall()
    window_wall(-253.083,97.773,27.224,8,0)
    window_wall(-272.966,92.747,12.401,4,0)
    window_wall(-279.154,101.864,18.301,6,-pi/2)
    window_wall(-266.713,95.248,4.828,2,pi/2)
    # Corner coping and vents.
    for j in range(4):
        put(units['hvac1'],(-272.817+j*7.681,105.827,11.308))
    rail(-278.808,110.985,-239.526,110.985,11.285,.639,2.12,'铅灰')
    rail(-266.525,97.892,-239.482,97.892,11.285,.653,2.131,'铅灰')
    door(-254.335,97.347,.279,3.456,3.082,n=4)
    visor(-254.317,97.475,3.597,4.557,2.056)
    slab(-254.386,96.583,.292,3.851,1.913,.206,'石板')
    flush('红砖诊疗楼 · 束柱、带檐与空调')
def glazing(X,Y,w,n,a):
    p,B=frames(X,Y,a)
    zlevels=(.171,1.143,3.438,4.204,6.417,7.152,9.779,10.603,12.521)
    for i in range(n+1):
        t=(i/n-.5)*w
        B(t,.146,6.315,.109,.181,12.472,'铅灰')
        if i==n:continue
        for j,(z,h) in enumerate(zip(zlevels,zlevels[1:])):
            mat=choice(['院玻','院玻','粉蓝玻','静蓝']) if j%2 else '院玻'
            B(t+.5*w/n,.022,(z+h)/2,w/n-.059,.138,h-z-.028,mat)
    for z in zlevels:B(0,.118,z,w+.117,.159,.093,'铅灰')
    B(0,.136,12.611,w+.411,.29,.178,'医疗檐')
    flush('门诊 · 玻璃分格')
def extension():
    X=-234.378;Y=97.157
    base(-236.908,104.204,.139,5.026,14.064,12.419,'灰挂板')
    glazing(X,104.214,14.113,9,pi/2)
    glazing(-236.901,Y,5.114,3,0)
    glazing(-236.883,111.242,5.142,3,pi)
    slab(-236.916,104.23,12.618,5.451,14.525,.204,'屋面')
    for i in range(3):
        ym=97.943+i*1.568
        box(X+.149,ym,2.147,.122,1.265,1.568,'深铝')
        box(X+.221,ym,2.147,.033,1.124,1.416,'灰蓝' if i==1 else '瓷白')
        box(X+.243,ym,2.53,.021,.929,.066,'医青')
        for k in range(5):
            box(X+.243,ym,2.321-.112*k,.021,.783,.036,'银灰')
    # Narrow clear sign carriers stand off the glass but touch the
    # curtain-wall mullions. Both sets of lettering intersect a carrier.
    box(X+.227,105.022,11.716,.039,12.619,1.562,'雨棚玻璃')
    box(X+.151,97.955,11.52,.182,.077,.662,'铅灰')
    plus(X+.229,97.955,11.52,pi/2,.888)
    text('中国地质大学（北京）社区卫生服务中心',X+.288,105.035,11.816,12.352,.737,'医青',pi/2,.063)
    text('China University of Geosciences (Beijing) Community Health Service Center',X+.278,105.044,11.181,12.263,.218,'医青',pi/2,.049)
    for dx,s in [(1.717,'中国地质大学（北京）'),(-1.725,'社区卫生服务中心')]:
        box(-236.902-dx,Y-.224,8.091,.611,.043,7.145,'雨棚玻璃')
        for u in (-.248,.248):
            for z in (4.62,11.57):box(-236.902-dx+u,Y-.105,z,.045,.226,.045,'亮钢')
        for i,c in enumerate(s):
            text(c,-236.902-dx,Y-.285,11.297-i*6.411/(len(s)-1),.525,.555,'医青',depth=.049,bevel=.0024)
    box(-236.9,Y-.179,8.825,.089,.219,.698,'铅灰')
    plus(-236.9,Y-.267,8.825,0,.884)
    flush('门诊 · 社区卫生服务中心立字与十字标志')
    # Southern glass canopy is independently editable.
    x=-236.945;y=96.867
    door(x,y,.332,4.489,2.957,0,4,'深铝')
    visor(x,y,4.181,6.576,2.642)
    box(x,y-.229,3.672,5.004,.355,.711,'医青')
    text('中国地质大学（北京）社区卫生服务中心',x,y-.419,3.784,4.777,.238,'白字',depth=.015)
    text('Community Health Service Center of CUGB',x,y-.416,3.527,4.287,.122,'白字',depth=.011)
    slab(x,y-.915,.342,6.026,2.66,.281,'石板')
    steps(x,y-2.239,.128,4.587,2,.323,.107,hand=False)
    for s in (-1,1):
        pole(x+s*2.833,y-2.297,.127,3.984,.057,'亮钢')
        pole(x+s*2.833,y-2.297,.132,.053,.091,'不锈钢')
        if s>0:rail(x+s*2.833,y-2.172,x+s*2.833,y-.086,.317,.897,1.32,'拉丝钢')
        else:rail(x-2.833,y-2.147,x-2.347,y-2.147,.319,.901,.76,'拉丝钢')
    # Sloping approach along the facade.
    # Continuous ramp, top flush with the landing and lower apron.
    xw,xe=-242.548,-239.91
    south,north=y-2.124,y-.264
    mesh([(a,b,h) for a,b,h in ((xw,south,.062),(xe,south,.062),(xe,north,.062),(xw,north,.062),
         (xw,south,.135),(xe,south,.342),(xe,north,.342),(xw,north,.135))],boxfaces,'石板')
    for k in [-1,1]:
        bar((-239.795,y-1.188+k*.903,1.216),(-242.517,y-1.188+k*.903,1.037),.053,.053,'拉丝钢')
        for i in range(3):pole(-239.812-1.34*i,y-1.188+k*.903,.123,1.101-.094*i,.034,'亮钢')
    flush('门诊 · 入口、坡道和玻璃雨棚')

def clinic_approach():
    # The western projecting wing in P017b interrupts the mapped service
    # centreline. Keep a broad clear apron in front of both wings.
    slab(-257.151,93.047,.132,52.374,9.818,.168,'院铺')
    slab(-284.278,94.388,.123,4.157,11.878,.153,'通砖')
    slab(-283.489,105.652,.124,8.955,10.769,.153,'通砖')
    slab(-232.561,101.769,.119,3.692,17.811,.156,'石径')
    for x,y in [(-260.465,92.208),(-246.514,92.756)]:
        slab(x,y,.141,1.531,1.534,.103,'种植土')
        for s in [-1,1]:
            box(x+s*.76,y,.148,.101,1.611,.079,'石板')
            box(x,y+s*.749,.149,1.424,.103,.081,'石板')
    lots.cycles(-260.884,95.443,12,z=.138)
    lots.cycles(-277.127,91.491,8,z=.131)
    bike_lane()
    flush('门诊庭院')
    tree('国槐',-260.465,92.208,12.684,.732,.141)
    tree('国槐',-246.514,92.756,13.392,.758,.141)
    for y in [98.566,109.442]:
        tree('白蜡',-284.346,y,9.253,.731,.111)
    hedge(-273.623,91.982,-268.544,91.982,.852,.711,.131)

def grove():
    # P017: the two rounded shrubs and slat fence face the glazing,
    # from the east side of the lane. The temporary barriers are omitted.
    west=-225.625
    east=-221.723
    x=(west+east)*.5
    slab(x,105.18,.197,east-west,10.591,.091,'短草')
    box(x,99.93,.238,east-west+.071,.143,.198,'石板')
    box(east,105.185,.229,.146,10.651,.203,'石板')
    for j in range(2):
        box(west,105.168,.21+.167*j,.038,10.694,.033,'柚木')
    for j in range(68):
        box(west-.036,99.962+j*.156,.27,.052,.089,.303,'木隔片')
    flush('校医院对面 · 木栅小园')
    for y in [101.484,104.436,108.973]:
        for dx in [-.894,.872]:
            shrub(x+dx,y,.826,1.264,.197)

def marking():
    # P017. Yellow paint with worn patches and a pair of utility covers.
    # Height follows the two adjoining pavement slabs in lowhall.
    xmin,xmax=-232.356,-222.38
    ymin,ymax=90.132,99.153
    edge=-228.244
    def stripe(a,b,c,d,width,offset=0):
        n=ceil(hypot(c-a,d-b)/.297)
        for i in range(n):
            if R.random()<.044:continue
            lo=i/n
            hi=(i+u(.758,.964))/n if R.random()<.111 else (i+1)/n
            x0,y0=mix(a,c,lo),mix(b,d,lo)
            x1,y1=mix(a,c,hi),mix(b,d,hi)
            h=.1434 if (x0+x1)*.5<edge else .1476
            strip(x0,y0,x1,y1,h+offset,width*u(.917,1.05),.0024,'网格黄')
    for t in (0,1):
        x=mix(xmin,xmax,t)
        y=mix(ymin,ymax,t)
        stripe(x,ymin,x,ymax,.147,.0007)
        stripe(xmin,y,xmax,y,.149,.0011)
        w=xmax-xmin
        h=ymax-ymin
        for k in range(-3,5):
            shift=k*2.612
            a=max(0,-shift)
            b=min(w,h-shift)
            if b-a<.295:continue
            stripe(xmin+a,y+(a+shift)*(1-2*t),xmin+b,y+(b+shift)*(1-2*t),.105,t*.0003)
    for x,y in [(-224.844,93.746),(-230.216,95.623)]:
        box(x,y,.142,1.096,.703,.023,'铅灰')
        box(x,y,.153,.978,.595,.012,'檐口')
        for i in range(14):box(x-.45+i*.069,y,.161,.011,.569,.008,'铅灰')
        for i in range(9):box(x,y-.269+i*.067,.161,.964,.011,.008,'铅灰')
        for s in [-1,1]:box(x+.353*s,y,.164,.076,.036,.014,'铁艺')
    flush('社区门诊东南 · 交叉黄线与检修口')

def west_roof():
    x0,x1=-279.375,-266.594
    y0,y1=92.487,98.074
    yy=(y0+y1)*.5
    z,h=11.376,12.191
    slab(-272.984,95.319,z,12.784,5.58,.181,'屋面')
    for y in [y0,y1]:
        verts=[(x0,y,z),(x1,y,z),(x1,yy,h),(x0,yy,h)]
        if y>yy:verts.reverse()
        face(verts,'屋瓦')
        for i in range(7):
            t=(i+.5)/7
            rod((x0,mix(y,yy,t),mix(z,h,t)),(x1,mix(y,yy,t),mix(z,h,t)),.025,'棕',6)
        for x in (x0,x1):rod((x,y,z),(x,yy,h),.057,'檐口')
    for i,x in enumerate([x0,x1]):
        pts=[(x,y0,z),(x,y1,z),(x,yy,h)]
        face(pts if i else pts[::-1],'旧红砖')
    rod((x0,yy,h),(x1,yy,h),.073,'檐口')

def build():
    prepare();seed('医疗');collection('08 · 会务与后勤/校医院')
    with place('校医院 · 社区卫生服务中心',way=443) as ob:
        ob['校准']='R319_002 门诊入口和 P017b 东、南玻璃立面，R242_bg08 为旧照，R328 分层表。北墙、非机动车带参考 P121，窗间距与西端长度为估计。'
        wings();extension()
    with place('门诊前场'):
        clinic_approach()
    with place('社区中心东侧道路对面绿地'):
        grove()
        marking()
