"""Short autumn grass at the winter-square camera. Build once in small patches."""
from core import *
from materials import mat,new
def blades(code):
    name='草尖 · '+code
    nt=mat(name,code,.624,spec=.145).node_tree;wire=nt.links.new
    bs=nt.nodes['Principled BSDF']
    bs.inputs['Sheen Weight'].default_value=.069
    out=nt.nodes['Material Output']
    for w in nt.nodes:w.location.x+=310
    nt.nodes['Material Output'].location.x+=421
    tr=new(nt,'BsdfTranslucent',398,-373,'透过叶片')
    tr.inputs[0].default_value=rgb(code)
    mix=new(nt,'MixShader',886,138,'草丛中的散射')
    mix.inputs[0].default_value=.234
    wire(bs.outputs[0],mix.inputs[1])
    wire(tr.outputs[0],mix.inputs[2])
    wire(mix.outputs[0],out.inputs[0])
    return name

tiles=[]
def tile(colors,r):
    u=r.uniform
    for j in range(256):
        x=u(-.5,.5);y=u(-.5,.5);t=u(.52,1.093)
        around=u(0,tau)
        tint=r.randrange(0,7)
        for i in range(5):
            a=around+2.4*i+u(-.372,.372)
            ca,sa=cos(a),sin(a)
            L=u(.041,.078)*t
            z=L*u(.43,1.068)
            d=L*u(.26,.79)
            wx=u(.0022,.0061)
            twist=u(-1.07,1.08);start=u(.0,.018)
            b=u(-.008,-.001)
            pts=[]
            for s,width in [(0,.401),(.42,.51),(.813,.269),(1.,.0171)]:
                q=start+d*s*s
                xx=x+ca*q+.007*s*s
                yy=y+sa*q
                h=b+z*s*(1.34-.34*s)
                m1=cos(a+twist*s)*wx*width
                m2=sin(a+twist*s)*wx*width
                pts.extend([(xx-m2,yy+m1,h),(xx+m2,yy-m1,h)])
            col=tint if r.random()<.545 else r.randrange(0,len(colors))
            mesh(pts,[(0,1,3,2),(2,3,5,4),(4,5,7,6)],colors[col],True)
    return flush('冬旭 · 短草',True)
def patch(x,y,z):
    if not tiles:
        colors=[blades(n)for n in ('68802d','606e2c','809640','869d34','40562a','797932','889448','ae963b','b79e60','66722c')]
        rng=random.Random(20351)
        tiles.extend(tile(colors,rng)for _ in range(7))
    r=random.Random('%g%g'%(x,y))
    w=1.647/4;d=1.82/4
    for i in range(4):
        for j in range(4):
            put(r.choice(tiles),(x+(i-1.5)*w,y+(j-1.5)*d,z),r.choice([0,pi]),(w,d,r.uniform(.77,1.062)))
