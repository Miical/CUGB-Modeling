"""Facade dressing and reusable street hardware. The viewer stands at local -Y."""
import core as C
from core import *
units={}

def air_unit(kind='small'):
    # Wall ACs. Modeled blades sit behind the wire grilles.
    if kind in units:return units[kind]
    mat='灰白' if kind=='deck' else choice(['灰白','灰白','银灰','灰白','浅米'])
    box(0,0,0,.862,.343,.578,mat)
    box(.25,-.176,0,.014,.008,.555,'银灰')
    box(.352,-.185,.196,.119,.011,.044,'地大蓝')
    box(.352,-.191,.196,.077,.007,.016,'白字')
    box(.352,-.18,-.136,.086,.009,.134,'白铝')
    rod((-.112,-.171,0),(-.112,-.18,0),.246,'玄',24)
    for i in range(7):
        a=i*tau/7
        x,z=circ(-.112,0,.111,a)
        x1,z1=circ(-.112,0,.19,a+.49)
        bar((x,-.183,z),(x1,-.183,z1),.011,.061,'烟')
    rod((-.112,-.182,0),(-.112,-.205,0),.047,'铝窗',12)
    for i in range(1,8):loop(-.112,-.194,0,.032*i,.0057,'铝窗',22,'y')
    for a in [0,pi*.5,pi*.25,-pi*.25]:
        x,z=.24*cos(a),.24*sin(a)
        rod((-.112-x,-.198,-z),(-.112+x,-.198,z),.008,'铝窗',5)
    for k in [-1,1]:
        x=k*.278
        box(x,0,-.318,.063,.43,.046,'烟')
        if kind=='deck':continue
        box(x,.211,-.39,.063,.046,.38,'烟')
        # The wall plane may be behind a shallow band or a ceramic reveal.
        for z in (-.347,-.514):box(x,.299,z,.057,.246,.043,'烟')
        rod((x,-.123,-.336),(x,.192,-.555),.017,'烟',5)
    if kind=='pipe':
        path([(.43,.005,-.057),(.516,.005,-.01),(.557,.012,.13),(.55,.065,.66),(.51,.232,.75)],.023,'石灰',6)
    units[kind]=finish('分体空调 · '+kind,True)
    return units[kind]

def factory():
    for key in ('small','pipe','deck'):air_unit(key)
    # Roof equipment
    for n in [1,2]:
        box(0,0,.8,1.6*n,1.46,1.52,'灰白')
        for k in [-1,1]:
            box(0,.74*k,.79,1.50*n,.028,1.16,'烟')
            for j in range(14):
                box(0,.763*k,.26+j*.08,1.52*n,.038,.036,'银灰')
            for j in range(n):
                x=(j-(n-1)/2)*1.57
                box(x,.766*k,.8,.052,.05,1.21,'白铝')
            box(.8*n*k,0,.82,.037,1.23,1.32,'中灰')
        for j in range(n):
            x=(j-(n-1)/2)*1.57
            pole(x,0,1.56,.084,.651,'烟',28);pole(x,0,1.643,.016,.596,'玄',28)
            for i in range(7):
                a=i*tau/7
                box(x+.34*cos(a),.34*sin(a),1.667,.46,.13,.014,'铅灰',a+.27)
            for r in [.14,.29,.42,.52,.6]:arc(x,0,1.705,r,.018,'银灰',n=24)
            pole(x,0,1.662,.09,.111,'铝窗')
        for j in [-1,1]:
            box(0,j*.55,.055,1.7*n,.19,.11,'深铝')
            box(0,j*.55,-.073,1.7*n,.218,.154,'女儿墙')
        units['hvac'+str(n)]=finish('风冷机组 · '+str(n),True)
    for t in [0,1]:
        pole(0,0,-.076,.094,.411,'铅灰',20)
        pole(0,0,0,1.05,.39,'铅灰',20)
        for j in range(4):pole(0,0,.64+.12*j,.063,.412,'不锈钢',20)
        if t:
            pole(0,0,1.04,.18,.47,'银灰',22,.19)
        else:
            pole(0,0,1.05,.04,.34,'玄',18)
            pole(0,0,1.08,.13,.52,'铝窗',22,.13)
        units['vent'+str(t)]=finish('新风 · 风帽 %d'%t,True)

def grille(x,y,z,w,h,n,mat='铝窗',a=0):
    box(x,y,z,w,.04,h,'玄',a)
    for i in range(n):
        X,Y=off(x,y,a,0,-.045)
        box(X,Y,z-h/2+(i+.5)*h/n,w,.06,h*.48/n,mat,a)

def window(X,Y,Z,W,H,a=0,style='normal',frame='铝窗',glass=None,detail=1,glassratio=.5,embed=0):
    # Rectangular panelling, slightly recessed relative to the jambs.
    c=cos(a);q=sin(a)
    def B(i,j,k,w,d,h,m):
        box(X+c*i+q*j,Y+q*i-c*j,Z+k,w,d,h,m,a)
    if glass is None:
        glass=choice(['玻0','玻1','玻2','玻2','玻3','玻4','玻4','玻5','玻5','玻6','玻7','亮0'])
        if R.random()<.044:glass=choice(['亮0','亮1','亮3'])
    outer=style not in ('slit','plain','band')
    # Jamb depth helps keep vertical strips in shadow. Frame corners are closed.
    # Backset inside an opaque wall, leaving the face of the glass intact.
    B(0,.013-.5*embed,0,W+.066,.046+embed,H+.073,'玄')
    B(0,.045,0,W-.034,.028,H-.036,glass)
    if detail==0:
        B(0,.077,0,.05,.045,H,frame)
        B(0,.077,.225*H,W,.045,.05,frame)
        B(0,.067,-.5*H,W+.17,.21,.077,'灰白')
        return
    f=.066 if W>1.35 else .053
    for k in [-1,1]:
        B(k*(W-f)*.5,.098,0,f,.133,H,frame)
        B(0,.099,k*(H-f)*.5,W-f*2,.133,f,frame)
        if outer:
            B(k*(W+.046)*.5,.074,0,.068,.211,H+.217,'石灰' if style=='sand' else '灰白')
    if outer:
        B(0,.078,-H/2-.065,W+.24,.382,.112,'灰白')
        B(0,.084,H/2+.068,W+.195,.309,.096,'灰白')
    if style not in ('slit','plain'):
        n=max(2,round(W/.88))
        for j in range(1,n):
            B(W*(j/n-.5),.091,0,f*.84,.082,H-.075,frame)
        z=H*.209
        B(0,.112,z,W-.074,.078,.061,frame)
        if detail>1:
            B(0,.123,z-.052,W-.094,.019,.023,'铅灰')
            # Interior blinds, behind the opening frame.
            if glass.startswith('玻') and R.random()<glassratio:
                m=choice(['灰影','烟','灰蓝','银灰','铅灰'])
                for k in (-1,1):
                    d=R.uniform(.10,.32)*W
                    B(k*(W*.5-d/2-.056),.062,-.114*H,d,.011,H*.60,m)
                    for j in range(int(d/.083)):
                        B(k*(W*.5-.083*j-.071),.069,-.114*H,.018,.006,H*.597,'灰影')
            if style=='guard' or style=='redold' and Z<4:
                for j in range(max(4,int(W*7))):
                    B(-W*.5+.068+j*.142,.187,0,.017,.02,H,'铅灰')
                for j in (-.42,0,.42):B(0,.19,j*H,W,.022,.019,'铅灰')
    if style=='band':B(0,.076,-H/2-.042,W+.052,.21,.08,'石灰')

def door(X,Y,Z,W,H,a=0,n=4,frame='铝边',gold=False,full=True):
    def B(i,j,k,w,d,h,m):
        x,y=off(X,Y,a,i,-j)
        box(x,y,Z+k,w,d,h,m,a)
    B(0,.04,H/2,W+.21,.22,H+.08,'深铝')
    B(0,.16,H/2,W,.07,H,'玻2')
    for k in (-1,1):B(k*(W/2+.052),.18,H/2,.155,.18,H+.08,frame)
    B(0,.2,H-.03,W+.16,.18,.13,frame)
    B(0,.225,H*.78,W,.12,.095,frame)
    B(0,.217,.109,W,.14,.19,frame)
    for j in range(1,n):B((j/n-.5)*W,.219,H/2,.087,.135,H,frame)
    for j in range(n):
        x=(j+.5-n/2)*W/n
        B(x,.2,H*.51,W/n-.13,.011,.056,'金字' if gold else '银灰')
        if full or abs(j+.5-n/2)<1.5:
            h=x+W/n*(.375 if not j%2 else -.375)
            B(h,.337,1.2,.038,.046,.77,'鎏金' if gold else '亮钢')
            for z in [.9,1.5]:B(h,.2615,z,.039,.143,.04,'不锈钢')
def steps(x,y,z,width,N,dy=.35,dz=.15,a=0,stone='花岗灰',hand=True,marks=False):
    # Top of stair at the origin of the local frame, ascending away from camera.
    for j in range(N):
        X,Y=off(x,y,a,0,-(j+.5)*dy)
        base(X,Y,z-.04,width,dy+.001,(N-j)*dz+.04,stone,a)
        X,Y=off(x,y,a,0,-(j+.92)*dy)
        slab(X,Y,z+(N-j)*dz+.008,width,.039,.011,'铅灰',a)
        if marks:
            for s in (-1,1):
                X,Y=off(x,y,a,width*.291*s,-(j+.5)*dy)
                box(X,Y,z+(N-j)*dz+.009,.31,dy,.016,'玄',a)
    if hand:
        for d in [-1,1]:
            def at(j,h=0):return (*off(x,y,a,d*(width*.5-.21),-(j+.34)*dy),z+(N-j)*dz+h)
            for j in range(0,N,3):rod(at(j),at(j,1),.037,'不锈钢')
            rod(at(N-1),at(N-1,1),.037,'不锈钢')
            for h in (.51,.97):rod(at(-.43,h),at(N-.5,h),.044,'亮钢')
def rail(x,y,X,Y,z,h=.95,step=1.7,m='铁艺',pickets=0):
    n=max(1,ceil(hypot(X-x,Y-y)/step))
    for i in range(n+1):pole(mix(x,X,i/n),mix(y,Y,i/n),z,h,.036,m,7)
    for t in [.12,h-.13,h]:
        rod((x,y,z+t),(X,Y,z+t),.03,m,7)
    if pickets:
        N=n*pickets
        for i in range(N):pole(mix(x,X,i/N),mix(y,Y,i/N),z+.1,h-.17,.013,m,5)
def parapet(p,h,m='女儿墙',H=.53):
    for (x,y),(X,Y) in zip(p,p[1:]):
        if hypot(X-x,Y-y)<.13:continue
        strip(x,y,X,Y,h+H*.5,.26,H,m)
        strip(x,y,X,Y,h+H+.039,.38,.079,'檐口')
def roof(x,y,z,w,d,style=1,ridge=False):
    # Interior service parts, no cantilevers beyond the supporting outline.
    if min(w,d)<3.6:return
    if ridge:
        m=choice(['屋瓦','沥青瓦','防水'])
        rise=min(3.3,d*.183)
        for k in (-1,1):
            a=(x-w/2,y+k*d/2,z);b=(x+w/2,y+k*d/2,z)
            c=(x+w/2-1.25,y,z+rise);e=(x-w/2+1.25,y,z+rise)
            quad(a,b,c,e,m)
            face((a,e,(a[0],y,z)),m);face((b,c,(b[0],y,z)),m)
            rod(a,e,.107,'檐口');rod(b,c,.107,'檐口')
        for k in (-1,1):face([(x+k*w/2,y-d/2,z),(x+k*w/2,y+d/2,z),(x+k*(w/2-1.25),y,z+rise)],m)
        box(x,y,z+rise,w-2.36,.17,.12,'檐口')
        return
    slab(x,y,z,w,d,.12,'屋面' if not style else '天台砖')
    for j in range(1,ceil(w/8)):
        box(x-w*.5+8*j,y,z+.05,.146,d-.16,.115,'女儿墙')
    for j in range(1,ceil(d/9)):
        box(x,y-d*.5+9*j,z+.035,w-.15,.13,.088,'女儿墙')
    for j in range(1+int(w/14)):
        pos=x-w*.32+j*w*.64/max(1,int(w/14))
        put(units['vent'+str(j%2)],(pos,y+d*.32,z),scale=u(.62,1.1))
    if style==0:return
    if w>9 and d>6:
        x0=x-w*.22;y0=y-d*.11
        base(x0,y0,z,4.15,3.61,2.49,'灰粉刷')
        base(x0,y0,z+2.49,4.53,3.99,.22,'女儿墙')
        base(x0,y0,z+2.71,4.26,3.78,.07,'屋面')
        base(x0,y0-1.84,z,1.17,.12,2.17,'深铝')
        grille(x0+.9,y0-1.82,z+1.68,.51,.59,7)
    if w>12 and d>8:
        n=min(6,int(w/11)+style-1);x0=x+w*.19
        for i in range(n):
            p=x0+(i-(n-1)*.5)*2.14
            put(units['hvac1'],(p,y-.11*d,z+.1))
            strip(p,y-.11*d,p,y+.11*d+.055,z+.31,.18,.17,'银灰')
            strip(p,y+.11*d,p,y+.153*d,z+.36,.27,.24,'不锈钢')
        strip(x-w*.28,y+.153*d,p+.2,y+.153*d,z+.32,.46,.46,'铅灰')
        for i in range(int((p-x+w*.28)/1.86)+1):
            box(x-.28*w+i*1.86,y+.153*d,z+.26,.084,.52,.57,'银灰')
    if style>=2 and w>12:
        for t in (-1,1):
            a=x+t*.39*w;b=y+d*.37
            pole(a,b,z,3.25,.032,'铁艺',7)
            pole(a,b,z,.59,.15,'檐口',10)
def facade_line(x,y,X,Y,n,h,levels,detail=1,style='normal',start=0,stacks=True,wratio=.60,ac=.15):
    a=atan2(Y-y,X-x);pitch=hypot(X-x,Y-y)/n
    for j in range(levels):
        z=start+(j+.53)*h
        for i in range(n):
            xx,yy=off(x,y,a,(i+.5)*pitch,0)
            window(xx,yy,z,wratio*pitch,h*.554,a,style,detail=detail)
            if ac and R.random()<ac:
                pos=off(xx,yy,a,pitch*.237,-.26)
                put(units['pipe' if detail>1 else 'small'],(*pos,z-h*.396),a)
    if stacks:
        for i in range(2,n,6):
            p=off(x,y,a,i*pitch,-.157)
            pole(*p,start+.21,h*levels-.217,.058,'铝窗')
            for j in range(levels):pole(*p,start+h*j+.59,.064,.078,'烟')
