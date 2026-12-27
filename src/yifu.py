"""逸夫实验楼 / 博物馆。8 层浅色石墙，退进的第 9 层，10–12 层灰色悬挑体量。"""
from school import frames
from craft import *
from library import initialize,curtain
from materials import mat,grid
from lighting import practical
from cliff import insignia
import park as pp
from botany import tree
from understory import shrub,grass,meadow,border,hedge,boulder

def labface(x,y,w,a,n,entry=False,annex=False):
    p,B=frames(x,y,a)
    B(0,0,16.962,w,.126,33.661,'实验楼挂板')
    B(0,.039,.681,w,.171,1.349,'石板')
    pitch=(w-1.126)/n
    for i in range(n):
        t=pitch*(i+.5-.5*n)
        for j in range(8):
            if j==0 and (entry and i==0 or annex):continue
            z=3.583 if j==0 else 7.839+3.86*(j-1)
            if entry and i==0:
                sizes=[(0,8.014)]
            elif not annex:
                sizes=[(-pitch*.284,1.997),(.027*pitch,1.386),(.33*pitch,.941)] if pitch>7.787 else [(-.27*pitch,1.551),(.233*pitch,1.23)]
            else:sizes=[(-1.714,1.789),(0,1.037),(1.649,1.103)] if i==0 else [(-1.538,1.419),(.746,1.211)]
            for offi,ww in sizes:
                q=t+offi
                h=(3.176 if j==0 else 2.761) if ww<4 else 2.416
                frame='银灰' if j<4 else '铝窗'
                glass=choice(['玻3','玻2','玻5','玻6','玻7','亮1'])
                if R.random()<.173:glass='雾玻'
                B(q,.123,z,ww+.237,.167,h+.29,'石灰')
                window(*p(q,.197),z,ww,h,a,'band' if ww>1.44 else 'slit',frame,glass,2)
                for s in (-1,1):
                    B(q+s*(ww+.215)/2,.267,z,.225,.478,h+.542,'实验楼挂板')
                B(q,.394,z+h/2+.09,ww+.359,.262,.227,'实验楼挂板')
                B(q,.406,z-h/2-.07,ww+.362,.289,.149,'石灰')
                if ww<4:
                    B(q,.332,z-.249*h,ww,.069,.061,'铝窗')
                    if j in [0,2] and ((i%2 and offi<0) or (not i%2 and offi>0)):
                        B(q,.365,z-h*.381,ww,.038,h*.224,'雾玻')
                else:
                    rail(*p(q-.494*ww,.472),*p(q+.494*ww,.472),z-1.232,.888,1.01,'不锈钢',8)
    # Recess and outer columns under the grey projecting floors.
    B(0,.12,33.372,w+.112,.349,.454,'实验楼挂板')
    B(0,-.39,35.467,w,1.076,3.64,'楼道')
    for i in range(n):
        t=pitch*(i+.5-.5*n)
        B(t,.193,35.446,pitch-.557,.142,2.649,'玻0')
        B(t,.316,35.23,pitch-.565,.086,1.382,'玄')
        B(t,.411,34.077,pitch-.21,.761,1.164,'实验楼挂板')
        if i<n-1:B(t+pitch*.5,.299,35.361,1.073,.932,3.843,'实验楼挂板')
        rail(*p(t-.437*pitch,.611),*p(t+.437*pitch,.611),34.624,.806,1.32,'深铝',4)
    B(-w*.5+.796,.381,35.501,1.66,.832,3.88,'实验楼挂板')
    B(w*.5-.621,.366,35.489,1.509,.831,3.89,'实验楼挂板')
    flush('实验楼 · 浅石立面与退台')
def museum_face(x,y,w,a,n,logo=None):
    p,B=frames(x,y,a)
    B(0,.177,43.398,w,.623,12.79,'山石灰')
    B(0,.207,37.14,w+.06,.775,.376,'山石灰')
    B(0,.257,49.77,w+.12,.662,.202,'铅灰')
    pitch=(w-1.175)/n
    for j in range(3):
        h=2.86
        for i in range(n):
            if logo and j>0 and (i>=n-4 if logo=='right' else i<4):continue
            t=pitch*(i+.5-.5*n);z=39.162+3.92*j
            m=choice(['玻3','蓝玻','玻4','玻5','亮2','玻0'])
            B(t,.514,z,1.002,.102,h+.143,'楼道')
            window(*p(t,.576),z,.841,h,a,'slit','铅灰',m,1)
            for h0 in [.611,-.918]:B(t,.667,z+h0,.901,.123,.049,'铝窗')
            for s in [-1,1]:
                B(t+s*.613,.647,z,.359,.401,h+.19,'山石灰')
            B(t,.675,z-1.644,1.496,.385,.427,'石板')
            B(t,.671,z+1.624,1.494,.393,.422,'山石灰')
    if logo:
        t=(w*.5-4.167)*(1 if logo=='right' else -1)
        B(t,.469,45.272,6.801,.37,6.998,'山石灰')
        # Recessed dark panel under two reliefs, separate vertical panes
        # visible around the edges in R302_001 (2025) and B0000 (2026).
        B(t,.657,45.262,6.561,.126,6.789,'楼道')
        for i in range(5):
            T=t+1.286*(i-2)
            for k in [-1,1]:
                B(T,.735,45.276+k*1.658,1.249,.061,3.258,'玻1' if i%3 else '玻3')
        for j in range(6):B(t+(j-2.5)*1.286,.769,45.276,.064,.11,6.682,'铅灰')
        for j in (-1,0,1):B(t,.771,45.276+3.317*j,6.493,.101,.079,'铅灰')
        for s in [-1,1]:
            B(t+s*1.286,.816,45.202,.173,.198,4.372,'铅灰')
        insignia(*p(t,1.068),45.275,a,3.035)
    flush('博物馆 · 灰色挂板与连续窄窗')
def flat_slice(p,B,t,z,w,h,a,glass=None,c=.0,half=False,shade=False):
    """Inset metal panels and individual returns on the stone grid."""
    glass=glass or choice(['玻2','玻3','玻5','玻6','玻4','玻0','亮0','雾玻'])
    B(t,c+.072,z,w+.096,.218,h+.134,'楼道')
    window(*p(t,c+.18),z,w,h,a,'plain','铝窗',glass)
    if w>1.16:B(t,c+.273,z,.043,.049,h-.098,'铝窗')
    for v in [-1,1]:
        B(t+v*(w/2+.057),c+.235,z,.111,.467,h+.212,'实验楼挂板')
    B(t,c+.209,z-h*.5-.047,w+.266,.534,.105,'旧檐')
    B(t,c+.225,z+h*.5+.049,w+.259,.495,.119,'实验楼挂板')
    B(t,c+.276,z+(-.153 if half else -.202)*h,w,.065,.064,'铝窗')
    if half:
        for i in range(1,10):
            B(t+w*(i/10-.5),c+.313,z-.362*h,.014,.021,h*.262,'银灰')
        B(t,c+.323,z-.235*h,w,.047,.043,'银灰')
    if shade:grille(*p(t,c+.311),z+h*.329,w-.052,h*.302,10,'铝窗',a)

def west_tower():
    # Negative t is northward. Pale high part visible in P094f and WMC18,
    # with two narrow columns of offset lights through to floor twelve.
    x=322.941;y=-46.771;a=-pi/2
    p,B=frames(x,y,a)
    B(-5.822,.113,24.86,9.227,.926,49.72,'实验楼挂板')
    B(-5.822,.163,.661,9.247,.89,1.283,'石板')
    B(4.493,-.056,16.836,11.426,.374,33.553,'实验楼挂板')
    B(4.493,-.007,.654,11.456,.42,1.284,'石板')
    for j in range(12):
        z=3.581 if j==0 else 7.64+(j-1)*3.881
        for i,t in enumerate([-6.371,-4.498]):
            # Staggered pane widths and alternating opening lights.
            big=(j+i)%2==0
            flat_slice(p,B,t+(.026 if big else -.13),z+(0 if i else .052),
                       1.327 if big else .784,2.764,a,c=.526,half=j<7,shade=not big and j in [4,8])
        if j<8:
            for i,t in enumerate([.24,5.827,7.815]):
                flat_slice(p,B,t,z,1.586 if not i else 1.072,2.714,a,c=.083,shade=i==0 and j in [1,6])
    # Ninth-storey shadow slot, one short pier and the larger opening.
    B(4.438,.094,33.332,11.337,.417,.496,'实验楼挂板')
    B(4.431,.064,35.446,11.443,.306,3.961,'楼道')
    for t in [.0,6.291]:
        B(t,.242,35.441,2.111 if t==0 else 6.953,.057,2.688,'玻0')
    for t,w in [(1.83,1.557),(9.669,1.387)]:B(t,.338,35.323,w,.837,4.116,'实验楼挂板')
    B(4.524,.38,34.119,11.477,.727,1.028,'实验楼挂板')
    grille(*p(.091,.445),31.008,1.507,2.426,14,'银灰',a)
    B(-5.808,-2.743,51.237,9.236,6.672,3.889,'实验楼挂板')
    B(-5.784,-2.776,53.251,9.451,7.019,.189,'铅灰')
    B(-5.784,-2.776,53.379,9.129,6.698,.096,'防水')
    B(-1.204,-2.813,51.25,.133,4.694,1.663,'楼道')
    for i in range(8):
        B(-1.193,-2.813,50.577+i*.182,.239,4.68,.082,'银灰')
    flush('实验楼 · 西端楼梯间与通长挂板')
    # Four tall windows per floor on the grey return (WMC18).
    museum_face(322.797,-51.36,11.423,a,4)

def north_elevation():
    # On P096f the service door faces the white-trunked poplars.
    # P096l shows tall windows interleaved with two stacks of small squares.
    y=-36.747
    a=pi
    p,B=frames(356.619,y,a)
    B(0,.039,16.832,66.896,.173,33.662,'实验楼挂板')
    B(0,.089,.681,66.951,.273,1.343,'石板')
    # Eastern bays follow the repeated rhythm. The subdued stair and light
    # panels on the western end follow the vertical hand count in P096.
    axes=[(326.38,.963),(328.858,.853),(332.369,1.223),
          (337.913,1.356),(342.864,.929),(349.21,.859)]
    for k in range(5):
        X=354.512+7.463*k
        axes.extend([(X,1.993),(X+2.409,.907),(X+4.492,1.725)])
    for i,(X,w) in enumerate(axes):
        t=356.619-X
        for j in range(8):
            z=3.428 if not j else 7.788+3.869*(j-1)
            if i in (4,5):
                if j==0 and i==4:continue
                flat_slice(p,B,t,z-.142,w,.911,a,c=.021,shade=not j%4)
                continue
            if i==3 and not j:continue
            flat_slice(p,B,t,z,w,2.813,a,c=.054,half=i<4 or not j,
                       shade=i in (1,2) and j in (1,2,5))
    X=337.913
    t=356.619-X
    # Opaque utility door with a top grille and a shallow canopy.
    B(t,.166,1.912,1.617,.321,2.792,'楼道')
    B(t,.341,1.861,1.449,.086,2.565,'旧木' if '旧木' in mats else '柚木')
    grille(*p(t,.397),2.561,1.239,.974,14,'铝窗',a)
    for k in range(9):B(t+(k-4)*.139,.49,2.561,.023,.042,.98,'银灰')
    B(t-.53,.436,1.694,.056,.15,.325,'亮钢')
    B(t,.68,3.273,1.917,1.432,.161,'铅灰')
    B(t,.739,3.178,.272,.209,.042,'冷灯')
    B(t,.686,.344,1.907,1.326,.543,'花岗灰')
    steps(X,y+1.342,.13,2.046,3,.287,.162,pi,'花岗灰',False)
    for i in range(9):
        x=363.857+2.079*i
        B(356.619-x,.596,.876,1.975,1.129,.147,'水泥')
        for s in [-1,1]:B(356.619-x+.715*s,.57,.462,.118,1.003,.873,'银灰')
        put(units['pipe'],(x,y+.706,1.455),pi,scale=1.512)
    B(0,.197,33.361,66.946,.437,.509,'实验楼挂板')
    B(0,.095,35.429,66.921,.351,3.681,'楼道')
    for i in range(8):
        t=(i-3.5)*8.248
        B(t,.244,35.437,7.381,.192,2.743,'玻0')
        B(t,.41,34.014,8.227,.731,1.079,'实验楼挂板')
        if i<7:B(t+4.124,.39,35.348,.921,.764,3.946,'实验楼挂板')
    for k in [-1,1]:B(32.873*k,.212,35.238,1.323,.929,4.065,'实验楼挂板')
    flush('实验楼 · 北面小门、回风百叶与空调台')

def plaque(x,y,z,w,h,brass=False):
    """Small lab signs. Lines below text legibility are tonal marks only."""
    box(x,y,z,w,.072,h,'门铜' if brass else '拉丝钢')
    box(x,y-.04,z,w-.019,.013,h-.025,'门铜' if brass else '银灰')
    for i in (-1,1):
        for k in (-1,1):rod((x+i*(w*.5-.028),y-.045,z+k*(h*.5-.032)),
                              (x+i*(w*.5-.028),y-.055,z+k*(h*.5-.032)),.009,'亮钢')
    for j,(shift,count) in enumerate([(0,13)] if brass else [(.168,13),(.039,7),(-.148,14),(-.267,9)]):
        for i in range(count):
            box(x+(i-(count-1)/2)*w*.059,y-.048,z+shift*h,w*.041,.005,h*(.049 if j<2 else .019),'深铝')

def annex_door(x,y):
    """P088b and P088r. The entrance sits below, not in, the exhibition storeys."""
    z=1.091
    slab(x,y-.461,z,13.818,1.532,1.115,'门石')
    steps(x,y-1.103,.131,12.743,6,.384,.16,stone='花岗灰',hand=False)
    Y=y-.693
    # Tall transom uninterrupted above the two inward leaves.
    box(x,Y+.138,3.195,4.882,.327,4.283,'深铝')
    box(x,Y-.042,3.197,4.741,.054,4.101,'隔光玻璃')
    for d in (-2.389,-1.151,1.151,2.389):
        box(x+d,Y-.108,3.193,.144,.161,4.229,'银灰')
    for h in (z+.069,z+2.604,z+4.159):
        box(x,Y-.104,h,4.791,.163,.121,'银灰')
    box(x,Y-.111,z+1.324,.169,.172,2.567,'银灰')
    for s in [-1,1]:
        box(x+s*.566,Y-.071,z+1.282,1.018,.062,2.416,'烟灰玻璃')
        for d in (.069,1.075):box(x+s*d,Y-.173,z+1.327,.062,.076,2.455,'铝边')
        for h in (.128,2.508):box(x+s*.568,Y-.173,z+h,1.116,.076,.072,'铝边')
    box(x+.071,Y-.217,z+1.185,.072,.046,.221,'不锈钢')
    rod((x+.071,Y-.216,z+1.22),(x+.071,Y-.311,z+1.22),.024,'亮钢',12)
    rod((x+.071,Y-.303,z+1.22),(x+.239,Y-.303,z+1.22),.02,'亮钢',12)
    box(x+.019,Y-.196,z+2.597,.59,.029,.081,'白钢顶')
    box(x-.094,Y-.212,z+2.597,.042,.009,.051,'深石')
    box(x+.094,Y-.212,z+2.597,.042,.009,.051,'深石')
    for s in [-1,1]:
        box(x+3.079*s,y-.659,3.171,1.286,.879,4.324,'实验楼挂板')
        box(x+s*6.664,y-1.812,.851,.476,3.436,1.468,'门石')
        # Fixed windows flank the doors, without horizontal muntins.
        X=x+s*5.146
        box(X,y-.367,3.213,2.917,.221,4.182,'深铝')
        box(X,y-.516,3.221,2.868,.114,4.083,'翠玻')
        for k in range(4):
            U=X+.926*(k-1.5)
            box(U,y-.639,3.196,.032,.152,4.049,'铝窗')
        for h in [1.196,5.219]:box(X,y-.713,h,2.933,.156,.136,'银灰')
        box(x+s*6.933,y-.595,3.143,.661,.925,4.288,'实验楼挂板')
        rail(X-1.391,y-.91,X+1.391,y-.91,1.104,.817,.914,'不锈钢',3)
    for h in (3.597,4.337):plaque(x-3.112,y-1.123,h,1.093,.658)
    plaque(x+3.094,y-1.123,3.243,.933,.611,True)
    box(x,y-.596,5.532,14.637,1.007,.476,'实验楼挂板')
    # I beams, bolted spiders, translucent panels with open joints.
    dz=.052
    def at(X,t,off=0):return (X,y-t,5.801+dz*t+off)
    def spider(X,t,sign):
        low=at(X,t,-.042)
        for d in [-1,1]:
            point=at(X+.154*d,t+.124*sign,.139)
            rod(low,point,.017,'不锈钢',8)
            pole(*point,.062,.014,'不锈钢',9)
            pole(point[0],point[1],point[2]+.057,.018,.044,'亮钢',11)
    for i in range(10):
        X=x+1.621*(i-4.5)
        box(X,y-.112,5.792,.257,.156,.399,'铝窗')
        for off,w,d in [(-.079,.038,.179),(.011,.132,.032),(-.163,.138,.026)]:
            bar(at(X,.112,off),at(X,4.176,off),w,d,'银灰')
        for j in range(4):
            t=1.274*j+.349
            if i<9:bar(at(X,t,-.065),at(X+1.621,t,-.065),.082,.104,'铝边')
            for sign in ([-1,1] if 0<j<3 else [1 if j==0 else -1]):
                if i in (0,9):
                    p=at(X+.154*(1 if i==0 else -1),t+.124*sign,.143)
                    rod(at(X,t,-.042),p,.017,'不锈钢',8)
                    pole(*p,.071,.032,'亮钢',9)
                else:spider(X,t,sign)
            if i<9 and j<3:
                glass=[at(X+u,t+v,.175) for u,v in [(.006,.006),(.006,1.268),(1.615,1.268),(1.615,.006)]]
                face(glass,'树脂篮板')
                for p,q in zip(glass,glass[1:]+[glass[0]]):bar(p,q,.008,.017,'铝窗')
    for d in [-3.241,0,3.241]:
        box(x+d,y-1.628,5.756,.342,.166,.044,'冷灯')
        practical('东翼 · 雨棚',(x+d,y-1.628,5.656),132,aim=(x+d,y-2.581,z),spread=131)
    flush('博物馆所在东翼 · 东南玻璃雨棚与入口')

def entries():
    # Main experiment-building entrance at the west end (panorama 090).
    x,y=328.41,-56.987;z=1.333
    steps(x,y-.747,.132,8.217,8,.369,.15,stone='花岗灰',hand=False)
    box(x,y-.517,.717,8.202,.731,1.233,'花岗灰')
    door(x,y-.117,z,8.151,3.491,0,6,frame='拉丝钢')
    for s in [-1,1]:
        box(x+s*4.597,y-.35,3.324,1.079,.74,6.633,'实验楼挂板')
        box(x+s*4.38,y-1.926,.802,.403,3.673,1.371,'干挂')
        for i in range(2):
            plaque(x+s*4.578,y-.753,3.773+.635*i,.937,.57,s<0 and i==1)
    # P090r/P090b. Paired plaques and a blue notice behind the entry glass.
    box(x+.794,y-.324,z+1.566,1.226,.035,1.832,'蓝玻')
    for i in range(6):
        t=x+(i-2.5)*1.3585
        box(t,y-.454,z+1.419,1.227,.021,.099,'白字')
        for k in [-1,1]:box(t+.381*k,y-.467,z+1.419,.054,.011,.064,'蓝灰')
    box(x,y-.324,5.687,8.63,.948,1.794,'实验楼挂板')
    text('逸夫实验楼',x,y-.866,5.687,5.675,.876,'字钛',0,.073,'印',spacing=1.376,bevel=.011)
    for i in range(7):box(x+(i-3)*1.054,y-.496,4.78,.243,.14,.043,'冷灯')
    practical('实验楼 · 入口',(x,y-1.157,4.546),337,aim=(x,y-2.581,z),spread=139)
    flush('实验楼 · 西南入口与不锈钢题字')
    annex_door(381.356,-75.29)
def build():
    import sport
    initialize();pp.init();sport.init();seed('逸夫实验楼')
    mat('雾玻','82a1aa',.27,.421,coat=.124)
    mat('字钛','b5aa95',.243,.841,glow=.093)
    grid('实验楼挂板','b6aba3','bcb2aa','928e85',.826,1.04,.012,.441,vertical=True)
    grid('山石灰','777474','807e7b','686667',.841,1.237,.017,.416,vertical=True)
    collection('02 · 教学与科研/逸夫实验楼与博物馆')
    with place('逸夫实验楼',way=301) as ob:
        ob.scale=(1.0,.976,.934)
        ob.location.y=-1.262
        ob['外观']='R302_001 东南航拍、B0000 仰视。两面窗前用程序近似 U 形校标与经纬仪图案，非官方图样。'
        ob['博物馆']='10–12 层。博物馆官网简介、校网景观页及全景088–090。'
        base(356.566,-46.79,0,66.741,19.932,36.984,'实验楼挂板')
        base(381.13,-66.066,0,17.531,18.396,36.975,'实验楼挂板')
        flush('逸夫实验楼 · 下部 L 形体量')
        for p in [(347.826,-56.814,49.307,0,6,True),(381.158,-75.234,17.871,0,2,False,True),
                  (372.309,-66.04,18.787,-pi/2,2),
                  (389.992,-55.98,38.503,pi/2,5)]:labface(*p)
        entries()
        # Darker, slightly cantilevered L on top.
        base(356.746,-46.76,36.943,67.811,20.667,12.312,'山石灰')
        base(381.18,-66.24,36.941,19.013,18.351,12.315,'山石灰')
        for p in [(347.24,-57.021,48.98,0,29),(381.126,-75.457,19.019,0,11,'right'),
                  (371.604,-66.226,18.573,-pi/2,10),
                  (390.61,-55.951,39.341,pi/2,22,'left'),(356.761,-36.392,67.895,pi,40)]:museum_face(*p)
        ob['侧墙']='WMC18、P094f 高出的西端楼梯间与顶层四列窗。北面 P096f、P096l，门和外机纵向排列依照片估算。'
        saved=R.getstate()
        west_tower()
        north_elevation()
        R.setstate(saved)
        roof(356.709,-46.77,49.325,67.684,20.566,1)
        roof(381.201,-66.166,49.331,18.683,18.382,1)
        base(363.377,-45.13,49.302,8.47,7.131,3.54,'瓷砖')
        slab(363.366,-45.124,53.131,8.833,7.491,.314,'白钢顶')
        for i in [-1,1]:
            grille(363.3+i*2.078,-48.698,51.35,1.763,1.33,10,'深铝')
            pole(363+i*1.141,-45.177,53.123,1.88,.196,'铝窗')
        for i in range(4):
            put(units['hvac2'],(330+i*3.812,-47.676,49.36),-pi/2)
            box(330+i*3.812,-47.698,49.472,3.206,4.763,.18,'石灰')
        for i in [-1,1]:box(335.534,-47.798+i*2.674,49.95,17.224,.538,.751,'不锈钢')
        flush('博物馆 · 机房、风阀与空调设备')
    grounds()
def grounds():
    collection('05 · 四季广场与六园/垚园与实验楼前庭')
    with place('垚园 · 厚土与地质'):
        slab(343.699,-61.981,.133,57.543,10.336,.169,'院铺')
        slab(369.349,-67.256,.129,6.295,18.764,.145,'石径')
        slab(380.145,-78.492,.131,23.461,9.283,.177,'院铺')
        slab(394.003,-56.248,.117,7.343,47.829,.138,'通砖')
        pp.trail([(377.372,-82.171),(372,-87.323),(363,-89.081),(355,-88.359),(344.447,-90.012),
                  (335.88,-89.326),(324.318,-85.325),(316,-84.348)],1.887,.145,'石径')
        pp.trail([(380,-82),(377,-93),(375,-101),(375,-116),(372.4,-133.427)],1.967,.141,'石径')
        pp.trail([(342.11,-66),(344,-78),(344.447,-90.012),(344.86,-102.86),(354.623,-114),(372.6,-121.121)],1.683,.148,'石径')
        box(352.646,-58.59,.344,36.436,2.561,.479,'实验楼挂板')
        slab(352.646,-58.591,.596,36.142,2.193,.082,'种植土')
        box(371.301,-65.84,.323,1.783,16.291,.498,'干挂')
        pole(335.734,-62.016,.134,.471,1.413,'门石',40,1.626)
        pole(335.734,-62.016,.598,.045,1.453,'种植土',40)
        for x,y in [(366.627,-85.838),(359.256,-90.823),(335.378,-90.978),(345.911,-74.047),(375.116,-111.852)]:
            pp.beacon(x,y,.085)
        pp.jamb('垚园',329.137,-98.861,-1.561)
        for i in range(19):
            x,y=circ(357.411,-99.532,u(2.23,9.461),u(0,tau))
            boulder(x,y,.058,u(1.426,3.269),u(1.09,2.241),u(.93,1.893),choice(['河石','斑岩','片麻岩','斑石']),u(0,6))
        for i,m in enumerate(['裸砼','种植土','赤陶','黄砂','深草']):
            arc(357.412,-99.548,.121,2.11+i*.918,.927,m,pi*.28,pi*1.6,49)
        for x,y,a in [(349.074,-87.683,pi),(376.64,-106.88,pi/2),(364.741,-90.702,.127)]:pp.seat(x,y,.127,a,2.65,True)
        flush('垚园 · 岩层小径、沉积岩与五色土')
    collection('06 · 植物/逸夫实验楼与垚园')
    tree('国槐',335.734,-62.016,13.71,.82,.589)
    for j in range(8):
        tree('白蜡',338.649+j*4.21,-58.516,u(6.19,8.174),.572,.549)
    border(334.921,-59.155,370.594,-59.155,.948,.553,'红',1.56)
    border(334.921,-58.412,370.594,-58.412,.928,.553,'粉',1.29)
    hedge(371.309,-60.249,371.309,-72.811,.58,1.04,.554)
    for x,y,k in [(325,-70,'垂柳'),(333.14,-81.31,'银杏'),(357.41,-73.18,'国槐'),(350,-77,'白蜡'),(364,-79,'国槐'),
                  (336,-95,'油松'),(347.61,-96.04,'雪松'),(369.68,-96.25,'油松'),(381.742,-96,'国槐'),(389.12,-88.614,'白蜡'),
                  (363,-114.657,'悬铃木'),(358.624,-107.313,'龙柏'),(324.841,-76.921,'白蜡'),(398.174,-67.46,'国槐'),
                  (318.521,-48.137,'白蜡'),(318.244,-56.9,'银杏'),(311.31,-49.33,'毛白杨')]:
        tree(k,x,y,u(8.48,14.3),u(.85,1.003),.058)
    for x,y in [(350,-83),(337,-79),(382,-93),(362,-97),(337,-101),(366,-108)]:
        for j in range(6):shrub(x+u(-2,2),y+u(-1.621,1.492),u(.673,1.327),u(.713,1.678),.123,choice(['gold','green','green','pine']))
        meadow(x,y,9.031,6.176,.619,.086,'草',.411)
