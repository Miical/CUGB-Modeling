"""冬旭广场、新老主楼前庭和东门内侧的乔灌草。"""
from core import *
from botany import tree
from understory import shrub,grass,meadow,border,hedge,boulder,prep
from east import curled_lamp

def build():
    collection('06 · 植物/冬旭 · 中心绿地')
    seed(820);prep()
    with place('东门与冬旭 · 秋季'):
        for s in [-1,1]:
            def Y(d):return -150+s*d
            # Low open lawn surrounding the podium. Keep the visual axis clear.
            for j in range(8):
                w=.865
                for i in range(19):
                    if 6<=i<=13 and j<=3:continue
                    x=314.52+i*1.647
                    y=Y(2.48+1.82*j)
                    blade=grass(x,y,1.72,1.91,.732,.134,'草')
                    if s<0 and j in (2,3) and 15<=i<=17:
                        import turf
                        DB.objects.remove(blade,do_unlink=True)
                        turf.patch(x,y,.135)
            for x,dy,r in [(329,17.43,5.52),(323,22.1,4.49),(333.51,20.84,4.58),(322.7,29.83,3.25),(318.3,23.91,2.81),(329.83,24.88,3.86)]:
                tree(choice(['紫叶李','海棠','黄栌']),x,Y(dy),r*u(.97,1.14),u(1.18,1.38),.12)
            for j in range(21):
                x,y=circ(326.34,Y(21.83),u(1.5,8.5),u(0,tau))
                shrub(x,y,u(.57,1.73),u(.78,2.42),.125,choice(['green','green','red']))
            for x,dy,h in [(318.5,36,9.91),(321.3,35.3,9.87),(317.1,40.13,8.13),(318.4,45.37,9),(317.25,30.23,7.53),(326.4,32.69,10.09)]:
                tree(choice(['龙柏','龙柏','油松']),x,Y(dy),h,.9,.117)
            for i in range(13):shrub(315.21+i*.332,Y(29.3+i*1.08),u(.38,1.16),z=.125)
            # Populated beds on both sides of the broad entry steps.
            hedge(305.642,Y(10.79),305.642,Y(32.08),.83,.721,.143)
            hedge(297.73,Y(11.29),305.89,Y(11.29),.83,.866,.132)
            hedge(298.02,Y(32.051),305.69,Y(32.051),.84,.837,.139)
            border(298.95,Y(10.863),304.16,Y(10.863),.436,.132,'白')
            tree('龙柏',303.21,Y(18.17),7.36,1.34,.138)
            tree('龙柏',300.43,Y(23.41),6.85,1.31,.128)
            tree('龙柏',302.12,Y(28.034),5.01,1.38,.131)
            tree('垂柳',300.58,Y(14.9),4.19,.91,.147)
            for _ in range(28):
                shrub(u(298.19,305.28),Y(u(11.958,31.16)),u(.514,1.352),u(.715,1.76),.153,choice(['gold','green','green']))
            for i in range(9):
                x=304.284+u(-.489,1.037)
                tree('龙柏',x,Y(35.9+1.42*i),u(3.02,6.821),.87,.093)
            for k in [-1,1]:
                x=285.8+k*6.32
                for j in [0,1,2]:shrub(x,Y(48.86+j*1.18),.696,.936,.536,'gold')
            # P056l and WMC01, in the two planted borders beside the door.
            x,y=303.613,Y(11.166)
            lathe(x,y,[(.044,.134),(.127,.151),(.772,.092),(.943,.064),(3.024,.051),(3.13,.075)],'铝窗',12)
            for i in [-1,1]:
                curve('教五 · 花圃灯臂',[(x,y,2.584),(x,y+i*.276,2.883),(x,y+i*.524,2.816),(x,y+i*.594,2.465)],.022,'铝窗')
                blob(x,y+i*.594,2.319,.205,.205,.212,'灯箱',11,8)
            blob(x,y,3.291,.215,.215,.215,'灯箱',11,8)
            # North and south outer doors and footpaths toward the dorm/courts.
            slab(284.82,Y(53.212),.116,25.27,5.949,.118,'通砖')
            strip(279,Y(54.19),267.8,Y(60.32),.065,1.673,.1,'石径')
            flush('端部山墙步道')
        flush('冬旭 · 细节')
    collection('06 · 植物/东门 · 国槐、柏篱与置石')
    with place('学院路入口 · 门内'):
        for s in [-1,1]:
            def Y(d):return -150+s*d
            # Green courts each side of the access lanes. Clear the gatehouse.
            for x,d,h,k in [(380.163,23.731,15.2,'国槐'),(374.3,20.14,13,'国槐'),(364.1,20.31,11.6,'白蜡'),(356.9,23.41,11.8,'国槐'),(349.74,31.32,12.7,'国槐'),(339.11,44.49,14.2,'白蜡'),(331.92,55.43,13,'国槐'),(393.13,29.15,14.47,'白蜡')]:
                if s<0 and x>=357 and d>=24:continue
                tree(k,x,Y(d),h,u(.947,1.07),.021)
            for j in range(12):
                shrub(357.87+j*2.36,Y(18.5+u(0,2.2)),u(.76,1.591),u(.81,1.87),.039)
            for j in range(9):grass(363+j*2.84,Y(17.954+u(0,.64)),1.64,1.76,1.043,.033,'麦冬')
            if s>0:
                for j in range(9):tree('龙柏',390.23,Y(27.77+j*1.938),u(5.4,9.721),1.13)
                hedge(393.15,Y(24.72),393.15,Y(52.42),1.753,1.136)
            for j in range(3):
                boulder(373.618+j*1.22,Y(17.445+u(.39,.82)),.036,u(1.23,2.32),u(.9,1.641),u(.72,1.66),m='河石')
            flush('门内置石')
            # Globular lamps, not copies of the taller monument fittings.
            x=359.3;y=Y(17.71)
            lathe(x,y,[(.021,.198),(.171,.216),(.219,.163),(.924,.139),(1.02,.094),(4.46,.071),(4.53,.112)],'铅灰',12)
            pole(x,y,4.518,.674,.04,'铝窗',8)
            for i in (-1,1):
                theta=pi*i/2
                a,b=circ(x,y,.481,theta)
                curve('庭灯 · 卷臂',[(x,y,4.04),(*circ(x,y,.21,theta),3.993),(a,b,4.27),(a,b,4.543)],.026,'铅灰')
                blob(a,b,4.684,.184,.184,.184,'灯箱',11,7)
            blob(x,y,5.27,.206,.206,.216,'灯箱',11,8)
            flush('冬旭 · 庭灯')
        # Off-axis groves behind the south wing. No trees over the open apron.
        for x,y in [(332,-209),(339,-201),(338,-191),(346,-205),(327,-210),(331,-239),(318,-235),(316,-259)]:
            tree(choice(['国槐','雪松','悬铃木']),x,y,u(8.215,13.9))
    with place('东门 · 门后树阵与置石'):
        for s in [-1,1]:
            for x,d,h in [(382.694,10.617,13.201),(383.211,15.106,15.017),
                          (389.29,14.663,16.368),(387.76,22.398,14.776),
                          (397.723,23.82,15.278),(373.039,14.936,12.215)]:
                tree('国槐' if x<388 else '悬铃木',x,-150+s*d,h,.883)
            for x,d in [(380.509,11.353),(381.813,12.266),(379.974,10.771)]:
                boulder(x,-150+s*d,.027,1.32,1.335,u(.812,1.86),m='片麻岩')
            flush('太湖石与灯基')
            for i in range(8):
                shrub(385.819+i*.86,-150+s*(10.161+i*.717),.714,1.085,z=.083)
