"""Original procedural street vehicles. Positive local Y is the direction of travel.
No photos or registrations are rendered. Dimensions are stylistic classes in metres.
"""
from core import *
from materials import mat
import park

paints=[('珠光白','efeeea'),('铅银','a6acb2'),('亮黑','18202a'),('碧蓝','255689'),
        ('钛青','485860'),('红莓','982d35'),('青瓷','a3c4ba'),('云母棕','6b524a'),
        ('香槟车漆','b7a288'),('车黄','d59c33'),('薄荷','71a29c'),('电蓝','246694')]
def palette():
    if '轮圈' in mats:return
    for name,value in paints:
        mat(name,value,.232,.397,spec=.55,coat=.473)
    for name,value,rough,metal in [
            ('轮胎','25262a',.684,.08),('胎壁','201e21',.603,.058),('轮圈','c1c7ca',.262,.82),
            ('车玻','21313b',.119,.37),('车玻边','171a1d',.228,.213),('前风挡','2b3940',.106,.368),
            ('车门缝','26252a',.371,.327),('镜银','cdd0cb',.161,.823),('灯眉','dee3e9',.108,.455),
            ('尾灯','b51c24',.179,.373),('转向','f69426',.29,.71),('京蓝','245694',.412,.169),
            ('绿牌','81b581',.345,.168),('喜庆','de4551',.342,.115),('客车蓝','243580',.315,.274),
            ('车帘','33538b',.527,.137),('座革','4d4039',.468,0),('风挡天青','294c55',.125,.524)]:
        mat(name,value,rough,metal,spec=.57,coat=.27 if rough<.4 else 0)
    glass=mat('旅行车玻璃','122639',.109,.255,spec=.522,coat=.456)
    glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.621
    mat('示宽','ffe8d7',.192,.163,.613)
    mat('红光灯','ff452c',.174,.284,.256)

def loft(rows,m,soft=True,caps=True):
    n=len(rows[0]);r=len(rows);vs=[q for row in rows for q in row]
    if caps:
        face(list(reversed(rows[0])),m)
        face(rows[-1],m)
    mesh(vs,[q for j in range(r-1) for q in bridge(n,True,j*n)],m,soft)

def trimline(pts,r,m,n=8):
    pts=list(map(V,pts));rows=[]
    ref=V((0,0,1)) if abs((pts[-1]-pts[0]).normalized().z)<.735 else V((1,0,0))
    for i,P in enumerate(pts):
        d=norm(pts[max(0,i-1)],pts[min(len(pts)-1,i+1)])
        e=ref.cross(d).normalized()
        b=d.cross(e);ref=b
        rows.append([P+e*r*x+b*r*y for x,y in circle(n)])
    loft(rows,m)

def wheel(x,y,r,d,s,n=7,cap=False,coach=False):
    # Sidewall rolled onto the rim. The shoulder is inset from the outer X.
    def G(i,t,a):return x+s*d*i,y+r*t*cos(a),r+r*t*sin(a)
    # In the local cross section the order is inside rim to outside rim.
    segs=32 if not coach else 36
    rows=[[G(l,w,s*i*tau/segs)for i in range(segs)] for l,w in
          [(-.5,.686),(-.55,.814),(-.41,.976),(-.336,1.0),(.37,1),(.47,.978),(.537,.923),(.568,.804),(.521,.683)]]
    loft(rows,'轮胎')
    rod(G(.119,0,0),G(.529,0,0),.696*r,'胎壁',segs)
    toroid(x+s*.532*d,y,r,.669*r,.032*r,'轮圈','x',segs)
    toroid(x+s*.544*d,y,r,.771*r,.009*r,'胎壁','x',segs,4)
    for i in range(n):
        a=tau*i/n
        if not cap:
            for k in (-1,1):
                bar(G(.596,.174,a),G(.54,.67,a+k*.161),.089*r,.059*r,'轮圈')
        rod(G(.611,.163,a),G(.67,.163,a),r*.035,'铅灰',6)
    if cap:
        rod(G(.515,0,0),G(.561,0,0),.61*r,'铅灰',segs,r2=.47*r)
        for i in range(9):
            a=tau*i/9
            rod(G(.524,.447,a),G(.582,.447,a),.094*r,'玄',10)
    rod(G(.394,0,0),G(.636,0,0),.246*r,'轮圈',14,r2=.215*r)
    rod(G(.623,0,0),G(.661,0,0),.084*r,'车玻边',14)
    # contact patch
    box(x,y,.013*r,d*.776,r*.393,.026*r,'胎壁')

# width, length, height, wheel radius, front/rear axle (normalised in half-length),
# rear glass start, roof ends, front glass start, base of cabin
models={
 '三厢':(1.812,4.593,1.46,.318,.627,.579,-.767,-.419,.128,.517,.919),
 '两厢':(1.748,4.163,1.488,.305,.642,.598,-.96,-.715,.121,.552,.904),
 '旅行':(1.866,4.755,1.652,.353,.623,.563,-.956,-.691,.182,.556,1.027),
 '高顶':(1.843,4.773,1.819,.352,.631,.568,-.953,-.804,.368,.725,1.071),
 '流线':(1.872,4.751,1.443,.337,.649,.567,-.784,-.287,.076,.537,.929),
 '小型':(1.658,3.747,1.544,.294,.681,.599,-.945,-.693,.171,.612,.871),
 '越野':(1.904,4.694,1.702,.364,.664,.59,-.927,-.718,.227,.537,1.079)}
def sedan(key,m,trim=0,ev=False):
    W,L,H,r,f,b,k0,k1,k2,k3,h=models[key]
    w=W/2;l=L/2;F=f*l;B=-b*l
    large=key in ('高顶','越野','旅行')
    start=k0*l;end=k3*l;roofback=k1*l;roofend=k2*l
    alloy='铅灰' if trim==1 else '镜银'
    belt='车玻边' if trim==2 else alloy
    low=.187 if large else .154
    w0=w*.905;w1=w*(.847 if large else .781)
    # Cut out each wheel in the body profile, then loft a curved hood and trunk.
    wr=r+.046
    def zcut(y):
        dist=min(abs(y-F),abs(y-B))
        return (r+sqrt(max(0,wr**2-dist**2))) if dist<=wr+.00012 else low
    def dims(y):
        t=y/l
        top=h-.112*max(0,(t-k3)/(1-k3))**1.74-.051*max(0,(k0-t)/(k0+1))**1.261
        wid=w*(1-.096*max(0,(abs(t)-.84)/.16)**2-.022*max(0,(abs(t)-.978)/.022))
        return wid,top
    def section(y):
        z=zcut(y);x,t=dims(y)
        points=[(.808*x,z+.018),(.959*x,z),(.989*x,z+.034),
                (x,mix(z,t,.42)),(.996*x,t-.115),(.98*x,t-.043),(.923*x,t-.007),(.821*x,t+.013)]
        a=max(0,(abs(y/l)-.832)/.168)**2
        return [(s*xx,y+copysign(a,y)*(.053-.118*(1-(zz-low)/(h-low))**3-.072*(xx/w)**2-.077*max(0,(zz-h+.248)/.227)**2),zz)
                for s,part in [(-1,points),(1,reversed(points))] for xx,zz in part]
    Y=[q*l for q in [-1,-.989,-.966,-.931,-.871,-.78,-.561,-.426,-.271,0,.37,.59,.794,.864,.929,.968,.989,1]]
    for t in [B,F]:
        Y+=[t+wr*cos(pi*i/16) for i in range(17)]+[t+q*(wr+.031) for q in (-1,1)]
    deck=[section(y) for y in sorted(set(Y))]
    loft(deck,m,caps=False)
    for s in [-1,1]:
        q=deck[0 if s<0 else -1]
        # A nose with rolled top and bottom, curved in plan as well.
        rows=[]
        for j in range(8):
            x,y,z=q[j];X,Y,Z=q[-1-j]
            rows.append([(mix(x,X,i/12),y+s*.074*(1-(i/6-1)**2),z)for i in range(13)])
        v=sum(rows,[])
        fs=[(13*j+i,13*j+i+1,13*j+i+14,13*j+i+13)for i in range(12) for j in range(7)]
        mesh(v,fs if s<0 else [tuple(reversed(f)) for f in fs],m,True)
        for j in [0,7]:
            face(rows[j] if (s>0)==(j==7) else list(reversed(rows[j])),m)
        # Lower valance and bumper beads.
        for j in [0,1]:
            z=((.087 if j==0 else .261)+low) if s>0 else low+.174*j+.088
            trimline([(w*t,s*(l+.128-.166*abs(t)**2+(.024 if j else -.022)),z+.015*t*t) for t in [i*.096 for i in range(-9,10)]],.029 if j else .041,m if j else '车玻边',7)
    box(0,.5*(B+F),low+.054,W*.977,F-B-2*wr,.113,'车玻边' if large else m)
    for s in [-1,1]:
        for y in (B,F):
            l1=[(s*.994*dims(y+wr*cos(t))[0],y+wr*cos(t),r+wr*sin(t)) for t in [pi*i/18 for i in range(19)]]
            for i in [0,-1]:
                X,Y,Z=l1[i];l1.insert(0,(X,Y+.031,low+.017)) if i==0 else l1.append((X,Y-.031,low+.013))
            path(l1,.019 if large else .012,'车玻边' if large else m,6)
            wheel(s*(w-.102),y,r,.199,s,(5,7,6)[trim])
        # Door cuts, two pulls and a bright rocker moulding.
        y0=max(B-.06,start+.111);y1=min(end-.032,F-wr-.093);mid=.496*(y1+y0)
        for j,y in enumerate([y0,mid,y1]):
            z0=zcut(y)+.063
            ylow=max(y,B+wr+.112)
            if j==0:
                trimline([(s*.994*w,y,h-.021),(s*1.001*w,y+.021,max(z0+.039,h-.206)),
                      (s*1.002*w,ylow,.402),(s*.989*w,ylow,low+.104)],.006,'车门缝',4)
            else:trimline([(s*.993*w,y,h-.027),(s*1.003*w,y-.015,h-.21),(s*.996*w,y-.011,low+.149)],.0057,'车门缝',4)
            if j<2:
                blob(s*.995*w,y+.194,h-.114,.026,.112,.025,alloy if trim!=2 else m,10,5)
        box(s*w*.989,(B+F)/2,low+.121,.019,F-B-2*wr-.03,.026,belt)
    # A distinct windscreen, two trapezoidal side lights and a bowed roof.
    def rails(t):
        e=sin(.5*pi*t)
        return mix(start,roofback,t),mix(end,roofend,t),mix(w0,w1,t**1.35),mix(h,H-.072,t)
    def windowpoint(t,q,s):
        lo,hi,x,z=rails(t)
        return (s*x,mix(lo,hi,q),z)
    for s in [-1,1]:
        knots=[0,.071,.753,.886,1]
        if key in ('高顶','越野','旅行','两厢','小型'):
            edges=[(0,.079),(.181,.224),(.51,.561),(.943,.959),(1,1)]
        else:edges=[(0,.146),(.431,.503),(.932,.953),(1,1)]
        for j,(a,b1) in enumerate(zip(knots,knots[1:])):
            for i,((q,Q),(q1,Q1)) in enumerate(zip(edges,edges[1:])):
                A=lambda t,u,v:windowpoint(t,mix(u,v,t),s)
                pts=[A(a,q,Q),A(a,q1,Q1),A(b1,q1,Q1),A(b1,q,Q)]
                if s<0:pts.reverse()
                face(pts,m if i in [0,len(edges)-2] else ('车玻边' if j==0 else '车玻'))
        for q,Q in edges[1:-1]:
            bar(windowpoint(.015,mix(q,Q,.015),s),windowpoint(.994,mix(q,Q,.994),s),.085,.044,'车玻边')
        for t in [.012,1]:
            trimline([windowpoint(t,i/4,s) for i in range(5)],.017,belt if t<1 else m)
        for q in (0,1):
            trimline([windowpoint(t,q,s) for t in knots],.047,m)
            for t in knots[1:]:blob(*windowpoint(t,q,s),.047,.047,.047,m,8,4)
        bar(windowpoint(.948,0,s),windowpoint(.948,1,s),.077,.065,m)
        # Mirror arms, caps and silvered faces.
        a=windowpoint(.128,.879,s);P=(s*(w+.112),a[1]+.073,a[2]+.04)
        rod(a,P,.027,'车玻边')
        blob(*P,.121,.078,.061,m,12,7)
        blob(P[0],P[1]-.053,P[2],.103,.036,.054,'车玻',10,6)
        box(P[0],P[1]+.069,P[2],.112,.014,.016,'灯眉')
    for d in (0,1):
        def wind(t,j):
            lo,hi,x,z=rails(t);s=j/4-1
            return x*s,(hi if d else lo)+(1-s*s)*.042*(1 if d else -1),z+.024*(1-s*s)
        for t,T in [(0,.048),(.048,.946),(.946,1)]:
            vv=[wind(u,i) for u in [t,T] for i in range(9)]
            ff=[(i,i+9,i+10,i+1)for i in range(8)]
            mesh(vv,ff if d else [tuple(reversed(f)) for f in ff],'前风挡' if t==.048 and d else ('车玻' if t==.048 else '车玻边'),True)
        for s in (-1,1):
            if d or large:
                A=lambda t,v:(t*w0,(end if d else start)+v,h+.045+(1-t*t)*.02)
                rod(A(s*.424,0),A(s*.424-.534,-.044),.011,'车玻边',5)
    roof=[]
    for j in range(10):
        t=j/9
        def crown(i):
            s=i/5-1
            return s*w1,mix(roofback,roofend,t)+(2*t-1)*(1-s*s)*.049,H-.072+.068*(1-s*s)**.618+.016*sin(pi*t)
        roof.append([crown(i) for i in range(11)])
    mesh(sum(roof,[]),[(j*11+i,j*11+i+1,j*11+i+12,j*11+i+11) for j in range(9) for i in range(10)],m,True)
    if large and key!='高顶':
        for s in [-1,1]:
            x=w1*.867*s
            trimline([(x,roofback+.082,H-.031),(x,roofback+.229,H+.035),(x,roofend-.213,H+.032),(x,roofend-.084,H-.027)],.027,belt)
    if not large and trim==1:
        rows=[]
        for j in range(9):
            t=.203+.67*j/8
            rows.extend([(s*w1,mix(roofback,roofend,t),H-.064+.068*(1-s*s)**.618+.016*sin(pi*t))for s in [i/6 for i in range(-4,5)]])
        mesh(rows,[(9*j+i,9*j+i+1,9*j+i+10,9*j+i+9)for j in range(8)for i in range(8)],'车玻',True)
    if large or key in ['小型','两厢']:
        box(0,roofback-.083,H-.046,w1*1.953,.205,.073,m)
        box(0,roofback-.194,H-.059,.362,.019,.024,'尾灯')
    for s in [-1,1]:
        # Rear lenses, reflectors, exhaust cap.
        for front in [-1,1]:
            Y=front*l;Z=h-(.227 if front>0 else .146)
            A=lambda q,t,v:(s*w*q,Y+front*(.121-.151*q*q+t),Z+v)
            lamp='尾灯' if front<0 else '灯眉'
            trimline([A(.39,.012,.011),A(.689,.015,.034),A(.838,.012,.073),A(.925,-.076,.094),A(.962,-.172,.112)],.052,lamp,9)
            trimline([A(.382,.059,.034),A(.708,.066,.041),A(.858,.039,.092),A(.956,-.094,.108)],.013,'红光灯' if front<0 else '示宽',6)
            if front>0:
                for i in range(3):rod(A(.457+i*.091,.027,0),A(.457+i*.091,.063,0),.031,'镜银',10)
                box(s*w*.705,Y+.064,low+.184,.163,.062,.081,'车玻边')
                box(s*w*.705,Y+.101,low+.19,.116,.019,.032,'灯眉')
            else:box(s*w*.732,Y-.043,low+.123,.161,.044,.028,'尾灯')
            box(s*w*.885,Y-.092*front,Z+.069,.047,.108,.036,'转向')
        if not ev:
            rod((s*.521,-l+.023,low+.061),(s*.521,-l-.06,low+.061),.044,'轮圈',10)
            rod((s*.521,-l-.051,low+.061),(s*.521,-l-.063,low+.061),.036,'死黑',10)
    for k in range(5):
        t=(k-2)*.034
        trimline([(w*q,l+.142-.13*q*q,low+.178+t) for q in [i*(.57-t)/8 for i in range(-8,9)]],.021,'车玻边' if k<4 else '铅灰',6)
    if not ev:

        for i in range(4):
            for j in [0,1]:
                trimline([(w*q,l+.144-.135*q*q+.032*j,h-.178-.045*i+.032*q*q)for q in [k*(.407-i*.017)/6 for k in range(-6,7)]],.009 if j else .03,('轮圈' if trim else '深铝') if j else '胎壁',6)
    else:
        box(0,l+.123,h-.224,w*.842,.036,.033,'灯眉')
    box(0,-l-.127,h-.198,W*.403,.039,.038,belt)
    for s,z in [(1,low+.254),(-1,h-.341)]:
        box(0,(l+.166)*s,z,.476,.073,.162,'黑钢')
        box(0,(l+.206)*s,z,.446,.019,.142,'绿牌' if ev else '京蓝')
        for i in [-1,1]:box(i*.21,(l+.217)*s,z,.007,.007,.111,'灰白')
    return flush('车 · '+key+' · '+m,True)

def coach(ev=False):
    """R388_005,006,007,010. Luggage bays, window bays, external ornaments.
    The two planes of lettering follow the direction of travel.
    """
    L=7.61 if ev else 11.648
    l=L*.5;w=1.104 if ev else 1.246;H=2.914 if ev else 3.46
    r=.384 if ev else .493
    h=1.448 if ev else 2.285
    low=.365 if ev else .296
    m='香槟车漆' if ev else '珠光白'
    B=-l*(.54 if ev else .432);F=l*(.562 if ev else .621)
    def skin(y):
        # Make a continuous rounded body extending to the roof edge.
        t=y/l;c=max(0,(abs(t)-.949)/.051)**2
        d=min(abs(y-B),abs(y-F));cut=r+.076
        z=r+sqrt(max(0,cut**2-d**2)) if d<=cut+.001 else low
        W=w-.193*c
        points=[(W-.156,z+.017),(W-.061,z),(W-.018,z+.043),(W-.002,z+.196),
            (W,h-.11),(W-.033,H-.171),(W-.061,H-.083),(W-.153,H-.016),(W-.361,H)]
        return [(s*xx,y-max(0,t-.925)**2*171*max(0,(zz-H+.712))**2-.023*c,zz)
                    for s,part in [(-1,points),(1,reversed(points))]for xx,zz in part]
    knots=[-l,-l+.063,-l+.131,-l+.213,-l+.391,-l+1,-l*.52,0,l*.5,l-.655,l-.421,l-.24,l-.115,l-.039,l]
    for y in [B,F]:
        knots.extend([y+(r+.076)*cos(i*pi/20)for i in range(21)]+[y+(r+.079)*t for t in (-1,1)])
    loft([skin(y)for y in sorted(set(knots))],m)
    # Shallow A/C pod, roof vents and emergency hatches.
    airY=.396 if ev else -.311
    box(0,airY,H+.053,1.831,3.017,.149,'铝边')
    box(0,airY,H+.135,1.695,2.933,.144,'灰白')
    for k in (-1,0,1):
        y=airY+k*.913
        pole(0,y,H+.192,.042,.393,'玄',26)
        for j in range(6):
            toroid(0,y,H+.232,.051+j*.061,.008,'铁艺',n=25,k=4)
        pole(0,y,H+.219,.023,.084,'银灰')
    for z in [H-.004,H+.036]:
        for s in [-1,1]:box(0,s*l*.654,z,1.303,.674,.052,'灰白' if z>H else '铅灰')
    for s in [-1,1]:
        for j in range(14):box(s*.916,airY-.991+j*.141,H+.058,.018,.059,.086,'铅灰')
        for y in (B,F):
            wheel((w-.139)*s,y,r,.257,s,n=10,cap=True,coach=True)
            loop(s*(w-.009),y,r,r+.062,.044,m,28,'x',0,pi)
            if y==B:box(s*(w-.159),B-r-.092,.326,.298,.042,.373,'轮胎')
        # Window lights are grouped with folds, mullions and seats behind them.
        ends=[-.966,-.653,-.345,-.158,.039,.273,.543,.826,.974] if not ev else [-.95,-.627,-.311,-.123,.17,.427,.712,.955]
        zl=H-.259
        for i,(u0,u1) in enumerate(zip(ends,ends[1:])):
            Y=(u0+u1)*l/2;d=(u1-u0)*l
            last=i==len(ends)-2
            bottom=h-(.67 if last and not ev else .09 if last else 0)
            box(s*(w-.013),Y,(bottom+zl)/2,.074,d,zl-bottom,'车玻边')
            box(s*(w+.025),Y,(bottom+zl)/2,.017,d-.072,zl-bottom-.126,'风挡天青' if not ev else '车玻')
            if last or (s==1 and i==(3 if not ev else 2)):continue
            if not ev:
                for offy in [-1,1]:
                    v=Y+offy*(d*.5-.184)
                    for j in range(6):
                        box(s*(w+.034),v+.034*(j-3),.5*(h+zl),.007,.032,zl-h-.167,'车帘' if j%2 else '客车蓝')
                box(s*(w+.042),Y,zl-.138,.009,d-.114,.112,'风挡天青')
            for k in range(max(1,round(d/.834))):
                n=max(1,round(d/.834));t=Y+d*((k+.5)/n-.5)
                # A low-relief depiction behind tinted glass, all within the mullions.
                mat0='座革' if not ev else '铅灰'
                trimline([(s*(w+.036),t,h+.131),(s*(w+.036),t-.026,h+.269),(s*(w+.036),t-.061,h+.401)],.007,mat0)
                box(s*(w+.037),t,h+.237,.003,.097,.307,mat0)
                box(s*(w+.039),t+.069,h+.364,.003,.103,.116,mat0)
                box(s*(w+.042),t,h+.433,.003,.137,.081,mat0)
            box(s*(w+.056),Y,(h+zl)/2,.002,d-.049,zl-h-.066,'旅行车玻璃')
            box(s*(w+.046),Y,zl-.083,.008,d-.07,.019,'深铝')
        # Distinct doors on the boarding side.
        if s==1:
            for y,d in [(-l*.23,.85),(l-(.612 if not ev else .577),.899)]:
                box(w+.034,y,(zl+.29)*.5,.037,d,zl-.29,'车玻边')
                box(w+.054,y,(zl-.102+h)*.5,.028,d-.118,zl-.102-h,'车玻')
                box(w+.064,y,(h+.29)*.5,.016,d-.062,h-.342,m if y<0 else '车玻')
                if y>0:
                    bar((w+.079,y+d*.49,.956),(w+.079,y-d*.49,1.582),.225,.121,m)
                box(w+.078,y,.67,.017,.372,.144,'车玻边')
                box(w+.092,y+.202,h-.463,.017,.082,.072,'铝边')
        z1=1.438 if not ev else 1.006
        for u1,u2 in [(-l+.33,B-r-.081),(B+r+.082,F-r-.084),(F+r+.089,l-.266)]:
            for z in (low+.094,z1):
                box(w*s,(u1+u2)*.5,z,.021,u2-u1,.014,'铅灰')
            n=round((u2-u1)/1.192)
            for j in range(n):
                Y=mix(u1,u2,j/n)
                if s>0 and (Y>F or -l*.23-.477<Y<-l*.23+.472):continue
                box(s*w,Y,(low+z1)/2,.023,.016,z1-low,'铅灰')
                if Y<B:continue
                dY=Y+(u2-u1)/(2*n)
                for z in ((z1-.18,.596) if not ev else (.741,)):
                    box(s*(w+.011),dY,z,.033,.126,.063,'车玻边')
                    box(s*(w+.031),dY,z+.014,.012,.098,.018,'镜银')
        for j in range(21):
            for z in [.602,1.041]:
                if ev and z>1:continue
                box(s*(w+.019),-l+.294+.049*j,z,.016,.027,.319,'深铝')
        for y in [-l+.241,B+.746,F-.869,F+.737]:
            box(w*s,y,.661,.064,.081,.045,'转向')
        if not ev:
            text('学大质地国中' if s==1 else '中国地质大学',s*(w+.003),.813 if s>0 else -.084,1.871,3.117,.472,'客车蓝',pi/2*s,.003,'书',spacing=1.096,bevel=.00073)
            x=s*(w+.008);y=2.819 if s>0 else 1.949
            for rr in (.291,.245,.151):loop(x,y,1.867,rr,.013,'客车蓝',28,'x')
            for j in range(8):
                a=pi*j/4
                bar((x,y,1.867),(x,y+.189*cos(a),1.867+.189*sin(a)),.013,.033,'客车蓝')
            text('核载50人',s*(w+.001),3.711,1.557,.493,.089,'深铝',pi/2*s,.002,bevel=.00017)
    # Two-part panoramic windscreen, curved on a shallow arc.
    g=1.14 if not ev else 1.27
    for sign in (-1,1):
        def A(k,t):
            z=mix(g,H-.103,t)
            y=sign*(l+.074+.157*(1-k*k))
            if sign>0:y-=.099*t+.197*(max(0,t-.72)/.28)**2
            return ((w-.113)*k,y,z)
        for j,(t,T,col) in enumerate([(.0,.069,'车玻边'),(.069,.206,'车玻'),(.206,.88,'前风挡'),(.88,.962,'车玻'),(.962,1,'车玻边')]):
            pts=[A(i/8,v)for v in [t,T]for i in range(-8,9)]
            fs=[(i,17+i,18+i,i+1)for i in range(16)]
            mesh(pts,fs if sign>0 else [tuple(reversed(f))for f in fs],col,True)
        for k in [-1,1]:
            trimline([A(k,t/12) for t in range(13)],.082,'车玻边' if not ev else m,9)
            if sign>0:
                q=A(k*.542,.062)
                T=A(k*.542-.482,.114)
                trimline([(x,y+.016,z)for x,y,z in [q,T]],.018,'黑漆')
            # Cluster of lights on a trapezoidal carrier.
            box(k*w*.742,(l+.104)*sign,.846,.469 if sign>0 else .242,.077,.221 if sign>0 else .652,'深铝' if sign>0 else '尾灯')
            for i in range(3):
                x,y,z=(k*(w*.742+.128*(i-1)),l+.119,.86+.041*(i-1))if sign>0 else (k*w*.748,-l-.134,.873+.219*(i-1))
                rod((x,y,z),(x,y+.053*sign,z),.069,'灯眉' if sign>0 else '红光灯',14)
            if sign>0:
                pts=[(k*(w-.121),l-.384,H-.468),(k*(w+.337),l-.046,H-.413),
                     (k*(w+.362),l+.474,H-.466),(k*(w+.36),l+.511,H-.873)]
                trimline(pts,.047,'黑钢')
                blob(*pts[-1],.123,.136,.286,'车玻边',12,7)
                blob(pts[-1][0],pts[-1][1]-.069,pts[-1][2],.103,.084,.245,'镜银')
        box(0,(l+.013)*sign,(low+g)*.5,2*w-.284,.264,g-low+.034,m)
        if sign>0:
            for k in [-1,1]:
                box(k*w*.742,l+.149,.846,.416,.061,.178,'车玻边')
                for i in range(3):
                    x=k*(w*.742+.128*(i-1));z=.86+.041*(i-1)
                    rod((x,l+.168,z),(x,l+.218,z),.057,'灯眉',16)
                    rod((x,l+.199,z),(x,l+.221,z),.032,'示宽',12)
                box(k*w*.781,l+.156,.532,.313,.046,.077,'铅灰')
                box(k*w*.795,l+.184,.548,.179,.022,.036,'灯眉')
                trimline([(.111*k,l+.207,.667),(.562*k,l+.201,.751),(.766*k,l+.174,.928),(1.11*k,l+.16,1.019)],.021,'镜银')
            rod((0,l+.161,.791),(0,l+.231,.791),.085,'轮圈',16)
            rod((0,l+.213,.791),(0,l+.235,.791),.056,'玄',14)
            box(0,l+.158,.866,1.322,.027,.305 if ev else .152,'深铝')
            trimline([(.114*k,l+.219-.001*k*k,g-.063+.0011*k*k)for k in range(-9,10)],.053,'车玻边')
        for i in range(5 if ev or sign<0 else 2):
            z=(.724 if sign>0 else .813)+i*.083
            box(0,sign*(l+.162),z,1.312,.069,.045,'轮圈' if sign>0 else '铅灰')
        box(0,(l+.168)*sign,low+.152,.55,.056,.188,'玄')
        box(0,(l+.201)*sign,low+.152,.512,.025,.169,'绿牌' if ev else '黄砂')
    flush(('新能源 28 座' if ev else '公路 50 座')+' · 车身及内饰')
