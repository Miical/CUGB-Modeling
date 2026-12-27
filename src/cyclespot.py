"""Distinct campus bicycle meshes with raised rims, cassettes, cables and stands.
Dimensions are in metres, +Y is forward. See P037r and R252_008,009.
"""
from motor import *
def palette_bike():
    palette()
    for key,he in [('共享黄','ffbf17'),('海水蓝','2496bd'),('踏板米','f4deb9'),('车粉','e9b5a2'),('坐垫','29232a'),('跳绿','c4d93f'),('隧灰','6b706e')]:
        mat(key,he,.384,.255,coat=.129)

def cyclewheel(y,r,half,ev,m,big=False):
    t=.021 if not ev else (.056 if big else .041)
    toroid(0,y,r,r-t,t,'轮胎','x',24,7)
    e=r-1.88*t
    for s in [-1,1]:
        toroid((t-.009)*s,y,r,e,.012,m if not ev else '铅灰','x',24,4)
        toroid(.003*s,y,r,e-.011,.007,'轮圈','x',24,4)
    hub=(.099 if ev and y<0 else .058) if ev else .022
    rod((-.098,y,r),(.098,y,r),.012,'深铝',8)
    rod((-half,y,r),(half,y,r),hub,'铅灰',14)
    if not ev:
        for i in range(24):
            a=tau*i/24
            rod((.026*(1 if i%2==0 else -1),*circ(y,r,.025,a+.31)),(0,*circ(y,r,e-.009,a)),.0026,'轮圈',4,caps=False)
    elif hub<.083:
        rod((-.029,y,r),(.029,y,r),e,'车玻边',16)
        for i in range(5):
            a=tau*i/5
            for s in [-1,1]:
                bar((.026*s,*circ(y,r,.018,a)),(.021*s,*circ(y,r,e,a+.451)),.029,.033,'轮圈')
    else:
        rod((-.044,y,r),(.044,y,r),e,'轮圈',18)
        rod((-.049,y,r),(.049,y,r),e*.778,'深铝',18)
    # A metal channel over the tyre.
    end=pi*1.037 if y<0 else pi*1.191;start=-.027 if y<0 else .623
    E=r+.021
    rows=[]
    for i in range(18):
        a=mix(start,end,i/17)
        rows.append([(s*t,*circ(y,r,E+h,a))for s,h in [(-1.23,0),(-1.066,.014),(0,.019),(1.066,.014),(1.23,0)]])
    mesh(sum(rows,[]),[(i*5+j,i*5+j+1,i*5+j+6,i*5+j+5) for j in range(4)for i in range(17)],m,True)
def pedalset(y,z,rc,m):
    rod((-.103,y,z),(.103,y,z),.028,'玄',8)
    rod((.042,y,z),(.068,y,z),rc,'铅灰',16)
    for j in range(5):
        rod((.062,*circ(y,z,rc*.611,j*tau/5)),(.071,*circ(y,z,rc*.611,j*tau/5)),.016,'玄',6)
    for s in [-1,1]:
        Y=y+s*.119;Z=z+s*.064
        rod((s*.074,y,z),(s*.093,Y,Z),.014,'铝窗',6)
        box(s*.137,Y,Z,.102,.092,.023,m)
        for k in [-1,1]:box(s*.137,Y+k*.045,Z,.066,.009,.013,'转向')
def basket(y,z,m,d=.264,w=.336,h=.231):
    A=lambda k,t,b:(t*w*(.406+.094*b),y+k*d*(.419+.081*b),z+h*b)
    for i in range(9):
        t=mix(-1,1,i/8)
        for s in [-1,1]:
            rod(A(s,t,0),A(s,t,1),.0047,m,4,caps=False)
            rod(A(t,s,0),A(t,s,1),.0047,m,4,caps=False)
    box(0,y,z,w*.83,d*.853,.009,m)
    for b in [0,.362,.694,1]:
        trimline([A(k,t,b)for k,t in [(1,-1),(1,1),(-1,1),(-1,-1),(1,-1)]],.009 if b==1 else .005,m,5)
def cables(y,z,x=.204):
    for s in (-1,1):
        pts=[(s*x,y+.029,z-.006),(s*x*.41,y+.117,z-.044),(s*.023,y+.141,z-.091),
             (-s*.072,y+.097,z-.181),(-s*.047,y-.027,z-.303)]
        trimline(pts,.005,'玄',5)
        rod((s*x,y+.021,z),(s*(x-.07),y+.062,z-.038),.009,'铁艺',6)
def sidestand(y,z):
    P=(-.214,y-.117,.018)
    rod((-.041,y,z),P,.011,'铁艺',6)
    box(*P,.036,.074,.03,'黑钢')
def bike(k,m):
    shared=k in [0,1];city=k in [0,1,2];mixte=k in (2,4)
    r=.316 if shared else .333 if k!=5 else .357
    Y=.516 if city else .546
    for y in [-Y,Y]:cyclewheel(y,r,.036,False,m if shared else '铝窗')
    A=.041
    P=(0,A,.291);T=(0,-.134,.739 if city else .793);S=(0,.317,.844 if city else .81)
    Q=(0,.385,.627);stem=(0,.28,.976 if city else .895)
    rod(P,T,.025,m);rod(Q,S,.026,m)
    rod(P,Q,.033 if shared else .025,m)
    if shared:
        bar((0,-.037,.429),(0,.37,.713),.038,.112,m)
        for h in [.051,.113]:bar((.021,.072,.451+h),(.021,.226,.555+h),.005,.011,'交通白' if '交通白' in mats else '白铝')
    elif mixte:
        rod((0,-.053,.526),S,.021,m)
    else:rod(T,S,.021,m)
    for s in [-1,1]:
        H=(.058*s,-Y,r)
        rod(H,P,.018,m,6);rod(H,T,.015,m,6)
        trimline([(.054*s,Y,r),(.053*s,.45,.479),(.051*s,.422,.547),(.038*s,.385,.635)],.017,m,6)
        if city:
            rod(H,(.079*s,-Y-.039,.724),.009,'深铝',6)
            if not shared:
                rod((.081*s,-.216,.716),(.081*s,-.72,.726),.012,'铁艺',6)
                rod((.082*s,-.238,.713),T,.011,'铁艺',6)
            else:
                box(.034*s,-Y,.562,.029,.155,.121,'玄')
                box(.045*s,-Y,.565,.009,.072,.087,'灰白')
        rod((.069*s,.04,.291),(.052*s,-Y,r),.008,'玄',6)
    if city and not shared:
        for i in range(5):box(0,-.696+.096*i,.726,.17,.013,.015,'铁艺')
        box(0,-.718,.704,.088,.042,.039,'尾灯')
    loc=(0,-.181,T[2]+(.147 if city else .171))
    rod(T,loc,.017,'铅灰')
    blob(*loc,.103,.149,.038,'坐垫')
    blob(0,-.094,loc[2],.05,.119,.038,'胎壁')
    rod(S,stem,.018,'轮圈')
    a=.978 if city else .895
    trimline([(-.222,.252,a+.036),(-.091,.32,a),(0,.329,a),(.091,.32,a),(.222,.252,a+.036)],.015,'铅灰',6)
    for s in [-1,1]:
        rod((s*.184,.268,a+.03),(s*.288,.212,a+.051),.022,'胎壁')
        rod((s*.151,.285,a+.006),(s*.254,.288,a-.023),.009,'玄')
    rod(stem,(0,.334,a),.018,'银灰')
    cables(.281,a)
    if city:
        basket(.555,.664,'车玻边' if shared else '铅灰',.299,.348,.223)
        for s in (-1,1):rod((.063*s,Y,r),(.084*s,.584,.661),.007,'铅灰',5)
        if shared:
            box(0,.404,.809,.056,.031,.101,m)
            box(0,.421,.826,.042,.012,.043,'白铝')
            box(0,.708,.775,.082,.019,.037,'转向')
            box(0,-Y-.162,.592,.082,.109,.031,'尾灯')
    # Chain runs and guard.
    pedalset(.039,.291,.097,'胎壁')
    for s in [-1,1]:rod((.063,.04,.291+s*.087),(.063,-Y,r+s*.041),.007,'黑漆',5)
    if shared:
        bar((.076,.053,.364),(.074,-Y,r+.039),.046,.054,m)
        rod((.074,.041,.291),(.085,.041,.291),.083,m,14)
    sidestand(-.072,.308)
    return flush(('公共单车' if shared else '通勤单车' if city else '变速单车')+' · '+m,True)
def scooter(k,m):
    small=k==0;big=k==2
    r=.229 if big else .201;Y=.618 if big else .556
    for y in (-Y,Y):cyclewheel(y,r,.043,True,m,big)
    for s in [-1,1]:
        P=(s*.061,Y,r)
        trimline([P,(s*.065,Y-.041,.426),(s*.071,Y-.087,.581),(s*.067,Y-.138,.839)],.022,'深铝')
        rod(P,(s*.061,Y-.053,.436),.028,'轮圈')
        rod((s*.083,-Y,r),(s*.146,-Y-.027,.608),.022,'深铝')
        for i in range(7):toroid(s*.117,-Y-.021,.31+i*.027,.034,.006,'铅灰',n=9,k=4)
        bar((s*.079,.117,.188),(s*.091,-Y,r),.047,.067,'铁艺')
    box(0,.054,.189,.367,.701,.141,m)
    box(0,.075,.25,.353,.63,.057,'车玻边')
    for i in range(9):box(.035*(i-4),.051,.279,.011,.463,.009,'铅灰')
    if small:
        box(0,-.231,.425,.286,.244,.419,'玄')
        box(0,-.233,.435,.31,.259,.248,m)
        pole(0,-.236,.592,.147,.026,'铅灰')
        for s in [-1,1]:bar((.144*s,-.179,.261),(.132*s,-.388,.587),.041,.048,m)
        blob(0,-.259,.746,.15,.161,.054,'坐垫',12,7)
        blob(0,-.573,.594,.142,.179,.041,'坐垫',12,7)
        for s in [-1,1]:rod((s*.123,-.422,.571),(s*.132,-.702,.573),.014,'铅灰',6)
        basket(.686,.593,'玄')
        rod((0,.44,.653),(0,.569,.68),.022,'深铝')
    else:
        rows=[]
        for y,w,b,h in [(-Y-.173,.112,.511,.592),(-Y-.126,.166,.455,.665),(-Y+.071,.176,.416,.64),
                        (-.319,.18,.238,.627),(-.167,.174,.216,.616),(-.091,.138,.248,.557)]:
            pts=[(.66*w,b),(w,b+.035),(w,h-.014),(.84*w,h)]
            rows.append([(s*x,y,z)for s,side in [(-1,pts),(1,reversed(pts))]for x,z in side])
        loft(rows,m)
        blob(0,-.417,.678,.181,.352,.076,'坐垫',16,8)
        blob(0,-.627,.716,.176,.185,.05,'座革',12,6)
        for s in [-1,1]:
            bar((s*.184,-.513,.494),(s*.177,-.227,.435),.013,.032,'铅灰')
            bar((s*.158,-.671,.574),(s*.157,-.75,.762),.032,.033,'轮圈')
        if big:
            box(0,-Y-.217,.825,.402,.378,.242,m)
            blob(0,-Y-.207,.934,.217,.207,.092,m,12,7)
            box(0,-Y-.406,.821,.371,.017,.053,'尾灯')
        else:
            blob(0,-Y-.135,.778,.176,.052,.091,'坐垫',12,6)
    # Fairing follows the sloped steering column.
    H=.948 if small else .992
    bar((0,.331,.232),(0,.479,.604),.292,.111,m)
    bar((0,.479,.604),(0,.391,H),.127,.151,m)
    if not small:
        bar((0,.438,.422),(0,.477,.743),.389,.129,m)
        blob(0,.468,.697,.196,.112,.156,m,14,7)
        for s in [-1,1]:
            bar((s*.159,.522,.563),(s*.107,.523,.712),.021,.045,'镜银')
            blob(s*.132,.562,.676,.035,.013,.022,'转向')
    blob(0,.406,H,.157,.103,.094,m)
    rod((0,.458,H),(0,.531,H),.076,'轮圈',16)
    rod((0,.526,H),(0,.548,H),.063,'灯眉',16,.049)
    rod((-.278,.393,H),(.278,.393,H),.019,'深铝',7)
    for s in [-1,1]:
        rod((s*.2,.39,H),(s*.316,.354,H),.027,'胎壁',8)
        if not small or s==1:
            rod((s*.196,.403,H),(s*.27,.431,H+.19),.008,'铅灰',6)
            blob(s*.27,.431,H+.19,.082,.038,.062,'玄')
            blob(s*.27,.409,H+.19,.068,.019,.044,'镜银')
    cables(.404,H)
    box(0,-Y-.156,.479,.157,.05,.085,'尾灯')
    box(0,-Y-.201,.377,.178,.018,.096,'白铝')
    sidestand(-.128,.168)
    return flush(('轻电车' if small else '带箱电单车' if big else '电单车')+' · '+m,True)
