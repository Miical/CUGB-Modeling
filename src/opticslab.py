"""The geology course, ninth floor in the research building.

R922 and R927 locate the teaching lab on this floor. R926_006–008
establish the number of window bays, lights, dark-edged tables, wiring
ports, shallow metal tins, microscope types, stool legs, curtains and
framed photomicrographs. The position on the floor, class size, student
gestures, precise fittings, distances and the lesson itself are inferred.
Local +x faces the back of the room. No source image is used as a texture.
"""
from core import *
import core as C
import labcam as loc
from materials import mat,new
from labcam import width as W,depth as D,rows,seats,favourite

def paint():
    for k,c,r,m in [
        ('岩教·釉砖','c3baac',.22,.11),('岩教·次砖','cabfb8',.247,.1),
        ('岩教·内墙','e6dfd0',.711,0),('岩教·窗沿','d0c6b8',.37,0),
        ('岩教·窗框','877970',.27,.54),('岩教·浅绿','abb8a4',.93,0),
        ('岩教·卡扣','57584d',.446,.21),('岩教·顶板','e4e3d7',.702,0),
        ('岩教·轨道','aaa8a8',.31,.52),('岩教·深槽','3c3e44',.39,.435),
        ('岩教·消火栓','c1ac9c',.51,.37),('岩教·透镜','192337',.086,.727),
        ('岩教·白漆','cecfc6',.273,.137),('岩教·面板','babbaf',.361,.196),
        ('岩教·封边','262536',.322,.27),('岩教·镀铬','d5d0c7',.128,.948),
        ('岩教·座垫','2f3038',.395,.03),('岩教·软胶','161719',.438,.03),
        ('岩教·信封','cda671',.77,0.),('岩教·签条','ecd9b4',.623,0.),
        ('岩教·白纸','e9e4d9',.723,0.),('岩教·笔画','4e5156',.664,.019),
        ('岩教·标识','1c2b63',.33,.07),('岩教·口袋','e1d8b8',.43,.12),
        ('岩教·长盒','babbb7',.217,.863),('岩教·黑漆','1d1b1c',.191,.491),
        ('岩教·卷轴','171a1c',.242,.376),('岩教·活动臂','d7d2bc',.232,.25),
        ('岩教·黄铜','c38a36',.294,.711),('岩教·冷银','979999',.19,.829),
        ('岩教·琥珀','ae5628',.25,.17),('岩教·目镜','0d1934',.052,.766),
        ('岩教·光阑','344139',.085,.701),('岩教·硫黄','f4ae37',.334,.169),
        ('岩教·红圈','bc3120',.301,.237),('岩教·蓝圈','305595',.302,.284),
        ('岩教·样品','4b6372',.068,.311),('岩教·杏黄','ba7c38',.369,.25),
        ('岩教·淡紫','604160',.352,.25),('岩教·绿泥','5b7056',.427,.15)]:
        grain=(168,.066,.000137) if k in ('岩教·白漆','岩教·面板','岩教·座垫','岩教·活动臂') else ((63,.087,.00041) if m==0 else None)
        mat(k,c,r,m,grain=grain,coat=.264 if r<.3 else 0.)
    mat('岩教·发光板','e6f5ff',.31,glow=3.481)
    mat('岩教·透射器','ffe2ab',.167,glow=6.12)
    mat('岩教·细灯','7aebb4',.132,glow=2.377)
    # Transparent to direct light, two-sided Fresnel reflection to the
    # camera. A single pane avoids double highlights in motion.
    for k,c in [('岩教·透光玻璃','ecf6f7'),('岩教·载玻片','ecf9f5')]:
        node=mat(k,c,.08,.6)
        tree=node.node_tree;ln=tree.links.new
        p=tree.nodes['Principled BSDF']
        p.inputs['Metallic'].default_value=.953
        mix0=new(tree,'MixShader',498,156)
        tree.nodes['Material Output'].location=(732,106)
        tr=new(tree,'BsdfTransparent',136,404);tr.inputs[0].default_value=rgb(c)
        fr=new(tree,'Fresnel',14,647);fr.inputs['IOR'].default_value=1.524
        ln(fr.outputs[0],mix0.inputs[0]);ln(tr.outputs[0],mix0.inputs[1]);ln(p.outputs[0],mix0.inputs[2])
        ln(mix0.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    t=mats['岩教·浅绿'].node_tree
    p=t.nodes['Principled BSDF'];out=t.nodes['Material Output'];out.location=(672,223)
    tr=new(t,'BsdfTranslucent',114,-128);tr.inputs[0].default_value=(.84,.932,.697,1.)
    mix0=new(t,'MixShader',397,126);mix0.inputs[0].default_value=.386
    t.links.new(p.outputs[0],mix0.inputs[1]);t.links.new(tr.outputs[0],mix0.inputs[2])
    t.links.new(mix0.outputs[0],out.inputs['Surface'])
    p.inputs['Sheen Weight'].default_value=.433

def drapes(n,x):
    for j,d in enumerate((-1,1)):
        gap=[.327,.194,.482,.303,.396,.412][2*n+j]
        p=[];f=[];m=56
        for r in range(43):
            a=r/42
            z=.69+2.465*a
            b=exp(-((a-.278)/.238)**2)
            w=.141+(.72+gap*.54)*(1.-b)*(.746+.54*(a>.278)*a)
            for i in range(m+1):
                t=i/m
                k=6.33*t+.237*n-.077*cos(9*t+a*3.71)+.407*b*sin(t*4.)+.06*sin(11*t-5*a)
                y=.294+.041*cos(tau*k)+.014*sin(2*tau*k+.39)+.014*cos(7*a-1.32*t)+.018*(1-a)
                px=x+d*(1.605-.188*b-t*w-.122*cos(2.3*a)+gap*.56)
                p.append((px,y,z+.026*(1-a)**5*sin(t*11.+3*n)))
                if i*r:
                    q=len(p)-1;f.append((q-2-m,q-1-m,q,q-1))
        mesh(p,f,'岩教·浅绿',True)
        x1=p[12*(m+1)+m//2][0]
        toroid(x1,.30,1.389,.117,.022,'岩教·浅绿',n=34)
        box(x1,.219,1.395,.051,.196,.046,'岩教·卡扣')
        for h in range(13):
            x2=p[42*(m+1)+round(h*m/12.)][0]
            bar((x2,.269,3.217),(x2,.29,3.15),.012,.012,'岩教·卡扣')
    flush('第%d跨 · 双幅纱帘'%(n+1))

def windows():
    for j in range(3):
        x=(j+.5)*3.907
        for z,h in [(0.411,.822),(3.304,.252)]:
            box(x,.053,z,3.907,.21,h,'科研楼外墙')
            box(x,.176,z,3.907,.037,h,'岩教·内墙')
        box(x,.071,.816,2.677,.455,.078,'岩教·窗沿')
        box(x,.091,.789,2.697,.407,.038,'岩教·窗框')
        for s in (-1,1):
            box(x+s*1.607,.053,1.997,.693,.206,2.36,'科研楼外墙')
            box(x+s*1.592,.174,1.997,.732,.046,2.36,'岩教·内墙')
            box(x+s*1.377,-.246,2.008,.132,.285,2.675,'科研楼外墙')
            box(x,-.239,2.008+1.263*s,2.816,.396,.174,'科研楼外墙')
            box(x,-.062,2.009+1.152*s,2.516,.176,.084,'岩教·窗框')
        box(x,-.077,2.647,2.521,.175,.077,'岩教·窗框')
        box(x,-.077,1.156,2.521,.149,.054,'岩教·窗框')
        for off0 in (-1.238,.489,1.242):
            box(x+off0,-.061,2.003,.076,.162,2.342,'岩教·窗框')
        for s in (-1,1):
            box(x+.861+.318*s,.027,1.908,.043,.089,1.411,'岩教·窗框')
            box(x+.861,.027,1.908+.697*s,.609,.089,.044,'岩教·窗框')
        box(x+.547,.086,1.69,.035,.045,.128,'岩教·深槽')
        box(x+.547,.129,1.633,.024,.031,.156,'岩教·轨道')
        quad((x-1.267,-.089,.843),(x+1.267,-.089,.843),(x+1.267,-.089,3.18),(x-1.267,-.089,3.18),'岩教·透光玻璃')
        pole(x+1.393,.24,.012,3.026,.021,'岩教·白漆',9)
        box(x,.26,3.234,3.91,.048,.058,'岩教·轨道')
        flush('九层南窗 · %d'%(j+1))
        drapes(j,x)

def panels():
    box(W/2,D/2,-.023,W,D,.046,'岩教·卡扣')
    for i in range(15):
        for j in range(11):
            box((i+.5)*W/15,(j+.5)*D/11,-.007,W/15-.004,D/11-.004,.015,choice(['岩教·釉砖','岩教·次砖']))
    box(W/2,D/2,3.341,W,D,.063,'岩教·轨道')
    for j in range(14):
        for i in range(19):
            x,y=(i+.5)*W/19,(j+.5)*D/14
            box(x,y,3.302,W/19-.017,D/14-.017,.021,'岩教·顶板')
            if i in [1,6,11,16] and j in [2,6,11]:
                x+=W/38
                box(x,y,3.279,1.231,.603,.025,'岩教·轨道')
                box(x,y,3.262,1.176,.545,.022,'岩教·发光板')
                for u0 in (-1,1):box(x,y+.211*u0,3.248,1.21,.011,.009,'岩教·白漆')
                bulb=DB.lights.new('教室 · 柔光灯','AREA')
                bulb.shape='RECTANGLE';bulb.size=1.187;bulb.size_y=.536;bulb.spread=radians(142)
                bulb.color=(.81,.902,1);bulb.energy=3.47
                bulb.use_custom_distance=True;bulb.cutoff_distance=7.
                o=obj('九层 · 格栅柔光灯',bulb);o.parent=C.parent;o.location=(x,y,3.208)
            if i in [3,10,14] and j in [4,9]:
                box(x,y,3.277,.341,.332,.043,'岩教·深槽')
                for k in range(6):
                    p=.342-.0541*k
                    for sg in (-1,1):
                        box(x+p*.49*sg,y,3.265-k*.005,.019,p,.027,'岩教·顶板')
                        box(x,y+p*.49*sg,3.265-k*.005,p,.019,.027,'岩教·顶板')
                pole(x+.711,y,3.202,.083,.027,'岩教·消火栓')
    for x in (-.044,W+.044):
        box(x,D/2,1.682,.091,D+.113,3.479,'岩教·内墙')
        box(x,D/2,.054,.11,D,.108,'岩教·深槽')
    box(W/2,D+.039,1.682,W,.087,3.479,'岩教·内墙')
    box(W/2,D,.054,W,.033,.108,'岩教·深槽')
    for x in (1.23,10.587):
        box(x,D-.038,1.107,1.493,.08,2.214,'岩教·窗框')
        box(x,D-.092,1.078,1.399,.039,2.148,'岩教·口袋')
        for s in (-1,1):
            box(x+.341*s,D-.116,1.514,.338,.023,.829,'岩教·透镜')
            bar((x+s*.088,D-.172,.821),(x+s*.088,D-.172,1.177),.024,.046,'岩教·镀铬')
    flush('观察室 · 吸音顶、排风、地板、墙身')

def frames():
    # Lightbox side and short wall. Ceramic plates and mineral sketches
    # are original geometry, inspired by the dark frames in R926_008.
    for k in range(4):
        y=(k+.5)*D/4
        box(W-.022,y,2.467,.051,.661,.486,'岩教·封边')
        box(W-.051,y,2.467,.012,.61,.437,'岩教·签条')
        box(W-.059,y,2.467,.016,.562,.396,'岩教·卷轴')
        for j in range(103):
            a,b=u(-.211,.211),u(-.143,.143)
            r=u(.017,.071)
            px=W-.0671-j*.000018
            face([(px,y+a+.934*r*cos(i*1.256+3*j),2.467+b+.716*r*sin(i*1.256+3*j))for i in range(4,-1,-1)],
                 choice(['岩教·杏黄','岩教·淡紫','岩教·绿泥','岩教·样品','岩教·封边']))
    box(.029,4.291,1.705,.061,6.021,1.821,'岩教·深槽')
    box(.072,4.291,1.705,.03,5.974,1.737,'岩教·绿泥')
    box(.105,4.291,.826,.13,5.976,.056,'岩教·轨道')
    box(.189,4.194,2.711,.152,3.43,.132,'岩教·卷轴')
    box(.176,4.194,1.892,.024,3.249,1.611,'岩教·白纸')
    box(.176,4.194,1.092,.044,3.251,.044,'岩教·深槽')
    text('晶体光学与造岩矿物',.191,4.195,2.056,1.991,.226,'岩教·标识',pi/2,depth=.0016,bevel=.0004)
    text('正交偏光下的观察',.191,4.195,1.724,1.029,.106,'岩教·笔画',pi/2,depth=.0014,bevel=.0004)
    x,y=4.497,4.22
    pole(x,y,2.971,.304,.044,'岩教·深槽',16)
    box(x,y,3.203,.128,.144,.129,'岩教·卡扣')
    box(x,y,2.979,.266,.287,.122,'岩教·白漆')
    for i in range(11):
        box(x+.119-.009*i,y+.147,2.971,.004,.011,.074,'岩教·深槽')
    rod((x-.102,y-.071,2.956),(x-.173,y-.071,2.956),.04,'岩教·卷轴',24)
    rod((x-.174,y-.071,2.956),(x-.175,y-.071,2.956),.033,'岩教·透镜',24)
    path([(x+.117,y,2.949),(x+.194,y,2.957),(x+.233,y,3.075),(x+.159,y,3.161),(x+.162,y,3.276)],.006,'岩教·卷轴')
    flush('前后墙 · 投影、镜下图框与板书',bevel=.002)
    box(.944,4.21,.834,.816,3.116,.042,'岩教·封边')
    box(.944,4.21,.856,.804,3.109,.017,'岩教·白漆')
    box(.721,4.21,.416,.084,3.109,.799,'岩教·面板')
    for s in (-1,1):box(.953,4.21+1.517*s,.409,.767,.077,.811,'岩教·面板')
    box(.866,4.739,.883,.26,.282,.022,'岩教·黑漆')
    box(.866,4.739,1.061,.052,.06,.312,'岩教·黑漆')
    box(.866,4.739,1.242,.055,.565,.338,'岩教·卷轴')
    box(.897,4.739,1.242,.015,.529,.306,'岩教·透镜')
    flush('教师席 · 屏幕',bevel=.005)

def rbox(x,y,z,w,d,h,r,mat,n=6):
    # Rounded-rectangle extrusion, dimensions through the outside corners.
    extrude([(x+sx*(w*.5-r)+r*cos((q+j/n)*pi/2),y+sy*(d*.5-r)+r*sin((q+j/n)*pi/2))
       for q,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for j in range(n+1)],z-h*.5,h,mat)

def furniture():
    # Each bank of three pupils shares one strip of worktop. The rear is
    # half-shielded, with a black edge and a runner between neighbouring bays.
    for x in rows:
        for y in (seats[1],seats[4]):
            box(x,y,.754,.693,3.078,.034,'岩教·封边')
            for h in (-1,0,1):
                y1=y+1.027*h
                box(x,y1,.772,.688,1.019,.008,'岩教·白漆')
                box(x-.315,y1,.516,.027,1.015,.46,'岩教·面板')
                box(x-.331,y1,.514,.021,.982,.451,'岩教·白漆')
                pole(x-.218,y1+.023,.776,.003,.036,'岩教·窗沿',20)
                pole(x-.218,y1+.023,.779,.001,.014,'岩教·深槽',16)
                for k in [-.459,.459]:
                    for z in (.326,.694):
                        rod((x-.345,y1+k,z),(x-.338,y1+k,z),.011,'岩教·冷银',10)
            for k in range(4):
                v=y+1.027*(k-1.5)
                box(x,v,.371,.692,.029,.735,'岩教·面板')
                for s in (-1,1):
                    box(x+s*.343,v,.371,.012,.031,.732,'岩教·封边')
                box(x,v,.011,.701,.035,.016,'岩教·封边')
            flush('黑边防火板 · 实验排桌',bevel=.002)
    pole(0,0,.056,.34,.034,'岩教·镀铬',12)
    pole(0,0,.084,.169,.041,'岩教·深槽',12)
    for k in range(5):
        t=tau*k/5
        a,b=cos(t),sin(t)
        p=(a*.248,b*.248,.036)
        bar((a*.016,b*.016,.126),(a*.165,b*.165,.097),.027,.025,'岩教·镀铬')
        bar((a*.154,b*.154,.099),p,.027,.024,'岩教·镀铬')
        pole(p[0],p[1],.001,.042,.021,'岩教·软胶')
    pole(0,0,.387,.046,.166,'岩教·镀铬',28)
    pole(0,0,.432,.044,.172,'岩教·座垫',32)
    toroid(0,0,.451,.166,.012,'岩教·座垫',n=28)
    stool=flush('实验凳 · 镀铬五星脚',asset=True)
    for i,x in enumerate(rows):
        for j,y in enumerate(seats):
            scale=.551/.476 if (i,j)==favourite else 1.
            unit=put(stool,(x+.562,y,.002),u(-.41,.41),(1,1,scale))
            unit['座位号']=i*6+j
    rbox(0,0,.016,.128,.085,.029,.018,'岩教·长盒')
    rbox(0,0,.029,.13,.086,.012,.019,'岩教·镀铬')
    rbox(0,0,.036,.115,.073,.0018,.015,'岩教·长盒')
    box(0,0,.0372,.046,.031,.001,'岩教·白纸')
    for j in range(3):
        box(-.016+.004*j,.008,.0379,.0011,.011,.00031,'岩教·笔画')
    rbox(0,-.071,.012,.067,.038,.023,.006,'岩教·口袋')
    rbox(0,-.071,.023,.069,.041,.005,.007,'岩教·白纸')
    pack=flush('薄片盒 · 钢与象牙色',asset=True)
    box(0,0,.003,.178,.113,.005,'岩教·信封')
    box(.061,0,.0058,.043,.11,.0008,'岩教·口袋')
    for k in range(3):
        box(-.04+.012*k,.009,.0059,.001,.07,.00047,'岩教·琥珀')
    doc=flush('牛皮纸 · 标本袋',asset=True)
    for i,x in enumerate(rows):
        for j,y in enumerate(seats):
            a,b=x-.212+u(-.02,.02),y+.349+u(-.046,.046)
            put(pack,(a,b,.776),u(-.23,.1))
            put(doc,(x-.149,y-.212+u(-.045,.021),.776),u(-.41,.34))
            if (i,j)==favourite:
                text('17',a+.006,b,.814,.016,.013,'岩教·标识',pi/2,tilt=-pi/2,depth=.0001,bevel=.00006)
    for i,y in enumerate((2.77,3.45,5.69,6.66)):
        if i%2:continue
        put(stool,(1.345,y,.002),u(-.47,.21))

def build():
    seed('石头里的光')
    collection('02 · 教学与科研/科研楼/九层 · 偏光显微镜实验室')
    paint()
    with place('晶体光学 · 三跨教学室',*loc.world(0,0,0)[:2],loc.R,loc.Z) as owner:
        owner['依据']='矿物与岩石实验室，九楼。三跨大窗、顶灯、仪器和桌凳参照中心2020年照片。朝向与具体落位推定。'
        windows();panels();frames();furniture()
        import polarizer
        polarizer.build()
