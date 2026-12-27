"""Build the offline visual index from rendered frames and survey/sight.py ID buffers.

The mask is a diagnostic overlay, never composited into the film. This generator
reads the same coverage.tsv used for review, not another copy of the captions.
"""
import argparse,base64,csv,json,sys,re
from pathlib import Path
from html import escape
from functools import lru_cache
import numpy as np
from PIL import Image,ImageFilter,ImageChops
from lettering import ROOT
from coverage import tc,table
from itinerary import takes
import indexdata
from finish import read_decoded

def map_svg(plan):
    # Draw the distributable site extract in the same local metres as the
    # scene. Site centres for the location marks come from footprints.tsv.
    def points(coords):
        return ' '.join(f'{x:.1f},{-y:.1f}' for x,y in coords)
    def boundary(i):
        return f'<polygon points="{points(plan[i][2])}"/>'
    base=boundary('303')
    roads=[];shapes=[];lawns=[]
    for k,(_,tags,poly) in plan.items():
        if k=='303':continue
        if tags.get('highway'):
            size=10 if tags['highway'] in ('residential','tertiary','secondary','primary') else 4
            roads.append(f'<polyline points="{points(poly)}" stroke-width="{size}"/>')
        elif tags.get('building') and k!='1279':
            shapes.append(boundary(k))
        elif tags.get('leisure') or tags.get('landuse')=='grass':
            lawns.append(boundary(k))
    return f'''<svg viewBox="-701 -235 1163 759" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="位置示意，图上为北">
    <defs><clipPath id="site">{base}</clipPath></defs>
    <g fill="#334a4e" stroke="#92a79c" stroke-width="3">{base}</g>
    <g clip-path="url(#site)">
    <g fill="#526d64">{''.join(lawns)}</g>
    <g fill="none" stroke="#1c333c">{''.join(roads)}</g>
    <g fill="#90a8a3" stroke="#33464a" stroke-width="2">{''.join(shapes)}</g>
    </g>
    <g font-size="41" font-weight="600" fill="#ebd5a1"><text x="366" y="385">北</text><path d="M 385 296l-18 41 18-9 18 9z"/><text x="-251" y="461">200 m</text><path d="M-270 469v10h200v-10" fill="none" stroke="currentColor" stroke-width="4"/></g>
    <g id="pin"><circle r="49" fill="none" stroke="#ffdf90" stroke-width="6"/><circle r="17" fill="#ffe19d" stroke="#142635" stroke-width="9"/></g></svg>'''

@lru_cache(6)
def load_buffer(path):
    with np.load(path) as data:return np.abs(data['ids'])

def highlighter(mask):
    # Work on a square-pixel raster. No dilation of the actual footprint.
    inside=Image.fromarray(mask.astype('uint8')*255)
    # Fine foliage creates many subpixel holes. Draw a single legible rim
    # on the larger contour and preserve the unsmoothed coverage inside it.
    coarse=inside.filter(ImageFilter.GaussianBlur(1.55)).point(lambda x: 255 if x>145 else 0)
    if not coarse.getbbox():coarse=inside
    edge=ImageChops.subtract(coarse.filter(ImageFilter.MaxFilter(3)),
                             coarse.filter(ImageFilter.MinFilter(3)))
    out=Image.new('RGBA',inside.size,(7,17,24,106))
    out.paste((255,212,115,16),mask=inside)
    out.paste((255,220,123,226),mask=edge)
    return out

def supplementary(survey,out,defs,groups):
    """Optional separate perspectives. Do not add them to the film count."""
    if not survey:return {}
    codes=json.loads((survey/'labels.json').read_text(encoding='utf-8'))['groups']
    assert codes==groups
    checks={}
    for key,(eye,aim,mm,f,ids,label,note) in json.loads(defs.read_text(encoding='utf-8')).items():
        path=out.parent.parent/'stills'/(key+'.png')
        with Image.open(path)as image:
            w,h=image.size
            assert w*9==h*16
        surface=load_buffer(survey/'extras'/(key+'.npz'))
        assert surface.shape==(1080,1920)
        for code in ids.split():
            mask=surface==codes.index(code)
            pct=round(float(np.mean(mask)*100),3)
            assert pct>.05,(key,code,pct)
            tile=key+'-'+code+'.png'
            highlighter(mask).save(out/'frames'/tile,optimize=True)
            checks.setdefault(code,[]).append(dict(key=key,label=label,note=note,tile=tile,
                lens=mm,alt=round(eye[2],1),f=f,pct=pct))
    print('SUPPLEMENT',len(checks),'groups',sum(map(len,checks.values())),'visible masks')
    return checks

def plan_view(d,labels,images):
    """The B01 render is the pointer target. Encode first-hit pixels as
    row spans. No cross-origin image reads or web server are needed.
    """
    if d.plan is None:return None
    scene=np.load(d.sight/'B01.npz')
    mask=np.abs(scene['ids'])
    h,w=mask.shape
    with Image.open(d.plan) as im:
        assert (w,h)==im.size and (w,h)==(3840,1920)
        im.convert('RGB').save(images/'campus.jpg',quality=94,subsampling=0,optimize=True)
    y,x=np.nonzero((mask!=np.pad(mask[:,:-1],((0,0),(1,0))))&(mask!=0))
    end_y,end=np.nonzero((mask!=np.pad(mask[:,1:],((0,0),(0,1))))&(mask!=0))
    assert np.array_equal(y,end_y) and np.all(x<=end)
    codes=mask[y,x]
    assert set(codes.tolist())==set(range(1,len(labels)))
    bands=np.stack([codes,y,x,end+1],axis=1).astype('<u2')
    assert int((bands[:,3]-bands[:,2]).sum())==np.count_nonzero(mask)
    return dict(width=w,height=h,metres_per_pixel=float(np.linalg.norm(scene['view'][2])),
                # Geographic north in the rotated campus grid. The B01 camera
                # counteracts the 2-degree grid rotation used by city_prep.py.
                north=round(float(np.rad2deg(np.arctan2(scene['view'][2,:2]@[.0349,.99939],
                                                        scene['view'][3,:2]@[.0349,.99939]))),4),
                codes=labels,spans=base64.b64encode(bands.tobytes()).decode('ascii'))

def main(d):
    rows=table(d.table)
    dims=json.loads((d.sight/'labels.json').read_text())
    data=json.loads((ROOT/'data/site.json').read_text())
    sites={r[0]:r for r in table(d.footprints)}
    d.out.mkdir(parents=True,exist_ok=True)
    images=d.out/'frames';images.mkdir(exist_ok=True)
    links=[];generated=set();masks=0
    for r in rows:
        k,region,kind,desc,ns,start,stop,first,last,title,body,refs,fr,area,wall,*other=r
        option,details=r[-2:]
        if not d.preview:
            assert option!='待复看' and details and option,(k,ns)
        key=f'{k}-{first or "out"}'
        if not first and fr:
            shot=next(i for i,t in enumerate(takes,1) if t.start<=int(fr)<=t.end)
            ns=f'{shot:02}'
            take=takes[shot-1]
            first,last=str(take.start),str(take.end)
            start,stop=tc(take.start),tc(take.end)
        if not first:
            fr=None
            if d.preview:continue
        else:
            fr=int(fr) if fr else (int(first)+int(last))//2
            shot=next(i for i,t in enumerate(takes,1) if t.start<=fr<=t.end)
            path=Path(f'{shot:03}')/f'{fr:04}.png'
            if d.preview and d.raw and not (d.raw/path).exists():continue
            if fr not in generated:
                if d.raw:
                    with Image.open(d.raw/path)as img:im=img.convert('RGB')
                else:
                    [(index,im)]=read_decoded(d.clean,1920,1080,fr,fr)
                    assert index==fr
                assert im.width*9==im.height*16
                im.thumbnail((1344,756),getattr(Image,'Resampling',Image).LANCZOS)
                im.save(images/f'{fr}.jpg',quality=93,subsampling=0,optimize=True)
                generated.add(fr)
        if area:
            index=dims['groups'].index(k)
            mask=load_buffer(d.sight/'shots'/f'{fr}.npz')==index
            assert np.count_nonzero(mask)>0 and abs(mask.mean()*100-float(area))<.002
            highlighter(mask).save(images/f'{key}.png',optimize=True)
            masks+=1
        cx,cy=sites[k][15:17]
        if not (cx and cy):cx,cy=sites[k][13:15]
        caption=indexdata.public_name(k,desc)
        links.append(dict(code=k,key=key,kind=kind,desc=caption,shots=ns,clock=start,end=stop,
                    first=int(first or 0),last=int(last or 0),frame=fr,when=tc(fr) if fr else '',
                    title=title,sub=body,basis=refs,area=area,wall=wall,
                    status=option,details=details,also=r[20],
                    x=float(cx) if cx else None,y=-float(cy) if cy else None))
    assert len({x['key']for x in links})==len(links)
    template=Path(__file__).with_name('atlas.html').read_text(encoding='utf-8')
    template=template.replace('/* viewer */',Path(__file__).with_name('plan.js').read_text(encoding='utf-8'))
    plan=plan_view(d,dims['groups'],images)
    template=template.replace('/* ortho */',json.dumps(plan,ensure_ascii=False,separators=(',',':')))
    def inline(obj):
        return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    source=indexdata.evidence(d.references,links)
    tracks=indexdata.motion(d.sight/'B01.npz',takes,links) if plan else {}
    doc=template.replace('<!-- campus -->',map_svg(data)).replace('/* records */',inline(links))
    extras=supplementary(d.angles,d.out,d.defs,dims['groups'])
    doc=doc.replace('/* extra angles */',inline(extras))
    doc=doc.replace('/* reader */',Path(__file__).with_name('reader.js').read_text(encoding='utf-8'))
    doc=doc.replace('/* evidence */',inline(source)).replace('/* tracks */',inline(tracks))
    print('LISTS',len(source['notes']),'evidence',len(source['pages']),'source pages',len(tracks),'camera paths')
    (d.out/'index.html').write_text(doc,encoding='utf-8')
    print('ATLAS',len(links),'entries',len(set(x['code']for x in links)),'groups',len(generated),'frames',masks,'overlays')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('sight',type=Path)
    p.add_argument('--references',type=Path,default=ROOT/'docs/references')
    p.add_argument('--table',type=Path,default=ROOT/'docs/post/coverage.tsv')
    p.add_argument('--footprints',type=Path,default=ROOT/'docs/footprints.tsv')
    p.add_argument('--raw',type=Path)
    p.add_argument('--clean',type=Path,default=ROOT/'CUGB-Tour-Clean.mp4')
    p.add_argument('--plan',type=Path,help='Optional B01 orthographic render at native resolution')
    p.add_argument('--angles',type=Path,help='Optional additional masks from survey/angle_ids.py')
    p.add_argument('--defs',type=Path,default=ROOT/'data/angles.json')
    p.add_argument('--out',type=Path,default=ROOT/'docs/atlas')
    p.add_argument('--preview',action='store_true')
    main(p.parse_args())
