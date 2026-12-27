"""Branch hierarchies with curved leaders, shoots and folded leaves.

Every tree is an editable local mesh. Instances share only the mesh data.
Plant dimensions are in metres before individual planting variations.
"""
from core import *
from materials import mat,new
import poplar
import core as C

# height, crown radius, stem radius, first fork, boughs, tilt, foliage length, leaf width, bark
profiles={
    '玉兰':(5.34,2.171,.106,1.47,9,.686,.207,.123,'花皮'),
    '毛白杨':(18.7,5.51,.27,4.84,23,.84,.179,.118,'杨干'),
    '银杏':(11.8,3.54,.211,2.79,20,.48,.141,.14,'鳞皮'),
    '金杏':(11.1,3.74,.202,2.67,23,.48,.142,.135,'鳞皮'),
    '国槐':(12.4,5.22,.32,3.24,12,.42,.159,.079,'粗皮'),
    '悬铃木':(13.2,5.34,.297,3.71,14,.42,.186,.14,'花皮'),
    '黄栌':(4.16,2.17,.095,.85,11,.35,.115,.093,'榉皮'),
    '红枫':(3.86,2.113,.079,1.329,12,.381,.148,.14,'榉皮'),
    '樱花':(4.022,1.897,.105,1.107,10,.411,.117,.081,'榉皮'),
    '海棠':(5.03,2.947,.114,1.82,10,.37,.123,.073,'榉皮'),
    '紫叶李':(5.76,2.87,.129,1.66,11,.41,.125,.073,'榉皮'),
    '白蜡':(9.24,4.33,.205,2.35,12,.49,.164,.088,'花皮'),
    '垂柳':(11.63,5.31,.39,2.25,13,.63,.185,.056,'粗皮'),
    '雪松':(12.76,3.951,.221,1.31,32,.05,.187,.084,'鳞皮'),
    '龙柏':(6.2,1.173,.105,.34,22,.91,.13,.068,'粗皮'),
    '油松':(8.3,3.432,.222,2.43,13,.21,.19,.055,'鳞皮'),
    '水杉':(14.82,2.89,.247,2.13,31,.14,.14,.069,'鳞皮'),
    '竹':(5.3,.85,.028,.93,17,.71,.238,.051,'竹青'),
}
palettes={
    '玉兰':'深槐 榆叶 青竹 国槐叶 秋槐',
    '毛白杨':'深槐 榆叶 国槐叶 杨叶 早秋',
    '金杏':'杏阴 暗杏 秋杏 金杏 杏黄',
    '银杏':'深槐 杨叶 嫩梢 梧桐 金杏',
    '国槐':'墨叶 深槐 榆叶 国槐叶 嫩梢',
    '悬铃木':'墨叶 深槐 国槐叶 杨叶 早秋',
    '黄栌':'暗红 红枫 枫叶 黄栌 蜜橙',
    '红枫':'暗红 红枫 红枫 枫叶 蜜橙',
    '樱花':'墨叶 榆叶 秋槐 海棠红 黄砂',
    '紫叶李':'李暗 李紫 李红 李红 秋紫',
    '海棠':'墨叶 榆叶 国槐叶 杨叶 海棠红',
    '白蜡':'深槐 榆叶 国槐叶 嫩梢 秋槐',
    '垂柳':'柳阴 榆叶 国槐叶 早秋 嫩梢',
    '雪松':'冷松 松荫 松绿 松梢 柏青',
    '油松':'松荫 松绿 松针 松梢 柏青',
    '水杉':'粗叶 杉叶 杨叶 梧桐 蜜橙',
    '龙柏':'松荫 冷松 松绿 松梢 松梢',
    '竹':'深槐 榆叶 青竹 青竹 早秋',
}
sizes={}
stock={}
pit=None
def palette():
    if '杨干' in mats:return
    for k,h in {
        '杏阴':'805027','暗杏':'aa701e','杏黄':'ffdc63','柳阴':'344728',
        '暗红':'672725','李暗':'331f26','李紫':'552337','李红':'85313e','秋紫':'aa4940',
        '冷松':'1e3731','松荫':'192b22','柏青':'4f7046','粗叶':'37462a','青竹':'528338','海棠红':'b96933',
    }.items():
        o=mat(k,h,.74,spec=.12);nt=o.node_tree;b=nt.nodes.get('Principled BSDF')
        b.location=(-279,136)
        t=new(nt,'BsdfTranslucent',-248,401)
        t.inputs[0].default_value=rgb(h)
        mixnode=new(nt,'MixShader',83,204)
        mixnode.inputs[0].default_value=.443 if k in ('杏阴','暗杏','杏黄') else .34
        for n,p in [(b,1),(t,2)]:nt.links.new(n.outputs[0],mixnode.inputs[p])
        nt.links.new(mixnode.outputs[0],nt.nodes.get('Material Output').inputs[0])
    for k,h in [('竹节','8c8c48'),('竹青','618043'),('嫩竹','838741'),('枝','514235'),('竹杆','707a27'),('枝头','6d6c32'),('枝梢','665038')]:
        mat(k,h,.78)
    # High canopy leaves are partially transparent to the direct beam.
    # These material copies affect the avenue trees only.
    names=[]
    for key in palettes['毛白杨'].split():
        name='高枝·'+key
        names.append(name);o=mats[key].copy();o.name=name;mats[name]=o
        nt=o.node_tree;wire=nt.links.new
        poplar.pigment(nt)
        out=nt.nodes.get('Material Output');original=out.inputs[0].links[0].from_socket
        mux=new(nt,'MixShader',464,316)
        path=new(nt,'LightPath',143,-321)
        tr=new(nt,'BsdfTransparent',82,-34)
        tr.inputs[0].default_value=(.557,.629,.476,1)
        wire(original,mux.inputs[1]);wire(tr.outputs[0],mux.inputs[2])
        wire(path.outputs['Is Shadow Ray'],mux.inputs[0]);out.location=(701,319)
        wire(mux.outputs[0],out.inputs[0])
    palettes['毛白杨']=' '.join(names)
    # Worn lime wash, shallow lenticels and mottled planes.
    for k,c1,c2,c3,sx,sz,scale,threshold in [
        ('杨干','514b40','756d64','aeab99',1.7,3.9,3.55,.042),
        ('花皮','514a3c','958e77','cec4ab',1.5,1.2,2.56,.028),
        ('粗皮','201c19','4e4238','7f7266',3.3,.69,6,.14),
        ('鳞皮','302b27','584337','8b715b',3,1.48,7,.088),
        ('榉皮','372921','644837','816e5a',1.8,2.2,6,.138),
        ('石灰浆','705f4e','d5d4c5','eeeee5',2.4,1.9,7,.033)
    ]:
        o=mat(k,c2,.79,spec=.245);nt=o.node_tree;pr=nt.nodes.get('Principled BSDF')
        tex=new(nt,'TexCoord',-1224,210)
        t=new(nt,'VectorMath',-1018,190);t.operation='MULTIPLY';t.inputs[1].default_value=(sx,sx,sz)
        nt.links.new(tex.outputs['Object'],t.inputs[0])
        n=new(nt,'TexNoise',-784,144)
        for kk,v in [('Scale',scale),('Detail',4.75),('Roughness',.64),('Distortion',.19)]:n.inputs[kk].default_value=v
        nt.links.new(t.outputs[0],n.inputs[0])
        ramp=new(nt,'ValToRGB',-502,218)
        c=ramp.color_ramp
        c.elements[0].color=rgb(c1);c.elements[1].color=rgb(c3)
        c.elements[0].position=.23 if k=='石灰浆' else .368
        c.elements[1].position=.594+threshold
        center=.31 if k=='石灰浆' else .478
        c.elements.new(center-threshold/2).color=rgb(c1)
        c.elements.new(center).color=rgb(c2)
        c.elements.new(center+.081).color=rgb(c2)
        c.elements.new(center+.081+threshold).color=rgb(c3)
        nt.links.new(n.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],pr.inputs[0])
        bump=new(nt,'Bump',-154,-46);bump.inputs['Distance'].default_value=.029;bump.inputs['Strength'].default_value=.58
        nt.links.new(n.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],pr.inputs['Normal'])

def xyz(x,y,z):return V((x,y,z))
def polar(a,r,z):return xyz(r*cos(a),r*sin(a),z)
def slide(pts,t):
    i=clamp(t,0,.999999)*(len(pts)-1);k=int(i)
    return pts[k].lerp(pts[k+1],i-k)
def limb(pts,r,m,n=6,r1=.005,flush_base=False,shape=1.25,flute=0):
    # Parallel-transport the cross section, retaining the flutes of the trunk.
    prev=None;vv=[];ff=[];base_faces=[];k=0
    npts=len(pts)
    weights=[u(1-flute,1+flute) for _ in range(n)]
    for j,p in enumerate(pts):
        f=(pts[min(j+1,npts-1)]-pts[max(j-1,0)]).normalized()
        if prev is None:g=f.orthogonal().normalized()
        else:g=(prev-prev.dot(f)*f).normalized()
        prev=g
        h=f.cross(g)
        a=j/(npts-1)
        rr=mix(r1,r,(1-a)**shape)
        if flush_base and j==0:rr*=1.355
        vv.extend(p+(x*g+y*h)*(rr*b) for (x,y),b in zip(circle(n),weights))
        if j:
            if flush_base and p.z<=1.512:base_faces.extend(bridge(n,True,k-n))
            else:ff.extend(bridge(n,True,k-n))
        k+=n
    mesh(vv,ff+base_faces,m,True)
    if base_faces:slots[-len(base_faces):]=[indices.setdefault('石灰浆',len(indices))]*len(base_faces)

def leaves(vectors,kind,l,w,lod,catalog=None):
    if not vectors:return
    # vectorized paired leaves around each small shoot
    rng=np.random.default_rng(R.getrandbits(32))
    arr=np.asarray(vectors,np.float32)
    conifer=kind in ('油松','龙柏','雪松','水杉')
    fan=kind in ('银杏','金杏')
    willow=kind=='垂柳';bamboo=kind=='竹'
    count=6 if lod else (10 if conifer or willow or bamboo else 9)
    if lod:l*=2.16;w*=2.59
    elif kind in ('国槐','悬铃木','毛白杨','白蜡'):
        l*=1.097;w*=1.137
    n=len(arr)*count
    def rand(a,b):return rng.uniform(a,b,(n,1)).astype(np.float32)
    unit=lambda a:a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-6)
    t=((np.arange(n)%count).astype(np.float32).reshape(-1,1)+rand(.34,.98))/count
    p=arr[:,:3].repeat(count,axis=0);v=(arr[:,3:6]-arr[:,:3]).repeat(count,axis=0)
    hue=arr[:,6].repeat(count)
    base=p+v*t
    axis=unit(v)
    phase=(rng.uniform(0,tau,(len(arr),1)).astype(np.float32).repeat(count,axis=0)+2.4*t*count+rand(-.3,.3))
    a=unit(np.cross(axis,[0,0,1]).astype(np.float32));b=unit(np.cross(axis,a))
    direction=unit((a*np.cos(phase)+b*np.sin(phase))*rand(.55,1.25)+axis*rand(.4,1.42))
    direction[:,2:3]+=rand(-.55,.17) if not conifer else rand(-.04,.51)
    if willow:direction[:,2:3]-=1.1
    if bamboo:direction[:,2:3]-=.4
    direction=unit(direction)
    normal=unit(np.cross(direction,np.array([0.,0.,1.],np.float32)))
    slant=rand(-.82,.82)
    side=(normal*np.cos(slant)+np.cross(direction,normal)*np.sin(slant))
    lift=unit(np.cross(side,direction))
    length=rand(.69,1.17)*l;half=rand(.38,.58)*w
    tip=base+direction*length
    centre=base+direction*(length*(.64 if fan else .424))
    edge=side*half
    offset=lift*half*rand(.12,.5)
    if lod:
        q=centre+edge;r=centre-edge
        vs=np.stack((base,q,tip,r),1).reshape(-1,3)
        fs=np.arange(n*4,dtype=np.int32).reshape((-1,4))
    elif kind=='毛白杨':
        vs,fs=poplar.contour(base,edge,direction*length,offset,tip)
    elif kind=='红枫':
        # Two notched half-palms with a central fold.
        y=direction*length
        vs=np.stack((base,base+edge+y*.291,base+edge*.58+y*.364,
                     base+edge*.812+y*.785,base+edge*.302+y*.57,tip+offset,
                     base-edge*.302+y*.57,base-edge*.812+y*.785,
                     base-edge*.58+y*.364,base-edge+y*.291),axis=1).reshape(-1,3)
        fs=(np.arange(n,dtype=np.int32).reshape(-1,1,1)*10+np.array([[0,1,2,3,4,5],[0,5,6,7,8,9]],np.int32)).reshape(-1,6)
    elif fan:
        # Autumn ginkgo. Split into two lobes around a shallow midrib.
        # The petiole is pinched at 20%, the outer edges curl at different
        # heights and the notch depth varies between neighbouring blades.
        if kind=='金杏':
            long=direction*length
            edge*=.919;offset*=.625
            notch=base+long*rand(.728,.953)+offset*.8
            ribs=[base]
            for sign in (1.,-1.):
                s=sign*edge
                curl=rand(.46,1.316)*offset
                ribs.extend([base+long*.192+s*.025+offset*.164,
                    base+long*.397+s*.565+offset*.012,
                    base+long*.654+s*.963-curl*.329,
                    base+long*.761+s*.971-curl*.179,
                    base+long*.898+s*.677+curl*.057,
                    base+long*.972+s*.283+curl*.355,
                    base+long*.969+s*.062+offset*.658])
            ribs.append(notch)
            vs=np.stack(ribs,axis=1).reshape(-1,3)
            fanfaces=np.array([[0,1,2,3,4,5,6,7,15],[0,15,14,13,12,11,10,9,8]],np.int32)
            fs=(np.arange(n,dtype=np.int32).reshape(-1,1,1)*16+fanfaces).reshape(-1,9)
        else:
            vs=np.stack((base,centre+edge*.79,tip+edge,tip-direction*length*.17+offset,tip-edge,centre-edge*.79),axis=1).reshape(-1,3)
            fs=(np.arange(n,dtype=np.int32).reshape(-1,1,1)*6+np.array([[0,1,2,3],[0,3,4,5]],np.int32)).reshape(-1,4)
    else:
        right=centre+edge;left=centre-edge
        vs=np.stack((base,right,tip,centre+offset,left),1).reshape(-1,3)
        fs=(np.arange(n,dtype=np.int32).reshape(-1,1,1)*5+np.array([[0,1,2,3],[0,3,2,4]],np.int32)).reshape(-1,4)
    swatches=catalog or palettes[kind].split()
    colors=np.clip(np.rint((hue+rng.normal(0,.71,n))*(len(swatches)-1)*.25),0,len(swatches)-1).astype(np.int32)
    if not lod:colors=np.repeat(colors,2)
    return (vs,fs,colors,swatches)

def bundle(name,leafbuf):
    # Write the compact variable-sided branch topology and uniform leaves in
    # one block. This avoids Python objects for hundreds of thousands of leaves.
    if not leafbuf:return flush(name,asset=True)
    nv,nf=len(verts),len(faces)
    v2,f2,c2,sw=leafbuf
    me=DB.meshes.new(name)
    me.vertices.add(nv+len(v2))
    me.vertices.foreach_set('co',np.vstack((np.asarray(verts,dtype=np.float32).reshape((-1,3)),v2)).ravel())
    c0=np.array([len(f) for f in faces],np.int32)
    start=np.cumsum(np.r_[np.int32(0),c0[:-1]],dtype=np.int32)
    n0=int(c0.sum())
    loops=np.concatenate((np.fromiter((i for f in faces for i in f),dtype=np.int32,count=n0),f2.ravel()+nv))
    me.loops.add(len(loops));me.loops.foreach_set('vertex_index',loops)
    me.polygons.add(nf+len(f2))
    me.polygons.foreach_set('loop_start',np.concatenate((start if nf else [],np.arange(len(f2),dtype=np.int32)*f2.shape[1]+n0)).astype(np.int32))
    index=np.asarray([indices.setdefault(m,len(indices)) for m in sw],np.int32)
    for m in indices:me.materials.append(mats[m])
    me.polygons.foreach_set('material_index',np.concatenate((np.array(slots,dtype=np.int32),index[c2])))
    if smooth:
        b=np.zeros(nf+len(f2),np.bool_);b[smooth]=True;me.polygons.foreach_set('use_smooth',b)
    me.update(calc_edges=True)
    if f2.shape[1]==11 and sw[0].startswith('高枝·'):poplar.veins(me,nv)
    verts.clear();faces.clear();slots.clear();indices.clear();smooth.clear()
    return me

def form(kind,lod,variant):
    H,D,r,fork,n,angle,L,W,bark=profiles[kind]
    pine=kind in ('雪松','龙柏','油松','水杉')
    bamboo=kind=='竹';willow=kind=='垂柳'
    cone=kind in ('雪松','龙柏','水杉')
    palm=kind in ('银杏','金杏')
    broad=kind in ('玉兰','悬铃木','国槐','油松','白蜡','黄栌','红枫','樱花','海棠','紫叶李','垂柳')
    skew=R.uniform(0,tau);turn=u(-1.2,1.2)
    fork*=u(.83,1.19)
    level=H*(.657 if broad else .969)
    lean=u(.028,.113) if broad or bamboo else u(.02,.064)
    heights=[0,.27,1.494] if fork>1.65 else [0,.171]
    heights+=list(np.linspace(fork,level,15 if bamboo else 11))
    stem=[]
    for z in heights:
        t=z/level
        p=polar(skew+turn*t+.17*sin(t*13),z*lean*t**.19,z)
        p+=polar(u(0,tau),u(0,r*.288)*t,0)
        stem.append(p)
    white=(fork>=1.72 and not pine)
    limb(stem,r,bark,8 if lod else (9 if bamboo else 15),r1=r*.092,flush_base=white,shape=.855,flute=.107 if not bamboo else 0)
    if variant in (4,5) and white and not lod and not bamboo:
        # P104b, P105f/l: a narrow yellow band caps the whitewash.
        pts=[]
        for t in (.823,1.):
            loop=[stem[1].lerp(stem[2],t)]+[verts[i].lerp(verts[i+15],t) for i in range(15,30)]
            pts.extend([loop[0].lerp(p,1.021) for p in loop[1:]])
        mesh(pts,bridge(15),'金黄',True)
    if not lod and not bamboo:
        for i in range(7):
            a=tau/7*i+u(-.18,.18)
            limb([polar(a,r*.83,.209),polar(a,r*1.37,.038),polar(a+.22,r*1.83,-.017)],r*u(.12,.285),'石灰浆' if white else bark,6,r1=.02)
        if white:
            for i in range(7):
                a=u(0,tau);p=slide(stem,u(.29,.49))
                e=polar(a,r*.72,.062)
                rod(p+e*.58,p+e*1.18,r*.127,bark,8,r*.09)
    if bamboo:
        for x,y,z in stem[2:-1]:
            pole(x,y,z,.024,r*(1-z/level*.81)*1.23,'竹节',9)
    shoots=[]
    # Successive branches spiral around the leader. Primaries have gravity
    # sag and a growth curve that varies with their vertical position.
    for i in range(n):
        t=clamp((i+u(-.32,.36))/n)
        j=(len(heights)-(15 if bamboo else 11))
        p=slide(stem,(j+t*(len(heights)-1-j))/(len(heights)-1))
        a=skew+2.39996*i+u(-.477,.477)
        if broad:
            rad=D*u(.677,1.051)*(1-t**1.47*.74)
            dz=min(H-p.z,(H-fork)*mix(.35,.825,t**.72)*u(.78,1.28))
        elif cone:
            rad=D*u(.78,1.11)*(1-.92*t)
            dz=rad*u(-.22,.32)+angle*rad if kind!='龙柏' else min((H-p.z)*.92,rad*u(1.45,2.62))
        elif palm:
            rad=D*u(.643,1.114)*(1-.81*t**2)
            dz=min((H-p.z)*.92,rad*u(.34,.94))
        else:
            rad=D*u(.72,1.104)*(1-t**1.8*.8)
            dz=min((H-p.z)*.92,rad*u(.66,1.46))
        bend=rad*u(.13,.46)
        if willow:bend=-rad*.41
        if broad and not pine and not willow:bend=-rad*.12
        curl=u(-.522,.522);primary=[p]
        for q in range(1,7):
            b=q/6
            z=dz*b-bend*sin(b*pi)
            if kind=='毛白杨':
                z+=sin(b*pi)*.16*rad
            if pine and not cone:z=dz*b
            primary.append(p+polar(a+curl*b+u(-.11,.11),rad*b,z+u(-.07,.07)*rad))
        start=r*(.361 if broad else (.192 if cone else .238))*(1-t*.77)*u(.87,1.158)
        limb(primary,start,bark if not bamboo else '竹青',5 if lod else (8 if broad else 6),r1=.009 if not bamboo else .003,shape=1.01)
        count=(13 if broad else 9) if not pine else (14 if not cone else 8)
        if bamboo:count=5
        if kind=='毛白杨':count=12
        if lod:count=max(4,round(count*.711))
        for j in range(count):
            e=(j+u(.49,1.17))/count
            b=(.335 if broad and not pine else .185)
            pos=mix(b,1,e)
            B=slide(primary,pos)
            v=rad*(1.17-pos*.61)*u(.387,.667)
            v=min(D*.45,max(D*.157,v))
            if pine:v*=.681
            angle2=a+curl*pos+(-1)**(j%2)*u(.4,1.734)
            rise=u(-.55,.38) if willow else u(-.21,.42) if pine else u(-.32,1.73)
            if palm:rise=u(.28,1.62)
            if bamboo:rise=u(-.3,.66)
            Q=B+polar(angle2,v,v*rise)
            mid=B.lerp(Q,.47)+polar(angle2+pi/2,u(-.155,.155)*v,u(-.193,.12)*v)
            if not lod:limb([B,mid,Q],max(.008,start*(1-pos*.73)*.4),bark if start>.057 else '枝梢',5,r1=.005,shape=1)
            else:rod(B,Q,.018,'枝',4,.006,False,False)
            val=clamp(1.12+t*1.55+u(-.935,1.036),.72,3.74)
            cnt=4 if lod else (9 if broad or pine or palm else 7)
            if bamboo:cnt=4
            for k in range(cnt):
                frac=u(.2,.98) if k else 1
                d=slide([B,mid,Q],frac)
                phase=angle2+k*2.4+u(-.439,.539)
                l=(D*.131+L*.69)*u(.61,1.32)
                if pine:l*=.72
                flavor=val+u(-.565,.565)
                # Willow whips, conifer sprays and broadleaf terminal forks.
                if willow:
                    A=d;dr=min(max(.18,A.z-1.267),u(.59,3.38))
                    for q in range(4 if not lod else 2):
                        end=A+polar(phase+q*.18,l*[.214,.126,.049,.032][q],-dr*(.25 if not lod else .5))
                        shoots.append([*A,*end,flavor])
                        if not lod:rod(A,end,.006,'枝头',3,.003,False,False)
                        A=end
                    continue
                up=u(-.261,.909) if not pine else u(-.223,.49)
                tip=d+polar(phase,l*u(.44,.986),l*up)
                if not lod:rod(d,tip,.011 if not bamboo else .004,'枝头' if pine or bamboo else '枝梢',4,.0036,True,False)
                shoots.append([*d,*tip,flavor])
                for q in range(1 if lod else (3 if pine or broad else 2)):
                    turn=phase+q*2.939+u(-1.16,1.16)
                    base=d.lerp(tip,u(.24,.94));length=u(.29,.834)*l
                    other=base+polar(turn,length,length*(u(.08,1.12) if not bamboo else u(-.82,.23)))
                    shoots.append([*base,*other,flavor+u(-.6,.72)])
                    if not lod:rod(base,other,.0045,'枝头',3,.0026,False,False)
    name=kind+str(variant+1)+(' · 远' if lod else ' · 近')
    me=bundle(name,leaves(shoots,kind,L,W,lod))
    if variant==5:
        # P105f: old leaning tree on the outside of the row, regaining
        # vertical growth above the street. Plant with local -Y facing south.
        v=np.empty((len(me.vertices),3),np.float32)
        me.vertices.foreach_get('co',v.ravel())
        v[:,1]-=2.97*np.tanh(np.maximum(v[:,2],0)*.209)
        me.vertices.foreach_set('co',v.ravel())
        me.update()
    return me

def asset(kind,variant=0,lod=0):
    key=(kind,int(variant),int(lod))
    if key not in stock:
        palette()
        state=R.getstate()
        seed(('地大植物',key));check(not verts)
        me=stock[key]=form(*[kind,lod,variant])
        sizes[key]=len(me.polygons)
        R.setstate(state)
    return stock[key]
def tree(kind,x,y,h=None,w=1,z=.031,lod=0,v=None,a=None):
    # The reverse angle on Dida South Road skims the crown.
    if lod and -29<x<24 and -304<y<-259:
        if v is None:v=R.randrange(1)
        lod=0
    v=R.randrange(1 if lod else 3) if v is None else v
    me=asset(kind,v,lod)
    if a is None:a=u(-pi,pi)
    s=h/profiles[kind][0] if h else u(.841,1.081)
    return put(me,(x,y,z),a,(s*w*u(.951,1.11),s*w*u(.966,1.079),s))
