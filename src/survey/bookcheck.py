"""Verify the film notebook's pictures using pypdfium2 + Pillow.
The JPEG streams should match those produced by album.py with matching
Pillow and libjpeg versions. Other JPEG encoders may differ byte by byte.
"""
from pathlib import Path
from hashlib import sha256
import argparse, csv, json, io, importlib.metadata
import pypdfium2 as pdf
from PIL import Image,features

ROOT=Path(__file__).resolve().parents[2]

def check(pdf_file,index):
    data=list(csv.DictReader(index.open(encoding='utf8'),delimiter='\t'))
    result=dict(pdf=sha256(pdf_file.read_bytes()).hexdigest(),album=sha256(index.read_bytes()).hexdigest(),
        versions={'Pillow':importlib.metadata.version('Pillow'),'jpeg':features.version('jpg'),
        'pypdfium2':importlib.metadata.version('pypdfium2')},images=[])
    doc=pdf.PdfDocument(pdf_file)
    expected=json.loads((ROOT/'PROJECT.json').read_bytes())['author']
    result['author']=doc.get_metadata_dict().get('Author')
    if not expected or result['author']!=expected:
        raise ValueError('Missing PDF author')
    if len(doc)!=22 or len(data)!=57:
        raise ValueError('Expected the complete 22-page album with 57 views')
    for j,p in enumerate(doc,1):
        try:
            if j==1:
                text=p.get_textpage().get_text_bounded()
                if '作者'+expected not in ''.join(text.split()):
                    raise ValueError('Missing cover credit')
            rows=[r for r in data if int(r['page'])==j]
            images=list(p.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE]))
            if not rows or len(images)!=len(rows):
                raise ValueError('Image count',j,len(images),len(rows))
            for i,row in zip(images,rows):
                embedded=bytes(i.get_data())
                name=row['png']
                if name!=Path(name).name or not name.endswith('.png'):
                    raise ValueError('Image name')
                src=(ROOT/'stills'/name).read_bytes()
                if sha256(src).hexdigest()!=row['sha256']:
                    raise ValueError('Source',name)
                enc=io.BytesIO()
                with Image.open(io.BytesIO(src)) as im:
                    if im.size!=i.get_px_size() or im.mode!='RGB':
                        raise ValueError('Image dimensions or mode',j,name)
                    im.save(enc,format='JPEG',quality=96,subsampling=0,optimize=True)
                if enc.getvalue()!=embedded or i.get_filters()!=['DCTDecode']:
                    raise ValueError('Different encoding or picture',j,name)
                with Image.open(io.BytesIO(embedded))as im:
                    im.load()
                    if im.size!=i.get_px_size():
                        raise ValueError('Embedded dimensions',j,name)
                result['images'].append(dict(page=j,png=name,size=list(i.get_px_size()),
                                        jpeg=sha256(embedded).hexdigest()))
        finally:
            p.close()
    doc.close()
    print('Verified',len(result['images']),'embedded pictures',result['versions'])
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pdf',type=Path,default=ROOT/'docs/CUGB-Frames.pdf')
    p.add_argument('--index',type=Path,default=ROOT/'docs/verification/album.tsv')
    p.add_argument('--out',type=Path)
    args=p.parse_args()
    result=check(args.pdf,args.index)
    if args.out:
        args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
