"""图书馆与秋时广场。上部弧窗、玻璃幕墙、对称侧翼与分段平台。"""
from craft import *
from materials import mat,grid
from lighting import practical
from school import frames
from understory import shrub,grass,meadow,border,hedge
from botany import tree

def curtain(X,Y,Z,w,h,n,m=4,a=0,op=.083):
    p,B=frames(X,Y,a)
    B(0,-.091,Z+h/2,w,.30,h,'深铝')
    for j in range(m):
        for i in range(n):
            color=choice(['翠玻','翠玻','蓝玻','隔光玻璃','蓝玻','翠玻','翠玻','隔光玻璃'])
            # A group of neighbouring panes belongs to the same bay.
            phase=(int(11*X+19*Y+5*a)+i//3*7+j//2*11)%13
            if phase<2:color='幕墙低光' if j%2==0 else '幕墙内灯'
            t=((i+.5)/n-.5)*w
            z=Z+(j+.5)*h/m
            B(t,.071,z,w/n-.052,.017,h/m-.053,color)
            if R.random()<op:
                B(t,.142,z,w/n-.121,.146,h/m-.159,'黑钢')
                B(t,.221,z,w/n-.227,.048,h/m-.244,'玻4')
                B(t,.306,z-.47*h/m,w/n+.017,.342,.047,'铅灰')
    for i in range(n+1):B((i/n-.5)*w,.105,Z+h/2,.067,.096,h+.076,'深铝')
    for i in range(m+1):B(0,.109,Z+h*i/m,w+.062,.104,.063,'铅灰')
def initialize():
    if '翠玻' in mats:return
    for k,c,metal in [('翠玻','3e6273',.68),('蓝玻','355870',.56),('隔光玻璃','496d77',.58),('烟灰玻璃','374953',.633)]:
        mat(k,c,.124,metal,spec=.49,coat=.223)
    for k,c in [('幕墙低光','f5ddbe'),('幕墙内灯','d7e2e9')]:
        m=mat(k,c,.143,.523,.002,spec=.47,coat=.23)
        m.diffuse_color=rgb('416076')
        m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=m.diffuse_color
    mat('褐花岗岩','625251',.385,.074,grain=(26,.735,.005))
    mat('素石','dbd2bf',.58,grain=(11,.26,.005))
    mat('校庆字','b62126',.57)
    mat('金色外墙字','d3b569',.234,.64,.098)
    grid('馆墙','dfdace','e5e0d5','9c988f',.837,1.163,.016,.471,vertical=True)

def brow():
    # Tangent-derived arc, shared by the projecting top floor and its frame.
    def pos(t,z,d=0):
        a=t*.3749
        return (32.72+d)*sin(a),31.661-(32.72+d)*cos(a),z
    # Continuous solids all the way back to the frame, with common
    # vertices across each strip. The vents sit proud of the main glass.
    for z0,z1,b,m in [(16.721,17.885,.211,'馆墙'),(17.872,21.076,0,'翠玻'),
                      (21.022,22.853,.237,'馆墙'),(22.85,22.996,.276,'灰白')]:
        v=[];f=[(0,1,2,3),(99,98,97,96)]
        for j in range(25):
            t=j/12-1
            v.extend([pos(t,z0,b),pos(t,z1,b),pos(t,z1,-4.11),pos(t,z0,-4.11)])
            if j:
                for i in range(4):
                    q=(j-1)*4+i;k=(j-1)*4+(i+1)%4
                    f.append((q,q+4,k+4,k))
        mesh(v,f,m)
        if m=='翠玻':
            indices.setdefault('蓝玻',len(indices))
            for j in range(1,24,4):slots[-(24-j)*4]=indices['蓝玻']
    for i in range(24):
        t0=i/12-1;t1=(i+1)/12-1
        rod(pos(t0,17.83,.018),pos(t0,21.1,.018),.035,'铅灰',7)
        for h in (17.962,19.27,20.97):rod(pos(t0,h,.016),pos(t1,h,.016),.034,'铅灰',7)
        # Open top-hung vents, P107u. The rest of the glass is flush.
        if i in (9,13,17):
            a,b,c,d=pos(t0,18.115,.297),pos(t1,18.115,.297),pos(t1,19.27,.022),pos(t0,19.27,.022)
            quad(a,b,c,d,'隔光玻璃')
            path([a,b,c,d,a],.034,'深铝')
            for t in (t0,t1):rod(pos(t,18.622,.005),pos(t,18.362,.237),.018,'铝边',6)
        rod(pos(t0,16.721,.212),pos(t0,16.721,-3.739),.008,'石板',5)
    rod(pos(1,17.83,.018),pos(1,21.1,.018),.035,'铅灰',7)
    # The projecting facade uses traditional forms (R825_007, R646_009,
    # P107u). Type substitutes for the original calligraphy and metal casts.
    for i in [-1,0,1]:
        t=i*.481
        text('圖書館'[i+1],*pos(t,21.997,.315),1.733,1.266,'金色外墙字',t*.3749,.093,'楷',bevel=.008)
    for k in [-1,1]:
        t=k*.731
        x,y,z=pos(t,21.983,.285)
        box(x,y,z,.542,.13,1.294,'金色外墙字',t*.3749)
        if k<0:
            for i,c in enumerate('丙子清和'):
                text(c,*pos(t,22.392-i*.277,.353),.269,.226,'深铝',t*.3749,.009,'书',bevel=.001)
    box(0,3.442,16.899,23.986,.995,.292,'馆墙')
    slab(0,3.555,22.901,24.04,3.419,1.327,'馆墙')
    box(0,4.616,19.741,23.956,1.419,6.427,'馆墙')
    # Single silver mast and the thinner line alongside it.
    pole(0,.144,22.772,4.317,.067,'拉丝钢',10,.051)
    pole(0,.144,27.057,2.488,.042,'亮钢',9,.036)
    blob(0,.144,29.553,.091,.091,.094,'铝窗',10,6)
    rod((-.121,.126,22.881),(-.121,.126,29.412),.012,'拉丝钢',5)
    rod((-.156,.126,29.391),(0,.144,29.391),.022,'铝边',6)
    flush('馆名与弧形带窗')
def reading_palette():
    # Single surface reflecting the actual grounds. The transparent
    # component avoids extra refractive bounces through the revolving door.
    from materials import new
    for i,(col,through) in enumerate([
            ('8ea9b5',.631),('879eaf',.608),('8495a1',.677),
            ('aebfc3',.812),('6d6050',.336),('a7b9bc',.714)]):
        m=mat('阅览厅玻璃'+str(i),col,.107,.716,spec=.515,coat=.184)
        nt=m.node_tree;wire=nt.links.new
        surf=nt.nodes['Principled BSDF']
        mix=new(nt,'MixShader',562,202,'室内与庭院')
        out=nt.nodes['Material Output'];out.location=(847,197)
        clear=new(nt,'BsdfTransparent',239,-234,'透光')
        clear.inputs[0].default_value=(.926,.976,.998,1)
        if i==4:clear.inputs[0].default_value=(.823,.784,.72,1)
        fresnel=new(nt,'Fresnel',-314,535,'斜视反射')
        fresnel.inputs[0].default_value=1.512
        weight=new(nt,'Math',96,584,'镀膜透射率')
        weight.operation='MULTIPLY_ADD'
        weight.inputs[1].default_value=-through*.868
        weight.inputs[2].default_value=through
        wire(fresnel.outputs[0],weight.inputs[0])
        wire(weight.outputs[0],mix.inputs[0])
        pos=new(nt,'NewGeometry',-984,-37,'立面位置')
        noise=new(nt,'TexNoise',-773,88,'玻璃光泽')
        noise.inputs['Scale'].default_value=.617
        noise.inputs['Detail'].default_value=2.331
        rough=new(nt,'Math',-359,82,'反射柔度')
        rough.operation='MULTIPLY_ADD'
        rough.inputs[1].default_value=.071
        rough.inputs[2].default_value=.165 if i==4 else .057
        wire(pos.outputs['Position'],noise.inputs['Vector'])
        wire(noise.outputs['Fac'],rough.inputs[0]);wire(rough.outputs[0],surf.inputs['Roughness'])
        wire(surf.outputs[0],mix.inputs[1]);wire(clear.outputs[0],mix.inputs[2])
        wire(mix.outputs[0],out.inputs[0])
    # Warm lamps in the vestibule and cafe, cool louvred panels in study
    # rooms. Light levels on these six materials follow the shooting time.
    for key,col,lit in [('窗帘','e6dfcc',.114),('日光灯','e2f4ff',1.89),
                        ('顶棚','e3e3da',.034),('墙面','cdcfbf',.043),
                        ('门廊','ffdfb2',1.593),('侧厅','74858d',.026)]:
        mat('阅览厅 · '+key,col,.756,.006,lit,spec=.239)
    # Let the colour and placement of each room's lamps show through
    # the curtain instead of uniformly illuminating the whole drop.
    nt=mats['阅览厅 · 窗帘'].node_tree
    out=nt.nodes['Material Output'];out.location=(741,236)
    mix_shader=new(nt,'MixShader',488,209,'薄纱透光')
    mix_shader.inputs[0].default_value=.414
    cloth=new(nt,'BsdfTranslucent',127,-351,'帘布')
    cloth.inputs[0].default_value=rgb('f0e6d7')
    nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mix_shader.inputs[1])
    nt.links.new(cloth.outputs[0],mix_shader.inputs[2])
    nt.links.new(mix_shader.outputs[0],out.inputs[0])
    mat('馆前石框','625451',.334,.06,grain=(42.73,.626,.0031))
    mat('窗间背板','2d414a',.327,.095)
    mat('书吧木饰','a0734e',.452,.038,grain=(1.751,.249,.001))
    mat('内厅地砖','8a8b82',.348,.098,grain=(6.212,.13,.003))
    mat('遮光布','645951',.883,spec=.188)
    mat('遮光纱','879b9e',.837,spec=.182)

study_light='阅览厅 · 日光灯'
lobby_light='阅览厅 · 门廊'
ceiling='阅览厅 · 顶棚'
plaster='阅览厅 · 墙面'
twilight='阅览厅 · 侧厅'
drape='阅览厅 · 窗帘'

def room_light(name,p,power,day,colour=(.807,.921,1),radius=.52,aim=None,cut=7.2):
    lamp=practical('图书馆 · '+name,p,power,colour,radius,aim,136,cut)
    lamp.data['常亮瓦']=float(day)
    # Keep only reflections of the physical light panels, not the broad
    # soft lights suspended below them for the illumination of the rooms.
    lamp.visible_glossy=False

def grille_light(x,y,z,w=1.188,d=.588,m=study_light):
    # R761_003 and R000_024. Recessed reflector trays with transverse fins.
    box(x,y,z-.017,w+.067,d+.068,.054,'铅灰')
    box(x,y,z-.046,w,d,.018,m)
    for j in range(1,8):
        box(x+(j/8-.5)*w,y,z-.057,.016,d,.024,'拉丝钢')
    for j in (-1,1):box(x,y+j*d/6,z-.058,w,.015,.024,'拉丝钢')

def downlight(x,y,z,m=study_light):
    pole(x,y,z-.029,.044,.119,'铅灰',12)
    pole(x,y,z-.039,.017,.091,m,14)

def drapery(x,X,y,z,Z,wave=.239,m=drape):
    # Each drop has a shallow bow, overlapping pleats and a head rail.
    width=X-x
    n=max(4,ceil(width/wave))*6
    pts=[]
    for j in range(n+1):
        t=j/n
        p=x+width*t
        b=y+.059*sin(j*pi/3)+.021*cos(j*.56)
        pts.extend([(p,b-.023*sin(t*pi),z+.012*sin(j*.367)),(p,b,Z-.021)])
    mesh(pts,[(k,k+2,k+3,k+1)for k in range(0,n*2,2)],m,True)
    box((x+X)*.5,y,Z-.023,width+.043,.177,.06,'铅灰')

def shelves(x,y,z,w=2.64,n=5):
    # South-facing display. Stagger the volumes without individual titles.
    h=n*.357+.136
    box(x,y+.146,z+h/2,w,.041,h,'书吧木饰')
    for side in (-1,1):
        box(x+side*(w-.034)/2,y,z+h/2,.036,.367,h,'书吧木饰')
    colours=('灰白','柚木','藏青','石灰','远窗','赤陶','门石')
    for j in range(n+1):
        level=z+.092+j*.357
        box(x,y,level,w,.37,.035,'女儿墙')
        if j==n:break
        k=round(w/.166)
        for i in range(k):
            a=(i*19+j*13+round((x+y)*71))%83
            if a<7:continue
            b=.224+.013*(a%7)
            base(x+((i+.5)/k-.5)*(w-.081),y-.037,level+.014,
                 (w-.174)/k,.187+.011*(a%5),b,colours[a%len(colours)])

def desk(x,y,z,cafe=False):
    w=1.213 if cafe else 1.756
    m='书吧木饰' if cafe else '门石'
    box(x,y,z+.763,w,.877,.072,m)
    for s in (-1,1):
        box(x+s*(w/2-.143),y,z+.372,.063,.684,.748,'深铝')
        v=y+s*.624
        box(x,v,z+.449,.478,.462,.082,'遮光布')
        box(x,v+s*.217,z+.649,.462,.046,.465,'深铝')
        for k in (-1,1):box(x+k*.162,v,z+.209,.038,.348,.43,'深铝')
    if not cafe:
        box(x+.386,y-.125,z+.808,.281,.205,.038,'藏青',.187)
        box(x+.387,y-.126,z+.828,.268,.198,.019,'灰白',.187)

def planter(x,y,z,scale=1):
    def p(a,b,c):return (x+a*scale,y+b*scale,z+c*scale)
    pole(x,y,z,.309*scale,.116*scale,'门石',13,.184*scale)
    pole(x,y,z+.309*scale,.022*scale,.146*scale,'种植土',12)
    for j in range(15):
        r=.336+.059*sin(j*3.213)
        a=j*2.4
        u,v=cos(a),sin(a)
        h=.88+.136*cos(j*.577)
        quad(p(.036*u,.036*v,.328),p(.16*u-.054*v,.16*v+.054*u,.67),
             p(u*r,v*r,h),p(.16*u+.054*v,.16*v-.054*u,.67),
             ('国槐','深草','嫩叶')[j%3])

def south_wing(s,X,Y,cuts):
    """Rooms behind the groups of two, three and three windows.
    R815_002/003 put the self-study rooms in the west and the book cafe
    in the east. R000_024 shows lit louvres, screens and upper transoms.
    The furniture and depth beyond the visible sills are indicative.
    """
    # Use the same number of glass variations as the other stacks panes.
    for j,t,w,z,Z in cuts:
        tint=choice([0,0,1,2,2,2,5])
        if R.random()<.068:tint=choice([0,1,5])
        x=X+t
        lo,hi=x-w/2,x+w/2
        E=Z-(.914 if j==0 else .659)
        y=Y-.062
        def frame(x,y,z,w,d,h,m='深铝'):box(x,y,z,w,d,h,m)
        def pane(a,b,z,Z,index):
            quad((a,y,z),(b,y,z),(b,y,Z),(a,y,Z),'阅览厅玻璃'+str(index))
        # The mesh panel alternates with the clear half sash below.
        pane(lo,hi,E,Z,tint)
        shaded=round(abs(x)/2.14)%3
        pane(lo,x,z,E,4 if shaded==1 else tint)
        pane(x,hi,z,E,4 if shaded==2 else tint)
        for v in (lo+.027,hi-.027):
            frame(v,y-.014,(Z+z)/2,.072,.103,Z-z+.046)
        for h in (z+.024,E,Z-.025):frame(x,y-.021,h,w,.116,.073)
        frame(x,y-.012,(E+z)/2,.048,.105,E-z)
        if j==2:
            frame(x,y-.091,E,w,.112,.082)
            frame(x,y-.157,E+.01,.299,.042,.027,'铝窗')
        if j:
            frame(x,Y-.24,z-.017,w+.13,.404,.051,'石板')
            frame(x,Y-.408,z-.038,w+.139,.117,.071,'石灰')
            frame(x,Y-.443,z-.078,w+.053,.052,.027,'灰白')
        # Narrow curtains remain in the return of the deep stone reveal.
        if j>1:
            right=x+w*(.44 if tint==0 else -.227)
            drapery(lo-.036,right,Y+.363,z-.14,Z+.031,.174,'遮光纱' if j==2 else '遮光布')
            for u in (lo+.045,right-.037):box(u,Y+.21,Z+.024,.058,.388,.035,'铅灰')
        if s<0 and j<2 and (11.5<abs(x)<12.9 or 21<abs(x)<22):
            slab(x,Y+.204,z+.026,w+.06,.481,.056,'门石')
            planter(x,Y+.314,z+.021,.497)
    flush(('西' if s<0 else '东')+'翼 · 上亮、纱窗与深窗台')
    # Floor plates extend all the way to the opaque stack walls at y=7.481.
    base(X,3.931,-.031,20.219,7.261,4.647,'馆墙')
    base(s*10.546,5.851,.0,.183,3.357,20.586,'馆墙')
    base(s*30.262,3.968,.0,.221,7.219,20.603,'馆墙')
    for j in range(4):
        z=4.594+3.832*j
        Z=8.167+3.832*j
        study=s<0 and j<2
        cafe=s>0 and j==0
        slab(X,3.943,z,20.165,7.241,.191,'书吧木饰' if cafe else '内厅地砖')
        box(X,3.929,Z+.071,20.118,7.212,.151,ceiling if study or cafe else twilight)
        box(X,7.466,(z+Z)/2,20.19,.137,Z-z+.041,plaster if study else twilight)
        if study:
            # R761_003. Trays extend into the depth of the two reading rooms.
            for i in range(8):
                for y in [1.911,4.161,6.432]:
                    grille_light(-12.07-i*2.352,y,Z)
            for x in (-13.499,-20.977,-27.191):
                room_light('自习室', (x,3.263,Z-.749),199,92,cut=6.753)
                shelves(x,6.921,z,4.271)
            for i in range(7):
                for y in (2.2,4.886):desk(-12.48-i*2.709,y,z)
        elif cafe:
            # R816_002 and 005. Long dark recesses with pin spots, a
            # round wood column and a deeper set of upholstered curtains.
            for j0 in range(15):
                xx=12.111+j0*1.168
                box(xx,3.84,Z-.017,.298,6.351,.059,'玄')
                for y in (1.314,2.547,3.78,5.013,6.246):
                    downlight(xx,y,Z-.042,lobby_light)
            for xx in [11.61,13.821,16.031]:
                grille_light(xx,1.027,Z,.977,.367)
            pole(18.226,4.053,z,Z-z,.678,'书吧木饰',28)
            pole(18.226,4.053,z+.687,.104,1.279,'门石',32)
            for xx in (13.237,20.483,27.138):
                room_light('书吧散光',(xx,3.092,Z-.566),157,68,(1,.734,.521),.619,cut=6.433)
            for xx in (14.853,23.129,27.451):shelves(xx,7.049,z,3.691)
            for xx in (12.621,15.523,21.484,24.72,27.39):
                for yy in (1.819,4.752):desk(xx,yy,z,True)
            for xx in (13.436,16.142,22.749,25.301):
                drapery(xx-.411,xx+.416,.856,z+.021,Z-.006,.166,'遮光布')
        else:
            # The east third floor is dark in R000_024. A few upper
            # bays read independently from the lit study rooms.
            for xx in (s*14.35,s*20.49,s*26.35):
                box(xx,5.569,z+1.576,5.589,.163,3.166,'窗间背板')
            if (s<0 and j==2) or (s>0 and j==3):
                for xx in (s*26.33,s*28.441):
                    grille_light(xx,2.718,Z)
                room_light('上层零星灯',(s*27.49,2.683,Z-.682),74,0,cut=4.416)
        name='自习室' if study else '书吧' if cafe else '窗后'
        flush(('西' if s<0 else '东')+'翼 · 第%d层 · '%(j+2)+name)
    base(X,3.957,19.639,20.154,7.192,.921,'馆墙')

def atrium():
    """R000_024 and P107b. The door occupies seven bays below the beam.
    The granite piers occupy one glass bay each. Spandrels reflect the
    trees outside while leaving the windows above them transparent.
    """
    X=12.058
    pitch=2*X/23
    Y=2.131
    zf=[4.519,6.227,8.197,9.119,10.395,11.672,12.592,13.666,14.921,16.195,16.936]
    rng=random.Random(300)
    for i in range(24):
        a=-X+i*pitch
        start=9.094 if 8<i<15 else 4.503
        box(a,Y,(16.951+start)/2,.057,.162,16.951-start,'深铝')
        if i==23:continue
        b=a+pitch
        hinged=i%4==1
        for j,(z,Z) in enumerate(zip(zf,zf[1:])):
            if j<=2 and 7<=i<=15:continue
            if i in (7,15) or i in (3,19) and j<7:continue
            tone=rng.choice((0,0,0,0,1,1,2))
            if j==6:tone=1
            opening=hinged and j in (4,8)
            gap=(.246 if j==4 else .182) if opening else 0
            P=[(a,Y-gap,z),(b,Y-gap,z),(b,Y,Z),(a,Y,Z)]
            face(P,'阅览厅玻璃'+str(tone))
            if opening:
                # Twelve top-hung sashes on the two upper levels. Narrow
                # stays sit inside their darker, projecting lower frames.
                box((a+b)/2,Y-.011,Z,pitch+.014,.124,.111,'铁艺')
                box((a+b)/2,Y-gap,z+.034,pitch-.013,.086,.071,'深铝')
                for x in (a+.031,b-.031):
                    bar((x,Y-gap,z),(x,Y,Z),.052,.062,'深铝')
                    rod((x,Y-gap*.738,z+.257*(Z-z)),(x,Y,z+.415*(Z-z)),.014,'亮钢',6)
        if i<7 or i>15:
            # The continuous safety stripe is translucent. Small decals
            # on the real film fall below the output resolution.
            box((a+b)/2,Y-.021,5.683,pitch,.015,.144,'铅灰')
    for k,z in enumerate(zf):
        if k in (5,9):continue
        if k==1:
            for s in (-1,1):box(s*8*pitch,Y-.022,z,7*pitch,.135,.059,'深铝')
        else:box(0,Y-.021,z,2*X,.136,.061,'深铝')
    flush('南向二十三格幕墙与十二扇上悬窗')

    # Stone returns, insulated spandrel and the wall below the landing.
    base(0,5.758,.018,24.16,7.771,4.449,'褐花岗岩')
    base(0,6.742,16.824,24.295,5.697,5.319,'馆墙')
    box(0,2.32,13.129,24.221,.207,1.076,'窗间背板')
    for s in (-1,1):
        box(s*12.082,5.772,10.681,.17,7.677,12.681,'褐花岗岩')
    for j,(z,Z) in enumerate(((4.531,8.108),(9.088,12.549),(13.649,16.823))):
        height=Z-z
        if j:slab(0,5.925,z,24.213,7.379,.226,'内厅地砖')
        box(0,5.926,Z+.104,24.214,7.381,.213,ceiling)
        if j:
            box(0,9.323,z+height/2,24.201,.174,height+.076,plaster)
            for s in (-1,1):
                # The three bays behind each upper room front follow the
                # floor plans in R815_003/004. Interiors are approximate.
                box(s*4*pitch,5.719,z+height/2,.176,7.339,height+.015,plaster)
            rail_z=10.099 if j==1 else 14.423
            box(0,2.47,rail_z,24.112,.057,.051,'铝边')
            for k in range(24):
                x=(k-11.5)*pitch
                box(x,2.472,(z+rail_z)/2,.033,.043,rail_z-z+.043,'铝窗')
            for x in (-8.346,0,8.479):
                shelves(x,8.837,z,3.234,4)
                desk(x,5.544,z)
                if j==2:
                    box(x,5.624,z+1.137,1.214,.059,.554,'深铝')
                    box(x,5.611,z+.913,.128,.147,.24,'铅灰')
            if j==1:
                # Almost continuous third-floor curtains, with staggered
                # openings and a short return at each room partition.
                for k,(a,b) in enumerate([(-12.068,-10.983),(-9.849,-6.813),
                        (-6.431,-4.173),(-4.157,-1.406),(-1.265,1.791),
                        (1.89,4.106),(4.246,6.57),(6.677,9.91),(11.084,12.076)]):
                    drapery(a,b,2.872+.083*(k%3),z+.097,Z,.205+.027*(k%2))
                for x in (-8.287,-1.176,1.244,8.389):
                    grille_light(x,5.371,Z)
                room_light('中间办公室',(-1.263,4.923,Z-.681),146,54,(1,.741,.487),.787,
                           aim=(-.503,2.593,z+1.573),cut=5.36)
                room_light('东间办公室',(7.457,4.729,Z-.641),103,48,(.713,.875,1.),.656,cut=5.59)
            else:
                for a,b in [(-12,-11.152),(-5.028,-4.294),(-4.057,-2.972),
                            (3.127,4.126),(5.916,7.217),(9.617,12.046)]:
                    drapery(a,b,3.074,z+.086,Z,.261)
                # R000_024: the centre pair straddle the transom when
                # seen from the foot of the steps. Both hang below the slab.
                for y in (5.302,8.566):
                    grille_light(1.637,y,Z-.169,1.303,.645)
                    for x in (1.133,2.141):pole(x,y,Z-.206,.212,.022,'铅灰',7)
                room_light('信息技术室',(1.683,6.711,Z-.827),109,58,(.881,.95,1.),.826,
                           aim=(1.631,3.257,z+.793),cut=6.738)
                box(1.091,9.199,z+1.791,3.39,.112,1.177,'窗间背板')
        else:
            # Lobby downlights continue behind the stone piers. R000_024
            # shows the side cabinets and two rows of ceiling lights.
            for s in (-1,1):
                for d in (5.275,7.471,9.578,11.451):
                    for y in (3.772,5.788,7.875):downlight(s*d,y,Z)
                room_light('门厅两侧',(s*7.275,4.437,Z-.714),203,98,
                           (.856,.942,1.),.495,cut=6.724)
                planter(s*9.69,2.943,z-.002,1.263)
                box(s*11.54,4.23,z+1.518,.493,3.441,3.063,'书吧木饰')
                for k in range(6):
                    box(s*11.31,4.233,z+.38+k*.465,.204,3.271,.054,'门石')
                for y in (4.771,6.877):downlight(s*1.689,y,Z,lobby_light)
            room_light('内厅',(0,6.309,Z-1.167),264,147,(1,.817,.613),.79,cut=6.712)
        flush('主厅 · %d 层 · 灯架、窗帘和室内轮廓'%(j+2))


def envelope():
    import stacks
    reading_palette()
    stacks.shell(curtain,south_wing)
    with place('南向主入口 · 采光大厅',z=.417) as shell:
        shell.scale=(.859,.988,.91)
        with place('南门与石柱',y=1.14):
            entrance()
        brow()
    import readinghall
    readinghall.build()

def entrance():
    atrium()
    # R000_024, P107b. Full-height piers occupy bays 7 and 15 and the two
    # shorter piers occupy 3 and 19. The jambs mask the edges of the glass.
    pitch=24.116/23
    for k in [-1,1]:
        for n,top in [(4,16.748),(8,13.113)]:
            x=k*n*pitch
            base(x,1.851,4.417,pitch+.035,.787,top-4.417,'馆前石框')
            for j in range(10 if n==4 else 7):
                box(x,1.456,5.764+j*1.175,pitch+.035,.009,.013,'铁艺')
        box(k*11.986,1.517,10.66,.532,1.221,12.673,'馆墙')
    box(0,1.903,8.658,24.094,.817,.922,'馆前石框')
    for i in range(-11,12):
        box(i*pitch,1.494,8.658,.014,.011,.909,'铁艺')
    flush('入口通高花岗岩框与短柱')
    # A three-leaf revolving door between two single glass doors. The two
    # films and small stickers omit text too small to resolve (R836_009).
    x,y=0,1.692
    r=2.008
    pole(x,y,4.49,.073,r+.034,'深铝',48)
    pole(x,y,7.566,.366,r+.073,'深铝',48)
    pole(x,y,7.545,.026,r-.037,'石灰',48)
    for Z in [7.821,7.873]:pole(x,y,Z,.018,r+.079,'铝边',48)
    pole(x,y,4.542,3.129,.094,'深铝',12)
    flush('转门 · 顶盖与中心轴')
    for i in range(3):
        a=-1.157+i*tau/3
        def q(t,z):return (*circ(x,y,t,a),z)
        quad(q(.056,4.552),q(r-.079,4.552),q(r-.079,7.58),q(.056,7.58),'阅览厅玻璃3')
        pole(*circ(x,y,r-.079,a),4.531,3.16,.044,'铝窗',9)
        for Z in [4.636,5.623,7.511]:bar(q(.07,Z),q(r-.056,Z),.052,.093,'深铝')
        for h in [5.57,5.663,5.756]:bar(q(r-.483,h),q(r-.088,h),.027,.024,'金黄')
        for h in [4.625,7.51]:
            rod(q(r-.074,h),q(r-.204,h),.059,'铝窗',10)
        bar(q(r-.099,4.591),q(r-.099,7.523),.011,.027,'碳黑')
    # P107b, R836_009. A slow, motorised three-panel rotor. The timing
    # and angular speed are staging. Both manual side doors stay shut.
    from itinerary import takes
    rotor=flush('图书馆 · 旋转门三翼',origin=(x,y,6.02))
    night=next(t for t in takes if t.code=='reading')
    for t,a in [(-.1,.0),(.23,.0),(.56,.244),(1.36,1.391)]:
        rotor.rotation_euler.z=a
        rotor.keyframe_insert('rotation_euler',index=2,frame=night.start+t*night.length)
    rotor['说明']='灯下独立旋转，转速与时机为镜头设计'
    for s in (-1,1):
        for i in range(12):
            def v(j,z):return (*circ(x,y,r,(pi if s<0 else 0)-1.178+j*2.356/12),z)
            quad(v(i,4.56),v(i+1,4.56),v(i+1,7.58),v(i,7.58),'阅览厅玻璃3')
            for Z in [4.602,5.618,7.491]:bar(v(i,Z),v(i+1,Z),.055,.079,'深铝')
            bar(v(i,5.69),v(i+1,5.69),.023,.131,'铅灰')
            if i%4==0:rod(v(i,4.553),v(i,7.581),.047,'深铝',8)
        rod(v(12,4.553),v(12,7.581),.047,'深铝',8)
        for t in (2.022,3.603):
            box(s*t,y,6.141,.131,.247,3.389,'深铝')
        for Z in [4.602,5.674,7.494]:
            box(s*2.812,y,Z,1.581,.177,.119,'深铝')
        box(s*2.812,y-.092,5.674,1.458,.022,.143,'铅灰')
        box(s*2.812,y,7.731,1.606,.239,.386,'深铝')
        quad((s*2.028,y,4.56),(s*3.602,y,4.56),(s*3.602,y,7.529),(s*2.028,y,7.529),'阅览厅玻璃3')
        for sign in (-1,1):
            # Satin tubes, paired through-bolts and the two small saddles.
            pole(s*2.208,y+sign*.17,5.149,.824,.024,'亮钢',16)
            for Z in [5.237,5.886]:
                rod((s*2.208,y+sign*.17,Z),(s*2.208,y,Z),.019,'铝边')
                rod((s*2.208,y+sign*.036,Z),(s*2.208,y,Z),.036,'深铝',14)
                rod((s*2.208,y+sign*.04,Z),(s*2.208,y+sign*.02,Z),.033,'亮钢',14)
        for Z in [4.831,7.214]:
            box(s*3.491,y-.044,Z,.118,.092,.251,'深铝')
            pole(s*3.543,y-.087,Z-.13,.259,.026,'银灰',12)
        for j in range(3):
            pole(s*.979,y-.734+j*.79,7.497,.056,.081,'深铝',12)
            pole(s*.979,y-.734+j*.79,7.484,.018,.066,study_light,12)
        room_light('转门顶灯',(s*.979,y-.734,7.409),87,47,(1,.835,.674),.339,
                   aim=(s*.83,.798,4.535),cut=5.941)
        room_light('入口梁下',(s*3.014,1.213,7.632),238,18,(1,.758,.496),.451,
                   aim=(s*3.739,-2.437,4.144),cut=8.754)
    pole(0,y-.731,7.497,.056,.081,'深铝',12)
    pole(0,y-.731,7.484,.018,.066,study_light,12)
    # The narrow transom sits behind the granite beam. Seven light metal
    # panels line the front edge of the ceiling.
    box(0,1.902,8.058,7.357,1.173,.279,'深铝')
    for i in range(7):
        box((i-3)*pitch,1.414,8.034,pitch-.025,.263,.159,'门石')
    flush('图书馆 · 转门顶灯与侧门')


def risers(year=0):
    # One UV strip per vertical face, on both flights.
    paper=mat('校庆台阶·'+str(year or '北地'),'f6dabb',.63)
    nt=paper.node_tree
    tex=nt.nodes.new('ShaderNodeTexImage');tex.location=(-293,277)
    tex.image=DB.images.load(str(DATA/('steps%d.png'%year)))
    tex.image.pack()
    nt.links.new(tex.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    uv=[]
    for j,w,y,z,d,h in flights():
        y-=.004
        quad((-7.17,y,z-h+.002),(7.17,y,z-h+.002),(7.17,y,z-.023),(-7.17,y,z-.023),paper.name)
        uv.extend([(0,1-(j+1)/20),(1,1-(j+1)/20),(1,1-j/20),(0,1-j/20)])
    me=flush('立板装饰 · 自绘 · 年代推定').data
    layer=me.uv_layers.new()
    for it,p in zip(layer.data,uv):it.uv=p

def terrazzo(X,Y,k):
    # A low unfinished rock pedestal, narrow plaque and carved plinth.
    names=['高元贵','李四光','何长工','刘型']
    m='白石'
    with place('纪念群雕 · '+names[k],X,Y,z=.148) as monument:
        monument['说明']='固定景观雕塑，仅保留衣褶、姿态与山石剪影。'
        base(0,0,0,1.822,1.409,.746,'河石')
        for i in range(53):
            a=u(0,tau);x=cos(a)*.915;y=sin(a)*.714
            if -.58<x<.58 and y<0:continue
            # Project onto the four sides. Fragments otherwise disappear
            # inside the support near the corners of the ellipse.
            scale=.978/max(abs(cos(a)),abs(sin(a)))
            blob(scale*x,scale*y,u(.147,.688),u(.084,.14),.094,.147,'河石',5,3,.232,False)
        base(0,-.724,.106,.926,.072,.476,m)
        text(names[k],0,-.771,.449,.399,.138,'花岗红',depth=.006,style='书')
        for j in range(4):
            for i in range(20):
                if i%5 or R.random()<.64:box(.034*(i-9.5),-.763,.304-.043*j,.022,.014,.024,'花岗红')
        slab(0,0,.782,1.819,1.414,.071,'灰面')
        slab(0,0,.868,1.58,1.337,.105,m)
        # Distinct silhouettes based on archival front and high rear views.
        side=[-1,1,1,-1][k]
        h=[1.413,1.467,1.028,1.697][k]
        for j in range(4):
            x=side*(.427-.09*j);y=.263+j*.046
            o=V((x,y,.86));t=V((x*.68,y,.861+h-j*.117+u(-.08,.08)))
            rod(o,t,.276,m,5,.169,False)
        def garment(rows,pleat=.029):
            n=28
            v=[(x+r*(1+pleat*sin(a*8+z))*cos(a),y+d*(1+pleat*sin(a*8+z))*sin(a),z) for z,r,d,x,y in rows for a in (tau*i/n for i in range(n))]
            mesh(v,[f for j in range(len(rows)-1) for f in bridge(n,True,j*n)]+[tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))],m,True)
        for s in (-1,1):
            x=s*(.168 if k!=2 else .136)
            y=.027*s*side
            blob(x,y-.132,.937,.124,.244,.089,m,12,7,.022)
            garment([(.981,.108,.133,x,y),(1.018,.122,.137,x,y),(1.075,.135,.138,x,y),(1.155,.124,.119,x,y),(1.517,.121,.133,x-.02,y-.024),(1.792,.142,.144,x*.91,.02),(2.06,.154,.151,x*.88,.01)],.087)
        hem=[1.572,1.744,2.028,1.991][k]
        garment([(hem,.358,.247,0,0),(hem+.136,.343,.238,0,.007),(2.22,.287,.209,0,0),(2.472,.274,.201,.011,0),(2.822,.322,.211,0,.012),(2.919,.336,.193,-.01,.037),(3.03,.148,.135,-.014,.039)])
        for s in [-1,1]:
            if k==2:elbow=(s*.393,.163,2.481);palm=(s*.071,.242,2.179)
            elif k==3:elbow=(s*.449,-.037,2.357);palm=(s*.059,-.278,2.374)
            elif k==0:elbow=(s*.324,-.076,2.434);palm=(s*.184-.151,-.286,2.117)
            else:elbow=(s*.365,-.009,2.434);palm=(s*.343,-.238 if s>0 else -.117,2.219 if s>0 else 1.968)
            rod((s*.286,.02,2.841),elbow,.113,m,14,.096)
            blob(*elbow,.101,.106,.097,m,9,6)
            E=V(elbow).lerp(V(palm),.879)
            rod(elbow,E,.096,m,14,.094)
            blob(*palm,.078,.089,.102,m,11,8,.04)
            face([(0,-.257,2.57),(s*.204,-.143,2.856),(s*.092,-.104,3.031)],m)
        for j in range(4):blob(.021,-.212,2.758-.151*j,.025,.021,.023,m,7,4)
        pole(-.01,.017,2.952,.229,.093,m,15)
        # Simplified cut stone. No facial scan or character rig.
        garment([(3.037,.059,.087,-.01,-.044),(3.109,.119,.148,-.017,-.042),(3.247,.142,.166,-.013,-.019),(3.319,.143,.176,0,-.002),(3.412,.095,.122,.011,.015),(3.442,.045,.077,.011,.015)],.016)
        for s in [-1,1]:blob(.137*s,0,3.222,.024,.041,.054,m,9,4)
        if k in [0,3]:blob(.009,.05,3.368,.158,.16,.107,m,16,9,.062)
        flush('景观白石 · '+names[k])

def flights(upper=False):
    # R000_024, P108b and P108r independently give ten risers on each
    # side of the break. The long tread measures ~3.54 regular treads.
    # Preserve the calibrated street line and both plaza elevations.
    if upper:n,w,y,z,d,h=7,20.43,.150,4.529,.367,1.09/7
    else:n,w,y,z,d,h=20,14.37,-11.262,3.439,.343,.165
    for j in range(n):
        depth=d+(.862 if j==10 else 0)
        y-=depth
        yield j,w,y,z-j*h,depth,h

def stair_stone(upper=False):
    # P107b. Thin pale nosings over darker slabs, with staggered joints.
    low=3.419 if upper else .108
    for j,w,y,z,d,h in flights(upper):
        mid=y+d/2
        base(0,mid,low,w,d+.001,z-low-.019,'馆前立板')
        slab(0,mid-.011,z,w+.002,d+.022,.022,'馆前踏步')
        box(0,y+.017,z-.001,w,.017,.005,'石板')
        box(0,y-.001,z-.027,w,.003,.009,'烟')
        edges=range(-5,6) if upper else range(-4,5)
        for k in edges:
            x=(k-.137+j%2*.495)*1.71
            if abs(x)>w*.5-.231:continue
            box(x,mid-.012,z-.009,.008,d+.025,.021,'石板')
            box(x,y-.001,z-(h+.018)*.5,.009,.0028,h-.022,'烟')

def stair_wall(s,upper=False):
    # Side walls and steel rails follow the sloping and level portions.
    if upper:
        x,w,z0=s*10.337,.264,3.397
        turn=[(-2.523,3.891),(.201,4.967)]
    else:
        x,w,z0=s*7.442,.522,.102
        turn=[(-19.166,.889),(-15.684,2.537),(-14.822,2.537),(-11.292,4.174)]
    m='台阶侧墙'
    for j,((y,z),(Y,Z)) in enumerate(zip(turn,turn[1:])):
        for k in (-1,1):
            p=[(x+k*w*.5,b,h) for b,h in [(y,z0),(Y,z0),(Y,Z),(y,z)]]
            face(p if k==1 else p[::-1],m)
        bar((x,y,z),(x,Y,Z),w+.028,.053 if upper else .073,'花岗灰')
        if upper:continue
        rod((x,y,z+.187),(x,Y,Z+.187),.053,'不锈钢',12)
        for t in ([.044,.336,.64,.949] if j!=1 else [.49]):
            pole(x,mix(y,Y,t),mix(z,Z,t),.194,.025,'亮钢',9)
    for (b,h),k in ((turn[0],-1),(turn[-1],1)):
        face([(x+i*w*.5,b,a) for a,i in [(z0,-k),(z0,k),(h,k),(h,-k)]],m)

def cycad_leaf(index):
    # A potted cycad with paired pinnae. See P107b and R836_009.
    pole(0,0,-.021,.432,.117,'褐花岗岩',13,.148)
    for i in range(6):
        pole(0,0,.049+i*.054,.033,.119+i*.005,'遮光布',9,.141+i*.004)
    colours=['黄杨尖','叶尖','黄杨金','黄杨','嫩叶']
    for j in range(21):
        a=j*2.39996+index*.971
        m=choice(colours if j>10 else colours[1:])
        stem=V((cos(a),sin(a),0));side=V((-sin(a),cos(a),0))
        r=u(.593,.776)*(1 if j<13 else .701 if j<18 else .359)
        peak=u(.755,1.051) if j<13 else u(1.027,1.303)
        droop=u(.691,.952) if j<13 else u(.628,.749)
        def tip(t):
            return stem*r*(.071+t)+V((0,0,.33+j*.005+t*(peak-droop*t)))
        rod(tip(0),tip(.232),.018,'茎',6,.011)
        v=[];f=[]
        for i in range(18):
            t=.203+i*.797/17
            w=.012-.007*t
            v.extend([tip(t)-side*w,tip(t)+side*w])
            if i:
                q=i*2;f.append((q-2,q,q+1,q-1))
        for k in (-1,1):
            for i in range(17):
                q=i*2+(k>0)
                t=.203+i*.797/17
                length=.112*(1-.787*t**2)*u(.771,1.073)
                v.extend([tip(t+.091)+side*k*length+V((0,0,.012)),
                          tip(t+.126)+side*k*length*1.149+V((0,0,-.013))])
                f.append((q,q+2,len(v)-1,len(v)-2))
        mesh(v,f,m,True)
    return finish('苏铁 · 羽状复叶 '+str(index+1),True)

def cycad(x,y):
    from understory import model
    i=R.randrange(3)
    variant=model(('苏铁',i),cycad_leaf,i)
    # Independent rotation and spread, following the same random stream
    # as the shrubs in the rest of the plaza.
    put(variant,(x,y,4.956),u(0,tau),(1,u(.906,1.066),1))


def halfround(s,x,y,Z,r):
    # Copings and handrails follow the bowed intermediate landings.
    y0=y+.201
    def point(j,m):
        a=pi*j/24
        return s*(x-m*cos(a)),y0-m*sin(a)
    extrude([point(j,r) for j in range(25)],.087,Z-.087,'台阶侧墙')
    extrude([(a,b+.007) for a,b in (point(j,r+.039) for j in range(25))],Z-.015,.078,'花岗灰')
    for j in range(24):
        A=point(j,r-.228);B=point(j+1,r-.228)
        rod((*A,Z+.247),(*B,Z+.247),.041,'亮钢',9)
        if j%4==0:pole(*A,Z+.017,.221,.024,'不锈钢',7)
    pole(*point(24,r-.228),Z+.014,.224,.024,'不锈钢',7)
def side_stair(s):
    y=-9.211
    m='台阶侧墙'
    w=3.187
    for x,z in [(18.62,1.786),(27.104,.136)]:
        steps(s*x,y,z,w,11,.327,1.65/11,s*pi/2,hand=False)
    slab(s*24.667,y,1.786,4.89,3.233,1.697,'花岗灰')
    for k in [-1,1]:
        t=y+k*(w*.5+.221)
        for x1,x2,Z,z in [(18.565,22.217,4.119,2.489),(22.217,27.081,2.489,2.489),(27.081,30.777,2.489,.872)]:
            for r in (-.239,.239):
                side=[(s*x1,t+r,.088),(s*x2,t+r,.088),(s*x2,t+r,z),(s*x1,t+r,Z)]
                face(side if s*r<0 else side[::-1],m)
            bar((s*x1,t,Z),(s*x2,t,z),.515,.098,'花岗灰')
            rod((s*x1,t,Z+.233),(s*x2,t,z+.233),.047,'不锈钢',10)
            for i in range(4):
                v=i/3
                pole(s*mix(x1,x2,v),t,mix(Z,z,v),.242,.028,'亮钢')
        box(s*30.751,t,.447,.093,.476,.872,m)
        box(s*30.808,t,.726,.043,.331,.143,'浅金' if '浅金' in mats else '门铜')
        for x in [19.151,20.413,21.647,27.574,28.924,30.292]:
            h=mix(4.119,2.489,(x-18.565)/3.652) if x<22 else mix(2.489,.872,(x-27.081)/3.696)
            box(s*x,t-k*.264,h-.204,.139,.072,.089,'铅灰')
            box(s*x,t-k*.304,h-.211,.11,.015,.061,'冷灯')
    halfround(s,16.868,-11.304,4.169,1.799)
    halfround(s,24.704,-11.251,2.532,2.032)
    p,B=frames(18.611*s,-3.619,s*pi/2)
    B(0,.04,1.848,7.115,.119,3.531,m)
    # The small low door behind the flight is distinct from the entrance
    # on the high east and west walls (P105 and P111).
    door(*p(s*-1.371,.072),.133,1.227,2.477,s*pi/2,1,'铅灰')
    for t in (.348,1.744,2.979):
        window(*p(s*t,.142),1.687,.919,1.054,s*pi/2,'slit','深铝',detail=1,embed=.09)
    B(-s*1.371,.592,2.712,2.409,1.192,.156,'褐花岗岩')
    B(-s*1.371,.134,3.361,.627,.081,.301,'灰白')
    B(-s*1.371,.177,3.363,.348,.023,.053,'铅灰')
    for k in range(7):
        B(-s*(2.587+k*.123),.276,1.652,.057,.237,3.029,'银灰')
    for h in (.351,1.923,3.119):B(-s*2.959,.271,h,.872,.241,.062,'铝边')
    flush('秋时广场 · '+('东' if s>0 else '西')+'外梯、双弧台和下层入口')

def service(s):
    # R158_027, P068b, P071r and P108b. Use generic lettering in place of
    # graphic wordmarks. The two signs on the west share one parapet.
    Y=-11.347
    x=9.653*s
    base(x,Y+.186,.102,2.081,.547,2.586,'石板')
    door(x,Y-.059,.139,1.484,2.512,0,2,'铝边')
    for i in [-1,1]:
        rod((x+i*1.012,Y,2.937),(x+i*1.012,Y-1.338,2.729),.021,'亮钢')
        bar((x+i*1.012,Y,2.76),(x+i*1.012,Y-1.417,2.76),.078,.066,'铝窗')
    box(x,Y-.617,2.807,2.361,1.49,.051,'灰面')
    box(x,Y-1.372,2.777,2.444,.093,.145,'银灰')
    for t in [-.641,.641]:
        pole(x+t,Y-.771,2.736,.067,.076,'暖灯',10)
        practical('秋时广场 · 檐灯',(x+t,Y-.784,2.7),36,(1,.83,.542),.149,(x,Y-.539,.369),112,6.3)
    if s<0:
        mat('通讯蓝','157bba',.413,.11,.142)
        box(-13.82,Y-.083,3.676,2.968,.199,.632,'通讯蓝')
        box(-10.505,Y-.082,3.676,3.646,.206,.633,'绿松')
        text('中国移动  5G',-13.828,Y-.195,3.681,2.394,.357,'白字',depth=.012)
        box(-11.948,Y-.208,3.675,.529,.061,.512,'白字')
        text('24',-11.948,Y-.252,3.679,.422,.294,'绿松',depth=.014)
        text('自助银行',-10.132,Y-.203,3.684,2.377,.344,'白字',depth=.014,spacing=1.322)
        for x1 in (-15.61,-9.996):
            box(x1,Y-.057,2.996,.18,.298,.339,'白铝')
        box(x,Y-.319,2.358,1.437,.161,.489,'绿松')
        text('自助银行',x,Y-.422,2.354,1.243,.262,'白字',depth=.013)
    else:
        box(9.877,Y-.082,3.623,3.373,.274,.755,'白铝')
        box(11.592,Y-.093,3.623,.156,.278,.756,'绿松')
        text('ABC 中国农业银行',9.813,Y-.24,3.623,2.887,.334,'青',depth=.014)
        box(11.043,Y-.128,1.328,.626,.294,1.738,'绿松')
        for j in range(12):
            box(11.044,Y-.283,1.987-.117*j,.514 if j%5 else .305,.026,.068 if j%5 else .092,'灰白')
        box(13.382,Y-.364,2.121,1.06,.801,.679,'银灰')
        for j in range(7):box(13.382,Y-.77,2.356-.077*j,.921,.069,.039,'铝边')
    flush('北地生活 · '+('东侧银行' if s>0 else '西侧两家店招'))
def sandpot(x,y):
    base(x,y,.138,.925,.839,.967,'深石')
    for z in (.267,.913,1.133):
        slab(x,y,z,1.033,.935,.109,'褐花岗岩')
    pole(x,y,1.067,.081,.407,'种植土')
    box(x,y-.434,.791,.394,.043,.419,'灰面')
    # Round blue medallion on each planter, simplified without a logo.
    rod((x,y-.444,.791),(x,y-.471,.791),.129,'深蓝漆',18)
    toroid(x,y-.477,.791,.106,.009,'白字','y',18,5)
    for k in range(7):box(x-.042+k*.014,y-.471,.777,.006,.024,.069,'白字')

def bin_pair(x,y):
    base(x,y,.139,.424,.471,.865,'黑钢')
    box(x,y,.992,.481,.5,.095,'铅灰')
    for t in range(7):
        box(x-.164+t*.055,y-.242,.461,.043,.041,.584,'门铜')
    for s in [-1,1]:box(x+s*.18,y-.241,.83,.052,.032,.226,'门铜')
    box(x,y-.249,.838,.273,.042,.115,'玄')

def forecourt():
    grid('台阶侧墙','504442','5d514e','362d2b',.767,.933,.009,.383,vertical=True)
    slab(0,-24.671,.139,22.16,13.866,.187,'院铺')
    slab(0,-8.472,.133,62.485,23.743,.165,'石径')
    base(0,-5.504,.002,37.223,11.482,3.397,'台阶侧墙')
    slab(0,-5.523,3.439,37.299,11.478,.068,'广场石')
    slab(0,.992,3.438,21.025,2.297,.286,'广场石')
    mat('馆前立板','9d9892',.539,grain=(41.24,.372,.002))
    mat('馆前踏步','bcb9af',.409,grain=(32.63,.392,.002))
    stair_stone()
    stair_stone(True)
    slab(0,1.731,4.529,20.576,3.162,1.108,'广场石')
    for s in [-1,1]:
        stair_wall(s)
        stair_wall(s,True)
        box(s*7.458,-11.309,2.136,.572,.261,4.121,'台阶侧墙')
        box(s*11.648,-11.171,2.052,8.111,.394,4.071,'台阶侧墙')
        slab(s*11.641,-11.172,4.137,8.12,.479,.079,'花岗灰')
        rail(s*7.633,-11.162,s*15.361,-11.162,4.126,.209,1.634,'亮钢')
        # Outer lip of the platform now stops at the head of the stairs.
        base(s*18.412,-3.675,3.438,.492,7.637,.699,'台阶侧墙')
        slab(s*18.421,-3.682,4.17,.528,7.666,.066,'花岗灰')
        rail(s*18.393,-.013,s*18.393,-7.41,4.148,.204,1.573,'亮钢')
        bin_pair(s*8.019,-18.996)
        flush('广场石铺与平台')
        side_stair(s)
        service(s)
        for d in (.789,4.962):
            y=-19.166+d;z=.613+.473*(d if d<3.5 else d-.862)
            box(s*7.177,y,z,.064,.298,.102,'黑钢')
            box(s*7.142,y,z,.025,.269,.061,'暖灯')
            practical('秋时广场 · 台阶侧灯',(s*6.976,y,z),63,(1,.728,.52),.221,(s*4.431,y+1.211,z+.078),132,9.7)
        practical('馆立面',(s*16.293,-5.27,4.167),683,aim=(s*16.247,.15,11.263),range_m=25)
        for v in (5.48,8.83):
            p=(s*v,1.385)
            lathe(*p,[(4.528,.263),(4.546,.296),(4.583,.286),(4.596,.249),
                 (4.934,.29),(4.947,.308),(5.002,.301),(5.002,.279),(4.883,.256)],'赭红',19)
            pole(*p,4.673,.211,.269,'黄砂',19,.291)
            pole(*p,4.918,.039,.281,'种植土',19)
            for h,r in [(4.651,.268),(4.896,.294)]:pole(*p,h,.016,r,'门铜',19)
        slab(s*21.084,-16.674,.148,19.552,10.407,.171,'草坪')
        for x in (11.308,30.859):box(s*x,-16.678,.166,.087,10.425,.054,'门石')
        box(s*21.09,-21.901,.165,19.599,.099,.053,'门石')
        slab(s*22.943,-23.157,.129,23.279,2.428,.161,'院铺')
        slab(s*22.981,-27.017,.142,23.997,5.211,.157,'草坪')
        for y in [-24.434,-29.642]:box(s*22.968,y,.179,24.088,.092,.093,'门石')
        box(s*10.969,-27.037,.178,.084,5.317,.089,'门石')
    for x in [-6.138,0.,6.221]:sandpot(x,-30.196)
    flush('秋时广场 · 七级上阶、两段十级下阶和三只花箱')
    for k,x in enumerate([-24.695,-16.852,16.879,24.704]):
        terrazzo(x,-14.553,k)
    for s in [-1,1]:
        for v in (5.48,8.83):cycad(s*v,1.385)
        for v in [24.078,27.571]:
            tree('银杏' if v>26 else '金杏',s*v,-18.741,u(4.826,5.292),.873,.145)
        meadow(s*21.07,-16.74,19.164,9.925,.292,.147,'草',.269)
        meadow(s*22.886,-27.014,23.454,4.742,.319,.136,'草',.297)
    for x in [-6.138,0.,6.221]:shrub(x,-30.196,.869,1.634,1.132)
    home=C.group
    # R711_012 shows bare stone behind the freestanding 2024 backdrop.
    # Both printed treatments are optional. Enable only one at a time.
    option=collection('03 · 图书与文化/秋时广场/我爱你北地 · 年代推定')
    risers()
    option.hide_render=True;option.hide_viewport=True
    alt=collection('03 · 图书与文化/秋时广场/2022 校庆立板 · 替换用')
    risers(2022)
    alt.hide_render=True;alt.hide_viewport=True
    C.group=home
def build():
    initialize();seed('图书馆')
    collection('03 · 图书与文化/图书馆')
    with place('图书馆 · 秋时广场北侧',136.41,10.293,way=300) as hall:
        hall['标注']='入口繁体「圖書館」与西侧小款。OSM 名为中国地质图书馆。学校与该馆共建合作，参见 R767。'
        hall['校准']='P067至071侧向交会，P104和105核验东侧，P111至113核验西侧，A01和3D-GloBFP补后部退台，R815核五层格栅与齿形西墙，R825_007对照金字与桅杆。OSM矩形有别。'
        hall['南侧与入馆']='R000_024、P107b、P108b、P108r 校准23格幕墙、两跑十级下阶和七级上阶。R908_006、R909_007 对读二层书台与北侧借阅台，R908_007 参考玻璃屏。室内尺度与陈设有推定。'
        envelope()
        collection('03 · 图书与文化/秋时广场')
        forecourt()
