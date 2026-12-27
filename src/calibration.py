"""Offline check of manually picked landmarks in R302_001.

The frame was used for fitting. These are in-sample image-plane residuals.
They should not be interpreted as field-survey tolerances.
"""
from pathlib import Path
from math import hypot
import csv,json,statistics
DATA=Path(__file__).resolve().parents[1]/'data'
W=5956
H=3350
location,basis,lens=json.loads((DATA/'aerial_camera.json').read_text())
def project(pt):
    p=[a-b for a,b in zip(pt,location)]
    u,v,z=[sum(p[i]*basis[i][j] for i in range(3)) for j in range(3)]
    f=lens*W/36
    return W*.5-f*u/z,H*.5+f*v/z
def report():
    with open(DATA/'aerial.tsv',encoding='utf-8') as fp:
        rows=list(csv.DictReader(fp,delimiter='\t'))
    output=[]
    for row in rows:
        pair=[]
        for pre in ('before_',''):
            u,v=project([float(row[pre+q]) for q in 'xyz'])
            pair.append(hypot(u-float(row['pixel_u']),v-float(row['pixel_v'])))
        output.append((row['landmark'],*pair))
    return output
if __name__=='__main__':
    rows=report()
    for name,a,b in rows:print(name,round(a,1),round(b,1),sep='\t')
    for i in [1,2]:
        d=[row[i] for row in rows]
        print(['','调整前','调整后'][i],len(d),'点  中位',round(statistics.median(d),1),'最大',round(max(d),1),'像素')
