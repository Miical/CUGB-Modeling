"""学一、学二楼间，沿 2026 年改造后通道南北两侧的绿色晒架。

架位与杆高沿用 residence12.railset，依据 R252_014。该照片拍摄于
暑期改造后，近处为空架。衣物疏密、颜色、晾法参考同校 P015b、
P015r 和 P001r，属生活情境推演。夹具样式和风力均为估计。
独立网格的绝对形态键跟随 lane 镜头，可直接编辑。无外部模拟缓存。
"""
from math import sin,cos,pi,tau,sqrt
import numpy as np
from core import (DB,V,rgb,mats,mesh,flush,box,rod,pole,lathe,
                  collection,place,toroid)
from materials import mat,new
from itinerary import takes

HUB=(-43.217,88.415,1.974)
CUE=next(t for t in takes if t.code=='lane')
CLOTHES='07 · 学生公寓/学一、学二楼/楼间晾晒'
GREEN='晒衣架'
PIN='晒夹 · 米白塑料'
CLIP='晒夹 · 蜜黄'
LOCK='晒夹 · 水蓝'
METAL='晒夹 · 弹簧钢'
COVER='晾晒 · 雪青窗格'
PINK='晾晒 · 旧玫瑰'
DUVET='晾晒 · 奶油棉被'
STRIPE='晾晒 · 灰蓝细条'
BLUE='晾晒 · 靛蓝'
MINT='晾晒 · 灰绿'
CHALK='晾晒 · 云白'
TRIM='晾晒 · 罗纹边'
GREEN_CAP='绿架 · 管箍'
HONEY='晾晒 · 姜黄毛巾'
ROSE='晾晒 · 红褐棉衫'
PEACH='晾晒 · 杏色棉布'
JEAN='晾晒 · 蓝黑牛仔布'

def palette():
    for key,col in ((PIN,'e2ddd1'),(CLIP,'f1ab39'),(LOCK,'80b9c8')):
        mat(key,col,.353,.015,spec=.394,coat=.147)
    mat(METAL,'babcb9',.259,.836)
    mat(GREEN_CAP,'206e48',.373,.29)
    textile(COVER,'f1e9d7',.323,'check')
    textile(PINK,'d89992',.259,'wash')
    textile(DUVET,'ddc9aa',.093,'quilt')
    textile(STRIPE,'c8d4db',.249,'stripe')
    textile(BLUE,'385370',.118)
    textile(MINT,'769896',.173)
    textile(CHALK,'efeadf',.346,'shirt')
    textile(TRIM,'243f51',.071)
    textile(HONEY,'e7a43a',.282,'towel')
    textile(ROSE,'c5684f',.197,'wash')
    textile(PEACH,'f7ceb5',.228,'wash')
    textile(JEAN,'273347',.061,'wash')

def relax(samples,faces):
    """Limit extension under gusts, keeping the rail and hanger fixed.

    The rest state is the time-averaged drape. Project edge constraints in
    disjoint batches, with weaker diagonal constraints to resist shearing.
    This is a short prescribed motion for the shot, not a wind simulation.
    """
    points=np.moveaxis(np.array(samples,dtype=np.float64),1,0).copy()
    rest=points.mean(axis=1)
    # Hold the anchored portion of each pattern. Flex increases towards
    # the feet of the hanging panels.
    flex=np.clip((np.linalg.norm(np.ptp(points,axis=1),axis=1)-.002)*25,0.,1.)
    groups=[]
    cells=np.array(faces,dtype=np.int32)
    for d,stiff in ((2,.313),(1,.962)):
        pairs=np.stack((cells,np.roll(cells,d,axis=1)),axis=2).reshape(-1,2)
        pairs=np.unique(np.sort(pairs,axis=1),axis=0)
        aa,bb=pairs.T
        pairs=pairs[flex[aa]+flex[bb]>.0]
        while len(pairs):
            # Greedy edge colouring: each vertex may occur once per pass.
            occupied=set();batch=[]
            for j,(a,b) in enumerate(pairs):
                if a not in occupied and b not in occupied:
                    occupied.add(a);occupied.add(b);batch.append(j)
            a,b=pairs[batch].T
            pairs=np.delete(pairs,batch,axis=0)
            share=(flex[a]/(flex[a]+flex[b]))[:,None,None]
            lengths=np.linalg.norm(rest[a]-rest[b],axis=1)[:,None]
            groups.append((a,b,share,lengths,stiff))
    for k in range(18):
        for a,b,weight,l,stiff in groups:
            if k>=13 and stiff<.9:continue
            delta=points[b]-points[a]
            stretch=1.-l/np.maximum(.00001,np.sqrt(np.einsum('ijk,ijk->ij',delta,delta)))
            correction=delta*(stretch*stiff)[:,:,None]
            points[a]+=correction*weight
            points[b]-=correction*(1.-weight)
    return np.moveaxis(points,0,1)

def textile(name,colour,trans,print_type=None):
    """Metric UVs carry both the dye and the weave through the animation."""
    m=mat(name,colour,.834,spec=.214)
    nt=m.node_tree;wire=nt.links.new
    bs=nt.nodes['Principled BSDF'];bs.location=(568,142)
    bs.inputs['Sheen Weight'].default_value=.134
    out=nt.nodes['Material Output'];out.location=(1298,218)
    uv=new(nt,'UVMap',-1510,111,'布匹 · 米')
    uv.uv_map='布纹';source=uv.outputs['UV']
    base=new(nt,'RGB',-349,477,'原色')
    base.outputs[0].default_value=rgb(colour)
    c=base.outputs[0]
    def blend(x,y,a,b,label,fac=1.):
        n=new(nt,'MixRGB',x,y,label);n.blend_type='MULTIPLY'
        n.inputs[0].default_value=fac
        wire(a,n.inputs[1]);wire(b,n.inputs[2])
        return n.outputs[0]
    def variation(x,y,n,values,label):
        a=new(nt,'ValToRGB',x,y,label)
        r=a.color_ramp
        for i,(t,col) in enumerate(values):
            item=r.elements[i] if i<2 else r.elements.new(t)
            item.position=t
            item.color=rgb(col) if isinstance(col,str) else (col,col,col,1)
        wire(n,a.inputs[0])
        return a.outputs[0]
    if print_type in ('check','stripe'):
        separate=new(nt,'SeparateXYZ',-1294,875,'经向与纬向')
        wire(source,separate.inputs[0])
        for i in ((0,1) if print_type=='check' else (1,)):
            y=962-364*i
            scale=new(nt,'Math',-1081,y,'格距')
            scale.operation='MULTIPLY_ADD'
            scale.inputs[1].default_value=1./((.342,.298)[i] if print_type=='check' else .118)
            scale.inputs[2].default_value=.171+.135*i
            wire(separate.outputs[i],scale.inputs[0])
            repeat=new(nt,'Math',-863,y,'复纹')
            repeat.operation='FRACT';wire(scale.outputs[0],repeat.inputs[0])
            if print_type=='check':
                a=[(.101,1.),(.109,'8ca0b8'),(.116,'8ca0b8'),(.124,1.),
                   (.162,1.),(.167,'415d76'),(.226,'415d76'),(.232,1.),
                   (.271,1.),(.278,'8ca0b8'),(.285,'8ca0b8'),(.292,1.),
                   (.739,1.),(.745,'bf9876'),(.759,'bf9876'),(.765,1.)]
            else:
                a=[(.178,1.),(.186,'6c8194'),(.236,'6c8194'),(.245,1.),
                   (.375,1.),(.387,'50657e'),(.703,'50657e'),(.717,1.)]
            band=variation(-656,y,repeat.outputs[0],a,'素色与织纹')
            c=blend(-236+218*i,y,c,band,'交织')
    if print_type=='shirt':
        separate=new(nt,'SeparateXYZ',-1243,771,'纬向')
        wire(source,separate.inputs[0])
        dye=variation(-861,781,separate.outputs[1],
               [(.377,1.),(.379,'486a81'),(.394,'486a81'),(.396,1.),
                (.419,1.),(.421,'63848e'),(.428,'63848e'),(.43,1.)],'胸前双色')
        c=blend(-212,769,c,dye,'双色条纹')
    if print_type=='towel':
        sep=new(nt,'SeparateXYZ',-1243,771,'纬向')
        wire(source,sep.inputs[0])
        dist=new(nt,'Math',-1043,923,'距折边')
        dist.operation='ABSOLUTE';wire(sep.outputs[1],dist.inputs[0])
        band=variation(-849,736,dist.outputs[0],
                 [(.42,1.),(.423,'9a6144'),(.443,'9a6144'),(.447,1.),
                  (.464,1.),(.467,'9a6144'),(.471,'9a6144'),(.473,1.)],'织边')
        c=blend(-231,769,c,band,'双道暗纹')
    weave=new(nt,'TexNoise',-1051,54,'棉麻肌理')
    wire(source,weave.inputs['Vector'])
    weave.inputs['Scale'].default_value=224
    weave.inputs['Detail'].default_value=2.574
    weave.inputs['Roughness'].default_value=.57
    n=variation(-733,135,weave.outputs[0],[(.22,.758),(.734,1.139)],'纱线明暗')
    c=blend(246,319,c,n,'底纹')
    if print_type in ('wash','quilt','check','shirt'):
        fold=new(nt,'TexNoise',-1012,-354,'纱褶')
        wire(source,fold.inputs['Vector'])
        fold.inputs['Scale'].default_value=18.7 if print_type=='quilt' else 7.91
        fold.inputs['Detail'].default_value=3.1
        fold.inputs['Roughness'].default_value=.607
        n=variation(-729,-256,fold.outputs[0],[(.29,.874),(.689,1.089)],'棉布起伏')
        c=blend(91,-13,c,n,'柔光',.742)
    relief=new(nt,'Bump',237,-327,'细纱')
    relief.inputs['Strength'].default_value=.274
    relief.inputs['Distance'].default_value=.000717
    wire(weave.outputs[0],relief.inputs['Height'])
    wire(relief.outputs[0],bs.inputs['Normal'])
    wire(c,bs.inputs['Base Color'])
    scatter=new(nt,'BsdfTranslucent',570,-569,'背光散射')
    wire(c,scatter.inputs[0])
    wrap=new(nt,'MixShader',981,116,'棉织物')
    wrap.inputs[0].default_value=trans
    wire(bs.outputs[0],wrap.inputs[1]);wire(scatter.outputs[0],wrap.inputs[2])
    # A second folded layer softens the light reaching the front.
    # Use a partial shadow transmission to approximate thin woven fibres.
    path=new(nt,'LightPath',892,-671,'透射阴影')
    through=new(nt,'BsdfTransparent',1189,-369,'纤维间隙')
    grey=trans*.957
    through.inputs[0].default_value=(grey,grey*.969,grey*.911,1.)
    gate=new(nt,'MixShader',1421,133,'逆光')
    wire(path.outputs['Is Shadow Ray'],gate.inputs[0])
    wire(wrap.outputs[0],gate.inputs[1]);wire(through.outputs[0],gate.inputs[2])
    out.location=(1662,154);wire(gate.outputs[0],out.inputs[0])

def garment(name,positions,uv,faces,material,trim=(),stride=4):
    # One topological surface per garment. Its UVs follow the cloth even
    # at shutter subframes. All pose samples stay in the rail's frame.
    v=positions(0.)
    mesh(v,faces,material,True)
    ob=flush(name,origin=(0.,0.,0.))
    data=ob.data
    rail=data.uv_layers.new(name='布纹')
    vi=np.empty(len(data.loops),dtype=np.int32)
    data.loops.foreach_get('vertex_index',vi)
    rail.data.foreach_set('uv',np.asarray(uv,dtype=np.float32)[vi].ravel())
    if trim:
        data.materials.append(mats[TRIM])
        for j in trim:data.polygons[j].material_index=1
    if stride:
        # Successive absolute shape keys let Cycles interpolate the mesh
        # inside each shutter, without a numerical simulator at playback.
        ticks=range(-stride,CUE.length+stride*2,stride)
        shapes=relax([positions(frame/24.) for frame in ticks],faces)
        for i,coords in enumerate(shapes):
            key=ob.shape_key_add(name=f'风 {i:02}',from_mix=False)
            if i==0:
                seq=data.shape_keys
                seq.name=name+' · 风'
                seq.use_relative=False
            key.interpolation='KEY_CARDINAL'
            key.data.foreach_set('co',np.asarray(coords,np.float32).ravel())
        for i in (0,-1):
            seq.eval_time=seq.key_blocks[i].frame
            seq.keyframe_insert('eval_time',frame=CUE.start+ticks[i])
        act=seq.animation_data.action
        act.name=name+' · 时间'
        for p in act.fcurves[0].keyframe_points:p.interpolation='LINEAR'
        seq.eval_time=seq.key_blocks[0].frame
    data.update()
    return ob

def spring_clip(x,r,c,close):
    # Two grippy jaws curve in around the bar. The tips converge just
    # below it. Pivot and spring both run parallel to the laundry rail.
    a=r+.0005
    profile=[(a*.646,-.012),(a*.943,-.016),(a+.007,-.01),
             (a+.008,.008),(a*.838+.004,.019),(.009,.039),
             (.022,.082),(.011,.086),(.001,.053),(.0007,.043),
             (.002,.031),(a*.791,.014),(a+.0001,.004),(a,-.003)]
    for side in (-1,1):
        v=[(x+u,side*y,z) for u in (-.011,.011) for y,z in profile]
        n=len(profile)
        f=[tuple(reversed(range(n))),tuple(range(n,n*2))]
        for j in range(n):
            k=(j+1)%n
            f.append((j,k,k+n,j+n))
        if side<0:f=[tuple(reversed(row))for row in f]
        mesh(v,f,c)
        if close:
            for j in range(4):
                box(x,side*(.0176+.00137*j),.067+.0045*j,.018,.0037,.0017,c)
    rod((x-.0132,0,.038),(x+.0132,0,.038),.0063,METAL,10)
    if close:
        for i in (-1,1):
            toroid(x+i*.012,0,.038,.0062,.00123,METAL,'x',14,5)
            rod((x+i*.0116,.0058*i,.038),(x+i*.0116,.013*i,.062),.00124,METAL,6)
            rod((x+i*.0116,.013*i,.062),(x,.013*i,.062),.00124,METAL,6)

def breeze(s,x,d,p):
    """Travelling wave plus a slower gust. d is distance below support."""
    t=tau*s
    return (.036+.059*np.sin(.641*t-1.57*d-2.501*x+p)
          +.026*np.sin(1.033*t-3.118*d+4.44*x+p*.741)
          +.013*np.cos(1.478*t-5.527*d-7.431*x+p*1.37))

def fall(y,x,length):
    # Integrate downward along each warp. A gust draws the hem upwards
    # instead of stretching the yarn as it sweeps across the picture.
    delta=np.maximum(.06*np.diff(length,axis=0)**2,
                    np.diff(length,axis=0)**2-np.diff(x,axis=0)**2-np.diff(y,axis=0)**2)
    return -np.concatenate((np.zeros_like(x[:1]),np.cumsum(np.sqrt(delta),axis=0)))

def fold(label,w,h,m,phase=0.,radius=.013,priority=1,tilt=.06,pair=(PIN,CLIP)):
    # In P015r the front and rear edges hang to different heights, with a
    # short border visible on the lower return. Both halves share the top.
    close=priority==2
    nx,ny=[(18,13),(31,18),(68,36)][priority]
    r=radius+.0026
    q=np.linspace(-.5,.5,nx+1)
    q=np.r_[q[0],q[0]+.0067/w,q[1:-1],q[-1]-.0067/w,q[-1]]
    u=q[None,:];x=u*w
    v=np.r_[np.linspace(0,.961,ny),.981,.988,.997,1.][:,None]
    angle=np.linspace(0,pi,9 if close else 7)[1:-1,None]
    # Make the upper fold touch the crown of the rigid steel tube. The
    # cloth is pressed to the rod by two independently editable clips.
    arc=np.stack(np.broadcast_arrays(x,r*np.cos(angle),
                radius*.975*np.sin(angle)),axis=2)
    ph=phase
    t=np.sin(5.97*u+ph)*.019+.031*np.sin(3.91*u-ph)+u*.057
    widths=(h+tilt+t,h-tilt-t)
    def curtain(side,time):
        length=v*widths[int(side<0)]
        # Drapery is gathered a little more near either edge and below
        # the two contact patches, with long and short off-axis creases.
        d=length
        s=x+.013*np.sin(d*5.188+ph)+.02*d*u
        g=1.192+.316*np.cos(u*17.2)
        ripple=(.025*np.sin(21.86*s+2.619*d+ph+.39*np.sin(d*6.16+u*8.02))
               +.016*np.sin(38.22*s-2.011*d+ph*.728)
               +.006*np.cos(70.28*s+2.841*d+ph))
        thick=.571 if m==DUVET else 1.103
        motion=thick*breeze(time,s,d,ph)
        height=d*d/(d+.124)
        b=(r+.011*(1.-np.exp(-d*12.))+.028*d
           +(.011*np.cos(23.89*s+3.68*d)-.009*np.sin(13.5*s-6.74*d))*height)
        if m==DUVET:
            b=b+.031*(1.-np.exp(-d*13.))+.006*np.sin(33.91*s)*np.sin(33.91*d)*height
        D=side*b+motion*height+g*ripple*(1.-np.exp(-3.31*d))
        X=x+height*(.026*np.sin(4.1*s+6*d+ph)
                   +.024*np.sin(2.677*time-4.46*d+ph)-.094*u)
        Z=fall(D,X,length)
        return np.stack((X,D,Z),axis=2)
    def shape(time):
        return np.concatenate((curtain(1,time)[::-1],arc,curtain(-1,time))).reshape(-1,3)
    U=np.concatenate((v[::-1]*widths[0],-angle*r+x*0,-v*widths[1]-pi*r))
    UV=np.stack(np.broadcast_arrays(x+w*.5,U),axis=2).reshape(-1,2)
    F=[];trim=[]
    n=len(q)
    for i in range(len(U)-1):
        for j in range(n-1):
            k=i*n+j
            if m==COVER and (i in (2,len(U)-4) or j in (0,n-2)):
                trim.append(len(F))
            F.append((k,k+n,k+n+1,k+1))
    garment(label,shape,UV,F,m,trim,[0,4,3][priority])
    for pos,c in zip((-.411,.397),pair):spring_clip(pos*w,radius,c,close)
    flush(label+' · 晒夹',bevel=.00082 if close else 0)

def tube(points,r,c,n):
    """Continuous wire, including the return at the top of the hanger."""
    pts=[V(t) for t in points]
    v=[];faces=[]
    for j,P in enumerate(pts):
        tangent=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
        cross=V((1,0,0)) if abs(tangent.x)<.01 else V((0,1,0))
        d=tangent.cross(cross).normalized()
        e=d.cross(tangent)
        for i in range(n):
            a=tau*i/n
            v.append(P+e*(r*cos(a))+d*(r*sin(a)))
            if j:
                k=n*(j-1);h=(i+1)%n
                faces.append((k+i,k+h,k+h+n,k+i+n))
    faces.extend((tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))))
    mesh(v,faces,c,True)

def hanger(radius,m,close):
    # A steel hook curls round the upper tube, clearing the lower bar.
    R=radius+.0049
    pts=[]
    for i in range(18):
        a=-.506+i*(pi+.529)/17
        pts.append((0,R*cos(a),(radius+.00163)*sin(a)))
    pts.extend([(0,-R-.001,-.044),(0,-R,-.066),
                (0,-.016,-.084),(0,-.001,-.103),(0,0,-.129)])
    tube(pts,.00253,METAL,8 if close else 6)
    pole(0,0,-.138,.034,.0066,m,10)
    # Shallow triangular frame seated along the shoulder seams.
    pts=[(-.199,-.241),(-.219,-.233),(-.226,-.217),(-.223,-.203),
         (-.207,-.196),(-.138,-.171),(-.063,-.151),(-.021,-.137),(0,-.126)]
    pts=pts+[(-a,b) for a,b in reversed(pts[:-1])]
    tube([(x,0,z) for x,z in pts],.00644,m,7 if close else 5)
    rod((-.201,0,-.241),(.201,0,-.241),.0051,m,7)

def shirt(label,m,phase,radius=.013,priority=1,band=True,plastic=PIN,long=False):
    """Two cloth panels joined at the shoulders, sleeve seams and sides.
    Neck, sleeves and hem are open. The shoulder rests on a hanger.
    """
    close=priority==2
    hanger(radius,plastic,close)
    flush(label+' · 三角衣撑')
    # Vertex rows run from shoulder to hem. Outer columns share the arm
    # opening with the two sleeves. Seams use the same vertices.
    n,N,neck,arm,sleeve=[(7,10,3,4,3),(11,17,4,6,5),(21,29,8,9,10)][priority]
    if long:sleeve*=3
    idx={};F=[];V0=[];edging=[]
    for side in (1,-1):
        for i in range(-n-sleeve,n+sleeve+1):
            k=min(1.,abs(i)/n)
            w=max(0.,(abs(i)-n)/sleeve)
            for j in range((arm if w else N)+1):
                seam=(j==0 and abs(i)>=neck or abs(i)==n and j>=arm or w>0 and j==arm)
                if side==-1 and seam:
                    idx[i,j,side]=idx[i,j,1]
                else:
                    idx[i,j,side]=len(V0)
                    row=(.061+.939*(j-1)/(arm-1) if j>0 else 0) if j<=arm else 1.
                    y=(j-arm)/(N-arm) if j>arm else 0.
                    rim=sqrt(max(0.,1.-(i/neck)**2))
                    top=(.142+.061*k**2.182+(.068 if side>0 else .017)*rim)
                    bottom=.863+.019*sin(k*5.13+phase)+.027*cos(phase)+.029*long
                    z=top*(1-row)+.393*row+y*(bottom-.393)
                    x=k*(.241+.004*row-.017*sin(2.796*y)+.007*y*y)
                    width=(.038*rim*(1-row)+.041*(1.-k**7)*sin(.751+row*.659+y*.475)
                           *min(1,row*5)+.021*k**7*sin(pi*row)+.013*k**3*min(1.,row*16)*max(0.,1.-4.5*row))
                    if w:
                        if long:
                            x+=(.097-.064*row)*(1.-np.exp(-w*6.2))+.017*w
                            z+=w*(.601-.166*row)+.015*w*(i<0)
                        else:
                            x+=w*(.129-.067*row)
                            z+=w*(.131-.078*row)-.012*sin(w*pi)*(1-row)+.024*w*(i<0)
                        width=sin(pi*row)*(.021+.029*w)+.013*(1-w)*min(1.,row*16)*max(0.,1.-4.5*row)
                    V0.append((x*(1 if i>=0 else -1),side*width,z,w,side))
                if i<=-n-sleeve or j==0 or (i-1,j,side) not in idx:continue
                f=(idx[i-1,j-1,side],idx[i,j-1,side],idx[i,j,side],idx[i-1,j,side])
                if band and ((j==1 and -neck<i<=neck) or
                             i in (-n-sleeve+1,n+sleeve) or j==N):
                    edging.append(len(F))
                F.append(f if side>0 else f[::-1])
    X,Y,D,W,S=np.array(V0).T
    def shape(time):
        t=np.maximum(D-.157,0.)
        pull=np.clip((D-.226)/.308,0.,1.)
        u=X+.017*np.sin(D*6.79+phase)
        # The moving hem lags behind the two short sleeves.
        ripple=(.016*np.sin(49.68*u-2.17*D+phase)
                +.023*np.sin(25.22*u+1.43*D+phase))*(.65+.54*D)
        dy=(breeze(time,X,D,phase)*1.041*t+ripple+.134*X*np.sin(time*3.27+phase-1.61*D))*pull
        dy=dy+W*t*((.061 if long else .139)*np.cos(5.17*time+phase+5.1*X))
        dx=.048*t*pull*np.cos(4.01*time-3.177*D+phase)
        x=X*(1.-.067*pull)+dx+.041*np.sin(6.26*D+phase)*t*X
        # Preserve the shoulder constraint and lift swept hems slightly.
        z=-D+.48*(dx*dx+dy*dy)/(t+.071)+.012*np.cos(6.121*time+phase+9.47*X)*t*t
        return np.stack((x,Y+dy,z),axis=1)
    garment(label,shape,np.column_stack((X,D)),F,m,edging,[0,4,3][priority])

def jeans(name,phase,radius=.013,stride=4):
    # A folded waistband caught by two pins on the near side of the rail.
    # Both legs share the waist and rise, down to the inseam junction.
    for x in (-.167,.167):spring_clip(x,radius+.001,PIN,False)
    flush(name+' · 夹子')
    n=8
    v=[];idx={};faces=[];hem=[]
    for side in (1,-1):
        for sign in (-1,1):
            for i in range(n+1):
                for j in range(24):
                    key=(side,sign,i,j)
                    if not i and j<=6 and sign>0:
                        idx[key]=idx[side,-1,0,j]
                    elif side<0 and (i==n or not i and j>=6):
                        idx[key]=idx[1,sign,i,j]
                    else:
                        idx[key]=len(v)
                        t=max(0.,(j-6)/17)
                        r=i/n
                        depth=.046*j-.009+.011*t
                        a=min(1.,j*.16667)
                        x=sign*(.208*r+.017*a*r+.036*t-.048*t*r)
                        y0=.044*(1.-r*r)
                        y1=.044*sin(pi*r)**.61
                        h=(y0+(y1-y0)*a**3)*min(1.,j*.613)
                        if not j:h=.0016*min(1.,(1.-r)*8.0)
                        v.append((x,radius+.003+side*h,depth,t,sign))
                    if i==0 or j==0:continue
                    if j in (1,23):hem.append(len(faces))
                    f=(idx[side,sign,i-1,j-1],idx[side,sign,i,j-1],
                       idx[side,sign,i,j],idx[side,sign,i-1,j])
                    faces.append(f if sign==side else f[::-1])
    X,Y,D,T,S=np.array(v).T
    def shape(time):
        a=np.clip(D,0,1)
        x=X+.033*np.sin(3.718*time+phase-1.17*T)*a
        y=Y+.575*a*breeze(time,X,D,phase)+.018*S*T*np.sin(4.626*time+phase)
        y+=.009*np.sin(X*51.48+phase+3.871*D)*a
        return np.stack((x,y,-D+.01*T*np.sin(6.14*D+X*11.2)),axis=1)
    garment(name,shape,np.column_stack((X,D)),faces,JEAN,hem,stride)

def junction():
    # Close view of the existing west post. Add a cap, a joint collar and
    # the small pin heads. The precise fittings are inferred.
    mat('绿架 · 深色端头','31403b',.583)
    m='绿架 · 深色端头'
    lathe(0,0,[(.044,.044),(.049,.0458),(.053,.043),(.056,.031),(.057,0.001)],GREEN_CAP,18)
    pole(0,0,.055,.0024,.023,GREEN_CAP,16)
    for z in (-.094,.003):
        pole(0,0,z,.006,.0374,GREEN_CAP,14)
    for s in (-1,1):
        x=.052*s
        rod((x,-.023,-.051),(x,.026,-.051),.011,GREEN_CAP,8)
        for k in (-1,1):
            rod((x,k*.022,-.051),(x,k*.028,-.051),.0092,'铅灰',6)
            rod((x,k*.027,-.051),(x,k*.032,-.051),.006,METAL,8)
    for z in (-.055,-.003):
        rod((-.058,0,z),(-.066,0,z),.0136,GREEN_CAP,10)
        rod((-.065,0,z),(-.068,0,z),.0115,m,10)
        rod((.043,0,z),(.06,0,z),.0151,GREEN_CAP,12)
    rod((0,.037,0),(0,.068,0),.0205,GREEN_CAP,12)
    toroid(0,.062,0,.0191,.0027,GREEN,'y',14,6)
    flush('学二 · 西端管帽与连接件',bevel=.00093)

def location(name,x,y,a,z):
    return place(name,x-HUB[0],y-HUB[1],a,z-HUB[2])

def hang():
    with location('学二 · 通道侧西端',-43.217,88.415,0,1.974):
        junction()
    with location('学二 · 西侧晒架',-43.217,90.301,pi/2,1.974):
        fold('学二 · 近处格纹被单',1.482,1.061,COVER,2.803,.017,2,-.067,(CLIP,LOCK))
    with location('学二 · 西侧衣撑',-43.217,88.967,pi/2+.142,1.974):
        shirt('学二 · 白底短袖',CHALK,3.614,.017,2,True,LOCK)
    with location('学二 · 第一跨西侧',-42.511,88.415,0,1.971):
        fold('学二 · 姜黄色毛巾',.561,.626,HONEY,2.746,priority=1,tilt=.038,pair=(PIN,PIN))
    with location('学二 · 第一跨西侧第二件',-41.932,88.415,0,1.971):
        fold('学二 · 浅杏方巾',.372,.411,PEACH,2.96,priority=1,tilt=-.063,pair=(LOCK,LOCK))
    with location('学二 · 第一跨',-40.93,88.415,0,1.971):
        fold('学二 · 浅粉被套',1.398,1.112,PINK,2.197,priority=1,tilt=.044,pair=(PIN,PIN))
    with location('学二 · 第一跨东侧',-39.625,88.415,-.177,1.971):
        shirt('学二 · 靛蓝色短袖',BLUE,1.47,priority=1,band=False)
    with location('学二 · 靠楼侧',-41.586,91.589,-.143,1.971):
        shirt('学二 · 红褐长袖',ROSE,1.603,priority=1,band=False,long=True)
    with location('学二 · 第二排横杆',-38.887,89.483,pi/2,1.974):
        fold('学二 · 浅棉被',1.39,1.052,DUVET,1.246,.017,1,-.068,(PIN,PIN))
    with location('学二 · 第二排东侧',-38.887,90.873,pi/2,1.974):
        jeans('学二 · 蓝黑长裤',1.46,.017)
    with location('学二 · 第二跨',-37.378,88.415,-.242,1.971):
        shirt('学二 · 棉质圆领',PEACH,2.926,priority=1,band=False)
    with location('学二 · 第二跨靠东',-36.41,88.415,.328,1.971):
        shirt('学二 · 砖红长袖',ROSE,.87,priority=1,band=False,long=True)
    with location('学二 · 第三排横杆',-34.557,89.059,pi/2,1.974):
        fold('学二 · 细条浴巾',.919,.781,STRIPE,.377,.017,0,.045,(LOCK,PIN))
    with location('学二 · 第三排靠墙',-34.557,90.394,pi/2+.181,1.974):
        shirt('学二 · 远处棉衫',MINT,.736,.017,0,False)
    with location('学二 · 第四排横杆',-30.227,89.421,pi/2,1.974):
        fold('学二 · 远处棉被',1.383,.997,PEACH,1.427,.017,0,.011,(CLIP,PIN))
    with location('学一 · 第二排横杆',-38.794,74.568,pi/2,1.974):
        fold('学一 · 暖色被套',1.361,1.17,PINK,.617,.017,0,.044,(PIN,CLIP))
    with location('学一 · 第三排横杆',-34.532,74.432,pi/2,1.974):
        fold('学一 · 灰蓝被套',1.487,1.027,STRIPE,-.166,.017,0,-.068,(PIN,LOCK))
    with location('学一 · 第三跨',-31.717,75.562,.26,1.971):
        shirt('学一 · 灰绿短袖',MINT,2.859,priority=0,band=False)
    with location('学一 · 第四排横杆',-30.27,74.132,pi/2,1.974):
        fold('学一 · 远处棉被',1.384,.978,DUVET,2.081,.017,0,.036,(PIN,PIN))

def build():
    palette()
    collection(CLOTHES)
    with place('楼间晾晒 · 西南立杆',HUB[0],HUB[1],0,HUB[2]) as hub:
        hub.parent=DB.objects.get('2026 · 学一、学二楼间步道')
        hub['架位']='R252_014 及学一、学二院落。近处衣物为参考 P001r、P015b、P015r 的生活情境推演。'
        hub['阵风']='11 件近景织物有绝对形态键，可编辑时间与网格。远侧衣物静置。'
        hub['镜头起止帧']=[CUE.start,CUE.end]
        hang()
