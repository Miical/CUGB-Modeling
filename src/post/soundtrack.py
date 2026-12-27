"""去往山河的路 · 24 fps 音乐剪辑、环境层、近场动作。

All tracks are local original recordings generated for this film with Sound.
Placement is in seconds from the movie head or at one-based Blender frames.
Shapes are dB relative to the initial gain. Time in an envelope starts at zero
on that region. Sources keep their original pitch unless noted for foley.
"""
def score(s):
    m=s.music
    # A single high note inside the bead, a breath before it lets go,
    # then bowed strings as the branches move apart.
    m(.178,'Score',0.,7.069,16.3,(.06,1.34),
        [(0,6.1),(.78,5.5),(1.61,3.),(2.04,-2.9),(2.32,-2.6),(2.85,2.1),
          (4.29,1.62),(5.67,.12),(6.86,2.6)],'一叶。第一声琴音留在倒影中，落露后弓弦回应')
    m(5.896,'Score',7.308,44.04,10.9,(.66,1.82),
        [(0,1.),(1.08,1.2),(2.7,.55),(4.6,-1.72),(7.8,.7),(11.2,.24),(12.,-1.67),(14.,-2.48),(16.1,-1.53),(19.,1.9),
         (20.24,-4.64),(20.63,-4.34),(21.44,-2.67),(22.69,1.02),(24.7,-1.45),(26.9,-.17),(31.12,.72),(34.,1.1)],
        '树冠向两侧打开，长弓托起西山，越过学院路落在东门，弦乐随飞鸟上行')
    m(39.383,'Canopy',0.,29.292,5.35,(.54,1.34),
        [(0,6.),(3.02,4.6),(4.59,5.),(5.22,-3.33),(5.79,-3.09),(7.44,-.14),(11.9,-.96),(14.25,-2.1),(17.3,-3.46),(18.4,-2.54),(20.8,-.66),
         (23.,.36),(26.,.48)],'先听林间水滴，木管和拨弦引向教室')
    m(68.23,'Score',44.09,64.095,17.4,(.52,.35),
        [(0,2.7),(4.,6.),(7.4,5.8),(9.,4.7),(10.,5.1),(12.4,-.5),(17.8,-1.)],
        '显微镜前留白，泛音跨切银杏，水面起弦')
    # One musical breath between the wet garden and the bamboo.
    # The last low accent releases under the basketball player's crouch.
    m(86.37,'Structure',.0,3.825,14.1,(.67,.82),[(0,-.9),(1.72,1.14),(3.47,-.4)],
        '树后露出教十三楼，延续淼园的高音')
    m(89.18,'Structure',3.98,18.66,14.51,(.33,3.14),
        [(0,.58),(1.82,1.78),(4.28,-.35),(7.62,-1.41),(9.85,-3.88),(11.6,-5.82)],
        '竹径与钻塔，短弓收在投球前')
    m(100.636,'Score',64.017,116.24,10.45,(.55,1.91),
        [(0,-.72),(1.6,-1.3),(2.5,-3.5),(2.92,-3.),(3.98,.46),(5.85,-1.73),(7.,-2.5),(9.4,-3.65),
         (12.1,-1.68),(13.35,-.15),(16.8,-.73),(18.9,.3),(21.5,.7),(23.6,1.05),(28.28,.38),
         (29.03,-4.71),(30.28,-7.5),(32.31,-5.6),(35.42,-4.45),(39.45,-1.45),
         (41.92,.56),(48.,1.62),(51.,.86)],'入网后骑行，进图书馆，校史与野簿托起第一次全景')
    # The piano chord dies on the lawn. Hold the space for the phone shutter.
    m(151.604,'Halls',14.484,30.642,9.39,(1.903,2.991),
        [(0,-2.65),(.73,-1.31),(1.34,1.12),(2.266,2.41),(5.026,1.57),(7.026,-.55),
         (9.416,.73),(11.026,-.64),(11.876,-4.09),(12.536,-5.97),(13.076,-4.92),(15.026,-1.12)],
        '宿舍与藤架，弦乐逐渐退去，给同学合影留出空白')
    # Show the south gate, take off, then bring the score back to G
    # as the field and the wall take the place of the skyline.
    m(164.049,'Score',116.11,136.935,10.8,(.88,2.24),
        [(0,4.6),(4.,2.58),(7.,3.),(10.,5.35),(15.95,3.08),(18.,1.28),(20.5,-1.6)],
        '从合影的草坪越过红瓦，背后传来南路上的车声')
    m(182.335,'Arc',0.,19.29,6.71,(.334,.915),
        [(0,5.1),(1.6,5.1),(3.65,6.17),(6.,5.37),(7.43,3.85),(9.,1.66),
         (10.68,.56),(11.81,1.08),(13.77,.19),(15.04,-.89),(16.14,1.16),(18.14,1.49)],
        '南门起飞。越过树梢，长弓跟住弧线，最高处弦乐齐奏，琴音落在田径场上')
    m(199.779,'Score',134.84,179.5,10.8,(2.146,.53),
        [(0,.03),(1.27,.97),(3.27,-.4),(4.21,-.68),(5.72,-3.49),(7.49,-4.93),
         (9.4,-5.25),(11.25,-6.34),(11.92,-10.1),(12.41,-11.2),(13.37,-9.34),
         (16.21,-5.86),(18.88,-3.37),(20.94,-.25),(23.47,3.2),(29.60,3.25),
         (32.90,5.17),(36.30,4.3),(37.27,1.02),(40.77,1.37),(44.05,1.96)],
        '岩壁前留出放手、踏点与保护绳，翻过墙顶，乐句在跑道上伸开，晚灯、野簿与西山收束')

def landscape(s):
    b=s.placebed
    # Connected spaces breathe across the picture cuts. Below treetop level
    # the roadway gives way to individual footsteps and nearby leaves.
    b(0.,9.87,'Grove',8.08,-42.3,(.52,2.6),hp=124,lp=6210,width=.92,note='叶尖所闻，树冠中的微风')
    b(.14,8.93,'Morning',19.83,-41.3,(1.73,2.27),hp=281,lp=7500,width=1.08,
      shape=[(0,-4.5),(2.3,-2.1),(4.35,1.28),(6.83,-3.)],note='晨鸟从树后到远处')
    b(.13,13.61,'Wingwind',.16,-27.9,(.53,2.15),hp=42,lp=11620,width=1.26,
      shape=[(0,-7.),(1.86,-6.4),(2.31,-7.9),(2.76,-3.),(3.95,1.4),(5.23,1.7),(6.63,.18),(7.76,-.85),(9.62,-3.4),(12.,-1.)],
      pan=[(0,-.12),(2.81,.07),(5.24,-.083),(7.89,.042),(10.2,0.)],
      note='叶片回弹，穿出秋树，空气低声涌起，在长弓到来时散去')
    b(5.82,21.2,'City',.36,-35.6,(1.65,2.7),hp=46,lp=3470,
      shape=[(0,-4.),(5.,-1.8),(7.,1.8),(10.,0.),(14.8,-7.)],note='晨雾下的学院路')
    b(6.7,15.52,'Grove',1.8,-37.,(2.2,1.65),hp=97,width=1.27,note='飞过树冠')
    b(9.87,16.68,'Tyres',10.06,-35.8,(1.29,1.88),hp=89,lp=3650,pan=[(0,-.44),(4.98,0.),(6.7,.64)],note='门外湿路汽车掠过')
    b(13.42,26.28,'Campus',12.7,-33.8,(1.27,1.85),hp=108,lp=6100,
      shape=[(0,-3.9),(4.1,-.62),(7.55,2.4),(8.93,-2.1),(11.1,-3.)],note='跨过东门，广场人声')
    b(14.95,24.63,'Morning',.67,-37.34,(1.,2.),hp=280,lp=7000,note='树间晨鸟')
    b(21.65,33.31,'Grove',11.6,-36.5,(2.,1.4),hp=100,lp=7400,width=1.25,note='走入广场，风吹草坪')
    b(23.83,29.18,'Morning',25.35,-36.55,(1.2,1.4),hp=370,lp=9600,pan=-.26,note='草地，起飞前')
    b(28.2,37.65,'Campus',26.6,-39.7,(1.8,2.),hp=115,lp=2580,note='楼前人群渐远')
    b(30.7,40.21,'City',24.1,-37.45,(2.,1.8),hp=48,lp=1900,width=.93,note='逸夫实验楼外侧的远城')
    b(36.96,51.71,'Grove',.59,-35.1,(2.,1.36),hp=90,width=1.21,
      shape=[(0,-6.),(2.9,-2.),(4.6,1.1),(7.75,-1.65),(12.86,-4.)],note='雨后，树梢与风')
    b(38.77,45.6,'Morning',19.78,-36.3,(1.31,1.29),hp=350,lp=9350,pan=.32,note='摇篮路树影下')
    b(41.38,52.37,'Campus',14.84,-37.85,(1.3,1.12),hp=140,lp=4260,note='教学楼前人流')
    b(47.82,59.6,'City',1.07,-39.,(2.18,1.1),hp=67,lp=1890,note='屋顶的空气')
    b(50.9,68.91,'Campus',20.11,-33.82,(2.32,1.56),hp=122,lp=5480,
      shape=[(0,-3.),(3.57,1.),(6.1,.98),(9.58,-1.56),(12.7,-4.),(17.7,-9.)],note='课前的走廊和路人')
    b(55.98,69.25,'Grove',13.4,-37.,(1.8,1.32),hp=93,lp=7124,width=1.21,note='求真路，穿窗前')
    b(67.58,77.78,'Class',4.68,-36.4,(1.19,.85),hp=43,lp=11700,width=.82,
      shape=[(0,-.38),(2.,2.),(5.23,.7),(6.81,-2.15),(8.2,-3.)],note='偏光教室，空调与小动静')
    b(70.73,76.09,'Paper',2.97,-46.64,(.94,1.29),hp=153,lp=6210,pan=-.43,note='隔桌轻动纸面')
    b(75.46,88.86,'Brook',2.28,-46.62,(1.64,2.2),hp=164,lp=6180,width=1.14,
      shape=[(0,-7.),(1.48,-2.),(2.2,-5.),(3.39,-.77),(5.31,.54),(8.36,-.15),(13.,-6.4)],note='先闻淼园水声，叶落，见全貌')
    b(77.88,93.52,'Grove',5.42,-38.1,(1.28,1.67),hp=126,lp=9240,pan=-.23,note='水边到竹林的叶响')
    b(81.9,90.99,'Morning',.63,-38.89,(2.5,1.8),hp=410,lp=7800,note='淼园远树，教学区')
    b(85.94,93.73,'Campus',19.16,-36.18,(1.8,1.1),hp=190,lp=4340,note='课间人群')
    b(90.538,99.61,'Tyres',7.7,-38.56,(1.5,2.2),lp=2250,width=.92,
      shape=[(0,-4.),(1.81,1.76),(4.18,1.17),(6.04,-4.),(8.,-5.9)],note='地大南路，远车轮胎')
    b(93.1,103.94,'City',20.81,-39.,(2.1,2.4),hp=75,lp=2640,note='钻塔上空向场地')
    b(97.27,106.18,'Campus',23.2,-34.45,(1.5,1.69),hp=99,lp=4700,
      shape=[(0,-5.),(2.97,.84),(4.18,-3.8),(5.8,-2.2),(6.73,1.68),(8.,-.9)],note='球场边的同学')
    b(102.94,121.46,'Grove',10.77,-36.,(1.66,2.45),hp=77,lp=8860,width=1.22,
      shape=[(0,0.),(4.4,1.),(8.21,1.52),(11.2,-1.58),(15.,-3.)],note='金石坪到摇篮路的风')
    b(105.11,113.87,'Morning',20.03,-40.78,(1.4,1.65),hp=375,lp=8400,pan=.22,note='白杨枝上')
    b(110.33,122.8,'Campus',14.97,-34.5,(2.,1.6),hp=116,lp=5720,shape=[(0,-4.),(5.,1.8),(10.,-.47)],note='登阶的人声')
    b(121.18,125.93,'Class',5.11,-35.33,(.96,.64),lp=5950,width=1.08,roomname='atrium',note='借阅厅高处反射')
    b(121.45,125.88,'Campus',19.63,-41.6,(.87,1.27),hp=212,lp=1370,width=.58,roomname='atrium',note='书架背后的脚步')
    b(124.79,131.5,'Campus',27.02,-36.9,(1.33,.96),hp=136,lp=5570,note='校史馆到摇篮石')
    b(124.94,131.28,'Grove',1.17,-38.37,(1.2,1.73),hp=120,pan=.33,note='路口银杏')
    b(130.28,133.81,'Class',10.13,-39.2,(.85,.58),lp=4180,note='翻回路线')
    b(131.951,145.378,'City',.8,-36.62,(1.1,1.67),hp=44,lp=1970,width=1.22,
      shape=[(0,-2.),(2.29,1.64),(5.95,-1.57),(7.7,.9),(12.19,1.57)],note='鸟瞰与东北角车流')
    b(138.061,144.92,'Tyres',6.25,-37.56,(1.5,2.7),hp=62,lp=3270,pan=[(0,.45),(3.3,.15),(6.28,-.49)],note='沿成府路升高')
    b(142.154,153.826,'Campus',16.27,-35.3,(1.73,1.86),hp=126,lp=4860,note='街口与宿舍')
    b(142.038,150.35,'Grove',5.21,-35.24,(2.,1.29),hp=126,width=1.18,
      shape=[(0,-2.),(3.12,2.38),(5.,1.48),(7.,-.81)],note='中北路风里枝叶与衣袖')
    b(146.69,152.2,'City',22.,-40.2,(1.47,1.45),hp=62,lp=2210,note='合院后面的街道')
    b(148.56,161.67,'Grove',13.28,-36.91,(1.75,1.95),hp=96,width=1.05,note='楼间晾衣场')
    b(151.75,161.1,'Morning',17.8,-41.04,(1.36,1.5),hp=381,lp=6230,pan=-.4,note='树荫鸟声')
    b(156.38,166.1,'Campus',22.37,-32.91,(2.1,2.08),hp=108,lp=6630,
      shape=[(0,-1.56),(2.21,-.84),(4.47,1.2),(6.6,.13),(7.408,-2.91)],note='夏日广场到餐饮中心的人流')
    b(161.42,172.75,'Grove',6.84,-38.44,(1.66,1.89),hp=121,lp=7650,width=1.11,note='鑫园到会场')
    b(162.24,171.8,'Campus',4.3,-38.67,(1.64,1.98),hp=147,lp=3180,pan=-.24,
      shape=[(0,0.),(1.38,-2.43),(1.96,-3.51),(3.75,-.87),(7.23,.27)],note='拍照的同学')
    b(167.71,174.95,'Brook',12.42,-41.84,(1.06,2.24),hp=126,lp=4920,pan=-.37,note='春晖广场水边')
    b(169.76,178.69,'City',18.93,-36.77,(1.85,2.16),hp=58,lp=2540,
      shape=[(0,-3.4),(3.51,.71),(6.96,.51)],note='长街上空的城市')
    b(170.39,176.61,'Morning',1.09,-40.7,(1.59,2.37),hp=410,lp=6370,pan=.4,note='一排红瓦与树梢')
    b(172.79,181.84,'Grove',9.39,-36.72,(2.25,1.61),hp=96,width=1.17,note='老楼，磊园')
    b(174.753333,187.133333,'Campus',18.45,-35.86,(1.7,1.8),hp=126,lp=4110,
      shape=[(0.,0.),(9.07,0.),(9.81,-5.35),(10.54,-24.42),(11.78,-35.)],note='磊园与体育馆的晚课')
    b(179.133333,185.753333,'Tyres',10.88,-38.09,(1.9,1.42),hp=63,lp=3210,
      pan=[(0,.16),(3.97,.11),(4.76,-.24),(5.8,-.51)],note='地大南路，穿过门柱后车流声留在身后')
    # Air and campus tone use independent pans and filters. The camera
    # crosses out of the roar of traffic before clearing the stadium roof.
    b(182.18,201.98,'Lift',.03,-31.97,(.31,1.63),hp=48,lp=12300,width=1.22,
      shape=[(0,-1.),(1.7,-3.),(3.33,-1.),(5.2,1.24),(7.4,2.82),(10.71,-2.26),(13.46,-1.34),
        (14.2,-2.68),(16.27,.45),(18.18,-4.1),(19.31,-6.)],
      pan=[(0,.08),(1.76,-.27),(3.85,-.15),(7.54,.04),(10.7,.33),(14.52,-.21),(18.1,.12)],note='南门上空，风声经过两次转弯，贴近攀岩场时收去低频气流')
    b(184.27,201.12,'City',9.29,-37.2,(1.63,2.12),hp=41,lp=1670,width=1.27,
      shape=[(0,.37),(5.5,-2.56),(9.61,-2.19),(11.92,1.47),(16.1,-.85)],note='图书馆与教学区上空，城市声在云影下变远')
    # Leave the concrete footpath behind. Use the diffuse, footfall-free
    # portion here and narrow the voices with height above the stands.
    b(184.93,190.09,'Campus',20.47,-40.71,(.68,2.98),hp=187,lp=2380,width=.69,
      shape=[(0.,.41),(1.04,.04),(2.77,-1.54),(4.97,-5.1)],pan=-.32,note='越过看台，远处还有人')
    b(197.33,201.75,'Campus',15.93,-37.21,(1.47,1.07),hp=175,lp=3050,width=.91,
      shape=[(0.,-4.64),(1.33,-2.76),(2.58,-.8),(3.66,.14)],pan=.27,note='回到跑道边，远处操场声先于岩壁进入')
    b(198.113333,215.163333,'City',.14,-37.1,(1.44,1.88),hp=56,lp=2100,width=1.08,note='岩壁和田径场的开放声场')
    b(201.213333,218.783333,'Campus',21.8,-33.98,(1.65,2.03),hp=123,lp=4450,
      shape=[(0,0.),(2.54,-2.47),(5.,-2.8),(7.,1.9),(9.2,-2.47),(12.75,.88),(16.,-2.5)],note='保护员背后、跑道与看台')
    b(213.095,223.975,'City',24.,-35.5,(1.79,1.38),hp=46,lp=1350,width=1.22,note='操场上方，风把远声带走')
    b(218.685,232.465,'Night',1.78,-34.87,(1.95,2.15),hp=76,lp=6730,width=1.21,note='灯下树影与夜虫')
    b(221.655,226.755,'Campus',27.34,-39.92,(1.11,1.04),hp=165,lp=3680,note='晚归同学')
    b(226.435,231.345,'Grove',2.33,-38.35,(.88,1.16),hp=88,width=1.15,note='夜骑，树冠擦过')
    b(230.055,236.855,'Class',1.25,-38.11,(1.03,1.08),hp=68,lp=5460,width=.68,note='静室的野簿')
    b(234.555,244.725,'City',19.68,-38.38,(1.19,3.04),hp=64,lp=1640,note='学院路二十九号，夜')
    b(234.805,244.745,'Night',21.88,-35.18,(1.4,3.3),hp=125,lp=7210,width=1.18,note='西山，留一段气息')

def steps(s):
    import csv,math
    from pathlib import Path
    # Choose audible foreground and midground contacts. Deliberately keep the
    # crowd diffuse at longer range. The source marks are heel onset peaks.
    # Per-shot offsets preserve the selected takes and their velocity layers
    # even if a camera edit changes the count of distant, inaudible contacts.
    phase={6:52,7:112,14:324,18:395,19:418,30:665,42:751,43:820,
           45:847,54:956,55:996,57:1061,61:1122,62:1161,81:1206,85:1272,87:1294}
    cue_number={'dew': 1, 'branch': 2, 'wind': 3, 'sky': 4, 'threshold': 5, 'inscribed': 6, 'axis': 7, 'daybreak': 8, 'court': 9, 'square': 10, 'crest': 11, 'wings': 12, 'sunroad': 13, 'brick': 14, 'rain': 15, 'academy': 16, 'redhall': 17, 'fourth': 18, 'first': 19, 'facade': 20, 'lab': 21, 'room': 22, 'ocular': 23, 'stage': 24, 'polar': 25, 'water': 26, 'dome': 27, 'yard': 28, 'tunnel': 29, 'bamboo': 30, 'corner': 31, 'south': 32, 'derrick': 33, 'test': 34, 'shot': 35, 'arc': 36, 'swish': 37, 'ore': 38, 'pedal': 39, 'poplar': 40, 'steps': 41, 'library': 42, 'fossil': 43, 'office': 44, 'annals': 45, 'source': 46, 'route': 47, 'overview': 48, 'coast': 49, 'sea': 50, 'smallgate': 51, 'parcel': 52, 'flue': 53, 'ginkgo': 54, 'nineteen': 55, 'north': 56, 'lane': 57, 'seventeen': 58, 'life': 59, 'dorm': 60, 'summer': 61, 'dining': 62, 'heart': 63, 'letters': 64, 'boots': 65, 'clinic': 66, 'willow': 67, 'school': 68, 'housing': 69, 'bend': 70, 'west': 71, 'westgate': 72, 'homewest': 73, 'block': 74, 'drift': 75, 'home': 76, 'family': 77, 'grove': 78, 'stones': 79, 'vault': 80, 'gates': 81, 'reach': 82, 'cliff': 83, 'summit': 84, 'stand': 85, 'fields': 86, 'reading': 87, 'evening': 88, 'letter': 89, 'whole': 90}
    rows=list(csv.reader((Path(__file__).resolve().parents[2]/'docs/post/steps.tsv').open(),delimiter='\t'))[1:]
    take=[.54,1.72,3.42,4.50,5.01,5.59,6.11,6.65,7.17,7.73,8.25,8.8,9.31,9.88,10.41,10.98,11.52,12.08,12.62,13.19,13.72,14.28,14.84,15.40]
    indices=[8,11,4,13,7,1,16,12,6,21,18,22,5,17,3,23,10,15,9,2,14,19,20,0]
    # First contact (in the band heard after filtering) on damp paving and
    # the rubber track. Break up the groups by sole and surface.
    paving=[4.110,5.065,5.990,9.660,10.568,11.415,12.283,13.116,14.055,14.930,15.780,17.528]
    rubber=[1.525,2.702,3.835,5.022,5.955,7.070,8.137,9.245,10.177,11.156,12.118,13.075,14.00]
    last=-1
    last_contact={}
    for k,n,f,side,actor,dist,x,y,period in rows:
        k=cue_number[n]
        f=float(f);distance=float(dist);x=float(x)
        if k not in phase:continue
        i=phase[k];phase[k]+=1
        stairs='上阶'in actor
        running='训练'in actor
        lead='实习簿'in actor or stairs
        if not stairs and (distance>12.6 or abs(x)>1.42):continue
        if k==81 and (distance>11.8 or float(y)<-1.2):continue
        if k==85 and distance>10.5:continue
        if k==87 and f>=5428:continue # settles at the door
        if k==6 and f<432:continue
        tint=sum(ord(c) for c in actor)+int(side=='右')
        number=indices[(i*5+tint*2)%24]
        if last==number:number=(number+11)%24
        last=number
        hit=take[number]
        rate=(.89 if stairs else 1.106 if running else .962)+.0171*(tint%6)
        if running:rate+=.04
        vol=(-16.45 if stairs else -16.95 if running else -18. if lead else -21.02)
        vol+=4.4 if stairs else 5.89 if lead or running else 4.98
        vol-=min(15.,15.*math.log10(max(1.7,distance)/2.))
        vol+=.58*((i*3+tint)%5-2)
        if k==43:vol+=2.
        if k==7 and '005'in actor:vol-=4.4
        if k==87:vol-=1.
        if k in [54,55]:vol-=1.4
        if k==81:vol-=1.9
        # Increase the proportion of early reflections at distance.
        pan=max(-.69,min(.69,.52*x+.025*(1 if side=='右'else -1)))
        room='atrium' if k==43 else 'tile' if k in [6,7,18,42,87] else 'court' if running else 'avenue'
        sample='Footpath';left=.061;right=.276
        cutoff=104 if not stairs else 73
        if running or (not stairs and k!=43 and (lead or tint%3==0 or k in (14,19,55,61))):
            choices=rubber if running else paving
            sample='Track' if running else 'Path'
            choice=(number+i*3+tint)%len(choices)
            if last_contact.get(sample)==choice:choice=(choice+5)%len(choices)
            last_contact[sample]=choice
            hit=choices[choice]
            if running:
                left=.064;right=.185;cutoff=88
                rate=.933+.0256*((tint+i)%6)
                vol+=5.3 if distance<6. else 3.1
            else:
                left=.082;right=.316;cutoff=138
                rate=.91+.029*((tint+i)%6)
                vol+=.54 if lead else -.2
        s.hit(f,sample,hit,left,right,vol,speed=rate,pan=pan,width=.64,
              hp=cutoff,lp=max(3060.,11000.-683.*distance),
              roomname=room,send=-13.+min(7.,.61*distance),note=actor+' · '+side)

def actions(s):
    steps(s)
    fx=s.hit
    # A tiny aspirated plip at the instant of release. No second impact:
    # the camera is leaving the branch, and the ground remains out of view.
    fx(55.89,'Water',7.637896,.103,.298,-17.2,speed=.82,hp=105,lp=11620,width=.33,pan=-.037,
        roomname='air',send=-8.7,note='露水从银杏叶尖脱离（放大）')
    fx(69.37,'Grove',2.935,.315,.651,-29.23,speed=.706,hp=214,lp=8040,pan=-.16,
        note='叶缘回颤')
    fx(91.42,'Flight',.66,.215,1.009,-29.12,speed=.481,hp=57,lp=2114,
        pan=[(0,.59),(.68,.115),(1.68,-.47)],roomname='air',send=-14.,
        note='枝梢划过近前，风的掠动由右至左')
    fx(404.578,'Footpath',8.25,.054,.228,-34.65,pan=.035,roomname='tile',note='校门外，路沿附近')
    fx(477,'Paper',.64,.48,.42,-33.34,speed=.62,lp=3960,pan=.31,note='随肩包走入画面')
    fx(632,'Flight',.66,.39,1.47,-10.08,roomname='avenue',send=-14.85,hp=98,lp=12660,
       pan=[(0,.14),(.51,-.25),(1.18,-.18),(1.7,-.033)],shape=[(0,-1.),(.27,0.),(.92,-4.),(1.65,-12.)],note='喜鹊抬翅，飞过教五楼')
    fx(655,'Flight',2.47,.355,1.27,-28.36,roomname='avenue',send=-9.2,lp=5190,pan=-.08,note='飞远')
    # The rain has stopped. Sparse isolated drips remain.
    for f,q,pan in [(952,2.08,.33),(986,1.73,-.54),(1011,3.28,-.29),(1147,2.49,.55)]:
        fx(f,'Water',q,.088,.27,-30.53,speed=.86,lp=8720,pan=pan,roomname='avenue',note='枝头余水')
    fx(1261,'Chain',10.74,1.53,1.32,-31.65,speed=.968,lp=4840,pan=-.41,note='教四楼旁，远处单车')
    fx(1331,'Paper',7.02,.36,.51,-34.4,speed=.63,pan=.22,lp=4600,note='衣料轻响')
    fx(1671,'Paper',1.42,.264,.91,-31.19,pan=.21,hp=162,lp=8100,roomname='laboratory',note='实验室，右侧桌面')
    fx(1733,'Stage',1.73,.28,.515,-26.62,hp=125,lp=10350,roomname='laboratory',note='镜筒旁轻触')
    fx(1772,'Stage',4.13,.266,.898,-22.33,speed=.862,lp=8700,roomname='laboratory',note='显微镜圆台起转')
    fx(1795,'Stage',8.93,.171,.69,-26.85,speed=.68,lp=8420,roomname='laboratory',note='转动进入镜下')
    fx(1808,'Stage',10.60,.109,.52,-28.4,speed=.78,lp=7290,roomname='laboratory',note='第一次停止')
    fx(1817,'Stage',4.31,.28,.59,-29.25,speed=.686,lp=6090,roomname='laboratory',note='第二次转动')
    fx(1863,'Paper',7.15,.38,.37,-33.77,speed=1.21,hp=760,pan=-.12,note='银杏飘落')
    fx(1873,'Water',2.079,.038,.195,-19.71,speed=1.12,hp=185,lp=8460,pan=.036,roomname='avenue',send=-18.56,fade=(.019,.101),note='淼园，叶尖碰水')
    fx(1873.52,'Water',1.727,.031,.159,-29.8,speed=.722,hp=203,lp=3810,pan=-.07,note='水波的低音')
    fx(2170.7,'Grove',14.17,.729,.71,-28.94,pan=.48,hp=89,note='晶园竹叶擦过')
    # No extra dribble at the start. The visible ball remains in both hands.
    fx(2422,'Court',4.91,.36,.568,-26.43,hp=111,lp=8520,roomname='court',note='压低重心')
    fx(2442,'Ledges',.53,.05,.34,-25.38,speed=1.28,hp=137,pan=.13,roomname='court',note='球离指尖')
    fx(2468.7,'Court',8.14,.175,.433,-19.81,speed=.902,hp=132,lp=8980,roomname='court',send=-13.4,note='过圈，球网绷紧')
    fx(2468.8,'Nylon',9.166,.048,.368,-13.92,speed=1.283,hp=1412,lp=7992,pan=.054,roomname='court',send=-17.,note='穿过网兜')
    fx(2470.2,'Court',10.26,.08,.3,-28.17,speed=.872,hp=114,lp=6310,pan=.11,roomname='court',note='网绳回弹')
    fx(2482,'Court',12.03,.099,.68,-8.59,lp=6600,hp=47,roomname='court',send=-10.7,note='球落地，尾声跨切金石坪')
    fx(2499.4,'Court',12.75,.101,.586,-26.88,hp=59,lp=2422,roomname='court',send=-8.6,note='余响过渡到室外远声')
    # Three riders share the measured travelling speed. Pan follows their
    # image position while the camera goes from spindle level to a long view.
    fx(2567,'Chain',8.86,1.112,4.011,-16.36,pan=[(0,.03),(1.53,-.11),(4.39,.18)],
       hp=145,lp=8410,roomname='avenue',send=-17,shape=[(0,-8),(.47,-1.),(1.8,.5),(3.,-3.),(5.05,-11.)],fade=(.23,.58),note='深蓝车架，链节与飞轮')
    fx(2606,'Wheels',23.51,2.171,2.486,-25.81,speed=.969,hp=89,lp=5990,pan=.08,fade=(.36,1.02),note='贴地车胎')
    fx(2650,'Chain',10.4,1.73,2.41,-23.1,hp=92,lp=6800,pan=.42,fade=(.69,.97),note='摄影机抬起，车架侧后方')
    fx(2695,'Chain',1.464,.95,.806,-17.32,hp=120,lp=9600,speed=1.146,fade=(.164,.34),
       pan=[(0,-.37),(.68,-.73),(1.36,-.93)],note='相向车辆经过')
    fx(2852,'Paper',7.05,.27,.44,-35.,speed=.6,pan=.27,lp=4260,note='上阶时衣袖与包带')
    fx(2957,'Paper',5.49,.742,.47,-23.84,speed=.909,pan=-.34,roomname='atrium',send=-10.,note='借阅大厅翻页')
    fx(2979,'Paper',1.21,.372,1.14,-33.85,speed=1.12,pan=.57,lp=6620,roomname='atrium',note='远处纸面')
    fx(3155,'Paper',11.91,.39,.632,-22.84,speed=.91,hp=114,pan=-.14,note='野簿上的路线')
    fx(3179,'Paper',13.96,.68,.57,-24.75,speed=.71,hp=143,lp=7650,pan=.21,roomname='air',send=-17.,note='翻页带出全景')
    fx(3491,'Grove',9.42,1.58,1.56,-24.52,hp=201,pan=[(0,.79),(1.09,.51),(2.44,.15)],fade=(.51,.85),note='银杏树冠移开')
    fx(3805,'Grove',4.95,.83,.84,-27.04,hp=320,pan=-.46,speed=.761,note='夏日广场紫藤')
    fx(3627,'Grove',13.71,.63,.83,-30.8,speed=.793,hp=228,lp=6070,pan=-.31,note='晾衣穿过近景')
    fx(4148,'Grove',6.37,.74,1.3,-30.7,speed=.7,lp=5900,pan=.37,note='红瓦楼下树影')
    # A shutter made from the two components of the recorded clasp.
    fx(3935,'Ascent',.92,.042,.27,-17.19,speed=1.28,hp=247,lp=9130,pan=.31,roomname='avenue',send=-19.,note='拇指触到屏幕快门')
    fx(3936.4,'Stage',1.527,.091,.148,-25.82,speed=.86,hp=256,lp=8040,pan=.24,note='快门回位')
    fx(3944,'Paper',7.01,.25,.32,-30.14,speed=.61,hp=171,lp=5390,pan=-.3,note='手臂移开')
    fx(4098,'Brook',2.33,1.05,.93,-31.32,speed=1.08,hp=124,pan=.33,fade=(.59,.66),note='经过水景')
    fx(4424.5,'Grove',18.15,.81,.55,-23.41,speed=1.146,hp=219,lp=10100,
       pan=[(0,.61),(.56,.34),(.85,-.23),(1.23,-.41)],fade=(.42,.44),
       shape=[(0,-6.),(.51,-2.35),(.72,1.3),(1.03,-2.8)],note='南门越过银杏，叶声从右侧掠过')
    fx(4854,'Ascent',2.7,.36,.82,-27.17,speed=.776,hp=157,lp=8190,pan=.19,roomname='court',note='攀岩，石面与手指')
    fx(4876.75,'Ledges',4.99,.058,.45,-21.87,speed=.83,hp=98,pan=.44,roomname='court',send=-16,note='松手')
    fx(4916.5,'Ledges',6.71,.088,.65,-12.8,speed=1.02,hp=83,pan=.34,roomname='court',send=-13.,note='右手扣住岩点')
    fx(4955.54,'Ledges',11.67,.162,.67,-12.03,speed=.798,hp=72,lp=8095,pan=.23,roomname='court',send=-12.,note='右脚落稳')
    fx(4964,'Ascent',13.82,1.35,1.98,-23.67,speed=1.06,hp=98,lp=8100,pan=-.24,fade=(.43,1.),note='保护绳收紧')
    fx(4980,'Ledges',15.41,.22,.545,-28.57,speed=.9,hp=196,lp=8630,pan=.05,note='蹬伸，呼气')
    fx(5041.405,'Grove',13.75,1.67,2.19,-25.23,speed=1.14,hp=113,lp=6440,pan=-.47,fade=(.46,1.),note='急升，风声跨画')
    fx(5387,'Paper',5.21,.33,.68,-32.46,speed=.654,lp=5180,pan=.25,roomname='tile',note='抱紧本子，步幅回落')
    fx(5455,'Chain',9.537,1.71,3.35,-25.21,speed=.962,hp=210,lp=6970,pan=[(0,-.32),(2.,.07),(5.,.28)],fade=(.47,1.19),note='夜骑，轻踏与飞轮')
    fx(5503,'Wheels',24.1,2.35,1.79,-26.17,speed=.92,hp=97,lp=4960,pan=.23,fade=(.79,.96),note='夜里，车轮碾过地面')
    fx(5552,'Paper',3.071,.44,.66,-26.9,speed=.842,hp=171,lp=5240,pan=.12,note='实习簿与干叶')
    fx(5632,'Paper',14.094,.68,.93,-32.47,speed=.88,hp=138,lp=7310,pan=-.081,note='笔迹与远山')
