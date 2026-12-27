"""Original pocket compass for the story. Geometry dimensions in millimetres.
A deliberately unbranded design. Not a reproduction of any actual instrument.
"""
from core import *
from materials import mat,new
from surfaces import noise,ramp
COPPER='罗盘 · 旧铜'
DARK='罗盘 · 青铜'
WHITE='罗盘 · 牙色'
BLACK='罗盘 · 黑墨'
RED='罗盘 · 朱漆'
BLUE='罗盘 · 烤蓝'
GOLD='罗盘 · 磨亮口沿'
STEEL='罗盘 · 钢'
ENAMEL='罗盘 · 珐琅'
CLEAR='罗盘 · 表蒙'
OXIDE='罗盘 · 铜绿'
X,Y,A=-.027,-.053,-.194

def paint():
    for name,h,r,m in [(DARK,'2a3630',.424,.758),(COPPER,'b48445',.351,.872),
                       (GOLD,'e5b462',.238,.921),(BLACK,'101d21',.46,.082),
                       (WHITE,'faf4ce',.441,.118),(ENAMEL,'f6e9c4',.312,.224),
                       (RED,'c7230e',.271,.374),(BLUE,'1e4053',.261,.748),
                       (OXIDE,'315847',.49,.634),(STEEL,'b9c1c1',.254,.93)]:
        a=mat(name,h,r,m,coat=.38 if name==ENAMEL else .058)
        nt=a.node_tree;wire=nt.links.new
        b=nt.nodes['Principled BSDF'].inputs
        g=new(nt,'NewGeometry',-1744,433)
        pos=g.outputs['Position']
        p=noise(nt,-1426,636,'蚀斑',pos,360.4,5.2,.679,.552)
        if name in (DARK,COPPER,GOLD):
            a1,a2={DARK:('345952','443e2f'),COPPER:('355750','edcb78'),GOLD:('544630','ffd98a')}[name]
            grain=ramp(nt,-1052,593,'手汗',p,[(.247,a1),(.359,a1 if name!=GOLD else h),(.469,h),(.688,a2)])
            wire(grain,b[0])
            wire(ramp(nt,-986,978,'磨损',p,[(.299,min(.723,2*r)),(.465,1.13*r),(.596,.839*r),(.729,.53*r)]),b['Roughness'])
        ink=noise(nt,-1276,162,'蚀点',pos,4119,5,.591,.188)
        bump=new(nt,'Bump',-354,-52,'微粒');bump.inputs['Distance'].default_value=.000047
        bump.inputs['Strength'].default_value=.46 if name in (DARK,COPPER,OXIDE) else .173
        wire(ink,bump.inputs['Height']);wire(bump.outputs[0],b['Normal'])
    b=mat(CLEAR,'e6f9ff',.109,.94,spec=.552)
    nt=b.node_tree;wire=nt.links.new
    node=nt.nodes['Principled BSDF'];node.location=(-42,64)
    tr=new(nt,'BsdfTransparent',-286,372,'透光')
    tr.inputs[0].default_value=(.914,.956,.962,1)
    f=new(nt,'Fresnel',-482,717,'视角');f.inputs[0].default_value=1.438
    mix0=new(nt,'MixShader',289,319,'轻薄反射')
    wire(f.outputs[0],mix0.inputs[0]);wire(tr.outputs[0],mix0.inputs[1]);wire(node.outputs[0],mix0.inputs[2])
    out=nt.nodes['Material Output'];out.location=(577,319)
    wire(mix0.outputs[0],out.inputs[0])

def print_on(word,x,y,z,w,h,m,a=0,face='衬'):
    return text(word,x,y,z,w,h,m,a,.005,face,tilt=-pi/2,bevel=.0007)

def screw(x,y,z,r):
    th=u(-pi,pi)
    pole(x,y,z,.157,r,STEEL,32)
    toroid(x,y,z+.097,r-.046,.082,GOLD,n=32)
    box(x,y,z+.159,r*1.89,r*.175,.025,BLACK,th)

def case():
    # The lid opens to the left. Both halves have a curved bearing surface.
    pole(0,0,0,5.51,24.81,DARK,192)
    lathe(0,0,[(0.,24.37),(.252,25.468),(.677,26.442),(1.499,26.997),
                 (2.428,27.221),(3.662,27.226),(4.44,27.0),(4.78,26.983),
                 (7.91,26.86),(8.34,26.59),(8.714,26.04),(8.761,25.02),
                 (8.416,24.22),(7.99,23.86),(5.3,23.11)],COPPER,192)
    for j,z in enumerate((1.12,2.11,3.711,4.289,5.416,5.83,7.349,7.61,7.983)):
        toroid(0,0,z,(26.747,27.078,27.177,27.012,26.991,26.951,26.887,26.921,26.831)[j],.125 if j in (0,5,6,8) else .19,DARK if j in (2,3,7) else GOLD,n=168,k=7)
    for j in range(214):
        a=tau*j/214
        box(27*cos(a),27*sin(a),6.59,.191,.192,1.12,GOLD if j%3==0 else COPPER,a)
    pole(0,0,4.956,.852,23.529,BLACK,192)
    arc(0,0,5.811,22.163,1.895,COPPER,n=192)
    for r in (21.312,22.842,23.297):toroid(0,0,5.914,r,.139,GOLD,n=192)
    for i in range(3):
        a=pi/4+tau*i/3
        screw(22.103*cos(a),22.103*sin(a),5.843,.562)
    for j in range(3):
        y=-7.5+j*5
        rod((-28.212,y,4.059),(-28.212,y+4.91,4.059),1.948,DARK if j==1 else COPPER,28)
        box(-28.09+1.89*(1 if j==1 else -1),y+2.459,3.764,5.82,4.9,1.904,DARK)
    rod((-28.212,-7.713,4.059),(-28.212,7.781,4.059),.864,GOLD,28)
    # Flattened swivel ring and winding screw
    box(28.47,0,4.449,4.021,6.731,3.363,DARK)
    rod((26.9,0,4.31),(32.16,0,4.31),2.232,COPPER,36)
    for i in range(8):toroid(30.96+.312*i,0,4.31,2.45,.168,GOLD if i in (0,7) else COPPER,'x',42)
    toroid(35.441,0,4.278,4.307,.747,COPPER,n=64,k=12)
    flush('罗盘 · 旋纹、调节轮与转轴',bevel=.042)
    with place('镜盖',-56.37,0):
        pole(0,0,0,1.819,24.513,DARK,192)
        lathe(0,0,[(0,24.47),(.33,25.75),(1.112,26.757),(2.312,27.103),(3.929,27.064),
                    (4.438,26.263),(4.439,25.213),(4.014,24.64),(1.236,23.518)],COPPER,192)
        for z,r,d,k in [(2.767,27.114,.188,GOLD),(3.13,27.181,.143,DARK),(4.333,26.139,.182,GOLD),
                       (1.932,23.264,.446,GOLD),(1.941,22.48,.286,DARK)]:
            toroid(0,0,z,r,d,k,n=176,k=10)
        face([(21.92*i,21.92*j,1.841) for i,j in circle(168)],STEEL)
        box(0,0,1.862,.117,43.59,.036,DARK)
        for i in range(-16,17):
            w=1.614 if i%4==0 else .771
            box(0,i,1.863,w,.095,.037,WHITE)
        box(-27,0,2.581,3.641,5.188,1.232,COPPER)
        for x in (-16.617,16.617):
            screw(x,16.311,2.22,.65)
        flush('罗盘 · 观测镜',bevel=.042)
def faceplate():
    z=5.891
    pole(0,0,5.756,z-5.756,20.987,ENAMEL,160)
    for radius,width,k in [(20.536,.217,BLACK),(20.244,.092,BLACK),
            (18.012,.074,COPPER),(13.639,.121,BLACK),(13.294,.152,GOLD),
            (11.759,.081,BLUE),(7.297,.095,RED),(3.172,.177,COPPER)]:
        arc(0,0,z+.007,radius,width,k,n=192)
    for j in range(360):
        a=radians(90-j)
        w,d=(.126,2.19) if j%10==0 else (.111,1.717) if j%5==0 else (.071,.993)
        m=RED if j%90==0 else BLACK
        r=20.112-.5*d
        box(r*cos(a),r*sin(a),z+.014,d,w,.014,m,a)
        if j%10==0:
            r=16.638
            print_on(str(j),r*cos(a),r*sin(a),z+.021,len(str(j))*.758,1.173,m,a-pi*.5)
        if j%45==0:
            r=14.596
            tag=['N','NE','E','SE','S','SW','W','NW'][j//45]
            print_on(tag,r*cos(a),r*sin(a),z+.023,1.387 if len(tag)==1 else 1.807,
                     1.316 if len(tag)==1 else 1.138,RED if not j else BLUE,a-pi*.5)
        if j%30==0:
            r=12.392
            arc(0,0,z+.015,r,.776,GOLD if j%60 else BLUE,a,a+pi/6,n=18)
    for j in range(16):
        a=tau*j/16
        length=11.663 if j%4==0 else 8.91 if j%2==0 else 6.43
        width=1.671 if j%4==0 else 1.125 if j%2==0 else .833
        def axis(x,y):return (*off(0,0,a,x,y),z+.03)
        for k in (-1,1):
            p=[axis(1.485,0),axis(length,0),axis(3.343,width*k)]
            face(p if k==1 else p[::-1],BLUE if k==1 else COPPER)
    flush('罗盘 · 方位花和刻线')
    # Raised magnetised needle pivots above the rose.
    with place('定向 · 磁针',z=6.729) as bearing:
        for k,m in ((1,RED),(-1,BLUE)):
            outline=[(-1.49*k,0,0),(-.739*k,6.591*k,0),(.016*k,18.794*k,0),
                     (.729*k,6.549*k,0),(1.563*k,0,0)]
            ridge=(0,1.921*k,.517)
            mesh([*outline,ridge],[(j+1,j,5)for j in range(4)],m)
            face(outline,m)
            rod((0,1.94*k,.492),(0,16.581*k,.07),.026,WHITE,5)
        pole(0,0,-.846,1.397,1.859,COPPER,48)
        toroid(0,0,.519,1.513,.312,GOLD,n=48,k=10)
        toroid(0,0,.659,.892,.182,BLUE,n=48,k=9)
        blob(0,0,.618,.703,.703,.418,RED,n=32,rings=14)
        flush('朱砂 · 蓝钢',bevel=.014)
        bearing.empty_display_size=2.721
        bearing.rotation_euler.z=-A+.041
    face([(23.943*i,23.943*j,7.965) for i,j in circle(168)],CLEAR)
    flush('罗盘 · 玻璃罩').visible_shadow=False

def build():
    paint()
    with place('野外仪器 · 罗盘',X,Y,A,.000032) as o:
        o.scale=(.001,)*3;o.empty_display_size=17.325
        case()
        faceplate()
