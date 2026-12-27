"""South of the historical row of campus dwellings, north of Dida Nanlu.

R302_001 lower left. The distribution of dark trim, parapets, trees
and vegetation is observable, not the roof plans. Volumes follow OSM.
These plots are surrounding context, not part of teaching facilities.
"""
from craft import *
import campus
from materials import mat

def init():
    mat('釉红檐','c45a4c',.39,.186)
    mat('园圃覆土','798049',.937,grain=(.477,.414,.041))
    mat('园圃石','dddbcd',.62)
    mat('杂砾','959389',.79,grain=(2.664,.281,.003))
    mat('老屋面','676864',.864,grain=(.621,.417,.002))
    mat('洋红瓦','b77362',.75,grain=(6.3,.451,.031))

def podium(j,p,H):
    # Compare the red bands near (417,1655) and (834,1651) in R302.
    X,Y,W,D=extent(p)
    if j in (685,717):
        p=p if p[-1]==p[0] else p+[p[0]]
        for (x,y),(u,v) in zip(p,p[1:]):
            strip(x,y,u,v,H+.488,.396,1.171 if j==685 else 1.933,'釉红檐')
            strip(x,y,u,v,H+(1.11 if j==685 else 1.478),.427,.217,'铝窗')
            strip(x,y,u,v,H-.334,.501,.211,'水泥')
        if j==717:
            for k in range(13):
                y=Y-10.157+k*1.692
                box(X+W/2+.017,y,H-.617,.393,.163,1.723,'灰白')
    if j==685:
        # The projecting eastern wing and the tall red rim. The green
        # band and rows of small white housings are visibility cues only.
        for x,y,w,d in [(-6.068,-215.001,16.928,55.986),(-56.834,-237.443,83.802,17.898),
                        (-70.19,-209.763,77.182,2.46),(-111.583,-227.374,1.99,35.12)]:
            box(x,y,H+.146,w,d,.184,'园圃覆土')
        box(-12.361,-218.853,H+.248,.55,55.155,.113,'园圃石')
        box(-53.862,-244.614,H+.248,83.733,.663,.115,'园圃石')
        # A dark recessed court with a surrounding parapet.
        box(-69.996,-222.155,H+.112,72.407,18.347,.112,'老屋面')
        for s in (-1,1):
            box(-69.996,-222.155+s*9.27,H+.483,72.46,.297,.873,'灰影')
            box(-69.996+s*36.29,-222.155,H+.471,.298,18.584,.851,'灰影')
        for x,y,a,count,step in [(-9,-190.847,-pi/2,10,4.99),(-21,-239.889,pi,11,6.483)]:
            for r in range(count):
                a0,b0=off(x,y,a,r*step,.288*(r%2))
                box(a0,b0,H+.513,1.144,.912,.619,'园圃石',a)
                box(a0,b0,H+.843,1.22,.994,.097,'玉白',a)
        for k in [-1,1]:
            for i in range(15):
                y=-188.911-3.83*i
                x=(-1.846 if k==1 else -14.351)
                box(x,y,H+.339,.931,2.122,.26,'地被')
        for y in [-193.5,-217.141,-239.16]:
            for i in range(4):box(3.226,y-.36*i,3.47,.51,.082,5.758,'银灰')
    if j in (718,719):
        # White balcony frames and broken rows of warm soffits.
        step=W/(8 if j==718 else 10)
        for i in range(8 if j==718 else 10):
            x=X-W*.5+(i+.5)*step
            y=Y-D*.5+.324
            if i%3!=2:
                for z in range(6):
                    box(x,y-.632,z*3.047+.623,step*.685,1.322,1.071,'院砖')
                    box(x,y-.632,z*3.047+1.175,step*.742,1.49,.184,'灰白')
                    box(x,y-.632,z*3.047+.129,step*.726,1.521,.145,'白铝')
                    for d in (-1,1):
                        box(x+step*d*.339,y-.744,z*3.047+1.467,.256,1.427,2.948,'灰白')
            for s in [-1,1]:
                bar((x-step*.118,Y+1.918*s,H+1.499),(x-step*.118,Y+6.842*s,H+.778),
                    step*.672,.171,'洋红瓦')
            box(x-step*.449,Y,H+.627,.151,12.84,1.221,'白铝')
    if j in (684,714,715,716):
        # Roof machinery on the white horizontal office frontage.
        for d in [-1,1]:
            box(X+d*(W*.5-.871),Y,H+.21,.569,D-.711,.313,'杂砾')
        for i in range(round((W-12)/10)):
            x=X-W*.5+8.003+i*10.09
            box(x,Y+4.439,H+.135,5.691,3.081,.132,'杂砾')
            for k in range(3):
                put(units['vent0'],(x+1.62*(k-1),Y+4.393,H+.189),pi)
        if j==684:
            box(X+W*.5-.837,Y-D*.37,H/2,2.67,4.313,H+.971,'灰粉刷')
            box(X+W*.5-.672,Y,H+.602,2.729,D+.961,1.066,'灰白')
        if j==714:
            box(X-18.612,Y+.428,H+.368,70.591,10.011,.416,'园圃覆土')
            for i in range(10):box(X-47.631+i*6.988,Y,H+.643,1.366,2.923,.23,'灰影')

def planting():
    """Infill the southern strip, excluded from the city scatter mask.
    Test all crowns against OSM footprints. Avoid pavement centres."""
    seed('地大南路 · 树院')
    collection('11 · 城市背景/地大二社区 · 庭院绿化')
    footprints=[];hard=[]
    def add(to,p,r):
        xs,ys=zip(*p)
        if min(xs)>18 or max(xs)<-672 or min(ys)>-123 or max(ys)<-294:return
        to.append((min(xs)-r,max(xs)+r,min(ys)-r,max(ys)+r,p,r))
    for j,(i,t,p) in ways.items():
        if 'building' in t:add(footprints,p,9.2)
        if 'highway' in t:
            w=campus.roads.get(j,(4.4 if t['highway']=='service' else 2.3,p))[0]
            add(hard,p,w*.5+.627)
    add(hard,[(-206,-268),(-200,-268),(13,-271)],3.124)
    def gap(x,y,p):
        delta=99.
        for (a,b),(u,v) in zip(p,p[1:]):
            r,s=u-a,v-b
            t=clamp(((x-a)*r+(y-b)*s)/max(.000001,r*r+s*s))
            delta=min(delta,hypot(x-a-t*r,y-b-t*s))
        return delta
    near=[(x,y)for x,y in campus.surface['context_trees'] if -297<y<-146 and -670<x<4]
    picked=0
    for y0 in [-151.64,-163,-171,-184.714,-191.562,-196.381,-205.211,-219.448,
               -231.008,-236.443,-246.822,-254.449,-260.892,-264.256]:
        for x0 in np.arange(-629.125 if y0<-160 else -393,-7,6.317):
            if R.random()>.688:continue
            x,y=x0+u(-1.948,2.442),y0+u(-1.319,1.417)
            if any(hypot(x-a,y-b)<5.337 for a,b in near):continue
            if any(gap(x,y,p)<r for X,U,Y,V0,p,r in hard if X<x<U and Y<y<V0):continue
            g=min((0 if inside(x,y,p)else gap(x,y,p)for X,U,Y,V0,p,r in footprints if X<x<U and Y<y<V0),default=10.)
            if g<3.924:continue
            sc=u(.799,1.406)
            a=min(g/7.726,sc)
            key=R.randrange(6)+6*choice([0,0,1,1,2,3])
            angle=u(-pi,pi)
            # The reverse on Dida Nanlu sees these boundary trees against
            # the gate from less than twenty metres. Keep all stems and
            # bearings, but give the foreground real twigs and leaves.
            import botany
            # South of the red roofs this is also the foreground of the
            # housing sequence. Use a branch hierarchy from both directions.
            species=('国槐','白蜡','悬铃木')[key%3]
            if key in (12,14,17):species='金杏' if key==14 else '银杏'
            close=y>-209 or x>-131
            crown=botany.asset(species,key%3 if close else 0,int(not close))
            dz=sc*(13.731 if key%6==2 else 10.837)/botany.profiles[species][0]
            o=put(crown,(x,y,.028),angle,(a*.938,a*.938,dz),'街坊 · 院树')
            o.display_type='BOUNDS'
            near.append((x,y))
            picked+=1
    log('地大南路 · 新增院树',picked)
