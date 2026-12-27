"""2026年秋攀岩场。折面与配色综合多张同年现场照；背向赛道配置为示意。"""
from sport import *
from library import initialize
from library import curtain

def seal(x,y,z,a=pi,r=1):
    # Original abstract geological compass motif, not the institutional logo.
    def p(i,k,b=.01):return (*off(x,y,a,i*r,-b*r),z+k*r)
    rod(p(0,0,-.167),p(0,0,.01),.974*r,'地大蓝',44)
    rod(p(0,0,.01),p(0,0,.021),.76*r,'象牙',44)
    for s in [-1,1]:
        face([p(-.081*s,.017,.026),p(0,.705*s,.026),p(.163*s,0,.026),p(0,-.122*s,.026)],'蓝灰' if s<0 else '藏青')
    for i in range(16):
        t=i*pi/8.0
        rod(p(.808*cos(t),.808*sin(t),.014),p(.903*cos(t),.903*sin(t),.014),.019*r,'象牙',6)
    for j in range(24):
        a0=tau*j/24;a1=tau*(j+1)/24
        for k,v in [(1,.982),(.33,.509)]:
            rod(p(k*.70*cos(a0),v*.709*sin(a0),.034),p(k*.7*cos(a1),v*.709*sin(a1),.034),.019*r,'深蓝漆',6)
    rod(p(-.727,0,.042),p(.727,0,.042),.021*r,'地大蓝',6)

def insignia(x,y,z,a,r,letters=True):
    """Architectural relief. Original simplified U, meridians, geological
    compass and type. No scan, imported graphic or official identity file."""
    ink='深靛釉';ice='白字'
    if ink not in mats:mat(ink,'222d6c',.41,.113,.018,coat=.178)
    def p(u,v,b=0):return (*off(x,y,a,u*r,-b*r),z+v*r)
    def curved(pts,m,t=.01,b=.052):
        path([p(u,v,b)for u,v in pts],t*r,m,5)
    def arc2(w,d,t0,t1,n=40,cy=0):
        return [(w*cos(t),cy+d*sin(t)) for t in np.linspace(t0,t1,n)]
    def layer(pts,m,b=.024,d=.056):
        N=len(pts)
        mesh([p(u,v,k)for k in (b-d,b)for u,v in pts],
             [tuple(reversed(range(N))),tuple(range(N,N*2))]+bridge(N),m)
    # Derived from the silhouette seen on the two facades in B0000
    # and on the blue and white wall in R158. Here the elevation is
    # intentionally flatter than the school's full graphic.
    half=[(.988,.009),(.988,.819),(.887,.811),(.73,.759),(.605,.857),(.376,.952),(.17,1.008),(0,1.027)]
    plate=half+[(-u,v)for u,v in half[::-1][1:]]+arc2(.988,.99,pi,tau,43)[1:-1]
    layer(plate,ink,.013,.089)
    for s in [-1,1]:
        curved([(u*s,v)for u,v in half[:6]],ice,.009,.019)
        curved([(.739*s,.049),(.739*s,.762)],ice,.008,.019)
        curved([(.946*s,.818),(.946*s,.013)],ice,.009,.02)
    curved(arc2(.946,.951,pi,tau,45),ice,.008,.02)
    layer(arc2(.696,.637,0,tau,56,.063)[:-1],ice,.035,.026)
    for w in [.656,.483,.309]:
        curved(arc2(w,.596,0,tau,49,.063),ink,.01,.04)
    for h in [-.278,.063,.404]:
        w=.646*sqrt(1-((h-.063)/.611)**2)
        curved([(-w,h),(w,h)],ink,.0084,.039)
    # Thin hewn hammer heads flank a two-tone compass needle.
    for s in [-1,1]:
        def compass(poly,b,hue):
            if s<0:poly=[(-u,-v)for u,v in poly]
            q=[(u,v+.063) for u,v in poly]
            if sum(u*w-x*v for (u,v),(x,w) in zip(q,q[1:]+q[:1]))<0:q.reverse()
            layer(q,hue,b,b-.028)
        compass([(-.068,.027),(.033,.032),(.384,-.028),(.342,-.088)],.051,ink)
        compass([(.303,.088),(.391,.028),(.379,-.106),(.278,-.179),(.326,-.057)],.052,ink)
        compass([(-.071,.018),(.001,.524),(.086,-.01),(.003,-.061)],.058,ink)
        compass([(.004,.081),(.004,.403),(.054,.022)],.062,'海蓝' if s>0 else ice)
    rod(p(0,.063,.048),p(0,.063,.069),.046*r,'瓷白',13)
    if letters:
        def along_arc(body,radius,up,range_angle,w,h,style):
            for i,c in enumerate(body):
                if c.isspace():continue
                theta=(i/(len(body)-1)-.5)*range_angle
                dx=sin(theta)*radius;dy=cos(theta)*radius*up
                q=p(dx,dy+(.061 if up>0 else 0),.019)
                ob=text(c,*q,w*r,h*r,ice,a,r*.006,style,bevel=.0004*r)
                ob.rotation_euler.y=up*theta
        along_arc('中国地质大学',.806,1,1.346,.168,.178,'书')
        along_arc('CHINA UNIVERSITY OF GEOSCIENCES',.836,-1,pi*1.038,.061,.086,'印')
        text('1952',*p(0,-.645,.018),.302*r,.08*r,ice,a,.005*r,'衬',bevel=.0004*r)
    else:
        for i in range(6):
            t=(i-2.5)*.255
            rod(p(.756*sin(t),.061+.756*cos(t),.033),p(.851*sin(t),.061+.851*cos(t),.033),.038*r,ice,5)
        curved(arc2(.841,.841,pi,2*pi,28),ice,.012,.022)

def chalk(material):
    """Airborne grit is not simulated. A fine noise remains on the climbing
    holds and a patchy, chalky film collects on the upward facing edges."""
    from materials import new
    nt=material.node_tree;link=nt.links.new
    surface=nt.nodes['Principled BSDF']
    surface.location=(768,172);nt.nodes['Material Output'].location=(1112,164)
    base=surface.inputs['Base Color'].links[0].from_socket
    normal=surface.inputs['Normal'].links[0].from_socket
    geo=next(n for n in nt.nodes if n.type=='NEW_GEOMETRY')
    grain=new(nt,'TexNoise',-604,-394,'防滑砂粒')
    link(geo.outputs['Position'],grain.inputs[0])
    grain.inputs['Scale'].default_value=194
    grain.inputs['Detail'].default_value=3.25
    grain.inputs['Roughness'].default_value=.718
    grain.inputs['Distortion'].default_value=.184
    rough=new(nt,'Bump',287,-333,'点状起伏')
    rough.inputs['Distance'].default_value=.00113
    rough.inputs['Strength'].default_value=.56
    link(grain.outputs['Fac'],rough.inputs['Height']);link(normal,rough.inputs['Normal'])
    link(rough.outputs[0],surface.inputs['Normal'])
    up=new(nt,'SeparateXYZ',-604,575,'迎上的一侧')
    link(geo.outputs['Normal'],up.inputs[0])
    pocket=new(nt,'Math',-401,576,'受力带')
    pocket.operation='MULTIPLY_ADD';pocket.use_clamp=True
    link(up.outputs['Z'],pocket.inputs[0]);pocket.inputs[1].default_value=.846
    pocket.inputs[2].default_value=.136
    patch=next(n for n in nt.nodes if n.type=='TEX_NOISE' and n!=grain)
    patina=new(nt,'Math',-176,481,'白垩细纹')
    patina.operation='MULTIPLY_ADD';patina.use_clamp=True
    link(patch.outputs[0],patina.inputs[0]);patina.inputs[1].default_value=1.848
    patina.inputs[2].default_value=-.685
    def mul(a,b,x,y,tag):
        r=new(nt,'Math',x,y,tag);r.operation='MULTIPLY'
        link(a.outputs[0],r.inputs[0]);link(b.outputs[0],r.inputs[1])
        return r
    mask=mul(mul(pocket,patina,63,537,'岩点上沿'),grain,254,532,'镁粉')
    mix=new(nt,'MixRGB',475,296,'粉末沾染')
    link(mask.outputs[0],mix.inputs[0]);link(base,mix.inputs[1])
    mix.inputs[2].default_value=(.792,.81,.837,1.)
    link(mix.outputs[0],surface.inputs['Base Color'])

def knob(p,normal,s,m):
    # Irregular positive holds, bevelled to the substrate, three sizes.
    A=normal.orthogonal().normalized();B=normal.cross(A)
    n=R.randint(5,8);alpha=u(0,tau)
    r=[u(.713,1.28) for i in range(n)]
    v=[]
    for b,k in [(-.039,1),(.54,.82),(.84,.37)]:
        d=s*(b+u(-.156,.059))
        for i in range(n):
            a=alpha+i*tau/n
            q=V(p)+s*r[i]*k*(A*cos(a)*1.144+B*sin(a)*.853)+normal*d
            v.append(q)
    mesh(v,bridge(n)+bridge(n,True,n)+[tuple(range(2*n,3*n))],m,s<.131)
    if s>.087:
        # The last ring is planar. Seat the fixing on that ring even on an
        # irregular hold. Concentric dark insert, washer and hexagonal socket.
        tip=sum(v[-n:],V((0,0,0)))/n
        def bolt(a,b,w,m,k):rod(tip+normal*a,tip+normal*b,w,m,k)
        bolt(-.007,.001,.012,'铁艺',16)
        bolt(.0009,.0017,.009,'铅灰',13)
        bolt(.0016,.0024,.007,'银灰',13)
        bolt(.0022,.0026,.0044,'碳黑',6)
def front():
    # Heights by vertical break. The navy chevron narrows toward the upper right.
    # Vary the overhang across the wall, avoiding any single flat mural.
    colors={'粉岩':'efede5','暖岩':'ded9ce','雾岩':'f3e8e5','灰岩':'898782','蓝岩':'112d55',
            '黛岩':'223949','青岩':'427a83','浅绿岩':'aaca69','碧岩':'5ca396','紫岩':'7b3b72',
            '蓝岩点':'32bfcc','红岩点':'dc3a2e','黄岩点':'e8cf28','橙岩点':'f58c18','翠岩点':'2cac78'}
    for key,c in colors.items():
        hold=key.endswith('点') or key=='紫岩'
        m=mat(key,c,.701 if hold else .637,grain=(23,.234,.0034) if hold else (22,.146,.005))
        if hold:chalk(m)
    us=[-10.84,-7.21,-4.731,-2.13,1.672,3.713,6.278,8.321,10.66]
    levels=[
    [.18,1.23,2.417,3.186,4.019,5.785,11.76,14.987,16.282],
    [.18,1.397,2.456,3.179,4.304,6.988,12.415,13.16,16.419],
    [.18,2.117,2.688,3.988,5.996,8.265,11.483,12.068,16.384],
    [.18,3.2,4.328,5.124,6.851,10.523,11.278,13.017,16.43],
    [.18,4.556,5.245,6.713,7.443,10.059,12.547,14.228,16.296],
    [.18,4.683,6.464,7.821,9.909,11.279,12.355,14.466,16.315],
    [.18,3.962,6.327,10.672,12.427,13.209,14.178,15.282,16.372],
    [.18,3.132,7.948,12.452,13.681,14.345,15.479,16.172,16.371],
    [.18,5.597,10.917,13.889,14.434,15.577,16.018,16.308,16.434]]
    offset=[
     [0,.103,.19,.253,.275,.483,.769,.815,.912],[.34,.399,.609,1.025,1.471,1.903,2.471,2.892,3.517],
     [.29,.341,.448,.613,.897,1.377,1.224,1.272,1.371],[0,.103,.209,.478,.51,1.391,1.411,1.535,1.68],
     [0,.256,.274,.51,2.113,2.541,2.764,2.993,3.081],[.67,.678,1.895,2.296,2.643,3.387,3.491,3.687,3.881],
     [.348,.463,1.037,2.308,2.751,2.783,2.808,2.855,2.893],[.02,.212,.339,1.838,2.078,2.096,2.106,2.146,2.196],
     [0,.246,.747,.968,1.077,1.116,1.127,1.196,1.256]]
    bands=[
        ['碧岩','碧岩','碧岩','青岩','青岩','暖岩','浅绿岩','浅绿岩'],
        ['碧岩','碧岩','浅绿岩','浅绿岩','灰岩','暖岩','粉岩','暖岩'],
        ['青岩','碧岩','碧岩','浅绿岩','灰岩','灰岩','灰岩','灰岩'],
        ['黛岩','黛岩','黛岩','蓝岩','浅绿岩','浅绿岩','浅绿岩','灰岩'],
        ['蓝岩','蓝岩','蓝岩','蓝岩','蓝岩','蓝岩','蓝岩','灰岩'],
        ['粉岩','粉岩','雾岩','雾岩','粉岩','粉岩','粉岩','灰岩'],
        ['粉岩','粉岩','雾岩','粉岩','雾岩','粉岩','粉岩','灰岩'],
        ['暖岩','暖岩','暖岩','暖岩','粉岩','粉岩','粉岩','灰岩']]
    V0=[[V((-t,-254.123+offset[i][j],lev)) for j,lev in enumerate(levels[i])] for i,t in enumerate(us)]
    holds=0
    for i in range(8):
        for j in range(8):
            A=V0[i][j];B=V0[i+1][j];D=V0[i][j+1];E=V0[i+1][j+1]
            for tri in [(A,B,D),(D,B,E)]:
                P,Q,S=tri
                face(tri,bands[j][i])
                normal=(Q-P).cross(S-P).normalized()
                area=(Q-P).cross(S-P).length/2
                for k in range(round(area*.952)):
                    a,b=sorted([u(.01,.97),u(.03,.95)])
                    p=P*a+Q*(b-a)+S*(1-b)
                    if p.z>14.66 or p.z<.45 or p.z>11.989 and p.x<-.8 and p.x>-5.4:continue
                    light=bands[j][i] in ['蓝岩','黛岩']
                    m=choice(['蓝岩点','橙岩点','红岩点','黄岩点'] if light else ['紫岩','翠岩点','红岩点','紫岩','碳黑'])
                    size=u(.031,.161) if R.random()<.878 else u(.174,.435)
                    knob(p,normal,size,m);holds+=1
                for k in range(round(area*1.24)):
                    a,b=sorted([u(.001,.998),u(.001,.998)])
                    p=P*a+Q*(b-a)+S*(1-b)
                    rod(p,p+normal*.017,.017,'铁艺',5)
        tri=[V0[i][-1],V0[i+1][-1],(-us[i+1],-260.2,16.26),(-us[i],-260.2,16.26)]
        face(tri,'灰粉刷')
    for j in range(8):
        a,b=V0[-1][j:j+2]
        quad(a,b,(b.x,-260,b.z),(a.x,-260,a.z),'灰岩')
    # East side, R158_006. A tapering cream panel and two auto-belays
    # under the parapet. The lower section is partly obscured in the source.
    mat('杏岩','c6ceba',.65,grain=(24,.141,.004))
    x=10.84
    sil=[(p.y,p.z)for p in V0[0]]
    def front_at(z):
        for (y1,h1),(y2,h2) in zip(sil,sil[1:]):
            if h1<=z<=h2:return mix(y1,y2,(z-h1)/(h2-h1))
        return sil[-1][0]
    def panel(poly,m):
        face([(x,y,z)for y,z in poly],m)
    panel([(-260,.18),sil[0],sil[1],sil[2],sil[3],sil[4],sil[5],
           (-258.436,5.689),(-260,7.467)],'蓝岩')
    panel([(-260,7.467),(-258.436,5.689),sil[5],sil[6],(front_at(14.412),14.412),
           (-258.284,12.085),(-260,13.106)],'粉岩')
    panel([(-260,13.106),(-258.284,12.085),(front_at(14.412),14.412),
           sil[7],sil[8],(-260,16.26)],'杏岩')
    normal=V((1,0,0))
    for j,y in enumerate([-259.051,-257.226]):
        rod((x-.14,y,16.358),(x+.144,y,16.358),.171,'铅灰',16)
        rod((x+.118,y,16.358),(x+.196,y,16.358),.126,'深蓝漆',16)
        rod((x+.194,y,16.358),(x+.21,y,16.358),.086,'银灰',16)
        rod((x+.16,y-.139,16.286),(x+.105,y-.139,14.991),.013,'碳黑')
        for k in range(38):
            z=.613+k*.391+u(-.095,.1)
            q=y+.188*sin(k*2.14)+u(-.331,.341)
            if z>12.438 and q>-257.888:continue
            p=V((x,q,z))
            m=choice(['红岩点','碳黑','青岩','红岩点','紫岩','灰岩'])
            knob(p,normal,u(.138,.215)if k%6==2 else u(.037,.087),m)
            holds+=1
    for v in [-259.4,-258.177,-256.87,-255.61,-254.659]:
        for k in range(1,12):
            z=k*1.322
            if v>-257.89 and z>12.5:continue
            rod((x,v,z),(x+.014,v,z),.015,'铁艺',5)
    # Compass tile sits on a small stand-off over an angled plane.
    insignia(-3.003,-250.289,14.137,pi,1.19)
    insignia(10.878,-256.599,13.779,pi/2,1.18)
    flush('攀岩场 · 难度壁与 %d 枚离散岩点'%holds)
    # Repeated rear lanes are illustrative, based on the number of courses
    # in the open renovation reports. Rear height and orientation are inferred.
    for j in range(4):
        x=-4.66+3.117*j
        quad((x-1.558,-260,.124),(x+1.558,-260,.124),(x+1.558,-261.336,15.8),(x-1.558,-261.336,15.8),'暖岩' if j%2 else '粉岩')
        for i in range(24):
            z=.715+.58*i
            p=V((x+.419*sin(i*2.56),-260-z*.085,z))
            knob(p,V((0,-1,-.085)).normalized(),.159,'红岩点' if j<2 else '蓝岩点')
        rod((x,-261.689,16.15),(x,-260.478,.919),.011,'深蓝漆')
        for i in range(5):
            z=(i+1)*3.112
            strip(x-1.557,-260-z*.085,x+1.557,-260-z*.085,z,.062,.026,'灰面')
    for s in [-1,1]:
        box(s*8.491,-259.726,8.159,4.64,.652,16.229,'灰挂板')
        pole(s*6.267,-260.072,.131,16.241,.127,'铅灰')
    box(0,-259.909,16.133,13.024,1.373,.739,'灰挂板')
    for i in range(9):
        x=-10.499+i*2.625
        for y in (-260.08,-252.331):
            pole(x,y,16.253,1.697,.069,'拉丝钢')
        box(x,-255.512,17.87,.124,10.36,.15,'铅灰')
        if i<8:
            box(x+1.312,-255.412,17.988,2.635,10.48,.097,'白钢顶')
        box(x,-255.7,16.33,.16,9.328,.215,'铅灰')
    for y in [-260.341,-257.447,-254.249,-252.071]:
        box(0,y,17.762,22.774,.178,.122,'不锈钢')
        if y in [-260.341,-252.071]:rail(-10.638,y,10.638,y,16.372,.884,1.04,m='不锈钢')
    flush('攀岩场 · 赛道与顶棚')
    # Annex approximate. A covered sun room was added as part of the 2026 project.
    box(-14.337,-256.615,2.103,6.633,7.911,3.873,'银灰')
    curtain(-14.307,-252.506,.179,6.646,3.876,6,3,pi)
    curtain(-17.677,-256.59,.179,7.973,3.876,8,3,-pi/2)
    slab(-14.215,-256.422,4.303,7.146,8.611,.245,'灰粉刷')
    slab(0,-254.177,.167,22.528,12.084,.152,'网杆蓝')
    for i in range(5):box(-10+i*5,-248.163,.221,4.323,1.146,.124,'深蓝漆')
    flush('攀岩场 · 阳光房与缓冲垫')
def training():
    # R158_012, R159_012. Narrow steel tower on the track side of the
    # willow. Rungs are staggered, one face carries a rope net.
    with place('西操场 · 蓝漆攀爬架',81.82,-253.165):
        m='网杆蓝'
        for i in (-1,1):
            for j in (-1,1):
                p=(i*2.616,j*1.81)
                pole(*p,.02,7.974,.091,m,10)
                pole(*p,.077,.361,.146,'铅灰')
                rod((*p,7.937),(p[0],p[1]-.81*j,7.03),.043,m,7)
                rod((*p,7.168),(p[0]-1.26*i,p[1],7.919),.043,m,7)
            for z in [3.515,7.912]:
                rod((2.616*i,1.81,z),(2.616*i,-1.81,z),.083,m,9)
        rod((2.616,-1.81,7.912),(-2.616,-1.81,7.912),.081,m,10)
        for j in range(16):
            t=j/15.
            rod((2.612,-1.801+t*3.602,7.974),(-2.612,-1.801+t*3.602,7.974),.031,m,7)
            rod((2.614,-1.791,.63+t*6.844),(2.614,1.791,.63+t*6.844),.037,m,8)
            if not j%2:rod((-2.614,-1.79,.583+t*7.131),(-2.614,1.795,.583+t*7.131),.057,m,8)
        rod((-2.619,1.815,7.881),(2.619,1.815,7.881),.075,m,10)
        for i in range(15):
            x=-2.579+i*.368
            path([(x,-1.823-.158*sin(t*pi/20),.404+.373*t)for t in range(21)],.015,'厚纸',6)
        for i in range(21):
            y=-1.823-.158*sin(i*pi/20)
            path([(-2.579+j*.368,y,.404+.373*i-.04*sin(pi*j/14.))for j in range(15)],.013,'厚纸',6)
        for i in range(7):
            rod((-2.634,1.816,1.217+i*.93),(2.634,1.816,1.217+i*.93),.051,m,10)
        box(0,0,.139,6.264,4.832,.131,'网杆蓝')
        flush('梯架、软索与训练垫')

def build():
    init();initialize();seed('攀岩 · 2026')
    collection('04 · 体育运动/攀岩场 · 2026')
    with place('攀岩场 · 折面墙',104.709,0):
        front()
    training()
