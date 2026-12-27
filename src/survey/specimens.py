"""P064–077. Joint pose fits and neighbor check. No image files required."""
# Fit the surveyed support planes and recurring display plaques.
import numpy as np
from scipy.optimize import least_squares
# P, red stone front top (x y)(x y), base y y, far left or right corner x, y,
# plaque front edges left x y and right x y, top left/right x y, lower hem y,
# perceived silhouette (y screen left right), from base up.
measures=[
(64,(285,324,507,315,371,359),(268,262),(140,225,224,224,146,180,225,180,326),[(291,284,452),(267,278,474),(247,262,481),(222,265,486),(188,255,488),(166,253,482),(140,265,460),(114,268,450),(83,285,427),(64,309,407),(57,380,394)]),
(65,(249,343,495,343,395,394),(258,271),(103,230,198,230,115,182,204,182,345),[(303,338,397),(295,338,399),(282,321,394),(268,319,390),(250,318,393),(236,328,394),(219,330,400),(194,323,403),(174,310,402),(153,311,404),(145,315,384),(138,341,366)]),
(66,(250,323,470,312,370,355),(239,262),(107,225,193,225,113,181,195,181,332),[(292,282,382),(280,263,389),(267,263,389),(241,269,380),(215,277,387),(192,283,384),(163,298,383),(140,297,379),(116,307,372),(98,318,366),(90,324,351),(79,332,339)]),
(67,(222,330,461,336,380,387),None,(100,219,185,220,113,176,196,176,327),[(310,263,414),(299,262,414),(284,252,413),(265,252,412),(242,256,410),(227,256,409),(211,261,406),(185,273,404),(167,278,401),(151,288,394),(148,327,384)]),
(68,(238,319,466,325,365,371),None,(119,214,202,215,131,172,211,173,317),[(292,247,435),(283,220,450),(269,219,459),(242,221,460),(210,217,464),(182,214,462),(156,212,462),(145,214,455),(134,271,421),(115,285,412),(108,388,403)]),
(69,(194,348,436,331,402,380),(193,274),(34,239,136,236,44,189,140,188,358),[(313,248,355),(306,232,372),(287,224,374),(274,229,376),(258,234,362),(243,246,346),(230,260,325),(216,274,303),(205,284,290)]),
(70,(220,349,482,357,403,411),(254,274),(91,234,183,235,109,188,195,189,350),[(320,304,374),(304,297,388),(281,289,390),(263,286,389),(248,290,389),(235,287,389),(221,291,388),(205,300,388),(193,306,381),(185,314,355),(181,318,326)]),
(71,(225,383,475,345,449,399),(185,291),(7,256,133,247,15,197,131,191,398),[(330,247,349),(322,227,377),(307,215,386),(293,215,400),(276,216,405),(264,228,402),(247,260,392),(234,276,378),(224,296,349),(217,306,320)]),
(72,(215,368,469,338,428,389),(191,284),(28,255,140,248,35,199,140,195,384),[(310,217,354),(300,208,385),(282,208,392),(268,211,390),(248,215,384),(231,235,384),(216,246,378),(194,261,372),(180,275,365),(174,305,338)]),
(73,(195,350,440,324,404,373),None,(24,237,128,232,32,184,130,181,361),[(327,190,353),(309,164,394),(285,154,415),(258,138,443),(231,144,455),(210,150,465),(192,161,457),(163,192,439),(151,202,429),(140,250,370),(134,275,301)]),
(74,(212,359,469,343,414,394),(211,277),(43,243,151,240,54,188,154,187,371),[(310,245,371),(303,234,396),(289,232,399),(270,236,400),(251,240,395),(239,244,395),(217,266,391),(199,281,383),(190,287,343),(183,323,331)]),
(75,(200,351,447,332,405,381),None,(38,236,140,233,47,185,142,183,359),[(306,222,353),(299,201,380),(279,195,395),(259,193,402),(240,204,403),(234,209,389),(221,221,343),(212,225,278),(204,234,265),(201,246,256)]),
(76,(219,333,456,329,383,379),(234,265),(81,220,175,221,94,174,182,176,334),[(297,250,382),(287,247,395),(268,254,394),(245,264,390),(225,276,389),(208,286,382),(190,298,380),(176,309,373),(167,321,330)]),
(77,(170,564,463,536,630,594),(165,481),(-1,462,68,459,-1,413,74,412,583),[(520,208,365),(504,198,369),(466,196,394),(428,205,407),(382,211,409),(347,211,405),(302,210,416),(263,213,407),(224,218,391),(189,219,363),(158,222,336),(137,225,318),(129,226,263),(111,236,251)]),
]

from math import *
import json
from pathlib import Path
L=535
def init(i,f):
 x,y,X,Y,b,B=f
 h=120 if i!=77 else 339
 z=1.64
 def p(x,y):return (x-300)*z/(y-h),535*z/(y-h)
 a,d=p(x,b);A,D=p(X,B);t=atan2(D-d,A-a)
 return ( (A+a)/2*cos(t)+(D+d)/2*sin(t), (D+d)/2*cos(t)-(A+a)/2*sin(t),z,t,0.,0.,0.,0.)
def R(t):return np.array([[cos(t),-sin(t)],[sin(t),cos(t)]])
def dims(k):return (1.5,1.5,.31) if k!=77 else (1.8,1.8,.36)
def project(local,k,parameters):
 x,y,H,t,f,b,dx,dy=parameters
 v,u,h=local.T
 U=np.array([v+x,u+y]).T@R(t).T
 a,d=U.T;z=h-H
 q,w=np.array([d,z]).T.dot(R(f).T).T
 px,py=np.array([L*a/q,-L*w/q]).T.dot(R(b).T).T
 return np.stack([px+300,py+(120 if k!=77 else 339)],1)
def cost(parameters,out=False):
 # W, z lip, z crown, delta along y in top lean, foot,dx,dy
 W,H,T,lean,B,DX,DY=parameters[:7]
 l=[(W-.6)/.02,(B-.02)/.019,(H-.78)/.097,(T-1.04)/.084,(lean-.24)/.075]
 for (k,F,rear,board,s),param in zip(measures,parameters[7:].reshape(-1,8)):
    x,y,h,t,f,b,dx,dy=param
    l.extend([(h-1.631)/.025,f/.008,b/.0065,dx/.077,dy/.162])
    x0,y0,x1,y1,b0,b1=F
    w,d,z=dims(k)
    P=[(-w/2,0,z),(w/2,0,z),(-w/2,0,0),(w/2,0,0)]
    l.extend(((project(np.array(P),k,param)-np.array([[x0,y0],[x1,y1],[x0,b0],[x1,b1]]))/1.15).ravel())
    if rear:l.extend((project(np.array([(-w/2,d,z)]),k,param)[0]-np.array(rear))/2.32)
    X=DX+dx-w/2;Y=DY+dy
    Q=[(X-W/2,Y,H),(X+W/2,Y,H),(X-W/2,Y+lean,T),(X+W/2,Y+lean,T),(X,Y,B)]
    p=project(np.array(Q),k,param).ravel()
    qr=p[[0,1,2,3,4,5,6,7,9]]
    l.extend((qr-np.array(board))[np.array(board)>=0]/np.array([1.45]*8+[4.47])[np.array(board)>=0])
    if out:
        qr[np.array(board)<0]=-1
        print(k,'cam',' '.join('%.3f'%v for v in param[:3]), 'rotation', ' '.join('%.2f'%degrees(v) for v in param[3:6]),'board',round(X,3),round(Y,3),'dif',np.round(qr-np.array(board),1))
 return l
def unproject(X,Y,pose,horizon,depth=None,Z=None):
 x,y,H,t,f,b,dx,dy=pose
 vx,vz=R(-b)@np.array([X-300,Y-horizon])
 d,z=R(-f)@np.array([L,-vz])
 u,v=R(-t)@np.array([vx,d])
 fac=(depth+y)/v if depth is not None else (Z-H)/z
 return np.array([x-u*fac,y-v*fac,H+z*fac])
def solution(params):
 out={};W,H,T,lean,B,DX,DY=params[:7]
 for (k,F,rear,board,s),param in zip(measures,params[7:].reshape(-1,8)):
    x,y,cam,t,f,b,dx,dy=param
    w,d,z=dims(k)
    horizon=120 if k!=77 else 339
    depth=[1.27,.672,.899,1.22,1.325,.901,.747,1.09,1.207,1.299,.994,1.192,1.04,1.21][k-64]
    point=lambda P,**kv:unproject((P[1]+P[2])*.5,P[0],param,horizon,**kv)
    # The foot of the exposed stone sits on the horizontal red base.
    # The far side of each stone is hidden. Recess the centerline at
    # most 12 cm from the center of its support.
    front=point(s[0],Z=z)
    center=d*.5+np.clip(-front[1]+depth*.412-d*.5,-.143,.136)
    crownh=point(s[-1],depth=center)[2]-z
    body=[]
    for Y,i,j in s:
        left=unproject(i,Y,param,horizon,center)
        right=unproject(j,Y,param,horizon,center)
        body.append([Y,*[round(i,5)for i in [left[0],right[0]]]])
    basey,peaky=s[0][0],s[-1][0]
    # Account for foreshortening of the top surface on low rocks
    # and the limited view along the depth axis.
    hh=crownh-([.018,.067,.02,.085,.057,.085,.051,.053,.047,.074,.074,.065,.043,.038][k-64])
    rows=[]
    for Y,left,right in body:
        t0=(Y-basey)/(peaky-basey)
        scale=.967 if k not in [67,71,73] else .943
        width=(left-right)*scale
        midpoint=(left+right)*.5
        rows.append([round(t0,5),round(midpoint,5),round(width,5)])
    out[str(k)]=dict(w=w,z=z,x=round(w*.5-DX-dx,4),y=round(d*.5-DY-dy,4),h=round(hh,5),d=depth,center=round(d*.5-center,4),rings=rows)
 return out
angles=[-18,-31,-19,-33,-39,-20,-28,-29,-16,-10,-19,-13,-27,-10]
def pr(i,s,forward=False):
    # Aim 72 degrees either side of the fitted viewing direction
    x,y,H,t,f,b,dx,dy=params[i]
    return (angles[i-64]-degrees(t)-s*72,-4.86,40,555,218)
def lines(k,q,pixel):
    angle,pitch,fd,W,H=q
    h=L
    x,y,Hc,t,f,b,dx,dy=params[k]
    d=W*.5/tan(radians(fd*.5));rx,up=pixel[0]-W*.5,H*.5-pixel[1]
    d,r=R(radians(pitch))@np.array([d,up])
    phi=radians(angle-angles[k-64])
    d,u=R(phi)@np.array([d,rx])
    X,A=R(-b)@np.array([u,-r])
    D,z=R(-f)@np.array([d,-A])
    C,B=R(-t)@np.array([X,D])
    return np.array([[x,y+dims(k)[1]/2,Hc],[-C,-B,z]])
def plane(k,q,pix,y):
 loc,ray=lines(k,q,pix)
 return (loc+ray*((y-loc[1])/ray[1]))[::2]
# side views of next base; a is far front, b is near front, c near back
# West views are mirrored.
seq=[64,65,66,67,68,69,70,71,72,75,73,74,76,77]
picks={64:[(199,221,302,109),None],65:[(222,242,331,110),(183,199,275,119)],66:[(192,211,291,104),(230,248,326,120)],67:[(214,231,306,102),(0,0,263,114)],68:[(0,0,327,105),None],69:[(188,206,289,107),(202,217,292,119)],70:[(181,197,279,105),(202,218,296,121)],71:[(180,198,286,105),(153,164,247,119)],72:[(155,173,256,106),(200,215,288,119)],75:[(141,152,217,94),(203,215,289,114)],73:[(171,190,275,109),(184,192,251,104)],74:[(182,199,282,107),(190,206,281,114)],76:[None,(190,206,281,119)],77:[None,(208,224,293,113)]}
def packed(i,s,delta):
 t=seq.index(i)
 if t+s not in range(len(seq)):return None
 K=seq[t+s]; w,d,z=dims(K)
 loc,M=pr(i,s),params[i];X,Y,H,g,f,b,dx,dy=M
 tplus=1
 def inv(a,h,y):
    u=X-a*s;v=Y+dims(i)[1]/2-h
    vx,d=R(g)@np.array([u,v])
    d,z0=R(f)@np.array([d,y-H])
    x,r=R(b)@np.array([vx,-z0])
    angle,pitch,fd,W,H2=loc
    d,x=R(radians(angles[i-64]-angle))@np.array([d,x])
    d,z0=R(radians(-pitch))@np.array([d,-r])
    F=W*.5/tan(radians(fd*.5))/d
    return W*.5+x*F*s,H2*.5-z0*F
 a,b0=inv(delta+w/2,d/2,z)
 c,d0=inv(delta-w/2,d/2,z)
 e,f0=inv(delta-w/2,-d/2,z)
 return np.array([a,c,e,(b0+d0+f0)/3])
def cost1(i,d):
 out=[]
 for k,s,j in [(i,1,0),(seq[seq.index(i)+1],-1,1)]:
    if picks[k][j] is None:continue
    a=np.array(picks[k][j]);pr=packed(k,s,d)-a
    if a[0]:
        out.extend([pr[0]/25,pr[1]/25,(pr[2]-pr[1])/5,(pr[1]-pr[0])/3])
    out.extend([pr[2]/25,pr[3]/4])
 return out
# Sweep north to the opposite facade, pick eave/column extrema where unblocked.
# 西、东办公楼, 图书馆, 教4
land=[(55.23,-15.04),(87.83,-15.04),(107.4,10.53),(139.52,12.51),(171.65,10.53),
(184.23,-7.76),(198.61,-11.41),(235.29,-11.41),(249.68,-7.76)]
picks2=[
 {0:187,1:537,2:564},
 {1:386,2:466,3:626},
 {1:220,2:388,3:545},
 {1:57,2:313,3:465,4:642},
 {2:241,3:411,4:590},
 {2:148,3:325,4:498},
 {2:76,3:256,4:422,5:539},
 {3:181,4:340,5:465},
 {4:259,5:400,6:517},
 {4:183,5:243,6:373},
 {5:14,6:150,7:538,8:671},
 {6:9,7:448,8:551},
 {7:304,8:427},
 {7:113,8:254}]
def xvalues(k):
 xp,yp,*_=params[k]
 q=(angles[k-64]-degrees(params[k][3])+180,8,109,690,285)
 for j,x in picks2[seq.index(k)].items():
    X,Y=land[j]
    cy=-38.17-max(0,180-X)*.008
    L=plane(k,q,(x,112),Y-cy)[0]
    yield X-L
def res(w):
 a=[]
 for i,(k,x) in enumerate(zip(seq,w)):
    a.extend((ss[i]-x)/1.68)
    if i>0:
        d=x-w[i-1]
        a.extend(np.array(cost1(seq[i-1],d))*.6)
        a.append((d-(18 if k==73 else 14.15))/1.46)
 return a

if __name__=='__main__':
 import argparse
 args=argparse.ArgumentParser()
 args.add_argument('--output',help='将重算剖面另存为 JSON，默认只检查')
 ns=args.parse_args()
 x0=np.array([.6,.78,1.04,.237,.02,-.72,.51]+[i for k,F,*_ in measures for i in init(k,F)])
 opt=least_squares(cost,x0,loss='soft_l1',f_scale=2.)
 print('各台共用标牌（米）',opt.x[:7].round(4))
 params={k:q for k,q in zip(range(64,78),opt.x[7:].reshape(-1,8))}
 ss=[np.array(list(xvalues(k))) for k in seq]
 xs=least_squares(res,np.array([np.median(v)for v in ss]),loss='soft_l1',f_scale=.95).x
 profiles=solution(opt.x)
 data=Path(__file__).resolve().parents[2]/'data'
 placed=json.loads((data/'ores.json').read_text())
 import ast
 used=ast.literal_eval((data.parent/'src'/'minerals.py').read_text().split('rocks=')[1].split('def strata')[0])
 corner_errors=[]
 for k,F,rear,board,s in measures:
    w,d,z=dims(k)
    P=[(-w/2,0,z),(w/2,0,z),(-w/2,0,0),(w/2,0,0)]
    x0,y0,x1,y1,b0,b1=F
    delta=project(np.array(P),k,params[k])-np.array([[x0,y0],[x1,y1],[x0,b0],[x1,b1]])
    corner_errors.extend(np.linalg.norm(delta,axis=1))
 print('56 个石台正面控制点，幅宽 600 像素，拟合残差中位和最大值',np.round(np.percentile(corner_errors,[50,100]),2))
 print('P    X估计(m)   间距   与北侧校舍单点解之差(m)          台高   石体高')
 for (k,x,name,palette),b,c in zip(used,xs,np.diff(xs,prepend=xs[0])):
    pr=profiles[str(k)]
    print(k,round(b,3),round(c,2),np.round(b-ss[seq.index(k)],1),pr['z'],pr['h'],name)
    assert abs(b-x)<.02
    assert np.max(abs(np.array(pr['rings'])-np.array(placed[str(k)]['rings'])))<.001
 if ns.output:Path(ns.output).write_text(json.dumps(profiles,ensure_ascii=False,indent=1))
