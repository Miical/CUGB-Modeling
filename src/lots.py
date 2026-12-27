"""Parking records in metres. Imported by both the grounds and mobility passes."""
from core import *
car_spots=[]
bike_spots=[]
def parking(x,y,n,a,bay=2.612,d=5.24,z=.121,p=.76,lines=True):
    # a=0: cars point north. A row extends along local X.
    for i in range(n+1):
        t=(i-n/2)*bay
        if lines:
            box(*off(x,y,a,t,0),z+.002,.059,d,.005,'停车线',a)
            box(*off(x,y,a,t,-.479*d),z+.004,.391,.068,.004,'道黄' if '道黄' in mats else '白线',a)
        if i==n:break
        if R.random()<p:
            q=off(x,y,a,t+bay*.5+u(-.126,.126),u(-.194,.213))
            car_spots.append((*q,z+.005,a+u(-.037,.037)+(pi if R.random()<.31 else 0)))
def cycles(x,y,n,a=0,step=.674,z=.112,ratio=.31,density=.9):
    for i in range(n):
        t=(i-(n-1)/2)*step
        if R.random()<density:
            q=off(x,y,a,t+u(-.056,.056),u(-.203,.236))
            bike_spots.append((*q,z,a+u(-.14,.14)+(pi if R.random()<.29 else 0),R.random()<ratio))
