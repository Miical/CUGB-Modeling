"""Local studio views of the Blender collections, linked to coverage and shot time."""
from pathlib import Path
from PIL import Image
from collections import defaultdict,Counter
import json,csv,argparse,shutil
ROOT=Path(__file__).resolve().parents[2]
def table(p):
    with p.open(newline='',encoding='utf8')as f:
        return list(csv.reader(f,delimiter='\t'))[1:]

def section(text):
    if text in ('公寓','眷楼'):return text
    if text in ('教学科研与办公','实习室','实习构筑','实验室','图书文化'):return '教学与文化'
    if text.startswith('体育'):return '运动'
    if text=='门点':return '校门'
    if text in ('会议接待','医疗与工会','食堂','后勤与校友','小学教学楼与附房','取件棚'):return '社区与服务'
    return '院落与其他'

def build(d):
    cover=defaultdict(list)
    for r in table(d.coverage):cover[r[0]].append(r)
    records=table(d.table)
    assert len(records)==len({o[0]for o in records})==len(cover)==90
    d.out.mkdir(parents=True,exist_ok=True)
    items=[]
    size=None
    for row in records:
        code,name,label,kind,module,shots,roots,objects,unique,meshes,font,curve,lights,empties,mats,x,y,prev,sha=row
        assert name.split()[1]==code and code in cover
        assert (ROOT/'src'/module).is_file(),module
        assert int(objects)==sum(map(int,[meshes,font,curve,lights,empties]))
        if not d.preview:assert all(int(n)>0 for n in prev.split('×'))
        captions=cover[code]
        assert all(c[2]==kind for c in captions)
        # A coverage group may also have separate interior or approach notes.
        windows=[]
        for c in captions:
            f=int(c[12]) if c[12]else ((int(c[7])+int(c[8]))//2 if c[7] else None)
            windows.append(dict(key=code+'-'+(c[7] or 'out'),shots=c[4],frame=f,
                when=c[5],title=c[9],short=c[10],status=c[21],desc=c[-1]))
        fn=code+'.png'
        png=d.pictures/fn
        with Image.open(png) as image:
            assert image.mode=='RGB'and image.width==image.height and image.width>=256
            if size:assert size==image.width
            size=image.width
            assert all(b-a>44 for a,b in image.getextrema()),code
        output=d.out/fn
        if output.resolve()!=png.resolve():shutil.copyfile(png,output)
        items.append(dict(code=code,display=label,col=name,kind=kind,module=module,shots=shots,
            root=roots,objects=int(objects),unique=int(unique),mesh=int(meshes),text=int(font),
            curves=int(curve),lights=int(lights),empty=int(empties),materials=int(mats),x=x,y=y,
            section=section(kind),appearances=windows))
    assert sum(len(v['appearances'])for v in items)==sum(len(v)for v in cover.values())==98
    pack=json.dumps(items,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    page=Path(__file__).with_suffix('.html').read_text(encoding='utf8')
    assert page.count('/* entries */')==1
    (d.out/'index.html').write_text(page.replace('/* entries */',pack),encoding='utf8')
    print('BLOCKS',len(items),size,sum(k['objects']for k in items),Counter(k['section']for k in items))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--table',type=Path,default=ROOT/'docs/verification/blocks.tsv')
    p.add_argument('--coverage',type=Path,default=ROOT/'docs/post/coverage.tsv')
    p.add_argument('--pictures',type=Path,default=ROOT/'docs/blocks')
    p.add_argument('--out',type=Path,default=ROOT/'docs/blocks')
    p.add_argument('--preview',action='store_true')
    build(p.parse_args())
