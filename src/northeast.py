"""Campus northeast corner. Northern shops, south window bands and the service
court beside Teaching 1. Local elevations and footprint divisions are estimates.
"""
from civic import *
from homes import shed,air,entry
import park
import sport
import school as sch
import homes

def prepare():
    homes.prepare();sport.init();sch.init()
    mat('海业幕墙','254956',.142,.58,coat=.429)
    mat('海业扇','487e90',.116,.543,coat=.291)
    mat('海业深翠','183943',.147,.591,coat=.262)
    mat('海业暗蓝','1f3b48',.153,.579,coat=.187)
    mat('海业铝板','b8baca',.481,.334)
    mat('检修蓝','8db6d0',.752,grain=(4,.23,.006))
    mat('小院顶','648d91',.633,.239)
    mat('藤架','7a8276',.613,.442)

    mat('沿街白石','f5efe3',.453,.057,grain=(11,.117,.004))
    mat('沿街铜棕','854536',.268,.241,coat=.414)
    mat('沿街螺钿绿','18493d',.343,.278)
    mat('沿街青蓝','568abd',.421,.193,grain=(7,.164,.004))
    mat('沿街蓝缝','245578',.542,.219)
    mat('沿街橱窗','344554',.152,.482,coat=.429)
    grid('沿街米石','e7d3bc','d4c2af','ac9282',.49,.941,.007,.372,vertical=True)
    grid('沿街陶粒','9e805e','dac2a3','efe6dc',.045,.044,.003,.402,vertical=True)
    grid('沿街岩灰','4a5057','4e545a','252831',1.28,1.087,.012,.451,vertical=True)
    grid('沿街踏步','a99c89','c2b299','988878',.313,1.229,.005,.456,shift=.5)
    mat('北院红灰','bf6258',.738,grain=(3.541,.298,.012))
    mat('北院水蓝','559cce',.481,.216)
    mat('北院板','75838c',.619,.108,grain=(5,.228,.009))
    grid('北院地','b6b4a9','c6c3b8','88827d',.644,.642,.017,.648)

def frontage():
    """Chengfu Road. R936_001, February 2023, before works at level 2.
    The address and the centre of the storefront are approximate.
    The projections constrain only a short stretch around the pale entry.
    """
    p,B=frames(350.70,184.184,pi)
    # The window line above the shops projects beyond the glazed door.
    B(.692,1.102,6.964,45.518,1.731,3.564,'沿街青蓝')
    B(.692,1.138,5.156,45.555,1.773,.091,'沿街蓝缝')
    B(.692,1.056,8.914,45.533,1.822,.459,'沿街青蓝')
    B(.692,1.236,9.159,45.592,1.585,.087,'海业铝板')
    # Coarse wire guards on the three panes directly over the arcade.
    def meshguard(c,w,z,h):
        for sign in (-1,1):
            for i in range(-ceil((w+h)/.32),1+ceil((w+h)/.32)):
                j=i*.16
                l=max(-w/2,j-h/2)
                r=min(w/2,j+h/2)
                if r-l>.027:
                    bar((*p(c+l,2.121),z+sign*(l-j)),(*p(c+r,2.121),z+sign*(r-j)),.011,.012,'深铝')
    # t coordinates grow west, from the east end of the shop row.
    edges=[-22.004,-18.377,-14.815,-11.218,-7.619,-3.867,-.362,3.512,7.027,10.59,14.247,17.779,21.476,23.276]
    for i,(l,r) in enumerate(zip(edges,edges[1:])):
        w=r-l-.259;c=(l+r)/2
        B(c,1.981,7.642,w+.061,.091,1.793,'沿街蓝缝')
        B(c,2.032,7.642,w,.063,1.752,'沿街橱窗')
        for frac in (0,.234,.734,1):
            B(c+w*(frac-.5),2.083,7.645,.053,.053,1.766,'铝窗')
        B(c,2.076,7.957,w,.083,.045,'铝窗')
        B(c-.052,2.071,7.374,.061,.071,1.142,'银灰')
        B(c,2.083,7.905,w*.48,.071,.053,'银灰')
        if i in (3,4,5,6,8,10):
            for sign in [-1,1]:
                B(c+sign*w*.371,2.079,7.387,.212*w,.024,1.101,'灰白')
                B(c+sign*w*.371,2.075,8.213,.212*w,.024,.454,'灰白')
        if i in (3,4,5,6):
            meshguard(c,w*.471 if i!=6 else w*.954,7.642,1.721)
        B(l,1.987,5.988,.013,.055,1.476,'沿街蓝缝')
        B(l,1.986,8.876,.016,.044,.452,'沿街蓝缝')
    for t in (-7.767,.286,3.606,11.746):
        pole(*p(t,2.124),5.056,4.117,.052,'沿街蓝缝')
        for z in (5.27,6.996,8.465):pole(*p(t,2.124),z,.084,.061,'铅灰')
    flush('成府路 · 二层蓝色窗裙和窗网')
    # Storefronts either side of the photographed bay. Last visible shop
    # edges repeat in quieter tones farther along the unphotographed stretch.
    for i,(l,r,d,m) in enumerate([
        (-22.04,-16.491,2.19,'沿街岩灰'),(-16.491,-10.47,2.439,'米粉刷'),
        (-10.47,-4.61,4.205,'沿街岩灰'),(4.61,10.441,4.127,'沿街米石'),
        (10.441,15.936,2.174,'沿街岩灰'),(15.936,23.369,2.135,'米粉刷')]):
        w=r-l;c=(r+l)/2
        B(c,.5*(d+.221),2.153,w-.008,d-.221,4.171,m)
        B(c,d+.021,.524,w,.073,.868,'办公基墙' if i!=3 else '沿街踏步')
        B(c,d+.021,3.949,w-.043,.072,.097,'拉丝钢')
        B(c,d+.033,3.399,w-.433,.081,.828,m if i in (2,3) else '深铝')
        B(c,d+.047,1.782,w-.866,.113,2.146,'沿街橱窗')
        for k in range(5):
            B(c+(w-.866)*(.25*k-.5),d+.122,1.766,.043,.068,2.182,'铝窗' if i!=3 else '门铜')
        B(c,d+.109,2.808,w-.713,.117,.093,'银灰')
        pos=c+(.164*w if i==2 else -.114*w)
        door(*p(pos,d-.012),.145,1.731,2.563,pi,2,'深铝' if i!=3 else '门铜')
        if i in (2,3):
            B(c,d/2+.762,4.671,w-.039,d-1.611,.88,'沿街蓝缝')
            B(c,d-.041,4.711,w-.053,.192,.761,'深铝' if i==2 else '沿街青蓝')
        if i==2:
            text('网咖',*p(r-.981,d+.175),3.519,1.421,.673,'白字',pi,.035)
            text('盒子空间',*p(r-1.498,d+.127),4.689,2.43,.438,'白字',pi,.018)
            for k in range(13):
                B(r-.62-.069*k,d+.152,1.306,.014,.039,.409,'灰白')
        if i==3:
            # R402 identifies the optician. R936_001 shows the initial
            # characters, chart and bronze frame, leaving the end cropped.
            text('学友眼镜',*p(l+1.887,d+.123),3.484,3.185,.613,'沿街铜棕',pi,.038)
            B(l+.436,d+.215,2.054,.716,.129,1.16,'沿街米石')
            B(l+.436,d+.294,2.054,.635,.046,1.051,'沿街白石')
            for k in range(5):
                size=.147/(1+k*.437)
                for i0 in range(1+k):
                    x=l+.436+(i0-k/2)*.085
                    z=2.396-k*.183
                    B(x,d+.328,z,.21*size,.021,size,'深铝')
                    for sign in (-1,0,1):B(x+.291*size,d+.329,z+sign*.398*size,.671*size,.019,.16*size,'深铝')
    flush('成府路 · 两邻铺面，外侧延长段推定')
    # Storefront central entrance. z=.126 is the walking surface.
    z0=.126;n=8;dy=.25;dz=.106;Z=z0+dz*n;start=2.393
    B(0,1.339,.519,9.236,2.131,.903,'沿街陶粒')
    B(0,1.325,Z-.052,9.233,2.145,.104,'沿街踏步')
    for j in range(n):
        w=5.55+min(j,6)*.077
        z=Z-j*dz
        d=start+(j+.5)*dy
        B(0,d,(z+z0-.039)/2,w,dy+.003,z-z0+.039,'沿街踏步')
        B(0,d+.116,z-.027,w+.034,.041,.041,'水泥沿')
        B(0,d+.066,z+.002,w-.138,.022,.007,'铅灰')
        # Stepped mosaic cheeks run up both sides.
        h=Z+.066-.285*(j//3)
        for sign in (-1,1):
            t=sign*(w+9.242)/4
            B(t,d,(h+z0-.043)/2,(9.246-w)/2,dy+.002,h-z0+.043,'沿街陶粒')
            B(t,d,h,(9.237-w)/2,dy,.051,'沿街踏步')
    for s in (-1,1):
        B(4.006*s,2.482,.559,1.217,3.817,.913,'沿街陶粒')
        B(4.006*s,2.482,1.106,1.216,3.817,.217,'沿街陶粒')
        B(4.006*s,2.482,1.218,1.267,3.858,.064,'沿街铜棕')
        for k in range(7):
            t=s*(3.491+k*.175)
            B(t,4.414,1.097,.143,.054,.158,'门铜')
            rod((*p(t,4.432),1.097),(*p(t,4.467),1.097),.059,'沿街白石',8,r2=.023)
    flush('成府路20-2号 · 八级石阶、陶粒侧墙')
    # Recessed doors, two lancet arches and round central transom.
    B(0,.479,2.475,9.416,.237,3.035,'沿街米石')
    for t in (-2.614,0,2.57):
        c=t==0
        w=1.973 if c else 1.741
        z=3.211 if c else 2.912
        rise=.532 if c else .685
        B(t,.644,(z+Z)/2,w,.144,z-Z,'沿街橱窗' if c else '沿街螺钿绿')
        for i in range(3):
            for s in (-1,1):
                B(t+s*(w/2+.031+.077*i),.765-.037*i,(z+Z)/2,.089,.146,z-Z,'沿街铜棕')
        def arch(q,side=0):
            return (t+(w/2+side)*sin(q),z+(rise+side)*cos(q)*(1 if c else 1-.627*abs(sin(q))))
        pts=[arch((k/24-.5)*pi)for k in range(25)]
        face([(*p(x,.702),zz)for x,zz in reversed(pts)],'灰白' if c else '沿街橱窗')
        for j in range(3):
            for k in range(24):
                q=(k/24-.5)*pi
                tr=[arch(q+t0,.006+.079*j+h)for t0,h in ((0,0),(0,.079),(pi/24,.079),(pi/24,0))]
                pts=[(*p(x,d-.037*j),zz)for d in (.629,.847)for x,zz in tr]
                mesh(pts,[tuple(range(4)),(7,6,5,4),(0,1,5,4),(2,3,7,6)],'沿街铜棕')
                A,C0=[arch(t0,.072+.079*j)for t0 in (q,q+pi/24)]
                rod((*p(A[0],.846-.037*j),A[1]),(*p(C0[0],.846-.037*j),C0[1]),.011,'门铜',5,caps=False)
        if c:
            door(*p(0,.631),Z,1.731,2.123,pi,2,'黑钢')
            B(0,.821,3.196,1.946,.102,.11,'深铝')
            text('清    真',*p(0,.754),3.444,.682,.124,'沿街螺钿绿',pi,.011)
            for s in (-1,1):
                B(s*.094,1.003,1.862,.044,.054,.695,'沿街铜棕')
                B(s*.524,.852,2.203,.658,.033,.085,'地大蓝')
                B(s*.524,.866,2.414,.463,.013,.26,'白铝')
        elif t<0:
            B(t,.737,2.659,w-.118,.046,.498,'沿街橱窗')
            B(t,.772,1.436,w-.076,.066,.944,'沿街米石')
            for q in (-.396,.396):
                B(t+q,.775,2.108,.693,.047,.403,'沿街白石')
                B(t+q,.803,2.147,.552,.019,.054,'银灰')
        else:
            B(t,.753,1.994,w-.103,.075,1.821,'沿街橱窗')
            B(t,.812,1.171,w-.105,.061,.395,'门铜')
            B(t,.834,2.108,.061,.065,1.45,'亮钢')
            B(t-.47,.807,2.046,.599,.042,1.219,'灰白')
            for k in range(3):
                B(t-.47,.841,1.719+.31*k,.503,.03,.09,'沿街蓝缝' if k!=1 else '沿街铜棕')
    for s in (-1,1):
        B(s*1.542,.678,3.653,.537,.121,.285,'门铜' if s<0 else '银灰')
        B(s*1.452,.655,2.741,.208,.09,.324,'门铜')
        B(s*3.668,.776,3.283,.392,.244,.233,'沿街铜棕')
    text('20-2',*p(-3.668,.912),3.27,.268,.102,'白字',pi,.008)
    flush('成府路20-2号 · 三拱与金属对开门')
    # Dark side screens and their pale translucent backing.
    for s in (-1,1):
        B(4.114*s,2.458,2.199,1.027,.076,1.918,'沿街白石')
        B(4.125*s,1.608,2.201,.057,1.767,1.904,'灰白')
        for ext,n in [(False,7),(True,4)]:
            def G(i,j):
                t,d=(4.073,.733+.264*i) if not ext else (3.662+.245*i,2.55)
                return (*p(s*t,d),1.263+.207*j)
            for j in range(11):
                for k in range(2*n):
                    if (j+k)%2==0:
                        path([G(.5*k,j*.794),G(.5*k+.245,(j+.49)*.794),G(.5*k+.5,j*.794)],.021,'黑钢',5)
                        if j>0:
                            path([G(.5*k,j*.794),G(.5*k+.245,(j-.49)*.794),G(.5*k+.5,j*.794)],.021,'黑钢',5)
                        if k>0:
                            bar(G(.5*k-.5,j*.794),G(.5*k,j*.794),.031,.043,'黑钢')
            for k in [0,n]:bar(G(k,0),G(k,9),.053,.054,'黑钢')
            for j in (0,9):bar(G(0,j),G(n,j),.041,.045,'黑钢')
        xy=p(s*3.923,2.606)
        pole(*xy,1.239,5.267,.279,'沿街白石',8,.221,False)
        for z,r in ((1.259,.338),(4.108,.316),(6.464,.27)):
            for j in range(3):
                pole(*xy,z+.047*j,.044,r+.026*(j%2),'沿街白石',12)
        head=[(6.575,.212),(6.76,.253),(6.987,.375),(7.122,.452),(7.182,.433),(7.32,.274),(7.39,.151),(7.47,.077)]
        lathe(*xy,head,'沿街白石',20)
        for j in range(12):
            a=tau*j/12
            path([(xy[0]+r*cos(a),xy[1]+r*sin(a),z)for z,r in head[1:-1]],.018,'沿街白石',5)
        for z,r in [(7.533,.076),(7.667,.062),(7.786,.045)]:
            blob(*xy,z,r,r,r*1.26,'沿街白石',9)
        pole(*xy,7.401,.568,.027,'沿街白石',8,.007)
    flush('成府路20-2号 · 八棱双柱与侧屏')
    # Green fascia with a shallow arch in the underside. Lettering is
    # regular type. No photographic textures or logo artwork were used.
    B(0,1.647,4.768,7.938,2.124,1.412,'沿街螺钿绿')
    B(0,1.665,4.058,7.977,2.187,.071,'沿街白石')
    for i in range(13):
        B((i-6)*.554,1.612,4.012,.032,1.972,.048,'白钢网')
    for i in range(4):
        B(0,.834+.525*i,4.012,7.239,.032,.051,'白钢网')
    for s in [-1,1]:
        B(s*2.271,1.554,3.991,.428,.322,.058,'冷灯')
    B(0,2.691,5.503,7.834,.152,.088,'沿街白石')
    for j in range(3):
        path([(*p(t,2.726),4.042+.051*j+max(0,1-(t/1.532)**2)*.141) for t in np.linspace(-3.862,3.862,43)],.032,'沿街白石',6)
    for s,t,z,w,h,m in [('西部',-2.127,4.903,1.826,.722,'白字'),('马华',-.357,4.926,1.661,.746,'鎏金'),
                       ('牛肉面',2.055,4.627,2.303,.719,'白字'),('清   真',2.16,5.223,.617,.103,'白字'),
                       ('Western Mahua',-1.845,4.416,2.612,.148,'白字')]:
        text(s,*p(t,2.784),z,w,h,m,pi,.043)
    B(2.148,2.724,5.214,.854,.094,.163,'沿街蓝缝')
    practical('成府路餐饮门廊',(*p(0,1.624),3.854),86)
    flush('成府路20-2号 · 沿街招牌与格栅底棚')
    # Open half-dome, alternating diagonal ribs; the return is flat against
    # the projected shopfront. Finials and crest cutouts are simplified.
    for s in (-1,1):
        for j in range(19):
            points=[]
            for k in range(19):
                q=k*pi/36
                a=(j+.5)*pi/19+s*.923*q
                if not 0<a<pi:
                    if points and 1<k<18:
                        points.append((*p(copysign(1.562*cos(q),cos(a)),2.147),5.476+1.215*sin(q)))
                    if points:break
                    continue
                points.append((*p(1.562*cos(a)*cos(q),2.147+.725*sin(a)*cos(q)),5.476+1.215*sin(q)))
            for A,C0 in zip(points,points[1:]):
                rod(A,C0,.026,'沿街白石',6,caps=False)
    for i in range(11):
        t=(i-5)*.687
        crest=[(-.332,0),(-.322,.087),(-.221,.195),(-.183,.303),(-.092,.385),(0,.529),(.092,.385),(.183,.303),(.221,.195),(.322,.087),(.332,0)]
        pts=[(*p(t+xx,d),5.484+z)for d in (2.732,2.848)for xx,z in crest]
        n=len(crest)
        mesh(pts,[tuple(range(n)),tuple(reversed(range(n,2*n)))]+bridge(n),'沿街白石')
    xy=p(0,2.194)
    pole(*xy,6.674,1.056,.041,'沿街白石',9,.007)
    for z,r in ((6.751,.149),(7.03,.122),(7.331,.081)):
        blob(*xy,z,r,r,r*1.418,'沿街白石',12,9)
    flush('成府路20-2号 · 透空穹顶与花叶檐口')

def offices():
    # The long south elevation is the one seen obliquely from R302_001.
    # Offices behind its bands are suggested in the glass, not modelled.
    hull=[(326.45,184.184),(326.45,167.284),(345.65,167.284),(345.65,151.873),
          (390.392,151.873),(390.392,167.176),(373.568,184.184),(326.45,184.184)]
    H=24.028
    with place('海业楼 · 继续教育学院办公区',way=444) as ob:
        ob['资料']='R302_001、R366、R235、R936_001、A01。按南侧航片和北侧街拍估算。入口、层高与东翼细节未经实测。'
        extrude(hull,-.32,H+.242,'灰挂板')
        extrude(hull,H-.159,.159,'屋面')
        extrude(hull,-.132,1.021,'褐花岗岩')
        for j,((x,y),(X,Y)) in enumerate(zip(hull,hull[1:])):
            a=atan2(Y-y,X-x);w=hypot(X-x,Y-y)
            strip(x,y,X,Y,H+.401,.414,.867,'海业铝板')
            strip(x,y,X,Y,H+.848,.483,.089,'铝边')
            p,B=frames((x+X)*.5,(y+Y)*.5,a)
            if j in [1,2,3,4,5,6,0]:
                south=j==3;corner=j==5
                B(0,.161,H*.5,w+.112,.469,H+.075,'海业铝板')
                for sign in [-1,1]:B((w/2-.487)*sign,.367,H*.5,1.045,.532,H+.916,'白涂层')
                width=w-2.01;N=round(width/1.536)
                # R302_001 resolves four bands and part of a fifth on
                # the right. Continue the spacing once behind the trees.
                # These are spandrels. The storey count remains unverified.
                cols=round(width/3.117)
                for i in range(6):
                    z=9.803+i*2.511
                    B(0,.401,z+.633,width,.171,1.305,'海业深翠')
                    for k in range(N):
                        t=(k+.5-N/2)*width/N
                        M=choice(['海业暗蓝','海业幕墙','海业深翠','海业暗蓝','海业深翠','海业深翠'])
                        if not south and R.random()<.067:M='幕墙低光'
                        B(t,.503,z+.631,width/N-.033,.056,1.258,M)
                        B(t-.5*width/N,.53,z+.629,.039,.051,1.32,'深铝')
                    B(0,.457,z-.067,width,.213,.134,'银灰')
                    B(0,.438,z+1.364,width,.194,.114,'深铝')
                    B(0,.402,z+1.919,width,.257,1.061,'海业铝板')
                    for k in range(1,N):B((k/N-.5)*width,.537,z+1.892,.011,.049,.944,'银灰')
                    for k in range(cols):
                        t=width*((k+.5)/cols-.5)
                        if south:
                            # Openings straddle the window sill. A gap on
                            # the third pitch repeats on the middle two rows.
                            if -6.915<t<6.24:continue
                            if t>0 and (k-(cols+4)//2) not in [
                                (0,1,3),(1,3),(0,1,2,3,4),(0,1,3),(0,1,3),(0,1,2,3)][i]:continue
                            if t<0 and (k+i)%7==4:continue
                        elif (k*7+3*i+j*4)%11 in (0,3,7):continue
                        B(t,.613,z+.072,1.196,.251,.736,'深铝')
                        B(t,.763,z+.072,1.074,.066,.598,'海业扇')
                        B(t,.699,z-.291,1.196,.247,.033,'铅灰')
                B(0,.409,9.243,width,.228,.978,'海业铝板')
                for k in range(1,N):B((k/N-.5)*width,.531,9.247,.012,.041,.906,'银灰')
                B(0,.459,H+.675,w-.081,.452,.428,'深铝')
                B(0,.476,H+.379,w-.096,.465,.136,'银灰')
                if j==6:
                    flush('成府路 · 海业楼上段窗带')
                    with place('海业楼 · 沿街店面（2023 年 2 月）') as shop:
                        shop['依据']='R936_001、R939、R372、R375、R402。近景三拱、双柱和穹顶。学友眼镜据论坛补全简称。两边延展铺面及完整二层窗带按局部推估。'
                        shop['时相']='R366、R235 记录改造，拍摄早于工程。商铺现名、间数及改造后外观待核。'
                        frontage()
                elif j!=0:
                    B(0,.592,8.678,width+.429,.63,.498,'海业铝板')
                    for k in range(N):
                        t=(k+.5-N/2)*width/N
                        if (south or corner) and abs(t)<3.521:continue
                        window(*p(t,.438),6.336,width/N-.105,3.082,a,'plain','白铝','翠玻',embed=.106)
                        window(*p(t,.438),2.786,width/N-.108,3.284,a,'plain','深铝','隔光玻璃',embed=.106)
                    B(0,.611,4.521,width,.476,.469,'深铝')
                    B(0,.799,4.611,width,.19,.113,'银灰')
                if j==0:
                    for i in range(2):
                        for k in [-1,0,1]:
                            window(*p(k*3.56,.409),2.525+4.116*i,2.176,2.243,a,embed=.106)
                if j in (3,5):
                    xx=-.45 if south else 0
                    if south or corner:
                        cw=12.638 if south else 11.544
                        if south:
                            B(xx,.892,H*.5,cw,.629,H+.376,'海业暗蓝')
                            for k in range(9):
                                t=xx+cw*((k+.5)/9-.5)
                                for i in range(13):
                                    z=1.017+(i+.5)*(H-.81)/13
                                    m='海业深翠' if (k*3+5*i)%7<5 else '海业暗蓝'
                                    B(t,1.212,z,cw/9-.037,.028,(H-.81)/13-.027,m)
                                B(t-cw/18,1.243,H*.5,.041,.052,H+.232,'深铝')
                            B(xx,.86,H+.359,cw+.684,1.966,.366,'深铝')
                            B(xx,1.808,H+.446,cw+.797,.157,.142,'银灰')
                        else:
                            curtain(*p(xx,.873),1.017,cw,H-.81,9,13,a,.018)
                            B(xx,.723,H+.338,cw+.213,1.053,.228,'深铝')
                        for s in [-1,1]:B(xx+s*(cw*.5+.034),.667,H*.5,.173,1.058,H+.714,'铝窗')
                    front=1.276 if south else 1.007
                    zw=platform(*p(xx,front),a,8.257,5,2.104)
                    door(*p(xx,front+.113),zw,6.228,3.184,a,8,'银灰')
                    visor(*p(xx,front+.047),4.583,8.851,3.201,a,6,True,True)
                    practical('海业楼门廊',(*p(xx,front+2.314),4.175),237)
                    if south:sch.plate('海业楼',*p(xx+3.881,front+.068),2.787,1.112,'铝边',a,'书')
                # Sun screens visible against the parapet.
                if south or corner:
                    for k in range(round(w/1.861)):
                        t=1.861*(k+.5)-w/2
                        if south and abs(t+.45)<6.731:continue
                        B(t,-.752,H+1.186,.324,2.195,.627,'海业铝板')
                        B(t,-1.674,H+.504,.391,.427,.937,'铝窗')
                        B(t,-.825,H+1.517,.379,2.239,.066,'银灰')
                    B(0,-1.861,H+1.123,w-.329,.229,.198,'深铝')
                flush('折角立面 %d · 横窗与饰条'%(j+1))
        # A low, recessed ribbon and two staggered roof caps project
        # over the dark centre. North depth remains estimated.
        base(367.564,157.284,H,13.763,9.113,2.298,'灰挂板')
        base(367.564,157.284,H+2.298,14.187,9.446,.183,'深铝')
        base(367.564,156.34,H+.633,13.879,8.321,1.202,'海业深翠')
        box(367.564,152.142,H+1.251,14.126,.173,.064,'深铝')
        for t in range(12):
            box(367.564+(t-5.5)*1.245,152.074,H+1.238,.048,.136,1.146,'铅灰')
        box(367.564,152.125,H+2.071,13.841,1.598,.512,'海业铝板')
        box(367.564,152.272,H+2.381,14.281,1.981,.157,'深铝')
        for x in [362,365,370,373]:grille(x,161.854,H+1.371,1.84,1.153,10,a=pi)
        for i in range(7):
            put(units['hvac2'],(335.71+5.358*i,174.786,H))
        for i in range(3):
            put(units['vent0'],(383.862,154.373+3.183*i,H))
        flush('海业楼 · 通风机房')
    with place('海业楼 · 内外入口铺装'):
        slab(369.135,145.182,.124,55.768,14.534,.162,'院铺')
        slab(394.65,158.32,.119,8.557,20.116,.182,'广场石')
        slab(352,186.49,.126,62,5.352,.231,'广场石')
        slab(385.62,176.42,.123,26.756,10.931,.194,'广场石',-.798)
        lots.parking(356.227,140.945,7,pi,z=.125)
        lots.parking(381.89,140.964,7,pi,z=.125)
        flush('南入口与成府路街角')

def low_room(X,Y,w,d,h,color,trim,entrances=(),lights=(),ribs=True):
    """Single-storey utility bays, origin on the south wall.
    Positive and negative face signs give south and north respectively.
    """
    base(X,Y+d/2,.06,w,d,h-.071,color)
    base(X,Y+d/2,.073,w+.056,d+.056,.277,'水泥')
    box(X,Y+d/2,h-.012,w+.352,d+.359,.104,'北院板')
    if ribs:
        for j in range(round(w/.307)):
            box(X+(.5+j-round(w/.307)/2)*.307,Y+d/2,h+.059,.056,d+.349,.058,'北院板')
    for s in (-1,1):
        box(X,Y+d/2+s*(d/2+.171),h,w+.399,.055,.132,trim)
        box(X+s*(w/2+.171),Y+d/2,h,.057,d+.377,.131,trim)
    for t,s in entrances:
        a=0 if s==1 else pi
        p,B=frames(X+t,Y+(d if s<0 else 0),a)
        B(0,.537,.179,1.738,1.196,.126,'水泥沿')
        B(0,.032,1.258,1.461,.148,2.261,'灰白')
        B(0,.116,1.217,1.251,.036,2.156,'玄')
        B(0,.155,1.217,1.214,.059,2.106,'北院板' if s==1 else '沿街蓝缝')
        B(-.493,.226,1.209,.048,.102,.262,'银灰')
        for z in (.312,1.039,2.186):B(0,.187,z,1.182,.039,.047,'铅灰')
        B(-1.043,.031,2.39,.277,.086,.396,'沿街铜棕')
        B(-1.043,.083,2.39,.212,.031,.351,'玄')
        for j in range(6):B(-1.043,.114,2.24+j*.059,.238,.059,.027,'沿街铜棕')
    for t,s in lights:
        a=0 if s==1 else pi
        p,B=frames(X+t,Y+(d if s<0 else 0),a)
        z=min(h-.682,1.91)
        window(*p(0,.011),z,1.082,.774,a,'plain','铅灰','沿街橱窗',embed=.073)
        for i in range(9):B(-.492+.123*i,.198,z,.021,.073,.754,'深铝')

def north_house():
    # R938 explicitly identifies the former North No. 5 as student
    # residence 10. This range north of Teaching 1 has no verified name.
    seed('教一北院')
    with place('教一楼北院 · 单层房与东折翼（分段推定）',way=1075) as root:
        root['依据']='A01、R208_010、R254_009、R452_013。地图上教一楼北院长条折角房，开放街图记为平房。R938、R363 支持北五楼在学十楼。'
        root['推定']='两次报道各见局部，用可见墙色、薄檐、门框和灰色附房构成院内分段。未确认各栋边界、屋脊、门窗和树的坐标。'
        slab(274.151,160.79,.12,76.839,21.579,.183,'北院地')
        slab(287.778,149.914,.123,68.815,4.025,.191,'北院地')
        slab(319.227,163.121,.12,13.313,23.416,.166,'北院地')
        slab(234.028,157.416,.121,3.556,5.152,.176,'北院地')
        slab(277.035,184.381,.114,90.955,8.148,.144,'通砖')
        slab(277.168,181.147,.119,90.858,1.457,.187,'花岗灰')
        flush('教一楼北院 · 路面和围栏下沿')
        # The northern run follows the outline on the campus guide.
        for x,w,y,z,m,c,doors,lights in [
          (248.561,19.215,169.903,3.431,'北院红灰','北院水蓝',[(-2.82,1)],[(1.33,1),(4.557,1),(-4.622,-1)]),
          (265.671,14.246,170.631,3.086,'米粉刷','北院板',[(-4.66,1)],[(.541,1),(4.521,1)]),
          (284.218,21.93,170.938,3.468,'北院红灰','北院水蓝',[(1.841,1),(8.923,1)],[(-5.782,1),(-1.454,1),(7.165,-1)]),
          (303.912,16.483,169.284,3.167,'北院红灰','北院板',[(-3.11,1)],[(-.192,1),(4.514,1)]),
          (317.534,9.913,155.643,3.727,'米粉刷','北院水蓝',[],[(-1.839,1),(2.406,1)])]:
            low_room(x,y,w,180.421-y,z,m,c,doors,lights)
        for y in (158.518,161.832,166.185):
            window(312.566,y,2.311,1.675,.886,-pi/2,'guard','北院板','沿街橱窗',embed=.091)
        door(312.569,163.983,.128,1.616,2.319,-pi/2,2,'铅灰')
        for x,y,h in [(245.92,169.841,3.404),(270.11,170.537,3.057),(277.43,170.835,3.449),(308.413,169.195,3.113)]:
            pole(x,y,.178,h-.204,.061,'北院板')
            for z in (.537,2.379):pole(x,y,z,.067,.073,'铅灰')
        flush('教一楼北院 · 低檐长屋和东转角')
        # Local cues from two different visits. Relative positions inferred.
        low_room(276.054,159.887,15.984,5.871,3.318,'北院红灰','北院水蓝',
                 [(6.219,1),(-1.812,1),(-6.141,1)])
        for x in (280.481,272.614):
            for i in (-1,1):
                bar((x+.889*i,159.811,1.813),(x+.889*i,159.232,2.368),.034,.033,'北院板')
                bar((x+.889*i,159.812,2.368),(x+.889*i,159.223,2.368),.044,.036,'灰白')
            slab(x,159.519,2.396,2.036,.612,.051,'水泥沿')
        slab(285.575,161.208,.129,2.923,5.031,.126,'种植土')
        for x in (265.941,285.989):
            slab(x,162.441,.171,1.526,1.657,.108,'水泥沿')
            slab(x,162.441,.184,1.396,1.512,.116,'种植土')
        low_room(266.741,149.116,5.463,4.811,3.991,'北院红灰','北院板',
                 [(-1.169,-1)],[(1.056,-1)])
        for y in (150.371,152.414):
            window(263.982,y,1.882,1.017,1.321,-pi/2,'guard','铅灰','烟灰玻璃',embed=.112)
        low_room(259.853,149.299,5.716,1.299,4.584,'北院板','北院板',ribs=False)
        # The blue-grey annex appears against the upper windows in R254_009.
        window(259.853,150.617,2.714,3.117,1.857,pi,'guard','北院板','沿街橱窗',detail=2,embed=.119)
        for x in (257.972,259.862,261.734):
            box(x,150.818,4.249,.14,.677,.174,'铅灰')
        slab(259.851,150.61,4.53,6.082,1.211,.198,'北院板')
        for x in (265.27,265.874):
            for i in range(5):
                box(x+(i-2)*.121,154.113,2.54,.029,.049,.847,'铅灰')
            box(x,154.097,2.54,.582,.028,.875,'沿街橱窗')
        for x in (264.629,267.353):
            box(x,153.981,2.447,.231,.046,.162,'地大蓝')
            box(x,153.997,2.446,.171,.041,.036,'白铝')
        pole(264.739,154.011,.232,2.953,.057,'北院板')
        bar((264.739,154.011,3.191),(264.739,153.769,3.322),.114,.122,'北院板')
        low_room(277.928,149.193,15.333,3.676,2.745,'灰白','藤架',[],[],False)
        for x in (272.482,282.115):
            put(units['pipe'],(x,153.322,1.302),pi)
            base(x,153.284,.124,.948,.667,.835,'水泥')
        lots.cycles(263.168,151.685,3,pi/2,z=.122,density=.991)
        lots.cycles(248.346,168.398,9,pi,z=.121)
        flush('教一楼北院 · 局部蓝边红墙、灰檐与白门框')
        for x in (243.226,251.457,259.357,271.221,279.254,294.568,301.342,307.571):
            y=165.041 if x<270 or x>290 else 167.862
            slab(x,y,.143,1.708,1.683,.091,'水泥沿')
            slab(x,y,.15,1.54,1.516,.088,'种植土')
        flush('教一楼北院 · 树池')
    collection('06 · 植物/教一北院与成府路')
    for x,y,h in [(243.226,165.041,10.54),(251.457,165.041,12.57),(259.357,165.041,13.25),
                  (265.941,162.441,14.856),(271.221,167.862,15.737),(279.254,167.862,16.983),(285.989,162.441,13.05),
                  (294.568,165.041,11.686),(301.342,165.041,12.853),(307.571,165.041,14.128)]:
        tree('毛白杨' if h>12.871 else '国槐',x,y,h,.748,.132,lod=1)
    # Street planting is outside the railings. Spacing approximate.
    for i in range(10):
        tree(choice(['国槐','悬铃木']),241.116+8.523*i,185.283,u(10.46,13.076),.864,.117,lod=1)

def shedhouse(j,two=False):
    x,y,w,d=extent(ways[j][2])
    with place('内院 · 房屋 %s'%j,x,y,way=j):
        H=6.943 if two else 3.629
        base(0,0,-.15,w,d,H+.134,'检修蓝' if two else '米粉刷')
        base(0,0,-.137,w+.112,d+.112,.72,'水泥')
        roof(0,0,H,w,d,0)
        for k in [-1,1]:
            for X,Y,a,L in [(0,k*d*.5,pi if k>0 else 0,w),(k*w*.5,0,k*pi*.5,d)]:
                p,B=frames(X,Y,a)
                B(0,0,H+.136,L+.248,.251,.378,'水泥沿')
                B(0,.013,H+.339,L+.327,.32,.114,'银灰')
                N=max(2,int(L/3.257))
                for i in range(N):
                    t=(i+.5-N/2)*L/N
                    for f in range(1+int(two)):
                        if k==(1 if j==1071 else -1) and i%4==1 and not f and L>7 and (j!=1071 or L==w):
                            B(t,.066,1.392,1.616,.161,2.554,'藤架')
                            B(t,.153,1.917,1.4,.04,.744,'玻2')
                            B(t,.177,1.361,.071,.044,2.42,'铅灰')
                            B(t,.385,2.681,2.28,.912,.104,'银灰')
                            B(t,.393,.123,2.161,1.131,.244,'石板')
                            continue
                        window(*p(t,0),1.948+3.354*f,1.707,1.636,a,'normal' if two else 'guard','白铝',detail=1,embed=.106)
                        if R.random()<.531 and L>=8:air(p,t-.411,0,1.059+3.354*f,a)
        if j==1071:
            for t in [-7.235,2.32,9.837]:put(units['hvac1'],(t,1.205,H))
        if j in (1068,1074):
            for t in range(4):box(t*.93,0,H+.138,.491,d-.459,.337,'水泥')
def glasshouse(j):
    x,y,w,d=extent(ways[j][2])
    with place('内院 · 采光棚（推定）',x,y,way=j):
        if d>w:w,d=d,w;C.parent.rotation_euler.z=pi/2
        base(0,0,0,w,d,.785,'北墙砖')
        H=3.012
        n=round(w/1.396)
        for i in range(n+1):
            t=(i/n-.5)*w
            for s in [-1,1]:
                B=(t,s*d/2,H);T=(t,0,H+1.108)
                bar((t,s*d/2,.641),B,.084,.073,'藤架')
                bar(B,T,.097,.082,'白铝')
                if i<n:
                    X=t+w/n
                    quad((t,s*d/2,.752),(X,s*d/2,.752),(X,s*d/2,H),B,'树脂篮板')
                    quad(B,(X,s*d/2,H),(X,0,H+1.108),T,'小院顶' if j==1073 else '树脂篮板')
        for k in [-1,1]:
            xx=k*w/2
            face([(xx,-d/2,.721),(xx,d/2,.721),(xx,d/2,H),(xx,0,H+1.108),(xx,-d/2,H)],'树脂篮板')
            for z in [.79,2.017,H]:box(0,k*d/2,z,w,.097,.074,'白铝')
            box(0,k*d/4,H+.548,w,.091,.089,'铝边')
            box(k*w/2,0,1.414,.126,1.687,2.622,'藤架')
        box(0,0,H+1.112,w,.191,.101,'银灰')
        for k in [-1,1]:
            box(.016,k*d*.267,.953,w-.433,1.882,.352,'柚木')
            for i in range(n):
                blob((i+.5-n/2)*w/n,k*d*.267,1.442,.739,.934,.643,'嫩梢',7,4,.29)

def blue_range():
    # The blue top storey and the dark edges of its openings are visible
    # in R302_001. One oblique shot cannot fix both depth and elevation.
    with place('海业楼以南 · 蓝墙与屋面（位置推定）',381.716,126.278) as ob:
        ob['依据']='R302_001 东侧蓝墙、窗列、空调和浅色屋顶。投影与南边一排开放街图平房错开。'
        ob['推定']='前后位置与高度互相制约。用一组能复现相对投影的估计值。遮挡处墙身、北面、层数和屋顶设备只示意。'
        w,d,h=30.192,10.018,11.841
        base(0,0,.011,w,d,h-.011,'检修蓝')
        base(0,0,.06,w+.146,d+.14,.579,'水泥沿')
        slab(0,0,h+.017,w+.026,d+.038,.115,'屋面')
        for X,Y,a,width,n in [(0,-d/2,0,w,8),(0,d/2,pi,w,8),
                               (-w/2,0,-pi/2,d,3),(w/2,0,pi/2,d,3)]:
            pt,B=frames(X,Y,a)
            B(0,.017,h+.167,width+.039,.156,.405,'检修蓝')
            B(0,.024,h+.427,width+.121,.178,.111,'北院板')
            for k in range(n):
                t=(k+.5-n*.5)*width/n
                for i in range(3):
                    z=2.344+i*4.017
                    if k==1 and i==0 and n>3:
                        door(*pt(t,.036),.128,1.831,2.452,a,2,'灰白')
                        B(t,.557,2.913,2.646,1.393,.168,'北院板')
                        B(t,.517,.141,2.472,1.311,.17,'石板')
                        continue
                    window(*pt(t,.006),z,1.568,1.679,a,'plain','灰白','沿街橱窗',embed=.081)
                    B(t,.128,z,.069,.079,1.624,'灰白')
                    B(t,.111,z+.415,1.454,.062,.044,'灰白')
                    if (i==2 and a==0 and k in (1,3,5,6,7)) or ((i+2*k)%5==0 and not (a==0 and i==2)):
                        air(pt,t-.516,.012,z-1.271,a)
            for t in (-.277*width,.215*width):
                pole(*pt(t,.127),.375,h-.081,.069,'北院板')
                for z in (1.64,4.582,8.252):pole(*pt(t,.127),z,.095,.077,'银灰')
        flush('蓝墙 · 白色分格窗、落水管、外机')
        # Low rooftop monitors, white end returns and shallow green glazing.
        base(9.778,.517,h,3.382,5.475,2.22,'灰白')
        box(9.762,-2.245,h+1.096,1.134,.086,1.713,'铅灰')
        slab(9.772,.476,h+2.371,3.814,5.831,.193,'北院板')
        for j in range(3):
            x=12.97;y=.371+1.143*j
            slab(x,y,h+.759,3.228,1.162,.496,'米粉刷')
            slab(x,y,h+.806,3.216,.996,.068,'海业扇')
            for sign in (-1,1):box(x+sign*1.589,y,h+.855,.062,1.181,.162,'灰白')
        for x in (-11.676,-8.391,-3.412,3.067):
            put(units['vent0'],(x,1.543,h+.021))
        for x in (-10.241,-1.433):
            put(units['hvac1'],(x,-2.612,h+.018))
        for x,y,c in ((-2.717,-1.746,1),(5.619,.846,-1)):
            pole(x,y,h,.548,.12,'铅灰')
            rod((x,y,h+.541),(x+c*2.157,y,h+.541),.12,'铅灰')
            pole(x+c*2.157,y,h,.548,.12,'铅灰')
        flush('蓝墙 · 屋顶低房与采光板')

def yard():
    collection('08 · 会务与后勤/淼园以东 · 内院（推定）')
    for j in (1068,1069,1070,1071,1074):shedhouse(j,j==1069)
    for j in (1072,1073):glasshouse(j)
    blue_range()
    slab(369.439,96.568,.106,55.783,41.625,.194,'水泥')
    slab(370.683,118.974,.117,55.851,5.027,.149,'通砖')
    slab(369.461,114.826,.103,56.644,6.418,.146,'北院地')
    slab(343.861,130.693,.123,14.287,33.16,.161,'院铺')
    shed(377.316,113.81,17.782,pi,z=.105,m='小院顶')
    lots.cycles(356.718,89.018,12,z=.111)
    for t in [-1,1]:
        for i in range(3):
            y=79.589+i*3.558
            base(374.294+t*7.281,y,.115,10.414,2.764,.206,'北墙砖')
            base(374.293+t*7.281,y,.318,10.058,2.478,.066,'种植土')
    flush('苗圃 · 花台和车棚')
    for x in [367.066,381.563]:
        for i in range(3):
            y=79.589+i*3.558
            border(x-4.832,y,x+4.832,y,1.856,.383,['粉','白','粉'][i],1.037)
    collection('06 · 植物/淼园东侧与海业楼前')
    for i in range(6):
        x=352.385+7.977*i
        for y in [134.856,71.593]:
            tree(choice(['白蜡','银杏','雪松']),x,y,u(7.329,13.571),lod=1)
        shrub(x+u(-1.115,1.643),134.873,u(.664,1.164),color=choice(['green','gold']))
    for i in range(7):
        tree('国槐',341.042,121.571-i*8.948,u(9.644,13.571),.869,lod=1)
    for x,y in [(346.57,134.0),(351.33,146.968),(357.99,147.056),(362.279,147.087),
                (369.673,132.84),(361.6,122.731),(351.83,122.482),(343.608,115.384)]:
        if y>140:
            slab(x,y,.158,1.54,1.562,.137,'种植土')
            flush('门前树池')
        tree('国槐',x,y,u(11.741,15.55),.86,.139)
    for x,X in ((361.62,367.72),(371.464,381.368),(384.89,387.141)):
        hedge(x,111.529,X,111.529,.602,.477,.104)
    for x,X in ((357.263,368.692),(370.627,394.352)):
        hedge(x,132.736,X,132.736,.886,.671,.067)
    hedge(357.263,69.07,394.352,69.07,.886,.671,.067)
    # Overlapping crowns obscure the lower blue facade in R302_001.
    for x,y,h,w in [(364.161,115.263,19.832,1.17),(366.987,113.848,14.275,.963),
                     (382.464,91.464,16.541,.924),(397.763,114.287,12.32,.878)]:
        slab(x,y,.138,1.023,1.023,.151,'种植土')
        flush('内院 · 树穴')
        tree('国槐',x,y,h,w,.129,lod=1)
def build():
    seed('海业楼');prepare()
    collection('02 · 教学与科研/海业楼')
    offices()
    collection('08 · 会务与后勤/教一楼北院')
    north_house()
    seed('淼园树苗')
    yard();compound()

def compound():
    # P099 looks across the junction to a pale grey wall with a circular
    # recess. Low white roof bands are also visible beyond the trees in R302.
    collection('08 · 会务与后勤/教二东侧 · 灰墙巷')
    with place('教二楼东侧 · 灰瓦墙后低层院落') as lot:
        lot['依据']='P099f、099l；R302_001 仅露树梢后短段浅屋顶。院墙转角、未知部分的进深和用途待核。'
        seed('灰墙')
        slab(369.679,47.656,.094,51.763,46.162,.136,'水泥')
        X=344.091;Y=29.474
        # Round-headed panel on the street side, with shallow tile copings.
        for x,y,u1,v in [(X,24.795,X,65.659),(X,24.795,394.512,24.795),
                          (394.512,24.795,394.512,69.714),(X,70.655,394.512,70.655)]:
            d=hypot(u1-x,v-y)
            a=atan2(v-y,u1-x)
            strip(x,y,u1,v,1.663,.358,3.304,'灰面')
            for z,w,h,m in [(3.315,.449,.163,'铅灰'),(3.429,.513,.079,'石板'),(3.493,.361,.098,'深铝')]:
                strip(x,y,u1,v,z,w,h,m)
            for k in range(int(d/.244)):
                t=k*.244+.134
                p,q=off(x,y,a,t,0)
                rod((*off(p,q,a,0,-.302),3.53),(*off(p,q,a,0,.302),3.53),.067,'深铝',7)
        X-=.191
        box(X,Y,1.232,.037,2.256,2.407,'铅灰')
        for i in range(2):
            box(X-.036,Y-.533+i*1.07,1.196,.05,1.037,2.312,'灰面')
            box(X-.068,Y-.08+i*.16,1.174,.037,.103,.122,'旧铁')
        points=[(Y+1.192*cos(t),1.685+1.192*sin(t)) for t in np.linspace(0,pi,31)]
        for p,q in zip(points,points[1:]):
            rod((X-.073,*p),(X-.073,*q),.094,'铅灰',8)
        face([(X-.017,*q)for q in points[::-1]],'铅灰')
        for s in [-1,1]:pole(X-.073,Y+1.192*s,.07,1.62,.094,'铅灰')
        flush('街巷 · 灰瓦与圆拱门')
        base(350.074,43.61,.089,7.84,26.703,8.573,'米粉刷')
        for z in (3.074,5.873,8.66):
            box(350.074,43.61,z,7.994,26.832,.183,'检修蓝')
        for j in [-1,1]:
            x=350.074+j*3.949
            for i in range(9):
                box(x,30.251+i*3.341,4.356,.172,.097,8.627,'检修蓝')
                if i>=8:continue
                y=31.897+i*3.336
                for k in range(3):
                    z=1.873+k*2.773
                    window(x,y,z,1.267,1.406,j*pi/2,'plain','白铝',embed=.106)
                    for u0 in (-1,1):
                        box(x+j*.141,y,z+u0*.698,.226,1.329,.042,'白铝')
                    for q in range(8):
                        pole(x+j*.232,y-.612+q*.174,z-.741,1.477,.017,'灰白',6)
        for i in range(2):door(350.15+1.47*i,30.198,.133,1.05,2.32,0,1)
        slab(350.028,43.61,8.773,8.041,26.923,.153,'白钢顶')
        base(359.083,60.714,.047,25.757,7.241,8.854,'白涂层')
        for i in range(9):
            x=347.804+i*2.811
            window(x,57.061,7.229,2.711,1.218,0,'band','白铝',embed=.106)
            if i>2:window(x,57.061,3.731,2.293,3.641,0,'band',embed=.106)
        for i in range(2):window(346.113,59.195+i*2.953,7.22,2.913,1.182,-pi/2,'band',embed=.106)
        roof(359.083,60.714,8.951,25.77,7.262,0)
        flush('浅色附房 · 立柱和防护网')
        for x,y,w,d,h,k in [(382.719,61.149,24.712,8.15,4.245,0),(378.517,45.141,30.27,9.57,4.337,1),
                              (376.142,29.411,33.717,6.341,3.75,0)]:
            base(x,y,.061,w,d,h,'白涂层' if k else '石粉')
            slab(x,y,h+.184,w+.37,d+.37,.157,'屋面' if not k else '铝边')
            for i in range(7):
                t=x+w*((i+.5)/7-.5)
                if i>0:window(t,y-d*.5-.018,2.06,1.91,1.724,0,'band','白铝',detail=0,embed=.106)
                else:door(t,y-d*.5-.023,.14,2.06,2.57,0,2)
                if i%2==0:put(units['vent0'],(t,y+d*.341,h+.181))
            for a in [-1,1]:
                box(x,y+a*d*.5,h+.216,w+.213,.128,.437,'石灰')
        flush('院落 · 低层平屋面条带')
        lots.parking(379.91,52.567,6,-pi,z=.094,p=.511)
        lots.cycles(361.31,55.821,12,z=.099)
        flush('墙后小院铺地')
    collection('06 · 植物/教二东侧夹道')
    for y in [27.52,34.28,41.13,48.866,55.419]:
        tree('毛白杨',337.06,y,17.11+u(-.698,1.201),.838,.094)
    for x,y in [(347.176,27.133),(354.061,27.322),(355.851,32.537),(356.232,40.254),(356.237,49.156),
                (360.081,48.069),(364.441,36.32),(371.571,36.65),(382.275,36.635),
                (383.669,67.438),(391.497,67.58),(396.648,41.88),(396.563,51.06),(396.23,27.91)]:
        tree(choice(['国槐','白蜡','悬铃木']),x,y,u(8.938,14.818),.802,.059,lod=1)
