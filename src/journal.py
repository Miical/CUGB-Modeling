"""Two editable pages of the student's journal. Model space in millimetres.
The route sketch uses the site's OSM footprint and road data (see docs/).
The field drawing, lettering, marginalia, specimen and memoir are original,
fictional set dressing, not records attributed to any individual.
"""
from core import *
from materials import mat,new
from surfaces import ramp,noise,tint

from fieldcamera import JX as X,JY as Y,JA as A,plan_xy
Z=6.692
PAPER='实习簿 · 原色纤维'
FOG='实习簿 · 折页'
WAX='实习簿 · 象牙纸边'
BLUE='实习簿 · 靛蓝书皮'
GOLD='实习簿 · 巴克拉姆'
SEAM='实习簿 · 线迹'
RULE='实习簿 · 格线'
INK='实习簿 · 钢笔'
BLACK='实习簿 · 墨'
BRICK='实习簿 · 红印'
BROWN='实习簿 · 赭'
MID='实习簿 · 铅灰'
SOFT='实习簿 · 擦笔'
FADE='实习簿 · 铅痕'
WASH='实习簿 · 浅石绿'
FAINT='实习簿 · 浅水'
CHEER='实习簿 · 暖黄'
WOODS='实习簿 · 香柏木'
NIB='实习簿 · 石墨'
SHINE='实习簿 · 透明漆'
CU='实习簿 · 旧铝'
SCARLET='实习簿 · 布签'

def paint():
    for m,h in [(RULE,'b3b09b'),(INK,'1a3244'),(BLACK,'282328'),(BRICK,'b13616'),
                (MID,'5b5c59'),(SOFT,'86817a'),(FADE,'b0a79b'),(BROWN,'955d35'),
                (WASH,'869c8f'),(FAINT,'c2cbb4'),(CHEER,'deab59'),
                (SCARLET,'953123')]:
        mat(m,h,.815,grain=(6458,.25,.000006))
    for name,h,scale,r,m,grain,metal in [
            (PAPER,'f8e7c5',3793,.844,0,.117,.000038),(FOG,'e5d1a5',3216,.752,0,.185,.000041),
            (WAX,'fff1ca',2781,.832,0,.129,.000033),(BLUE,'12323d',3764,.582,.039,.296,.000169),
            (GOLD,'986631',3417,.639,.096,.188,.000178),(SEAM,'e5d6b9',4855,.749,.013,.246,.000072),
            (WOODS,'d4a073',3077,.616,0,.319,.000072),(NIB,'302e31',4841,.337,.574,.335,.00003),
            (SHINE,'ed9a19',5778,.284,.114,.169,.000018),(CU,'bda990',3150,.298,.789,.29,.000026)]:
        mat(name,h,r,m,grain=(scale,grain,metal),spec=.39,coat=.31 if name==SHINE else 0.)
    nt=mats[PAPER].node_tree;wire=nt.links.new
    p=nt.nodes['Principled BSDF']
    node=p.inputs[0].links[0].from_socket
    xyz=new(nt,'NewGeometry',-1474,701,'纤维')
    stain=noise(nt,-1189,747,'折痕',xyz.outputs['Position'],24.62,6.917,.67,.636)
    fleck=ramp(nt,-748,655,'泛黄',stain,[(.213,'c48a4a'),(.319,'d9b577'),(.451,'ead3a9'),(.591,'fff9e4'),(.733,'fae2ab')])
    wire(tint(nt,-112,659,'纸色',node,fleck,.289),p.inputs[0])

def round_page(L,R,B,T,rad,n=7):
    result=[]
    for i,(x,y) in enumerate([(R-rad,T-rad),(L+rad,T-rad),(L+rad,B+rad),(R-rad,B+rad)]):
        result.extend((x+rad*cos(a),y+rad*sin(a)) for a in ((i+j/n)*pi/2 for j in range(n+1)))
    return result

def curl(x,y):
    # Almost flat for the printing surface, rolls into a sewn gutter at x=0.
    q=abs(x)
    gutter=-1.239*exp(-.5*((q-.27)/1.313)**2)+.653*exp(-.5*((q-3.182)/1.974)**2)
    corner=2.45*clamp((q+abs(y)-176)/23)**2
    return gutter+corner

def book():
    for k in [-1,1]:
        ends=sorted((k*1.365,k*117.8))
        extrude(round_page(*ends,-87.1,87.1,3.974),0,1.609,BLUE)
        extrude(round_page(ends[0]+.35,ends[1]-.35,-86.847,86.847,3.856),1.609,.228,GOLD)
        x=k*116.29
        for j in range(69):
            y=-82+2.393*j
            rod((x,y,1.907),(x,y+1.731,1.905),.174,SEAM,6)
        for j in range(46):
            x=k*(4.365+2.391*j)
            for y in (-85.992,85.992):
                rod((x,y,1.907),(x+1.761*k,y,1.907),.162,SEAM,6)
    box(0,0,.923,5.083,172,1.795,BLUE)
    for y in (-85.375,85.375):rod((-2.791,y,1.03),(2.791,y,1.03),.869,GOLD,14)
    flush('实习簿 · 布面封皮与包边',bevel=.218)
    # Individual deckled leaves. Fine offsets at fore-edge and tail.
    for k in (-1,1):
        for j in range(41):
            ends=sorted((k*.37,k*u(114.588,115.031)))
            extrude(round_page(*ends,u(-84.926,-84.523),u(84.515,84.892),2.485,5),1.834+j*.103,.098,choice([WAX,PAPER,FOG]))
        flush('实习簿 · 书口与页边')
        # Fan of attached leaves with curved corner and sewing.
        cols=[.389,.61,.97,1.423,2.03,2.781,3.537,4.269,5.731,6.296,8.993,14.48,29.26,
              50.,71.,83.,88.,92.,96.,99.,102.,105.,108.,110.1,112.7,113.5,114.365,114.83]
        rows=sorted(set([0,24,-24,48,-48]+[j*s for j in [54,59,64,67,70,73,76,79,81.8,82.6,83.418,84.047,84.829] for s in [-1,1]]))
        for layer in range(5):
            v=[];f=[];n=len(cols)
            for j,y in enumerate(rows):
                for i,x in enumerate(cols):
                    delta=clamp((x-112.5)/2.33,0,.995)
                    y0=y-(1 if y>0 else -1)*clamp((abs(y)-81.8)/2.935)*2.2*(1-sqrt(1-delta*delta))
                    tilt=curl(x,y0)
                    z=Z-(4-layer)*.126+tilt*(.222+.1945*layer)
                    v.append((x*k,y0,z))
                    if i>0 and j>0:
                        b=j*n+i
                        poly=(b-n-1,b-n,b,b-1);f.append(poly if k>0 else poly[::-1])
            mesh(v,f,PAPER if layer==4 else FOG if layer%2 else WAX,True)
        flush('实习簿 · 弯曲内页')
    for j in range(38):
        y=-81+j*4.331
        rod((0,y,5.506),(0,y+2.121,5.506),.233,SEAM,8)
        rod((-.79,y,5.506),(.79,y,5.506),.114,FOG,7)
    curve('实习簿 · 锁线',[(0,-83,3.081),(0,-79,5.353),(0,79,5.353),(0,83,3.081)],.562,GOLD)
    # Woven ribbon bookmark protrudes below the fold.
    for i in range(26):
        a=82.19+i*1.46
        x=.798+sin((a-80)*.032)*17
        z=max(.247,4.212-3.991*clamp((a-85.)/7.1))
        b=(x-2.697,-a,z);d=(x+2.698,-a+.427,z+.107)
        if i:quad(p,q,d,b,SCARLET)
        p,q=b,d
    flush('实习簿 · 装帧与书签')

def stroke(points,w,m,z=.032,drift=.0):
    if len(points)<2:return
    pts=[V((x+u(-drift,drift),y+u(-drift,drift),Z+z)) for x,y in points]
    vv=[];ff=[]
    for j,p in enumerate(pts):
        n=pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]
        d=V((-n.y,n.x,0)).normalized()*(w*.5*u(.799,1.134))
        vv.extend([p-d,p+d])
        if j:ff.append((2*j-2,2*j,2*j+1,2*j-1))
    mesh(vv,ff,m)
def drag(points,w,m,z=.038,drift=.076,step=1.17):
    p=[]
    for a,b in zip(points,points[1:]):
        n=max(1,round(hypot(b[0]-a[0],b[1]-a[1])/step))
        p.extend((mix(a[0],b[0],j/n),mix(a[1],b[1],j/n))for j in range(n))
    stroke(p+points[-1:],w,m,z,drift)
def ink(s,x,y,h,w=None,material=INK,rot=0,face='书',spacing=1):
    if not w:w=h*len(s)*.997
    o=text(s,x,y,Z+.083,w,h,material,rot,.0045,face,tilt=-pi/2,spacing=spacing,bevel=.0003)
    return o

def ruling():
    for k in (-1,1):
        a,b=sorted((k*9,k*106))
        for j in range(30):
            y=-72+4.859*j
            if 0<y<60 or (k<0 and -23<y):continue
            stroke([(a,y),(b,y)],.103 if j%2 else .078,RULE,.014)
        for y in (-74.5,63.881):stroke([(a,y),(b,y)],.278,BROWN,.024)
        stroke([(a,62.723),(b,62.723)],.089,BROWN,.024)
        ink('G E O L O G Y     /     F I E L D   N O T E S',(a+b)/2,-78.39,1.784,46.74,MID,face='衬')
        ink('0'+str(1 if k<0 else 2),k*102.96,-78.395,2.774,3.75,MID,face='衬')
    flush('实习簿 · 版线')

def plan():
    # Same local grid as the film. The red trail follows the north fork
    # around Dongxu square, the approach to Yifu and the poplar avenue.
    data=json.loads((DATA/'surface.json').read_text())
    roads={i:p for i,w,p in data['lines']}
    place1=plan_xy
    def paper(p):return [place1(t) for t in p]
    def pigment(p,m,h):face([(a,b,Z+h) for a,b in p],m)
    def contour(p,width,m,h,d):
        if p[0]!=p[-1]:p=p+[p[0]]
        drag(p,width,m,h,d)
    # Tint a faint wash across each building outline.
    for i in data['inside']:
        pts=paper(ways[i][2])
        if pts[0]==pts[-1]:pts=pts[:-1]
        if len(pts)<3:continue
        pigment(pts,choice([FADE,FAINT,FAINT,WASH]),.023)
        contour(pts,.121,choice([MID,SOFT,BROWN]),.036,.035)
    for j,w,line in data['lines']:
        if j in (177,302,449,450,452,689,1791,1792):
            drag(paper(line),w*.048,SOFT,.029,.029)
    contour(paper(boundary),.291,INK,.044,.072)
    contour(paper(boundary),.101,BROWN,.045,.124)
    # Draw the track outline and pitch in the correct road grid.
    track=[]
    for s in (1,-1):
        for i in range(34):
            a=i*pi/33+(.0 if s==1 else pi)
            track.append((103.621+41.4*cos(a),-149.9+42.195*s+41.4*sin(a)))
    contour(paper(track),.326,BROWN,.047,.043)
    contour(paper([(70,-202),(137,-202),(137,-98),(70,-98)]),.138,WASH,.051,.038)
    cx,cy=place1((103.621,-149.9))
    arc(cx,cy,Z+.049,.813,.121,WASH,n=24)
    # The red draughtsman's line deliberately overshoots the blue pencil.
    itinerary=[(402,-150),(391,-149),*roads[1791],*roads[449][4::-1],*roads[302][13:8:-1]]
    p=paper(itinerary)
    drag(p,.612,BRICK,.065,.073,.819)
    drag(p,.206,BRICK,.068,.149,.686)
    for v in (p[0],p[10],p[-1]):
        arc(*v,Z+.071,1.037,.352,BRICK,n=24)
    ink('东门',101.3,14.1,2.951,7.131,BRICK,.041)
    drag([(101.1,16.875),(104.661,20.906),(104.413,28.635)],.195,BRICK,.093,.071)
    ink('摇篮路',63.451,13.214,3.275,11.277,BRICK,.031)
    drag([(62.396,15.474),(59.476,18.115),(67.04,37.961)],.177,BRICK,.095,.059)
    ink('N',78.36,14.953,3.695,3.922,INK,face='衬')
    pigment([(78.50,12.014),(77.11,6.695),(78.49,7.649)],INK,.046)
    contour([(78.50,12.014),(80.043,6.585),(78.49,7.649)],.201,INK,.048,.029)
    arc(78.49,8.379,Z+.041,2.079,.182,MID,n=35)
    for k in range(4):
        a=90.721+k*2.1975
        box(a,4.3,Z+.078,2.1,.7,.021,INK if k%2==0 else PAPER)
    ink('100 m',103.321,4.3,1.695,6.199,INK,face='衬')
    flush('路线一 · 楼座与摇篮路')
def crystal():
    def draw(x,y,rot,s,o):
        def p(a):return off(x,y,rot,a[0]*s,a[1]*s)
        def line(pts,m=MID,w=.271,d=.059,z=.048):
            drag(list(map(p,pts)),w,m,z+o,d)
        A=(-6.,0);B=(6.329,1.73);C=(6.006,25.639);D=(1.439,35.546);E=(-6.417,27.143)
        P=[A,B,C,D,E]
        face([(*p(t),Z+o+.031) for t in P],PAPER)
        line([*P,A],BLACK,.344)
        line([A,(.9,-1.03),B],MID)
        line([C,(1.42,23.42),(-2.79,25.613),E],BLACK,.279)
        line([(.78,-.697),(1.44,23.179),D],INK,.286)
        line([(-3.953,-.112),(-2.79,25.621),D],MID,.228)
        for j in range(22):
            y0=u(1.191,23.217)
            line([(1.304,y0),(u(4.648,6.151),y0+u(.948,2.192))],choice([MID,FADE,SOFT]),u(.092,.263),d=.068)
        for j in range(13):
            y0=u(.405,23.586)
            line([(-6.,y0),(-3.251,y0-1.107)],choice([MID,SOFT]),.166)
        for j in range(7):
            y0=26.018+j*1.01
            line([(1.3,y0),((35.5-y0)*.449+1.201,y0+.388)],SOFT,.162)
        for j in range(4):
            y0=u(-1.,21.538)
            line([(-1.967,y0),(.981,y0-1.216)],choice([FADE,SOFT]),u(.137,.236))
    draw(-67.,8.,.423,1.064,0)
    draw(-55.,5.,-.184,1.424,.029)
    draw(-58.,4.,.087,.885,.052)
    draw(-44.63,4.162,-.568,.679,.073)
    basepoints=[(-97,-9),(-90,1),(-81,2),(-75,9),(-65,10),(-62,7),(-57,9),(-53,5),
        (-44,5),(-40,10),(-35,7),(-31,9),(-28,2),(-23,1),(-18,-7),(-25,-12),(-43,-16),
        (-56,-13),(-72,-17),(-80,-13),(-88,-13),(-97,-9)]
    face([(a,b,Z+.153) for a,b in basepoints[:-1]],FOG)
    drag(basepoints,.442,BLACK,.162,.261)
    drag(basepoints,.226,MID,.162,.412,.751)
    for j in range(293):
        x=u(-94.,-23.83);y=u(-15,9.067)
        if not inside(x,y,basepoints):continue
        m=choice([MID,SOFT,FADE,SOFT,INK])
        t=u(.593,3.621);a=u(.103,1.193)-.309
        pts=[(x,y),circ(x,y,t*.663,a),circ(x,y,t,a-.337)]
        drag(pts,u(.146,.393),m,.169,.142,.443)
        if j%11==0:
            x+=.274;y+=1.81;r=u(.686,1.478)
            p=[(x-r,y),(x+.327,y-.361*r),(x+r,y+.349),(x+.32,y+.936*r)]
            drag(p+[p[0]],.241,BROWN,.176,.081)
            for h in range(4):drag([(x-r,y-h*.44),(x,y-h*.44-r*.451),(x+r,y-h*.44)],.212,BROWN,.175,.076)
    for j in range(27):
        x=u(-89,-47);y=u(-18.65,-13.973)
        drag([(x,y),(x+u(3.532,22.),y+.679)],.211,SOFT,.063,.112)
    ink('石英',-25,48.6,4.91,11.716,INK,.067)
    ink('黄铁矿',-91,25.25,4.524,15.799,BROWN,.108)
    drag([(-17.36,45.231),(-31.9,44.519),(-42.7,39.057)],.237,MID,.204,.051)
    drag([(-42.34,40.445),(-43.447,38.543),(-41.314,38.323)],.219,MID,.204,.05)
    drag([(-98.428,21.348),(-82.573,22.028),(-78.1,13.287),(-75.6,8.71)],.214,BROWN,.21,.068)
    drag([(-77.479,9.3),(-75,7.741),(-74.698,10.657)],.276,BROWN,.21,.061)
    flush('手绘 · 矿石观察笔记')

def chapter():
    ink('地质实习簿',-81.1,72.1,8.173,47.391,INK,.023)
    ink('标本',-32.223,70.917,4.69,10.297,BROWN,.033)
    ink('01',-16.79,71.53,6.474,7.453,BRICK,.014,'衬')
    ink('晶面上，有一道很细的光。',-62.7,-32.72,5.601,73.575,BLACK,.017)
    ink('像清晨翻过山脊的太阳。',-64.7,-47.33,5.693,69.33,BLACK,-.013)
    ink('Q u a r t z',-87.29,-65.163,3.922,23.494,SOFT,.044,'衬')
    ink('F e S ₂',-38.259,-65.418,4.716,15.426,BROWN,.031,'衬')
    ink('路线',21.825,72.361,7.932,17.779,INK,.019)
    ink('01',36.121,72.559,6.507,7.532,BRICK,.005,'衬')
    ink('学院路二十九号',80.378,72.174,6.609,49.89,INK,.031)
    ink('起点',16.694,-8.56,4.959,11.103,BRICK,.034)
    ink('中国地质大学（北京）',64.52,-8.83,6.059,64.879,INK,.015)
    drag([(11.27,-12.133),(18.44,-12.472),(25.371,-12.117)],.272,BRICK,.04,.111)
    flush('手记 · 起点')
    # Different ink, added years later. Appears only in the coda.
    with place('后来 · 回到第一条路线') as memoir:
        ink('后来，我走过很多山。',49.036,-29.374,6.667,69.874,INK,.023)
        ink('最常梦见的，还是这条路。',56.81,-43.472,6.604,82.965,INK,.017)
        drag([(71.03,-48.477),(80.593,-48.615),(96.851,-47.863)],.239,BRICK,.053,.061)
        drag([(78.593,-49.679),(95.371,-48.769)],.194,BRICK,.048,.092)
        memo=flush('手记 · 这条路')
        import autumn
        fan=autumn.blade(press=True)
        fan.location=(43.1,-65.33,Z+.175)
        fan.rotation_euler.z=-.287
        fan.scale=(.526,)*3
        memoir['末页']=True

def build():
    seed('勘测 · 实习簿')
    paint()
    with place('实习簿 · 学院路',X,Y,A,.000026) as o:
        o.scale=(.001,)*3
        o.empty_display_size=12.5
        book()
        ruling()
        plan()
        crystal()
        chapter()
        pencil()

def pencil():
    # Graphite core, cut cedar, six varnished flats, crimped ferrule.
    with place('铅笔 · 野外速写',110.827,.08,-.032,Z+3.606) as o:
        o.rotation_euler.x=.0036
        def hexagon(lo,hi,r,m,r2=None):
            v=[(x*w,y,-z*w) for w,y in ((r,lo),(r2 or r,hi)) for x,z in circle(6)]
            mesh(v,bridge(6)+[tuple(range(5,-1,-1)),tuple(range(6,12))],m)
        hexagon(-62.,61.579,3.896,SHINE)
        hexagon(-75.581,-61.953,1.058,WOODS,3.905)
        rod((0,-79.932,0),(0,-75.514,0),.131,NIB,16,1.205)
        # Each knife cut leaves a slight irregular edge at the paint.
        for i in range(6):
            j=tau/6*i
            def tip(a,y,r):return (r*cos(a),y,r*sin(a))
            a=tip(j,-61.87,3.912);b=tip(j+pi/3,-61.87,3.912)
            c=tip(j+pi/6,u(-61.03,-58.13),3.391)
            face([a,c,b],WOODS)
            rod(a,b,.054,BROWN,6)
        for k in (43.72,46.18,48.289):
            hexagon(k,k+.924,3.945,INK)
        rod((0,58.74,0),(0,69.232,0),3.528,CU,54)
        for k in (58.979,60.187,60.902,62.714,63.431,66.093,66.854,68.65):
            toroid(0,k,0,3.457,.19,CU,'y',48,8)
        rod((0,69.125,0),(0,75.374,0),3.412,SCARLET,36)
        toroid(0,75.21,0,3.184,.217,SCARLET,'y',42)
        flush('铅笔 · 香柏、石墨、橡皮',bevel=.067)
        text('2 B     •     G E O L O G Y',0,8.41,3.398,39.983,1.791,INK,pi/2,.012,'衬',tilt=-pi*.5,bevel=.00032)
