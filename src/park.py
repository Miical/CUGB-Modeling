"""Small public spaces, pavements, channels and landscape furniture."""
from core import *
from lighting import practical
from materials import mat,grid,new
from botany import tree
from understory import shrub,grass,meadow,border,hedge,boulder,prep
import core as C
import campus as ca

def init():
    prep()
    if '弹街石' in mats:return
    grid('弹街石','878587','706d6b','4e4a43',.119,.165,.009,.68,.5)
    grid('凝灰铺地','afa896','c1bdb4','675e54',.56,.78,.014,.56)
    mat('老木','8b5237',.54,grain=(1.2,.41,.017))
    mat('石粉','b2b1aa',.65,grain=(12,.45,.009))
    mat('斑石','b7aa85',.53,grain=(3.72,.72,.026))
    mat('深花岗岩','565653',.287,grain=(26,.65,.006))
    # R049_004–005. Dark edge in daylight, recessed in the granite coping.
    gold=mat('渠内灯','543c26',.34,.27,1.)
    warm=mat('园灯','5f5443',.32,.17,1.8)
    for bulb in (gold,warm):
        bulb.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=rgb('ffbb4a')
    mat('黑石压顶','302e2a',.266,.13,grain=(42,.438,.0014),spec=.486,coat=.127)
    water=mat('淼园 · 浅水','203b32',.064,.66,spec=.77,coat=.3)
    nt=water.node_tree
    geom=new(nt,'NewGeometry',-1011,200)
    n=new(nt,'TexNoise',-655,161);n.noise_dimensions='4D'
    nt.links.new(geom.outputs['Position'],n.inputs[0])
    for k,v in [('Scale',3.57),('Detail',3.1),('Roughness',.43),('Distortion',.36)]:n.inputs[k].default_value=v
    b=new(nt,'Bump',-269,126)
    b.inputs['Strength'].default_value=.19;b.inputs['Distance'].default_value=.0067
    nt.links.new(n.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],nt.nodes.get('Principled BSDF').inputs['Normal'])
    n.name='水纹'
def catmull(pts,sub=9):
    p=list(map(V,pts));r=[]
    for i in range(len(p)-1):
        A,B,C,D=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
        for j in range(sub):
            t=j/sub
            r.append(.5*((2*B)+(C-A)*t+(2*A-5*B+4*C-D)*t**2+(3*(B-C)-A+D)*t**3))
    return r+[p[-1]]
def normals(path):
    return [V((-d.y,d.x)) for j in range(len(path)) for d in [(path[min(j+1,len(path)-1)]-path[max(j-1,0)]).normalized()]]
def ribbon(path,L,R,z,m,d=0):
    sides=normals(path)
    v=[(*(p+q*k),z) for p,q in zip(path,sides) for k in (R,L)]
    f=[(i,i+2,i+3,i+1) for i in range(0,len(v)-2,2)]
    if d:
        n=len(v);v.extend([(x,y,Z-d) for x,y,Z in v])
        for i in range(0,n-2,2):
            f.append((i+2,i,n+i,n+i+2))
            f.append((i+1,i+3,n+i+3,n+i+1))
        f.extend([(0,1,n+1,n),(n-1,n-2,2*n-2,2*n-1)])
    mesh(v,f,m)
def trail(pts,w=1.66,z=.128,m='石径',edge='石板',h=.116,sub=9):
    p=catmull(pts,sub);ribbon(p,w/2,-w/2,z,m,h)
    if edge:
        for s in [-w/2,w/2]:ribbon(p,s+.047,s-.047,z+.009,edge,h)
    return p
def channel(points,w=1.63,level=.114):
    p=catmull(points)
    r=w/2
    ribbon(p,r,-r,level,'淼园 · 浅水',.071)
    for end,prev in [(p[0],p[1]),(p[-1],p[-2])]:
        v=end-prev;a=atan2(v.y,v.x)
        start=a-pi/2;stop=a+pi/2
        vv=[(*end,level)]+[(*circ(*end,r,start+j*pi/44),level) for j in range(45)]
        mesh(vv,[(0,k+1,k+2) for k in range(44)],'淼园 · 浅水')
        for j in range(44):
            t=start+j*pi/44;t1=t+pi/44
            extrude([circ(*end,h,th) for h,th in [(r,t),(r+.24,t),(r+.24,t1),(r,t1)]],.011,.205,'花岗灰')
            extrude([circ(*end,h,th) for h,th in [(r-.009,t),(r+.249,t),(r+.249,t1),(r-.009,t1)]],.216,.032,'黑石压顶')
            quad((*circ(*end,r-.004,t),level+.029),(*circ(*end,r-.004,t),level+.109),
                 (*circ(*end,r-.004,t1),level+.109),(*circ(*end,r-.004,t1),level+.029),'渠内灯')
        arc(*end,level+.013,r-.011,.034,'园灯',start,stop,44)
    ns=normals(p)
    for s in [-1,1]:
        lo=min(s*r,s*(r+.247))
        ribbon(p,lo+.247,lo,.216,'花岗灰',.211)
        ribbon(p,lo+.256,lo-.009,.248,'黑石压顶',.032)
        nib=[q+s*(r-.004)*n for q,n in zip(p,ns)]
        for a,b in zip(nib,nib[1:]):
            quad((*a,level+.026),(*b,level+.026),(*b,level+.107),(*a,level+.107),'渠内灯')
        ribbon(p,s*r+.023,s*r-.023,.246,'黑石压顶',.036)
        ribbon(p,s*(r-.014)+.013,s*(r-.014)-.013,level+.016,'园灯')
    return p
seats=[]
seat_height={True:.447,False:.4415}
def seat(x,y,z=.09,a=0,w=2.383,full=False):
    seats.append((C.parent,x,y,z,a,w,full))
    def B(t,d,k,s,r,h,m):box(*off(x,y,a,t,d),z+k,s,r,h,m,a)
    if full:
        for s in [-1,1]:
            B(s*w*.354,0,.127,.084,.55,.505,'铁艺')
            B(s*w*.354,.206,.391,.077,.044,.809,'铁艺')
        for j in range(4):B(0,j*.118-.177,seat_height[True]-.0345,w,.107,.069,'老木')
        for j in range(3):B(0,.19+j*.017,j*.118+.504,w,.066,.1,'柚木')
    else:
        B(0,0,.117,w-.072,.457,.472,'花岗灰')
        for j in range(5):B(0,.105*j-.21,seat_height[False]-.045,w,.095,.09,'柚木')
        for k in range(2):B(0,.324*k-.159,.35,w,.023,.029,'铅灰')
def pergola(x,y,a,L=11.24,d=3.241,z=.132,h=3.29,n=3):
    def B(i,j,k,w,d,t,m):
        box(*off(x,y,a,i,j),k+z,w,d,t,m,a)
    for sign in [-1,1]:
        for i in range(n+1):
            t=L*(i/n-.5)
            B(t,sign*d/2,h*.49,.212,.212,h,'深铝')
            B(t,sign*d/2,.063,.334,.334,.126,'黑漆')
            if sign==1 and i<n:
                seat(*off(x,y,a,t+L/n*.5,d*.51),z,a,L/n-.37)
            if sign==1:B(t,0,h-.041,.184,d+.22,.181,'深铝')
        B(0,sign*d/2,h-.036,L+.352,.192,.217,'深铝')
    cnt=round(L/.274)
    for j in range(cnt):
        B(L*((j+.5)/cnt-.5),0,h+.098,.124,d+.764,.158,'柚木')
def beacon(x,y,z=.086,h=3.13,a=0):
    box(x,y,z+.087,.347,.336,.204,'玄',a)
    box(x,y,z+h/2,.177,.183,h,'深铝',a)
    for s in [-1,1]:
        box(*off(x,y,a,.108*s,0),z+h-.698,.066,.132,1.173,'冷灯',a)
    box(x,y,z+h-.067,.273,.212,.164,'铁艺',a)
    for s in (-1,1):
        practical('园灯 · 双面庭灯',(*off(x,y,a,s*.219,0),z+h-.678),97,(1,.84,.62),.148,range_m=9)
def shortlamp(x,y,z=.081):
    pole(x,y,z,.48,.027,'铁艺')
    pole(x,y,z+.41,.08,.071,'暖灯')
    pole(x,y,z+.486,.059,.115,'铁艺',12,.053)
    practical('庭院 · 草坪照明',(x+.082,y,z+.422),14.5,(1,.693,.358),.061,range_m=3.7)
def jamb(name,x,y,a=0,z=.104):
    box(x,y,z+.69,1.823,.113,1.32,'地大蓝',a)
    box(*off(x,y,a,0,-.068),z+.316,1.818,.024,.478,'灰蓝',a)
    if name=='垚园':
        for k,style in enumerate(['楷','书']):
            text(name[k],*off(x,y,a,(k-.5)*.689,-.082),z+.985,.417,.401,'白字',a,.013,style)
    else:text(name,*off(x,y,a,0,-.082),z+.985,1.119,.401,'白字',a,.013,style='书',spacing=1.36)
    for s in [-1,1]:pole(*off(x,y,a,s*.799,0),z,1.06,.047,'铅灰')
    for i in range(5):
        for s in [-1,1]:
            rod((*off(x,y,a,.72*s,-.085),z+.125+i*.049),(*off(x,y,a,.17,-.085),z+.307+i*.053),.008,'白铝',6)
def stoneword(name,x,y,z=.071,a=0,r=1.53):
    # The name is carved into a nearly flat, sloping part of the stone.
    n=17;v=[];f=[]
    for j,(height,radius) in enumerate([(-.02,.874),(.13,.961),(.56,.98),(.837,.81),(1,.496),(1.057,.18)]):
        for i in range(n):
            t=i*tau/n
            s=radius*u(.89,1.08)
            xx=cos(t)*s*1.631-height*.238
            yy=max(sin(t)*s*.772,-.51+.271*height)
            v.append((*off(x,y,a,xx*r,yy*r),z+(height+u(-.055,.055))*r))
        if j:
            for i1,i2,i3,i4 in bridge(n,True,(j-1)*n):f.extend([(i1,i2,i3),(i3,i4,i1)])
    f.append(tuple(range(len(v)-n,len(v))))
    mesh(v,f,'斑石',True)
    text(name,*off(x,y,a,-.047*r,-.405*r),z+.532*r,1.628*r,.52*r,'红漆',a,.019,'书',-.26,1.33,.003)
    flush(name+' · 题名石')
