"""Generate a completely local viewing copy of the shot and sound index.

Run from normal Python, using decoded frames from the clean master or saved
RGB frames. The JPEGs are for navigation only. No frames are written back
to the film or to the 3D project.
"""
from pathlib import Path
from collections import Counter
from PIL import Image
import argparse,csv,json,re,sys
from lettering import ROOT,load
from finish import read_decoded
from itinerary import takes
from indexdata import public_name,motion

def records(p):
    with p.open(encoding='utf-8') as f:
        return list(csv.reader(f,delimiter='\t'))[1:]

def chapters():
    # The VSE script imports bpy. Read the one literal with Python's AST.
    import ast
    src=Path(__file__).with_name('edit.py')
    tree=ast.parse(src.read_text(encoding='utf-8'))
    node=next(e for e in tree.body if type(e)==ast.Assign and getattr(e.targets[0],'id','')=='CHAPTERS')
    return ast.literal_eval(node.value)

# Particularly helpful pictures when using the index as a printed contact sheet.
FRAMES={1:38,2:112,3:157,4:237,5:368,6:432,7:502,8:586,9:674,10:776,12:899,15:1151,
        21:1558,23:1737,26:1930,27:2114,30:2326,34:2468,38:2804,42:3106,44:3266,
        55:4199,58:4671,64:5368,66:5609,67:5821}
def build(root):
    groups=records(root/'docs/post/coverage.tsv')
    rows=records(root/'docs/shots.tsv')
    locations=load(root/'docs/post/places.tsv')
    cues=records(root/'sound/cues.tsv')
    assert len(takes)==len(rows) and max(s.end for s in takes)==takes[-1].end
    notes=[]
    parts=chapters()
    for n,s in enumerate(takes,1):
        if n in parts:section=parts[n]
        span,no,tc,seconds,title,code,focal,travel,sun,move=rows[n-1]
        assert (int(no),code,span)==(n,s.code,f'{s.start}–{s.end}')
        mid=FRAMES.get(n,(s.start+s.end)//2)
        if mid<s.start or mid>s.end:raise ValueError((n,mid,span))
        entry=dict(no=n,start=s.start,end=s.end,title=title,section=section,focus=focal,
                   distance=travel,move=move,frame=mid,when=tc,seconds=seconds,cards=[],sounds=[])
        for card in locations:
            if card.last<s.start or card.first>s.end:continue
            sites=[]
            for rec in groups:
                key,desc=rec[0],rec[3]
                if rec[7]!=str(card.first) or rec[9]!=card.title:continue
                sites.append([key+'-'+str(card.first),public_name(key,desc),rec[21]])
            entry['cards'].append([card.first,card.last,card.title,card.body,sites])
        entry['around']=[]
        for rec in groups:
            if rec[7] or not rec[12]:continue
            f=int(rec[12])
            if s.start<=f<=s.end:
                entry['around'].append([rec[0]+'-out',public_name(rec[0],rec[3]),rec[21],f,float(rec[17])])
        entry['around'].sort(key=lambda r:(r[-1],r[3]))
        for idx,cue in enumerate(cues,1):
            track,src,label,x,y=cue[:5]
            inside=max(float(x)*24+1,s.start)<min(float(y)*24+1,s.end+1)
            if track=='Foley':
                if not cue[12]:raise ValueError(idx)
                f=int(float(cue[12])+.5)
                if not s.start<=f<=s.end:continue
            elif inside:
                f=max(int(float(x)*24+1.5),s.start)
                f=min(f,s.end)
            else:continue
            entry['sounds'].append([track,label,f,src,idx])
        notes.append(entry)
    assert len({v[4]for r in notes for v in r['sounds']})==len(cues)
    return notes

def save_cards(opts,notes):
    out=opts.out/'docs/frames'
    out.mkdir(exist_ok=True,parents=True)
    frames={r['frame']:r['no']for r in notes}
    def store(im,f):
        im=im.convert('RGB')
        assert im.width*9==im.height*16
        if im.width>960:
            im=im.resize((960,540),Image.Resampling.LANCZOS if hasattr(Image,'Resampling')else Image.LANCZOS)
        im.save(out/f'{f:04}.jpg',quality=91,optimize=True,subsampling=0)
    if opts.raw:
        for f,j in frames.items():
            with Image.open(opts.raw/f'{j:03}'/f'{f:04}.png')as img:store(img,f)
    else:
        for f,im in read_decoded(opts.clean,1920,1080,1,notes[-1]['end']):
            if f in frames:store(im,f)
    assert all((out/f'{f:04}.jpg').is_file()for f in frames)

def main(d):
    notes=build(d.root)
    # These two series have different origins. Film stills come from the
    # actual timeline. Split views compare a separate pair of still renders.
    prints=d.root/'stills/film/index.tsv'
    if prints.is_file():
        for f,k,_,light,filename,*_ in records(prints):
            row=notes[int(k)-1]
            assert row['start']<=int(f)<=row['end'] and filename==f'{int(f):04}.png'
            if (prints.parent/filename).is_file():
                row.setdefault('prints',[]).append([int(f),filename,light])
    pairs=d.root/'docs/verification/light.json'
    if pairs.is_file() and (d.root/'docs/light.html').is_file():
        for entry in json.loads(pairs.read_text(encoding='utf-8')):
            row=notes[int(entry['shot'])-1]
            assert row['start']<=entry['frame']<=row['end']
            row['compare']=entry['frame']
    if not d.html_only:save_cards(d,notes)
    src=Path(__file__).with_name('filmguide.html').read_text(encoding='utf-8')
    payload=json.dumps(notes,separators=(',',':'),ensure_ascii=False,allow_nan=False).replace('<',r'\u003c')
    assert src.count('/* shots */')==1
    text=src.replace('/* shots */',payload)
    basis=d.plan or d.root/'data/plan-view.json'
    outside=[dict(area=True,frame=t.start)for t in takes
             if t.code not in ('room','ocular','stage','polar','fossil','route','letter')]
    ways=motion(basis,takes,outside)
    import numpy as np
    if basis.suffix=='.json':
        params=json.loads(basis.read_text(encoding='utf8'))
        h,w=params['ids_shape']
        scale=np.linalg.norm(params['view'][2])
    else:
        with np.load(basis)as z:
            h,w=z['ids'].shape;scale=np.linalg.norm(z['view'][2].astype(float))
    data=dict(width=w,height=h,scale=float(scale),tracks={key:v['way']for key,v in ways.items()})
    js=Path(__file__).with_name('locate.js').read_text(encoding='utf8')
    text=text.replace('/* route script */',js).replace('/* map data */',json.dumps(data,separators=(',',':'),allow_nan=False))
    d.out.mkdir(exist_ok=True,parents=True)
    (d.out/'index.html').write_text(text,encoding='utf-8')
    print('FILM',len(notes),'shots',len(chapters()),'chapters',
          len({s[4]for n in notes for s in n['sounds']}),'cues',
          len({site[0]for n in notes for note in n['cards']for site in note[4]}),'caption links',
          sum(len(n['around']) for n in notes),'additional locations')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=ROOT)
    p.add_argument('--plan',type=Path,help='Use B01.npz after changing the plan camera')
    p.add_argument('--raw',type=Path)
    p.add_argument('--clean',type=Path,default=ROOT/'CUGB-Tour-Clean.mp4')
    p.add_argument('--out',type=Path,default=ROOT)
    p.add_argument('--html-only',action='store_true')
    main(p.parse_args())
