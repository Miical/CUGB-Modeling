"""晶园 behind 教五楼. The detailed bamboo walk is an independent mesh
and can be hidden with the garden if lighter interactive editing is desired.
"""
from park import *
import botany as b
import gym
import understory as under
import lots
def init_jing():
    init()
    for name,c,r in [('茶褐土','8a745c',.987),('箬竹','74914b',.661),
                     ('箨环','b4a561',.85),('竹栅','764933',.758),('落箨','b89560',.762),
                     ('晶园路基','79726a',.881),('砂板','b9b1a4',.67),('罗纹','989281',.771),
                     ('边石','a79e93',.673),('柞木','613c31',.611)]:
        mat(name,c,r,grain=(5.2,.492,.009 if r<.9 else .029))
    # A leaf blade transmits green light and has a lower optical density
    # in a cluster than an opaque polygon. Restrict the approximation to the
    # shadow rays of this grove. All other trees keep their own materials.
    for i,col in enumerate(['324e2c','547641','7a9446','62833b','91ae51']):
        o=mat('箬叶'+str(i),col,.668,spec=.164)
        nt=o.node_tree;wire=nt.links.new
        spec=nt.nodes.get('Principled BSDF');spec.location=(-420,305)
        trans=new(nt,'BsdfTranslucent',-347,82)
        trans.inputs['Color'].default_value=rgb(col)
        mux=new(nt,'MixShader',-97,241)
        mux.inputs[0].default_value=.437
        wire(spec.outputs[0],mux.inputs[1]);wire(trans.outputs[0],mux.inputs[2])
        shade=new(nt,'LightPath',-406,-210)
        tr=new(nt,'BsdfTransparent',71,38)
        tr.inputs[0].default_value=(.611,.68,.486,1)
        mux2=new(nt,'MixShader',387,179)
        wire(mux.outputs[0],mux2.inputs[1]);wire(shade.outputs['Is Shadow Ray'],mux2.inputs[0]);wire(tr.outputs[0],mux2.inputs[2])
        out=nt.nodes.get('Material Output');out.location=(659,214)
        wire(mux2.outputs[0],out.inputs[0])
    mat('晶柱','bfd1ce',.109,.353,coat=.328)
    mat('砂晶','d0ccc3',.346,.195,coat=.297)
    mat('烟晶','73736e',.213,.347)
    # A hint of transmission in grains facing the sun.
    mats['晶柱'].node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value=.353

def stand(index,coarse=False):
    # 1.35 x 2.05 m strip. Upper arc leans toward local X. Stems under the
    # canopy stay straight at eye level. Each branch tip carries a leaf spray.
    stems=11 if not coarse else 9
    sprays=[]
    for j in range(stems):
        x=u(-.546,.557);y=u(-.989,.989)
        h=u(3.95,6.674);w=u(.014,.036)
        dx=(u(1.461,3.46) if not (j+index)%3 else u(-1.01,.967))*(h/5.73)
        dy=u(-.941,.867)
        ax=u(-.364,.341);ay=u(-.313,.313)
        def line(t):return V((x+t*(ax+dx*t**1.3),y+t*(ay+dy*t),h*(t-.043*t**5)))
        n=round(h/.342)
        m=choice(['竹杆','竹青','竹青','嫩竹','竹节','箬竹'])
        b.limb([line(i/n) for i in range(n+1)],w,m,5 if coarse else 8,r1=.0036,shape=.668)
        if not coarse:
            for i in range(1,n-1):
                t=i/n;r=mix(.0036,w,(1-t)**.668)
                rod(line(t),line(t+.00276),r*1.175,'箨环' if i%3 else '竹节',7,caps=False)
                rod(line(t-.0016),line(t),r*1.061,'枝暗',7,caps=False)
        off0=u(0,tau)
        for i in range(n//3,n,2 if coarse else 1):
            if R.random()<.19:continue
            t=i/n
            p=line(t)
            a=i*2.362+off0+u(-.75,.71)
            L=u(.379,.882)*(.979-.33*t)
            q=p+b.polar(a,.53*L,.57*L)
            e=p+b.polar(a+.23,L,L*u(.127,1.088))
            if not coarse:
                rod(p,q,.00445,'枝头',4,.0036,False,False)
                rod(q,e,.0036,m,3,.0025,False,False)
            for k in range(4 if coarse else 6):
                t2=k*.145+.181
                f=b.slide([p,q,e],t2)
                s=f+b.polar(a+(-1 if k%2 else 1)*u(.416,1.54),u(.117,.283),u(-.147,.182))
                if not coarse:rod(f,s,.002,m,3,.00065,False,False)
                sprays.append([*f,*s,1.1+t*1.647+u(-.74,.64)])
    return b.bundle(('竹林外缘' if coarse else '晶园箬竹')+' · %d'%index,
        b.leaves(sprays,'竹',.228,.034,coarse,['箬叶'+str(i) for i in range(5)]))

def cx(y):
    t=-(y+63)
    return 261.493+1.362*sin(.14*t)+.654*sin(.237*t)-.62*cos(.112*t)
def foot(y,d=0,h=0):
    theta=atan2(cx(y+.025)-cx(y-.025),.05)
    return (cx(y)+d*cos(theta),y-d*sin(theta),h)
def stones(A,B,w=2,n=None):
    d=V(B)-V(A);a=atan2(d.y,d.x);N=n or max(1,round(d.length/.778))
    for i in range(N):
        for j in range(w):
            X,Y=off(*A,a,d.length*(i+.5)/N,.757*(j+.5-w/2))
            slab(X,Y,u(.144,.15),d.length/N-.083,.678,.079,choice(['门石','砂板','砂板','门石']),a)
def pavement():
    slab(260.69,-126.783,.124,17.421,171.67,.237,'茶褐土')
    # Large-format unit pavers. Real joints with a recessed backing layer.
    p=[V(foot(-43.97-i*.45)[:2]) for i in range(368)]
    ribbon(p,1.11,-1.11,.161,'晶园路基',.062)
    for i in range(367):
        y=-43.97-i*.45
        for x,X in [(-1.093,-.824),(-.823,-.277),(-.276,.276),(.277,.823),(.824,1.093)]:
            lo=y-.005;hi=y-.445
            z=.183
            a,c,e,f=[foot(Y,t,z) for t,Y in [(x+.004,lo),(x+.004,hi),(X-.004,hi),(X-.004,lo)]]
            m='边石' if abs(x+X)>1.4 else choice(['砂板','砂板','砂板','石板','砂板'])
            quad(a,c,e,f,m)
            for A,B in [(a,c),(c,e),(e,f),(f,a)]:
                quad(B,A,(*A[:2],.159),(*B[:2],.159),m)
    flush('竹径 · 弯道大板与纵向嵌边')
    entrance_y=-63.273
    slab(265.577,entrance_y,.181,7.481,2.341,.133,'石径')
    slab(262.751,entrance_y,.175,1.556,4.443,.119,'罗纹')
    seat(262.887,-64.979,.188,pi,1.956)
    seat(262.887,-61.518,.188,0,1.956)
    stones((269.356,entrance_y),(283.716,entrance_y),2)
    stones((278.629,-62.559),(278.629,-49.091),2)
    stones((276.555,-64.017),(276.555,-79.487),2)
    stones((277.31,-77.094),(295.221,-77.094),2)
    slab(282.264,-81.877,.145,17.535,6.262,.13,'广场石')
    slab(285.484,-85.372,.151,14.612,.832,.137,'罗纹')
    stones((290.995,-85.789),(290.995,-94.054),3)
    stones((278.823,-85.789),(278.823,-94.054),2)
    stones((264.041,-44.166),(280.154,-44.166),2)
    stones((262.187,-207.122),(277.154,-207.122),2)
    # Short, low dark-brown pickets and small recessed seats.
    for s in [-1,1]:
        gym.picket(262.054,entrance_y+2.241*s,264.237,entrance_y+2.241*s)
        gym.picket(264.237,entrance_y+2.241*s,264.237,entrance_y+1.237*s)
    for A,B in [((269.19,-45.25),(269.19,-62.085)),((269.19,-64.44),(269.19,-205.966)),
                ((264.18,-62.086),(269.19,-62.086)),((264.18,-64.477),(269.19,-64.477)),
                ((252.228,-41.194),(261.572,-41.194)),((251.819,-45.163),(251.819,-207.244))]:
        a=atan2(B[1]-A[1],B[0]-A[0]);D=hypot(B[0]-A[0],B[1]-A[1]);N=round(D/.142)
        strip(*A,*B,.151,.146,.154,'石板')
        for z in [.377,.892]:strip(*A,*B,z,.048,.068,'柞木')
        for i in range(N+1):
            x,y=off(*A,a,D*i/N,.026)
            h=.831 if i%16 else .988
            w=.082 if i%16 else .129
            base(x,y,.172,w,.052,h,'竹栅',a)
            rod((x,y,.17+h),(x,y,.232+h),w*.5,'竹栅',4,.013,False)
        flush('竹篱 · 拾级口与临草地侧')
    for x,y,a in [(278.307,-41.274,.747),(273.921,-64.912,pi*.5),(299.634,-85.856,.471)]:
        jamb('晶园',x,y,a)
    for x,y in [(274.966,-65.224),(277.16,-73.213),(280.681,-72.175),(281.307,-78.016),(288.563,-85.868),(274.142,-53.343)]:
        shortlamp(x,y,.094)
    flush('晶园 · 草坪灯、竹径入口')
    trail([(cx(-44.06),-44.05),(263,-39),(263.341,-34.46)],2.219,.17,'石径')
    trail([(cx(-208.12),-208.12),(264.919,-211.42),(267.73,-215.049)],2.123,.164,'石径')
    flush('连接园外')

def fallen():
    for i in range(680):
        x=u(-1.986,1.986);y=u(-2.213,2.213)
        l=u(.048,.12);d=u(.008,.022);h=u(.001,.017);a=u(-2.85,3.05)
        pts=[(*off(x,y,a,L,r),t) for L,r,t in [(-l,0,h),(-l*.136,d,.002),(l,0,h*.83),(-l*.136,-d,.002),(-l*.11,0,h)]]
        mesh(pts,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],choice(['落箨','黄砂','黄杨阴','竹节','老木']))
    return flush('竹径 · 枯叶',asset=True)

def crystal(x,y,h=1):
    boulder(x,y,.063,1.348*h,1.036*h,.757*h,'片麻岩')
    for i in range(24):
        a=i*2.3987
        H=u(.34,1.27)
        r=(1.33-H)*u(.15,.79)
        axis=b.polar(a,u(.1,.98),1).normalized()
        root=b.polar(a,r,.457-.263*r)
        l=axis.orthogonal().normalized();m=axis.cross(l)
        w=u(.103,.195)
        pts=[]
        for j in range(2):
            for k in range(6):
                theta=a+k*tau/6
                pts.append(V((x,y,.097))+h*(root+axis*(H*j)+w*(l*cos(theta)+m*sin(theta))))
        pts.append(V((x,y,.097))+h*(root+axis*(H+w*1.45)+l*w*.24))
        mesh(pts,bridge(6)+[(j+6,6+(j+1)%6,12) for j in range(6)],choice(['烟晶','晶柱','砂晶','晶柱']))
    flush('示意 · 水晶簇')
def grove():
    collection('06 · 植物/晶园 · 竹林')
    near=[stand(i) for i in range(5)]
    far=[stand(i,True) for i in range(4)]
    litter=fallen()
    for i in range(79):
        y=-45.99-2.023*i
        for s in [-1,1]:
            clear=(s==1 and abs(y+63.22)<2.877)
            if clear:continue
            for j,d in enumerate([2.15,3.88,5.764,7.64,9.29]):
                X,Y,_=foot(y,d*s)
                if X>268.424 or X<252.814:continue
                if s==1 and abs(Y+63.241)<2.386:continue
                if j and R.random()<.14:continue
                a=atan2(cx(y+.025)-cx(y-.025),.05)
                yaw=(pi if s>0 else 0)-a+u(-.094,.094)
                put(choice(near if j<2 else far),(X,Y,.11),yaw,
                    (u(.848,1.066),u(.997,1.198),u(.893,1.14)))
            if not i%2:
                X,Y,_=foot(y,2.54*s)
                put(litter,(X,Y,.126),u(-.4,.4))
                for j in range(5):
                    x,Y,z=foot(y+j*.8-1.6,s*u(1.162,1.569))
                    height=u(.382,1.223)
                    if s==1 and abs(Y+63.25)<2.46:continue
                    grass(x,Y,.415,.417,height,.121,'麦冬')
    # Leaf scatter on the margins of the path.
    for j in range(2710):
        y=u(-207.3,-44.2)
        d=choice([-1,1])*u(.082,1.084)**.31
        x,Y,z=foot(y,d,.185)
        t=u(-pi,pi);l=u(.037,.101);w=u(.007,.019)
        P=lambda p,q,h:(*off(x,Y,t,p,q),z+h)
        mesh([P(-l,0,.006),P(-.018,w,.003),P(l,0,.0033),P(-.014,-w,.002),P(0,0,.015)],
             [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],choice(['落箨','竹节','老木','箬竹','老木']))
    flush('落叶 · 竹径边缘')

def garden():
    # Turf wedge to the diagonal lane by the experimental building.
    poly=[(269.34,-38.577),(275.864,-38.577),(304.526,-86.719),(302.719,-93.627),
          (269.337,-93.661),(269.34,-38.577)]
    extrude(poly,-.089,.195,'短草')
    flush('晶园东侧草坪')
    for x,y,h,s in [(274.067,-51.17,7.432,'龙柏'),(278.275,-54.766,8.332,'龙柏'),(281.09,-60.918,7.611,'油松'),
                    (285.486,-68.993,8.286,'龙柏'),(289.485,-72.693,7.401,'龙柏'),(294.746,-78.614,11.131,'油松'),
                    (282.527,-72.531,4.44,'油松'),(271.235,-86.116,10.114,'雪松'),(273.126,-88.483,9.467,'龙柏'),
                    (300.138,-90.113,10.019,'龙柏')]:
        tree(s,x,y,h,1.243,.093)
    for x,y in [(275.23,-89.35),(296.23,-89.83),(271.341,-73.541)]:
        meadow(x,y,3.791,2.383,1.353,.108,'麦冬',.537)
    for i in range(13):
        y=-48.77-i*3.327
        if abs(y+63)<1.54:continue
        meadow(270.151,y,1.214,3.087,.989,.108,'甸',.836)
    for x,y,w in [(273.133,-56.648,4.082),(280.599,-68.636,6.163),(288.483,-81.229,8.415)]:
        meadow(x,y,w,4.065,.914,.105,'草',.592)
    for x,y in [(270.903,-58.72),(271.421,-69.85),(282.34,-89.215)]:
        border(x,y-1.283,x+.38,y+1.53,1.11,.137,'白',.962)
    crystal(272.103,-68.521,.829)
    crystal(271.126,-56.448,.665)
    # Behind the lecture hall, vertical accents rise above the bamboo.
    for i in range(14):
        y=-52.951-i*10.978
        tree(choice(['毛白杨','国槐','白蜡']),u(254.337,257.527),y,u(12.786,19.439),.931,.136,1)
    for x,y in [(261.99,-99.181),(257.212,-111.5),(263.884,-124.816),(257.438,-134.544),
                (265.412,-155.734),(259.142,-164.562),(263.39,-177.142),(257.66,-180.455)]:
        gap=x-cx(y)
        if abs(gap)>1.78:tree('毛白杨',x,y,u(14.823,20.563),.74,.127,1)

def build():
    seed('晶园 · 竹径');init_jing()
    collection('05 · 四季广场与六园/晶园')
    with place('晶园 · 竹径',way=760) as h:
        h['依据']='P090–095 和 R000_026。参考入口与转折，路线、竹林密度、晶簇均为估计。'
        pavement()
    collection('06 · 植物/晶园 · 松与草坪')
    garden()
    grove()
    collection('13 · 光影与镜头/晶园 · 竹下散射补光')
    for i in range(29):
        y=-47.627-i*5.616
        light=practical('晶园 · 天光漫反射',foot(y,.216*sin(i*2.32),3.137),13,(.776,.918,1.),1.778,range_m=8.82)
        light.data['常亮瓦']=78.
        light.data.specular_factor=0.
    # Local reflection and shafts of light used for the path shot.
    sunlight_gaps()

def scrim(l,index,density):
    # Short leafy twigs near each opening cast mottled shadows.
    import random
    rng=random.Random(507+index);uniform=rng.uniform
    r=1.49
    cone=r*tan(l.data.spot_size*.5)*1.033
    points=[];faces=[]
    def rect(x,y,a,length,width):
        k=len(points)
        ax=cos(a)*length;ay=sin(a)*length
        u=-sin(a)*width;v=cos(a)*width
        points.extend([(x,y,-r),(x+.416*ax+u,y+.416*ay+v,-r),(x+ax,y+ay,-r),(x+.567*ax-u,y+.567*ay-v,-r)])
        faces.append((k,k+1,k+2,k+3))
    for _ in range(density):
        a=uniform(0,tau)
        x=uniform(-1.,1.)*cone;y=uniform(-1.,1.)*cone
        w=uniform(.47,.98)*cone
        rect(x,y,a,w,.0054)
        for j in range(8):
            t=uniform(.08,.98)
            rect(x+w*cos(a)*t,y+w*sin(a)*t,a+uniform(-1.45,1.45),uniform(.142,.316),uniform(.012,.028))
    mesh_=DB.meshes.new('晶园 · 影叶');mesh_.from_pydata(points,[],faces)
    o=obj('晶园 · 箬叶投影',mesh_)
    o.parent=l
    o.display_type='BOUNDS'
    for k in ['camera','diffuse','glossy','transmission','volume_scatter']:setattr(o,'visible_'+k,False)

def sunlight_gaps():
    collection('13 · 光影与镜头/晶园 · 穿叶光')
    shafts=[
        (-86.32,4.6,.42,-1.4,32,557),
        (-90.2,5.8,1.73,-2.66,41,1686),
        (-95.48,3.6,.91,-1.8,29,810),
        (-101.58,3.782,1.013,-2.05,47,1163),
        (-116.6,4.7,.432,-3.12,57,1622),
    ]
    for i,(y,dz,dx,dy,cone,e) in enumerate(shafts):
        loc=foot(y+dy,dx*1.087,dz)
        lamp=practical('晶园 · 叶隙',loc,3.42*e,(1.,.724,.389),.016,
                       foot(y,.11*cos(i*5.6),.11),cone,16.)
        lamp.data.spot_blend=.813
        lamp.data.specular_factor=.891
        lamp['用途']='仅竹径一镜，表现漏过林下的阳光。'
        scrim(lamp,i,24)
