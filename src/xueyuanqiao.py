"""Street frontage of Xueyuanqiao A. Independent geometry, WMC19/21 observed
from the northeast, checked against the south end of the R302_001 aerial.
No subsurface platform. Interior features are limited to the visible entrance.
"""
from core import *
from materials import mat
from lighting import practical

def finish():
    for k,h,r,m,g in [
      ('面板','4b5059',.435,.318,0),('山墙','372e30',.844,.051,0),
      ('石台','aaa8a4',.674,.013,0),('顶棚','5b646e',.55,.33,0),
      ('玻璃','3a5255',.174,.31,.023),('铭牌','826d58',.43,.736,0),
      ('站蓝','07416e',.338,.184,.281),('深蓝','13243c',.366,.154,.194),
      ('标志','f3fbff',.412,.12,.652),('昌平','eb54b5',.33,.14,.327),
      ('红柱','892c3a',.423,.197,0),('筒灯','fff2da',.31,0,2.871)]:
        mat('地铁 · '+k,h,r,m,g,grain=(32,.292,.000981) if k=='石台' else None)

P='地铁 · '
def roundel(x,y,z,R):
    """Model the station's physical sign from circular and straight segments."""
    rod((x,y+.094,z),(x,y,z),R,'拉丝钢',64)
    rod((x,y+.001,z),(x,y-.013,z),R*.973,P+'深蓝',64)
    pts=[(x+R*.895*cos(t),y-.027,z+R*.895*sin(t))for t in np.linspace(.047,6.204,64)]
    for a,b in zip(pts,pts[1:]):rod(a,b,R*.085,P+'标志',8)
    for a,b in [((.899,.021),(.29,.021)),((-.349,-.507),(-.349,.505)),
                ((-.409,-.427),(.096,-.427)),((-.408,.424),(.096,.424)),
                ((.086,.425),(.277,.338)),((.276,.338),(.276,.118)),
                ((.276,.118),(.181,.011)),((.188,.011),(.319,-.114)),
                ((.319,-.114),(.251,-.367)),((.263,-.367),(.08,-.427))]:
        def xy(v):return(x+R*v[0],y-.035,z+R*v[1])
        rod(xy(a),xy(b),.079*R,P+'标志',9)
    flush('地铁 · 吊牌镶边与站标')

def nameboard():
    for x in (-1.565,1.698):
        pole(x,.481,5.161,.924,.188,P+'红柱',24)
        pole(x,.481,5.138,.189,.239,'铅灰')
    box(0,.47,6.394,5.482,.489,1.163,'深铝')
    for s in (-1,1):
        b=.47+s*.251
        box(-.366,b,6.394,4.707,.018,1.128,P+'站蓝')
        box(2.358,b,6.394,.693,.023,1.134,P+'昌平')
    box(2.746,.47,6.394,.019,.474,1.123,P+'标志')
    text('A',2.762,.47,6.42,.349,.684,P+'深蓝',pi/2,.009)
    text('地铁学院桥站',.486,.201,6.567,2.586,.416,P+'标志',depth=.01,spacing=1.088)
    text('Xueyuanqiao Station',.364,.199,6.153,2.367,.177,P+'标志',depth=.008)
    for j,g in enumerate('昌平线'):
        text(g,2.358,.194,6.783-j*.313,.249,.25,P+'深蓝',depth=.007)
    # The secondary board occupies the inside of the deep reveal.
    box(0,.345,3.832,5.647,.245,.883,'铅灰')
    box(-.959,.214,3.832,3.703,.021,.805,P+'深蓝')
    box(1.861,.213,3.832,1.881,.024,.806,'黑钢')
    text('学院桥站',-1.126,.19,3.938,.98,.206,P+'标志',depth=.008)
    text('Xueyuanqiao Station',-1.106,.191,3.681,1.044,.081,P+'标志',depth=.006)
    box(.203,.189,3.831,.609,.034,.311,P+'昌平')
    text('昌平线',.199,.167,3.859,.456,.127,P+'深蓝',depth=.004)
    flush('地铁学院桥站 · 东向与北向标识',bevel=.007)
    roundel(-1.61,.138,6.394,.773)
    roundel(-2.066,.127,3.841,.184)

def shell():
    # Local x points north along the pavement, y points west into the station.
    lo,hi=-22.154,4.243
    U=(lo+hi)*.5; W=hi-lo
    slab(U,3.637,.454,W,7.244,.463,'中灰')
    slab(U,3.629,5.196,W,7.346,.267,'深铝')
    slab(U,3.629,5.243,W+.046,7.429,.073,P+'面板')
    box(U,7.138,2.648,W,.24,4.938,P+'顶棚')
    def panels(x,X,y,Y,n,south=False):
        d=(X-x)/n
        box((x+X)*.5,.213,(y+Y)*.5,X-x,.219,Y-y,'铁艺')
        for j in range(n):
            m=P+('面板' if j%4!=1 or not south else '山墙')
            box(x+d*(j+.5),.039,(y+Y)*.5,d-.023,.113,Y-y-.016,m)
    panels(-2.86,2.86,4.22,5.14,4)
    panels(2.86,hi,.451,5.14,1)
    panels(-5.891,-2.86,.45,5.14,2)
    m=5
    pitch=(-5.891-lo)/m
    def bay(x,z,w,d,h,a):
        box(x,d*.5,z+h*.5,w,d,h,a)
    for j in range(m):
        x=lo+(j+.5)*pitch
        bay(x,4.23,pitch+.013,.734,.911,P+'山墙')
        bay(x,.45,pitch+.017,.816,.149,'铅灰')
        box(x,.734,2.421,pitch,.06,3.674,P+'玻璃')
        for k in range(5):
            box(x+(k-2)*pitch*.25,.69,2.421,.055,.086,3.681,'铁艺')
        for h in (.609,3.721,4.233):box(x,.69,h,pitch,.11,.081,'铁艺')
        for s in (-1,1):
            box(x+s*(pitch*.5-.283),.355,2.768,.556,.768,4.683,P+'面板')
        box(x+pitch*.5,.343,2.775,.018,.717,4.698,'铁艺')
    flush('学院桥 A · 金属挂板、腰窗与压顶',bevel=.008)
    # Recessed north end. Deep jambs run from the pavement to the glass.
    for s in (-1,1):
        x=(U+s*W*.5)
        box(x-s*.179,3.615,2.774,.266,7.032,4.731,P+'玻璃')
        for j in range(4):
            box(x-s*.264,.351+j*2.146,2.756,.566,.687,4.772,P+'面板')
        box(x-s*.238,3.615,4.861,.489,7.048,.583,P+'山墙')
    box(0,3.619,3.552,5.663,6.428,.267,P+'顶棚')
    for x in (-2.886,2.886):
        box(x,3.509,1.901,.113,6.997,3.041,P+'面板')
        box(x*.964,1.113,1.463,.11,.337,2.062,'深铝')
    for i in range(21):
        box(0,.538+.31*i,3.409,5.592,.018,.017,'铝窗')
    for x in (-1.947,0,1.947):
        for y in (1.36,3.873,5.691):
            pole(x,y,3.395,.029,.093,'铁艺',18)
            pole(x,y,3.384,.031,.081,P+'筒灯',18)
        practical('学院桥 · 站口下照',(x,2.33,3.272),39.,(1.,.789,.594),.19,(x,.46,.17),86,8.)
    # Far edge of the landing; only the tops of the handrail returns are visible.
    for x in (-1.89,-.594,.731,1.987):
        for j in range(5):
            box(x,4.14+j*.548,.832,.096,.526,.756,P+'玻璃')
        for a in (.478,.517,1.168):box(x,5.186,a,.122,2.657,.064,'拉丝钢')
        hub=(3.873,.923)
        box(x,5.236,1.226,.145,2.781,.073,'黑漆')
        pts=[(x,*circ(*hub,.304,t))for t in np.linspace(pi*.5,pi*1.49,17)]
        for a,b in zip(pts,pts[1:]):rod(a,b,.041,'黑漆',8)
    # A, round platform displays and edge guides.
    for x in (-1.783,1.783):
        for j in (-1,1):pole(x+j*.494,2.253,2.981,.447,.016,'铅灰')
        box(x,2.253,2.926,1.303,.026,.319,P+'深蓝')
        box(x,2.227,2.931,.664,.016,.083,P+'站蓝')
    for z,m in ((1.147,P+'铭牌'),(2.399,P+'标志')):
        box(3.512,-.059,z,1.176,.093,.609 if z<2 else .521,m)
        for i in range(7):
            box(3.522,-.109,z+.157-i*.049,1.022-(i%3)*.081,.006,.019,'深铝')
    box(3.108,-.121,2.417,.351,.033,.311,P+'标志')
    text('A',3.108,-.143,2.414,.153,.214,P+'深蓝',depth=.003)
    for x in (3.633,-2.239):
        rod((x,.11,4.929),(x,-.298,4.929),.043,'白铝')
        pole(x,-.298,4.739,.213,.084,'铝边')
        blob(x,-.298,4.726,.081,.081,.087,'铁艺')
    flush('学院桥 A · 入口洞口、扶手、顶棚、楣牌与灯具')

def apron():
    for i in range(3):
        top=.454-.121*i
        w=8.182+.624*i
        reach=2.149+.335*i
        for j in range(8):
            x=(j-3.5)*w/8
            slab(x,-reach*.5,top,w/8-.009,reach,.121,P+'石台')
            slab(x,-reach+.063,top+.001,w/8-.019,.017,.004,'烟')
    for i in range(-4,5):
        x=i*1.236+.579
        pole(x,-4.536,.118,.692,.119,'拉丝钢',20)
        for z in (.38,.581):
            pole(x,-4.536,z,.098,.123,'黄砂',20)
        pole(x,-4.536,.778,.039,.122,'亮钢',20)
    for x in (-7.637,-5.335,-4.237):
        pole(x,-1.03,.102,2.175,.059,'亮钢')
    for x,w in [(-6.441,2.246),(-4.846,.995)]:
        box(x,-1.048,1.886,w,.13,1.458,'拉丝钢')
        box(x,-1.129,1.893,w-.083,.019,1.363,'浅米'if w>1.5 else P+'站蓝')
        for k in range(15):
            box(x,-1.142,2.412-k*.077,w*.851 if k%5 else w*.49,.009,.047 if k%5==0 else .023,
                ('铅灰' if k%5 else '赭红')if w>1.5 else '白铝')
    # Small bars bridge the two gaps to the grey street fence.
    for a,b in ((4.245,5.144),(-22.421,-22.144)):
        for x in np.linspace(a,b,max(2,round((b-a)/.13))):pole(x,.226,.079,2.11,.021,'拉丝钢')
        for h in (.173,1.102,2.189):
            rod((a,.226,h),(b,.226,h),.025,'拉丝钢')
    flush('学院桥 A · 三层踏步、公告牌和反光柱',bevel=.006)

def build():
    finish()
    collection('10 · 街景/学院路 · 地铁学院桥站 A 口')
    with place('地铁学院桥站 A 口',394.118,-224.316,pi/2)as root:
        root['参考']='WMC19、21，R302_001。2025 街景，教十楼山墙与柱线估位，非测绘。'
        root['范围']='公开可见的地面站口。扶梯仅上部，浅景模拟洞口；小字公告为排版示意。'
        slab(-7.679,-2.615,.117,36.862,6.299,.158,'通砖')
        slab(-7.679,-5.803,.134,36.862,.176,.248,'水泥')
        flush('路沿 · 学院路站前三层台阶下')
        shell();apron();nameboard()
