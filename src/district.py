"""Vegetation and access roads outside the gates. All planted locations
are illustrative. The photo-surveyed campus trees are handled separately.
"""
from craft import *
from materials import mat
from botany import tree
import botany
import campus as ca, lots

canopies=[]
def tuft(x,y,z,w,h,g):
    # Small offset leaf groups with uneven silhouettes.
    blob(x,y,z,w,.864*w,h,g,8,4,jitter=.27)
    for j in range(6):
        a=j*2.411+u(-.6,.6)
        X,Y=circ(x,y,w*u(.546,.986),a)
        Z=z+h*u(-.362,.721)
        blob(X,Y,Z,w*u(.315,.617),w*u(.399,.607),h*.612,g,6,4,.31)
    for j in range(11):
        a=j*2.624+u(-.28,.28)
        X,Y=circ(x,y,w*u(.921,1.525),a)
        Z=z+h*u(-.663,.626)
        blob(X,Y,Z,w*.31,w*.296,h*.306,g,4,3,.369)
def distant_asset(index):
    kind=index%6
    tint=index//6
    v=choice([.891,.95,1.179,1.02,.866])
    tall=kind==2;h=13.731 if tall else 10.837
    w=u(2.341,2.978) if tall else u(3.472,4.614)
    bark='树皮'
    rod((0,0,-.079),(.079,0,h*.796),.166 if tall else .226,bark,7,.036)
    rod((.079,0,h*.796),(.079,0,h*.935),.062,bark,5,.017)
    for i in range(10):
        f=(i+.45)/10
        b=i*2.42+u(-.31,.31)
        r=w*(1-.51*f)*u(.72,1.12)
        x,y=circ(0,0,r,b)
        z=h*(.491+f*.486)
        root=(.042,0,h*(.246+.359*f))
        knee=(x*.49,y*.49,z-h*.107)
        rod(root,knee,.076,bark,4,.05,caps=False)
        rod(knee,(x,y,z),.057,bark,4,.017,caps=False)
        tint0=3*tint+clamp(round(1.76*f+u(-.74,.74)),0,2)
        tuft(x,y,z,w*u(.33,.538),v*u(.981,1.864),'林带%d'%tint0)
    return flush('远树 %02d'%index,True)
def street_profile():
    # The near edge of R302_001 includes the east-side avenue trees and
    # the blocks along Dida Nanlu. Use the campus branch meshes here so the
    # silhouette holds from above. The rest of Beijing keeps distant assets.
    walls=[]
    for i,t,p in ways.values():
        if 'building' not in t or len(p)<3:continue
        x,y,w,d=extent(p)
        if x-w*.5>620 or x+w*.5<-896 or y+d*.5<-609 or y-d*.5>443:continue
        walls.append((x-w*.5-9,x+w*.5+9,y-d*.5-9,y+d*.5+9,p))
    return walls

def closer_tree(x,y,key,h,v,a,walls):
    east=457<x<536 and -326<y<21
    south=-146<x<406 and -566<y<-277
    # Close reverse angles and the low eastbound pass along the red roofs
    # also see trees *outside* the site. Keep the same asset throughout a
    # take and across cuts, including its reflection and shadow.
    west=-874<x<-635 and -214<y<268
    north=-675<x<577 and 183<y<404
    edge=-662<x<7 and -399<y<-135
    if not (south or east or west or north or edge):return
    # Keep stems on map. Shorten the crown normal to an adjacent facade
    # instead of drifting a stem toward a sidewalk or a street centre.
    g=11.;angle=a
    for l,r,b,t,p in walls:
        if not(l<x<r and b<y<t):continue
        for (i,j),(k,q) in zip(p,p[1:]):
            dx=k-i;dy=q-j
            f=clamp(((x-i)*dx+(y-j)*dy)/max(.0001,dx*dx+dy*dy))
            s=hypot(x-i-dx*f,y-j-dy*f)
            if s<g:g=s;angle=atan2(dy,dx)
    close=475<x<510 and -268<y<-184 or -32<x<28 and -304<y<-268 or 368<x<410 and -296<y<-253
    kind=('国槐','白蜡','悬铃木','国槐','悬铃木','白蜡')[key%6]
    close=close or (west and x>-737 and -121<y<95) or (edge and y>-215) or (north and y<269)
    if not (south or east) and key in (12,14,17):
        kind='金杏' if key==14 else '银杏'
    me=botany.asset(kind,key%3 if close else 0,int(not close))
    sx=h*v*(1.034 if kind=='白蜡' else .974)
    sy=sx
    if g<6.8*sy+.236:
        a=angle+(pi if a<0 else 0)
        sy=max(.12,(g-.236)/6.8)
        sx=min(sx,sy*1.734)
    dz=h*(11.084 if key%6!=2 else 13.736)/botany.profiles[kind][0]
    return put(me,(x,y,-.018),a,(sx,sy,dz))

def background():
    collection('11 · 城市背景/行道树与城市绿地')
    for i,tone in enumerate(['253a26','3b542e','587131','314027','4e622c','7b8735','42502c','798234','b39436','334434','415a3a','526e3f']):
        mat('林带%d'%i,tone,.727,spec=.138)
    for i in range(24):canopies.append(distant_asset(i))
    walls=street_profile()
    for x,y in ca.surface['context_trees']:
        if -651<x<462 and -148<y<219:continue
        if -8<x<462 and -273<y<-148:continue
        if -417<x<=-8 and -155<y<-148:continue
        if -651<x<462 and 184<y<222:continue
        if 399<x<467 and -476<y<187:continue
        if -900<x<-854 and -798<y<734:continue
        if 458<x<631 and -184<y<-110:continue
        if 177<x<409 and -329<y<-272:continue
        if -668<x<-645 and -248<y<225:continue
        key=R.randrange(6)+6*choice([0,0,1,1,2,3])
        h=u(.671,1.261);v=u(.761,1.082)
        a=u(-pi,pi)
        # The scatter predates the school athletics field. Move the
        # four sampled trunks in the playing area into the teaching court.
        if -277<x<-212 and -380<y<-280:
            if inside(x,y,ways[1018][2]) or inside(x,y,ways[1019][2]):
                row=-322.32 if y<-373 or x>-250 else -309.11
                x,y=(-304.58 if x<-264 else -293.8),row
                v*=.823
        if -258<x<-246 and -384<y<-379.6:
            x,y=(-263.212 if x<-251 else -249.28),-385.151
        ob=closer_tree(x,y,key,h,v,a,walls)
        if ob is None:ob=put(canopies[key],(x,y,-.018),a,(h*v,h*v,h))
        ob.display_type='BOUNDS'
    log('crown polys',len(canopies[0].polygons))
def orchard():
    collection('11 · 城市背景/学院路东侧 · 林荫道')
    # R476_007 & R477_008, symmetric entrance aligned to the campus axis.
    for k in [496,551,552]:
        extrude(ways[k][2],-.028,.17,'草坪')
    slab(486.829,-148.798,.026,48.689,26.62,.13,'道路')
    slab(564.636,-147.084,.082,137.019,23.153,.123,'地被')
    flush('北科大 · 中轴草地与步道')
    for s in [-1,1]:
        y=-147.512+13*s
        for x in [478.04,492.51,501.49,513.168,521.707,532.58,543.426,555.211,569.812,580.347,593.473,609.877,619.641]:
            tree(choice(['雪松','油松','国槐']),x,y+u(3,4)*s,u(10.8,17.4),.778,.038,1)
        for x in range(511,634,10):
            tree(choice(['雪松','油松','龙柏']),x,y-s*5,u(7.4,12.5),1,.076,1)
        if s<0:continue
        # Follow the eastern curb, keeping the USTB entrance and
        # side paths open. R302_001 provides the canopy silhouette.
        for i in range(2):
            for gap,j in [((-317.59,-164.638),22),((-130.716,18.422),22),((68.7,161.111),13)]:
                for k in range(j):
                    y=mix(*gap,(k+.5)/j)+u(-1,1)
                    if i and -221<y<-214:continue
                    x=ca.along(198,y)[0]+(6.327 if not i else 14.093)+u(-.71,.81)
                    far=int(y>23.61)
                    tree(choice(['悬铃木','国槐','国槐','白蜡']),x,y,u(12.986,18.817),u(1.06,1.269),.034,far)
        for dy,dY in [(-227.48,-164.51),(-130.91,-77.84)]:
            x=474.725
            strip(x,dy,x,dY,1.084,.132,2.18,'烟')
            for i in range(15):
                Y=mix(dy,dY,i/14)
                box(x,Y,1.173,.464,.547,2.357,'灰白')
def dida():
    collection('11 · 城市背景/地大南路 · 停车与步道')
    for x,y,X,Y in [(263.317,-323.514,322.803,-282.287),
                    (180.711,-287.646,321.09,-282.271),
                    (176.84,-322.63,185.343,-284.522),
                    (390.624,-374.914,403.243,-282.036),
                    (328.575,-318.296,388.663,-312.85)]:
        slab((x+X)/2,(y+Y)/2,.054+u(.001,.00187),X-x,Y-y,.154,'旧道')
    for x,y,n,a in [(285.41,-288.57,15,pi),(286.113,-301.47,17,0),(286,-307.16,16,pi),(296.75,-320.174,12,0)]:
        lots.parking(x,y,n,a,z=.058,p=.67)
    for k in [-1,1]:
        for x in [182.714,206.771,237.135,256.48,321.534,389.357]:
            if k<0 and x in [182.714,256.48,389.357]:continue
            X,Y,a=ca.along(19,x,4.22*k)
            box(X,Y,.213,1.277,.184,.224,'白铝',a)
    for x in range(189,245,2):
        X,Y,a=ca.along(19,x,-4.17)
        pole(X,Y,.092,.817,.027,'白铝',6)
        box(X,Y,.849,2.1,.082,.092,'白线',a)
    lots.cycles(401.743,-293.697,10,pi*.5,.702,.067,.347,.934)
    lots.cycles(401.743,-305.222,11,pi*.5,.703,.067,.524,.804)
    lots.parking(398.712,-298.71,1,-pi*.5,z=.062,p=1.0,lines=False)
    flush("街角 · 杆件与停车")
    # Room for trunks disappears at the two storefronts (1066 and 1046).
    # Keep the south curb open here, with smaller trees in the courtyards.
    for x in (197.432,207.412,221.362,232.43,246.18,265.914,273.642,280.826,287.836,
              294.224,301.546,308.437,317.339):
        t=tree('国槐',x,ca.along(19,x)[1]-4.805,u(8.245,12.772),u(.913,1.146),.053)
        if x<249:
            t.rotation_euler.z=pi if t.rotation_euler.z<0 else 0
            t.scale.y=min(t.scale.y,.564)
        if x>315:t.scale.x*=.66;t.scale.y*=.66
    for x,y in [(218.37,-310.155),(230.172,-311.716),(341.743,-312.246),(366.954,-312.216)]:
        tree('国槐',x,y,u(6.881,9.12),u(.773,.876),.053)
    for x in [168.023,185.712,194.668,204.441,213.554,223.663,231.613,242.742,250.391,
              263.548,274.162,290.34,300.329,311.539,327.462,335.814,346.168,353.381,382.517,392.034]:
        tree(choice(['国槐','悬铃木']),x,ca.along(19,x)[1]+5.186,u(9.933,14.195),u(.925,1.126),.035)
    for x,y,h in [(400.341,-284.563,10.889),(401.358,-310.694,13.615),(400.875,-319.167,11.357),(401.81,-332.21,13.274)]:
        t=tree('国槐',x,y,h,1.234 if y>-313 else 1.077,.051)
        # Direct the shorter lower branches toward the podium.
        if y>-313:t.rotation_euler.z=radians(40 if y>-300 else 50)
    for x in [263.538,312.828,318.56]:
        for y in [-289.61,-298.75,-306.43,-317.62]:
            t=tree(choice(['国槐','白蜡','悬铃木']),x,y,u(8.598,13.42),.815,.057,1)
            if x<265 and y==-306.43:t.rotation_euler.z=radians(250)
            if x>318 and y>-309:
                t.rotation_euler.z=0
                t.scale.x=min(t.scale.x,.533)
    flush('交通安全设施 · 街角')
def junction():
    # R302_001 pixels 1250–2275, 2670–3350. Dashed yellow centre,
    # a white crossing inside the mouth, railing west of it, pavement
    # trees and a signal mast clear of the gate and service road.
    collection('11 · 城市背景/地大南路 · 停车与步道')
    seed('地大南路 · 路口')
    for l,r in [(180.884,266.16),(271.288,396.329)]:
        A=ca.along(19,l);B=ca.along(19,r)
        for d in (-3.151,3.151):
            strip(*off(*A,0,d),*off(*B,0,d),.027,.113,.004,'道黄')
        for c in np.arange(l+1.588,r-1.589,5.954):
            ca.hatch(*ca.along(19,c),3.132,.119,'道黄',.0275)
    ca.crosswalk(*ca.along(19,399.731),6.024,2.851,8,0)
    ca.hatch(*ca.along(19,397.136,-1.701),.286,2.943,'白线',.0278)
    for x,sign in [(388.834,-1),(392.74,1)]:
        X,Y,a=ca.along(19,x,sign*1.689)
        if sign>0:a+=pi
        ca.hatch(X,Y,a,2.681,.156,'斑马线白',.0273)
        tip=off(X,Y,a,1.638,0)
        for s in (-1,1):strip(*tip,*off(X,Y,a,.564,s*.439),.0271,.144,.004,'斑马线白')
    for lo,hi in [(324.62,336.047),(343.231,357.292),(369.371,378.392)]:
        poles=ceil((hi-lo)/2.135)
        for j in range(poles+1):
            q=mix(lo,hi,j/poles)
            X,Y,a=ca.along(19,q,-3.927)
            pole(X,Y,-.041,1.085,.032,'白铝',6)
            box(X,Y,.066,.195,.286,.187,'铅灰',a)
            if j==poles:continue
            span=(hi-lo)/poles
            for z in (.31,.964):box(*off(X,Y,a,span*.5,0),z,span+.02,.043,.048,'白铝',a)
            for k in range(1,8):
                pole(*off(X,Y,a,k*span/8,0),.303,.67,.015,'白铝',5)
    # The shop sign and title board are modelled separately. No guessed
    # lettering on small signs, no extra lane or median at the corner.
    for x,y in [(391.974,-271.197),(400.486,-272.784)]:
        lamp=x<396
        h=7.347 if lamp else 4.994
        pole(x,y,-.052,h+.097,.093,'银灰',9,.059)
        pole(x,y,-.051,.68,.133,'铝窗')
        if lamp:
            path([(x,y,h-.81),(x,y-.222,h-.118),(x,y-.774,h+.317),(x,y-1.739,h+.653)],.053,'白铝')
            box(x,y-1.875,h+.628,.258,.727,.197,'灰白')
            box(x,y-1.875,h+.535,.24,.632,.03,'冷灯')
        else:
            box(x+.052,y,3.312,.314,.398,.801,'烟')
            box(x+.204,y,3.312,.044,.308,.699,'铁艺')
            for k in (-1,0,1):
                rod((x+.214,y,3.312+.212*k),(x+.262,y,3.312+.212*k),.082,'玄',8)
            box(x-.619,y,4.625,1.34,.091,.086,'铝窗')
            box(x-1.209,y,4.492,.311,.127,.244,'灰白')
    flush('地大南路 · 路口横道、车道线和护栏')
    # R302_001 shows canopies along the southern street and a gap for the
    # near passage. Leave the eastern sidewalk, divider and wires intact.
    for x,y,h,r in [(363.147,-273.329,12.314,1.061),(371.526,-273.391,12.01,1.23),
                    (399.065,-303.74,13.272,1.064),(253.882,-311.672,10.26,.719),
                    (259.478,-312.989,9.45,.769),(214.399,-283.012,9.833,.679)]:
        t=tree(choice(['国槐','悬铃木']),x,y,h,r,.048)
        if x>398:t.rotation_euler.z=radians(335)
    for x,y in [(400.341,-284.563),(399.065,-303.74),(401.358,-310.694)]:
        slab(x,y,.084,1.298,1.283,.087,'种植土')
        for s in (-1,1):
            box(x+s*.703,y,.104,.098,1.517,.147,'石板')
            box(x,y+s*.7,.104,1.305,.098,.147,'石板')
    # The southern drive continues across the inner courtyard in R302.
    slab(354.232,-306.296,.061,36.965,10.327,.103,'旧道')
    slab(257.104,-316.936,.056,13.398,4.356,.112,'旧道')
    slab(257.117,-310.845,.067,13.372,7.219,.097,'短草')
    for s in (-1,1):
        box(257.119+s*6.641,-310.845,.084,.114,7.284,.143,'石板')
        box(257.119,-310.845+s*3.553,.086,13.219,.117,.147,'石板')
    flush('地大南路 · 前庭树穴与铺地')

def south_pitch():
    # R892 (2022 resurfacing), R893 (track). Exterior context only.
    # OSM 1046049759 and 1046049760 give the envelopes. Lane count,
    # markings and court divisions below are visual approximations.
    collection('11 · 城市背景/地大南路 · 停车与步道')
    with place('地大南路南侧 · 附中运动场',-252.53,-330.56,.0023,way=1018) as ob:
        ob['来源']='© OpenStreetMap contributors | R892、R893，跑道和场线为推断'
        ob['东侧球场']=ways[1019][0]
        slab(0,0,.038,46.694,97.251,.127,'跑道')
        field=[circ(0,24.72*sign,16.02,(k/22+(sign<0))*pi)
               for sign in (1,-1) for k in range(23)]
        extrude(field,-.052,.093,'草场深')
        def paint(x,y,w,h,z=.047):
            ca.hatch(x,y,0,w,h,'停车线',z)
        for sign in (-1,1):
            a=0 if sign>0 else pi
            for k in range(6):
                r=16.08+k*1.103
                paint(sign*r,0,.135,49.46)
                arc(0,sign*24.72,.047,r,.135,'停车线',a,a+pi,34)
            paint(sign*13.17,0,.171,56.23)
            paint(0,sign*28.12,26.34,.184,.0476)
            paint(0,sign*20.915,14.71,.169)
            for s in (-1,1):
                paint(s*7.342,sign*24.54,.168,7.276,.0481)
                pole(s*2.138,sign*28.39,.032,2.34,.066,'白铝',6)
            box(0,sign*28.39,2.342,4.41,.12,.116,'白铝')
        paint(0,0,26.41,.183,.0481)
        arc(0,0,.0486,4.814,.162,'停车线',n=30)
        # East strip, mapped separately as basketball.
        x=31.201
        slab(x,-7.29,.039,15.381,82.779,.092,'草场')
        for j in (-1,0,1):
            y=-7.28+j*27.38
            paint(x,y,13.53,.141)
            arc(x,y,.048,1.725,.15,'停车线',n=18)
            for sign in (-1,1):
                paint(x+6.748*sign,y,.14,25.4,.0488)
                paint(x,y+12.65*sign,13.5,.14,.048)
                slab(x,y+9.926*sign,.044,4.417,5.37,.051,'跑道')
                arc(x,y+10.884*sign,.048,5.748,.144,'停车线',
                    pi if sign>0 else 0,tau if sign>0 else pi,20)
                pole(x,y+13.013*sign,.018,3.37,.119,'铁艺',6)
                box(x,y+12.241*sign,3.305,.175,1.6,.181,'玄')
                box(x,y+11.564*sign,3.46,1.808,.117,1.052,'白铝')
                box(x,y+11.424*sign,3.064,.133,.282,.08,'橙红')
                toroid(x,y+11.084*sign,3.062,.229,.033,'橙红',n=10,k=4)
        # Rails on the playing-field edges. Leave openings toward the classrooms.
        corners=set()
        for x,y,X,Y in [(-23.28,-48.51,-23.28,45.32),(-23.28,48.52,23.31,48.52),
                         (23.31,48.52,23.31,34.13),(23.31,34.13,38.94,34.13),
                         (38.94,34.13,38.94,-48.51),(38.94,-48.51,-20.26,-48.51)]:
            strip(x,y,X,Y,3.354,.1,.092,'国槐')
            strip(x,y,X,Y,1.425,.087,.082,'国槐')
            n=ceil(hypot(X-x,Y-y)/4.28)
            for k in range(n+1):
                p=round(mix(x,X,k/n),4),round(mix(y,Y,k/n),4)
                if p not in corners:pole(*p,.013,3.422,.087,'深草',6)
                corners.add(p)

def build():
    seed('外围城市树木')
    background()
    flush('外围 · 远场')
    orchard()
    flush('街角绿地')
    dida()
    junction()
    south_pitch()
    import southquarter
    southquarter.planting()
