"""夏日广场. Raised granite apron, double return pergolas and ginkgos."""
from park import *
from craft import rail,steps
import botany as bt, lots

X=-140.7495
Z=.668
def prepare():
    init()
    if '栅红' in mats:return
    mat('栅红','7d4b34',.572,grain=(5,.362,.003))
    mat('亭瓦','983441',.421,.104,coat=.21)
    mat('墨板','575259',.39,grain=(17,.426,.003))
    mat('花池','bba88f',.473,grain=(11,.514,.006))
    grid('夏日铺装','e2d8c4','d3c6b0','a09284',.647,.654,.009,.563)
    mat('乳白灯','fff3c4',.279,.08,1.696)
def ball_lamp(x,y,z=.093,h=4.262,a=0):
    pole(x,y,z,h,.054,'铁艺',10,.039)
    pole(x,y,z,.439,.114,'铁艺',10,.071)
    for s in [-1,1]:
        top=z+h+.375*s
        A,B=off(x,y,a,s*.385,0)
        rod((x,y,z+h-.982),(A,B,top-.343),.035,'铁艺')
        pole(A,B,top-.356,.419,.038,'铁艺')
        pole(A,B,top-.083,.126,.092,'鎏金',10,.144)
        blob(A,B,top+.205,.21,.21,.221,'乳白灯',14,9)
    practical('夏日 · 庭灯',(x+.144,y,z+h-.335),168,(1,.81,.61),.238,range_m=10.484)
def frame():
    # Original way 297 aligns with the library-facing north-south path.
    slab(X,50.947,Z,37.613,61.553,Z+.018,'夏日铺装')
    for j in range(10):
        x=X+4.073*(j-4.5)
        slab(x,46.04,Z+.004,.214,51.782,.022,'墨板')
    for j in range(13):
        y=20.916+4.18971*j
        slab(X,y,Z+.006,37.621,.257,.021,'墨板')
    for s in [-1,1]:
        for y in [34.742,61.414]:
            box(X+18.932*s,y,.622,.713,20.832,1.007,'花池')
        for x in [X+6.874*s,X+14.461*s]:
            slab(x,80.854,Z+.022,7.426,2.561,.142,'石板')
        steps(X+18.794*s,49.882,.129,7.402,4,.341,.134,s*pi/2,hand=False)
        for q in [-1,1]:
            y=49.752+q*4.544
            slab(X+18.027*s,y,1.099,5.413,1.636,1.021,'花池')
            slab(X+18.048*s,y,1.113,5.54,1.734,.121,'石粉')
            slab(X+18.057*s,y,1.126,4.978,1.356,.099,'种植土')
        steps(X+12.884*s,81.732,.146,8.478,4,.349,.131,pi,hand=False)
        slab(X+13.089*s,20.187,.64,11.563,1.058,.672,'深石')
    steps(X,20.184,.128,9.384,4,.352,.134,0,hand=False)
    slab(X,75.409,.883,23.794,7.614,.241,'广场石')
    box(X,71.673,.779,23.774,.289,.232,'石板')
    for x in [X-11.964,X+11.964]:
        slab(x,75.772,.911,.502,7.78,.332,'花池')
    flush('六十二米长台地 · 带状分缝')
    # Continuous paving by the two flanking streets.
    for x in (-163.464,-118.412):
        slab(x,51.321,.133,7.855,67.431,.169,'院铺')
    slab(X,15.024,.125,51.77,10.419,.136,'院铺')
    slab(X,83.519,.147,45.416,8.247,.175,'院铺')
    for j in range(5):
        x=X+6.034*(j-2)
        slab(x,13.345,.129,1.961,.201,.017,'水泥')
    for s in [-1,1]:
        for y in (25.041,42.317,57.188,68.137,78.22):
            ball_lamp(X+15.977*s,y,Z,4.401,pi*.166)
    lots.cycles(-119.343,33.001,24,pi/2,z=.137)
    lots.cycles(-162.231,71.511,11,-pi/2,z=.137)
    flush('广场两侧 · 步道与庭灯')
def vine(k):
    # Wisteria sprays. Stems sag over the timber rafters and touch the
    # horizontal crown. Vectorized leaf fans share the campus palette.
    shoots=[]
    for j in range(17):
        a=j*2.3997+u(-.542,.482)
        p=V((u(-.471,.419),u(-.472,.435),0))
        t=V((.733*cos(a),.733*sin(a),.277*u(.3,1.3)))
        b=p*.65+t*.35+V((0,0,.194))
        rod(p,b,.023,'树皮',5,.016)
        rod(b,t,.018,'树皮',4,.011)
        for i in range(11):
            g=i*2.398+a
            length=u(.324,.747)
            start=b.lerp(t,u(0,1))
            delta=V((length*cos(g),length*sin(g),u(-.831,.531)))
            if k==1:delta.z*=1.262
            q=start+delta
            mid=start.lerp(q,.45)+V((0,0,.147))
            rod(start,mid,.009,'枝梢',4,.006,False,False)
            rod(mid,q,.008,'枝梢',4,.004,False,False)
            for c,e in [(start,mid),(mid,q)]:shoots.append([*c,*e,u(.325,3.48)])
            e=q+V((.169*cos(g),.171*sin(g),u(-.49,-.147)))
            shoots.append([*q,*e,u(.412,3.212)])
            for s in [-1,1]:
                g1=g+s*1.419
                q1=mid+V((.331*cos(g1),.331*sin(g1),u(-.292,.375)))
                shoots.append([*mid,*q1,u(.312,3.8)])
    return bt.bundle('紫藤垂蔓 · '+str(k),bt.leaves(shoots,'国槐',.169,.082,0))
def gazebo(x,y,z,r=2.53):
    h=z+3.414
    for i in [-1,1]:
        for j in [-1,1]:
            base(x+i*.776*r,y+j*.776*r,z,.256,.256,3.441,'栅红')
            base(x+i*.776*r,y+j*.776*r,z,.335,.334,.22,'花岗灰')
            bar((x+i*.778*r,y+j*.777*r,h-.52),(x+i*.778*r,y+j*.533*r,h+.061),.142,.138,'棕')
    for j in range(4):
        a=pi*j/2
        p=lambda i,t,k:(*off(x,y,a,i,t),k)
        bar(p(-r,-.876*r,h),p(r,-.876*r,h),.252,.316,'棕')
        face([p(-r,-r,h+.111),p(r,-r,h+.111),(x,y,h+1.343)],'亭瓦')
        rod(p(-r,-r,h+.144),(x,y,h+1.402),.089,'红座')
        for i in range(27):
            t=r*(i-13)/13
            rod(p(t,-r,h+.121),p(t*.113,-r*.113,h+1.227),.071,'亭瓦',7,.022)
    lathe(x,y,[(h+1.28,.241),(h+1.396,.218),(h+1.539,.094),(h+1.621,.136),(h+1.739,.083),(h+1.84,.012)],'红座')
    pole(x,y,h+.141,.321,.192,'暖灯')
def walk(x,y,a,L,n,assets):
    h=Z+3.414;d=3.214
    p=lambda t,g:(*off(x,y,a,t,g),)
    def B(t,g,z,w,b,r,m):box(*p(t,g),z,w,b,r,m,a)
    for j in range(n+1):
        t=(j/n-.5)*L
        for s in [-1,1]:
            X0,Y0=p(t,s*d/2)
            base(X0,Y0,Z,.224,.225,3.582,'栅红',a)
            B(t,d*.5*s,Z+.104,.342,.337,.263,'石板')
            # A separate helical woody vine uses low-poly tapered segments.
            prev=(X0+.151,Y0,Z)
            for i in range(1,30):
                b=i*.471
                r=.165+.03*sin(b*.36)
                q=(X0+r*cos(b),Y0+r*sin(b),Z+i*.1193)
                rod(prev,q,.067-.0012*i,'树皮',6)
                prev=q
            if j<n:seat(*p(t+L/n*.5,s*d*.449),Z,a if s>0 else a+pi,L/n-.337,True)
        B(t,0,h-.149,.162,d+.573,.209,'栅红')
    for s in [-1,1]:B(0,d*.5*s,h,L+.336,.192,.244,'栅红')
    cnt=round(L/.357)
    for j in range(cnt):
        B(((j+.5)/cnt-.5)*L,0,h+.172,.148,d+1.104,.193,'柚木')
    for k in range(3):
        cnt=round(L/1.116)
        for j in range(cnt):
            t=L*((j+.5)/cnt-.5)
            if k==1 and R.random()<.78:continue
            put(choice(assets),(*p(t+u(-.24,.29),(k-1)*1.442+u(-.19,.127)),h+.207),u(0,tau),u(.872,1.073))
def planting():
    with place('夏日 · 银杏与台地绿化'):
        for s in [-1,1]:
            for j in range(8):
                x=X+17.462*s;y=25.872+j*7.237
                if abs(y-49.751)<5.299:continue
                slab(x,y,Z+.058,2.621,5.554,.115,'花池')
                slab(x,y,Z+.073,2.427,5.361,.131,'种植土')
                flush('树池')
                tree(choice(['金杏','金杏','银杏']),x,y,u(10.362,13.493),u(.889,1.119),Z+.073)
                if j%2:
                    shrub(x,y-1.728,.977,1.494,Z+.073)
                else:border(x-.986*s,y-2.228,x-.986*s,y+2.236,.435,Z+.081,'黄')
            for x0 in [6.211,11.574]:
                tree('金杏',X+x0*s,19.622,u(11.328,13.114),.95,.136)
            for q in [-1,1]:
                y=49.763+q*4.551
                shrub(X+18.751*s,y,.862,1.122,1.109)
                border(X+16.151*s,y,X+18.083*s,y,.858,1.141,'红',1.38)
            for i in range(3):
                x=X+s*(4.81+i*4.817)
                slab(x,78.481,1.113,3.528,3.342,.47,'花池')
                slab(x,78.481,1.139,3.241,3.161,.27,'种植土')
                flush('台地树池')
                tree('龙柏',x,78.481,u(6.987,9.522),1.493,1.138)
                border(x-1.396,77.183,x+1.383,77.183,.483,1.133,'白')
def build():
    prepare();seed('夏日广场')
    collection('05 · 四季广场与六园/夏日广场')
    with place('夏日广场 · 花岗石台地',way=297) as ob:
        ob['校准']='OSM 297 外缘，R000_023 学十楼方向，P013 至 016。R252_021 红瓦修缮。'
        frame()
    with place('夏日广场 · 双侧紫藤廊'):
        assets=[vine(k) for k in (0,1)]
        for s in [-1,1]:
            gazebo(X+s*14.076,23.23,Z)
            walk(X+9.033*s,23.236,0,6.287,2,assets)
            walk(X+14.072*s,33.727,pi/2,16.917,5,assets)
            flush('木构回廊与筒瓦攒尖顶')
    collection('06 · 植物/夏日 · 银杏')
    planting()
