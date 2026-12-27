
"""Build the portable, offline optical comparison for the seven relocated camera renders.
The left and right images are both from the relocated project, before video compression.
"""
from pathlib import Path
import csv,hashlib,json,sys
import numpy as np
from PIL import Image
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/'docs'
proof=OUT/'verification'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def records(f):
    with f.open(encoding='utf8')as src:return list(csv.reader(src,delimiter='\t'))[1:]
def tc(n):
    m,a=divmod(n-1,24*60);s,f=divmod(a,24)
    return f'{m:02}:{s:02}:{f:02}'
topics={
  237:('出林','东南的晨光','看操场近侧教学楼的屋顶。云隙让它先亮起来，晨雾里更远的城市和山脊逐层退后。'),
 1737:('对光','实验室的北窗','看镜筒上细窄的反光和脸侧的阴影。这里只收一点室内漫射光，没有室外雾层。下一组镜下干涉色沿用原始渲染。'),
 3210:('俯看','云移过学院路','看操场的跑道、白色屋顶和校外街区的明暗分界。这个高度用连续的屋顶平面估算云影，避免阴影在平坦处跳动。'),
 4197:('檐下','西向斜阳','看红瓦尽头的高楼与远山。光线贴着屋脊走，楼间的空气拉开前后两排房子的距离。'),
 4671:('回旋','朝向落日','从南门穿入，掠过看台和教学区，转回操场。阳光穿过西侧低空，远处的街区比近处的球场更早隐入雾里。'),
 5348:('上阶','图书馆的门灯','看顶棚下的灯和玻璃里的反射。灯光已在三维场景里，这里只给最亮处留一圈很窄的柔光。'),
 5831:('西山','天色将尽','看西山的轮廓与校园边界。最后的雾层逐渐减弱，窗灯与操场照明留在暮色中。')
}
def make():
    shots=records(OUT/'shots.tsv')
    results=[]
    for f,(tab,title,note) in topics.items():
        key=f'{f:04}.png'
        line=next(q for q in shots if int(q[0].split('–')[0])<=f<=int(q[0].split('–')[1]))
        paths=[ROOT/'stills'/key,proof/'developed'/key]
        views=[]
        for p in paths:
            with Image.open(p)as im:
                assert im.size==(1920,1080)and im.mode=='RGB'
                rgb=np.asarray(im,dtype=np.int16)
            views.append(rgb)
        a,b=[im.max(axis=2)-im.min(axis=2)for im in views]
        assert (b<=a).all()
        lum=[float(im.mean(axis=(0,1))@[.2126,.7152,.0722])for im in views]
        results.append(dict(frame=f,tc=tc(f),shot=line[1],scene=line[4],title=title,tab=tab,note=note,
           files=[f'../stills/{key}',f'verification/developed/{key}'],sha256=[sha(p)for p in paths],
           y=[round(x,3) for x in lum],spread=[round(float(v.mean()),3)for v in [a,b]],raised=int((b>a).sum())))
    source=(HERE/'lightbook.tmpl').read_text(encoding='utf8')
    assert source.count('/* comparisons */')==1
    data=json.dumps(results,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    (OUT/'light.html').write_text(source.replace('/* comparisons */',data),encoding='utf8')
    (proof/'light.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('Compared',len(results),'views,',len(results)*1920*1080,'pixels')
if __name__=='__main__':make()
