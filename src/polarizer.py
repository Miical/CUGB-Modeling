"""Editable, two magnifications of a petrographic teaching microscope.
Dimensions are visual estimates from R926_002, R926_007, R926_008.
The nameplate is generic, without a manufacturer's logo or copied artwork.
Body in its own local system, eyepieces lean out towards -y.
"""
from core import *
from opticslab import rbox
import labcam as loc
import core as C

enamel='岩教·活动臂'
metal='岩教·镀铬'
grey='岩教·冷银'
black='岩教·黑漆'
ebony='岩教·卷轴'
rubber='岩教·软胶'
iris='岩教·光阑'
gold='岩教·黄铜'
white='岩教·白纸'
navy='岩教·标识'
reg='岩教·笔画'
copper='岩教·琥珀'
glass='岩教·目镜'
back='岩教·透镜'
def cap(x,y,z,r,w,d,m):
    a,b=r+w*.5,r-w*.5
    lathe(x,y,[(z-d*.5,b),(z-d*.5,a),(z+d*.5,a),(z+d*.5,b),(z-d*.5,b)],m,N)
def numeral(x,y,z,h,t,m):
    seg={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgcde','7':'abc','8':'abcdefg','9':'abcdfg'}
    v=[(0,2),(1,2),(1,1),(1,0),(0,0),(0,1)]
    for j,k in enumerate(str(t)):
        for ch in seg[k]:
            i='abcdefg'.index(ch);p,q=(v[5],v[2]) if i==6 else (v[i],v[(i+1)%6])
            def f(a):
                return (x+(.552*(a[0]-.5)+.74*(j-.5*(len(str(t))-1)))*h,y+(a[1]-.5)*h,z)
            bar(f(p),f(q),.099*h,.023*h,m)

def foot(hero):
    for x in [-.059,.059]:
        for y in [-.078,.128]:
            pole(x,y,0,.005,.013,rubber,12)
    rbox(0,.033,.018,.157,.267,.029,.025,enamel,11 if hero else 4)
    rbox(0,.035,.034,.149,.253,.014,.022,enamel,8 if hero else 3)
    rbox(0,-.017,.042,.108,.16,.004,.013,ebony,8)
    # Profile of the upright is extruded in the lateral direction.
    shape=[(.052,.041),(.087,.091),(.095,.21),(.067,.27),(-.022,.275),(-.026,.309),
           (-.017,.316),(.107,.316),(.122,.314),(.13,.302),(.156,.143),(.166,.041),(.165,.013),(.06,.015)]
    p=[(q,y,z)for q in (-.058,.058) for y,z in shape]
    n=len(shape)
    mesh(p,[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[tuple(reversed(f))for f in bridge(n)],enamel)
    rbox(0,.073,.318,.114,.097,.004,.014,enamel)
    box(0,.166,.062,.077,.013,.107,ebony)
    box(0,.175,.065,.056,.006,.076,black)
    box(0,.179,.075,.026,.002,.024,'岩教·硫黄')
    box(0,.18,.07,.018,.0024,.013,black)
    box(0,.152,.175,.072,.002,.032,white)
    for k in range(4):
        box(-.008,.1535,.165+.006*k,.046,.0005,.0018,reg)
    for i in range(14 if hero else 9):
        x=.041*(2*i/(13 if hero else 8)-1)
        bar((x,.149,.205),(x,.139,.253),.0023,.004,rubber)
    # circular side details, calibration marks, switch and hinge pins
    for s in (-1,1):
        box(.0587*s,.085,.29,.0019,.057,.026,white)
        for i in range(3):box(.0598*s,.087,.283+i*.007,.0004,.041,.002,navy)
        box(.058*s,.138,.044,.003,.017,.023,ebony)
        box(.06*s,.138,.046,.003,.011,.014,reg)
        for y,z in ((.05,.298),(.108,.062),(.139,.093)):
            rod((s*.057,y,z),(s*.0596,y,z),.00286,metal,10)
        if hero:
            for i in range(13):
                box(.0594*s,.081-.00187*i,.31,.00062,.00079,.004,ebony)
    # Lamp casing and luminous field diaphragm
    for z,h,r,m in [(.043,.015,.041,ebony),(.0575,.0015,.041,grey),(.059,.003,.037,black),
                    (.062,.004,.03,iris),(.066,.0004,.02,'岩教·透射器')]:
        pole(0,0,z,h,r,m,N)
    box(0,-.073,.0448,.014,.011,.0013,white)
    box(0,-.084,.045,.012,.002,.0017,'岩教·细灯')
    rod((0,.17,.026),(.002,.194,.023),.007,rubber,10)
    path([(.002,.19,.023),(.008,.201,.019),(.016,.205,.011),(.02,.206,.002)],.0039,rubber,8)
    # Coarse/fine coaxial focusing knobs and gears
    rod((-.072,.061,.074),(.072,.061,.074),.031,black,N)
    for s in (-1,1):
        for a,b,r,m in [(.064,.07,.032,metal),(.07,.091,.032,rubber),(.091,.094,.028,black),
                        (.093,.107,.018,black),(.106,.108,.017,grey),(.108,.116,.016,ebony)]:
            rod((s*a,.061,.074),(s*b,.061,.074),r,m,N)
        if hero:
            for i,(u,v) in enumerate(circle(82)):
                y,z=.061+.032*u,.074+.032*v
                rod((s*.071,y,z),(s*.09,y,z),.00056,ebony,5)
            for i,(u,v) in enumerate(circle(48)):
                y,z=.061+.01802*u,.074+.01802*v
                rod((s*.097,y,z),(s*(.105 if i%4==0 else .101),y,z),.00029,white,4)
    for s in (-1,1):
        bar((.043*s,.075,.071),(.046*s,.025,.151),.02,.027,black)
        box(.047*s,.048,.152,.022,.079,.008,ebony)
    # Condenser, aperture and lower polarizer, set beneath the-stage opening.
    for z,h,r,r2,m in [(.093,.006,.034,.034,metal),(.099,.009,.041,.041,ebony),
                       (.108,.004,.04,.038,reg),(.112,.002,.04,.04,metal),(.114,.011,.035,.035,black),
                       (.125,.01,.034,.021,ebony),(.135,.004,.02,.019,grey),(.139,.023,.018,.016,black),
                       (.162,.002,.015,.015,metal),(.164,.003,.013,.012,'岩教·透射器')]:
        pole(0,0,z,h,r,m,N,r2)
    rod((.016,-.014,.12),(.064,-.045,.114),.0025,metal,9)
    rod((.056,-.04,.115),(.068,-.048,.114),.004,rubber,9)
    box(0,.042,.111,.064,.019,.026,ebony)
    rod((-.048,.041,.111),(.065,.041,.111),.009,black,16)
    # Fixed read head on the stage bearing; only the vernier turns.
    for z,w,d,r,m in [(.147,.025,.007,.041,black),(.152,.029,.004,.061,ebony),
                      (.156,.031,.006,.061,black),(.160,.028,.002,.06,grey)]:
        cap(0,0,z,r,w,d,m)
    cap(0,0,.1618,.068,.016,.002,ebony)
    for z,z2,r,s,m in [(0,.002,.0033,.0036,grey),(.002,.008,.0034,.0034,black)]:
        rod((.061+z,.036,.157),(.061+z2,.036,.157),r,m,10,s)

def rotor(hero):
    cap(0,0,.166,.048,.07,.0061,black)
    cap(0,0,.170,.048,.07,.0023,ebony)
    cap(0,0,.1713,.077,.0118,.00094,grey)
    cap(0,0,.1714,.0709,.00056,.00062,metal)
    cap(0,0,.17131,.0141,.0023,.00061,grey)
    cap(0,0,.17124,.0174,.00056,.00041,black)
    # Readable degree scale at the closest shot. Every fifth line is longer.
    if hero:
        for i,(a,b) in enumerate(circle(360)):
            p=.0767 if i%10==0 else .078 if i%5==0 else .0798
            strip(a*p,b*p,a*.0826,b*.0826,.171838,.000235 if i%5 else .000356,.000065,black)
            if i%10==0:
                k=len(C.verts);numeral(0,-.07446,.171854,.00213,i,black)
                C.verts[k:]=[(x*(-b)-y*a,x*a-y*b,z) for x,y,z in C.verts[k:]]
    for s in (-1,1):
        pole(s*.054,.034,.17,.007,.0042,metal,16)
        pole(s*.054,.034,.177,.0013,.0039,grey,12)
        box(s*.054,.034,.1782,.005,.00087,.00043,black)
        bar((s*.054,.033,.1754),(s*.044,.022,.1757),.007,.0014,metal)
        bar((s*.044,.022,.1757),(s*.031,.001,.1727),.0029,.0014,metal)
        bar((s*.031,.001,.1727),(s*.0305,-.001,.1736),.0024,.0014,grey)
    # Blank slide, ground thin section, cover slip and inventory slip.
    box(0,0,.17185,.0762,.0258,.00114,'岩教·载玻片')
    for j in range(2):
        for s in (-1,1):
            box(0,.0129*s,.17152+j*.00075,.0762,.00017,.000266,grey)
    box(.0006,.0002,.172516,.033,.021,.00017,'岩教·样品')
    if hero:
        a=R.getstate();seed('晶粒')
        for i in range(227):
            x,y=u(-.015,.016),u(-.0094,.0094);w=u(.00018,.00158)
            face([(x+w*cos(q*1.2566+i),y+w*.56*sin(q*1.2566+i),.17261+i*.0000005)for q in range(5)],
                choice(['岩教·淡紫','岩教·杏黄','岩教·绿泥','岩教·透镜','岩教·透射器','岩教·琥珀']))
        R.setstate(a)
    box(0,0,.172858,.0371,.0225,.00014,'岩教·载玻片')
    box(-.0261,.00016,.17255,.01296,.019,.00021,white)
    numeral(-.025,.00017,.17274,.0031,17,navy)

def head(hero):
    # Revolving objective nosepiece. Optical centre of active barrel is
    # (0,0); all the other barrels point away from the slide.
    for z,h,r,m in [(.242,.012,.038,black),(.254,.006,.041,grey),(.26,.014,.044,ebony)]:
        pole(0,.028,z,h,r,m,N)
    for i in range(4):
        a=tau*i/4
        h,k=sin(a),-cos(a)
        b=V((.027*h,.028+.028*k,.249))
        d=V((h*.336,(1+k)*.353,-1.)).normalized()
        l=(1.,.847,.669,.938)[i]
        for z,e,r,r2,m in [(0,.012,.0122,.0131,ebony),(.012,.014,.0126,.0126,metal),
                      (.014,.024,.0124,.0124,black),(.024,.027,.0123,.0123,grey),
                      (.027,.031,.0119,.0119,['岩教·硫黄','岩教·红圈','岩教·蓝圈',white][i]),
                      (.031,.044,.0118,.0118,metal),(.044,.048,.0117,.0117,grey),
                      (.048,.049,.0116,.0116,black),(.049,.054,.0116,.01,metal),
                      (.054,.063,.01,.0056,ebony),(.063,.065,.0057,.0057,grey),
                      (.065,.0655,.0041,.0041,'岩教·透射器' if i==0 else glass)]:
            rod(b+d*(z*l),b+d*(e*l),r,m,N,r2)
        if hero:
            t=d.orthogonal().normalized()
            v=d.cross(t).normalized()
            for j,(m,n) in enumerate(circle(58)):
                p=(t*m+n*v)*.01246+b
                rod(p+d*(.015*l),p+d*(.023*l),.000279,rubber,4)
            if i==0:
                # Engraved power; the vertical barrel stands above the
                # stage, looking into a transmitted-light cone.
                for j in range(2):
                    text(('10 ×','0.25')[j],.00959,-.00696,.2157-j*.004,.0072,.00276,black,
                         a=.943,depth=.000089,bevel=.000021)
    pole(0,0,.269,.061,.0418,enamel,N)
    for z,r,m in [(.31,.045,grey),(.318,.042,enamel),(.329,.041,black),
                  (.338,.042,ebony),(.35,.039,grey),(.356,.042,enamel)]:
        pole(0,0,z,.012,r,m,N)
    rod((.032,0,.337),(.057,0,.337),.0056,metal,14)
    rod((.057,0,.337),(.065,0,.337),.009,rubber,16)
    for i in [-1,1]:
        pole(.047*i,.021,.319,.012,.0037,black,14)
    rbox(0,-.017,.366,.123,.13,.033,.026,enamel)
    rbox(0,-.017,.389,.12,.123,.016,.025,enamel)
    pole(0,.013,.396,.011,.029,black,24)
    pole(0,.013,.407,.005,.031,grey,24)
    pole(0,.013,.411,.002,.027,glass,24)
    # Beam splitter, paired prisms, narrow engraved interpupillary scale.
    rbox(0,-.071,.386,.142,.069,.046,.019,ebony)
    for s in [-1,1]:
        pole(.044*s,-.075,.373,.041,.03,enamel,18)
        pole(.044*s,-.075,.408,.004,.019,grey,18)
        box(.044*s,-.076,.412,.019,.003,.001,black)
    for i in range(-9,10):
        box(.00169*i,-.093,.41,.000657,.0047 if i%5 else .0071,.00065,grey)
    d=V((0,-.866025404,.5))
    # The instrument at the window has been adjusted to the observer's
    # interpupillary distance, measured on the posed mesh in crystalclass.
    pitch=.02970 if hero else .032
    for s in (-1,1):
        b=V((s*pitch,-.081,.376))
        for p,q,r,r2,m in [
           (0,.024,(.0295 if hero else .032),(.02934 if hero else .03),enamel),(.024,.031,.029,.029,black),(.031,.042,.027,.026,rubber),
           (.042,.047,.026,.026,ebony),(.047,.074,.025,.023,black),(.074,.076,.023,.0236,grey),
           (.076,.078,.023,.0236,metal),(.078,.083,.0239,.0239,black),(.083,.094,.0242,.0242,rubber),
           (.094,.099,.023,.0219,ebony),(.099,.114,.0216,.0219,black),(.114,.117,.0224,.0224,rubber),
           (.117,.12,.0227,.0227,ebony),(.12,.122,.0227,.0217,rubber),(.122,.123,.0171,.0168,black),
           (.123,.124,.0128,.0127,glass)]:
            rod(b+d*p,b+d*q,r,m,N,r2)
        if hero:
            for j,(m,n) in enumerate(circle(84)):
                v=V((m,.5*n,.866*n));p=b+v*.0243
                rod(p+d*.083,p+d*.093,.000439,rubber,5)
                if j%2==0:
                    p=b+v*.02362
                    rod(p+d*(.071 if j%10 else .068),p+d*.074,.000264,white,4)
            # Scale and infinity mark on the outer shoulder of each
            # ocular. Orient the inscription to the taper and optical axis.
            ang=s*.478
            u=V((1.,0.,0.));v=V((0.,.5,sqrt(.75)))
            i=cos(ang)*u-sin(ang)*v
            radial=cos(ang)*v+sin(ang)*u
            j=(-d+radial*(.002/.027)).normalized()
            k=i.cross(j).normalized()
            origin=b+d*.0575+radial*(.025-(.0575-.047)*.002/.027)
            # Satin finish, with the back edges let into the barrel.
            mesh([origin+i*x+j*y+k*z for z in (-.0023,.00042)
                  for x,y in [(-.0088,-.0054),(.0088,-.0054),(.0088,.0054),(-.0088,.0054)]],boxfaces,black)
            for body,offset,w in [('10× / 20',.00231,.0143),('∞',-.0023,.00403)]:
                o=text(body,*(origin+j*offset+k*.000451),w,.00277,white,
                       depth=.000057,bevel=.000012)
                o.rotation_euler=Matrix((i,j,k)).transposed().to_euler()

def turn(frame):
    from itinerary import takes
    t=next(t for t in takes if t.code=='polar')
    s=frame-t.start
    # Brief rest at the extinction of one grain. A second movement
    # of the stage carries another from blue through black.
    def sweep(a,b):
        k=clamp((s-a)/(b-a));return k*k*(3-2*k)
    return radians(12.-47.5*sweep(-23,14)-45.7*sweep(19,54))

def motion(ob):
    from itinerary import takes
    t=next(t for t in takes if t.code=='polar')
    for n in range(t.start-36,t.end+5,2):
        ob.rotation_euler.z=turn(n)
        ob.keyframe_insert('rotation_euler',index=2,frame=n)

def build():
    global N
    N=14
    foot(False);head(False)
    device=flush('教学镜 · 机架与光路',asset=True)
    rotor(False)
    slide=flush('教学镜 · 切片与标尺',asset=True)
    for i,x in enumerate(loc.rows):
        for j,y in enumerate(loc.seats):
            if (i,j)==loc.favourite:continue
            a=pi/2+u(-.042,.042)
            put(device,(x,y,.776),a)
            put(slide,(x,y,.776),a+u(-.893,.872))
    N=64
    x,y=loc.rows[loc.favourite[0]],loc.seats[loc.favourite[1]]
    with place('17号 · 偏光显微镜',x,y,pi/2,.776):
        foot(True)
        flush('照明、起偏镜、聚光镜与调焦轮',bevel=.000411)
        head(True)
        flush('三目头、检偏镜与物镜组',bevel=.000183)
        rotor(True)
        ob=flush('转动物台 · 17号薄片',origin=(0,0,0))
        motion(ob)
