"""A student's field book and a hand specimen. Original still life for the film.

The desk is a separate set at true scale, below the site in the master scene.
No inference about a particular CUGB laboratory or a particular specimen.
The sequence uses real parallax, depth of field and native light objects.
"""
from core import *
from materials import mat,new
from surfaces import noise,ramp,tint
import core

from fieldcamera import Z
GROUP='14 · 序与跋'
RX,RY=-.066,.042
def point(x,y,z):return V((x,y,z))
def engraved(word,x,y,z,w,h,m,rot=0,face='衬',spacing=1):
    return text(word,x,y,z,w,h,m,rot,.000009,face,tilt=-pi/2,spacing=spacing,bevel=.000001)
def light(name,pt,target,e,c,width,height):
    data=DB.lights.new(name,'AREA')
    data.shape='RECTANGLE';data.size=width;data.size_y=height
    data.energy=e;data.color=c
    data.use_custom_distance=True;data.cutoff_distance=4.2
    data['功率基准']=e
    o=obj(name,data)
    o.parent=core.parent;o.location=pt
    o.rotation_euler=(V(target)-V(pt)).to_track_quat('-Z','Y').to_euler()
    return o

def shader():
    # Stone with fine-grained matrix and secondary, subparallel veins.
    rock=mat('手标本 · 暗色基质','4c4a48',.451,.214,spec=.47)
    nt=rock.node_tree;wire=nt.links.new
    pr=nt.nodes.get('Principled BSDF')
    pr.location=(701,101);nt.nodes.get('Material Output').location=(1071,146)
    p=new(nt,'NewGeometry',-1482,480,'地质 · 米')
    coord=p.outputs['Position']
    skew=new(nt,'VectorMath',-1172,639,'裂隙')
    skew.operation='MULTIPLY';skew.inputs[1].default_value=(1.48,.467,1.139)
    wire(coord,skew.inputs[0])
    ng=noise(nt,-890,733,'基质',skew.outputs[0],32,7,.658,1.56)
    bg=ramp(nt,-526,703,'暗色围岩',ng,[(.27,'161c24'),(.399,'363c42'),(.491,'404b52'),(.568,'6c736e'),(.657,'8e8e7f'),(.77,'bda879')])
    layer=new(nt,'VectorMath',-1164,252,'顺层');layer.operation='DOT_PRODUCT'
    layer.inputs[1].default_value=(.438,.899,1.538);wire(coord,layer.inputs[0])
    shear=noise(nt,-1112,-157,'错位',coord,49,5.22,.537,.673)
    scale=new(nt,'Math',-841,287,'尺度');scale.operation='MULTIPLY';scale.inputs[1].default_value=98
    wire(layer.outputs['Value'],scale.inputs[0])
    wav=new(nt,'Math',-589,342,'弯曲脉');wav.operation='MULTIPLY_ADD'
    wire(shear,wav.inputs[0]);wav.inputs[1].default_value=1.22;wire(scale.outputs[0],wav.inputs[2])
    fract=new(nt,'Math',-396,303,'层理');fract.operation='FRACT';wire(wav.outputs[0],fract.inputs[0])
    mask=ramp(nt,-156,393,'石英细脉',fract.outputs[0],[(.092,.081),(.247,.357),(.273,.933),(.302,.52),(.405,.207),(.477,.046),(.742,.01),(.864,.269)])
    vein=new(nt,'MixRGB',204,532,'矿脉');wire(mask,vein.inputs[0]);wire(bg,vein.inputs[1])
    vein.inputs[2].default_value=rgb('958a70')
    detail=noise(nt,-681,-229,'晶粒',coord,1322,4.5,.749,.179)
    mica=ramp(nt,-344,-153,'碎屑与云母',detail,[(.243,.228),(.472,.647),(.601,1.426),(.639,2.453),(.763,4.991)])
    wire(tint(nt,453,276,'碎面',vein.outputs[0],mica,.826),pr.inputs[0])
    rough=ramp(nt,-342,-425,'糙度',detail,[(.339,.667),(.493,.508),(.619,.289),(.761,.163)])
    wire(rough,pr.inputs['Roughness'])
    b=new(nt,'Bump',233,-180,'细砂');b.inputs['Distance'].default_value=.00054;b.inputs['Strength'].default_value=.72
    wire(detail,b.inputs['Height']);wire(b.outputs[0],pr.inputs['Normal'])
    for k,h,r,m in [('黄铁矿','efcb80',.244,.864),('辉光','bd8744',.342,.768),
        ('氧化面','805232',.367,.716),('孔雀绿','367671',.471,.138),
        ('晶根','a5a692',.219,.023),('白晶','c4e3ea',.105,.014),
        ('烟晶','8899a5',.155,.034),('三方晶','ead8bb',.187,.031)]:
        a=mat('晶簇 · '+k,h,r,m,spec=.517,coat=.18)
        nt=a.node_tree;wire=nt.links.new;pr=nt.nodes.get('Principled BSDF')
        if k in ('白晶','烟晶','三方晶','晶根'):
            pr.inputs['Transmission Weight'].default_value={'白晶':.843,'烟晶':.661,'三方晶':.513,'晶根':.364}[k]
            pr.inputs['IOR'].default_value=1.545
            density=noise(nt,-902,735,'絮状包体',new(nt,'TexCoord',-1191,732).outputs['Object'],721,4.56,.652,.382)
            amount=pr.inputs['Transmission Weight'].default_value
            wire(ramp(nt,-565,688,'晶内散射',density,[(.264,.053),(.443,amount*.775),(.492,amount),(.735,.929)]),pr.inputs['Transmission Weight'])
        # Long scratches and terraces catch the rim at different angles.
        pos=new(nt,'TexCoord',-1197,218,'物体坐标')
        pat=new(nt,'VectorMath',-975,246,'细晶纹');pat.operation='MULTIPLY'
        pat.inputs[1].default_value=(1.59,1.083,5.93 if m>.7 else 2.916)
        wire(pos.outputs['Object'],pat.inputs[0])
        q=noise(nt,-704,253,'晶面条纹',pat.outputs[0],468,3.67,.618,.149)
        m0=ramp(nt,-432,240,'摩擦',q,[(.298,r*.522),(.481,r*.887),(.589,r*1.184),(.711,r*1.743)])
        wire(m0,pr.inputs['Roughness'])
        b=new(nt,'Bump',-208,-82,'小阶');b.inputs['Distance'].default_value=.000142 if m>.7 else .000097;b.inputs['Strength'].default_value=.62
        wire(q,b.inputs['Height']);wire(b.outputs[0],pr.inputs['Normal'])
        # Tints within the individual crystals and stepped growth lines.
        tex=noise(nt,-626,-384,'蚀刻',pos.outputs['Object'],3432,3.784,.622,.846)
        patina=ramp(nt,-381,-394,'晶面侵蚀',tex,[(.22,.319),(.426,.73),(.584,1.04),(.762,1.589)])
        pat=new(nt,'MixRGB',-103,-438,'色变')
        pat.blend_type='MULTIPLY';pat.inputs[0].default_value=.892 if m>.7 else .412
        pat.inputs[1].default_value=rgb(h)
        wire(patina,pat.inputs[2]);wire(pat.outputs[0],pr.inputs['Base Color'])
    mat('手标本 · 铁斑','774634',.67)
def body():
    # Vectorised ridged displacement of a flattened, double-ended surface.
    n,m=336,143
    a,b=np.meshgrid(np.arange(n)*(tau/n),np.linspace(-pi*.5+.012,pi*.5-.012,m))
    rng=np.random.default_rng(6863)
    x=np.cos(a)*np.cos(b);y=np.sin(a)*np.cos(b);z=np.sin(b)
    f=lambda u:np.sign(u)*np.abs(u)**.737
    px=f(x);py=f(y);pz=f(z)
    from lighting import noise as val
    g=rng.random((512,512),dtype=np.float32)
    grain=0
    for j in range(7):
        a=j*2.183
        t=(1.76**j)*1.92
        xa,ya,za=px*cos(a)+py*sin(a),py*cos(a)-px*sin(a),pz
        q=val((xa+.53*za)*t+j*112+27.151,(ya-.57*za)*t+11*j+35.742,g)
        grain+=(.13-abs(q-.526))*.58**j
    h=(1+.34*grain)
    xx=px*.0653*h
    yy=(py+.116*px)*.0407*h
    zz=.0256+.0316*pz*(h+.23*grain)
    zz+=.006*np.sin(px*3.39+.69)*np.maximum(.2,pz)
    zz+=.0051*np.minimum(.76,1-py)*pz
    # A planar base rests on the desk.
    zz=np.maximum(zz,.000034)
    points=list(zip(xx.flatten(),yy.flatten(),zz.flatten()))
    faces=[]
    for j in range(m-1):
        for i in range(n):
            u=j*n+i;v=j*n+(i+1)%n
            if (j+i)%2:faces.extend(((u,v,v+n),(u,v+n,u+n)))
            else:faces.extend(((u,v,u+n),(v,v+n,u+n)))
    faces.extend([tuple(reversed(range(n))),tuple(range((m-1)*n,m*n))])
    mesh(points,faces,'手标本 · 暗色基质')
    return flush('手标本 · 切底与破裂面'),points

def prism(pos,normal,r,h,k,seed):
    # Trigonal termination on a six-sided prism; the alternating faces
    # vary in area. Crystals taper into a common base.
    angle=u(0,tau);rad=u(.813,1.152)
    v=[]
    v1=normal.orthogonal().normalized()
    v2=normal.cross(v1).normalized()
    def P(x,y,z):return pos+x*v1+y*v2+z*normal
    shift=u(-.27,.27)
    for i in range(6):
        a=angle+tau*i/6
        c=cos(a);s=sin(a)
        v.append(P(.73*r*c,.73*rad*r*s,-h*.618))
        v.append(P(r*c,r*rad*s,h-r*u(.731,1.222)))
        v.append(P(.389*r*c+shift*.45*r,.389*r*rad*s,h-r*(.389+.197*(-1)**(i+seed))))
    v.append(P(shift*r,0,h))
    faces=[tuple(reversed(range(0,18,3)))]
    for i in range(6):
        a=i*3;b=(a+3)%18
        faces.extend([(a,b,b+1,a+1),(a+1,b+1,b+2),(a+1,b+2,a+2),(a+2,b+2,18)])
    mesh(v,faces,'晶簇 · '+k)
    # Infinitesimal lateral growth steps, following the major flats.
    # Avoid regular, lathed stripes across all six faces.
    if r<.000413:return
    g=random.Random(711+int(1e6*abs(pos.z))+seed)
    for j in range(6):
        j0=j*3;j1=(j0+3)%18
        head,tip=v[j0+1],v[j1+1]
        mid=(head+tip)*.5
        n=(tip-head).cross(normal).normalized()
        for k0 in range(g.randint(1,5)):
            f=g.uniform(.468,.971)
            left=v[j0].lerp(head,f);right=v[j1].lerp(tip,f)
            a,b=left.lerp(right,g.uniform(.02,.36)),right.lerp(left,g.uniform(.04,.49))
            m=normal*(r*g.uniform(.011,.066))
            L=n*(r*.014)
            quad(a,b,b+L+m,a+L+m,'晶簇 · '+k)
            quad(a+L+m,b+L+m,b+1.7*m,a+1.7*m,'晶簇 · '+k)

def spark(pos,normal,r,m):
    # Small cuboids in a natural orientation, some with twin growth.
    axis=normal.orthogonal().normalized()
    q=normal.cross(axis)
    t=u(0,tau)
    p1=(axis*cos(t)+q*sin(t))*r
    p2=(axis*-sin(t)+q*cos(t))*r*u(.754,1.072)
    p3=normal*r*u(.831,1.214)
    v=[pos+t*p3+i*p1+j*p2 for t in (-1.43,.829)
       for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    mesh(v,boxfaces,'晶簇 · '+m)
    if r<.000434:return
    g=random.Random(463+int(1e6*abs(pos.x)))
    for j,(a,b,c,d) in enumerate(boxfaces[1:]):
        face=[v[a],v[b],v[c],v[d]]
        if g.random()>.5:
            face=face[1:]+[face[0]]
        e,f,h,k=face
        o=(f-e).cross(k-e).normalized()
        for i in range(g.randint(3,8)):
            t=g.uniform(.03,.95)
            split=g.uniform(.012,.069)
            P=e.lerp(f,t);Q=k.lerp(h,t)
            lo=P.lerp(Q,g.uniform(.019,.417));hi=Q.lerp(P,g.uniform(.018,.39))
            step=(f-e)*split
            raised=o*r*g.uniform(.012,.040)
            quad(hi,lo,lo+raised+step,hi+raised+step,'晶簇 · '+m)
            quad(hi+raised+step,lo+raised+step,lo+step*1.27,hi+step*1.27,'晶簇 · '+m)

def sample():
    from mathutils.bvhtree import BVHTree
    rock,points=body()
    tree=BVHTree.FromPolygons(points,[p.vertices[:] for p in rock.data.polygons],all_triangles=False)
    for x,y,radius,n,quartz in [
        (-.026,.012,.0127,87,True),(.019,.005,.0094,54,True),
        (.039,-.019,.006,38,True),(-.047,-.014,.006,17,True),
        (-.004,-.009,.0142,107,False),(-.039,-.024,.0097,72,False),(.034,.019,.0068,44,False)]:
        for j in range(n):
            a=u(0,tau);t=sqrt(u(.001,.999))
            dx=x+radius*t*cos(a)*1.3;dy=y+radius*t*sin(a)*.65
            pos,normal,_,_=tree.ray_cast(V((dx,dy,.119)),V((0,0,-1)),.105)
            if pos is None:continue
            p=(pos*1.).copy()
            p.z-=.000429
            normal=(normal*.354+V((dx*7+u(-.358,.358),dy*9+u(-.383,.383),u(.538,1)))).normalized()
            if quartz:
                w=u(.061,.261)*(1-.575*t)*radius
                h=w*u(2.18,5.332)
                prism(p,normal,w,h,choice(['白晶','白晶','烟晶','三方晶','晶根']),j)
            else:
                w=u(.041,.148)*(1-.496*t)*radius
                spark(p,normal,w,choice(['黄铁矿','黄铁矿','辉光','氧化面']))
    faces0=[p for p in points if p[2]>.0178 and p[2]<.0666]
    for j in range(2306):
        p=V(choice(faces0))
        bed=(p.x*3.6+p.z*5.8-p.y*.911)
        if j>1151 and abs(sin(bed*35))>.347:continue
        normal=(V((p.x,p.y,p.z-.024)).normalized()+V((u(-.711,.711),u(-.774,.774),u(-.3,.66)))).normalized()
        if p.z<.002 or p.length<.016:continue
        spark(p,normal,u(.000062,.000289)*(1+.712*(sin(bed*91)>.65)),choice(['黄铁矿','黄铁矿','辉光','孔雀绿','氧化面','晶根']))
    flush('金属结晶与石英晶簇',bevel=.000026)

def room():
    mat('记录台 · 吸光布','172027',.931)
    desk=mat('记录台 · 老榆木','754329',.568,spec=.461)
    nt=desk.node_tree;wire=nt.links.new
    pr=nt.nodes.get('Principled BSDF')
    geom=new(nt,'NewGeometry',-1156,362,'米')
    stripe=new(nt,'VectorMath',-945,358,'木纹向');stripe.operation='MULTIPLY'
    stripe.inputs[1].default_value=(1,9.431,3.)
    wire(geom.outputs['Position'],stripe.inputs[0])
    q=noise(nt,-714,349,'木纤维',stripe.outputs[0],12.416,7.172,.658,1.31)
    tone=ramp(nt,-385,455,'木色',q,[(.181,'3b221d'),(.364,'63321f'),(.516,'885337'),(.579,'9d6747'),(.638,'8a5133'),(.751,'b57b54')])
    wire(tone,pr.inputs[0])
    b=new(nt,'Bump',-226,-76,'细木纹')
    b.inputs['Distance'].default_value=.000599;b.inputs['Strength'].default_value=.321
    wire(q,b.inputs['Height']);wire(b.outputs[0],pr.inputs['Normal'])
    slab(0,0,0,1.662,1.154,.049,desk.name)
    flush('实习簿 · 木桌',bevel=.005)
    for t in (-1,1):
        box(0,1.5*t,.582,3.116,.04,2.57,'记录台 · 吸光布')
        box(1.5*t,0,.582,.04,3.116,2.57,'记录台 · 吸光布')
    for z in (1.837,-.589):box(0,0,z,3.1,3.1,.052,'记录台 · 吸光布')
    flush('调光 · 隔光板')
    focus=(RX,RY,.046)
    light('桌面 · 低角度日光',(-.419,.293,.236),focus,6.72,(1.,.604,.239),.169,.037)
    light('桌面 · 窗外蓝光',(.353,.191,.271),focus,2.49,(.436,.683,1),.486,.262)
    light('桌面 · 开卷',(-.17,-.356,.22),focus,.754,(.717,.843,1),.154,.269)
    light('桌面 · 头顶散射',(.06,-.06,.49),focus,.794,(1,.849,.673),.496,.474)

def build():
    seed('野簿 · 29')
    collection(GROUP+'/观察台')
    with place('观察台 · 仅为叙事搭景',z=Z) as root:
        root['用途']='原创地质实习簿和手标本。单独布光的微缩摄影台，不是实际地下空间。'
        room();shader()
        collection(GROUP+'/手标本')
        with place('采集号 01',RX,RY):sample()
        collection(GROUP+"/罗盘")
        import fieldkit
        fieldkit.build()
        collection(GROUP+"/野簿")
        import journal
        journal.build()
    view()

def view():
    collection('14 · 序与跋/天际')
    with place('天际 · 借景',z=Z):
        room=mat('桌面 · 微曦','ccbfa4')
        nt=room.node_tree;wire=nt.links.new
        geom=new(nt,'TexCoord',-1113,386)
        sep=new(nt,'SeparateXYZ',-843,367)
        wire(geom.outputs['Generated'],sep.inputs[0])
        col=ramp(nt,-525,365,'破晓',sep.outputs['Z'],[(.02,'e58c3d'),(.293,'e67b2d'),(.34,'52aadb'),(.382,0),(.46,0),(.65,'284169')])
        for e,color in zip(col.node.color_ramp.elements,[(.005,.019,.033), (.767,.186,.043),(1.734,.574,.144),(.616,.212,.127),(.067,.111,.216),(.008,.044,.101)]):e.color=(*color,1)
        col.node.color_ramp.interpolation='B_SPLINE'
        # Low cirrus. The geometry of the small stage is deliberately
        # outside the normal macro depth of field.
        co=new(nt,'VectorMath',-1369,805,'卷云');co.operation='MULTIPLY'
        wire(geom.outputs['Generated'],co.inputs[0]);co.inputs[1].default_value=(1.,.972,7.823)
        cirrus=noise(nt,-1137,882,'云痕',co.outputs[0],6.9,7,.626,.317)
        wool=ramp(nt,-838,861,'薄雾',cirrus,[(.455,0),(.568,.063),(.643,.286),(.738,.558)])
        cover=new(nt,'MixRGB',-179,686,'金色边缘');cover.blend_type='ADD'
        wire(wool,cover.inputs[0]);wire(col,cover.inputs[1])
        cover.inputs[2].default_value=(1.116,.621,.377,1)
        col=cover.outputs[0]
        emit=new(nt,'Emission',93,536,'薄光')
        wire(col,emit.inputs[0]);wire(emit.outputs[0],nt.nodes.get('Material Output').inputs[0])
        room.cycles.emission_sampling='NONE'
        for j in range(32):
            a=pi*j/16
            A,B=[(.923*cos(q),.923*sin(q)) for q in (a,a+pi/16)]
            quad((*A,-.4),(*A,1.),(*B,1.),(*B,-.4),room.name)
        flush('远色')
        # Fragments of a distant silhouette behind the mineral.
        # These overlapping hills only exist on the field-book stage.
        for j,(r,c,h) in enumerate([(.798,'ad6249',.044),(.752,'5f4b4b',.023),(.659,'29303d',.011)]):
            shade=mat('明暗过渡 '+str(j),c,.849,glow=(.757,.472,.343)[j])
            g=random.Random(826+j)
            phase=[g.uniform(0,6) for i in range(8)]
            v=[]
            for i in range(769):
                a=(i/768-.5)*2.863+2.398
                ht=h+sum(.016*sin(a*11*1.9973**k+phase[k])*.561**k for k in range(8))
                v.extend([(r*cos(a),r*sin(a),z) for z in (-.08,ht)])
            mesh(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(768)],shade.name)
            o=flush('窗影 · 虚焦远岫');o.visible_shadow=False
        # Specks in the window beam. Three currents drift in different
        # directions and also differ in distance to the lens.
        for j,(h,power) in enumerate([('ffab62',12.777),('ffd899',5.652),('ffe5c1',29.22),('eae6e5',9.71)]):
            mat('微尘'+str(j),h,.58,glow=power)
        g=random.Random(5481)
        for k in range(5):
            for j in range(43):
                a=g.uniform(1.616,3.518)
                dist=g.uniform(.083,.53)
                x,y,z=dist*cos(a),dist*sin(a),g.uniform(.016,.17)
                r=.000234*g.uniform(.193,1.273)
                blob(x,y,z,r,r,.83*r,'微尘'+str(g.choice([0,1,1,1,2,3,3])),6,4)
            o=flush('窗光 · 浮尘')
            o.visible_shadow=False
            p=o.location.copy();w=g.random()
            for f in (0,36,72,108,144,180):
                a=f*.027+w*6.27
                o.location=p+V((.008*cos(a),.008*sin(a),.0089*cos(a*.51)))
                o.keyframe_insert('location',frame=f)
        mat('太阳','ffc35b',.48,glow=48)
        blob(-.79,.271,.126,.024,.024,.024,'太阳',55,28)
        o=flush('天光');o.visible_shadow=False;o.visible_diffuse=False
        light('窗缝',(-.432,.162,.116),(-.052,.047,.062),6.676,(1,.462,.178),.088,.046)
        for o in DB.lights:
            if o.name.endswith('低角度日光'):o.energy=3.649
            if o.name.endswith('开卷'):o.energy=.364
            if o.name.endswith('头顶散射'):o.energy=.446
            if o.name.endswith('窗外蓝光'):o.energy=1.815
            if '功率基准' in o:o['功率基准']=o.energy

def warm_up(shot,curves):
    """Let the last glint of the bicycle light pick up the gold of the leaf.

    The dimmer on the desk lamp opens over one second. Exposure and the
    cooler window light stay unchanged. Key the actual source in stops,
    with short linear intervals even across the first frame's shutter.
    """
    lamp=DB.lights['桌面 · 读书灯']
    energy=next(fc for fc in curves(lamp) if fc.data_path=='energy')
    start=shot.start-.5
    peak=energy.evaluate(start+55)
    assert abs(peak-1.14)<.0001
    for j in range(15):
        u=j/14
        w=peak*2**(-3.91*(1.-u*u*(3.-2.*u))-.31)
        k=energy.keyframe_points.insert(start+1.75*j,w)
        k.interpolation='LINEAR' if j!=14 else 'CONSTANT'
    energy.update()

def light_cues(takes):
    """Native, discrete changes between the campus, map and coda."""
    collection(GROUP+'/观察台')
    with place('夜读 · 局部灯光',z=Z):
        h=light('桌面 · 读书灯',(.264,-.001,.137),(.199,-.026,0.),1.14,(1.,.659,.352),.046,.051)
        h.data.type='SPOT'
        l=h.data;l.shadow_soft_size=.009;l.spot_size=.709;l.spot_blend=.737
    bulbs={b:(b['功率基准'],tuple(b.color)) for b in DB.lights if '功率基准' in b}
    night={'桌面 · 窗外蓝光':(.362,(.187,.413,.939)),
           '桌面 · 开卷':(.236,(.205,.325,.633)),
           '桌面 · 读书灯':(1.14,(1.,.659,.352))}
    memoir=next(o for o in DB.objects if o.get('末页'))
    for f,v in [(0,-119),(next(t.start for t in takes if t.code=='letter')-.5,0)]:
        memoir.location.z=v
        memoir.keyframe_insert('location',index=2,frame=f)
    from film import freeze_between_cuts
    freeze_between_cuts([memoir])
    last=None
    for take in takes:
        c=take.code
        mode='lamp' if c=='letter' else 'page' if c=='route' else 'campus'
        if mode==last:continue
        last=mode
        for bulb,(watts,colour) in bulbs.items():
            if mode=='lamp':p,tint=night.get(bulb.name,(watts*.012,colour))
            elif mode=='campus' or bulb==l:p,tint=0,colour
            elif mode=='page':
                # Soften the grazing light. The page cuts to a sunny aerial.
                p,tint=watts*.527,colour
            else:p,tint=watts,colour
            bulb.energy=p;bulb.color=tint
            for k in ('energy','color'):bulb.keyframe_insert(k,frame=take.start-.5)
        for key in ('太阳','桌面 · 微曦'):
            nt=mats[key].node_tree
            for node in nt.nodes:
                if node.type not in ('EMISSION','BSDF_PRINCIPLED'):continue
                if node.type=='EMISSION':
                    v=node.inputs['Strength'];value=.018 if mode=='lamp' else 1.
                else:
                    v=node.inputs['Emission Strength']
                    value=0 if key!='太阳' else .026 if mode=='lamp' else 48.
                v.default_value=value
                v.keyframe_insert('default_value',frame=take.start-.5)
