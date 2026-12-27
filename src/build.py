"""Rebuild the complete campus and animation with stock Blender 4.5.9 LTS.

blender -b -t 12 --factory-startup --disable-autoexec --python-exit-code 1 \
   -P src/build.py -- --out build/CUGB-Campus.blend

This job creates a new main database. It does not render or call the network.
"""
import argparse
import sys
import time
import os
import importlib
from pathlib import Path
import bpy
SRC=Path(__file__).resolve().parent
ROOT=SRC.parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(SRC))

# The order keeps shared material, mesh and distribution registries consistent.
# The smaller helpers are imported by site modules, not separate construction steps.
PHASES=[
    ('学院路与教学区','campus mainhall east eastgarden school groves library skeleton minerals'),
    ('运动场与博物馆','sport stand cliff gym yifu'),
    ('校园东南与北侧','south civic services academy researchhall lab opticslab crystalclass petroscope'),
    ('宿舍区与生活服务','residence19 residence18 residence17 residence12 clothesline brickhalls pink conference'),
    ('步行空间与庭院','avenues oldcourt library_walk spring primary dining clinic lowhall summer xin'),
    ('社区与校门','homes families northeast jing streets roadkit zhongbei limits renewal'),
    ('交通与校外建筑','corridor transit urban district city'),
    ('植被检查与人物车流','clearance life campus_cast october magpie upstairs readers portrait traffic riders training runners relief surfaces'),
    ('实习簿 · 独立摄影台','fieldnotes ginkgolight')
]

def run():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=ROOT/'CUGB-Campus.blend')
    parser.add_argument('--samples',type=int,default=144)
    parser.add_argument('--sky',type=int,default=4096)
    parser.add_argument('--table',type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if args.out.suffix!='.blend':raise ValueError('Output filename must end with .blend')
    if bpy.app.version[:2]!=(4,5):raise RuntimeError('Use the Blender 4.5 LTS Python API')
    t=time.monotonic()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from core import scene,log,typeset
    import materials,craft,lighting,edition
    materials.palette()
    craft.factory()
    for label,batch in PHASES:
        log('阶段',label)
        for name in batch.split():
            log('建模',name)
            importlib.import_module(name).build()
    typeset()
    log('几何体完成',len(scene.objects),'物体')
    edition.assemble(lighting.build(args.sky),args.samples)
    edition.archive(args.out)
    if args.table:
        args.table.parent.mkdir(parents=True,exist_ok=True)
        args.table.write_text(edition.breakdown(),encoding='utf8')
    log('总计',round(time.monotonic()-t,1),'秒')

if __name__=='__main__':run()
