"""The strip of lawn at the northeast corner of the gym, P004f.

Trace the outline with a low skirt, two shoulders and jointed lobes.
The fluting, back side and mineral colours are a visual interpretation.
"""
from core import *
from mathutils.noise import noise
from materials import mat,grid
import understory

def weathered():
    from minerals import strata
    tone=strata('磊园 · 路口景石','524938 938468 c2b28c d8ccad',3.24,34)
    def outcrop(cx,cy,base,w,d,h,turn,rise,bias,n,rings):
        # Distort continuously across the seam. Reduce amplitude near the
        # crown so that horizontal sections converge to a single ledge.
        def f(a,b,c):return noise(V((a,b,c)))
        v=[];faces=[]
        for j in range(rings):
            pitch=-.609+j/(rings-1)*2.151
            z=.233+.768*sin(pitch)
            r=cos(pitch)**.768
            for i in range(n):
                a=tau*i/n
                xx=r*cos(a)
                yy=r*sin(a)
                x=cx+w*(xx+z*rise)
                y=cy+d*yy
                t=base+z*h
                x,y=(x*cos(turn)-y*sin(turn),x*sin(turn)+y*cos(turn))
                # Tilt the long grooves just off vertical, following the
                # fold to the right of the crown in the front panorama.
                u=x+.23*t-.113*y+.056*sin(4.02*t)+.044*f(x*4,y*3,t*4)
                flutes=abs(f(u*5.412,y*3.03,t*.715))
                bulk=f(u*1.636+.461,y*1.841,t*.612)
                chips=abs(f(u*14,y*8.123,t*5.241))
                q=f(x*22,y*18,t*17)
                ridge=1.+.18*bulk-.187*flutes+.043*chips+.019*q
                v.append((x+w*xx*(ridge-1.),y+d*yy*(ridge-1.),
                          t+h*r*(bias*xx+.067*bulk+.021*chips+.014*q)))
            if j:faces.extend(bridge(n,True,(j-1)*n))
        faces.extend([tuple(reversed(range(n))),tuple(range(n*(rings-1),len(v)))])
        mesh(v,faces,tone,True)
    flush('磊园 · 路缘')
    with place('磊园 · 折皱景石',-78.177,-45.227,2.358,.102) as root:
        root['参考']='P004f 从人行道看石顶、左侧缺口、右侧低台和底部隆起。岩性未鉴定。'
        outcrop(-.111,.154,-.057,1.281,.928,2.218,.093,-.033,.142,212,74)
        outcrop(-.937,.114,-.167,.896,.789,1.667,-.16,.43,.433,103,48)
        outcrop(-.264,-.914,-.04,.785,.593,.889,-.115,-.17,-.021,126,52)
        outcrop(1.127,-.23,-.192,.676,.76,1.247,-.044,-.106,-.191,112,48)
        outcrop(-.483,-.698,.394,.399,.416,1.297,-.086,.201,-.094,97,38)
        outcrop(.594,-.599,.064,.357,.427,1.284,.083,-.154,-.125,78,37)
        flush('磊园 · 石脊与凹槽')
        blob(0,.02,-.116,1.84,1.422,.143,'种植土',34,8,.064)

def notice():
    # P004f. Folded open-book silhouette with a pale double outline.
    # Partial inscription. Leave the indeterminate pictogram abstract.
    k='磊园 · 提示牌'
    mat(k,'224743',.516,.217)
    with place('磊园 · 草坪提示',-75.567,-38.724,2.311,.099):
        pole(0,0,-.041,.393,.021,k,12)
        def top(x):return .642+.053*(1.-(abs(x)/.228-1.)**2)
        def pts(w,z):return [(x,top(x)-z)for x in np.linspace(-w,w,25)]
        line=pts(.228,0)+pts(.228,.374)[::-1]
        # Winding of front loop in X,Z is clockwise toward +Y.
        n=len(line)
        mesh([(x,y,z)for y in (-.014,.016) for x,z in line],
             [tuple(reversed(range(n))),tuple(range(n,2*n))]+bridge(n),k)
        edge=pts(.203,.027)+pts(.203,.35)[::-1]
        path([(x,-.014,z)for x,z in edge+edge[:1]],.0041,'玉白',5)
        for x,z,b,w,h in [(-.083,.588,'温馨提示',.118,.026),
                          (0,.522,'已施农药',.171,.037),(0,.468,'禁止采摘食用',.249,.036)]:
            text(b,x,-.0144,z,w,h,'象牙',depth=.0008,bevel=.00014)
        path([(.036*cos(i/22*tau),-.014,.377+.036*sin(i/22*tau))for i in range(23)],.003,'玉白',6)
        rod((-.027,-.015,.406),(.029,-.015,.349),.0034,'玉白',7)

def garden():
    # Keep all choices local and preserve the rest of the planting plan.
    state=R.getstate()
    seed('磊园 · 路口')
    weathered()
    notice()
    understory.prep()
    understory.meadow(-78.13,-46.419,6.321,16.838,1.318,.099,'草',.998)
    # A separate surface utility cover and a short bollard at the parking edge.
    pole(-80.658,-42.815,.093,.014,.317,'铅灰',27)
    pole(-80.658,-42.815,.101,.014,.288,'铁艺',27)
    for j in range(-5,6):
        s=.039*j
        box(-80.658+s,-42.815,.115,.011,.359,.009,'铅灰')
    pole(-81.498,-46.532,.073,.796,.095,'拉丝钢',14)
    pole(-81.498,-46.532,.802,.074,.111,'银灰',14)
    pole(-81.498,-46.532,.835,.038,.082,'铁艺',14)
    flush('磊园 · 草坪检修口与短灯柱')
    R.setstate(state)
