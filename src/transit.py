"""Bus shelters around the campus. Stop lettering is modelled geometry.

R417 is a 2022 feature on the renamed stop on Chengfu Road. The exam
guide R426 still lists the same routes in December 2026. The smaller route
diagrams have no timetables. They are decorative, not information for riders.
"""
from corridor import *
import corridor as street

labels={
    '中国地质大学':('ZHONGGUODIZHIDAXUE','86 307 311 375 398 508 观光3'),
    '北京语言大学':('BEIJINGYUYANDAXUE','86 307 311 331 375 398 508'),
    '成府路口南':('CHENGFULUKOUNAN','26 331 375 392 438 478 484 490'),
}
def schedule(name,t):
    # Use the dated termini as a typographic reconstruction of R417_006.
    pair=['航天桥北    国家体育馆','巴沟村    龙域北街东口','大运村公交场站    来广营西桥东',
          '东北旺中路    北京北站','五道口公交场站    育新小区','地铁新街口站    西苑','颐和园北宫门    神武门']
    # R417_005/006. Red title with pinyin and a two-column route listing.
    box(t,0,1.281,1.226,.225,2.159,'铅灰')
    box(t,-.123,1.281,1.12,.045,2.097,'车表黑')
    box(t,-.146,1.091,1.064,.014,1.656,'灯布')
    box(t,-.151,2.021,1.066,.023,.168,'站牌红')
    text(name,t,-.171,2.049,.591,.069,'白字',depth=.002,bevel=.00051)
    en,numbers=labels[name]
    text('('+en+')',t,-.171,1.984,.492,.035,'白字',depth=.001,bevel=.00026)
    box(t,-.16,1.092,.012,.012,1.663,'车表黑')
    for k,number in enumerate(numbers.split()):
        x=t+((k%2)-.5)*.529
        z=1.876-(k//2)*.414
        box(x-.167,-.166,z,.174,.018,.078,'站牌红')
        text(number,x-.167,-.184,z,.108,.052,'白字',depth=.0016,bevel=.00036)
        if name=='中国地质大学':
            text(pair[k],x+.087,-.17,z+.019,.303,.027,'灯文字',depth=.001,bevel=.00007)
        else:
            box(x+.083,-.163,z+.016,.241,.017,.012,'铅灰')
        text(name,x+.087,-.17,z-.025,.158,.021,'站牌红',depth=.001,bevel=.00007)
        box(x,-.163,z-.175,.514,.019,.19,'灯文字')
        h=R.randrange(2,14)
        for j in range(16):
            q=x+(j-7.5)*.03
            for g in range(2+int(u(0,4))):
                box(q,-.18,z-.101-g*.029,.014,.005,.017,'白字' if j!=h else '山色阳')
        box(x,-.162,z-.308,.462,.014,.006,'站牌红')
        box(x+.056,-.162,z-.34,.388,.014,.013,'站牌红')
        box(x,-.163,z-.361,.532,.018,.012,'车表黑')
    # LED board and protective trim on the reverse face.
    box(t,-.148,2.199,1.059,.019,.16,'灯暗')
    for k in range(4):
        for j in range(3):box(t-.373+.251*k,-.168,2.219-j*.025,.134,.018,.011,'屏橙')
    for k in [-1,1]:box(t+k*.575,-.134,1.281,.021,.081,2.102,'灯箱铝')

def poster(x,summer=True):
    # Original colour blocking. The billboards in the photographs and
    # their printed copy are not bundled in the scene.
    box(x,0,1.387,3.746,.258,1.963,'灯箱铝')
    box(x,-.119,1.397,3.66,.068,1.792,'车表黑')
    box(x,-.144,1.398,3.571,.061,1.717,'山色浅' if summer else '山色深')
    for s in [-1,1]:box(x+1.871*s,0,1.397,.038,.292,1.938,'铅灰')
    box(x,0,2.347,3.751,.313,.051,'银灰')
    colors=['山色云','山色青','山色蓝','山色深']if summer else ['山色蓝','山色青','山色云','山色浅']
    def mark(t,z,y=-.179):return (x+t,y,z)
    rod(mark(.912,1.841,-.174),mark(.912,1.841,-.18),.243,'山色阳',48)
    for j,c in enumerate(colors):
        heights=[]
        Y=-.181-j*.004
        for k in range(49):
            t=k*3.536/48-1.768
            h=1.013+(3-j)*.211+.12*cos(2.687*t-.665*j)-.138*sin(t*5.23+j)+u(-.053,.053)
            h-=.239*max(-t+.188,0)
            heights.append(mark(t,max(.578,h),Y))
        for a,b in zip(heights,heights[1:]):
            quad((a[0],Y,.551),(b[0],Y,.551),b,a,c)
    color='藏青' if summer else '白字'
    text('山海之间' if summer else '读懂地球',x-.826,-.188,1.838,1.183,.296,color,style='书',depth=.003,spacing=1.232,bevel=.00084)
    for z,w in [(1.591,.963),(1.539,.636)]:box(x-1.431+.5*w,-.189,z,w,.006,.009,color)
    for i in range(4):
        t=-.057+.173*i;z=1.727+.039*i-.031*(i%2)
        for s in [-1,1]:rod(mark(t,z,-.188),mark(t+s*.052,z+.026,-.188),.006,color,5)
    box(x,.136,1.375,3.626,.042,1.862,'铅灰')
    for i in range(3):box(x,.16,.58+.057*i,3.276,.042,.015,'灯箱铝')
def shelter(name,x,y,a,z=.098,slim=False):
    with place('公交站 · '+name,x,y,a,z) as ob:
        ob['资料']='R417、R426 与节点坐标。路号参照 2026 年校方指南，起讫站名还原 2022 年照片，灯箱和线条系街景示意。'
        if name=='成府路口南':ob['线路']='北地论坛 R414 选取部分旧线号，不用于出行。'
        for k in [-1,1]:
            for t in [.887,4.864]:
                r=t*k
                pole(r,0,.02,2.678,.132,'灯箱铝',12,.103)
                pole(r,0,0,.095,.173,'铅灰',12)
                for v in [2.328,2.459,.389]:pole(r,0,v,.061,.148,'铅灰',12)
                box(r,0,2.717,.144,1.623 if slim else 2.129,.129,'灯箱铝')
                for s in [-1,1]:
                    bar((r,0,2.32),(r,.836*s,2.71),.074,.096,'灯箱铝')
        depth=1.912 if slim else 2.426
        box(0,-.133,2.818,10.839,depth,.102,'灯箱铝')
        box(0,-.124,2.894,10.911,depth+.069,.062,'铅灰')
        for k in range(11):
            r=(k-5)*1.037
            box(r,-.114,2.928,.043,depth+.03,.035,'银灰')
            box(r,-.114,2.749,.046,depth-.014,.052,'银灰')
        for r in [-3.011,0,3.011]:
            box(r,-.531,2.748,1.765,.122,.054,'灯布')
        for s in [-1,1]:
            box(5.446*s,-.122,2.821,.088,depth+.041,.158,'铝边')
            poster(s*2.858,s==1)
        schedule(name,0)
        if not slim:
            for s in [1,-1]:
                t=2.858*s
                for i in range(5):box(t,-.327-i*.071,.472,2.714,.066,.042,'铅灰')
                for k in [-1,1]:
                    box(t+.929*k,-.482,.238,.122,.19,.469,'灯箱铝')
                    box(t+1.351*k,-.48,.556,.05,.367,.206,'灯箱铝')
        flush('候车座椅、线路简表与双面灯箱')
        practical('公交站灯箱',(0,-.663,2.607),109,(.883,.949,1.0),.871,range_m=7)
def build():
    palette();seed('沿途公交')
    for k,col in [('山色云','a7d3d5'),('山色青','5b9a9e'),('山色蓝','166177'),('山色深','173e54'),('山色浅','f2e5c9'),('山色阳','ec9459'),('车表黑','1b1c20')]:
        mat(k,col,.47,.023,.281 if k!='车表黑' else 0)
    collection('10 · 街景/成府路公交站')
    for j,nums in [(208,[1499687418,1499686364,1755858496]),(207,[1499687421,1499686365,1755858497])]:
        for i in nums:
            t,c,_=nodes[i]
            x,y,a=at(j,c,5.911)
            shelter(t['name'],x,y,a+pi)
    collection('10 · 街景/成府路口南站')
    for side,nums in [(0,[9720618796,9720618798]),(2,[9720586257,9720618799])]:
        for i in nums:
            t,_,y=nodes[i]
            x,w=mid(y,side)
            sign=1 if not side else -1
            shelter(t['name'],x-.22*sign,y,sign*pi*.5,.156,True)
