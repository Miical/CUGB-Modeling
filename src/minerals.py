"""金石坪与摇篮石。外形控制线取自十四个独立全景，岩石几何、脉理和岩点均为程序生成。"""
from craft import *
from materials import mat,new
from mathutils.noise import noise
from understory import shrub,grass,meadow,border,hedge,boulder
from botany import tree
import campus as ca
import park

# Panorama, location on 摇篮路, legend and sRGB rock palette.
ores={int(k):v for k,v in json.loads((DATA/"ores.json").read_text()).items()}
rocks=[
    (64, 68.828, '蚀变岩型金矿石', '696854 959078 b5b5a5 e7dab0'),
    (65, 84.026, '石英脉型金矿石', '383736 655e58 948e8b dccba0'),
    (66, 97.329, '斑岩型铜矿石', '63482e a78350 69566a 514478 426565'),
    (67, 113.372, '矽卡岩型铜矿石', '292522 59483c 756651 888471'),
    (68, 127.652, '矽卡岩型铜多金属矿石', '40382c 61563f 857454 b69d77'),
    (69, 141.831, '铜金矿石', '49423b 817568 9d876b b5a891'),
    (70, 156.225, '铜镍硫化物矿石', '0e1418 232629 494747 666561'),
    (71, 169.984, '矽卡岩型铅锌矿石', '222226 3d3c40 60595a 939493'),
    (72, 183.247, '锑铅锌矿石', '241f1d 443c31 706053 a38f73'),
    (75, 197.447, '矽卡岩型铜铅锌矿石', '433b34 756a56 918668 b5a483'),
    (73, 214.985, '矽卡岩型多金属矿石', '3a322c 63503c 756452 a8937c'),
    (74, 228.888, '玢岩型铁矿石', '292422 524a45 6b685e 8c8270'),
    (76, 243.344, '斑岩型钼铜矿石', '563b24 836646 a28763 c6b77e'),
    (77, 257.246, '矽卡岩型钼多金属矿石', '211f20 403b39 64574d 8c867c'),
]
def strata(name,palette,s,kind):
    ident='标本 · '+name
    sw=palette.split()
    shiny=kind in (65,66,67,70,71,77)
    ob=mat(ident,sw[1],.427 if shiny else .635,.186 if shiny else .032,coat=.08 if shiny else .017)
    nt=ob.node_tree;l=nt.links.new
    out=nt.nodes.get('Principled BSDF').inputs
    geom=new(nt,'TexCoord',-1530,153)
    def tex(f,x,y,distort,det=5):
        m=new(nt,'TexNoise',x,y)
        m.inputs['Scale'].default_value=f;m.inputs['Distortion'].default_value=distort
        m.inputs['Detail'].default_value=det;m.inputs['Roughness'].default_value=.654
        l(geom.outputs['Object'],m.inputs[0])
        return m.outputs[0]
    if kind in (34,66):
        # The flake-like texture and dark fissures run up the face,
        # along the long axis. Preserve the coordinate system of the stone.
        layer=new(nt,'VectorMath',-1413,61);layer.operation='MULTIPLY'
        layer.inputs[1].default_value=(1.44,1.054,.536) if kind==34 else (1.214,.984,.765)
        l(geom.outputs['Object'],layer.inputs[0])
        prev=tex
        def tex(*args):
            f=prev(*args)
            l(layer.outputs[0],f.node.inputs[0])
            return f
    field=tex(s,-1215,707,.381,6.34)
    ramp=new(nt,'ValToRGB',-963,684);r=ramp.color_ramp
    r.elements.remove(r.elements[1])
    for i,c in enumerate(sw):
        f=[.27,.478,.63,.729][i] if len(sw)==4 else [.3,.444,.536,.641,.739][i]
        point=r.elements.new(f) if i else r.elements[0];point.position=f;point.color=rgb(c)
    l(field,ramp.inputs[0])
    chips=tex(57.16,-1210,-96,.323)
    vein=tex(.812,-1210,319,1.584)
    vr=new(nt,'ValToRGB',-881,211);v=vr.color_ramp
    v.elements[0].position=.459;v.elements[1].position=.476
    v.elements.new(.488).color=(0,0,0,1)
    v.elements.new(.539).color=(0,0,0,1)
    v.elements.new(.544).color=(.64,.64,.64,1)
    v.elements.new(.553).color=(0,0,0,1)
    l(vein,vr.inputs[0])
    tint=new(nt,'MixRGB',-595,530);tint.inputs[2].default_value=rgb('6d987f' if kind==66 else 'ad8760' if shiny else 'b6b298')
    mult=new(nt,'Math',-593,201);mult.operation='MULTIPLY';mult.inputs[1].default_value=.547 if kind==66 else .714 if kind==34 else .44
    l(vr.outputs[0],mult.inputs[0]);l(mult.outputs[0],tint.inputs[0]);l(ramp.outputs[0],tint.inputs[1])
    speck=new(nt,'MixRGB',-213,496);speck.blend_type='OVERLAY';speck.inputs[0].default_value=.863
    l(tint.outputs[0],speck.inputs[1]);l(chips,speck.inputs[2]);l(speck.outputs[0],out['Base Color'])
    bump=new(nt,'Bump',-575,-128);bump.inputs['Distance'].default_value=.027;bump.inputs['Strength'].default_value=.847
    l(chips,bump.inputs['Height'])
    rough=new(nt,'Bump',-229,-196);rough.inputs['Distance'].default_value=.219;rough.inputs['Strength'].default_value=.67
    l(field,rough.inputs['Height']);l(bump.outputs[0],rough.inputs['Normal']);l(rough.outputs[0],out['Normal'])
    if kind==34:
        rough.inputs['Distance'].default_value=.118
        bump.inputs['Distance'].default_value=.013
        # Recessed vertical joints with a darker weathering rim.
        rift=tex(.605,-1201,-487,1.139,4.131)
        rr=new(nt,'ValToRGB',-849,-467);cr=rr.color_ramp
        cr.elements[0].position=.471;cr.elements[0].color=(1.,1.,1.,1.)
        cr.elements[1].position=.499;cr.elements[1].color=(.32,.29,.273,1.)
        cr.elements.new(.506).color=(.687,.633,.503,1)
        cr.elements.new(.518).color=(1.,1.,1.,1.)
        l(rift,rr.inputs[0])
        joint=new(nt,'MixRGB',-15,165);joint.blend_type='MULTIPLY';joint.inputs[0].default_value=.788
        l(speck.outputs[0],joint.inputs[1]);l(rr.outputs[0],joint.inputs[2]);l(joint.outputs[0],out['Base Color'])
        cut=new(nt,'Bump',-18,-359);cut.inputs['Distance'].default_value=.019
        l(rr.outputs[0],cut.inputs['Height']);l(rough.outputs[0],cut.inputs['Normal']);l(cut.outputs[0],out['Normal'])
        nt.nodes['Principled BSDF'].location=(244,179)
        nt.nodes['Material Output'].location=(573,155)
    return ident
def carved(w,d,h,skew,widths,m,k):
    n=82 if k!=34 else 288
    N=n//2+6
    v=[];f=[]
    start=V((u(1,21),u(5,26),u(2,18)))
    peak=u(-.33,.33)
    # A broken superellipse, sliced into five strata and roughened at four scales.
    power=u(.678,.936)
    def signed(q):return copysign(abs(q)**power,q)
    for j in range(N+5):
        for i in range(n):
            a=tau/n*(i+u(-.289,.289))
            b=min(j,N)/N
            b=clamp(b+(u(-.31,.31)/N if j and j<N else 0))
            t=4*b;ind=min(3,int(t))
            width=mix(widths[ind],widths[ind+1],t-ind)
            amount=1-max(0,j-N)*.217
            x=signed(cos(a))*width*amount*.48
            y=signed(sin(a))*(width*.71+.29)*.5*amount
            z=b*(.975+x*peak*.133)+.006*max(0,j-N)
            off=start+V((x*2.511,y*2.186,z*3.78))
            def relief(s):return noise(off*s,noise_basis='PERLIN_ORIGINAL')
            e=relief(1)*.174+abs(relief(2.73))*.098+relief(5.7)*.044+relief(12.13)*.021
            scale=1+e*(.629 if k==34 else 1.18)
            X=w*(x*scale+skew*(b-.355)+.046*sin(b*6.8))
            Y=d*(y*scale+.022*sin(b*8.43))
            Z=h*max(0,z+min(.38,b)*(e-.033))
            if k==34 and Y>.119:
                # A planed, lightly striated surface under the two vertical characters.
                # P033: lettering is on the left panel. The older visible
                # right cheek folds back towards a deep, nearly upright split.
                front=clamp((Y-.119)*2.828)*clamp((4.346-Z)*1.772)*clamp((Z+.087)*1.748)
                joint=X+.226-.101*sin(Z*1.458)-.179*e-.025*sin(12.*Z)
                Y+=front*(.227*exp(-((joint+.49)/.61)**2)-.211*exp(-(joint/.108)**2)
                          +.113*exp(-((joint-.279)/.123)**2)+.119*relief(2.1))
                f0=clamp((1.79-X)/.224)*clamp((X-.008)/.296)*clamp((Z-.111)*1.213)*clamp((3.818-Z)*2.16)
                Y=mix(Y,1.235+.019*e-.037*Z,f0)
            v.append((X,Y,0 if not j else Z))
        if j:
            for i in range(n):
                a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
                f.extend([(a,b,a+n),(a+n,b,b+n)] if (i+j)%2 else [(a,b,b+n),(a,b+n,a+n)])
    m0=n*(N+4);f.extend([tuple(reversed(range(n))),tuple(range(m0,m0+n))])
    mesh(v,f,m,k==34)
# Original visitor prompts. Localities only where R021 or R168 supports
# the association. These are not transcripts of the full labels.
prompts={
64:('金矿石并不总呈现金黄色','在浅色围岩中寻找细小的金属光泽'),
65:('寻找与围岩色调不同的石英脉','顺着脉体的边缘，追踪它在岩石中的走向'),
66:('西藏驱龙的这件铜矿石色彩丰富','蓝色的蓝铜矿与绿色的孔雀石可以同场相见'),
67:('请对比深浅两种色带的交界处','换个观察角度，留意金属矿物反光的变化'),
68:('同一块矿石可以含有多种金属','观察不同色块是交错相连，还是散布其间'),
69:('四川拉拉的标本同时含有铜与金','沿断面观察浅色细脉怎样穿过深色矿物'),
70:('这件深色标本来自甘肃金川','岩浆型矿床中有铜和镍等金属的硫化物'),
71:('河南栾川出产的铅锌矿石','找一找粗大晶体上能反射光线的平面'),
72:('来自青藏高原扎西康矿区','观察金属光泽在深色矿石表面的分布'),
73:('不同金属矿物常在一处共生','看看浅色细脉在边缘处是否发生了弯折'),
74:('标本来自长江中下游的凹山铁矿','比较这件铁矿石和邻近铜矿石的表面光泽'),
75:('这件标本来自云南金厂河','尝试分辨矿石中不同颜色的矿物集合体'),
76:('在斑岩型矿石中寻找细密的脉络','顺着裂隙的方向，比较脉体的宽窄和疏密'),
77:('河南栾川的钼多金属矿石','观察标本表面粗大的脉体和褶皱纹理')}
def plaque(name,i,x,y):
    # Positive y = the visitor. Mouth of plate is the local origin.
    # All legends are typeset observation notes, not scans of signs.
    with place(name+' · 指示架',x,y,.0,z=.016):
        base(0,-.116,-.035,.584,.35,.054,'铅灰')
        for s in [-1,1]:
            bar((s*.303,-.306,.01),(s*.303,-.009,.823),.028,.021,'不锈钢')
            bar((s*.295,-.287,.059),(s*.295,-.028,.063),.031,.028,'亮钢')
        box(0,-.016,.417,.649,.032,.825,'银灰')
        # Strata and angular ore monogram cut into the stainless plaque
        def stroke(points,m='铅灰',r=.004):
            path([(u,.0007,v) for u,v in points],r,m,5)
        for s in (-1,1):
            stroke([(.039*s,.681),(.104*s,.681),(.104*s,.405),(.033*s,.477),(.033*s,.622),(.073*s,.622)])
            stroke([(.073*s,.585),(.073*s,.483)],'深铝',.0031)
            stroke([(.003*s,.68),(.003*s,.646)],'深铝',.01)
            stroke([(.081*s,.401),(.004*s,.401)])
        for j in range(3):
            stroke([(u,.145+.047*j+.034*sin(u*13.2+j*.68)+.018*cos(u*22))
                    for u in np.linspace(-.317,.317,45)],'铅灰',.0047)
        a=atan2(.254,.301);H=hypot(.254,.301)
        def P(i,b,l=0):
            return i,-sin(a)*b+cos(a)*l,.829+cos(a)*b+sin(a)*l
        corners=[P(i,j) for i,j in ((.325,0),(-.325,0),(-.325,H),(.325,H))]
        face(corners,'白铝')
        for j in range(4):rod(corners[j-1],corners[j],.007,'亮钢',6)
        text(name,*P(0,.265,.005),min(.463,len(name)*.041),.042,'玄',pi,.0011,tilt=-a,bevel=.00024)
        text('中国地质大学',*P(.184,.351,.005),.192,.022,'深铝',pi,.0009,'书',tilt=-a,bevel=.000063)
        rod(P(.306,.317,.006),P(-.307,.317,.006),.0017,'铅灰',5)
        for j,body in enumerate(prompts[i]):
            text(body,*P(0,.183-j*.041,.0047),len(body)*.0211,.0211,'玄',pi,.00062,tilt=-a,bevel=0)
        rod(P(.259,.097,.007),P(-.259,.097,.007),.00094,'银灰',5)
        num=1+next(q for q,item in enumerate(rocks) if item[0]==i)
        text('金石坪   /   %02d     摇篮路南侧'%num,*P(.118,.052,.005),.297,.018,'深蓝',pi,.00063,tilt=-a,bevel=0)
        for j in range(6):
            base_x=-.151-.022*j
            rod(P(base_x,.033,.005),P(base_x,.051+.008*j,.005),.006,'深蓝',4)
        flush(name+' · 解说牌')

def specimen(i,m,record):
    # The x-axis is constrained by the front view. Depth, rear cavities
    # and texture are interpreted. Duplicate base vertices have been avoided
    # to keep silhouettes clean when viewed at glancing angles.
    n=102;N=101 if i==77 else 74
    start=V((u(1,21),u(5,26),u(2,18)))
    power={64:.799,67:.453,68:.64,70:.739,73:.681,75:.772,76:.758}.get(i,u(.814,1.08))
    def sign(q):return copysign(abs(q)**power,q)
    rows=record['rings'];mx=max(q[2]for q in rows)
    v=[];f=[]
    for j in range(N+5):
        for k in range(n):
            b=clamp((j+(u(-.241,.241) if j and j<N else 0))/N)
            row=next(l for l in range(1,len(rows)) if b<=rows[l][0])
            a0,x0,w0=rows[row-1];a1,x1,w1=rows[row]
            t=(b-a0)/(a1-a0)
            width=mix(w0,w1,t)*(.936 if i in (64,68,72,77) else 1.0)
            a=tau/n*(k+u(-.232,.232))
            close=1-max(0,j-N)*.208
            X=sign(cos(a))*close
            Y=sign(sin(a))*close
            p=start+V((X*1.367,Y*1.35,b*(5.37 if i==77 else 3.716)))
            def detail(s):return noise(p*s,noise_basis='PERLIN_ORIGINAL')
            broken=.164*detail(1.07)+abs(detail(2.49))*.086+detail(5.68)*.034+detail(13.71)*.019
            effect=.817 if i in [65,67,68,70] else 1.183 if i in [64,66,75,77] else 1.0
            e=effect*(broken-.014)
            depth=record['d']*pow(width/mx,.573)
            # Separate broad joints, including the distinct V at the tip of 077
            x=mix(x0,x1,t)+X*width*.5*(1+e)
            y=Y*depth*.5*(1+1.45*e)+record['center']+sin(b*4.993)*.041
            z=b+min(1,b*3.3)*e*.295+max(0,j-N)*.002
            if i==77:
                q=x+.216-.083*sin(b*11)
                y-=.148*exp(-174*q*q)*max(0,Y)
                z-=.062*exp(-165*q*q)*max(0,b*5.02-4.09)
            if i==66 and Y>.14:
                # Irregular westward cleft and broken azurite field
                y-=.138*exp(-144*(x-.18+.084*b)**2)*Y
            if i==67:z+=.024*Y*max(0,2*b-1)
            v.append((x,y,z*record['h']))
        if j:
            for k in range(n):
                a=(j-1)*n+k;b=(j-1)*n+(k+1)%n
                f.extend([(a,b,a+n),(a+n,b,b+n)] if (k+j)%2 else [(a,b,b+n),(a,b+n,a+n)])
    q=n*(N+4)
    f.extend([tuple(reversed(range(n))),tuple(range(q,q+n))])
    mesh(v,f,m,False)

def pedestal(i,X,Y,name,palette):
    rec=ores[i]
    with place('%03d · '%i+name,X,Y,z=.118) as anchor:
        anchor['全景']=i;anchor['说明']='按全景边角和正面控制线校准。背面和深度估计。程序生成纹理。'
        W=rec['w'];z=rec['z']
        slab(0,-1.069,0,W+.175,4.827,.121,'坪面')
        for s in [-1,1]:
            x=(W*.5+.134)*s
            box(x,.663,-.054,.115,1.371,.155,'门石')
            box(x,-1.744,.003,.115,3.484,.191,'门石')
        box(0,-3.428,.104,W+.283,.147,.382,'石板')
        box(0,-3.419,.292,W+.342,.177,.034,'门石')
        box(-W*.319,-3.118,.099,.472,.583,.333,'石板')
        slab(-W*.319,-3.118,.297,.488,.579,.045,'门石')
        base(0,0,-.012,W,W,z+.011,'红石素面')
        flush(name+' · 荥经红花岗岩',bevel=.005)
        slab(0,0,z,W-.009,W-.009,.003,'矿台')
        flush(name+' · 磨光面')
        plaque(name,i,rec['x'],rec['y'])
        m=strata(name,palette,2.714 if i!=66 else 1.55,i)
        seed(i)
        with place(name+' · 石体',z=z-.004):
            specimen(i,m,rec)
            flush(name+' · 岩块')
def grades():
    # The lawn rises toward the fence. Give every pale edging a solid
    # exposed face and lift the grass accordingly. Leave the plinth pads flat.
    seed('金石坪 · 地平')
    slope=.055
    def xy(x,q):return ca.along(302,x,-11.648+q)[:2]
    def h(q):return .123+slope*max(-q,0)
    def ribbon(x,X,q,Q,top,depth,m):
        p=[(*xy(t,u),top(u))for t,u in [(x,q),(X,q),(X,Q),(x,Q)]]
        mesh([(a,b,z-depth)for a,b,z in p]+p,boxfaces,m)
    inset=lambda w:ores[w]["w"]*.5+.196
    bounds=[(x-inset(w),x+inset(w))for w,x,*_ in rocks]
    paths=[(203.194,209.605)]
    # The opening is between 075 and 073. The strip continues behind 070.
    for a,b in paths:
        ribbon(a,b,-3.014,2.501,lambda q:.142-.003*q,.114,'石板')
        for x in (a,b):ribbon(x-.064,x+.064,-2.793,2.451,lambda q:.157-.003*q,.132,'门石')
    rows=[]
    for a,b in zip([56.346]+[x[1]for x in bounds],[x[0]for x in bounds]+[270.861]):
        if b<a+.17:continue
        x=a
        for A,B in sorted(paths):
            if x<A and A<b:
                rows.append((x,A-.043))
                x=B+.043
        if b>x+.117:rows.append((x,b))
    for j,(x,X) in enumerate(rows):
        for a,b in [(-2.793,0),(0,2.44)]:
            ribbon(x,X,a,b,h,.186,'芝草')
            for t in (x,X):ribbon(t-.073,t+.073,a,b,lambda q:h(q)+.039,.235,'门石')
        ribbon(x,X,2.347,2.461,lambda q:.153,.149,'门石')
        ribbon(x,X,-1.823,-1.707,lambda q:.279,.196,'花岗灰')
        if X-x>6:
            jx=(x+X)*.5
            for a,b in [(-1.71,0),(0,2.352)]:
                ribbon(jx-.08,jx+.08,a,b,lambda q:h(q)+.012,.055,'石粉')
        # Restrained chains and mowing boundary pins (R598, P071l).
        if X-x>1.58:
            n=ceil((X-x-.73)/2.024)
            for k in range(n+1):
                p=xy(mix(x+.38,X-.35,k/n),-.856)
                pole(*p,.163,.337,.013,'铁艺',7)
                blob(*p,.496,.022,.022,.022,'门铜',8,4)
                if k:
                    path([((1-t)*q[0]+t*p[0],(1-t)*q[1]+t*p[1],.481-.069*sin(t*pi))for t in np.linspace(0,1,7)],.006,'铁艺',5)
                q=p
    for x,q,r in [(181.385,.457,.323),(256.176,3.057,.369),(94.705,-.42,.309),(266.535,.815,.289),(268.73,-1.526,.316),(213.557,3.613,.36)]:
        z=h(q)+.009 if q<2.4 else .103
        p=xy(x,q)
        pole(*p,z-.11,.121,r+.053,'花岗灰',36)
        pole(*p,z+.012,.011,r,'铁艺',32)
        pole(*p,z+.023,.008,r*.91,'铅灰',32)
        arc(*p,z+.034,r*.78,.012,'烟',n=32)
        for j in range(21):
            a=tau*j/21
            box(*circ(*p,r*.631,a),z+.031,.083,.016,.009,'烟',a)
    for x in [78.16,101.673,133.116,150.336,163.342,180.471,192.63,200.975,211.491,222.365,235.61,247.611]:
        X,Y=xy(x,-2.351)
        pole(X,Y,.08,2.519,.058,'深铝',12)
        lathe(X,Y,[(1.841,.051),(2.118,.081),(2.545,.141),(2.617,.15)],'深铝',14)
        pole(X,Y,2.616,.438,.151,'矿道琥珀',14,.138)
        pole(X,Y,3.048,.039,.139,'银灰',14,.108)
        from lighting import practical
        practical('展带庭灯',(X,Y+.121,2.703),76,(1,.853,.56),.141,range_m=8.717)
    # R602_004 looks west from the bamboo end. The railing, in front
    # of the high fence, is lower than the adjacent short lamps.
    x,X=251.567,270.716
    y=-41.314
    for q in np.linspace(x,X,16):
        box(q,y,.221,.201,.169,.175,'水泥')
        box(q,y,.694,.053,.064,.837,'青栏')
    for q in (.404,.996):strip(x,y,X,y,q,.033,.032,'青栏')
    for q in np.linspace(x,X,222):
        pole(q,y+.022,.302,.805,.011,'青栏',5)
    flush('金石坪 · 坡地树池、过水槽、铁索与短灯')
    for a,b in rows:
        if b-a<.911:continue
        if a<251.567:
            hedge(*xy(a,-2.168),*xy(min(251.567,b),-2.168),.952,.876,.225)
        for q in [-1.107,.416,1.589]:
            meadow(*xy((a+b)*.5,q),b-a-.263,1.156,.703,h(q)-(.034 if q<0 else .004),'草',.958)
    for x in [59.919,62.171,66.13,71.34,79.617,88.145,93.994,103.635,109.611,118.311,123.19,130.314]:
        tree('龙柏',*xy(x,-2.391),u(6.11,8.22),.981,.231)
    for x in (154.36,196.021,221.631,250.372,255.747):
        tree('毛白杨' if x<230 else '国槐',*xy(x,-2.523),u(11.3,16.2),1.,.175)
    for i in range(147):
        tree('竹',u(251.662,270.604),u(-42.558,-41.412),u(3.73,6.33),.834,.116)

def build():
    park.init()
    collection('03 · 图书与文化/金石坪 · 十四件标本')
    seed('金石坪')
    mat('青栏','266453',.437,.239)
    mat('芝草','607e31',.808,grain=(12.661,.882,.016))
    mat('矿道琥珀','e6ca84',.391,.028,.196)
    from materials import grid
    grid('坪面','d4c8b1','bcb3a7','92877b',.296,.3,.0056,.622,.5)
    grid('坪外砖','a59e8c','887f70','595348',.104,.211,.0067,.693,.5)
    mat('红石素面','934a3b',.306,.091,grain=(39,.32,.0013),coat=.174)
    mat('矿台','a25142',.161,.128,grain=(65,.307,.0007),coat=.27)
    for x,X in [(56.34,180.03),(180.03,270.861)]:
        y=ca.along(302,x,-11.648)[1];Y=ca.along(302,X,-11.648)[1]
        strip(x,y,X,Y,.026,4.873,.114,'草坪')
        for i in [-1,1]:
            strip(x,y+i*2.44,X,Y+i*2.44,.107,.097,.121,'门石')
        strip(x,y+3.399,X,Y+3.399,.101,1.947,.092,'坪外砖')
        strip(x,y-3.17,X,Y-3.17,.087,1.431,.152,'院铺')
    flush('摇篮路 · 南侧展带与石径')
    for i,x,name,palette in rocks:
        y=ca.along(302,x,-10.614)[1]
        pedestal(i,x,y,name,palette)
    collection('06 · 植物/金石坪 · 草坪与绿篱')
    grades()
    collection('03 · 图书与文化/金石坪 · 十四件标本')
    with place('金石坪 · 东界标',262.98,-37.814,pi+.162,.117):
        base(0,0,-.072,.397,.074,1.571,'银灰')
        box(0,-.045,1.061,.524,.104,.496,'白铝')
        box(0,-.038,1.445,.502,.146,.021,'白铝')
        box(0,-.038,.224,.421,.096,.301,'白铝')
        text('金石坪',0,-.099,.997,.441,.144,'深铝',0,.002,'楷',bevel=.0007)
        text('中国地质大学',-.005,-.099,1.193,.344,.061,'玄',0,.002,'书',bevel=.0003)
        for s in (-1,1):
            path([(.013*s,-.043,.603),(.011*s,-.043,.722),(.093*s,-.043,.722),(.093*s,-.043,.504),(.037*s,-.043,.566),(.037*s,-.043,.679),(.063*s,-.043,.679)],.007,'铅灰',5)
    cradle()

def cradle():
    # P033 looking NW at the corner and P034 looking west. The earlier
    # fence in R646_019 is interrupted by three rows of pavers in P033.
    collection('03 · 图书与文化/摇篮石')
    seed('摇篮')
    park.init()
    cx,cy=-1.946,-16.049
    r=4.011
    angle=-2.258
    arcpts=[circ(cx,cy,r,-pi/2+pi/2*k/28)for k in range(29)]
    extrude([(-6.63,cy-r)]+arcpts+[(cx+r,-6.911),(-6.69,-6.911)],-.023,.195,'草坪')
    slab(-23.717,-18.489,.171,34.129,3.131,.189,'草坪')
    slab(-42.264,-20.665,.172,4.717,1.505,.168,'草坪')
    outline=[(-43.748,-21.429),(-40.72,-21.429),(-39.618,cy-r)]+arcpts+[(cx+r,-6.92)]
    for p,q in zip(outline,outline[1:]):
        strip(*p,*q,.118,.147,.159,'门石')
    def rail(A,B):
        for z in [.225,.355]:strip(*A,*B,z,.032,.038,'木板')
        a=atan2(B[1]-A[1],B[0]-A[0])
        n=ceil(hypot(A[0]-B[0],A[1]-B[1])/.14)
        for k in range(n):
            t=k/n;x=mix(A[0],B[0],t);y=mix(A[1],B[1],t)
            box(x,y,.306,.065,.04,.312,'柚木',a)
    for p,q in [(outline[0],outline[1]),(outline[1],outline[2]),(outline[2],arcpts[0]),(arcpts[-1],outline[-1]),((-4.945,-10.144),(2.016,-10.144))]:
        rail(p,q)
    for k in list(range(3))+list(range(25,28)):rail(arcpts[k],arcpts[k+1])
    flush('摇篮石 · 弧形转角与木篱')
    if '铁盖' in mats:
        cover=ca.manhole()
        for x,y,s in [(1.745,-18.336,.979),(2.66,-15.94,1.015)]:
            put(cover,(x,y,.0936),.611,s)
    with place('摇篮 · 中北路西侧',cx,cy,angle,.169) as anchor:
        anchor.scale=(.668,)*3
        anchor['形态依据']='P033、H0292、R646_019。三排踏步；字形和风化纹理为近似。'
        mat('朱砂','a00c12',.462,.026,.052)
        m=strata('摇篮石','3f4340 6a6d65 918f84 d5d0b4',1.393,34)
        carved(4.037,2.713,4.327,.058,[1.079,1.062,.906,.696,.462],m,34)
        flush('摇篮 · 立石')
        for j in range(2):
            z=2.636-1.002*j
            text('摇篮'[j],.717,1.244-.037*z,z,.726,.919,'朱砂',pi,.011,'书',tilt=-.037,bevel=.0023)
        for j,s in enumerate('温家宝'):
            z=1.88-j*.363
            text(s,1.308,1.245-.037*z,z,.243,.296,'朱砂',pi,.009,'书',tilt=-.037,bevel=.001)
        for j in range(5):
            for s in range(3):
                slab((j-2)*.978,2.386+s*1.008,.029,.817,.802,.113,'石粉',u(-.027,.027))
        flush('踏步 · 三排十五块石板')
    for x,y,s in [(-2.864,-13.212,'紫叶李'),(.618,-13.019,'国槐'),(-10.217,-18.883,'白蜡'),(-21.735,-18.8,'国槐')]:
        tree(s,x,y)
    for x in [-6.716,-14.532,-29.912]:
        tree('龙柏',x,-18.013,u(5.882,6.653),.858,.138)
    tree('毛白杨',-4.061,-22.537,19.219,1.,.121)
    tree('银杏',3.587,-12.453,14.061,.824,.103)
    for x,y,w,h in [(-2,-16.452,6.912,3.041),(-1.953,-18.793,4.138,1.275),(-22.76,-18.584,32.832,2.532)]:
        meadow(x,y,w,h,.628,.171,'草',.838)
    # Small two-tone enamel marker shown in both the 360 panorama and the
    # 2026 walking video. A temporary anniversary figure is not modelled.
    with place('摇篮 · 旁牌',-.093,-14.568,.884,.17):
        box(0,0,.365,.557,.065,.692,'白铝')
        for k in [-1,1]:box(k*.204,0,.078,.033,.034,.163,'铅灰')
        for j,pts in enumerate([[(-.274,.024),(-.061,.243),(.181,.024)],
                       [(-.135,.026),(.091,.161),(.273,.025)],
                       [(-.274,.024),(-.274,.184),(-.049,.022)],
                       [(-.274,.701),(-.274,.621),(.274,.701)]]):
            face([(x,-.04-j*.002,z)for x,z in pts],['青','天蓝漆','深蓝','天蓝漆'][j])
        text('摇\n篮',.131,-.046,.431,.147,.36,'玄',0,.0028,'书',bevel=.00046)
        for j in range(5):box(-.11,-.046,.564-j*.042,.18-.011*j,.011,.008,'铅灰')
