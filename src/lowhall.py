"""Gabled buildings on three sides of 鑫园.
The three wings have similar brickwork and different doors, roofs and bays.
"""
from civic import *
import park, dining

brick='餐厅砖墙'
trim='铅灰'
pier='干挂'
def pitch(x,y,w,d,h,rise,axis=0,m='屋瓦'):
    def p(i,j,k):return (*off(x,y,axis,i,j),k)
    for s in [-1,1]:
        a=p(0,-d/2,h+rise);b=p(0,d/2,h+rise)
        c=p(w*.5*s,d/2,h);e=p(w*.5*s,-d/2,h)
        quad(a,b,c,e,m)
        bar(c,e,.219,.216,trim)
        for j in range(ceil(d/.391)):
            z=-d*.5+.391*j
            bar(p(w*.5*s,z,h+.022),p(.004,z,h+rise+.022),.048,.043,'赤陶' if m=='屋瓦' else '石灰')
        q=d*.5*s
        face([p(-w/2,q,h-.107),p(0,q,h+rise),p(w/2,q,h-.107)],'肋板')
        for j in range(ceil(rise/.109)):
            z=j*.109
            width=w*(1-z/rise)
            bar(p(-width/2,q+.023*s,h+z),p(width/2,q+.023*s,h+z),.081,.052,'烟')
        for S in [-1,1]:bar(p(S*w/2,q+.096*s,h),p(0,q+.096*s,h+rise),.258,.263,'银灰')
    bar(p(0,-d*.502,h+rise+.047),p(0,d*.502,h+rise+.047),.163,.104,m)
def side(x,y,w,a,n,gate=0,AC=True):
    pos,B=frames(x,y,a)
    for i in range(n+1):
        t=(i/n-.5)*w
        B(t,.189,2.386,.524,.477,4.53,pier)
        B(t,.444,2.364,.046,.033,4.477,trim)
        if i==n:break
        t+=.5*w/n
        if gate and i+1==gate:
            B(t,.538,.284,3.146,1.132,.212,'石板')
            steps(*pos(t,1.045),.133,3.201,2,.268,.091,a,hand=False)
            door(*pos(t,.128),.298,3.169,3.373,a,4,'深铝')
            visor(*pos(t,.147),3.611,3.597,1.852,a,stays=False,lamp=False)
            continue
        window(*pos(t,.031),2.35,w/n*.594,2.216,a,'band','深铝',embed=.106)
        if AC and i%3==0:put(units['small'],(*pos(t+.416,.229),3.859),a)
    B(0,.192,4.509,w+.41,.828,.323,'铅灰')
    for t in [-w/2,w/2]:
        dining.flute(*pos(t,.474),2.319,.583,4.407,a)
def office(x,y,w,d,is_public):
    # Low freestanding T of public health rooms in the west, faculty canteen east.
    a=0
    H=4.551
    base(x,y,.059,w,d,H-.1,brick)
    slab(x,y,.173,w+1.245,d+1.328,.149,'凝灰铺地')
    pitch(x,y,w+.931,d+1.347,H,2.046,0,'屋瓦' if not is_public else '红粉刷')
    for s in [-1,1]:
        side(x+s*w/2,y+.578,d-1.27,s*pi/2,8,
             5 if s>0 else (4 if is_public else 0),is_public or s!=1)
    side(x,y+d/2,w,pi,5,3,False)
    Y=y-d/2
    for s in [-1,1]:
        x1=x+s*(w/2-1.312)
        base(x1,Y+1.081,.167,5.289,3.411,4.251,brick)
        slab(x1,Y+1.137,4.57,5.712,4.157,.387,'铅灰')
        for j in range(2):
            window(x1+(j-.5)*2.186,Y-.671,2.385,1.234,2.311,0,'band','深铝',embed=.106)
        box(x1,Y-.73,2.372,.403,.478,4.248,'门石')
        dining.flute(x1+s*2.426,Y-.707,2.322,.524,4.358,0)
        for j in range(2):put(units['hvac1'],(x1+s*.795,Y+.132+1.408*j,4.566),0,.672)
    if is_public:
        # White stone proscenium around a single-storey entrance.
        W=w-6.521
        for j in range(3):
            dx=W+.599*j;h=3.998+.284*j
            for s in [-1,1]:base(x+dx*.5*s,Y-.53-j*.391,.124,.404,1.38,h,'干挂')
            slab(x,Y-.53-j*.391,h+.328,dx+.344,1.411,.422,'干挂')
        door(x,Y-.046,.547,5.382,2.862,0,4,'深铝')
        for j in range(2):
            t=x+(j-.5)*9.214
            box(t,Y-.09,2.263,2.871,.262,1.339,'拉丝钢')
            box(t,Y-.229,2.221,2.751,.083,1.151,'厚纸' if j else '门石')
            text('公共卫生部' if not j else '社区卫生服务中心',t,Y-.286,2.669,1.682,.173,'医青' if '医青' in mats else '绿松',depth=.01)
            for i in range(2):
                box(t+.68*(1 if i else -1),Y-.291,2.11,1.253,.049,.774,('伞红' if i else '浅米') if j else '银灰')
                for k in range(4):box(t+.68*(1 if i else -1),Y-.327,2.294-.118*k,.853,.037,.037,'白铝' if j else '烟')
        slab(x,Y-.964,.552,W+1.642,2.085,.562,'石板')
        steps(x,Y-1.973,.148,W+1.42,3,.321,.135,hand=False)
        for i in (-1,1):
            box(x+1.982*i,Y-1.331,.551,1.156,1.475,.049,'深石')
            bar((x+1.982*i,Y-2.019,.538),(x+1.982*i,Y-3.304,.133),1.156,.086,'深石')
    else:
        # Projecting wind lobby with two double leaves.
        box(x,Y-.727,2.388,5.087,1.638,3.84,'烟灰玻璃')
        slab(x,Y-.694,4.437,6.495,2.867,.578,'灰挂板')
        door(x,Y-1.556,.637,4.497,3.477,0,4,'深铝')
        for s in [-1,1]:
            box(x+s*1.04,Y-1.862,2.484,1.519,.029,.697,'绿松')
            text('出口',x+s*1.04,Y-1.888,2.423,.935,.351,'白字',depth=.014)
        slab(x,Y-.972,.624,5.738,2.36,.561,'花岗灰')
        steps(x,Y-2.141,.148,5.737,3,.323,.159,hand=False)
        rail(x+2.83,Y-2.56,x+5.8,Y-2.56,.312,.859)
    flush('公共卫生部与工会' if is_public else '教工食堂 · 玻璃门廊')
def canteen():
    # Long east-west gable and a small east service building.
    x=-104.714;y=146.205;w=45.086;d=15.481
    base(x,y,.053,w,d,4.423,brick)
    pitch(x,y,d+.948,w+.833,4.542,2.583,pi/2)
    for s in [-1,1]:
        side(x,y+s*d*.5,w,pi if s>0 else 0,11,9 if s>0 else 2)
    side(x-w/2,y,d,-pi/2,3,2)
    X=x+w/2
    for s in [-1,1]:
        window(X+.016,y+4.791*s,2.328,1.964,2.243,pi/2,'band','深铝',embed=.106)
        base(X+.324,y+s*3.366,.141,.65,.635,5.941,'干挂')
    door(X+.133,y,.391,2.103,2.71,pi/2,2,'深铝')
    slab(X+.633,y,.396,2.063,3.173,.35,'石板')
    steps(X+1.627,y,.126,3.21,2,.325,.139,pi/2,hand=False)
    visor(X+.147,y,3.247,2.277,1.857,pi/2,stays=False,lamp=False)
    for j in range(4):put(units['hvac1'],(-105.531+j*3.053,137.666,.178))
    slab(x,y,.143,w+1.269,d+1.78,.171,'防滑砖')
    base(-84.017,136.416,.045,8.637,5.972,3.288,'红机砖')
    slab(-83.975,136.429,3.56,9.307,6.371,.442,'灰挂板')
    door(-85.625,139.412,.182,1.727,2.188,pi,2,'烟')
    for a,x1,y1 in [(pi,-81.895,139.449),(pi/2,-79.627,136.431),(0,-83.883,133.392)]:
        window(x1,y1,2.051,2.368,1.38,a,'guard',embed=.106)
    flush('清真餐厅 · 东入口与服务间')
def kiosk():
    # P024l and P025f. The location is specified by R796, R797 and D31_206.
    # R165 still lists a single outdoor unit. No legible screen text is inferred.
    with place('教工食堂东 · 24小时自助图书馆',-79.73,129.527) as ob:
        ob['佐证']='2020 试运行通知、2021 轮播重登、2022 手册及 2026 图书服务中心简介。棚面和蓝灰柜机见全景。灯牌采用两次通知中的服务名称，原字像素不足。书格、屏显和尺寸近似。'
        mat('借阅红屏','dd271a',.327,.066,1.764)
        mat('书柜蓝','234f86',.396,.314)
        mat('木檐柱','995441',.574,grain=(23.17,.531,.006))
        mat('棚下透光板','c7bc98',.389,.078,.045)
        slab(0,0,.179,4.073,4.395,.138,'石板')
        for s in (-1,1):
            for t in (-1,1):
                x=1.579*s;y=1.763*t
                base(x,y,.143,.237,.244,3.272,'木檐柱')
                for dx in [-.082,0,.082]:
                    box(x+dx,y+.129*t,1.783,.063,.024,3.213,'木檐柱')
                    box(x+.125*s,y+dx,1.783,.029,.062,3.209,'木檐柱')
                for k in (.318,2.784,3.122):
                    box(x,y,k,.278,.284,.038,'红座')
                box(x,y,.218,.331,.337,.182,'水泥')
            box(1.831*s,0,3.375,.147,4.411,.209,'红座')
            box(0,2.131*s,3.351,3.667,.11,.182,'木檐柱')
        for j in range(9):
            box(0,(j-4)*.494,3.327,3.621,.077,.109,'木檐柱')
        slab(0,0,3.426,3.698,4.191,.069,'棚下透光板')
        for j in range(11):box((j-5)*.362,0,3.454,.038,4.314,.058,'红座')
        for t in (-1,1):box(.952,.856*t,3.239,.028,.027,.298,'黑钢')
        box(.952,0,2.94,.117,2.356,.392,'玄')
        # The service name comes from both announcements. It is not an
        # attested transcription of the LED. Fine grille at the top and foot.
        text('24小时自助图书馆',1.016,0,2.947,2.217,.241,'借阅红屏',a=pi/2,depth=.005,spacing=1.213,bevel=.0007)
        for k in (-1,1):box(1.017,0,2.945+k*.158,.018,2.326,.009,'烟')
        # The long grey machine contains a display, shelf window and pickup bay.
        base(-.595,0,.178,1.038,2.664,2.218,'银灰')
        slab(-.592,0,2.539,1.155,2.713,.167,'铝边')
        box(-.061,-.481,1.464,.078,1.487,1.593,'楼道')
        colors=['赭红书脊','柚木','玉白','杏','天蓝漆','门铜','青','玄','赤陶','灰影']
        mat(colors[0],'953536',.693)
        for r in range(5):
            z=.706+.302*r
            box(-.012,-.481,z,.075,1.441,.025,'深铝')
            for j in range(25):
                h=.186+.072*(.5+.5*sin(7.432*j-2.15*r))
                box(-.008,-1.161+.057*j,z+h*.5+.013,.049,.045,h,colors[int(abs(sin(7.731*j+2.283*r))*113)%len(colors)])
        for y in [-.339,.021]:
            box(.022,y,1.462,.017,.006,1.479,'亮钢')
        box(.003,.831,1.678,.229,.723,.614,'灰面')
        box(.125,.831,1.678,.017,.669,.538,'玄')
        box(.142,.831,1.678,.019,.543,.444,'玻2')
        box(.032,.831,1.126,.254,.707,.234,'深铝')
        box(.164,.831,1.132,.032,.601,.173,'玄')
        box(.228,.831,1.037,.304,.712,.041,'铝边')
        for t in (-1,1):
            box(-.561,t*1.386,1.306,1.119,.194,2.208,'书柜蓝')
            box(-.561,t*1.486,2.081,.836,.029,.139,'灰白')
            box(-.561,t*1.487,1.629,.453,.038,.462,'铅灰')
            box(-.561,t*1.516,1.632,.363,.027,.35,'玄')
        box(.016,1.283,1.729,.08,.123,.616,'白字')
        for j in range(11):box(.057,1.281,1.984-.048*j,.014,.093,.012,'烟')
        flush('借阅亭 · 四柱、透光檐、触摸屏与两面侧柜')
    with place('教工食堂东 · 两片草坪和步道'):
        for x,y,w,d in [(-79.06,124.476,4.669,4.591),(-79.17,110.669,4.714,6.764)]:
            slab(x,y,.186,w,d,.152,'草坪')
            for s in (-1,1):
                slab(x+w*.5*s,y,.233,.112,d+.081,.135,'石板')
                slab(x,y+d*.5*s,.233,w,.112,.134,'石板')
        slab(-79.561,119.412,.181,6.123,3.428,.119,'凝灰铺地')
        flush('借阅区 · 草坪和门前步道')
        state=R.getstate()
        tree('白蜡',-79.544,124.507,8.724,.813,.168)
        R.setstate(state)
def build():
    dining.prepare();seed('三处平房')
    for j,name,x,y,w,d in [(442,'校医院公共卫生部 · 工会',-199.714,115.281,21.318,33.523),(379,'教工食堂',-91.548,116.935,18.026,32.992)]:
        collection('08 · 会务与后勤/'+('校医院' if j==442 else '教工与清真餐厅'))
        with place(name,way=j) as ob:
            ob['依据']='P018f P019r P020l，R313 公共卫生部，校图工会。' if j==442 else 'P021r、P022l、P025f，校图教工食堂。'
            office(x,y,w,d,j==442)
    with place('清真餐厅',way=394):
        canteen()
    kiosk()
    collection('00 · 地形与街道/餐饮中心周边铺地')
    with place('鑫园南 · 花岗岩铺地',way=692):
        slab(-153.773,92.656,.143,148.954,13.496,.184,'院铺')
        slab(-226.289,96.662,.139,12.772,36.053,.152,'院铺')
        slab(-75.089,119.38,.131,10.36,72.527,.163,'凝灰铺地')
        slab(-83.619,138.293,.153,13.771,6.248,.171,'院铺')
        slab(-85.181,126.078,.156,12.405,20.761,.164,'院铺')
        slab(-142.661,96.773,.148,124.144,.378,.021,'石板')
        for x in np.arange(-216,-84,6.272):
            slab(x,89.945,.15,.21,8.364,.018,'水泥')
            slab(x,94.333,.152,.497,.486,.017,'花岗灰')
        lots.cycles(-208.762,96.35,7,pi,z=.144)
        lots.cycles(-76.689,130.063,10,-pi/2,z=.134)
        lots.cycles(-79.186,115.974,9,pi,z=.156)
        lots.cycles(-85.582,97.42,3,0,z=.154)
        lots.cycles(-85.297,151.008,4,pi/2,z=.148)
        lots.parking(-171.201,86.828,7,0,z=.146,p=.75)
        # A lamp post marks the end of the northern stair in the 2023 pano.
        for x in [-209.811,-83.115]:
            pole(x,95.117,.124,4.258,.065,'铅灰')
            rod((x,95.12,4.225),(x-.541,94.953,4.63),.052,'铅灰')
            blob(x-.556,94.945,4.611,.264,.116,.083,'白铝')
    collection('06 · 植物/社区门诊与工会')
    with place('工会西 · 春花与绿篱'):
        slab(-216.991,116.766,.137,9.681,29.131,.174,'林阴')
        flush('林下')
        for j in range(5):
            tree('海棠',-216.856+u(-1.221,1.128),104.764+5.61*j,5.768,.938,.152)
            shrub(-213.789,103.023+6.126*j,.93,1.108,.128)
        tree('国槐',-218.419,100.856,12.497,.878,.113)
        tree('毛白杨',-209.595,86.534,13.19,.63,.15)
        for x in (-202.664,-190.853,-139.685,-128.01):
            tree('毛白杨',x,139.632,u(12.892,15.621),.866,.105)
