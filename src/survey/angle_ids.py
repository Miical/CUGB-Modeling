"""Static visibility check for the optional additional cameras.
Use the same RAYS library as sight.py. Run inside the opened campus.
"""
from pathlib import Path
import os,sys,json,bpy
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'src'))
os.environ['PLAN_ONLY']='1'
os.environ['WIDTH']='1920'
# Importing sight alone does not upload any geometry to the ray library.
assert len(sys.argv)-sys.argv.index('--')==2,'Pass the output directory only'
from survey import sight
from survey.angles import add
from mathutils import Vector
sight.install()
(sight.out/'labels.json').write_text(json.dumps(dict(shape=[sight.h,sight.w],groups=sight.label),ensure_ascii=False))

rows=json.loads((root/'data/angles.json').read_text(encoding='utf-8'))
col,cameras=add(rows)
def perspectives():
    for key,(eye,aim,mm,f,ids,name,note) in rows.items():
        camera=cameras[key]
        ray=camera.rotation_euler.to_matrix()@Vector((0,0,-1))
        assert (ray-(Vector(aim)-Vector(eye)).normalized()).length<.00001
        assert abs(camera.data.lens-mm)<.0001 and camera.data.sensor_width==36.
        yield key,key,sight.data(eye,aim,mm)

sight.run('extras',perspectives(),True)
print('ANGLE IDS OK',len(rows),flush=True)
