"""Picture cut. Camera speed is specified in path units, not metres.
A continuous integral of the specified speed is used as a clock. Positive
speed knots give a monotone mapping with continuous acceleration. A rider
or walking student keeps moving on the original, physical clock.
"""
from dataclasses import replace
from math import sin,tau

# Entries are pairs of (fraction of screen time, relative speed).
# Use a short acceleration when looking up from the shoes, a long
# deceleration when reaching the horizon above the climbing wall.
SPEED={
 'inscribed':((0,.41),(.185,.88),(.49,1.31),(.756,1.04),(1,.17)),
 'crest':((0,.39),(.276,.87),(.596,1.23),(.823,.82),(1,.068)),
 'fourth':((0,.13),(.216,1.15),(.436,1.04),(.671,.995),(1,.997)),
 'facade':((0,.66),(.339,1.12),(.64,1.25),(.864,.52),(1,.087)),
 'lab':((0,.312),(.309,.95),(.601,1.14),(.826,1.),(1,.593)),
 'ocular':((0,.68),(.26,1.09),(.583,1.21),(.813,.82),(1,.184)),
 'dome':((0,.63),(.311,1.276),(.592,1.078),(.787,.57),(1,.177)),
 'south':((0,.678),(.43,1.18),(.82,.96),(1,.76)),
 'derrick':((0,.76),(.298,1.09),(.623,.923),(1,.231)),
 'poplar':((0,.354),(.158,1.102),(.345,1.066),(.601,1.),(1,1.)),
 'fossil':((0,.341),(.377,1.09),(.705,1.063),(1,.637)),
 'annals':((0,.71),(.45,1.031),(.81,1.04),(1,.45)),
 'coast':((0,.433),(.293,1.132),(.671,1.027),(.867,.796),(1,.62)),
 'nineteen':((0,.685),(.282,1.),(.618,.995),(1,.185)),
 'lane':((0,.176),(.221,.594),(.483,1.033),(.812,1.),(1,.61)),
 'life':((0,.523),(.236,1.162),(.546,1.053),(.787,.654),(1,.16)),
 'boots':((0,.339),(.24,.867),(.558,.988),(.86,.596),(1,.129)),
 'family':((0,.557),(.287,1.122),(.571,1.057),(.859,.754),(1,.31)),
 'stones':((0,.321),(.436,1.007),(.738,.96),(1,.29)),
 'vault':((0,.244),(.287,1.005),(.778,.917),(1,.292)),
 'summit':((0,.872),(.278,1.179),(.457,1.26),(.634,.766),(.875,.303),(1,.113)),
 'fields':((0,.936),(.362,1.247),(.781,.672),(1,.165)),
 'whole':((0,.784),(.278,1.172),(.587,1.141),(.868,.614),(1,.071)),
}
def integral(knots,t):
    if t<0:return t*knots[0][1]
    out=0.
    for (a,v),(b,w) in zip(knots,knots[1:]):
        if t<b:
            h=(t-a)/(b-a)
            return out+(b-a)*h*(v+(w-v)*h*h*(1-h*.5))
        out+=(b-a)*(v+w)*.5
    return out+(t-1.)*knots[-1][1]

def clock(k,t,ease):
    if k not in SPEED:return t-ease*sin(t*tau)/tau
    knots=SPEED[k]
    return integral(knots,t)/integral(knots,1.)

def inverse(k,u,ease):
    a=0.;b=1.
    for i in range(38):
        t=(a+b)*.5
        if clock(k,t,ease)<u:a=t
        else:b=t
    return t

def aim(take,t,spline):
    k=take.code
    if k in ('dew','branch','wind','sky'):
        import firstlight
        return firstlight.at(take.start+(take.length-1)*t)
    if k=='gates':
        import southflight
        return southflight.at(t*(take.length-1))
    q=clock(k,t,take.ease)
    if k=='fourth':
        # Follow the two walkers at their actual speed. Change the timing
        # of the reveal from ankle to shoulder, not the walking speed.
        def level(points):
            return spline(points,t)[:2]+(spline(points,q)[2],)
        return level(take.A),level(take.B)
    a,b=spline(take.A,q),spline(take.B,q)
    if k=='poplar':
        # Change the arc relative to the moving bicycle.
        dx=(q-t)*(take.length-1)*tau*.336*38/(26.4*22)
        return (a[0]+dx,*a[1:]),(b[0]+dx,*b[1:])
    return a,b

# The list retains stable shooting numbers for the production log only.
# The delivered markers, sheet, edit and mix are gap-free.
OMIT={28,29,31,44,50,51,52,53,56,58,60,63,66,*range(68,77),78}
# Population from the small views moves into the wide shot of the same
# courtyard. Exclude groups belonging to streets not in the cut.
CAST={'yard':'dome','tunnel':'dome','corner':'south','office':'annals',
      'sea':'coast','smallgate':'coast','parcel':'coast','flue':'coast',
      'seventeen':'life','dorm':'life','heart':'letters',
      'homewest':'family','drift':'family'}
SKIP={'north','clinic','school','housing','bend','westgate','grove'}

def finish(source):
    out=[]
    for i,take in enumerate(source,1):
        if i in OMIT:continue
        kw=dict(start=out[-1].end+1 if out else 1)
        for k,v in ADJUST.get(take.code,{}).items():kw[k]=v
        t=replace(take,**kw)
        out.append(t)
    return out

ADJUST={
 'dome':dict(title='教十三楼 · 求真路一带',length=137,lens=20.887,
     A=[(282.989,87.782,11.521),(271.957,70.115,22.042),(258.988,44.269,38.684),(249.623,20.998,53.632),(241.141,4.842,63.551)],
     B=[(201.112,89.537,26.13),(201.981,89.182,26.714),(192.587,91.198,25.934),(175.717,97.48,23.553),(155.218,103.333,22.138)],
     move='从淼园上空绕过圆窗和挑廊，望向科研楼及探工楼一带'),
 'bamboo':dict(length=56),
 'south':dict(length=49),
 'derrick':dict(length=104,lens=20.156,
     A=[(312.455,-247.61,13.842),(315.573,-251.92,17.538),(319.244,-259.411,21.912),(322.957,-268.109,25.946),(326.027,-279.598,32.34)],
     B=[(299.786,-211.846,14.979),(297.536,-210.316,14.211),(293.94,-214.025,13.361),(285.862,-219.63,12.935),(269.794,-222.692,11.226)]),
 'test':dict(length=42),
 'annals':dict(length=67,title='校史馆 · 中北路',lens=20.882,
     A=[(8.513,42.136,1.74),(8.711,36.153,2.571),(9.105,30.294,4.127),(9.858,24.754,5.781)],
     B=[(32.142,24.538,7.96),(33.638,23.276,8.27),(37.165,21.486,9.391),(41.592,19.902,10.973)],
     move='沿中北路从校史馆题字转到树冠，金叶后切入摇篮石'),
 'coast':dict(title='成府路与教学区北沿',length=117,lens=26.616,sun=.302,
     A=[(431.712,202.032,19.337),(421.216,190.237,26.423),(412.712,165.417,46.263),(407.724,133.551,65.112),(409.627,102.449,77.851)],
     B=[(358.727,161.835,18.475),(344.642,151.261,20.826),(306.981,127.474,21.287),(253.759,96.872,21.838),(184.68,60.638,20.846)],
     move='在海业楼玻璃外升高，从道路折入教学区，沿树冠看到西山'),
 'life':dict(title='学生生活区 · 红砖宿舍群',length=109,lens=22.261,
     A=[(10.492,100.557,9.243),(9.68,97.248,15.217),(6.471,87.967,27.86),(.798,73.542,41.18),(-9.362,52.873,54.377)],
     B=[(-25.117,91.652,9.205),(-29.602,87.925,10.468),(-42.608,74.51,14.414),(-66.992,58.742,18.655),(-111.59,36.184,23.456)],
     move='沿宿舍山墙升起，越过红砖楼的屋顶找到夏日广场'),
 'family':dict(title='家属区 · 红瓦长街',length=125,lens=27.349,
     A=[(-29.766,-152.642,14.602),(-40.148,-154.883,19.0195),(-55.613,-162.461,29.987),(-74.476,-174.612,44.4465),(-95.106,-186.465,59.319)],
     B=[(-65.647,-121.983,17.693),(-90.624,-122.146,18.147),(-134.615,-115.142,19.912),(-199.654,-109.751,22.761),(-258.392,-107.548,25.672)],
     move='沿南侧阳台跟上屋脊，西斜的阳光映出红瓦，街巷尽头露出体育馆和西山'),
 'vault':dict(length=77,A=[(-68.334,-31.727,39.769),(-71.807,-28.673,33.425),(-73.37,-26.154,31.184)],
     B=[(-148.17,-73.833,12.306),(-150.461,-68.744,13.538),(-150.31,-62.411,12.819)],move='从弧面反光转向近处的树冠'),
 'summit':dict(length=93),
 'evening':dict(B=[(-168.8086,-28.0054,1.428),(-171.48,-27.8779,1.387),(-174.157,-27.501,1.27),(-177.191,-27.22,1.054),(-179.373,-27.022,1.017)]),
}

# South entrance and athletics. Join on the last running stride.
SPEED['gates']=((0, 0.684), (0.333, 0.978), (0.638, 1.194), (0.823, 1.106), (1, 0.51))
import southflight
ADJUST['gates']=dict(lens=20.157,length=southflight.LENGTH,title='南门 · 越过校园',
    A=[(10.84, -285.75, 5.71), (10.96, -279.24, 4.62), (11.846, -272.01, 3.325), (12.094, -265.91, 2.834), (12.574, -259.51, 4.928), (14.024, -253.017, 10.707), (17.48, -247.603, 17.882)],
    B=[(12.956975, -248.810612, 0.64163), (13.553873, -242.331033, 0.31932), (15.795749, -235.221422, 0.809081), (19.077214, -229.574966, 2.469127), (25.948088, -225.011685, 5.464674), (35.647526, -222.993291, 9.436914), (44.813731, -222.665736, 14.442449)],
    move='从地大南路穿入南门，沿西操场飞向图书馆，环过教学区，随余晖俯冲回到攀岩场')
SPEED['fields']=((0, 0.488), (0.211, 0.998), (0.455, 1.258), (0.704, 1.184), (0.839, 0.894), (1, 0.216))
ADJUST['fields']=dict(lens=23.52,
    A=[(99.069, -192.546, 9.155), (127.802, -204.442, 14.271), (160.057, -222.718, 23.46), (194.381, -247.98, 37.229), (236.804, -278.905, 57.779), (273.312, -313.485, 81.47), (303.56, -348.758, 106.882)],
    B=[(79.681521, -161.032103, 8.192583), (106.489838, -174.196476, 12.078627), (136.719991, -194.005912, 19.791039), (169.20805, -220.863168, 31.841836), (210.601808, -252.781349, 50.345369), (246.309678, -288.189257, 72.648532), (276.05241, -324.012648, 97.320039)],
    move='接跑道升势，从球场上空退过灯架，东西操场次第亮起，晚霞映出西山')
