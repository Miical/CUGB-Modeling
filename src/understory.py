"""Low planting, seasonal grasses, flowers and limestone outcrops."""
import core as C
from core import *
import botany as b
from botany import polar,xyz

cache={}
def prep():
    b.palette()
    if '草茎' in mats:return
    for k,c in {'草茎':'819341','麦冬':'3e5520','兰草':'728342','叶':'586e27','草穗':'b29a64',
            '花心':'fda92c','瓣白':'fff4d7','瓣黄':'f9bc36','瓣金':'e59729','瓣粉':'dc7990','瓣红':'e43c31',
            '枝暗':'29381b','黄杨':'424c28','青杨':'698030','黄杨尖':'819832','木槿':'f4ccdb','球影':'374129',
            '红叶暗':'592c30','黄杨阴':'33441f','黄杨金':'90a64a'}.items():
        b.mat(k,c,.73,0,spec=.19)
def model(key,fn,*args):
    if key not in cache:
        check(not verts)
        state=R.getstate();seed('地被'+str(key))
        prep();cache[key]=fn(*args)
        R.setstate(state)
    return cache[key]

def bush(roundshape,n,dye):
    vec=[]
    if dye=='red':sw=['李暗','红叶暗','黄栌','枫叶','蜜橙']
    elif dye=='gold':sw=['黄杨阴','黄杨','黄杨尖','黄杨金','叶尖']
    elif dye=='pine':sw=['松荫','松绿','松针','松梢','杉叶']
    else:sw=['黄杨阴','黄杨','青杨','黄杨尖','黄杨金']
    # A pruned privet clump 1 m across, with a hollow skirt and wood stalks.
    if roundshape:
        for i in range(10):
            a=i*2.407
            rod((0,0,0),(*circ(0,0,.25,a),u(.37,.73)),.024,'枝暗',5,.007)
        for i in range(15):
            z=u(.32,.71);r=u(.138,.28)
            x,y=circ(0,0,r*u(.11,.58),u(0,tau))
            blob(x,y,z,r,r,r,'黄杨阴' if dye!='red' else '红叶暗',7,5,.213)
    else:
        box(0,0,.397,.931,.49,.738,'黄杨阴' if dye!='red' else '红叶暗')
    for i in range(484 if roundshape else 353):
        if roundshape:
            z=u(-.71,1);a=u(0,tau)
            pt=polar(a,sqrt(1-z*z)*u(.35,.455),.51+z*u(.383,.447))
            base=pt*.632+xyz(0,0,.128)
        else:
            x=u(-.485,.485)
            if R.random()<.326:
                pt=xyz(x,u(-.269,.269),u(.783,.858))
            else:
                pt=xyz(x,choice([-1,1])*u(.243,.287),u(.134,.857))
            base=xyz(x,pt.y*.74,pt.z*.799)
        end=pt+polar(u(0,tau),u(.019,.058),u(.03,.08))
        z=end.z;vec.append((*base,*end, .69+z*1.84+u(-.67,.72)))
        if i%6==0:rod(base,end,.006,'枝',4,.002,False,False)
    return b.bundle(('圆柏' if roundshape else '绿篱')+' · '+dye+str(n),b.leaves(vec,'海棠',.091,.046,0,sw))
def hedge(x,y,X,Y,h=.82,d=.66,z=.08,color='green'):
    a=atan2(Y-y,X-x);L=hypot(X-x,Y-y)
    n=max(1,round(L/1.12))
    for i in range(n):
        t=(i+.5)/n
        key=('绿篱',i%3,color)
        obj=put(model(key,bush,False,i%3,color),(mix(x,X,t),mix(y,Y,t),z),a+choice([0,pi]),(1.034*L/n,d*1.555,h*u(.974,1.038)))
def shrub(x,y,r=.62,h=None,z=.109,color='green'):
    h=h or r*u(1.38,2.16)
    key=('圆柏',R.randrange(3),color)
    return put(model(key,bush,True,key[1],color),(x,y,z),u(0,tau),(2*r,r*u(1.713,2.163),h))
def grassmodel(index,style):
    tall=style in ('蒲','茅')
    lawn=style=='草';short=style=='甸'
    n=607 if lawn or short else (18 if not tall else 7)
    for j in range(n):
        x,y=u(-.5,.5),u(-.5,.5)
        lean=R.random()
        baseh=u(.026,.081) if lawn else u(.07,.17) if short else u(.47,.79) if tall else u(.188,.398)
        for t in range(2 if lawn or short else 32):
            col=choice(['草茎','麦冬','兰草','叶','青杨'] if not lawn else ['叶','草茎','青杨','黄杨金','麦冬'])
            a=t*2.41+u(0,6.28)
            angle=u(.1,.914)
            L=baseh*u(.66,1.45)
            height=L*(1-.68*angle)
            e=L*angle
            p=xyz(x,y,0)+polar(a,u(.01,.067),0)
            width=u(.0022,.0061) if lawn or short else u(.009,.019)
            w=polar(a+pi/2,width,0)
            bend=polar(a,e*.321,height*.761)
            end=polar(a,e,height)+xyz(.077*L,0,.062*L)
            if lawn or short:
                face([p-w,p+w,p+end],col)
            else:
                z2=polar(a+.15,e*.64,height*.968)
                mesh([p-w,p+w,p+bend+w*.81,p+bend-w*.81,p+z2+w*.5,p+z2-w*.5,p+end],
                     [(0,1,2,3),(3,2,4,5),(5,4,6)],col,True)
            if tall and t%6==0:
                q=p+polar(a,e*.36,L*1.09)
                rod(p,q,.0032,'草茎',4)
                rod(q,q+polar(a,e*.21,.22),.016 if style=='蒲' else .007,'草穗',5,.0032)
    return flush(style+' · 草丛 %02d'%index,True)
def grass(x,y,w=1,d=1,h=1,z=.121,style='甸'):
    k=R.randrange(4)
    return put(model(('地被',style,k),grassmodel,k,style),(x,y,z),choice([0,pi]),(w,d,h))
def meadow(x,y,w,d,h=1,z=.121,style='草',density=1):
    step=1.73 if style=='草' else 1.26
    nx=ceil(w/step);ny=ceil(d/step)
    for i in range(nx):
        for j in range(ny):
            if R.random()>density:continue
            grass(x+w*((i+.5)/nx-.5),y+d*((j+.5)/ny-.5),w/nx,d/ny,u(.63,1.24)*h,z,style)
def flowers(index,style):
    petals={'白':'瓣白','红':'瓣红','黄':'瓣黄','粉':'瓣粉','金':'瓣金','槿':'木槿','紫':'紫菀'}
    for j in range(54):
        x,y,z=u(-.487,.487),u(-.487,.487),u(.167,.384)
        a=u(0,tau);p=xyz(x,y,0);f=p+polar(a,.053,z)
        rod(p,f,.004,'草茎',4,.0027,False,False)
        for k in range(6):
            d=p.lerp(f,.14+k*.128)
            g=a+k*2.48
            end=polar(g,u(.068,.143),u(.014,.068));side=polar(g+pi/2,.021,0)
            mesh([d,d+end*.51+side,d+end,d+end*.51-side],[(0,1,2,3)],choice(['花枝','麦冬','早秋']))
        c=petals[style] if style in petals else choice(['瓣白','瓣粉','瓣红'])
        R0=u(.029,.051)
        h=u(.024,.078);tilt=u(-.97,.97)
        normal=xyz(cos(a)*sin(tilt),sin(a)*sin(tilt),cos(tilt))
        e=polar(a+pi/2,1,0);t=normal.cross(e)
        def petal(b,R,H):return f+(cos(b)*e+sin(b)*t)*R+normal*H
        for k in range(8):
            b1=k*tau/8
            mesh([f,petal(b1-.418,.76*R0,h*.284),petal(b1,R0,h*.418),
                    petal(b1+.415,.788*R0,h*.25)],[(0,1,2,3)],c)
        rod(f,f+normal*.012,.011,'花心' if style!='黄' else '暗黄',7,.013)
    return flush('花坛 · '+style+str(index),True)
def border(x,y,X,Y,w=.7,z=.143,style='白',h=1):
    a=atan2(Y-y,X-x);L=hypot(X-x,Y-y)
    n=max(1,round(L))
    for i in range(n):
        k=R.randrange(2);t=(i+.5)/n
        put(model(('花坛',style,k),flowers,k,style),(mix(x,X,t),mix(y,Y,t),z),a+choice([0,pi]),(L/n,w,h*u(.88,1.15)))
def boulder(x,y,z,w,d,h,m='河石',a=0,n=13):
    v=[];f=[];levels=[(0,.79),(.23,1),(.58,.976),(.838,.799),(1,.417)]
    phase=u(0,6.28);skew=u(-.23,.23)
    sides=[u(.72,1.14) for _ in range(n)]
    for j,(t,r) in enumerate(levels):
        for i in range(n):
            k=(i+u(-.17,.17))*tau/n+phase
            xx=w*.5*(cos(k)*r*sides[i]+t*skew)
            yy=d*.5*(sin(k)*r*sides[i]+t*skew*.29)
            v.append((*off(x,y,a,xx,yy),z+h*(t+(u(-.1,.1) if j else -.071))))
        if j:
            for i1,i2,i3,i4 in bridge(n,True,n*(j-1)):f.extend([(i1,i2,i3),(i1,i3,i4)])
    f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
    mesh(v,f,m)
