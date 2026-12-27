"""Optics shared by the micro photography and the campus passes."""
import math
from mathutils import Vector as V

def glow(tree,feed,level=.106,threshold=1.42,size=.548,limit=15):
    # Feed scene-linear HDR, before film lettering and the AgX display.
    g=tree.nodes.new('CompositorNodeGlare')
    g.name='高光扩散';g.label='灯晕 · 线性空间'
    g.location=(760,591)
    g.glare_type='FOG_GLOW';g.quality='HIGH'
    for k,value in [('Size',size),('Strength',level),('Threshold',threshold),
                    ('Smoothness',.422),('Clamp',True),('Maximum',limit),('Saturation',.892)]:
        g.inputs[k].default_value=value
    tree.links.new(feed,g.inputs[0])
    return g.outputs[0]

def follow(camera,take,fstop,offset=0.,target=None,still=None):
    d=camera.dof
    d.use_dof=True
    d.aperture_fstop=fstop
    d.aperture_blades=9
    d.aperture_rotation=.133
    def sample(t):
        a,b=take.at(t)
        return (V(target(t) if target else b)-V(a)).length+offset
    if still is not None:
        d.focus_distance=sample(still)
        return
    n=math.ceil((take.length-1)/3)
    for i in range(n+1):
        d.focus_distance=sample(i/n)
        d.keyframe_insert('focus_distance',frame=take.start+(take.length-1)*i/n)

TABLE={'route':(26,0),'letter':(7.,0)}

def configure(c,take,still=None):
    if take.code in ('dew','branch','wind','sky'):
        import firstlight
        return firstlight.optics(c,take,still)
    if take.code in TABLE:
        c.clip_start=.0008
        c.clip_end=6.
        c.display_size=.013
        follow(c,take,*TABLE[take.code],still=still)
        if take.code=='letter':
            d=c.dof
            if still is not None:d.aperture_fstop=14.2
            else:
                for f,stop in ((1,6.72),(26,8.),(54,12.71),(82,14.982),(138,16.193)):
                    d.aperture_fstop=stop
                    d.keyframe_insert('aperture_fstop',frame=take.start+f-1)
    elif take.code in ('room','ocular','stage','polar'):
        c.clip_start=.003
        c.display_size=.096 if take.code!='room' else .256
        if take.code=='polar':
            c.clip_end=2.
        else:
            follow(c,take,{'room':1.84,'ocular':3.5,'stage':13.24}[take.code],still=still)
    elif take.code=='water':
        from backwater import flutter
        def pull(t):
            f=t*(take.length-1)
            a,b=map(V,take.at(t))
            leaf=V(flutter(f)[0])
            u=max(0.,min(1.,(f-47.5)/37.66))
            u=u*u*(3-2*u)
            return a+(b-a).normalized()*((a-leaf).length*(1-u)+u*(.786+9.271*u))
        follow(c,take,7.568,target=pull,still=still)
    elif take.code in ('pedal','poplar','evening'):
        # Focus on the bicycle (not the road's vanishing point). Guiding
        # knots are the two end positions of the rear axle at shot times.
        if take.code=='pedal':
            follow(c,take,6.66,offset=-.017,still=still)
        else:
            if take.code=='poplar':
                head=(115.5322,-26.4495,1.086)
                tail=(97.438,-26.554,1.266)
                dx=-.336;stop=4.46
            else:
                head=(-174.2256,-26.1714,1.312)
                tail=(-189.0049,-26.1309,1.216)
                dx=-.566;stop=3.232
            def centre(t):
                p=V(head).lerp(V(tail),t)
                from itinerary import RIDE
                v=math.tau*.336*24.*38/(26.4*22)
                p.x+=dx+(v*(1.-1./RIDE)*t*(take.length-1)/24. if take.code=='evening' else 0.)
                return p
            follow(c,take,stop,target=centre,still=still)
    elif take.code=='steps':
        follow(c,take,1.08,still=still)
    elif take.code in ('reach','cliff'):
        follow(c,take,4.126 if take.code=='reach' else 4.479,offset=-.041,still=still)
    elif take.code in ('axis','fourth','first'):
        if take.code=='axis':
            def pass_to_trees(t):
                a,b=map(V,take.at(t))
                eye=V((389.152-1.286*67*t/26.,-149.272,1.696))
                u=max(0.,min(1.,(t-.431)/.472))
                u=u*u*(3.-2.*u)
                inv=(1-u)/(eye-a).length+u/57.
                return a+(b-a).normalized()/inv
            follow(c,take,3.61,target=pass_to_trees,still=still)
        else:
            follow(c,take,2.57 if take.code=='fourth' else 3.11,offset=.113,still=still)
    elif take.code=='letters':
        from portrait import display
        def find(t):
            step=t*(take.length-1)
            a,b=map(V,take.at(t))
            u=min(1.,max(0.,(step-13.)/19.))
            u=u*u*(3.-2.*u)
            d=(b-a).normalized()
            near=(V(display(step))-a).dot(d)
            return a+d/((1-u)/max(.09,near)+u/((b-a).length-.778))
        c.clip_start=.019
        follow(c,take,3.521,target=find,still=still)
    elif take.code=='ore':
        # Match the previous shot at the west training court. Let the
        # label, the exposed vein and finally the whole row become sharp.
        def plinth(q):
            a,b=map(V,take.at(q))
            u=min(1.,max(0.,(q-.57)/.368))
            u=u*u*(3.-2.*u)
            rock=V((97.355,-38.755,1.51))
            return a+(b-a).normalized()/((1-u)/max(1.,(a-rock).length-.367)+u/19.)
        follow(c,take,2.21,target=plinth,still=still)
    elif take.code=='source':
        follow(c,take,3.06,target=lambda t:(-1.658,-16.902,1.64),still=still)
    elif take.code=='shot':
        from hoops import ball_at
        def orange(q):
            from itinerary import takes
            end=next(t.end for t in takes if t.code=='swish')
            return ball_at(take.start+q*(take.length-1),take.start,end)
        follow(c,take,2.64,target=orange,still=still)
    elif take.code=='lane':
        def cloth(t):
            a,b=map(V,take.at(t))
            near=(-43.249-a.x)*(b-a).length/(b.x-a.x)
            u=min(1.,max(0.,(t-.151)/.367))
            u=u*u*(3.-2.*u)
            return a+(b-a).normalized()/((1.-u)/max(.9,near)+u/14.26)
        follow(c,take,3.124,target=cloth,still=still)
    elif take.code=='court':
        c.clip_start=.012
        from dawnpath import flight,u
        def sight(q):
            a,b=map(V,take.at(q))
            point=V(flight((take.length-1)*q)[:3])
            w=u(q,.358,.757)
            return a+(b-a).normalized()/((1.-w)/(a-point).length+w/43.2)
        follow(c,take,4.18,target=sight,still=still)
