import sys,bpy,json
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
D=Path(sys.argv[sys.argv.index('--')+1])
D.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
from core import *
import riders as ri,materials,craft
materials.palette();craft.factory();ri.person.init();ri.cyclespot.palette_bike();ri.transmission.paint()
all_keys=[]
for k in range(2):
 b=ri.Cyclist(k);r,L,gear,period,phase=ri.designs[k]
 by,bz,len0,hy,hz,gy,gz=ri.fits[k]
 keys={}
 for s in (-1,1):
  ids=b.bind['foot',s];a=b.raw[ids]
  support=[j for j in ids if abs(b.raw[j,1]-.13)<1e-6 and abs(b.raw[j,2])<1e-6]
  assert len(support)==2
  fingertip=b.bind['hand',s]
  keys[str(s)]={'shoe':support,'shoeX':float(b.raw[support,0].mean())*b.scale,
                'grasp':fingertip,'grip':(s*ri.GRIP,gy,gz)}
 keys['hip']=b.bind['hip'];keys['seat']=hz-.083*b.scale;keys['axle']=r;keys['length']=L
 keys['phase']=phase;keys['period']=period
 keys['Y']=hy
 flush('discard',True)
 all_keys.append(keys)
 print(k,keys['-1']['shoe'],keys['1']['shoe'],keys['seat'])
(D/'keypoints.json').write_text(json.dumps(all_keys))
