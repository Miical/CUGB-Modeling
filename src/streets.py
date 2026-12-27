"""Lamp hardware and two-colour pennants of the three named avenues.
R272_039 shows a pair of small circular floods on one support.
"""
from craft import *
from materials import mat,grid
import lighting as sky
import campus as ca
import avenues
from minerals import rocks,ores

stock={};posts=[];aims=[]
def palette():
    if '幡蓝' in mats:return
    for k,h,r,m in [('幡蓝','164e8d',.82,0),('幡边','087aba',.83,0),('幡紫','654983',.851,0),
                ('幡红','c1374a',.774,0),('幡橙','dd6431',.649,0),('幡金','f2be4f',.732,0),
                ('灯杆','a3a7ad',.431,.433),('铸铁座','353b43',.531,.461),('护蓝','3075b0',.468,.136),
                ('玻罩','cadadc',.244,.236),('反光红','ce4331',.38,.114)]:
        mat(k,h,r,m)
def hardware():
    # Positive X points over the road. Arms are tangent-continuous at the stem.
    for long in [True,False]:
        h=6.691 if long else 5.891
        lathe(0,0,[(0,.26),(.095,.26),(.155,.24),(.19,.226),(.491,.147),(.814,.133),(.859,.156),(.914,.123)],'铸铁座',16)
        pole(0,0,.838,h-.818,.109,'灯杆',14,.078)
        for i in range(6):
            x,y=circ(0,0,.218,i*tau/6);pole(x,y,.083,.091,.031,'铝边',6)
        for z,r in [(.112,.245),(.229,.217),(.786,.145),(.861,.138),(1.127,.109),(2.49,.104),(4.454,.098)]:
            toroid(0,0,z,r,.014,'铝边',n=15)
        if long:
            R0=1.377
            pts=[(R0*(1-cos(a)),0,h+R0*sin(a)) for a in [2.206*i/15 for i in range(16)]]
            path(pts,.073,'灯杆',10)
            for x,y,z in pts[1:]:blob(x,y,z,.073,.073,.073,'灯杆',8,4)
            x=pts[-1][0]+.411;z=pts[-1][2]-.131
            rod(pts[-1],(x,0,z+.086),.069,'灯杆',9)
            box(x,0,z,.867,.322,.144,'铸铁座')
            box(x,0,z-.076,.823,.343,.044,'铝边')
            for k in [-1,0,1]:box(x+.25*k,0,z-.106,.222,.293,.052,'冷灯')
            for k in range(7):box(x-.276+k*.092,0,z+.084,.023,.298,.048,'铝窗')
        else:
            path([(0,0,h),(.118,0,h+.269),(.59,0,h+.41),(1.229,0,h+.517)],.064,'灯杆')
            rod((.034,0,h-.669),(1.229,0,h+.517),.031,'铝边',6)
            box(1.241,0,h+.467,.722,.316,.17,'银灰')
            box(1.242,0,h+.384,.671,.28,.105,'冷灯')
        stock[long]=flush('银灰长弯臂' if long else '支路短灯',True)
    # Back plate, heat sink, twin aimable lights mounted separately.
    box(-.173,0,5.951,.212,.454,.574,'灯杆')
    box(-.288,0,5.946,.029,.403,.486,'灰白')
    box(-.303,.14,5.937,.044,.049,.083,'玄')
    for h in [5.762,6.101]:toroid(0,0,h,.111,.018,'铅灰',n=12)
    for j in range(5):box(-.309,-.048,6.082-j*.031,.016,.154,.017,'烟')
    stock['box']=flush('射灯 · 配电箱',True)
    # Local -Z is the optical axis, like Blender area and spot lights.
    lathe(0,0,[(-.039,.111),(.009,.132),(.167,.134),(.19,.106),(.213,.07)],'灯杆',22)
    for i in range(4):toroid(0,0,.034*i+.023,.132,.0092,'铅灰',n=16)
    pole(0,0,-.055,.02,.119,'银灰',24)
    pole(0,0,-.059,.018,.113,'玻罩',24)
    for rr,n in [(0,1),(.043,6),(.082,12)]:
        for i in range(n):pole(*circ(0,0,rr,i*tau/n),-.061,.004,.016,'冷灯',7)
    stock['spot']=flush('19芯 · 标本射灯',True)
    for style in range(2):
        # Original graphic geometry, no raster crest.
        m='幡蓝' if not style else '幡红';m1='幡边' if not style else '幡橙'
        for k in [-1,1]:
            cx=k*.539
            for z in [2.537,4.397]:
                rod((0,0,z),(k*.969,0,z),.022,'灯杆',7)
                blob(k*.97,0,z,.032,.032,.032,'银灰',7,4)
            box(cx,0,3.464,.744,.019,1.841,m)
            for side in [-1,1]:
                y=.011*side
                if style:
                    quad((cx-.372,y,4.381),(cx-.372,y,4.08),(cx+.372,y,3.87),(cx+.372,y,4.381),'幡橙')
                    face([(cx-.372,y+.001*side,4.381),(cx-.372,y+.001*side,4.14),(cx+.372,y+.001*side,4.381)],'幡金')
                face([(cx-.372,y,2.547),(cx-.372,y,2.898),(cx+.372,y,2.547)],m1)
                face([(cx-.372,y+.001*side,2.547),(cx+.372,y+.001*side,2.547),(cx+.372,y+.001*side,2.771)],'幡紫' if style else '护蓝')
                loop(cx,y*1.39,4.043,.126,.0087,'灰白',23,'y')
                for j in range(4):
                    def P(angle,r):return (cx+cos(angle)*r,y*1.8,4.043+sin(angle)*r)
                    face([P(j*pi/2,.102),P(j*pi/2+.761,.033),P(j*pi/2-.761,.033)],'白字')
                box(cx,y*1.531,3.853,.446,.005,.007,'白字')
                for k1 in [-1,1]:
                    box(cx+.293*k1,y*1.373,3.337,.009,.004,.829,'亮钢')
        stock['flag'+str(style)]=flush('双幅丝网 · '+('秋日' if style else '北地蓝'),True)
    # The batten and flag are one mesh, but type remains live and swappable.
def legend(x,y,a,style,msg):
    put(stock['flag'+str(style)],(x,y,.088),a)
    for k in [-1,1]:
        for side in [-1,1]:
            body='中国地质大学' if k*side<0 else msg
            t='\n'.join(body)
            xx,yy=off(x,y,a,k*.539,.019*side)
            text(t,xx,yy,3.422,.161 if len(body)>5 else .232,.944,'白字',a+(pi if side==1 else 0),
                 .0016,'书',bevel=.00021)

def arm(x,y,a,mast=True,tag=-1,msg='求真务实',z=.089):
    posts.append((x,y,a))
    put(stock[mast],(x,y,z),a)
    if mast and tag>=0:legend(x,y,a,tag,msg)
    r,h=(2.618,7.53) if mast else (1.255,6.08)
    sky.practical('长臂路灯' if mast else '支路灯',(*off(x,y,a,r,0),h+z),1790 if mast else 726,(1,.877,.686),
                 .399,(*off(x,y,a,r+1.72,0),.139),119,range_m=19)
def position(j,c,s,offset):
    x,y,a=ca.along(j,c,s*offset)
    if j==177:az=pi if s>0 else 0
    else:az=-s*pi/2
    return x,y,az
def pick(j,c,s,offset):
    trees=avenues.stations.get((j,s),[])
    for delta in [0,.64,-.64,1.267,-1.267,1.894,-1.894,2.567,-2.567,3.225,-3.225]:
        x,y,az=position(j,c+delta,s,offset)
        if all(hypot(x-t,y-r)>1.383 for t,r,_ in trees) and all(hypot(x-t,y-r)>5.271 for t,r,_ in posts):return x,y,az
    return position(j,c,s,offset+.676)
def specimens():
    # 7 pairs and one additional lamp for the tall end specimen. Grouping
    # and powers are estimates. R272 establishes the total of 15.
    for i in range(7):
        pair=rocks[2*i:2*i+2]
        x,y,a=pick(302,212.374 if i==4 else (pair[0][1]+pair[1][1])*.5,-1,6.714)
        arm(x,y,a,True,0,'艰苦朴素' if i%2 else '求真务实')
        put(stock['box'],(x,y,.092),a)
        for j,item in enumerate(pair):
            X,Y,_=ca.along(302,item[1],-10.614)
            light(x,y,(X,Y,.428+.47*ores[item[0]]["h"]),5.358 if not j else 5.579)
    X,Y,_=ca.along(302,rocks[-1][1],-10.614)
    x,y,a=pick(302,263.817,-1,6.779)
    arm(x,y,a,True,0,'艰苦朴素')
    put(stock['box'],(x,y,.092),a)
    light(x,y,(X,Y,2.33),5.486)
    check(len(aims)==15)

def light(x,y,target,z):
    q=V((x,y,z));p=V(target)
    d=(p-q).normalized()
    pt=q+d*.54
    rod(q,pt-.112*d,.033,'灯杆',8)
    toroid(x,y,z,.112,.025,'铝窗',n=13)
    rod(pt-.113*d,pt-.224*d,.05,'铁艺')
    aims.append(target)
    put(stock['spot'],pt,tuple(d.to_track_quat('-Z','Y').to_euler()))
    sky.practical('金石坪 · 射灯',pt+.096*d,8161,(1,.912,.862),.101,target,28,range_m=18.641)
    flush('标本射灯 · 转轴与卡箍')
def build():
    seed('银色弯臂');palette();hardware()
    collection('10 · 街景/金石坪 · 十五盏标本射灯')
    specimens()
    for j,s,chain,offset,step in [
            (302,1,[-393,-371,-346,-309,-280,-249,-204,-175,-147,-119,-87,-59,-39,-10,38,66,93+6,128,163,193,222,254,282,315,344,373],5.517,1),
            (302,-1,[-377,-351,-318,-294,-266,-226,-195,-166,-136,-109,-83,-48,-19,33,54,286,316,346,379],5.426,2),
            (177,-1,[-254,-219,-186,-151,-119,-91,-59,-44,-10,21,55,91,131,156],8.411,2),
            (177,1,[-234,-202,-167,-141,-104,-76,-46,-14,19,62,101,137,158],8.331,2),
            (452,1,[29,62+3,97,129,159,186,214],4.361,2),
            (452,-1,[38,74,112,146,171,197,222],4.274,2)]:
        collection('10 · 街景/'+{302:'摇篮路',177:'中北路',452:'求真路'}[j]+' · 银灰弯臂和道旗')
        for k,c in enumerate(chain):
            # Place four pairs between crowns rather than in the low forks.
            t={-254:-257.901,-186:-188.321,55:52.638,-167:-168.559}.get(c,c) if j==177 else c
            p=pick(j,t,s,offset-(.754 if j==302 and s>0 and -385<c<-330 else 0))
            mark=0 if j!=302 or c>0 or k%5 else 1
            if k%step:mark=-1
            msg='爱祖国' if j==302 and -226<c<-77 else ('艰苦朴素' if k%4<2 else '求真务实')
            arm(*p,True,mark,msg)
    collection('10 · 街景/支路灯')
    for j,s,start,end,gap in [(691,1,129,175,19.9),(689,1,-196,-91,32.45),
              (453,1,-2,116,32.7),(455,-1,-4,118,33.21),(625,1,-214,-90,30.37),(1724,-1,-266,-17,29.444)]:
        for i in np.arange(start,end,gap):
            x,y,a=ca.along(j,i,s*(ca.roads[j][0]*.5+.412))
            arm(x,y,(s+1)*pi/2 if j not in (625,1724) else -s*pi/2,False)
    collection('13 · 光影与镜头/摇篮路 · 林下散射')
    for x in np.arange(-385,390,9.72):
        if min(abs(x-t) for t in (12,49,90,134,179,286))<6:continue
        xx,yy,_=ca.along(302,x)
        o=sky.practical('林荫 · 树冠反照',(xx,yy,4.72),79,(1,.976,.879),3.27,range_m=15)
        o.data['常亮瓦']=371.
        o.data.specular_factor=0
    log('街灯',len(posts),'射灯',len(aims))
