"""Optional code-point coverage test for project.py's glyphs.tsv.

Run with regular Python and fontTools. The Blender file and build do not
depend on this library. Checks hidden variants as well as visible labels.
It cannot test legibility, interpretation of handwriting or line spacing.
"""
import argparse
from pathlib import Path
from collections import defaultdict
from fontTools.ttLib import TTFont


def run():
    parser=argparse.ArgumentParser()
    parser.add_argument('table',type=Path)
    args=parser.parse_args()
    fonts={}
    digits=defaultdict(set)
    for file in sorted((Path(__file__).resolve().parents[2]/'data/fonts').glob('*tf')):
        with TTFont(file) as face:
            cmap=set(face.getBestCmap())
            for k in (1,4,6):
                name=face['name'].getDebugName(k)
                if name:
                    fonts[name]=cmap
    fonts['DejaVu Serif Book']=fonts['DejaVu Serif']
    rows=args.table.read_text(encoding='utf8').splitlines()
    missing=[]
    for row in rows:
        name,words=row.split('\t',1)
        digits[name].update(words)
        gap={c for c in words if ord(c) not in fonts[name]}
        if gap:
            missing.append([name,sorted(gap),words])
    # Original bitmaps made by credits.py. Other overlays use Noto.
    digits['Ma Shan Zheng Regular'].update('去往山河的路北地')
    digits['Noto Sans CJK SC Medium'].update('中国地质大学（北京）学院路二十九号校区三维重建简化与估高©')
    for f,s in sorted(digits.items()):
        if not set(map(ord,s))<=fonts[f]:
            print('unmapped',f,sorted(c for c in s if ord(c) not in fonts[f]))
        print(f,len(s))
    if missing or any(not set(map(ord,s))<=fonts[f] for f,s in digits.items()):
        raise SystemExit(repr(missing))
    print('PASS',len(rows),'text objects',len(digits),'fonts')


if __name__=='__main__':
    run()
