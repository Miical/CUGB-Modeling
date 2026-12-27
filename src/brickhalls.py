"""学九与学十。清水砖、外露框架、墙裙与原有的屋顶形式。"""
from residence12 import casement,tiles,port,drain
from dormkit import *
import park

def iron(x,y,z,a,w=1.803):
    p,B=frames(x,y,a)
    for s in [-1,1]:
        rod((*p(.478*w*s,.082),z+.397),(*p(.478*w*s,.409),z),.017,'拉丝钢',6)
        rod((*p(.478*w*s,-.014),z+.397),(*p(.478*w*s,.098),z+.397),.024,'铅灰',6)
        rod((*p(.478*w*s,-.014),z),(*p(.478*w*s,.399),z),.017,'铅灰',6)
    for k in [0,.237]:B(0,.392,z+k,w,.026,.026,'拉丝钢')
    for i in range(8):pole(*p((i-3.5)*.118*w,.392),z,.249,.012,'拉丝钢',5)

def westbay(x,y,a,w,n,H,fl,entry=None,top=False,course=1.628,service=False,corner=False,gutter=(.396,.399),courtyard=False):
    p,B=frames(x,y,a)
    mid=n//2
    pitch=w/n
    height=H*fl+.517
    B(0,.061,course*.5,w,.136,course,'办公基墙')
    B(0,.107,course+.037,w,.212,.096,'檐口')
    for j in range(1,fl):
        h=H*j+.505
        B(0,.127,h,w,.275,.28,'灰白' if j>1 else '石板')
        if j==1:B(0,.237,h+.185,w,.159,.101,'檐口')
    if top:
        B(0,.218,height-H+.462,w,.291,.932,'档案幕墙')
    B(0,.179,height,w,.444,.353,'灰白')
    B(0,.259,height+.217,w,.592,.096,'石板')
    for i in range(n+1):
        t=(i-n*.5)*pitch
        if (i+int(n%2==1 and i>mid))%2==0 or i in (0,n):
            h0=3.34 if service else 0
            B(t,.148,max(course,h0)+.5*(height-max(course,h0)),.337,.336,height-max(course,h0),'石灰')
            for j in range(fl):
                B(t,.157,H*(j+1)+.364,.357,.359,.033,'檐口')
            if not h0:B(t,.157,course*.5,.391,.387,course,'办公基墙')
        if i==n:continue
        t+=pitch*.5
        if entry is not None and i==entry:
            if courtyard:east_portal(*p(t,.071),a)
            else:port(*p(t,.071),a,H+1.137,False)
        for j in range(fl):
            if j==0 and (service or i==entry):continue
            z=.597+H*(j+.57)
            width=1.577 if corner else 1.81
            if j==fl-1 and top:
                z+=.053
                window(*p(t,.107),z,width,1.464,a,'band','白铝',detail=2,embed=.115)
            else:
                h=1.672 if j else 1.486
                casement(*p(t,.038 if j else .118),z,a,width,h,R.random()<.14 and j>0,'铝窗',True,embed=.046 if j else .122)
                if j and R.random()<.633:iron(*p(t,0),z-.728,a,width+.062)
            if not corner and (i+int(n%2==1 and i+1>mid))%2==0 and i+1<n and not(j==0 and (i==entry or i+1==entry)):
                b=t+pitch/2
                put(units['pipe'],(*p(b,.219),z-.131),a)
        if i%6==3 and (entry is None or abs(i+.5-entry)>1) and not service:
            drain(*p(t-pitch*.369,.213),a,height+gutter[0],gutter[1])

def ninth():
    with place('学九楼 · 摇篮石后',way=385) as ob:
        ob['校准']='P032r、034f 近景和英文相册旧照。按四层红砖体，东西端有双白柱。'
        x=-36.148;y=-9.02
        w=60.51;d=15.13
        base(x,y,0,w,d,13.934,'学九砖')
        tiles(x,y,w+1.287,d+1.371,14.009,16.061)
        for s in [-1,1]:
            X=x+w*.5*s
            a=s*pi/2
            p,B=frames(X,y,a)
            B(0,.079,1.026,d,.171,2.014,'办公基墙')
            B(0,.151,7.208,d,.326,.322,'灰白')
            for k in [-1,1]:
                B(k*(d*.5-.143),.165,7.032,.426,.431,13.976,'灰白')
                B(1.427*k,.314,7.026,.384,.676,13.922,'白涂层')
                for i in range(4):
                    B(1.427*k,.311,1.233+i*3.365,.424,.693,.044,'檐口')
                drain(*p(6.856*k,.024),a,13.931,.62)
            for j in range(4):
                for i in range(-1,2):
                    z=2.537+3.278*j;t=i*3.29
                    casement(*p(t,.093),z,a,1.672,1.736,R.random()<.174,'铝窗',True,embed=.099)
                    if j:iron(*p(t,0),z-.714,a,1.809)
                if j:put(units['pipe'],(*p(4.784,.216),z-.173),a)
            if s>0:plaque(9,*p(-5.886,.029),6.586,a)
        flush('山墙 · 露明扶壁与晒架')
        Y=y+d*.5
        westbay(x,y-d/2,0,w,17,3.276,4,gutter=(.333,.472))
        westbay(x,Y,pi,w,17,3.276,4,8,gutter=(.333,.472))
        for k in [0,1]:
            q=x-22.937+k*42.067
            base(q,y+.394,14.97,.737,.982,1.963,'旧红砖')
            slab(q,y+.394,17.053,.809,1.091,.142,'檐口')
        # A single hanging balcony interrupts the south elevation.
        for j in range(2):
            X=-13.772;H=7.08+j*3.276
            slab(X,-17.156,H,3.141,1.287,.203,'裸砼')
            for s in [-1,1]:box(X+s*1.439,-17.204,H+.46,.218,1.204,.971,'石板')
            box(X,-17.726,H+.417,3.138,.161,.936,'石板')
            box(X,-17.732,H+.923,3.164,.193,.141,'灰白')
        flush('学九楼 · 清水砖墙')
    collection('06 · 植物/学九楼与学十五楼')
    with place('学九楼南北两侧'):
        slab(-.433,5.902,.128,13.292,4.058,.135,'通砖')
        slab(-36.054,6.047,.129,69.64,14.584,.137,'通砖')
        slab(-54.362,-19.476,.176,27.656,3.867,.185,'草坪')
        slab(-1.503,-3.864,.172,9.206,6.218,.181,'短草')
        box(-54.438,-21.383,.113,27.82,.164,.221,'水泥')
        for x in (-52.787,-18.825):
            lots.cycles(x,.426,35,pi,z=.131)
            box(x,1.645,.136,23.882,.081,.012,'白线')
        # East passage and the small door of 学十五 remain accessible.
        for x,n in [(-52.787,31),(-27.947,19),(-11.928,10)]:
            lots.cycles(x,10.823,n,0,z=.131)
            box(x,9.618,.136,.688*n,.081,.012,'白线')
        flush('楼间通道 · 非机动车道')
        for i in range(5):
            x=-32.471-8.291*i
            tree(choice(['国槐','白蜡']),x,-19.386,u(9.61,12.39),.86,.152)
        for x in (-57.818,-43.89,-31.172,-14.792):
            tree('国槐',x,7.909,10.77,.868,.131)
            slab(x,7.909,.187,1.447,1.447,.091,'种植土')
            for s in (-1,1):
                box(x+s*.736,7.909,.172,.118,1.598,.163,'石板')
                box(x,7.909+s*.736,.172,1.36,.118,.163,'石板')
        flush('树穴')
        for x in [-57.803,-45.248,-33.416,-17.225,-7.618,-3.469]:
            meadow(x,-20.23,4.892,1.33,.716,.177,'甸',.866)
        hedge(-66.022,-21.073,-41.916,-21.073,.596,.638,.181)
        border(-45.558,-18.336,-21.526,-18.336,.693,.178,'白',1.024)
        for x,y in [(-3.164,-16.484),(-1.278,-14.001),(-4.94,-17.934),(1.239,-8.155)]:
            meadow(x,y,2.31,2.783,.653,.18,'甸',1.314)

def shop_board(p,B,t,d,n,blue=False,street=False):
    # P012, P013. Glass bulletin cases, with no guessed editorial text.
    w=3.02
    for k in range(n+1):
        c=t+(k-n*.5)*w
        B(c,d,1.41,.129,.201,2.612,'铝窗')
        B(c,d,.401,.137,.214,.598,'天蓝漆')
        if not k:continue
        x=c-w*.5
        B(x,d,2.272,w,.142,.726,'天蓝漆' if blue else ['天蓝漆','青','灰蓝','薄荷板'][k%4])
        B(x,d,1.259,w,.128,1.245,'灰影')
        if blue or street:
            # P014r shows the unprinted back of one row. R363_010 and
            # R363_016 show the coloured, double-tier fronts.
            sign=1 if blue else -1
            B(x,d-sign*.106,1.631,w-.118,.072,1.929,'铝窗')
            for j in range(7 if blue else 6):
                B(x+(j-(3 if blue else 2.5))*.337,d+sign*.087,2.307,.231,.041,.138,'白铝')
            B(x,d+sign*.087,2.092,2.191,.042,.029,'铝边')
            for s in [-1,1]:
                B(x+s*1.317,d+sign*.105,2.287,.064,.053,.619,'银灰')
        for s in [-1,1]:
            if (blue or street) and s!=sign:continue
            for j in range(4):
                B(x+(j-1.5)*.691,d+s*.134,1.271,.662,.009,1.086,choice(['厚纸','灰白','白铝']))
                for i in range(4):B(x+(j-1.5)*.69,d+s*.139,1.643-.157*i,.409,.005,.026,'银灰')
            B(x,d+s*.113,1.266,w-.108,.037,1.253,'雨棚玻璃')
        for z in (.616,1.921,2.648):B(x,d,z,w+.08,.336,.069,'银灰')

def storefront(x,y):
    # The glazed twin enclosures and the blue/green cabinets are visible
    # in P012. The functions of individual doors are left unidentified.
    a=pi
    p,B=frames(x,y,a)
    for i in [-1,1]:
        t=1.263+1.871*i
        B(t,1.044,.161,3.622,2.099,.116,'水泥')
        B(t,.977,2.951,3.639,2.147,.151,'深蓝漆' if i>0 else '铅灰')
        B(t,.088,1.462,3.507,.163,2.778,'烟')
        door(*p(t,1.718),.217,3.199,2.674,a,4,'白钢网')
        for s in [-1,1]:
            B(t+1.661*s,.997,.562,.138,1.926,.759,'白钢网')
            window(*p(t+1.667*s,.984),1.863,1.869,1.937,a+s*pi/2,'band','白铝',detail=2)
    for k in range(3):
        window(*p(-6.131-k*3.321,.178),1.969,2.764,1.898,a,'guard','白铝',detail=2)
    shop_board(p,B,11.857,.939,2)
    shop_board(p,B,-7.639,5.337,3)
    B(1.469,.768,3.681,6.357,1.657,.351,'办公基墙')
    for s in [-1,1]:B(1.487+s*2.917,.469,3.391,.271,.968,.466,'办公基墙')
    # R363 mentions two ginkgo saplings added since 2020 in the NW.
    for x0 in (-209.716,-202.768):
        slab(x0,7.82,.158,1.628,1.637,.131,'石板')
        slab(x0,7.82,.171,1.471,1.472,.087,'种植土')

def north10(x,y,w):
    # R000_023 and R242_bg21 give two stair stacks, four pairs between
    # them, two pairs on each outer side and narrower blank end panels.
    # P013 and P014 locate a second pair of inset entrances.
    p,B=frames(x,y,pi)
    f=3.318
    top=5*f+.517
    B(0,.057,.826,w,.149,1.626,'办公基墙')
    B(0,.119,1.571,w,.159,.105,'石板')
    for j in range(1,5):
        z=.505+f*j
        B(0,.141,z,w,.339,.301,'白石')
        if j==4:B(0,.123,z+.006,w,.291,1.243,'档案幕墙')
        if j==1:B(0,.191,z+.014,w,.399,.637,'档案幕墙')
    B(0,.207,top-.062,w+.179,.422,.503,'石灰')
    B(0,.29,top+.218,w+.494,.677,.118,'石板')
    for j in range(3):B(0,.387,3.558+.061*j,w-.169,.069,.037,'烟')
    for i in range(24):B((i-11.5)*2.707,.297,3.497,.033,.333,.09,'铁艺')
    k=w/(8+2*.571+2*.69)
    t=-w*.5
    for i,v in enumerate([.69,1,1,.571,1,1,1,1,.571,1,1,.69]):
        length=k*v
        for d in (0,1) if i==11 else (0,):
            b=t+length*d
            B(b,.148,top*.5,.376,.337,top,'石灰')
            B(b,.181,.761,.428,.409,1.511,'办公基墙')
            if i in (2,5,7,10):drain(*p(b,.219),pi,top+.412,.401)
        c=t+length*.5;t+=length
        if i in (0,11):continue
        if i in (3,8):
            for j in range(1,5):
                h=.533+f*j
                if j<4:
                    B(c,.136,h+2.11,1.883,.212,1.921,'档案幕墙')
                    window(*p(c,.167),h+.617,1.956,1.009,pi,'plain','铝窗')
                    B(c,.341,h+.61,.049,.084,1.009,'铝窗')
                else:window(*p(c,.157),h+1.982,1.976,1.638,pi,'band','白钢网',embed=.162)
            for s in [-1,1]:
                D=.447 if i==8 else .214
                B(c+s*1.811,D,1.934,1.196,2*D+.006,3.618,'办公基墙')
                for j in range(3):B(c+s*1.811,2*D+.012,.578+1.181*j,1.184,.028,.023,'烟')
            B(c,.452,3.969,5.243,.881,.644,'办公基墙')
            B(c,.49,4.379,5.497,1.004,.199,'办公基墙')
            B(c,.498,3.619,5.438,.999,.145,'办公基墙')
            if i==8:
                door(*p(c,.137),.158,2.259,3.327,pi,4,'铝窗',True)
                for j in range(15):B(c+(j-7)*.144,.408,3.146,.019,.041,.662,'铝窗')
                for k in [-1,0,1]:B(c,.415,3.153+.242*k,2.14,.051,.022,'铝窗')
                for k in [-1,1]:
                    B(c+k*.524,.421,1.514,.927,.056,.286,'铝窗')
                    for sign in (-1,1):
                        U=c+k*.524+sign*.281
                        B(U,.418,1.564,.043,.044,2.595,'铝窗')
                for z in (1.03,2.283):B(c,.427,z,2.159,.03,.026,'拉丝钢')
            else:
                # P013r / P014r. The low red entrance stands in front
                # of the old portal and projects into the brick apron.
                B(c,2.153,1.674,3.858,4.328,3.146,'学十砖')
                B(c,2.178,3.279,4.096,4.594,.153,'水泥')
                B(c,2.166,.374,3.901,4.355,.502,'办公基墙')
                door(*p(c,4.216),.174,1.699,2.646,pi,2,'铝窗')
                B(c,4.358,2.979,2.017,.133,.179,'石板')
                U=c+2.237
                pole(*p(U,4.509),.125,1.711,.037,'铅灰')
                B(U,4.493,1.53,.678,.081,.461,'铝窗')
                for z in [1.423,1.637]:B(U,4.547,z,.397,.042,.034,'铅灰')
            continue
        for j in range(5):
            z=.542+f*j+(1.871 if not j else 1.919)
            for s in [-1,1]:
                u0=c+s*.213*k
                casement(*p(u0,.041),z,pi,1.292,1.643 if j else 1.562,R.random()<.186 and j>0,'白钢网',True,embed=.047)
                if j:iron(*p(u0,0),z-.753,pi,1.474)
            if i in (1,10) and j!=4:continue
            put(units['pipe'],(*p(c,.219),z+.076),pi,(1.044,.986,1.006))
        if i not in (1,10):
            pole(*p(c-.49,.158),.278,15.692,.021,'石灰',6)
    # Slim racks below the windows against the building, inside the
    # apron. No parked cars or barriers in the service road.
    for dx in [-20.404,-8.228,2.07,8.741,20.192]:
        for j in range(11):
            d=dx+.379*(j-5)
            path([(*p(d-.123,.357),.143),(*p(d-.051,.562),.448),
                  (*p(d+.051,.562),.448),(*p(d+.123,.357),.143)],.014,'拉丝钢',5)
        B(dx,.33,.18,4.279,.047,.046,'铝窗')


def east_portal(x,y,a):
    # R363_009, R363_012 and R363_014: a metal gate with an upper
    # grille in its own stone surround. Two windows before the return.
    p,B=frames(x,y,a)
    for side in (-1,1):
        for j in range(3):
            B(side*1.316,.332,.749+j*1.084,.714,.758,1.069,'办公基墙')
        B(side*1.316,.288,3.244,.719,.661,.489,'办公基墙')
        B(side*1.316,.308,.262,.756,.789,.213,'铅灰')
    B(0,.33,3.684,3.548,1.017,.414,'办公基墙')
    B(0,.334,3.911,3.647,1.137,.054,'檐口')
    B(0,.68,3.441,3.624,.291,.106,'石板')
    B(0,.121,1.822,1.949,.232,3.339,'深铝')
    door(*p(0,.182),.194,1.836,3.214,a,2,'铝窗')
    for i in range(13):
        t=(i-6)*.131
        B(t,.446,1.829,.022,.039,3.082,'铝窗')
    for z in [.678,1.667,2.951]:
        B(0,.461,z,1.749,.058,.061,'拉丝钢')
    B(0,.483,1.571,1.778,.037,.146,'铝窗')
    B(0,.356,.166,2.189,1.004,.133,'石板')

def east_ledge(x,y,a,w,c):
    # Steel services and the narrow translucent cover over the lower row.
    p,B=frames(x,y,a)
    for i in range(23):
        U=(i/22-.5)*w
        B(U,.37,3.99,.049,.749,.079,'拉丝钢')
        rod((*p(U,.062),3.717),(*p(U,.684),3.963),.021,'铅灰',6)
    for t0,t1 in ((-w*.5,c-1.74),(c-1.74,c+1.74),(c+1.74,w*.5)):
        n=max(1,ceil((t1-t0)/1.05));L=(t1-t0)/n
        for i in range(n):
            B(t0+(i+.5)*L,.371,4.041,L-.017,.736,.039,'雨棚玻璃')
    for k in range(3):B(0,.701,3.944+.071*k,w,.09,.052,'银灰' if k else '烟')

def booth():
    # P014b, near the middle apron. No operating details or reproduced
    # instructions. Only the metal stand and its visible title are modelled.
    a=pi;p,B=frames(-142.474,11.868,a)
    B(0,0,1.275,.689,.212,2.286,'拉丝钢')
    B(0,.131,1.306,.432,.057,2.414,'银灰')
    B(0,.167,1.838,.311,.041,.251,'铝窗')
    B(0,.178,1.131,.317,.039,.488,'铝窗')
    text('校园报警亭',*p(0,.167),1.582,.361,.067,'深蓝',a,.006,bevel=.0005)
    text('Emergency booth',*p(0,.167),1.518,.361,.039,'深蓝',a,.005,bevel=.0005)
    for sign in [-1,1]:
        for j in range(26):
            for U in [.258,.309]:
                B(sign*U,.107,.369+j*.074,.018,.009,.025,'烟')
        U=sign*.684
        for v in [-.287,.462]:pole(*p(U,v),.123,.761,.023,'拉丝钢',8)
        for z in [.439,.884]:B(U,.082,z,.041,.794,.044,'拉丝钢')
    B(0,.101,2.56,1.542,.906,.124,'铅灰')
    B(0,.315,2.491,.411,.112,.017,'冷灯')

GINKGO10=((-111.528,5.469,6.632),(-106.71,5.581,6.146),
          (-101.703,5.474,6.284),(-96.806,5.621,6.738),
          (-91.828,5.523,6.449),(-86.951,5.584,6.051))

def east_apron():
    # R363_008–016, P013r and P014r. Pits re-opened in the pavers.
    # The old camera views fix the directions of the display cases,
    # but neither the exact run lengths nor the pitches of later planting.
    p,B=frames(-98.911,13.437,pi)
    shop_board(p,B,0,0,8,street=True)
    p,B=frames(-68.808,7.563,-pi/2)
    shop_board(p,B,0,0,4,True)
    B(0,0,.117,12.804,.776,.189,'石板')
    slab(-98.868,13.369,.128,33.65,5.367,.147,'石径')
    # Leave the through route north of the longer row clear.
    for x,y,h in GINKGO10:
        slab(x,y,.169,1.537,1.55,.111,'种植土')
        for sign in [-1,1]:
            box(x+sign*.792,y,.159,.102,1.676,.114,'石板')
            box(x,y+sign*.792,.16,1.511,.102,.115,'石板')
    for x,n in [(-111.856,4),(-100.52,9),(-91.453,9)]:
        lots.cycles(x,2.784,n,z=.128,density=.719)
    lots.cycles(-98.812,9.006,31,pi,z=.128,density=.574)
    lots.cycles(-98.968,11.825,29,0,z=.129,density=.692)
    for x,y,n in [(-98.943,7.581,21.769),(-98.923,10.771,21.799)]:
        box(x,y,.135,n,.052,.009,'白线')

def tenth():
    mat('薄荷板','78948c',.67)
    seed('学十楼')
    with place('学十楼 · 夏日广场南缘',way=299) as ob:
        ob['校准']='R938 第4页北五楼即学十楼。R000_023、R242_bg21 主段五层，东西翼按四层。P012、P013r、P014r、P014b 和 R363_014 核门廊与转角。'
        for i,(x,y,X,Y,n) in enumerate([(-210.803,-13.164,-179.723,2.331,4),(-180.954,-5.176,-114.659,9.712,5),
                       (-115.431,-10.003,-83.717,1.064,4)]):
            xc=(x+X)/2;yc=(y+Y)/2;w=X-x;d=Y-y
            H=.54+3.318*n
            base(xc,yc,.034,w,d,H+.166,'学十砖')
            tiles(xc,yc,w+1.174,d+1.241,H+.428,H+2.981,'屋瓦')
            if i==1:north10(xc,Y,w)
            elif i==2:
                westbay(xc,Y,pi,w,9,3.318,n,entry=6,courtyard=True)
                east_ledge(xc,Y,pi,w,2*w/9)
            else:westbay(xc,Y,pi,w,9,3.318,n,service=True)
            westbay(xc,y,0,w,19 if i==1 else 9,3.318,n,entry=4 if i==2 else None,top=i==1)
            if i==0:
                storefront(xc,Y)
                westbay(x,yc,-pi/2,d,4,3.318,n,corner=True)
                westbay(X,-9.272,pi/2,7.592,2,3.318,n,corner=True)
                # Small balconies at the end nearest the conference centre.
                for j in range(3):
                    h=3.794+3.318*j
                    slab(x-.691,yc,h,1.643,3.547,.233,'裸砼')
                    box(x-1.455,yc,h+.468,.172,3.583,.969,'石灰')
                    for s in (-1,1):box(x-.729,yc+1.683*s,h+.477,1.489,.142,.951,'石灰')
            if i==2:
                westbay(X,yc,pi/2,d,3,3.318,n,corner=True)
                westbay(x,-7.526,-pi/2,4.425,1,3.318,n,corner=True)
            if i==1:
                westbay(x,6.055,-pi/2,7.202,2,3.318,n,corner=True)
                westbay(X,5.521,pi/2,8.095,2,3.318,n,corner=True)
                for q in [-173.217,-127.274]:
                    base(q,yc,H+1.352,.631,.796,2.061,'旧红砖')
                    slab(q,yc,H+3.532,.767,.919,.133,'石板')
            flush('学十楼 · '+('西翼','主楼','东翼')[i])
    with place('学十楼 · 停车带'):
        for x,y,w,d in [(-195.638,6.704,33.771,8.79),(-147.556,10.671,67.196,2.253),(-98.59,5.897,32.674,9.714)]:
            slab(x,y,.127,w,d,.146,'通砖')
        for x,y,w,d in [(-148.033,-13.46,59.898,16.508),(-196.24,-17.477,38.395,8.513),(-98.521,-16.257,36.226,12.538)]:
            slab(x,y,.116,w,d,.131,'通砖')
        flush('学十楼 · 宿舍周边铺地')
        slab(-147.705,12.787,.128,65.952,2.499,.161,'通砖')
        lots.cycles(-150.841,11.675,19,0,z=.13,density=.818)
        lots.cycles(-139.104,11.787,6,0,z=.13,density=.657)
        box(-150.831,12.918,.132,13.182,.061,.007,'白线')
        for sign in [-1,1]:box(-150.831+6.581*sign,11.799,.132,.061,2.281,.007,'白线')
        booth()
        flush('夏日广场南 · 不锈钢立亭')
        east_apron()
        flush('学十楼东翼 · 六个树池和两段公告栏')
        lots.cycles(-197.991,9.448,13,0,z=.13,ratio=.45,density=.63)
        lots.parking(-147.48,-9.285,19,0,z=.119,p=.603)
        lots.parking(-168.6,-17.337,6,pi,z=.12)
        lots.cycles(-198.874,-15.401,26,pi,z=.12)
        lots.cycles(-100.782,-17.553,32,pi,z=.12)
        flush('学十楼 · 通铺步道')
    collection('06 · 植物/学十楼')
    for i in range(12):
        x=-205.919+10.455*i
        tree(choice(['白蜡','悬铃木','国槐']),x,u(-20.833,-18.932) if x<-181 or x>-114 else -15.179,u(7.65,10.07),.881,.118)
    # R363 records two in the northwest between 2020 and April 2022.
    # R363_008–016: six in the northeast in April 2022. The individual
    # positions and growth since planting are estimated from the apron.
    for x in (-209.716,-202.768):
        tree('银杏',x,7.82,u(5.471,6.727),.89,.164)
    tree('国槐',-196.677,6.221,u(8.29,11.47),.911,.127)
    with place('北五楼 · 东北侧六株银杏') as ob:
        ob['依据']='R363_008 至 R363_016 植树报道。六株、栽植区域有出处，树距、树冠、2026 年生长量及车位按场地估计。'
        for x,y,h in GINKGO10:tree('银杏',x,y,h,.827,.161)

def build():
    factory();seed('学九学十')
    grid('学九砖','bc7761','bf7760','cf9984',.082,.241,.007,.71,.5,True)
    grid('学十砖','bc7056','a8573f','b98168',.078,.241,.008,.71,.5,True)
    collection('07 · 学生公寓/学九楼')
    ninth()
    collection('07 · 学生公寓/学十楼')
    tenth()
