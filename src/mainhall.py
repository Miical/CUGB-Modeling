"""教五楼东立面。沿学院路入口轴线，局部 x 指北、-y 指东。"""
from craft import *

def cladding(x,y,w,a=0,n=4,air=.49,entrance=False,detail=1,side_doors=False,west=False):
    def B(t,s,z,dx,dy,dz,m):
        xx,yy=off(x,y,a,t,-s)
        box(xx,yy,z,dx,dy,dz,m,a)
    B(0,.081,1.005,w,.246,2.01,'深石')
    B(0,.076,3.28,w,.241,3.50,'花岗红')
    for j in range(5):
        z=3.156+j*3.84
        if j>=1:
            B(0,.137,z-1.899,w,.041,.035,'院砖')
        for k in range(n):
            pitch=w/n;t=(k+.5-n/2)*pitch
            central=entrance and abs(k-7)<=1
            ww=min(pitch*.584,1.818)
            # WMC01, P056: the middle triplet is compressed, outer two
            # openings are narrow and the five intermediate bays are regular.
            if entrance:
                t=[-24.76,-21.12,-17.28,-13.44,-9.6,-5.76,-2.081,0,2.081,
                       5.76,9.6,13.44,17.28,21.12,24.76][k]
                ww=1.086 if k in (0,14) else 1.729
            if west:
                # D16_007. Eight lights to either side of the centred,
                # staggered flight. First/last centre x438/709 on a 1236 px
                # image. Both wings have four lights in the middle 62%.
                if n==16:
                    t=((-31.975+3.814*k) if k<8 else (5.277+3.814*(k-8)))
                    ww=1.744
                else:
                    t=(k-1.5)*2.508
                    ww=1.513
            if side_doors:
                ww=1.184 if k in (0,8) else (3.57 if k==4 else 1.876)
            if j==0 and ((entrance and abs(t)<9.3) or (side_doors and abs(t)<5.75)):continue
            if j>=1:
                if not central:
                    B(t,.162,z-1.902,ww+.285,.074,1.542,'赭红')
                    B(t,.207,z-1.905,ww+.197,.052,1.432,'教五窗间墙')
                if not central and not (side_doors and k==4):
                    B(t,.244,z-1.906,.348,.054,.289,'象牙')
                elif k==n//2:
                    if central:B(0,.182,z-1.907,6.332,.109,1.474,'教五窗间墙')
                    B(0,.244,z-1.907,4.26 if central else 2.04,.04,.285,'浅米')
            xx,yy=off(x,y,a,t,-.21)
            window(xx,yy,z,ww,2.125,a,'sand',frame='铝窗',detail=detail,glassratio=.73)
            if j>0 and (central and (k,j) in [(6,4),(8,2),(8,3),(8,4)] or not central and R.random()<air):
                side=(1 if t>0 else -1) if entrance else choice([-1,1])
                # The outside units sit just below the sill, offset toward
                # the respective edges. Keep clear of the continuous inlay.
                f=t+(.66 if central else .411)*side
                xx,yy=off(x,y,a,f,-.51)
                put(units[choice(['pipe','pipe','small'])],(xx,yy,z-1.568),a)
                if detail>1:
                    def lead(dx,h,d=.324):return (*off(x,y,a,f+dx*side,-d),z+h)
                    curve('空调软管',[lead(.373,-1.47,.466),lead(.65,-1.493),lead(.87,-1.2),lead(.9,-.53),lead(.97,-.26,.089)],.018,'烟')
            if detail and j>=1 and not central:B(t-.5*pitch,.081,z,.021,.202,3.832,'黄砂')
    if west and n==16:
        # The centre is a broad three-light unit, halfway down a
        # regular bay. Door and cellar level are screened by vegetation.
        for j in range(5):
            z=1.693+3.857*j
            if not j:
                door(*off(x,y,a,0,-.119),.184,3.016,3.133,a,2,'铝窗')
                B(0,.578,3.459,4.571,1.707,.226,'浅米')
                continue
            B(0,.144,z,6.287,.148,3.875,'教五窗间墙')
            for k in (-1,0,1):
                window(*off(x,y,a,k*1.979,-.21),z,1.807,2.161,a,'sand','铝窗',detail=2,embed=.111)
            B(0,.258,z+1.741,5.647,.152,.32,'浅米')
            B(0,.248,z-1.515,4.449,.127,.105,'赭红')
        B(0,.158,18.842,6.281,.179,1.347,'教五窗间墙')
    for t,z,h,f,m in [(0,4.925,.229,.281,'墙脚'),(0,5.09,.099,.312,'黄砂'),
                      (0,19.42,.21,.26,'檐口'),(0,19.61,.224,.34,'黄砂'),(0,19.90,.31,.55,'浅米'),
                      (0,20.115,.116,.67,'灰白'),(0,20.47,.61,.41,'石板'),(0,20.829,.123,.49,'灰白')]:
        B(t,f*.5,z,w+.18,f,h,m)
    for i in range(int(w/1.55)):B(-w/2+.89+i*1.55,.414,20.462,.019,.013,.578,'烟')
    for j in range(int(w/3.43)):
        B(-w/2+1.4+j*3.43,.517,19.94,.145,.133,.239,'石灰')
    if w>12:
        for t in (-w*.29,w*.29):
            xx,yy=off(x,y,a,t,-.421)
            pole(xx,yy,.43,19.123,.094,'石板')
            for j in range(5):
                pole(xx,yy,2.71+j*3.84,.075,.124,'中灰')
                B(t,.218,2.71+j*3.84,.136,.45,.049,'石板')
def grand_entrance():
    # Three doorways and metal fascia from P056f, scaled against the wall
    # joints and outer columns in WMC01 and the oblique angle in R819_006.
    base(0,-11.52,.06,19.13,1.21,5.915,'干挂')
    base(0,-13.93,.019,19.43,5.51,1.184,'花岗灰')
    for x in (-8.5,-4.52,4.52,8.5):
        base(x,-16.04,1.19,1.54,1.33,4.96,'干挂')
        base(x,-16.04,1.184,1.59,1.37,.493,'花岗红')
        base(x,-16.04,5.807,1.574,1.364,.251,'铝窗')
    for x in [-6.53,6.53]:
        window(x,-12.14,3.207,2.021,2.169,frame='深铝',detail=2)
    for sx in [-2.096,0,2.096]:
        door(sx,-12.14,1.207,1.548,3.101,n=2,frame='教五门框',gold=False)
        box(sx,-12.422,2.475,1.561,.03,.247,'教五门框')
    base(0,-12.218,4.425,3.974,.226,.693,'校牌砂岩')
    text('地球物理与信息技术学院',0,-12.349,4.827,3.389,.266,'玄',depth=.023,spacing=1.17,style='书',bevel=.0015)
    text('出口',-2.096,-12.433,3.828,.296,.107,'灰白',depth=.009)
    box(-2.096,-12.37,3.829,.445,.122,.282,'地大蓝')
    for s in (-1,1):
        box(s*3.89,-12.20,3.53,1.061,.238,4.783,'干挂')
        box(s*3.143,-12.145,2.72,.084,.056,.174,'深铝')
        box(s*3.143,-12.179,2.766,.052,.017,.041,'白字')
        box(s*3.822,-12.352,3.44,.673,.077,.61,'金字' if s>0 else '拉丝钢')
        if s>0:
            box(3.822,-12.359,2.581,.612,.08,.872,'灰白')
            for j in range(6):box(3.822,-12.401,2.903-j*.13,.527,.011,.023,'深铝')
        for j in (-1,1):
            box(s*7.513,-14.679+j*.281,3.142,.018,.54,.813,'铝窗')
            box(s*7.496,-14.679+j*.281,3.142,.023,.49,.77,'灰蓝')
            for z in [2.85,2.93,3.31]:box(s*7.487,-14.679+j*.281,z,.01,.403,.023,'石板')
        box(s*8.042,-14.637,3.51,1.075,.65,4.767,'干挂')
    # Hipped, coved fascia. The top is flat dark roofing felt behind the lip.
    for z,w,d,h,m in [(5.971,19.3,5.92,.17,'教五门顶'),(6.127,19.71,6.31,.31,'铝边'),
                        (6.382,19.94,6.48,.277,'铝边'),(6.508,19.96,6.493,.069,'铝窗'),
                        (6.496,19.37,5.88,.184,'沥青瓦')]:
        box(0,-14.26,z,w,d,h,m)
    def profile(u,x,e=0):
        # The flared edge returns around both ends.
        return (x*(9.997-.336*cos(u)+e*1.35),-17.506+.542*cos(u)-e,7.09-.557*sin(u)+e)
    for j in range(12):
        u=j*pi/24;v=(j+1)*pi/24
        quad(profile(v,-1),profile(v,1),profile(u,1),profile(u,-1),'铝边')
        for x in [-1,1]:
            a,b=profile(u,x),profile(v,x)
            panel=[a,b,(b[0],-11.423,b[2]),(a[0],-11.423,a[2])]
            face(panel if x>0 else panel[::-1],'铝边')
    box(0,-16.898,7.082,19.377,.192,.074,'铝窗')
    box(0,-16.818,6.808,19.318,.08,.539,'深石')
    for x in [-1,1]:
        box(x*9.647,-14.147,7.082,.088,5.618,.074,'铝窗')
        box(x*9.603,-14.14,6.812,.073,5.44,.535,'深石')
    for j in range(1,12):
        x=j/5.5-1
        box(x*9.967,-17.447,6.32,.014,.115,.462,'铝窗')
        path([profile(i*pi/16,x,.002)for i in range(9)],.011,'铝窗',5)
    for x in [-6.41,-3,0,3,6.41]:
        for y in [-13.18,-15.342]:
            slab(x,y,5.911,.534,.513,.054,'白铝')
            slab(x,y,5.866,.468,.448,.022,'冷灯')
    # Pair of condenser units visible just above the canopy on the east side.
    for dx in [-4.41,4.45]:
        put(units['deck'],(dx,-13.19,6.92))
    steps(0,-16.68,.077,18.912,8,.39,.141,stone='水泥',hand=False,marks=True)
    for s in [-1,1]:
        x=s*9.51
        mesh([(x+dx,y,z) for dx in [.219,-.219]for y,z in [(-16.675,.043),(-19.816,.043),
             (-19.816,.445),(-16.675,1.527)]],boxfaces,'花岗灰')
        bar((x,-16.681,1.531),(x,-19.823,.447),.471,.061,'石灰')
    flush('教五楼 · 大门、雨篷与台阶',bevel=.012)
def letters():
    # The roof truss is a separate switchable set (visible on historical publicity photos).
    for x in [-16.6,-13.4,-10.6,-7.4,-4.6,-1.4,1.4,4.6,7.4,10.6,13.4,16.6]:
        box(x,-10.06,23.599,.067,.092,6.62,'深铝')
        rod((x,-10.08,25.103),(x,-7.138,20.41),.044,'烟',6)
        base(x,-7.152,20.359,.46,.47,.212,'中灰')
        base(x,-10.09,20.359,.46,.47,.221,'中灰')
    for z in [21.71,22.585]:box(0,-10.03,z,35.021,.053,.066,'烟')
    for j,t in enumerate('中国地质大学'):
        x=(j-2.5)*5.985
        for z in (24.02,26.38):box(x,-10.132,z,3.576,.084,.057,'烟')
        text(t,x,-10.254,25.338,4.14,4.10,'校名红',depth=.103,style='书',bevel=.0045)
    text('CHINA UNIVERSITY OF GEOSCIENCES',0,-10.212,22.174,35.5,.96,'校名红',depth=.069,spacing=1.048)
    for x in (-24.14,24.14):
        pole(x,-5.64,20.35,7.805,.055,'铅灰',9,.026)
        rod((x,-5.64,25.4),(x-1.15,-6.74,20.41),.017,'烟',5)
    flush('屋顶 · 校名钢架与避雷针')
def flank(k):
    # The north secondary entrance and rooftop cylinders are particularly
    # clear on page 2 of the 2024 geophysics prospectus. South side inferred.
    with place('北侧门' if k==1 else '南侧门',48.04*k,.2,k*pi/2):
        base(0,-.984,.076,10.741,1.575,1.115,'花岗红')
        for x in (-4.94,-1.72,1.72,4.94):
            base(x,-1.07,1.175,.745,1.36,3.866,'干挂')
            base(x,-1.07,1.132,.78,1.39,.27,'花岗红')
        for x in [-3.31,0,3.31]:door(x,-.226,1.181,2.36,3.564,n=2,frame='深铝')
        base(0,-1.12,4.98,10.74,1.965,.312,'灰白')
        slab(0,-1.09,5.365,10.95,2.198,.114,'铅灰')
        for j in [-3.89,1.83,4.188]:put(units['deck'],(j,-1.436,5.761 if j!=1.83 else 5.704))
        for x in [-4.158,4.158]:slab(x,-1.212,5.427,1.836,1.789,.072,'中灰')
        steps(0,-1.748,.105,10.64,7,.349,.156,0,'水泥',False)
        for i in (-1,1):
            slab(i*6.19,-2.098,.49,1.468,3.405,.402,'花岗红')
            slab(i*6.19,-2.098,.562,1.192,3.18,.118,'种植土')
        flush('门廊、平台和踏步',bevel=.012)
def tanks():
    for k in (-1,1):
        x=k*41.64;y=-4.86
        pole(x,y,20.34,.21,1.72,'中灰',28)
        pole(x,y,20.53,1.154,1.57,'教五水箱',32)
        pole(x,y,21.676,.092,1.589,'银灰',32)
        pole(x,y,21.76,.063,1.476,'烟',32)
        for i in range(22):
            j=tau*i/22
            pole(*circ(x,y,1.562,j),20.55,1.09,.024,'铝窗',6)
        for t in (20.61,21.118,21.64):toroid(x,y,t,1.574,.032,'铅灰',n=32)
        for r in (.29,.59,.89,1.18,1.41):arc(x,y,21.836,r,.025,'拉丝钢',n=28)
        for i in range(8):
            j=tau*i/8
            rod((x,y,21.84),(*circ(x,y,1.49,j),21.84),.019,'铅灰',6)
        base(k*40.9,5.26,20.35,2.154,3.017,1.5,'米粉刷')
        slab(k*40.9,5.26,21.952,2.31,3.21,.142,'檐口')
        path([(k*41.64,-3.41,20.91),(k*41.64,-2.64,20.92),(k*41.64,-2.384,20.64),
              (k*41.64,4.32,20.64)],.103,'银灰')
    for k in [-1,1]:
        for i in range(23):
            x=-33.42+i*3
            pole(x,k*9.33,20.36,.88,.021,'铅灰',6)
        rod((-33.42,k*9.33,21.237),(32.58,k*9.33,21.237),.022,'铅灰',6)
    # Single pole still visible on the east facade after the sign came down.
    base(0,-10.754,20.474,.38,.38,.488,'中灰')
    pole(0,-10.754,20.934,7.884,.056,'拉丝钢',9,.029)
    blob(0,-10.754,28.816,.073,.073,.074,'亮钢',8,4)
    flush('两翼 · 屋顶排风与护栏')
def build():
    seed('东门轴')
    collection('01 · 校门与冬旭广场/教五楼')
    with place('教五楼 · 主教学楼',286.42,-150,pi/2,way=229) as head:
        head.scale.z=1.015
        from materials import mat
        mat('教五窗间墙','b77650',.72,grain=(6,.241,.005))
        mat('教五水箱','557d7b',.644,.214,grain=(3,.961,.041))
        mat('教五门顶','ddd6bb',.205,.293,coat=.376)
        mat('教五门框','86847b',.43,.417)
        mat('校牌砂岩','caba95',.541,grain=(20,.178,.008))
        head['立面依据']='学校风光 39102、校园景观 43236、全景 P056/059/092、WMC01、R819_006、地信院 2024/26 简章同一航拍、北京数字文化馆 21383、北京号 R302_001、西墙 D16_007 与 R674_007'
        head['尺度说明']='按96米总长比例估计。屋顶题字单列，按较新全景默认隐藏。'
        base(0,1.19,0,68.4,18.94,20.29,'米粉刷')
        base(0,-9.57,0,54.68,3.24,20.38,'米粉刷')
        base(0,-11.21,5.074,54.68,.21,14.97,'干挂')
        for k in [-1,1]:base(41.1*k,.19,0,13.8,32,20.29,'米粉刷')
        flush('工字平面 · 五层楼体')
        # 15 axes plus inset end bays. The three central axes are continuous.
        cladding(0,-11.32,54.612,0,15,.78,True,2)
        flush('正中十五开间 · 赭色窗间墙与空调')
        for k in (-1,1):
            cladding(k*30.771,-8.282,6.845,0,2,.72,False,2)
            cladding(k*27.375,-9.754,3.024,k*pi/2,1,0)
            cladding(k*34.175,-12.04,7.536,-k*pi/2,2,.23)
            cladding(k*41.1,-15.83,13.816,0,4,.29,False,2)
            cladding(k*48.01,.19,31.991,k*pi/2,9,.52,side_doors=True)
            cladding(k*41.1,16.2,13.82,pi,4,.487,False,2,west=True)
            cladding(k*34.18,13.4,5.521,-k*pi/2,1,.56)
            flush('翼楼 · '+('北' if k>0 else '南'))
        cladding(0,10.679,68.41,pi,16,.59,False,2,west=True)
        flush('西立面 · 晶园一侧')
        for k in [-1,1]:flank(k)
        roof(0,.21,20.37,68.45,20.54,0)
        slab(0,-10.171,20.374,54.64,1.973,.12,'屋面')
        for k in [-1,1]:
            roof(k*41.1,.19,20.35,13.85,31.95,0)
        # Dark granular waterproofing visible after the roof sign was removed.
        for x,y,w,d in [(0,-.472,68.416,21.025),(41.071,.243,13.781,31.924),(-41.071,.243,13.774,31.917)]:
            slab(x,y,20.503,w,d,.114,'沥青瓦')
            for j in range(int(w/2.561)):
                for k in range(int(d/2.196)):
                    if R.random()<.17:continue
                    pole(x-w*.5+1.215+j*2.56,y-d*.5+1.122+k*2.19,20.503,.057,.066,'灰白',6)
        flush('教五屋面 · 深色防水层与紧固件')
        tanks()
        grand_entrance()
        col=collection('01 · 校门与冬旭广场/教五楼/历史外观 · 屋顶校名')
        col.hide_render=col.hide_viewport=not bool(os.getenv('HISTORIC_SIGN'))
        letters()
