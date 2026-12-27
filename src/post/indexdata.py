"""A compact offline evidence reader and a guide to camera movement on B01.

No network calls. The records come from the release tables. The orthographic
view stores the start plane and the two world-space pixel vectors.
"""
from pathlib import Path
from urllib.parse import urlsplit
import csv,math,json
import numpy as np


def public_name(key,desc):
    """Use the same public labels on both pages. Keep the model IDs in the inventory."""
    if key in {str(i) for i in range(1068,1075)}:
        noun='棚顶' if key in ('1072','1073') else '低房'
        return f'东北角内院{noun} · 模型 {key}'
    if key=='231':return '教一楼 · 水资源与环境、土地科学技术'  # C92
    if key=='380':return '地大国际会议中心 · 主楼与南附楼'
    if key=='878':return '后勤集团楼 · 沿街楼与后院楼'
    return desc.replace('.001','').replace('室 + ','室 · ')


def keyed(path):
    with path.open(encoding='utf-8',newline='')as f:
        rd=csv.DictReader(f,delimiter='\t')
        return {o[rd.fieldnames[0]]:o for o in rd}


def evidence(folder,rows):
    pages=keyed(folder/'sources.tsv')
    marks=keyed(folder/'checks.tsv')
    pictures=keyed(folder/'images.tsv')
    panoramas=keyed(folder/'panoramas.tsv')
    used=sorted({k for r in rows for k in r['basis'].split()})
    refs={};notes={}
    def cite(k):
        if k in refs:return k
        r=pages[k]
        url=r['page_url']
        # Store the same visible web page cited in sources.tsv, never an
        # image, playback token or an external script. No link auto-loads.
        if urlsplit(url).scheme not in ('http','https'):url=''
        refs[k]=dict(name=r['subject'],date=r['source_date'],origin=r['provider'],url=url,host=r['domain'])
        return k
    for k in used:
        if k in marks:
            r=marks[k]
            notes[k]=dict(title=r['topic'],text=r['observation'],limit=r['limit'],
                          items=r['refs'].replace(',',' · '),sources=[cite(q) for q in r['sources'].split(',') if q])
        elif k=='OSM':
            notes[k]=dict(title='道路与平面轮廓',text='底图和模型投影可在逐栋平面表对照。尺寸、朝向和年代另参照照片。',
                          items='© OpenStreetMap contributors · ODbL 1.0',sources=[])
        elif k in pictures:
            r=pictures[k]
            notes[k]=dict(title=r['places'],text=r['observation'],items=r['medium'],sources=[cite(r['source_id'])])
        elif k in panoramas:
            r=panoramas[k]
            notes[k]=dict(title=r['viewer_scene'],text=r['detail'],items='全景站点',sources=[cite(r['source_id'])])
        elif k in pages:
            r=pages[k]
            notes[k]=dict(title=r['places'],text='',items=r['scope_name'],sources=[cite(k)])
        else:
            raise ValueError('Unknown source in caption index: '+k)
    return dict(notes=notes,pages=refs)


def motion(file,takes,rows):
    if Path(file).suffix=='.json':
        d=json.loads(Path(file).read_text(encoding='utf8'))
        view=np.array(d['view'],float)
        h,w=d['ids_shape']
    else:
        with np.load(file)as z:
            view=z['view'].astype(float)
            h,w=z['ids'].shape
    x,y=view[2,:2],-view[3,:2]
    M=np.linalg.inv(np.stack((x,y),axis=1))
    centre=np.array([w*.5,h*.5])
    def point(p):return centre+M@(np.array(p[:2])-view[0,:2])
    def pack(a):return np.round(a,2).tolist()
    keys={r['frame'] for r in rows if r['area']}
    tracks={}
    for num,t in enumerate(takes,1):
        if not any(t.start<=f<=t.end for f in keys):continue
        path=[]
        for f in range(t.start,t.end+1):
            a,b=t.at((f-t.start)/(t.length-1))
            p=point(a);q=point(b)
            azimuth=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
            pitch=math.degrees(math.atan2(b[2]-a[2],math.hypot(b[1]-a[1],b[0]-a[0])))
            path.append(pack([*p,a[2],azimuth,pitch]))
        tracks[num]=dict(name=t.title,first=t.start,last=t.end,way=path,
                         move=t.move,lens=round(t.lens,2),distance=round(t.travel(),1))
    for r in rows:
        if not r['area']:continue
        key=next(n for n,v in tracks.items() if v['first']<=r['frame']<=v['last'])
        r['track']=key
    return tracks
