"""Prepare the independent Blender video editor's transparent title cards.

The burned-in MP4 is made directly from the same typeset tiles in lettering.py.
This script does not read the movies. Update docs/post/places.tsv, then run
this script again to revise individual labels. Run edit.py if retiming them.
"""
import argparse,json,hashlib
from pathlib import Path
from PIL import Image
from lettering import ROOT,DATA,load,plate

def build(out,source):
    out.mkdir(parents=True,exist_ok=True)
    notes=[]
    for j,note in enumerate(load(source),1):
        canvas=Image.new('RGBA',(1920,1080))
        im,xy=plate(note)
        canvas.paste(im,xy)
        path=out/f'{j:02}.png'
        temp=path.with_suffix('.part.png')
        canvas.save(temp,compress_level=7)
        temp.replace(path)
        # Piecewise-linear keys reproduce note.opacity on every displayed frame.
        keys=[[i,round(note.opacity(i),8)] for i in range(note.first,note.last+1)
              if i in (note.first,note.last) or
              min(note.opacity(i-1),note.opacity(i),note.opacity(i+1))<1.]
        notes.append(dict(label=note.title,desc=note.body,anchor=note.anchor,
                          start=note.first,end=note.last,alpha=keys,file=path.name,
                          sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    (out/'plates.json').write_text(json.dumps(notes,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    print('PLATES',len(notes),'1920 x 1080 RGBA')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=ROOT/'data/plates')
    p.add_argument('--places',type=Path,default=DATA)
    a=p.parse_args()
    build(a.out,a.places)
