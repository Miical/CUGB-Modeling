"""Staff housing. Numbers follow the published plan, not a cadastral boundary.
Repeated bays are constructed in local metres; individual AC units and roof
housings remain independent. P020/021 and R272_019 are useful for 眷29.
"""
from civic import *
import park
import campus as ca

def prepare():
    init();park.init()
    if '眷楼朱' in mats:return
    for key,c in [('眷楼朱','a65541'),('眷墙','d4bf96'),('眷粉','d3a07a'),('眷瓷','dadcd3'),
            ('眷米','ded0b6'),('眷红','ae4f42'),('西褐','ac846a'),('水泥沿','b8ae9e')]:
        mat(key,c,.752,grain=(4.315,.376,.0097))
    mat('楼号','204e73',.41,.124)
    mat('铁架','59636d',.472,.532)
    grid('眷楼砖','af604e','a84e3c','b78a69',.069,.226,.008,.794,.5,True)
    grid('眷楼硬山','a15a4e','8b4536','6f463b',.29,.214,.022,.728,.5)
    grid('旧步道','c1b4aa','b5a198','897469',.185,.32,.011,.735,.5)
def loc(j):
    x,y,w,d=extent(ways[j][2]);return x,y,w,d

def air(p,t,b,z,a,style=0):
    put(units['pipe' if R.random()<.261 else 'small'],(*p(t,b+.259),z),a,scale=.911 if not style else .844)

def entry(p,B,t,b,a,wide=1.67,footing=False):
    D=wide+.69
    z=platform(*p(t,b),a,D,3,1.128)
    if footing:
        # Residential steps can overhang the apron onto lower paving.
        # Keep the tread levels and cast a recessed plinth under the run.
        B(t,b+1.621,.033,D-.042,.983,.158,'花岗灰')
    door(*p(t,b+.04),z,wide,2.121,a,2,'铅灰')
    B(t,b+.865,z+2.247,D+.29,1.832,.184,'水泥沿')
    B(t,b+.662,z+2.152,.316,.167,.06,'暖灯')
    for q in [-1,1]:
        B(t+(wide/2+.236)*q,b+.132,z+1.122,.27,.411,2.28,'墙脚')
    B(t+.5*wide+.232,b+.351,2.38,.211,.036,.133,'楼号')

def home_number(no,x,y,a,z=4.16):
    p,B=frames(x,y,a)
    # The mounting plane can be up to 16 mm proud of the end wall.
    B(0,.034,z,1.013,.124,.664,'瓷白')
    B(0,.106,z,.938,.036,.589,'楼号')
    text(str(no),*p(0,.131),z,.679,.424,'白字',a,.009)

def downpipe(p,B,t,b,z,h,r,m,n):
    # Leave clearance behind rainwater pipes. Each floor has a wall tie
    # and a collar reaching round the existing run below the windows.
    x,y=p(t,b)
    pole(x,y,z,h,r,m)
    for j in range(n):
        k=z+(j+.308)*h/n
        B(t,(b-.021)*.5,k,.062,b+.021,.045,'铁架')
        pole(x,y,k-.026,.052,r+.009,'铁架')

def terrace(w,d,z,n,mat):
    roof(0,0,z,w,d,0)
    for k in [-1,1]:
        box(0,k*(d-.195)*.5,z+.376,w,.221,.808,mat)
        box(0,k*(d-.195)*.5,z+.8,w+.053,.309,.065,'水泥沿')
        box(k*(w-.205)*.5,0,z+.376,.219,d-.411,.808,mat)
        box(k*(w-.205)*.5,0,z+.8,.301,d-.527,.061,'水泥沿')
    # Parapets and exhaust stacks. Distances between lifts are taken from
    # repeated groups of windows, not from a structural plan.
    for i in range(n):
        x=((i+.5)/n-.5)*w
        h=2.839 if z>24 else 2.216
        base(x,.686,z,6.86,4.954,h,'灰粉刷')
        base(x,.686,z+h,7.167,5.268,.157,'水泥沿')
        box(x+.64,-1.841,z+1.02,.89,.157,2.05,'烟')
        for j in [-1,1]:grille(x+2.254*j,-1.801,z+h*.67,1.16,.72,8,'烟')
        for j in range(3):
            X=x+2.554*(j-1)
            base(X,1.417,z+h+.157,1.31,1.119,.71,'灰粉刷')
            base(X,1.417,z+h+.867,1.192,1.069,.238,'烟')
            base(X,1.417,z+h+1.105,1.49,1.262,.114,'铝边')
        for k in [-1,1]:
            base(x+w*.35/n*k,-d*.247,z,1.05,.821,1.522,mat)
            base(x+w*.35/n*k,-d*.247,z+1.522,1.161,.916,.082,'深铝')
    flush('排气道 · 楼梯间 · 屋顶')

def tall(j,no,name,n,g):
    X,Y,w,D=loc(j);d=D-2.294 if j==698 else D-1.955
    pitch=2.876;ground=.576;H=ground+pitch*n
    w-=.544
    a={698:-.0094,699:-.00367,700:.00672,701:.00689}[j]
    with place(name,X,Y+.256,a,way=j) as root:
        root['估计层数']=n
        base(0,0,-.28,w,d,H+.27,'眷楼砖')
        base(0,0,-.197,w+.098,d+.098,ground+.23,'墙脚')
        flush('红砖板楼')
        terrace(w,d,H,g,'眷楼朱')
        for sign in (-1,1):
            p,B=frames(w*.5*sign,0,sign*pi*.5)
            for k in [-1,1]:
                B(k*(d/2-.857),.073,H*.5,.457,.195,H,'眷楼朱')
                downpipe(p,B,k*(d/2-1.327),.121,.22,H,.073,'烟',n)
            for f in range(n):
                if f<n-1:B(0,.014,ground+(1+f)*pitch,d-.461,.044,.081,'西褐')
                if j!=698 or sign<0:
                    window(*p(-.189,.005),ground+(f+.61)*pitch,1.243,1.462,sign*pi*.5,detail=0)
            if sign==1:home_number(no,*p(-d*.246,.015),sign*pi*.5,4.939)
        flush('山墙 · 楼牌')
        # Balconies on south facade. Small irregularity in frames and A/C
        # makes individual alterations legible from the opposite rooftops.
        for rear in (False,True):
            az=pi if rear else 0
            p,B=frames(0,d*.5 if rear else -d*.5,az)
            count=10 if j==698 else 8
            bay=(w-.94)/(count*g)
            for group in range(g):
                center=(group+.5-g/2)*bay*count
                pat=([1,0,1,0,0,1,0,1,0,1] if count==10 else [1,1,0,1,1,0,1,1])
                if rear:pat=[0,1,0,1,0,0,1,0,1,0] if count==10 else [0,1,0,0,0,0,1,0]
                # The two central axes form a stair/lift bay on the rear.
                for k in range(count):
                    t=center+(k+.5-count/2)*bay
                    stair=rear and abs(k+.5-count/2)<1
                    if stair:
                        if k==count//2:
                            entry(p,B,center,.57,az,footing=True)
                            B(center,.231,H*.5,2*bay-.06,.672,H,'眷楼朱')
                            for f in range(1,n):
                                window(*p(center,.572),ground+(f+.135)*pitch,2.902,1.622,az,'band','灰白')
                        continue
                    thick=pat[k]
                    b=(.774 if rear else 1.254) if thick else .0
                    bw=bay-.133 if thick else bay*.69
                    if thick:
                        B(t,b*.496,H*.5,bw,b*1.01,H,'眷米' if rear else '眷瓷')
                        B(t,b*.49,H+.069,bw+.146,b+.128,.141,'铝窗')
                    else:
                        downpipe(p,B,t-bay*.424,.109,.178,H+.26,.072,'铝窗',n)
                    for f in range(n):
                        z=ground+f*pitch
                        if thick:
                            M=choice(['眷瓷','灰白','银灰','眷米','灰白'])
                            B(t,b+.011,z+.454,bw-.033,.067,1.147,M)
                            B(t,b+.075,z+1.035,bw+.092,.24,.08,'铝窗')
                            if R.random()<.033:
                                B(t,b+.034,z+1.937,bw-.158,.073,1.648,'玄')
                                B(t,b+.087,z+.973,bw-.09,.055,.214,'烟')
                            else:
                                window(*p(t,b+.01),z+1.917,bw-.149,1.689,az,'band',choice(['灰白','白铝','铝窗','灰白']))
                            if R.random()<.174:air(p,t+u(-.29,.29)*bw,b,z+.504,az)
                        else:
                            window(*p(t,0),z+1.796,bw,1.587,az,'band','灰白',detail=1 if not rear else 0)
                            B(t,.083,z+2.69,bw+.173,.215,.076,'水泥沿')
                            if R.random()<.609:air(p,t+u(-.241,.241)*bw,b,z+.584,az)
                flush(('北 · 单元门' if rear else '南 · 阳台')+' %d'%(group+1))
    slab(X,Y,.095,w+2.26,d+4.387,.159,'旧步道',a)
    flush(name+' · 散水')

def shed(x,y,w,a=0,d=2.633,m='赤陶',z=.094):
    p,B=frames(x,y,a);steps=max(2,ceil(w/4.43))
    h=z+2.462
    for s in [-1,1]:
        B(0,d*.5*s,h,w+.27,.091,.213,m)
        B(0,d*.416*s,h-.087,w,.081,.107,'铁架')
    B(0,0,h+.07,w+.068,d+.111,.056,'银灰')
    for j in range(steps+1):
        t=w*(j/steps-.5)
        for s in [-1,1]:
            pole(*p(t,s*d*.362),z,2.444,.061,m)
            bar((*p(t,s*d*.362),h-.531),(*p(t,s*d*.166),h-.124),.058,.058,m)
        B(t,0,h-.064,.108,d+.073,.186,'铁架')
    for j in range(int(w/.437)):
        B(.154+j*.437-w/2,0,h+.107,.072,d+.104,.043,'铝窗')
    lots.cycles(x,y,round(w/.679),a,z=z,ratio=.434,density=.816)

def yard():
    # Patches and log rounds are inspired by the community garden event.
    # The exact planting and racks within this block are inferred.
    for x,y,w,d in [(-343,152.889,88,6.31),(-341,119.06,87,3.29),(-341,99,86,3.21),(-342,74.998,87,3.261)]:
        slab(x,y,.112,w,d,.179,'旧步道')
    lots.parking(-332,152.886,12,pi,z=.113)
    shed(-376,153.84,16.57,z=.113,m='赤陶')
    shed(-321,118.98,24.57,pi,z=.113,m='赤陶')
    lots.cycles(-366,118.78,39,pi)
    lots.cycles(-325,99,34)
    lots.cycles(-351,74.92,32)
    spacing=.68
    for x,y,n in [(-345.061,141.606,6),(-345.061,127.593,4)]:
        w=n*3.716
        slab(x,y,.099,w+.32,5.8,.142,'种植土')
        for i in range(n+1):
            X=x+w*(i/n-.5)
            for j in range(13):
                xx=X+u(-.044,.044);yy=y+(j-6)*.422
                r=u(.141,.204)
                pole(xx,yy,.083,.087,r,'老木',10)
                pole(xx,yy,.165,.013,r*.922,'院砖',10)
            if i<n:
                for k in (-1,0,1):
                    box(X+1.858+spacing*k,y,.128,.646,4.739,.109,'种植土')
    flush('社区耕作园 · 车棚')
    for y,n in [(141.606,6),(127.593,4)]:
        for i in range(n):
            for k in (-1,1):
                park.meadow(-345.061+(i+.5-n/2)*3.716+k*spacing,y,.52,4.219,.44,.18,'草',density=.615)
    for x,y,dx,n in [(-381,147.72,7.59,11),(-371.67,127.66,7.29,2),(-319.93,127.96,6.72,3),(-387.26,137.2,6.72,4),(-318.9,139.3,6.36,3)]:
        for j in range(n):
            tree(choice(['国槐','白蜡','银杏','毛白杨']),x+dx*j,y+u(-.67,.67),u(8.63,14.736),lod=1)
    for j in range(17):
        x=-382+4.36*j
        if -365<x<-318:continue
        shrub(x,139.333+u(-1.227,1.176),u(.763,1.375),color=choice(['gold','green','red']))
    for x in [-351.18,-342.718,-334.826]:
        park.seat(x,135.043,.087,0,2.53,True)
    flush('树下座椅')
def build():
    seed('地大一社区');prepare()
    collection('09 · 社区与配套/东北片 · 眷29楼')
    tall(698,29,'眷29楼 · 高三楼',12,4)
    collection('09 · 社区与配套/西北片 · 眷25至27楼')
    for j,no,name,n,g in [(699,25,'眷25楼 · 高一楼',11,3),(700,26,'眷26楼 · 高二楼',11,3),(701,27,'眷27楼',5,3)]:
        tall(j,no,name,n,g)
    yard()
    old_shop_site()

def old_shop_site():
    """A01 places a 菜站 between no. 27 and the NW gate lane. See C145.
    Independent cross-check in 3D-GloBFP tile 2292 (row 409865).
    The height field is not a survey. A low envelope, bays and porch are
    inferred for the film. Do not assign a current operator or shop sign.
    """
    collection('09 · 社区与配套/西北片 · 眷25至27楼')
    w=8.294;d=15.744;h=3.973
    with place('眷27楼西侧 · 图载菜站位置示意',-391.966,84.321,.0102) as root:
        root['依据']='A01，R360，R281，R218 与 R945 的历史文字；3D-GloBFP 2292 行 409865。见 C145。'
        root['复核']='小屋的存续与用途待核。为避免压到现有道路，相对轮廓中心向东约 2.8 米、向南约 2.8 米；低层体量和立面为推估。'
        slab(0,0,h,w,d,h+.24,'眷墙')
        base(0,0,.062,w+.089,d+.089,.59,'墙脚')
        box(0,0,3.48,w+.096,d+.096,.161,'眷红')
        slab(-w*.5-.56,0,.146,1.337,d+.314,.179,'旧步道')
        flush('邻里小屋 · 基座与浅色外墙')
        slab(0,0,h+.144,w+.512,d+.514,.214,'水泥沿')
        slab(0,0,h+.161,w+.032,d+.033,.042,'铅灰')
        for s in (-1,1):
            base(s*(w*.5+.025),0,h+.111,.149,d+.095,.316,'灰粉刷')
            base(0,s*(d*.5+.025),h+.111,w+.201,.149,.316,'灰粉刷')
            box(s*(w*.5+.025),0,h+.45,.215,d+.167,.067,'铝边')
            box(0,s*(d*.5+.025),h+.45,w+.268,.215,.067,'铝边')
            pole(w*.5+.129,s*6.882,.16,3.94,.056,'烟',9)
        for k in range(6):
            box(0,(k-2.5)*2.395,h+.164,w-.19,.06,.011,'烟')
        for y in (-4.7,3.53):
            base(2.667,y,h+.146,.887,1.192,.55,'水泥沿')
            base(2.667,y,h+.696,.951,1.237,.117,'铝边')
            base(2.667,y,h+.813,.81,1.11,.148,'烟')
            base(2.667,y,h+.961,.949,1.263,.088,'铝边')
        flush('低屋脊 · 养护缝与排水')
        for s in [-1,1]:
            a=s*pi*.5
            p,B=frames(s*w*.5,0,a)
            for i in range(5):
                t=(i-2)*2.972
                if s<0 and i in (1,4):
                    door(*p(t,0),.151,1.782,2.536,a,2,'铝窗')
                    B(t,.493,2.951,2.687,1.224,.127,'深铝')
                    B(t,1.106,2.925,2.72,.06,.176,'眷红')
                    for z in (-1.041,1.041):
                        rod((*p(t+z,1.026),2.997),(*p(t+z,.009),3.41),.018,'铁架',7)
                    B(t,.421,.151,2.278,1.073,.055,'灰白')
                else:
                    window(*p(t,0),1.928 if s<0 else 2.304,2.256,1.736 if s<0 else .776,
                           a,style='band',frame='铝窗',glass=('玻2','玻4','玻3','亮0','玻5')[i])
            for x in (-2.102,2.102):
                window(x,s*d*.5,2.038,2.479,1.43,pi if s>0 else 0,frame='铝窗',glass='玻3')
        flush('街角 · 檐下与内院窗')
