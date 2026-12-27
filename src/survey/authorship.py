"""Read back saved author properties. Run with factory settings, autoexec disabled.
blender -b --factory-startup --disable-autoexec --python-exit-code 1 \
 -P src/survey/authorship.py -- CUGB-Campus.blend build/campus.json
Use the other three .blend paths in turn. No Blender file is saved.
"""
import argparse
import json
import sys
from pathlib import Path
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cugb_meta import AUTHOR, PROJECT


def verify(item):
    assert item['作者'] == item['author'] == AUTHOR, item.name
    assert item['project'] == PROJECT['name']
    assert item['version'] == PROJECT['version']
    assert item['original_work_license'] == PROJECT['license']
    assert item['third_party_terms'] == PROJECT['third_party_notices']


def inspect(path):
    key = next(k for k in ('campus', 'edit', 'collections', 'views')
               if path.name == Path(PROJECT[k]).name)
    result = dict(path=PROJECT[key], author=AUTHOR, license=PROJECT['license'],
                  version=PROJECT['version'], blender=bpy.app.version_string)
    if key in ('campus', 'edit'):
        bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
        items = list(bpy.data.scenes)
        assert len(items) == (3 if key == 'campus' else 1)
        for scene in items:
            verify(scene)
        guides = [t for t in bpy.data.texts if t.name.startswith('00 · ')]
        assert len(guides) == 1 and AUTHOR in guides[0].as_string()
        result.update(scenes=sorted(s.name for s in items), guide=guides[0].name)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        with bpy.data.libraries.load(str(path), link=False) as (source, target):
            target.collections = list(source.collections)
        items = list(target.collections)
        if key == 'collections':
            assets = [col for col in items if col.asset_data]
            assert len(assets) == 90
            for col in assets:
                verify(col)
                assert col.asset_data.author == AUTHOR
            result['assets'] = len(assets)
        else:
            assert len(items) == 1
            verify(items[0])
            cameras = list(items[0].objects)
            assert len(cameras) == 19
            for camera in cameras:
                assert camera.type == 'CAMERA'
                verify(camera)
            result['cameras'] = len(cameras)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('blend', type=Path)
    parser.add_argument('report', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    entry = inspect(args.blend.resolve(strict=True))
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(entry, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print('CREDIT', entry)
