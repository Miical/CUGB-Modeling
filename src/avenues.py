"""Double tree rows, gravel tree pits, leaf litter and raised plantings."""
from core import *
import campus as ca
import botany as bot
from botany import tree
assets={}
stations={}

def make_pits():
    seed('树池')
    for k in [0,1]:
        for sign in (-1,1):
            box(.678*sign,0,.013,.075,1.43,.07,'石板')
            box(0,.678*sign,.016,1.275,.075,.071,'石板')
        slab(0,0,.018,1.276,1.279,.036,'种植土' if k else '石灰')
        if not k:
            for i in range(233):
                x=u(-.61,.61);y=u(-.61,.61)
                if x*x+y*y<.10:continue
                blob(x,y,u(.012,.031),u(.025,.066),u(.024,.053),u(.013,.032),choice(['河石','石板','石灰','浅米','水泥']),5,3,.11)
        else:
            for i in [-1,1]:
                for j in range(15):
                    x=j*.081-.561
                    length=.63-sqrt(max(0,.32**2-x*x))
                    box(x,i*(.63-length*.5),.044,.057,length,.039,'铅灰')
                box(.532*i,0,.047,.031,1.22,.034,'铅灰')
                box(0,.472*i,.047,1.255,.037,.034,'铅灰')
            arc(0,0,.06,.33,.051,'铁艺',n=24)
        assets['pit'+str(k)]=flush('行道树 · '+('碎石池' if not k else '箅子'),True)
    # Most litter hugs the gutters, with a few leaves drifting across a lane.
    for k in range(6):
        for j in range(144):
            x=u(-4.91,4.91);y=clamp(R.expovariate(2.64),0,3.77)
            if R.random()<.083:y=u(.3,4.8)
            a=u(0,tau);r=u(.035,.103);z=u(.0005,.003)
            p=lambda i,j,h:(*off(x,y,a,i*r,j*r),h*r+z)
            m=choice(['银杏叶','暗黄','杏阴','梧桐','黄砂','杨叶'] if k<3 else ['秋杏','梧桐','杏黄','银杏叶'])
            mesh([p(-1,0,0),p(-.6,-.35,.031),p(.15,-.423,.069),p(.9,0,.052),p(.23,.35,.04),p(-.6,.31,.026),p(-.08,0,.135)],
                 [(0,1,2,6),(2,3,6),(3,4,6),(4,5,0,6)],m)
        assets['litter'+str(k)]=flush('秋风 · 落叶 %d'%k,True)
def gutter(j,start,stop,skip,s,region=0):
    for c in np.arange(start,stop,9.83):
        if any(abs(c-x)<4.8 for x in skip):continue
        x,y,a=ca.along(j,c,s*(ca.roads[j][0]/2-.21))
        # The x axis on a litter tile is parallel to the curb. Positive y faces inward.
        a=a+pi if (s>0 and j!=177) or (s>0 and j==177) else a
        put(assets['litter'+str(region*3+R.randrange(3))],(x,y,.0231),a)
def boulevard(j,kind,start,stop,dx,skip,offset,heights,k=0):
    # Sample free intervals rather than stepping across intersecting branch roads.
    for sign in (-1,1):
        ranges=sorted((q-w,q+w) for q,w in skip)
        gaps=list(zip([start]+[b for a,b in ranges],[a for a,b in ranges]+[stop]))
        for left,right in gaps:
            if right-left<1.9:continue
            n=max(1,round((right-left)/dx))
            for i in range(n):
                c=mix(left,right,(i+.5)/n)+u(-.63,.63)
                x,y,a=ca.along(j,c,offset*sign+u(-.138,.138))
                if j==302 and sign==1 and 126<x<151:continue
                if j==177 and sign<0 and (-100<y<-46 or -22<y<-13):continue
                if j==177 and sign>0 and (26<y<41 or 59<y<76 or 98<y<106 or -18<y<-5):continue
                if j==452 and (x<100 or x>185 or sign==1 and x>127):continue
                if j==177 and sign>0 and -24<y<-10:continue
                if j==177 and sign>0 and -267<y<-37 and -55<y<-38:continue
                if j==302 and sign>0 and -7.2<x<2.19:continue
                if j==302 and sign<0 and (254<x<262 or 202.7<x<210.02):continue
                if j in (302,177) and R.random()<.042:continue
                if j==302 and -385<x<-330 and y>-23:y-=.753
                m=choice(kind)
                h=u(*heights)
                if j==302 and -88<x<250 and sign==1:h*=.932
                if j==177 and y<-32:h*=.92
                tree(m,x,y,h,u(.944,1.16),.112,v=R.randrange(3))
                put(assets['pit'+str(k)],(x,y,.0977),a,scale=(1.06,1,1))
                stations.setdefault((j,sign),[]).append((x,y,m))
        gutter(j,start+3.7,stop-4.0,[q for q,w in skip],sign,int(k==1))
def build():
    collection('06 · 植物/摇篮路 · 杨树夹道');bot.palette();make_pits()
    seed(302)
    with place('摇篮路行道树',way=302):
        boulevard(302,['毛白杨'],-284,273,6.43,
                  [(-238,4.1),(-216,4.9),(-93,4),(-77,4.61),(-30,5.7),(13,11.52),(49,3.33),(90,5.2),(180,5.21)],6.169,(16.34,21.69))
        boulevard(302,['毛白杨'],-395.3,-290.64,6.42,[(-327,3.762)],6.01,(17.83,22.69))
        # P067, P069 and especially P107f show a continuous row in
        # front of the library. Keep these three intervals explicit.
        seed('秋时步道')
        for x,h in [(131.26,17.227),(138.13,18.974),(144.853,17.841)]:
            x,y,a=ca.along(302,x,6.169)
            tree('毛白杨',x,y,h,1.,.112,v=R.randrange(3))
            put(assets['pit0'],(x,y,.0977),a,scale=(1.06,1,1))
            stations.setdefault((302,1),[]).append((x,y,'毛白杨'))
        seed(30201)
        boulevard(302,["毛白杨"],275.512,389.79,6.27,[(285,7.92),(337.93,2.12),(368.83,2.25)],6.193,(15.826,20.567))
    collection('06 · 植物/中北路 · 银杏')
    seed(177)
    with place('中北路行道树',way=177):
        boulevard(177,['金杏','金杏','银杏'],-257,166.6,6.6,
                  [(-158,3.82),(-112,5.16),(-29,9.22),(48.5,4.93),(117,6.9)],9.21,(8.9,12.5),1)
    collection('06 · 植物/求真路 · 槐柳')
    seed(452)
    with place('求真路行道树',way=452):
        boulevard(452,['悬铃木','白蜡','国槐'],27,226,9.51,[(59,4),(92,4.7),(120,4),(178,4.92)],5.23,(9.0,13.31))
    log('行道树',sum(len(s) for s in stations.values()))
