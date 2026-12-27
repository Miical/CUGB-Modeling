"""Small moving groups staged along the school route.

The view changes at a cut. Every participant has a complete action through
both shutter intervals. Within each action the advance is the actual length
of two steps, scaled with the stature and the period of the character.
Coordinates are in the campus metre frame, not observations of real people.
"""
from core import *
import core as C
import people as P,upstairs as U
from life import cadence
from traffic import fcurve
from itinerary import takes
from finishing import CAST,SKIP
shots={t.code:t for t in takes}
shots.update({k:shots[v] for k,v in CAST.items()})
members=[]
NICK='实习簿'
BLUE='同行者'
TICK=26
STEPS=7
LENGTH=STEPS*TICK
def cast_window(ob,start,last):
    # Keep out-of-scene movement off screen and out of secondary rays.
    # The viewport remains independently selectable at the relevant time.
    for prop in ('hide_render','hide_viewport'):
        fcurve(ob,prop,0,[(start-1.,1.),(start-.47,0.),(last+.47,1.)],'CONSTANT')
    ob['入镜帧']=start;ob['离镜帧']=last
    ob.animation_data.action.name=ob.name+' · 排演'

def interval(key):
    if isinstance(key,str):return shots[key].start,shots[key].end
    return shots[key[0]].start,shots[key[1]].end

def group(scene_id,label):
    global scene_start,scene_end,place_name
    if scene_id in SKIP:
        scene_start=scene_end=None
        return
    scene_start,scene_end=interval(scene_id);place_name=label
    collection('12 · 师生/路上的同学/'+label)

def scale_for(i,ratio=1.):
    return ratio*1.286*cadence[i][0]/(P.stride(i)*TICK)

def smooth(t,a,b):
    u=clamp((t-a)/(b-a))
    return u*u*(3.-2.*u)
def turn(q,yaw,pitch):
    h=q['head']
    tail=h.inverted()@q['fall']
    m=P._frame(h.translation,P._rz(yaw)@h.to_3x3()@P._rx(pitch))
    q['head']=m;q['fall']=m@tail

class Arriving(U.Student):
    def at(self,t):
        # Seven strides. Look to one's left at a classmate and then ahead.
        t=t%1*STEPS/4
        q=U.pose('walk',4*t+.247)
        u=smooth(t,.124,.344)*smooth(t,.782,.593)
        see=smooth(t,1.187,1.509)*smooth(t,1.748,1.597)
        turn(q,.858*u-.291*see,-.038*u+.041*sin(t*tau*5)*u+.053*smooth(t,.636,.892)*smooth(t,1.,.884)+.231*see)
        q['smile']=.066+.719*u
        q['blink']=exp(-((t-.183)/.019)**2)+exp(-((t-.75)/.021)**2)
        return self.at_pose(q)


class Reply(P._Suit):
    def __init__(self):
        P.init()
        super().__init__(3,'walk')
        self.trousers();self.torso();self.carry()
        self.props();self.head();self.prepare()
    def at(self,t):
        # The blue hoodie turns first. Share the movement through the chest,
        # then flex the near elbow and respond with a nod. Feet stay planted.
        t=t%1.*STEPS/4
        q=P._kinematics(3,'walk',(4*t+.722)%1.)
        u=smooth(t,.027,.249)*smooth(t,.668,.479)
        centre=q['chest'].translation
        m=P._frame(centre,P._rz(-.38*u))@P._frame(-centre)
        for k in list(q):
            if k in ('chest','pack','head','fall') or isinstance(k,tuple) and k[0] in ('arm','forearm','hand','elbow'):q[k]=m@q[k]
        see=smooth(t,1.286,1.624)*smooth(t,1.749,1.622)
        turn(q,-1.174*u-.163*see,-.095*u-.123*exp(-((t-.437)/.035)**2)+.187*see)
        w=smooth(t,.175,.295)*smooth(t,.594,.497)
        b=q['elbow',1]
        center=b.translation
        pivot=P._frame(center,P._rz(-.623*u)@P._rx(1.096*w)@P._rz(.623*u))@P._frame(-center)
        for k in ('forearm','hand'):q[k,1]=pivot@q[k,1]
        q['elbow',1]=P._frame(center,P._half(q['arm',1].to_3x3(),q['forearm',1].to_3x3()))
        return self.at_pose(q)
companion=None
def answer():
    global companion
    if companion:return companion
    suit=Reply()
    C.verts[:]=suit.at(-1/190)
    companion=flush('秋日 · 浅蓝同行',True)
    P._bake(companion,suit,LENGTH,((1-shots["fourth"].start+26)/LENGTH)%1.,n=190)
    companion['双步距离 (m)']=P.stride(3);companion['双步帧数']=TICK
    return companion

lead=None
def actor():
    global lead
    if lead:return lead
    suit=Arriving()
    C.verts[:]=suit.at(-1/206)
    lead=flush('秋日 · 携簿回眸',True)
    P._bake(lead,suit,LENGTH,((1-shots["fourth"].start+26)/LENGTH)%1.,n=206)
    lead['双步距离 (m)']=P.stride(1)
    lead['双步帧数']=TICK
    lead['动作']='七个步态周期，侧望同行人，眨眼后抬头。'
    return lead

def walk(x,y,z,heading,style,color=0,sc=1.,*,ref=None,hair=None):
    # XY is the position at ref (defaults to the first exposed frame).
    if scene_start is None:return
    if ref is None:ref=scene_start
    if style==NICK:
        assert sc==1.
        geo=actor()
    elif style==BLUE:
        geo=answer();sc=P.stride(1)/P.stride(3)
    else:
        i=style%12
        geo=P.prototype(i,'walk',*cadence[i])
    speed=geo['双步距离 (m)']*sc/geo['双步帧数']
    vel=(-sin(heading)*speed,cos(heading)*speed,0.)
    A=(x,y,z)
    label=NICK if style==NICK else '同行'
    key=place_name+' · '+label+' %03d'%(len(members)+1)
    ob=put(geo,A,heading,sc,key)
    if style!=NICK:P.recolor(ob,color,hair=hair)
    for j in range(3):
        fcurve(ob,'location',j,[(t,A[j]+vel[j]*(t-ref)) for t in (scene_start-1,scene_end+1)])
    cast_window(ob,scene_start,scene_end)
    ob['速度 (m/s)']=round(speed*24,5)
    members.append(ob)
    return ob

W=pi*.5;E=-W;N=0.;S=pi
def gate():
    group(('threshold','axis'),'入校')
    # On the raised granite landing, between both sets of two steps.
    walk(389.152,-149.272,.286,W,NICK,ref=shots['axis'].start)
    walk(389.329,-150.372,.286,W,BLUE,4,ref=shots['axis'].start)
    # Reverse direction on the left. A staggered group seen beyond the gate.
    walk(384.514,-152.513,.286,E,0,2,.971)
    walk(383.395,-151.605,.286,E,5,6,.981)
    walk(396.1,-147.823,.286,W,10,3,.993)

def faculty():
    group('fourth','教四楼前')
    walk(215.743,-20.099,.098,W,NICK)
    walk(215.023,-21.177,.098,W,BLUE,4)
    group('first','求真路上')
    walk(248.032,121.157,.023,W,NICK)
    walk(247.312,120.079,.023,W,BLUE,4)

def build():
    gate()
    faculty()
    approaching()
    interludes()
    procession()
    log('上学路上',len(members))

def level(z,data):
    for x,y,heading,k,color,*scale in data:
        walk(x,y,z,heading,k,color,*scale)

def approaching():
    group(('threshold','axis'),'冬旭 · 内环')
    level(.023,[
        (379.21,-150.172,W,9,2,.976),(378.92,-148.975,W,6,7,.972),
        (364.19,-147.467,W,4,6,.987),(365.05,-146.375,W,5,3),
        (358.02,-152.814,E,10,0,.984),(358.393,-154.113,E,7,2),
        (367.63,-152.311,E,8,5,.956),(370.73,-143.267,W,0,3,.971),
        (375.53,-145.733,W,1,6),(380.173,-156.657,W,2,4),
        (362.01,-142.946,W,11,7),(363.183,-141.773,W,7,2),
        (371.92,-160.556,W,4,0),(372.279,-161.776,W,9,2),
        (360.66,-149.064,W,3,3,.977),(360.537,-150.24,W,8,4,.994)])
    # Reverse angle across the square after the pair has cleared the steps.
    group('daybreak','晨光 · 回望校门')
    level(.023,[(379.413,-149.19,W,NICK,0),(379.672,-150.371,W,BLUE,4),
        (375.684,-152.191,E,0,2),(374.7,-153.57,E,3,4),
        (366.154,-148.437,W,9,2),(365.842,-147.283,W,6,7),
        (355.061,-147.072,W,4,6),(356.086,-145.889,W,5,3),
        (365.621,-152.881,E,10,0),(367.164,-154.142,E,7,2),
        (354.881,-150.715,E,8,5),(354.382,-149.472,E,0,3),
        (368.773,-155.417,W,9,4),(367.842,-156.38,W,2,7)])
    group(('court','square'),'冬旭 · 向阳面')
    level(.023,[
        (308.483,-142.443,S,9,4),
        (312.023,-155.731,N,7,6),(310.953,-156.209,N,10,2),
        (308.112,-158.232,S,2,0),(309.652,-159.256,S,11,6,.983)])
    group('wings','过逸夫楼')
    level(.133,[
        (331.817,-63.289,W,1,3),(331.911,-64.479,W,6,2,.953),
        (322.114,-66.311,E,8,0),(323.194,-62.134,N,7,6)])
    group('fourth','早课 · 窗前')
    level(.098,[(205.126,-19.835,E,2,7),(201.732,-20.222,E,7,6)])
    group(('first','lab'),'早课 · 结伴')
    level(.023,[
        (217.453,117.242,E,6,3),(216.988,118.41,E,1,2),
        (228.38,120.504,W,4,7,.967),(227.93,121.663,W,3,6),
        (223.357,121.429,W,0,7),(234.868,117.868,E,11,2,.971),
        (181.662,121.08,W,4,7),(182.124,122.195,W,5,3),(166.974,117.879,E,8,3)])
    group('lab','早课 · 门外')
    level(.122,[
        (175.562,129.796,N,6,5),(174.437,129.339,N,1,6),
        (173.464,125.096,E,0,0,.961),(177.307,125.474,E,11,7)])

def interludes():
    # The camera finds them where the two footpaths converge beyond the
    # water. Walk in the opposite direction on the far edge of the channel.
    group('water','淼园转弯')
    level(.149,[(282.846,91.497,W,6,5,.973),(282.239,90.319,W,9,3,.999),
        (284.631,93.309,W+.219,10,4,.963)])
    group('bamboo','晶园穿林')
    walk(261.568,-89.644,.183,S,NICK)
    group(('shot','swish'),'东场 · 轮换下场')
    # The next team crosses the north sideline. Keep both freethrow
    # areas, bin pads, hoop bases and the trajectory of the ball clear.
    level(.172,[(200.451,-47.196,W,8,6,.979),(199.968,-48.284,W,4,3,.959),
        (190.739,-54.745,N,10,0,1.01),(189.268,-54.283,N,2,4,.978),
        (175.379,-47.19,E,3,4),(176.017,-48.287,E,6,7,.961)])
    # Day and evening use different levels of the building. These are
    # ancillary walks on the landings, separate from the stair performance.
    group('library','秋时广场 · 日间')
    level(3.439,[(129.477,1.241,E,10,4),(128.731,2.193,E,3,7),
                 (143.743,4.927,W,2,6,.979),(144.134,6.106,W,0,5,.946)])
    level(.139,[(133.901,-10.674,W,7,6,.979),(138.317,-12.439,E,4,4),
                (138.789,-13.598,E,8,2,.946)])
    group('reading','秋时广场 · 灯下')
    level(3.439,[(133.435,5.912,W,11,1),(142.729,3.168,E,10,3,.972)])
    level(3.439,[(134.734,.653,N,6,1,.96)])
    level(3.439,[(130.317,1.152,E,2,6,.979)])
    group('lane','红砖宿舍 · 归来')
    level(.127,[(-37.234,83.836,W,10,5,.953),(-36.96,82.693,W,5,3,.951),
                (-34.036,81.629,E,6,2),(-23.336,83.873,E,8,4),(-22.752,82.811,E,0,0,.953)])
    group('summer','夏日广场 · 课间')
    level(.669,[(-150.987,40.976,E,6,4,.978),(-151.338,39.775,E,7,2),
                (-140.774,51.337,W,1,0),(-138.743,35.973,N,9,6,.948),
                (-139.926,35.423,N,8,7),(-132.428,58.549,S,11,2,.971),
                (-130.671,45.265,W,3,1,.967),(-131.351,44.124,W,4,2)])
    group('dining','地大餐饮中心 · 到门口')
    level(.147,[(-187.512,86.633,E,0,3),(-188.373,87.708,E,1,5,.96),
        (-178.516,89.158,W,6,2,.972),(-178.073,87.973,W,7,7),(-196.701,85.126,E,11,0)])
    # Leave a gap at the centre between the two streams crossing the
    # avenue. The side view of the notebook marks the way to the dorms.
    group('ginkgo','午后 · 过街')
    level(.023,[(12.719,118.79,E,BLUE,0),(13.215,117.661,E,NICK,0),
        (21.61,120.915,W,9,3,.951),(22.428,122.119,W,2,6,.99),
        (22.198,133.408,N,3,5),(22.219,145.772,S,7,3,.991),
        (9.365,139.878,S,6,0,.992),(9.391,151.4,N,1,2)])
    level(.123,[(29.151,138.332,N,10,5,.964),(26.577,137.283,N,5,4,.967)])
    group('source','午后 · 摇篮石')
    level(.098,[(3.527,18.451,N,7,5),(3.429,22.618,N,4,2)])
    group('north','午后 · 取餐')
    level(.023,[(22.655,162.626,N,4,6),(22.96,158.744,N,3,5),
        (9.675,166.384,S,9,1,.936),(10.863,165.586,S,8,4,.961)])
    group('nineteen','午后 · 进合院')
    level(.124,[(87.24,131.137,-.438,BLUE,0),(88.382,130.891,-.438,NICK,0),
                (74.488,138.261,E,4,4),(75.624,137.229,E,6,2,.959),(81.88,135.491,S,0,3)])

# Class changes and neighbourhood walks. Start XY, ground, heading,
# style, palette offset and stature. All rows are students on foot.
# The velocities follow their mesh stride in walk(), in metres per frame.
def procession():
    group(('court', 'square'),'冬旭广场 · 门前')
    walk(310.1577,-143.0744,0.023,N,7,0,0.951734)
    walk(311.4532,-162.4432,0.023,S,11,6,0.976)
    walk(312.741,-162.3394,0.023,S,1,2,1.013)
    walk(307.4818,-130.0866,0.023,S,9,4,0.976)
    walk(308.756,-129.5847,0.023,S,4,5,0.948)
    walk(309.0747,-111.7415,0.023,S,4,7,0.976)
    group(('crest', 'wings'),'经过博物馆')
    walk(345.3093,-89.2418,0.148,W,3,6,0.976)
    walk(368.4763,-81.3242,0.131,E,8,3,0.976)
    walk(369.1239,-79.7603,0.131,E,9,2,1.013)
    walk(314.8951,-74.8269,0.098,E,9,4,0.976)
    walk(314.7562,-73.5588,0.098,E,1,2,0.948)
    group('sunroad','雨过 · 晨课')
    walk(240.5296,-23.7,0.023,E,3,6,0.991)
    walk(240.6278,-25.2282,0.023,E,8,1,1.013)
    walk(254.4179,-31.2,0.023,W,7,2,0.976)
    walk(291.8708,-24.0,0.023,E,1,4,0.976)
    walk(275.6054,-31.0,0.023,W,0,3,0.976)
    walk(306.1063,-31.0,0.023,W,2,5,0.976)
    walk(306.3081,-32.4039,0.098,W,4,6,0.948)
    walk(245.7901,-21.5177,0.098,E,5,0,0.976)
    walk(245.7236,-20.2513,0.098,E,1,2,0.948)
    walk(318.2189,-30.0,0.023,W,8,3,0.976)
    group('brick','教三楼 · 门前')
    walk(325.3235,-24.5,0.023,W,7,2,0.976)
    walk(325.2361,-25.788,0.023,W,1,0,1.013)
    walk(335.6736,-23.5,0.023,E,4,7,0.976)
    walk(335.8432,-22.1871,0.023,E,5,6,1.013)
    walk(354.0404,-20.4,0.098,W,9,4,0.976)
    walk(354.2673,-21.8882,0.023,W,3,1,0.948)
    walk(332.2145,-19.0,0.098,W,8,3,0.976)
    walk(356.1075,-22.3708,0.023,E,0,3,0.976)
    walk(356.153,-20.8782,0.098,E,3,4,1.013)
    walk(369.7536,-18.3246,0.137,W,6,1,0.976)
    walk(369.6318,-19.6575,0.137,W,2,3,1.013)
    group(('rain', 'academy'),'教二楼 · 过水光')
    walk(279.0507,18.0,0.128,E,0,3,0.976)
    walk(279.3231,19.4967,0.023,E,3,4,1.013)
    walk(296.5339,22.6847,0.117,W,4,7,0.976)
    walk(295.9748,21.2093,0.023,W,5,6,1.013)
    walk(272.7927,19.0898,0.023,E,1,4,0.976)
    group('redhall','教四楼 · 走在树下')
    walk(242.6767,-21.6527,0.098,W,3,6,0.976)
    walk(242.5539,-23.0378,0.023,W,1,2,1.013)
    walk(227.079,-19.6302,0.098,E,6,1,0.976)
    walk(214.4794,-23.7,0.023,W,4,7,0.976)
    walk(214.4446,-25.0216,0.023,W,11,4,1.013)
    walk(199.8395,-24.0,0.023,E,9,4,0.976)
    walk(196.9168,-19.3632,0.098,W,5,0,0.976)
    walk(224.4207,-29.386,0.023,W,1,4,0.976)
    group(('first', 'facade', 'lab'),'求真路 · 去上课')
    walk(198.7814,118.58,0.023,E,4,7,0.976)
    walk(178.6418,116.38,0.023,W,10,5,0.976)
    walk(270.1793,120.0422,0.023,W,8,3,0.976)
    walk(270.3832,118.719,0.023,W,6,7,0.948)
    walk(279.0098,117.8684,0.023,E,7,2,0.976)
    walk(279.1734,119.1422,0.023,E,11,4,1.013)
    walk(177.3743,119.4228,0.023,E,11,6,0.976)
    walk(158.8249,117.7983,0.023,W,6,7,0.948)
    walk(140.2477,117.93,0.023,W,3,6,0.976)
    group(('dome', 'yard'),'地调楼 · 午前')
    walk(188.4672,65.6334,0.118,E,2,5,0.976)
    walk(187.9274,67.0436,0.118,E,5,6,1.013)
    walk(179.8519,87.3076,0.023,S,4,7,0.976)
    walk(181.3447,86.7108,0.023,S,9,2,1.013)
    walk(181.5753,68.8111,0.023,N,10,5,0.976)
    walk(92.2283,82.7609,0.1203,N,3,6,0.976)
    walk(98.8303,81.8456,0.119,S,1,4,0.976)
    walk(109.8982,75.7746,0.156,E,11,6,0.976)
    walk(117.0611,83.8207,0.113,W,7,2,0.976)
    # Longer courtyard views use complete crossings. Start clear of
    # tree pits, parked vehicles and opposing walkers for the full take.
    group('tunnel','小白楼 · 返程')
    walk(135.9148,127.0,0.122,W,4,7,0.976)
    walk(134.8096,125.7398,0.122,W,2,3,1.013)
    group(('corner', 'south'),'地大南路 · 院内外')
    walk(385.6841,-269.1168,0.023,W,3,6,0.976)
    walk(371.3047,-267.5284,0.023,E,4,7,0.976)
    walk(357.6772,-243.9853,0.123,E,2,5,0.976)
    walk(357.7235,-242.7214,0.123,E,5,6,1.013)
    walk(348.8242,-259.7409,0.112,N,10,5,0.976)
    walk(347.4338,-259.0803,0.112,N,1,2,1.013)
    group(('derrick', 'test'),'钻塔下')
    walk(307.9757,-233.4981,0.124,W,3,6,0.976)
    walk(303.7438,-222.6939,0.023,E,1,4,0.976)
    walk(303.8801,-221.243,0.023,E,3,5,0.948)
    walk(278.0898,-220.3096,0.098,S,0,3,0.976)
    group(('pedal', 'poplar'),'摇篮路 · 追光')
    walk(105.455,-33.3202,0.098,W,1,4,0.976)
    walk(77.2661,-31.0,0.023,E,7,2,0.976)
    walk(77.4401,-29.4497,0.023,E,11,4,1.013)
    walk(59.0208,-23.9025,0.023,W,6,1,0.976)
    group('steps','秋时广场 · 上课前')
    walk(118.9018,-12.3297,0.129,E,3,6,0.976)
    walk(150.7991,-5.8543,0.148,E,4,7,0.976)
    group(('office', 'annals'),'中北路 · 访校')
    walk(18.2642,47.0895,0.023,S,4,7,0.976)
    walk(22.0715,32.3975,0.023,N,2,5,0.976)
    walk(21.1117,14.3249,0.023,N,11,6,0.976)
    walk(17.0515,11.9724,0.023,S,1,4,0.976)
    walk(18.379,11.9955,0.023,S,8,1,0.948)
    walk(24.2474,14.9215,0.117,S,6,1,0.976)
    walk(22.0336,-1.9861,0.098,N,9,4,0.976)
    walk(13.354,21.202,0.023,N,3,6,0.976)
    walk(23.3299,22.01,0.098,N,7,2,0.976)
    walk(23.2766,36.7803,0.098,S,0,3,0.976)
    walk(12.8128,32.2737,0.023,N,8,3,0.976)
    walk(11.5482,32.5703,0.023,N,2,4,1.013)
    group('source','中北路 · 午休')
    walk(7.2708,10.116,0.023,N,3,6,0.976)
    walk(19.026,27.0478,0.023,S,7,2,0.976)
    walk(20.3661,27.0009,0.023,S,11,4,1.013)
    walk(9.2262,0.3736,0.023,S,0,3,0.976)
    walk(11.5784,31.1628,0.023,N,5,0,0.976)
    walk(10.1521,30.9862,0.023,N,8,1,0.948)
    walk(10.7506,46.3378,0.023,N,1,4,0.976)
    group('coast','东北角 · 院中')
    walk(350.9625,90.5712,0.106,E,0,3,0.976)
    walk(334.477,110.5368,0.098,S,10,5,0.976)
    walk(335.9771,109.974,0.023,S,11,4,1.013)
    group('sea','海业楼 · 北面')
    walk(342.2499,193.0,0.023,W,4,7,0.976)
    walk(365.4726,190.1197,0.098,E,6,1,0.976)
    walk(365.4981,191.6904,0.023,E,11,4,1.013)
    walk(353.4286,192.3422,0.023,W,7,2,0.976)
    walk(372.7949,196.2379,0.023,W,10,5,0.976)
    walk(381.8959,190.4081,0.098,E,5,0,0.976)
    walk(367.7602,188.3632,0.126,W,3,6,0.976)
    walk(349.9222,189.614,0.098,E,4,7,0.976)
    walk(393.1263,189.3102,0.098,E,2,5,0.976)
    walk(394.2626,191.4491,0.023,E,11,4,0.948)
    group(('smallgate', 'parcel'),'东北门 · 收件')
    walk(228.4266,172.1991,0.023,N,8,3,0.976)
    walk(227.1187,172.1914,0.023,N,11,4,0.957677)
    walk(230.8078,164.0006,0.023,S,3,6,0.976)
    walk(232.7397,152.7778,0.023,S,4,7,0.976)
    walk(228.835,189.1426,0.026,S,4,7,0.976)
    walk(215.7318,191.0,0.0985,E,10,5,0.976)
    walk(236.2447,192.6637,0.023,W,9,4,0.976)
    walk(231.41,182.5515,0.026,S,6,1,0.976)
    walk(228.5707,184.6727,0.026,S,3,4,0.948)
    walk(230.0,178.8621,0.026,N,7,2,0.976)
    group('flue','中北路 · 转弯')
    walk(21.167,90.5965,0.023,N,0,3,0.976)
    walk(15.0857,91.0339,0.023,S,4,7,0.976)
    walk(16.5629,90.7803,0.023,S,9,2,1.013)
    walk(22.2335,104.7762,0.023,N,1,4,0.976)
    walk(20.9615,104.733,0.023,N,11,6,0.948)
    walk(35.4236,118.3111,0.023,E,5,0,0.976)
    walk(36.6928,118.5291,0.023,E,10,3,0.948)
    walk(46.6973,116.5564,0.0261,W,2,5,0.976)
    walk(46.7158,115.0164,0.122,W,8,1,0.948)
    walk(16.1815,70.445,0.023,N,7,2,0.976)
    walk(14.8509,70.5508,0.023,N,1,5,1.013)
    group('nineteen','学十九楼 · 走到楼下')
    walk(70.8192,128.8837,0.124,N,3,6,0.976)
    walk(69.5271,128.9647,0.124,N,4,5,0.979936)
    walk(90.3094,126.963,0.121,S,0,3,0.976)
    walk(91.6319,126.9152,0.121,S,7,0,1.013)
    group('north','中北门 · 过街')
    walk(14.023,185.4856,0.023,N,4,7,0.976)
    walk(18.2841,178.1214,0.023,S,9,4,0.976)
    walk(22.9104,190.4075,0.023,W,7,2,0.976)
    walk(6.0633,191.1101,0.0985,E,2,5,0.976)
    walk(18.6908,161.4716,0.023,N,6,1,0.976)
    walk(17.4044,161.556,0.023,N,1,2,1.013)
    walk(11.4465,190.9412,0.023,E,3,6,0.976)
    walk(9.5285,180.7771,0.023,N,8,3,0.976)
    walk(12.8329,192.3359,0.023,W,0,3,0.976)
    group('seventeen','学十七楼 · 楼下')
    walk(11.2328,97.274,0.023,N,5,0,0.976)
    walk(17.8292,125.7388,0.023,S,7,2,0.976)
    walk(19.2257,125.7098,0.023,S,3,4,0.969934)
    walk(9.1697,138.2747,0.023,S,4,7,0.976)
    walk(11.2104,137.6853,0.023,S,2,3,1.013)
    walk(8.0885,110.315,0.023,N,11,6,0.976)
    walk(5.0859,117.6667,0.098,W,1,4,0.976)
    walk(5.1308,116.1414,0.023,W,8,1,0.948)
    walk(17.0,105.7995,0.023,N,9,4,0.976)
    walk(15.5451,105.4916,0.023,N,3,3,0.948)
    group('life','学生区 · 红砖')
    walk(-49.362,82.0,0.127,W,6,1,0.976)
    group('dorm','学生区 · 夏日广场')
    walk(-79.0694,14.1818,0.023,S,3,6,0.976)
    walk(-78.0,55.7278,0.023,S,0,3,0.976)
    walk(-76.5129,55.7158,0.023,S,10,6,0.991287)
    walk(-165.2404,45.1835,0.133,S,2,5,0.976)
    walk(-162.3034,45.7282,0.133,S,4,0,0.948)
    group('heart','鑫园 · 草坪')
    walk(-70.6888,106.649,0.131,N,7,2,0.976)
    walk(-72.1671,106.7622,0.131,N,2,3,1.013)
    walk(-80.9628,96.2776,0.143,W,6,1,0.976)
    walk(-74.0,113.4481,0.131,S,8,3,0.976)
    walk(-133.3258,95.0,0.143,W,10,5,0.976)
    walk(-133.4728,93.4495,0.1448,W,11,4,1.013)
    walk(-107.5815,97.0,0.1443,E,4,7,0.976)
    walk(-107.444,98.5218,0.153,E,8,1,1.013)
    group('clinic','校医院 · 路口')
    walk(-223.7507,99.2536,0.1448,W,1,4,0.976)
    walk(-223.7259,97.88,0.1445,W,7,0,0.948)
    walk(-220.1239,109.8197,0.139,N,4,7,0.976)
    walk(-246.0362,88.0918,0.129,E,9,4,0.976)
    walk(-246.2911,89.6409,0.132,E,6,7,0.948)
    walk(-267.8924,88.0,0.129,E,0,3,0.976)
    walk(-267.8294,89.362,0.132,E,4,5,1.013)
    walk(-234.1289,123.2724,0.127,W,7,2,0.976)
    walk(-234.1169,121.8215,0.127,W,3,4,0.969934)
    group('school','摇篮路西 · 等放学')
    walk(-358.4595,-30.563,0.023,W,1,4,0.976)
    walk(-371.5531,-22.802,0.023,E,10,5,0.976)
    walk(-331.7384,-25.0,0.023,W,11,6,0.976)
    walk(-331.7113,-26.3913,0.023,W,4,5,0.948)
    walk(-333.1751,-30.0,0.023,E,2,5,0.976)
    group('housing','教学楼 · 西街')
    walk(-380.7558,33.3901,0.137,E,9,4,0.976)
    walk(-381.3258,34.8381,0.137,E,11,6,0.948)
    walk(-396.6888,39.6907,0.023,N,3,6,0.976)
    walk(-400.9079,28.5321,0.023,S,6,1,0.976)
    walk(-399.3754,28.4388,0.023,S,1,2,1.013)
    walk(-396.2699,18.201,0.098,N,1,4,0.976)
    walk(-406.0,89.4948,0.023,S,8,3,0.976)
    group('bend','西北门 · 归家')
    walk(-400.4989,173.4219,0.023,N,6,1,0.976)
    walk(-401.8664,172.9579,0.023,N,7,0,0.951734)
    walk(-405.7145,184.0637,0.026,S,4,7,0.976)
    walk(-394.9414,191.0,0.023,E,1,4,0.976)
    walk(-394.9797,192.5302,0.023,E,8,1,0.948)
    walk(-384.1198,191.8039,0.023,W,5,0,0.976)
    walk(-400.5561,158.8668,0.023,E,9,4,0.976)
    walk(-411.9312,192.0,0.023,E,2,5,0.976)
    group('westgate','西门 · 值班岗亭')
    walk(-650.79,-25.8354,0.023,N,9,4,0.976)
    walk(-649.0,-21.0329,0.023,S,7,2,0.976)
    walk(-651.6642,-36.6354,0.023,N,0,3,0.976)
    walk(-653.1458,-36.4643,0.023,N,11,4,1.013)
    group('homewest','西院 · 院树')
    walk(-586.7585,-95.4628,0.036,S,1,4,0.976)
    walk(-596.6684,-112.6532,0.098,N,4,7,0.976)
    walk(-565.5853,-87.8215,0.036,N,8,3,0.976)
    walk(-596.6684,-109.8032,0.098,N,11,4,0.957677)
    walk(-588.5321,-56.0197,0.098,E,0,3,0.976)
    group('drift','眷楼 · 树下')
    walk(-212.0203,-150.0,0.023,E,4,7,0.976)
    walk(-211.901,-148.6891,0.023,E,9,2,1.013)
    walk(-194.903,-150.0,0.023,W,0,3,0.976)
    walk(-180.8487,-152.4525,0.098,E,3,6,0.976)
    walk(-161.0479,-148.0,0.023,W,11,6,0.976)
    walk(-161.0082,-149.4393,0.023,W,7,0,0.948)
    walk(-141.0073,-150.0,0.023,W,6,1,0.976)
    group('grove','磊园 · 门外')
    walk(-30.0,-80.8965,0.1537,N,1,4,0.976)
    walk(-31.5008,-81.0623,0.1537,N,7,0,0.948)
    walk(-34.327,-78.152,0.1535,W,3,6,0.976)
    walk(-41.9927,-81.0,0.102,E,6,1,0.976)
    walk(-28.6879,-89.0563,0.1537,N,8,3,0.976)
    walk(-30.2111,-88.797,0.1537,N,9,2,1.013)
    group('gates','南门 · 操场外')
    walk(11.1011,-259.1506,0.023,N,7,2,0.976)
    walk(9.7284,-258.9334,0.023,N,9,3,1.013)
    walk(15.0111,-262.1755,0.023,S,1,4,0.976)
    walk(13.0,-247.6846,0.023,S,6,1,0.976)
    walk(14.5363,-247.7264,0.023,S,11,4,1.013)
    walk(4.4715,-255.3014,0.023,E,4,7,0.976)
    walk(20.3064,-267.5041,0.098,E,3,6,0.976)
    walk(20.2576,-266.2135,0.098,E,10,3,0.948)
    walk(14.1996,-238.7581,0.023,N,8,3,0.976)
