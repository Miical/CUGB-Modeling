"""地大体育馆和磊园。P003/004、007、008、122 的两侧分层入口，R016_002、WMC14 的曲面和板缝。"""
from craft import *
from library import initialize
from materials import mat,grid,new
from lighting import practical
import park as pp
from botany import tree
from understory import hedge,shrub,meadow,border,boulder

S,N=-98.57,-47.94
CEN=(S+N)/2
BAY=(N-S)/6

def bezier(ctrl,n):
    path=[]
    for j in range(n+1):
        t=j/n;r=1-t
        path.append(tuple(r**3*a+3*r*r*t*b+3*r*t*t*c+t*t*t*d for a,b,c,d in zip(*ctrl)))
    return path

def pt(xz,y):return (xz[0],y,xz[1])

def sweep(section,y,w):
    # Joined mitres at the shoulder. xz normal points outside the shell.
    v=[];f=[]
    for i,(x,z) in enumerate(section):
        x0,z0=section[max(i-1,0)];x1,z1=section[min(i+1,len(section)-1)]
        d=hypot(x1-x0,z1-z0)
        u=(z1-z0)/d;q=(x0-x1)/d
        # Taper into the sheet of the roof, retaining a small standing seam.
        t=min(max((-x-105.71)/2.6,0),1) if z>18 else 0
        for k,h in ((-.091,-1),(mix(.362,.045,t),-1),(mix(.362,.045,t),1),(-.091,1)):
            v.append((x+k*u,y+mix(w,.152,t)*h/2,z+k*q))
        if i:f.extend(bridge(4,True,4*(i-1)))
    mesh(v,[(3,2,1,0)]+f+[tuple(range(len(v)-4,len(v)))],'拉丝肋')

def siding():
    # R820_013: fine horizontal corrugations between the much more visible
    # panel joints. Suppress sub-pixel bump at the two distant film cameras.
    grid('金属板','aeb4b6','b9bdc0','777e80',.956,1.967,.011,.44,vertical=True)
    nt=mats['金属板'].node_tree;wire=nt.links.new
    n=nt.nodes.get('Principled BSDF').inputs['Normal']
    original=n.links[0].from_socket
    pos=new(nt,'NewGeometry',-1210,-497)
    wave=new(nt,'TexWave',-991,-495,'薄波纹铝板')
    wave.wave_type='BANDS';wave.bands_direction='Z'
    wave.inputs['Scale'].default_value=tau/(20*(.956/14))
    wire(pos.outputs['Position'],wave.inputs['Vector'])
    cam=new(nt,'CameraData',-991,-863)
    fade=new(nt,'MapRange',-732,-757,'远景降纹')
    for k,v in [('From Min',7.39),('From Max',28.63),('To Min',.957),('To Max',0)]:
        fade.inputs[k].default_value=v
    fade.clamp=True
    wire(cam.outputs['View Distance'],fade.inputs[0])
    bump=new(nt,'Bump',-426,-559)
    bump.inputs['Distance'].default_value=.00804
    wire(wave.outputs['Fac'],bump.inputs['Height'])
    wire(original,bump.inputs['Normal'])
    wire(fade.outputs[0],bump.inputs['Strength'])
    wire(bump.outputs['Normal'],n)

def hall():
    siding()
    mat('体育馆外窗','838f93',.026,.845,spec=.58,coat=.183)
    mat('拉丝肋','c5c8c4',.362,.431,grain=(12,.081,.002))
    mat('体育馆黑石','3b3438',.324,.18,grain=(2.3,.557,.001))
    mat('遮阳帘','d2d3cc',.411,.439,grain=(16,.088,.002))
    mat('弧檐底','665850',.397,.32)
    # P007 玻璃上缘在 z≈12.3，板条随后转入弧顶。幕墙和天棚顺接。
    incline=[(-104.31,.087),(-102.994,3.65),(-102.653,4.571),(-102.143,5.97),
             (-101.493,7.896),(-100.91,9.822),(-100.47,11.748),(-100.361,12.287)]
    cap=bezier([incline[-1],(-99.52,16.792),(-100.743,19.952),(-106.098,21.396)],41)
    dome=bezier([cap[-1],(-127.531,27.881),(-149.412,26.04),(-171.245,20.791)],56)
    end=bezier([dome[-1],(-174.754,19.824),(-174.168,8.768),(-173.927,.067)],16)
    profile=incline+cap[1:]+dome[1:]+end[1:]
    for s,y in ((-1,S),(1,N)):
        panel=[pt(xz,y) for xz in profile]
        face(panel[::-1] if s>0 else panel,'金属板')
        for j in range(1,28):
            z=j*.956
            xx=[mix(a,b,(z-c)/(d-c)) for (a,c),(b,d) in zip(profile,profile[1:]) if min(c,d)<z<=max(c,d)]
            if len(xx)==2:box(sum(xx)/2,y+.009*s,z,abs(xx[0]-xx[1]),.031,.028,'铅灰')
        # Southern grilles are not discernible; model the two staggered banks on the north.
    for x,lo in ((-105.735,12),(-111.628,11)):
        for k in range(3):grille(x,N+.019,(lo+.5+k)*.956,1.759,.862,12,'铅灰',pi)
    for sub,m in ((cap,'深铝'),(dome,'白钢顶'),(end,'金属板')):
        mesh([pt(p,y) for p in sub for y in (S,N)],
             [(j,j+1,j+3,j+2) for j in range(0,2*len(sub)-2,2)],m,True)
    # Spanwise slats, turned across the shoulder. Separate oblique blades and a shaded backing.
    for (x,z),(x1,z1) in zip(cap,cap[1:]):
        dx=x1-x;dz=z1-z;d=hypot(dx,dz)
        a=(x-.08*dx+.189*dz/d,z-.08*dz-.189*dx/d)
        b=(x1+.011*dz/d,z1-.011*dx/d)
        bar(pt(a,CEN),pt(b,CEN),N-S,.047,'遮阳帘')
        bar((a[0],S,a[1]),(a[0],N,a[1]),.051,.057,'铝边')
    for j in range(7):
        y=S+j*BAY
        sweep(profile[:len(incline)+len(cap)+len(dome)-2],y,.898 if j in (0,6) else .713)
    flush('体育馆 · 金属端面、折转百叶与七道弧肋')
    # Full-height flanking bays, four bronze spandrels and an inset entry behind the ribs.
    for j in range(6):
        lo=S+j*BAY;hi=lo+BAY;yy=(lo+hi)/2
        inner=0<j<5
        for k in range(1,len(incline)-1):
            a,b=incline[k:k+2]
            quad(pt(a,lo),pt(a,hi),pt(b,hi),pt(b,lo),'弧檐底' if k==1 and inner else '体育馆外窗')
            x,z=a
            box(x+.016,yy,z,.064,BAY,.033,'铝边' if k==2 and inner else '深铝')
            if k==1 and inner:continue
            for t in (.197,.5,.803):
                y=mix(lo,hi,t)
                bar((x+.006,y,z),(b[0]+.006,y,b[1]),.029,.035,'深铝')
                if k in (3,4,5):
                    for t in (-.094,.094):
                        for v in (-.102,.102):
                            xx=x+t*(b[0]-x)/(b[1]-z)
                            rod((xx-.023,y+v,z+t),(xx+.043,y+v,z+t),.029,'亮钢',7)
        box(-104.657,yy,3.583,3.386,BAY,.152,'铅灰')
        box(-102.972,yy,3.612,.14,BAY,.098,'铝边')
        box(-106.183,yy,1.872,.206,BAY,3.609,'玻2')
        for t in range(4):
            y=lo+t*BAY/4
            box(-106.066,y,1.828,.062,.043,3.39,'深铝')
            if inner:pole(-103.526,y+.645,3.49,.039,.067,'冷灯',9)
        box(-106.042,yy,2.931,.113,BAY,.091,'深铝')
        if j in (2,3):
            y=CEN+(j-2.5)*5.96
            door(-106.121,y,.383,3.594,2.577,pi/2,4,frame='拉丝钢')
            practical('体育馆入口',(-103.171,y,3.29),137,aim=(-102.701,y,.81))
        else:
            box(-106.058,yy,.27,.17,BAY,.314,'铅灰')
    for s,y in ((-1,S),(1,N)):
        face([(-106.282,y,.078),pt(incline[0],y),pt(incline[1],y),(-106.282,y,3.65)][::(-s)],'金属板')
    for i in range(2):
        slab(-105.365-.159*i,CEN,.255+.128*i,2.071-.318*i,10.254,.138,'花岗灰')
    flush('体育馆 · 外倾点驳玻璃、收进的一层双组门和低檐')
    north_stair();south_stair();sidewings()

def north_stair():
    # P003、004、R016_002；R790 的二层东北角入口。中间不锈钢扶手，外侧实斜墙。
    y=-45.087;w=5.693;x=-105.763;dz=(4.826-.128)/30
    for j in range(2):
        z=.128+15*j*dz
        for i in range(15):
            base(x-(i+.5)*.304,y,.084,.304,w,z+(i+1)*dz-.084,'花岗灰')
            box(x-i*.304-.012,y,z+(i+1)*dz-.024,.055,w-.182,.036,'石板')
        L=.304*15
        for t in (.214,.906):
            rod((x,y,z+t),(x-L,y,z+t+15*dz),.031 if t>.7 else .017,'亮钢',9)
        for i in range(15):
            pole(x-(i+.394)*.304,y,z+(i+.32)*dz,.947,.019,'拉丝钢',7)
        Y=y+w/2
        # The broad sloping side carries a dark stone inset under a bright folded cap.
        for p in (Y-.196,Y+.21):
            face([(x,p,.069),(x-L,p,.071),(x-L,p,z+15*dz+.912),(x,p,z+.917)],'灰挂板')
        box(x,Y,z/2+.465,.085,.42,z+.836,'金属板')
        bar((x+.041,Y,z+.914),(x-L,Y,z+15*dz+.914),.459,.132,'铝边')
        x-=L
        if j==0:
            base(x-.675,y,.075,1.35,w,2.477-.075,'花岗灰')
            for t in (.214,.906):rod((x,y,2.477+t),(x-1.35,y,2.477+t),.028,'亮钢',9)
            for i in range(4):pole(x-.164-.296*i,y,2.453,.945,.021,'拉丝钢',7)
            base(x-.675,Y,.075,1.35,.431,3.317,'金属板')
            box(x-.675,Y,3.395,1.35,.459,.111,'铝边')
            x-=1.35
        else:
            rod((x,y,5.732),(x-.411,y,5.732),.031,'亮钢',9)
            pole(x-.397,y,4.789,.952,.029,'亮钢',8)
    base(-117.857,y,.079,3.278,w,4.747,'花岗灰')
    face([(-106.484,Y+.224,.124),(-114.56,Y+.224,.124),(-114.56,Y+.224,4.189),(-106.484,Y+.224,.496)],'体育馆黑石')
    base(-117.812,Y,.079,3.216,.437,5.618,'金属板')
    # Two flanking dark glass panes and a transom above the door.
    base(-119.292,y,4.815,.293,w,7.255,'体育馆外窗')
    for i in (-1,0,1):box(-119.128,y+i*1.808,9.789,.061,.051,4.081,'铅灰')
    door(-119.129,y,4.826,3.778,2.593,pi/2,4,frame='拉丝钢')
    box(-119.048,y,7.695,.169,4.201,.51,'深铝')
    text('入 口',-118.954,y,7.694,1.176,.424,'白字',pi/2,depth=.016)
    box(-117.803,-42.119,8.742,3.375,1.041,6.635,'金属板')
    box(-117.84,-44.829,12.068,3.556,6.49,1.032,'金属板')
    for j in (-1,0,1):pole(-117.179,y+j*1.68,11.531,.048,.119,'冷灯',10)
    practical('体育馆 · 东北二层',(-117.933,y,10.811),163,aim=(-116.874,y,5.17))
    flush('体育馆 · 东北角实墙双跑梯和二层入口')

def south_stair():
    # P122. Labels are retained only on the readable lower risers.
    y=-100.008;x=-99.941;z=.119
    for i in range(3):
        z+=.117
        base(x-.163,y,.074,.326,2.24,z-.074,'花岗灰')
        x-=.326
    colors=['229f99','3ebab2','67c4ce','9ad3df','d8d7ab','85b9dc','cd96a4','a494ce','5895db','90b596','d8ca9c','b5d04d','9cc1c6']
    seq=[0,1,1,2,2,3,3,4,4,4,5,5,6,6,7,7,7,8,8,8,9,9,10,10,11,12]
    labels=['下奥陶统','中奥陶统','上奥陶统','兰多维列统','温洛克统','罗德洛统','普里道利统','下泥盆统','中泥盆统','上泥盆统']
    for i,c in enumerate(colors):mat('地层色块'+str(i),c,.584)
    h=.154;d=.319;w=1.839
    for i,k in enumerate(seq):
        base(x-d/2,y,.074,d,w,z+h-.074,'花岗灰')
        base(x+.006,y,z,.018,w-.059,h-.012,'地层色块'+str(k))
        if i<len(labels):
            body=labels[i]
            text(body,x+.016,y+.64-.045*len(body),z+.071,.09*len(body),.084,'玄',pi/2,depth=.002,style='印',bevel=.0003)
        x-=d;z+=h
    base(x-1.152,y,.074,2.304,w+.084,z-.074,'花岗灰')
    for s in (-1,1):
        Y=y+s*.842
        p=x+26*d
        rod((p+.194,Y,.47+.944),(x,Y,z+.943),.029,'亮钢',9)
        rod((p+.194,Y,.47+.268),(x,Y,z+.267),.022,'不锈钢',7)
        for i in range(55):
            X=mix(p+.194,x,i/54)
            H=.47+(z-.47)*i/54
            pole(X,Y,H-.114,1.07,.019 if i%6==0 else .01,'不锈钢',7)
        if s==-1:
            for i in range(8):pole(x-.243*i,Y,z-.03,.973,.019,'不锈钢',7)
            rod((x,Y,z+.943),(x-1.807,Y,z+.943),.029,'亮钢',9)
    X=x-1.883
    base(X,y-.019,.071,.753,2.29,12.494,'金属板')
    box(X+.402,y,z+1.083,.114,.566,1.364,'弧檐底')
    text('CUGB',X+.465,y,z+1.623,.417,.108,'白字',pi/2,depth=.011)
    for i,ch in enumerate('创客空间'):text(ch,X+.465,y,z+1.42-i*.264,.231,.231,'白字',pi/2,depth=.011)
    base(-100.976,y+1.292,.086,.114,.519,2.631,'弧檐底')
    box(-100.913,y+1.291,.873,.023,.071,.693,'门铜')
    door(x-.852,-99.113,z,1.302,2.347,0,2,'深铝')
    base(x-.852,-98.817,.079,1.935,.622,z+2.73,'金属板')
    flush('体育馆 · 东南地层色阶梯、侧门与创客空间标识')

def sidewings():
    # North wall is clad above a long openwork glass band. The less visible south
    # wing uses the same structural cadence, with a shallower return to the lane.
    for s,near,end in ((1,-41.656,-119.209),(-1,-102.18,-111.202)):
        far=-173.893;x=(far+end)/2;w=end-far;b=w/5
        back=N-.3 if s>0 else S+.3
        a=pi if s>0 else 0
        base(x,(near+back)/2,.069,w,abs(near-back),12.474,'金属板')
        slab(x,near-.26*s,5.616,w,.915,.611,'体育馆黑石')
        for j in range(5):
            u=far+(j+.5)*b
            box(u,near+.068*s,8.611,b,.215,6.032,'体育馆外窗')
            for t in range(6):box(u+b*(t/6-.5),near+.174*s,8.613,.041,.067,6.039,'深铝')
            for t in range(3):box(u,near+.174*s,5.61+2.001*t,b,.067,.044,'深铝')
            for t in range(4):
                X=u+(t-1.5)*b/4
                window(X,near,3.454,b/4-.466,.799,a,'slit','深铝','玻4')
            box(u,near+.11*s,12.071,b,.417,1.026,'金属板')
            box(u,near+.139*s,.552,b,.306,.909,'体育馆黑石')
        for u in (far,end):box(u,near+.034*s,8.649,.762,.387,6.141,'金属板')
    flush('体育馆 · 北大厅高侧窗与南翼')

def culture():
    x=-200.024;y=-72.041;w=52.429;d=52.889
    base(x,y,0,w,d,15.64,'金属板')
    roof(x,y,15.706,w,d,1)
    for s in (-1,1):
        Y=y+s*d/2;a=pi if s==1 else 0
        for i in range(3):
            z=2.361+i*4.298
            for j in range(3):
                t=x+9.836*(j-2)
                window(t,Y,z,8.311,2.288,a,'band','铝窗')
                box(t,Y+s*.124,z-1.199,9.947,.44,.219,'白钢顶')
                if i==2 and j<2:
                    for k in range(7):box(t,Y+s*2.59,z-1.22+.514*k,9.876,.318,.102,'铝窗')
            if i:
                for t in (-188.655,-178.709):
                    window(t,Y,z+.092,7.711,.823,a,'slit','铝窗','体育馆外窗')
                    for k in (-1,0,1):box(t+k*1.91,Y+s*.088,z+.091,.059,.09,.804,'铝窗')
        # P008 from the sidewalk. Bright round pillars, an open pergola of
        # thin blades overhead, then two deep uprights at the recessed entrance.
        for i in range(6):
            t=-225.026+10.151*i
            if i<4:
                pole(t,Y+s*3.165,.053,15.951,.374,'亮钢',18)
                pole(t,Y+s*3.165,.068,.421,.461,'铅灰',14)
            else:base(t,Y+s*3.218,.083,1.069,1.095,15.986,'金属板')
            box(t,Y+s*1.857,15.927,.655,4.011,.506,'金属板')
        box(-200.025,Y+s*3.451,16.103,52.147,.754,.943,'金属板')
        for u in (-207.221,-183.828):
            box(u,Y+s*1.793,15.958,21.951,.152,.303,'铅灰')
        for k in range(94):
            t=-195.013+k*.231
            box(t,Y+s*1.726,15.944,.117,3.582,.238,'铝边')
        for v in [5.061,9.314,13.249]:
            box(-215.007,Y+s*2.889,v,20.111,.75,.449,'金属板')
            for t in (-225.026,-214.875,-204.724):box(t,Y+s*1.528,v,.66,3.099,.376,'金属板')
        for t in (-224.604,-219.92,-214.875,-209.802,-204.974):
            box(t,Y+s*2.693,9.116,.133,.194,8.395,'铝窗')
        for j in range(6):box(-214.885,Y+s*2.591,5.56+.629*j,20.413,.327,.107,'铝窗')
        # Clad entrance on the north, a restrained service frontage on the rear.
        if s>0:
            north_portal(Y)
        else:
            base(-184.246,Y-1.366,.064,22.042,3.115,5.893,'体育馆黑石')
            door(-180.893,Y-2.97,.135,4.803,3.19,a,4)
            for k in range(3):grille(-193.059+k*2.082,Y-2.939,2.969,1.672,2.212,12,'铅灰',a)
    for j in range(11):box(-226.356,y+4.756*(j-5),7.656,.257,.242,15.037,'金属板')
    for j in range(8):
        v=y+(j-3.5)*6.42
        for k in range(3):
            window(-226.251,v,2.484+4.318*k,5.326,2.09,-pi/2,'band','深铝')
        if j in (1,4,7):put(units['hvac1'],(-227.167,v,.255),-pi/2)
    flush('体育馆 · 游泳馆西翼与文体中心外挑明架')

def north_portal(Y):
    x=-179.158;half=4.221;f=-41.407;b=-44.48
    # Keep a real soffit and jamb return, with the glass doors set behind.
    for x0,x1 in ((-195.271,x-half),(x+half,-172.672)):
        base((x0+x1)/2,(f+Y)/2,.062,x1-x0,f-Y,6.121,'体育馆黑石')
    box(x,(f+Y)/2,5.094,half*2,f-Y,2.178,'体育馆黑石')
    box(x,(Y+b)/2,2.235,half*2,b-Y,4.431,'玻2')
    for k in (-1,1):
        box(x+k*(half-.379),b+.373,2.171,.604,.875,3.901,'铅灰')
        box(x+k*2.603,b+.038,2.191,.061,.071,3.931,'拉丝钢')
    box(x,b+.035,3.174,8.373,.078,.061,'深铝')
    door(x,b+.037,.418,4.917,2.736,pi,6,frame='拉丝钢')
    window(-186.161,f,2.317,.935,1.774,pi,'slit','铝边','玻3')
    box(-186.161,f+.074,3.785,.996,.171,.956,'海蓝')
    for i in range(2):
        slab(x,(f+b)/2-.141*i,.273+.145*i,8.441,3.412-.282*i,.164,'石板')
    for i in range(6):pole(x-3.368+1.342*i,f-.842,3.957,.091,.093,'冷灯',9)
    practical('体育馆 · 北门斗',(x,f-.421,3.766),242,aim=(x,f+1.596,0))
    # North ramp across the adjacent bay and its guard.
    box(-170.554,-42.049,5.389,4.342,1.486,1.621,'体育馆黑石')
    bar((-172.857,-40.564,.31),(-165.73,-40.564,.023),1.905,.207,'花岗灰')
    for y in (-41.419,-39.71):
        for h in (.591,.949):rod((-172.87,y,.31+h),(-165.78,y,.024+h),.024,'拉丝钢',8)
        for j in range(8):pole(-172.823+j,y,.267-.041*j,.996,.023,'不锈钢',7)

def build():
    initialize();pp.init();seed('体育馆')
    collection('04 · 体育运动/体育馆')
    with place('体育馆 · 综合游泳馆',way=228) as main:
        main['参考']='建设处654575，R016_002、WMC14、R302_001、R790、R820_013、P003–004、007–008、122。东窗和北翼透视估算，西、南次立面简化。'
        hall()
        culture()
    crate()

def picket(x,y,X,Y):
    a=atan2(Y-y,X-x);d=hypot(X-x,Y-y);n=ceil(d/.147)
    for j in range(n+1):
        w=.076 if j%11 else .095;h=.332 if j%11 else .348
        box(*off(x,y,a,d*j/n,0),.103+h/2,w,.044,h,'木板',a)
        rod((*off(x,y,a,d*j/n,0),.102+h),(*off(x,y,a,d*j/n,0),.174+h),w*.52,'木板',4,.006,False)
    for z in (.184,.348):strip(x,y,X,Y,z,.044,.046,'木板')
def stonebench(x,y,z,a):
    for s in [-1,1]:boulder(*off(x,y,a,.697*s,0),z,.614,.591,.446,'河石',a)
    slab(x,y,z+.554,2.429,.689,.207,'门石',a)
def ball(x,y,z):
    pole(x,y,z,.103,.208,'花岗灰',12,.191)
    blob(x,y,z+.338,.328,.328,.328,'石板',16,10)

def lineguard(x,y,X,Y,z):
    a=atan2(Y-y,X-x);d=hypot(X-x,Y-y);n=ceil(d/.211)
    for j in range(n+1):
        p,q=off(x,y,a,d*j/n,0)
        if j%9==0 or j==n:
            pole(p,q,z,.511,.034,'铝边',7)
            box(p,q,z+.025,.145,.194,.05,'铅灰',a)
            pole(p,q,z+.398,.062,.035,'蓝线',7)
        else:pole(p,q,z+.129,.312,.012,'白铝',6)
    for t in (.139,.427):strip(x,y,X,Y,z+t,.029,.031,'白铝')

def crate():
    import lots
    collection('00 · 地形与街道/体育馆广场')
    with place('体育馆 · 停车区与通道'):
        slab(-166.053,-40.739,.128,125.95,14.992,.137,'院铺')
        slab(-94.244,-71.519,.127,25.102,76.51,.173,'院铺')
        slab(-230.36,-72.441,.123,11.82,77.522,.144,'院铺')
        slab(-166.071,-104.019,.118,136.393,11.649,.135,'石径')
        # Leave both stair approaches and the eastern middle entrance open.
        for s in (-1,1):
            y=CEN+15.106*s
            slab(-101.419,y,.203,3.037,19.312,.121,'门石')
            slab(-101.419,y,.21,2.957,19.232,.11,'种植土')
            picket(-99.837,y-9.653,-99.837,y+9.653)
            picket(-102.671,y-s*9.674,-99.837,y-s*9.674)
            for k in range(3):
                Y=y+7.783*(k-1)
                pole(-100.224,Y,.154,2.709,.036,'铝窗',8,.047)
                pole(-100.224,Y,2.837,.189,.092,'铅灰',8,.123)
                pole(-100.224,Y,3.021,.367,.121,'瓷白',9,.084)
                pole(-100.224,Y,3.384,.039,.089,'铝窗',9)
            lineguard(-99.672,CEN+s*5.299,-94.141,CEN+s*5.299,.126)
            for j in range(2):
                lots.parking(-96.911,CEN+s*(11.51+j*8.951),3,-pi/2,bay=2.538,d=5.179,z=.127,p=.899)
        for y in (-47.83,-56.991,-65.943,-80.577,-89.544,-97.712):
            slab(-94.936,y,.197,1.071,.981,.09,'石板')
            slab(-94.936,y,.201,.991,.901,.09,'种植土')
        for y,n in ((-49.541,5),(-65.629,6),(-83.373,6),(-98.628,5)):
            lots.parking(-85.029,y,n,pi/2,bay=2.498,d=5.01,z=.127,p=.867)
        for x in (-94.038,-87.896):
            for y,d in ((-55.483,24.862),(-91.018,24.667)):
                box(x,y,.132,.089,d,.004,'道黄')
        for x in (-104.214,-101.302,-98.39,-95.478,-87.101,-84.189):ball(x,-39.768,.127)
        for y in (-98.758,-101.362):ball(-98.725,y,.127)
        # Hatch on the paved forecourt, outside the carriageway of #302.
        x=-92.072;y=-36.451;w=8.427;d=5.742
        for s in (-1,1):
            box(x,y+s*d/2,.133,w,.129,.006,'道黄')
            box(x+s*w/2,y,.133,.129,d,.006,'道黄')
            for j in range(-3,4):
                t=j*1.826
                lo=max(-d/2,-w/2-t);hi=min(d/2,w/2-t)
                strip(x+t+lo,y+s*lo,x+t+hi,y+s*hi,.132+.001*s,.071,.005,'道黄')
        lots.parking(-229.927,-70.166,17,pi/2,z=.123,p=.535)
        lots.cycles(-192.183,-37.756,15,pi,z=.128)
        lots.cycles(-156.172,-37.393,19,pi,z=.128)
        lots.cycles(-222.134,-36.95,9,pi,z=.123)
        lots.cycles(-101.817,-102.654,3,pi/2,z=.127)
        # P122 路旁车辆只占墙边窄带，留出 #712 南侧沿线和通往后场的路。
        for X,n in ((-121.679,9),(-188.482,6)):
            for i in range(n):
                lots.parking(X-5.755*i,-103.964,1,-pi/2,bay=2.36,d=5.408,z=.118,p=.742,lines=False)
        # P008 on the northern pedestrian apron.
        for i in range(7):
            X=-184.673+1.793*i;Y=-35.327
            box(X,Y,.153,.289,.286,.052,'橡胶')
            pole(X,Y,.173,.416,.124,'橡胶',8,.037)
            for h in (.096,.282):pole(X,Y,.173+h,.069,.129-.209*h,'道黄',8,.114-.209*h)
        for X in (-185.746,-184.703,-173.49,-172.547):
            Y=-33.724
            pole(X,Y,.109,.498,.077,'拉丝钢',10)
            for h in (.274,.457):pole(X,Y,h,.069,.079,'道黄',10)
        lineguard(-165.76,-38.967,-172.341,-38.967,.128)
        flush('车位、石球、分隔栏与黄线网格')
        for s in (-1,1):
            y=CEN+15.106*s
            for x,h,t,m in [(-100.483,.847,1.059,'gold'),(-101.761,1.036,1.537,'green')]:
                hedge(x,y-9.532,x,y+9.532,h,t,.207,m)
            border(-101.769,y-9.431,-101.769,y+9.431,.658,.198,'粉',1.713)
        hedge(-108.231,-101.947,-103.561,-101.947,.961,1.297,.123,'green')
        for x,X,y in [(-163.748,-145.82,-40.514),(-141.832,-120.663,-40.501),(-221.111,-203.144,-40.814)]:
            hedge(x,y,X,y,.812,1.471,.124,'green')
        for y in (-47.83,-56.991,-65.943,-80.577,-89.544,-97.712):
            tree('悬铃木',-94.936,y,u(6.368,8.169),.871,.198)
        for y in (-57.044,-74.483,-91.272):
            tree('悬铃木',-87.139,y,u(7.983,10.471),.919,.124)
        for x in (-162.411,-155.292,-135.771,-123.092):
            tree('白蜡',x,-39.482,u(6.064,7.942),.67,.126)
    garden()

def garden():
    collection('05 · 四季广场与六园/磊园')
    seed('磊园')
    with place('磊园 · 林下石路与草坡'):
        slab(-54.247,-71.568,.102,54.778,76.208,.126,'草坪')
        slab(-54.353,-107.257,.147,56.72,5.338,.198,'院铺')
        grid('磊园 · 砖道','d7c098','aca89d','635846',.133,.247,.006,.747,.5,angle=1.548)
        pp.trail([(-72.731,-34.031),(-72.25,-57.22),(-71.355,-85.586),(-71.61,-107.296)],3.57,.157,'磊园 · 砖道')
        pp.trail([(-29.10,-74.73),(-42,-75.063),(-54.675,-75.822),(-62.722,-81.57),(-71.593,-84.631)],2.718,.148,'广场石')
        pp.trail([(-53.301,-36.61),(-58.073,-52.334),(-57.573,-66.51),(-54.277,-75.837)],2.333,.146)
        pp.trail([(-40.471,-38.061),(-40.842,-53.831),(-41.1,-74.761)],2.38,.146)
        for x,X in [(-81.537,-74.673),(-70.928,-56.597),(-51.357,-41.78)]:
            picket(x,-37.62,X,-37.62)
        for i in [-74.637,-70.911]:picket(i,-37.611,i,-55.336)
        picket(-81.473,-37.611,-81.473,-56.239)
        picket(-74.62,-55.311,-81.47,-56.257)
        import leiyuan
        leiyuan.garden()
        # The secondary stones and plantings have their own stream.
        seed('磊园 · 园内')
        for x,y,w,d,h in [(-76.952,-52.434,2.301,1.673,1.579),
                           (-67.317,-69.066,2.208,1.832,1.911),(-45.682,-71.127,2.692,2.633,2.157),
                           (-61.191,-83.274,1.663,1.52,1.183),(-51.614,-90.569,2.993,1.713,1.424)]:
            boulder(x,y,.119,w,d,h,'斑石',u(0,pi),19)
        for i in range(4):
            x=-50.722+2.053*i
            box(x,-94.869,.179,1.827,15.269,.115,'种植土')
            for k in (-1,1):
                box(x+.962*k,-94.841,.212,.091,15.345,.155,'门石')
                for t in (-1,1):box(x,-94.869+7.632*t,.179,1.943,.093,.169,'水泥')
        for j in range(3):
            pp.seat(-42.697,-46.723-j*7.417,.131,pi/2,2.752,True)
            stonebench(-63.115,-67.242-j*3.458,.121,pi/2)
        for x,y,a in [(-66.673,-76.99,.56),(-48.504,-77.379,pi),(-38.191,-72.277,0),(-79.432,-77.511,pi/2),(-48.17,-36.267,0)]:
            pp.seat(x,y,.123,a,2.638,True)
        for x,y in [(-68.409,-43.41),(-76.125,-63.33),(-37.61,-59.269),(-43.486,-85.214)]:
            pp.beacon(x,y)
        flush('磊园 · 景石、石凳、苗圃、木栅与双球灯')
        pp.jamb('磊园',-64.832,-38.722,pi)
        pp.stoneword('磊园',-68.23,-46.226,.111,-1.83,1.138)
        for x,y in [(-78.271,-62.267),(-78.224,-89.267),(-65.138,-53.557),(-65.794,-60.233),(-68.25,-98.712),
                   (-55.54,-84.369),(-51.463,-66.25),(-49.047,-45.622),(-47.504,-55.108),(-36.342,-61.786),
                   (-35.49,-49.062),(-37.496,-97.538),(-60.541,-96.627)]:
            tree(choice(['国槐','悬铃木','白蜡','银杏']),x,y,u(9.97,15.455),u(.923,1.118),.096)
        for k in range(4):
            x=-50.722+2.053*k
            for batch in range(3):
                meadow(x,-89.948-batch*4.963,1.642,4.689,u(.311,.816),.243,'草',.94)
        for x,y in [(-77,-69),(-67,-74),(-48,-50),(-61,-55),(-45,-49),(-62,-88),(-38,-84)]:
            for i in range(6):shrub(x+u(-2.74,2.53),y+u(-2.262,2.281),u(.423,.986),u(.724,1.336),.118,choice(['green','green','pine','gold']))
