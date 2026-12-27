"""Reusable components for student housing. Units are ordinary linked meshes,
independently placeable. The facade style and depth change between blocks.
"""
from civic import *
import school
rooms={}
def louvred_vent(x,y,z,w,h,n,mat,a,depth):
    """A shallow duct between a louvre and the wall behind its frame."""
    box(*off(x,y,a,0,depth*.5),z,w-.027,depth,h-.024,'玄',a)
    grille(x,y,z,w,h,n,mat,a)

def plaque(n,x,y,z,a):
    p,B=frames(x,y,a)
    B(0,0,z,1.592,.062,.456,'白铝')
    B(-.178,.036,z,1.212,.043,.435,'深蓝漆')
    text('学生公寓',*p(-.176,.067),z+.036,.891,.166,'白字',a,.011)
    text('CUGB',*p(-.179,.069),z-.117,.348,.071,'白字',a,.011)
    text(str(n),*p(.606,.047),z,.266,.286,'深蓝',a,.011)
def fabric(x,y,z,w,h,m):
    v=[];f=[]
    a=u(-.233,.233);n=9
    # A draped duvet over the rail, one edge lower than the other.
    for j,t in enumerate([1,.53,.17,0,0,.19,.58,.93]):
        for i in range(n+1):
            s=i/n
            v.append((x+w*(s-.5+t*.071*sin(a+3*s)),y+(.051+t*.038)*(-1 if j<4 else 1)+.038*t*sin(26*s+a*3),
                      z-t*h+.037*t*sin(s*8.331+2*a)+a*.159*s))
            if i*j:
                k=j*(n+1)+i
                f.append((k-n-2,k-n-1,k,k-1))
    mesh(v,f,m,True)
def clothing(x,y,z,w,h,m):
    # Slim trapezoidal side profile and stitched lower border.
    w*=.5
    v=[(x+w*t,y+u(-.073,.043),z+h*s) for t,s in [
        (-.924,-1),(0,-.968),(.941,-1),(.796,-.33),(1.237,-.417),
        (1.449,-.249),(.873,-.067),(.364,0),(0,-.126),(-.364,0),
        (-.864,-.076),(-1.496,-.253),(-1.255,-.413),(-.771,-.31)]]
    mesh(v,[(0,1,8,9,13),(1,2,3,7,8),(13,9,10,11,12),(3,4,5,6,7)],m,True)
    rod(v[0],v[1],.009,m,5);rod(v[1],v[2],.009,m,5)
    p=(x,y,z+.169)
    for j in (6,10):rod(v[j],p,.008,'银灰',5)
    rod(p,(x,y,z+.197),.009,'银灰',5)
def locker(x,y,z,w=1.131,h=.872,m='铅灰'):
    box(x,y,z,w,.404,h,m)
    for j in range(9):box(x,y-.236,z+(j-4)*h/9,w*.949,.071,h*.059,'银灰')
def enclosed(k):
    # Projecting dark sunspaces on the renovated 19th residence.
    w=3.342
    base(0,-.521,0,w,1.122,3.115,'封窗板')
    box(0,-1.118,.216,w+.046,.123,.432,'深铝')
    box(0,-1.096,2.941,w+.14,.112,.347,'深铝')
    box(0,-1.118,.781,w,.15,.74,'封窗板')
    for s in [-1,1]:
        box((w*.5-.018)*s,-1.114,1.646,.113,.23,3.291,'铅灰')
        box(0,-1.116,.783+.271*s,w,.186,.061,'铁艺')
    k0=choice(['玻2','蓝玻','玻3','玻4','烟灰玻璃','玻1','亮1','亮2'] if k<6 else ['亮3','亮1'])
    window(0,-1.116,1.976,w-.142,1.626,0,'band','铝窗',k0,2,.619)
    box(0,-1.264,2.419,w-.197,.077,.061,'铝边')
    for j in range(2):box(0,-1.248,1.118+j*.209,w-.026,.062,.039,'银灰')
    if k in (1,2,4,6):
        x=choice([-1,1])*.91
        box(x,-1.172,1.919,.751,.213,1.268,'楼道')
        for s in [-1,1]:
            box(x+s*.388,-1.312,1.925,.039,.081,1.264,'银灰')
            box(x,-1.309,1.919+s*.63,.817,.043,.052,'铝窗')
        clothing(x,-1.302,2.339,.511,.773,choice(['烟','厚纸','天蓝漆','藏青','灰蓝']))
        rod((x-.321,-1.317,2.526),(x+.32,-1.317,2.526),.016,'拉丝钢',6)
    if k%4==0:
        locker(-.834,-1.036,.69,1.387,.645,'玄')

def ochre(k):
    # 17th: full-height side fins, shaded outdoor AC cage and a small
    # horizontal rail on the shelf next to the wraparound windows.
    w=4.437
    base(.316,-.492,.017,w-.881,1.116,3.135,'宿舍石漆')
    box(.302,-1.134,.624,w-.723,.263,1.109,'十七线脚')
    for z in (.343,.689,.977):box(.293,-1.284,z,w-.699,.15,.062,'十七深槽')
    box(.299,-1.145,3.029,w-.611,.172,.287,'宿舍石漆')
    g=choice(['蓝玻','蓝绿玻','玻6','玻5','亮0','隔光玻璃','亮3'])
    window(.291,-1.104,2.029,w-.846,1.868,0,'band','深铝',g,2)
    box(.297,-1.245,1.622,w-.921,.08,.077,'深铝')
    if k%3==1:
        grille(1.163,-1.273,1.977,.552,1.713,13,'铅灰')
    if k in (1,4,6):
        box(.341,-1.24,1.815,.717,.064,1.203,'烟')
        for j in range(6):box(.034+j*.111,-1.293,1.80,.016,.017,1.121,'灰影')
    box(-1.884,-.534,.127,.812,1.159,.221,'裸砼')
    locker(-1.891,-.632,.644,.729,.751,'烟')
    for j in range(4):box(-1.892,-1.074,.321+.211*j,.887,.067,.048,'铅灰')
    for s in [-1,1]:box(-1.891+s*.354,-1.078,.614,.041,.05,.944,'铅灰')

def open_gallery(k,style):
    # Open balconies of 学18 and the original pink apartment blocks.
    w=3.597 if style==18 else 3.964
    m='阳台暖白' if style==18 else '桃粉'
    depth=1.623 if style==18 else 1.424
    box(0,-depth*.5,.129,w+.113,depth+.038,.219,m)
    box(0,-depth,.186,w+.123,.174,.376,m)
    box(w/2-.043,-depth*.5,1.553,.162,depth+.04,3.219,m)
    window(.591,-.081,1.967,w*.485,1.427,0,'band','白铝',detail=2)
    door(-w*.253,-.046,.237,.924,2.415,0,1,'铝边',full=False)
    for z in [.49,1.286]:box(0,-depth-.009,z,w,.056,.061,'白铝')
    for j in range(21):
        pole(w*((j+.5)/21-.5),-depth-.009,.333,.963,.014,'白铝',5)
    if style==18:
        box(-.667,-depth+.022,.761,w*.534,.133,.877,'阳台暖白')
        locker(.855,-depth+.336,.725,1.038,.817,'灰白')
    rod((-w/2,-depth+.399,2.567),(w/2,-depth+.399,2.567),.024,'银灰',5)
    palette=['白铝','灰蓝','粉砖','藏青','海蓝','烟','白铝','地大蓝','红座','银灰']
    if k in (1,6) or k==4 and style==14:
        fabric(u(-.632,.612),-depth-.022,1.345,u(.774,1.296),u(.539,1.036),choice(palette))
    if k in (2,4,7) and style==14 or k in (2,7):
        for j in range([1,2,2,3][k%4]):
            clothing(-1.15+.687*j,-depth+.397,2.381,u(.411,.573),u(.53,.977),choice(palette))

def factory():
    if rooms:return
    seed('宿舍单元');init();school.init()
    for k,c in [('十九真石漆','c7794c'),('橘墙线脚','dc895a'),('井道','9d5134'),
                ('宿舍石漆','bf754a'),('十七线脚','c88154'),('十七深槽','9e553a'),
                ('阳台暖白','ead8bd'),('蓝绿玻','487281'),('桃粉','db9486'),('桃红','d5857c')]:
        mat(k,c,.137 if k=='蓝绿玻' else .593,.521 if k=='蓝绿玻' else .02,grain=None if k=='蓝绿玻' else (6.23,.281,.007))
    mat('封窗板','42464d',.413,.329,grain=(3.28,.184,.004))
    for n,f in [(19,enclosed),(17,ochre),(18,lambda k:open_gallery(k,18)),(14,lambda k:open_gallery(k,14))]:
        for k in range(8):
            f(k)
            rooms.setdefault(n,[]).append(flush('学生公寓 · '+{19:'深色封窗',17:'凸窗和外机',18:'浅暖外廊',14:'粉楼阳台'}[n]+' %02d'%k,True))
