"""The pressed and air-borne ginkgo motifs. Mesh coordinates in mm."""
from core import *
from materials import mat,new
from surfaces import ramp,noise,tint
PULP='银杏 · 柠黄扇叶'
EDGE='银杏 · 斑驳外缘'
STEM='银杏 · 叶柄'
LINES='银杏 · 二歧叶脉'
GROOVE='银杏 · 枯脉'
SCAR='银杏 · 锈斑'

def paint():
    if PULP in mats:return
    for k,h,r in [(STEM,'b67e2d',.49),(LINES,'ffcf43',.42),(GROOVE,'a66e29',.51),(SCAR,'713d21',.573)]:
        mat(k,h,r,grain=(2387,.271,.000038))
    for k,stops in ((PULP,[(.26,'98652b'),(.399,'e59911'),(.516,'f2b815'),(.587,'ffdc34'),(.779,'f8e66a')]),
            (EDGE,[(.27,'673118'),(.414,'a85922'),(.494,'e99112'),(.604,'f9c626'),(.729,'ffd042')])):
        a=mat(k,'f3b513',.493,coat=.077)
        nt=a.node_tree;wire=nt.links.new
        b=nt.nodes['Principled BSDF']
        # Object coordinates for a stable pigment pattern on moving leaves.
        geom=new(nt,'TexCoord',-1548,518)
        coord=geom.outputs['Object']
        broad=noise(nt,-1252,438,'缺水',coord,.097,5.926,.627,.461)
        base=ramp(nt,-971,496,'叶色',broad,stops)
        speck=noise(nt,-1264,51,'微粒',coord,5.576,4.922,.712,.27)
        freckles=ramp(nt,-969,66,'磨损',speck,[(.276,.49),(.471,.874),(.597,1.122),(.737,1.244)])
        col=tint(nt,-608,491,'叶片',base,freckles)
        wire(col,b.inputs[0])
        n=new(nt,'Bump',-437,77);n.inputs['Distance'].default_value=.000067;n.inputs['Strength'].default_value=.533
        wire(speck,n.inputs['Height']);wire(n.outputs[0],b.inputs['Normal'])
        tr=new(nt,'BsdfTranslucent',-162,-289,'透光')
        wire(col,tr.inputs['Color'])
        q=new(nt,'MixShader',379,247,'叶肉');q.inputs[0].default_value=.262
        wire(b.outputs[0],q.inputs[1]);wire(tr.outputs[0],q.inputs[2])
        nt.nodes['Material Output'].location=(673,149);wire(q.outputs[0],nt.nodes['Material Output'].inputs[0])

def blade(version=0,press=False,dense=True):
    paint()
    g=random.Random(4052+version)
    n,m=(120,25) if dense else (40,9)
    wave=g.uniform(-.1,.1)
    cuts=[(g.uniform(-.94,.96),g.uniform(.019,.145)) for j in range(13)]
    def rim(a):
        q=28.7+2.973*abs(a)+.773*sin(12*a)+.427*sin(33*a)+.429*cos(44*a)
        split=.496*max(0,1-abs(a+wave)*9.75)**2.4
        scar=max((w*max(0,1-abs(a-t)*44.) for t,w in cuts))
        return q*(1.-max(scar,split))
    def point(a,t):
        r=t*rim(a)
        w=a*(1.25+.196*t-.068*a)+.084*sin(4.27*t)
        x=r*sin(w);y=r*cos(w)
        z=(.347+1.158*a*a+.484*sin(5*a+2.37*t)+.321*sin(41*a)+.386*cos(16*a+6.938*t))
        z=t*z+(1-cos(t*4.12))*.836
        if press:z=z*.367+.17
        else:z+=1.57*sin(5.79*t+6.32*a)*t
        return V((x,y,z))
    v=[point(a,t)for a in np.linspace(-1.,1.,n+1) for t in np.linspace(.018,1.,m+1)]
    for edge in (False,True):
        faces=[]
        for j in range(n):
            for i in range(m):
                a=j*(m+1)+i
                if ((i>=m-1) or (i>=m-2 and sin(j*.63)>.429))==edge:
                    faces.append((a,a+1,a+m+2,a+m+1))
        mesh(v,faces,EDGE if edge else PULP,True)
    # Each major vein branches twice as it approaches the scalloped rim.
    if dense:
        def vein(a,b,t,s,r,level):
            z=V((0,0,.032))
            path([point(mix(a,b,q),mix(t,s,q))+z for q in np.linspace(0.,1.,6)],r,LINES if level<2 or g.random()>.241 else GROOVE,4)
            if level==2:return
            end=(.632 if not level else .994)+g.uniform(-.038,.002)
            for sign in (-1,1):vein(b,b+sign*.024/(1+level),s,end,r*.711,level+1)
        for a in np.linspace(-.954,.954,20):
            vein(.814*a,a,.022,g.uniform(.271,.458),.071,0)
        for j in range(51):
            a=g.uniform(-.992,.994);t=g.uniform(.279,.984)
            p=point(a,t);r=g.uniform(.036,.241)
            blob(p.x,p.y,p.z+.019,r,r*.68,.039,SCAR,n=6,rings=3)
    p=[(.473*sin(t*6.28)+5.48*t*t,-29.933*t,.27+.071*sin(t*9.27) if press else .362-4.362*t*t) for t in np.linspace(-.023,1.,17)]
    for j,(a,b) in enumerate(zip(p,p[1:])):rod(a,b,.374-j*.0061,STEM,8)
    return flush('银杏 · 第一条路线',origin=(0,0,0))
