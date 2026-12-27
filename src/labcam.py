"""Local coordinates in metres, with the window wall running along x.
Room elevation uses the ninth-storey opening, y=0 is the outside face.
Building axis and window modules match researchhall. The suite placement
within its storey is an estimate. See R922, R926_006–008 and R933_009.
"""
from math import sin,cos
X,Y,R,Z=178.712,155.538,-.026,32.145
width,depth=3*3.907,8.614
# Six rows, facing the short wall. Aisle up the middle.
rows=[2.262+1.529*i for i in range(6)]
seats=[1.037,2.064,3.091,5.412,6.439,7.466]
favourite=(3,2)
def world(x,y,z):
    v=y-14.873
    return (X+cos(R)*x-sin(R)*v,Y+cos(R)*v+sin(R)*x,Z+z)
def via(pts):return [world(*p) for p in pts]
def close(pts):
    x,y=rows[favourite[0]],seats[favourite[1]]
    return [world(x+a,y+b,.776+c)for a,b,c in pts]

def cuts(take):
    take('room','科研楼九层 · 晶体光学',65,28.341,.149,
        via([(1.291,6.417,1.247),(1.413,5.168,1.409),(1.861,4.419,1.464),(2.994,4.103,1.453),(4.372,4.091,1.442),(5.775,4.21,1.378)]),
        via([(6.721,2.503,1.462),(7.131,2.978,1.342),(7.318,3.236,1.3),(7.379,3.022,1.284),(7.246,2.925,1.22),(7.249,2.828,1.21)]),
        '从教师台后的仪器移到中间的过道，落在靠窗的一组',.963,.18)
    take('ocular','偏光显微镜 · 对光',47,55.34,.149,
        close([(-.542,.955,.447),(-.236,.832,.452),(.094,.728,.397)]),
        close([(.186,.014,.437),(.156,.012,.418),(.078,.004,.36)]),
        '侧看同学俯身贴近目镜，焦点随之落在镜筒上',.953,.284)
    take('stage','偏光显微镜 · 转台',29,54.3,.149,
        close([(.204,.263,.326),(.223,.22,.28),(.237,.185,.257)]),
        close([(.034,.042,.166),(.019,.021,.172),(.009,.003,.179)]),
        '随手指和刻度靠近物镜，等待薄片转动',.956,.324)
    # Enlarged optical section below the tabletop set. The rotor turns
    # in 3D about Z. The ocular and its reticle are fixed in the lab frame.
    take('polar','正交偏光 · 消光与干涉色',55,41.,.149,
        [(0.,-.000068,-11.799),(0.,-.000062,-11.867),(0.,-.000057,-11.973)],
        [(0.,0.,-12.5),(0.,0.,-12.5)],
        '透过十字丝看旋转载物台，金色矿物消光，接水中银杏',0.,.255)
