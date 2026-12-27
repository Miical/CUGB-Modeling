"""学院路东门、冬旭广场与纪念雕塑。位置由路口与建筑轴线拟合。"""
from craft import *
from campus import sheet
from lighting import practical

def accordion(x,y,a,length,fold=.2):
    # Polished scissor links have separate axles, rollers and a motor box.
    def B(i,j,z,w,d,h,m):
        box(*off(x,y,a,i,j),z,w,d,h,m,a)
    def P(i,j,z):return (*off(x,y,a,i,j),z)
    count=max(3,round(length/fold));dt=length/count
    for i in range(count+1):
        t=i*dt
        for k in [-1,1]:
            B(t,.207*k,.9,.039,.037,1.423,'拉丝钢')
            if not i%2:
                rod(P(t,.185*k,.165),P(t,.251*k,.165),.078,'橡胶',12)
                rod(P(t,.249*k,.165),P(t,.257*k,.165),.033,'亮钢',9)
            if i:
                rod(P(t-dt,.20*k,.31),P(t,.20*k,.83),.021,'铁艺',5)
                rod(P(t-dt,.20*k,.83),P(t,.20*k,.31),.021,'铁艺',5)
                rod(P(t-dt,.199*k,1.21),P(t,.199*k,1.49),.017,'银灰',6)
        B(t,0,1.617,.043,.458,.048,'亮钢')
    B(length+.169,0,.854,.392,.578,1.489,'不锈钢')
    for k in [-1,1]:
        B(length+.166,k*.304,.97,.323,.033,1.18,'深铝')
        B(length+.166,k*.327,1.406,.255,.018,.133,'红漆')
        B(length+.166,k*.34,1.406,.176,.01,.04,'暖灯')
    B(length+.177,0,1.622,.441,.63,.092,'拉丝钢')

def iron(x,y,X,Y,h=1.73):
    L=hypot(X-x,Y-y);a=atan2(Y-y,X-x)
    n=ceil(L/.135)
    for i in range(n+1):
        p=off(x,y,a,L*i/n,0)
        pole(*p,.079,h,.011,'铅灰',6)
    for i in range(6):
        strip(x,y,X,Y,.214+i*(h-.268)/5,.018,.019,'铅灰')

def telescopic(sign):
    # Two built-in mesh shapes, no Python drivers or dependencies on load.
    x=392.41;y=-150+sign*5.079;a=-sign*pi/2
    L=1.314
    accordion(x,y,a,L,L/14)
    assembly=flush('电动伸缩门 · '+('北' if sign>0 else '南'),origin=(x,y,.103))
    basis=assembly.shape_key_add(name='收拢',from_mix=False)
    end=assembly.shape_key_add(name='展开',from_mix=False)
    L=4.705
    accordion(x,y,a,L,L/14)
    points=np.array(verts,dtype=np.float32)
    check(len(points)==len(basis.data))
    points-=np.array(assembly.location,dtype=np.float32)
    end.data.foreach_set('co',points.ravel())
    end.value=0
    donor=flush('伸缩门 · 展开顶点',True)
    DB.meshes.remove(donor)
    assembly['编辑']='网格数据 → 形态键 → 展开。0 收拢、1 闭合。'
    return assembly

def paving():
    # P057 down, x toward Xueyuan Road. The centre projects beyond the
    # adjoining pair of oblique strips. WMC10 confirms two raised nosings.
    def lip(v):
        return (406.718-(21.45-sqrt(21.45**2-v**2)),-150+v)
    # The return rises again beyond each end, under the last stone pier.
    s=[lip(i*8.49/24) for i in range(-24,25)]
    def apron(x,y):return [(390.67,-150-y),(x,-150-y),(x,-161.598)]+s+[(x,-138.402),(x,-150+y),(390.67,-150+y)]
    p=apron(407.608,12.8065)
    extrude(p,-.253,.38,'广场石')
    for a,b in zip(p[2:-3],p[3:-2]):
        extrude([a,b,(b[0]+.568,b[1]),(a[0]+.568,a[1])],-.12,.138,'石板')
        extrude([a,b,(b[0]+.043,b[1]),(a[0]+.043,a[1])],.005,.121,'深石')
        strip(a[0]+.544,a[1],b[0]+.544,b[1],.018,.053,.006,'深石')
        strip(a[0]-.026,a[1],b[0]-.026,b[1],.127,.068,.004,'石板')
    for v in [-1.123,1.122]:
        x,y=lip(v)
        for i in range(2):
            box(x+.526-.519*i,y,.021+.109*i,.068,.51,.005,'阶黄',asin(v/21.45))
    x,y=lip(-1.064)
    box(x+.273,y,.021,.315,.59,.004,'阶黄')
    text('小心台阶',x+.273,y,.024,.513,.086,'玄',pi/2,.001,tilt=-pi/2,bevel=.00012)
    # The narrow forecourt in front of the steps is darker than polished
    # stone. Its outer kerb coincides with the edge of the OSM service road.
    slab(409.197,-150,-.074,10.369,28.916,.23,'门前灰')
    for sign in [-1,1]:
        y=-150+sign*14.343
        slab(398.885,y-sign*.818,-.077,11.014,1.69,.187,'灰面')
        y=-150+sign*12.834
        for k in range(3):
            slab(400.373,y+sign*.313*k,.134-k*.042,13.405,.316,.143,'花岗灰')
    # Rings, paving joints, drain cover and nine recessed lights, P057d.
    X,Y=399.926,-150
    for k in range(48):
        a=tau*k/48
        strip(*circ(X,Y,1.127 if k%2==0 else 3.343,a),*circ(X,Y,6.844,a),.1274,.009,.002,'石板')
    for r in [1.009,1.036,1.326,1.35,3.351,3.926,4.519,5.114,5.676,6.262,6.841]:
        arc(X,Y,.129,r,.011,'石板',n=112)
    arc(X,Y,.13,1.167,.292,'深石',n=96)
    for k in range(9):
        x,y=circ(X,Y,1.167,tau*k/9)
        pole(x,y,.125,.009,.151,'铅灰',24)
        pole(x,y,.133,.005,.131,'银灰',24)
        pole(x,y,.137,.006,.109,'深石',24)
        pole(x,y,.142,.004,.084,'玉白',24)
    pole(403.271,-156.718,.075,.059,.417,'铁盖',32)
    for i in range(1,6):
        arc(403.271,-156.718,.135,.074*i,.012,'铅灰',n=32)
    for k in range(19):
        strip(*circ(403.271,-156.718,.061,tau*k/19),*circ(403.271,-156.718,.366,tau*k/19),.134,.016,.003,'铁盖')

def gate():
    # P057 and R302 oblique view: a pair of arcs whose first
    # bay already stands at an angle to the campus axis.
    from materials import mat
    mat('东门嵌字','ded7c6',.189,.891,.051,coat=.12)
    mat('东门花岗石','8b5651',.31,grain=(29,.613,.006))
    mat('门前灰','868077',.79,grain=(23,.39,.012))
    mat('阶黄','ece068',.471)
    R=12.6154;step=.225665;q=.46758
    for sign in [-1,1]:
        def pos(k,d=0):
            t=q+k*step
            return 392.5+R*cos(q)-(R-d)*cos(t),-150+sign*(5.502+(R-d)*sin(t)-R*sin(q))
        for k in range(7):
            x,y=pos(k)
            a=-sign*(q+k*step)
            base(x,y,-.166,1.201,.891,7.986,'门石',a)
            for j in range(7):
                z=.107+1.103*j
                box(x,y,z,1.204,.895,.015,'中灰',a)
            for d in [-1,1]:
                box(*off(x,y,a,d*.602,0),2.864,.013,.014,5.534,'中灰',a)
            # A narrow, slightly darker skirting at the foot.
            box(x,y,.183,1.209,.902,.118,'石板',a)
            if k==6:
                if sign==-1:
                    # WMC09 (March 2025). Red street plate on the outer
                    # return of the south end pier, aligned with a panel seam.
                    box(*off(x,y,a,0,-.461),3.526,.414,.031,.264,'校名红',a)
                    for body,z,w,h in [('学院路',3.613,.272,.048),('XUEYUAN LU',3.565,.187,.018),('29',3.472,.147,.109)]:
                        text(body,*off(x,y,a,0,-.478),z,w,h,'白字',a,.0018,spacing=1.264,bevel=.00019)
                break
            X,Y=pos(k+1)
            f=a-sign*step*.5
            for j in range(6):
                for z,w,h,m in [(6.744,1.305,2.16,'门石'),(5.644,1.332,.071,'石板'),
                                (7.888,1.365,.122,'灰白'),(6.76,1.316,.021,'灰影')]:
                    p1=pos(k+j/6);p2=pos(k+(j+1)/6)
                    # Arc segments meet at radial end faces.
                    L=R-w*.5;rad=R+w*.5
                    poly=[pos(fraction,offset) for fraction,offset in ((k+j/6,w/2),(k+(j+1)/6,w/2),(k+(j+1)/6,-w/2),(k+j/6,-w/2))]
                    extrude(poly,z-h/2,h,m)
                if not j%2:
                    xx,yy=pos(k+j/6)
                    box(xx,yy,6.754,1.316,.019,2.17,'中灰',a-sign*j*step/6)
            pole(*pos(k+.5),5.58,.041,.095,'冷灯',18)
            practical('东门 · 柱间筒灯',(*pos(k+.5,.478),5.521),254,
                      (1,.824,.668),.185,(*pos(k+.5,.51),1.297),69,8.3)
            # Gold relief on freestanding polished red granite blocks.
            xx,yy=pos(k+.5,.046)
            base(xx,yy,.126,.382,1.393,1.612,'东门花岗石',f)
            box(xx,yy,.145,.407,1.428,.051,'深石',f)
            ch='学大质地国中'[k]
            t=pi/2+f
            width=[1.042,1.089,1.046,1.086,1.035,.942][k]
            height=[1.227,1.023,1.283,1.146,1.153,1.368][k]
            text(ch,*pos(k+.5,.296),0.932,width+.012,height*.904+.018,'门铜',t,.072,'书',bevel=.005)
            text(ch,*pos(k+.5,.384),0.938,width,height*.904,'东门嵌字',t,.024,'书',bevel=.006)
            iron(*pos(k,-.11),*pos(k+1,-.11))
        flush('东门 · '+('北' if sign>0 else '南')+'弧石柱、挑梁与背网')
        # Inside the bearing walls, the gates are partly retracted.
        telescopic(sign)
    paving()
    # Two short steps and four ramps are visible from P058b.
    for i in range(2):
        slab(390.483-.374*i,-150,.126-.133*i,.391,14.97,.297,'深石')
        slab(390.312-.374*i,-150,.129-.133*i,.041,14.815,.011,'石板')
    for s in (-1,1):
        for w in [1.43,3.218]:
            y=-150+s*w
            a=389.392;b=390.763
            z=-.117;h=.138
            mesh([(x,y+r,e) for x,t in [(a,z),(b,h)]for r,e in [(-.816,-.132),(.816,-.132),(.816,t),(-.816,t)]],boxfaces,'黄砂')
            for k in range(1,14):
                t=k/14
                box(mix(a,b,t),y,mix(z,h,t),.021,1.588,.012,'亚麻')
    for sign in [-1,1]:
        x,y=pos(6)
        strip(x,y,409.703,y+sign*2.14,.23,.46,.402,'深石')
        iron(x,y,409.703,y+sign*2.14,2.054)
        iron(409.703,y+sign*2.14,409.703,-150+sign*35.155,2.054)
        strip(409.703,y+sign*2.14,409.703,-150+sign*35.155,.023,.367,.357,'石板')
    flush('冬旭广场 · 九灯嵌环与踏步')
    # Low gate kiosk and eaves, inside the north wing
    base(402.98,-132.265,-.186,6.12,7.635,4.176,'干挂')
    for y in (-134.765,-132.265,-129.765):
        window(406.023,y,2.01,2.31,1.83,pi/2,'plain','深铝','玻1')
    door(402.98,-136.125,.085,2.179,2.91,n=2)
    box(402.98,-132.265,4.078,6.69,8.235,.284,'石板')
    box(402.98,-132.265,4.249,6.79,8.367,.091,'檐口')
    for y in (-134.765,-132.265,-129.765):
        window(399.941,y,2.056,2.269,1.834,-pi/2,'plain','深铝','玻1')
    # Low counterpart and the small sunshades behind the southern wing.
    base(403.189,-168.754,-.162,5.363,5.58,3.417,'门石')
    for a,k in [(pi*.5,1),(-pi*.5,-1)]:
        window(403.189+k*2.666,-168.754,1.724,4.897,1.772,a,'band','深铝','玻1')
    door(403.212,-165.937,-.046,2.062,2.366,pi,n=2)
    slab(403.189,-168.754,3.683,6.692,6.921,.512,'灰粉刷')
    slab(403.189,-168.754,3.745,6.826,7.064,.104,'石板')
    for x in (398.416,395.297):
        y=-166.147
        pole(x,y,-.086,2.493,.037,'亮钢',10)
        pole(x,y,-.103,.121,.362,'裸砼',12)
        pole(x,y,2.371,.69,1.514,'金黄',12,.053,False)
        pole(x,y,2.294,.083,1.515,'橙',12)
    flush('东门 · 值班室',bevel=.012)
    for i in [-1,1]:
        for j in range(5):
            x=403.05+1.862*j;y=-150+14.31*i
            if j<4:continue
            pole(x,y,-.206,1.018,.117,'不锈钢',16)
            pole(x,y,.638,.089,.124,'金黄',16)
            blob(x,y,.813,.117,.117,.033,'不锈钢',12,4)
    flush('防撞柱')

def build():
    collection('01 · 校门与冬旭广场/学院路东门')
    with place('弧形东门',-7.92,z=.157) as entry:
        entry['校准']='P057 三个透视方向联合估算弧长、角度与净宽。R302 斜视图配准柱顶。WMC09 校正字牌高宽及街道号牌。两侧均从外端朝中央读。'
        gate()
    collection('01 · 校门与冬旭广场/冬旭广场')
    with place('广场与台基'):garden()

def curled_lamp(x,y,h=7.72):
    # Summer 2026 maintenance photograph (R252_022). Eight sloping panes
    # above a pierced collar, curled arms ending in separate yellow globes.
    def point(a,r,z):return (*circ(x,y,r,a),z)
    lathe(x,y,[(.03,.273),(.167,.316),(.24,.271),(.34,.255),(.98,.151),(1.003,.224),(1.094,.221),(1.169,.147),(h-2.12,.097),(h-2.09,.172),(h-1.956,.189)],'灰白',16)
    for z,r in [(.26,.267),(1.114,.206),(h-2.096,.166),(h-1.163,.237),(h-.31,.426)]:toroid(x,y,z,r,.026,'铅灰',n=24)
    lathe(x,y,[(h-1.996,.172),(h-1.948,.218),(h-1.198,.239),(h-1.12,.223)],'深铝',8)
    lathe(x,y,[(h-1.165,.211),(h-1.038,.307),(h-.384,.463),(h-.317,.369),(h-.318,.012)],'灯箱',8)
    for k in range(8):
        a=k*tau/8
        rod(point(a,.225,h-1.992),point(a,.247,h-1.139),.029,'铝窗',6)
        rod(point(a,.257,h-1.12),point(a,.487,h-.351),.037,'铁艺',7)
        rod(point(a,.487,h-.351),point(a+pi/4,.487,h-.351),.034,'铁艺',7)
        for v in range(4):
            L=h-1.832+v*.177;g=a+pi/8
            for sign in [-1,1]:
                rod(point(g+.309*sign,.222,L-.076),point(g-.31*sign,.222,L+.078),.009,'铝窗',5)
    # Ten globes in two staggered tiers in the 2026 relamping record.
    # The photographed arms are visible from one side. Spacing is estimated.
    lathe(x,y,[(h-.354,.49),(h-.278,.483),(h-.244,.295),(h-.184,.068)],'铅灰',8)
    for k in range(10):
        a=k*tau/10+.114
        radius=.77 if k%2 else 1.154
        lift=.365 if k%2 else -.25
        curve('冬旭 · 卷枝',[point(a,r,h+z) for r,z in [(.28,-1.033),(.427,-.763),(radius*.708,-.761+lift*.522),(radius*.965,-.634+lift), (radius,-.377+lift)]],.026,'铅灰')
        curve('冬旭 · 灯臂',[point(a,r,h+z) for r,z in [(.392,-.398),(.535,-.473),(radius*.759,-.989),(radius*.746,-1.231),(radius*.592,-1.159),(radius*.676,-1.041)]],.023,'铅灰')
        px,py=circ(x,y,radius,a)
        pole(px,py,h-.416+lift,.172,.042,'铅灰',10,.101)
        blob(px,py,h-.132+lift,.162,.162,.163,'灯箱',14,9)
    practical('冬旭 · 球灯',(x,y,h-1.474),286,size=.68)

def statue(x,y,z,h):
    # Fixed architectural sculpture. Use broad carved planes for the head,
    # overlapping stone folds at the hem, a long coat, hands behind back.
    stone='大理石'
    def pt(b,d,e):return (x+d*h,y+b*h,z+e*h)
    def loft(rows,n,crease=0,coat=False):
        points=[];faces=[]
        for j,(zz,w,d,X,Y) in enumerate(rows):
            for i in range(n):
                t=i*tau/n
                a,b=sin(t),cos(t)
                k=1+crease*(.34*sin(8*t+zz*5)+.31*sin(14*t-zz*3)+.2*sin(19*t+zz*2))
                fl=(1+cos(t+1.085))*.5
                # Thin triangular turned-out lapel towards viewer's left
                q=max(0,(.516-zz)/.265)*fl**7 if coat else 0
                points.append(pt(X+w*k*a-.099*q,Y+d*k*b+.076*q,zz+.111*q))
            if j:faces.extend(bridge(n,True,(j-1)*n))
        m=n*(len(rows)-1)
        mesh(points,faces+[tuple(reversed(range(n))),tuple(range(m,m+n))],stone,True)
    for k in (-1,1):
        blob(*pt(k*.068,.026,.027),.107*h,.053*h,.032*h,stone,17,8,.013)
        loft([(.041,.053,.079,k*.067,0),(.097,.05,.068,k*.068,.004),(.191,.047,.061,k*.066,-.005),(.273,.052,.064,k*.071,0),(.446,.068,.076,k*.058,-.011)],22,.068)
    loft([(.215,.114,.105,.003,-.01),(.227,.12,.113,.004,-.01),(.255,.123,.109,0,-.01),(.34,.11,.1,.006,-.008),(.478,.104,.094,0,.005),(.573,.101,.085,-.009,.007),(.704,.119,.098,-.006,.011),(.775,.141,.093,-.009,.011),(.798,.134,.082,-.008,.009),(.838,.055,.051,-.019,.016)],64,.055,True)
    for k in [-1,1]:
        loft([(.509,.041,.034,k*.05,-.098),(.538,.051,.047,k*.088,-.077),(.599,.039,.049,k*.139,-.041),(.661,.039,.056,k*.137,-.021),(.779,.042,.055,k*.119,.003),(.806,.033,.035,k*.107,.004)],18,.06)
        blob(*pt(k*.029,-.11,.52),.036*h,.049*h,.027*h,stone,10,6)
        face([pt(-.015,.115,.719),pt(k*.1,.084,.788),pt(k*.042,.052,.85)],stone)
    # Edge piping on the front of the overcoat
    curve('衣襟',[pt(*p) for p in [(-.157,.137,.356),(-.054,.12,.445),(-.019,.094,.59),(-.02,.113,.717),(-.006,.1,.767)]],.066,stone)
    pole(x+.015*h,y-.019*h,z+.806*h,.085*h,.043*h,stone,14)
    loft([(.846,.053,.046,-.022,.018),(.858,.058,.052,-.022,.017),(.875,.042,.055,-.022,.031),(.893,.052,.059,-.024,.035),(.932,.06,.064,-.023,.029),(.967,.057,.066,-.021,.025),(.99,.035,.048,-.02,.019),(.996,.009,.016,-.021,.018)],18,.044)
    for k in [-1,1]:blob(*pt(-.022+k*.057,.015,.912),.01*h,.01*h,.016*h,stone,9,4)
    loft([(.914,.056,.052,-.022,.006),(.96,.064,.071,-.023,.025),(.974,.059,.066,-.023,.026),(.996,.036,.052,-.02,.021),(1,.011,.016,-.022,.021)],19,.035)
    rod(pt(-.02,.036,.993),pt(-.02,.036,1.051),.014,'银灰',7)

def garden():
    x,y=331,-150
    sheet('winter',.135,'草坪',.133)
    sheet('winter_rim',.162,'水泥',.148)
    sheet('winter_line',.031,'道黄')
    flush('冬旭 · 环路草地')
    for k in [-1,1]:
        ln=9.67 if k==1 else 10.73
        xx=x+(ln/2+6.89)*k
        slab(xx,y,.165,ln,2.19,.064,'院铺')
        for s in (-1,1):slab(xx,y+1.165*s,.185,ln,.136,.071,'石板')
    # Raised rectangular plinth, granite facing and four risers
    base(x,y,.088,13.86,14.31,.498,'花岗灰')
    slab(x,y,.612,14.11,14.52,.092,'石板')
    for k in [-1,1]:
        steps(x+7.06*k,y,.148,2.67,4,.327,.116,k*pi/2,'花岗灰',False)
        for j in range(4):
            slab(x+k*(7.219+j*.328),y+1.37,.631-.116*j,.34,.186,.14,'深石')
            slab(x+k*(7.219+j*.328),y-1.37,.631-.116*j,.34,.186,.14,'深石')
    base(x,y,.612,4.57,4.57,.29,'深石')
    base(x,y,.90,4.16,4.16,3.787,'红座')
    for k in [-1,1]:
        for j in range(1,6):
            box(x+k*2.083,y+j*.693-2.08,2.782,.012,.014,3.76,'深石')
            box(x+j*.693-2.08,y+k*2.083,2.782,.014,.012,3.76,'深石')
        for j in range(1,5):
            box(x+k*2.084,y,.926+j*.752,.014,4.161,.012,'深石')
            box(x,y+k*2.084,.926+j*.752,4.161,.014,.012,'深石')
    base(x,y,4.673,3.766,3.766,.274,'红座')
    base(x,y,4.93,3.256,3.256,.221,'大理石')
    flush('冬旭 · 花岗岩台基',bevel=.013)
    statue(x,y,5.118,8.55);flush('冬旭 · 白石纪念像（造型概括）')
    for k in [-1,1]:
        for i in [-1,1]:curled_lamp(330+13*k,-150+11.364*i,6.91)
        if k<0:continue
        for i in [-1,1]:
            xx=x+8.25*k;yy=y+i*3
            pole(xx,yy,.119,.354,.041,'铁艺')
            rod((xx,yy,.46),(xx-.368*k,yy-i*.14,.74),.111,'黑钢',18)
            rod((xx-.36*k,yy-i*.14,.73),(xx-.39*k,yy-i*.155,.755),.105,'暖灯',18)
            practical('冬旭 · 草坪投光',(xx-.56*k,yy-.2*i,.956),886,(1,.83,.731),.236,(x,y,8.822),48,24)
    flush('冬旭 · 八角灯座与卷枝球灯')
    for k in [-1,1]:
        # Front lawns beside the stairway
        slab(302,-150+k*21.75,.162,8.78,22,.163,'地被')
        for j in range(12):
            slab(306.24,-150+k*(11.528+j*1.87),.189,.243,1.859,.19,'灰面')
        slab(302,-150+k*10.638,.19,8.78,.19,.192,'灰面')
    flush('教五 · 东门花圃缘石')
    for k in [-1,1]:
        for i in range(3):
            strip(304.74,-150+k*(12+i*4.21),304.74,-150+k*(13.68+i*4.21),.027,.149,.008,'道黄')
    flush('教五入口 · 车道界线')
