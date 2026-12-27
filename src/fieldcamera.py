"""Macro blocking and map-to-ground registration. Pure Python."""
from math import sin,cos
Z=-8.5
JX,JY,JA=.141,.012,.087
MILLIMETRES_PER_METRE=.0879
def stage(points):
    return [(x*.001,y*.001,Z+z*.001)for x,y,z in points]
def book(p):
    x,y,z=p
    return (JX*1000+x*cos(JA)-y*sin(JA),JY*1000+x*sin(JA)+y*cos(JA),z)
def plan_xy(p):
    x,y=p
    return (58.356+MILLIMETRES_PER_METRE*(x+122.2),
            29.532+MILLIMETRES_PER_METRE*(y+143.))
def page_xyz(p):
    return (*plan_xy(p[:2]),6.84+MILLIMETRES_PER_METRE*(p[2]-10.94))

def shots(Take,overview):
    def micro(code,title,frames,lens,A,B,desc,ease,t=.035):
        return Take(code,title,frames,lens,t,stage(A),stage(B),desc,0.,ease)
    # At the cut, both camera centres and view vectors are related by
    # precisely the same uniform similarity as the drawn street plan.
    e,b=map(page_xyz,overview.at(0))
    a=[(82,2.81,31),(77,4.53,41),(70,3.673,54),e]
    v=[(71.73,39.39,6.836),(68.91,38.323,6.811),(63.762,36.484,6.831),b]
    route=micro('route','路线一 · 摇篮路',49,overview.lens,list(map(book,a)),list(map(book,v)),
                '沿手绘路线升高，校界与下一镜地面重合',.28,.284)
    entry=micro('letter','野簿 · 后来',127,47,
        [(182,-123,62),(190,-117,88),(197,-109,124),(201.7,-101,145),(205,-94,153),(208,-89,159)],
        [(185,-50,7.5),(190.4,-40,7.2),(197,-29.17,7.03),(199,-23.917,6.8),(199.92,-21.526,6.8),(200.707,-20.681,6.8)],
        '从银杏叶移焦到两行手记，缓缓抬高',.089,.867)
    return {s.code:s for s in (route,entry)}
