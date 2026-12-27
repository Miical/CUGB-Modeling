"""Alternate blocking for a low camera that stays by the South Gate.
Run from Blender with the campus open. This changes five walk curves
in memory only. Use Save As to retain the new blocking separately.
Use --check-gate path.json to re-sample the paths, not to save a blend.
"""
from pathlib import Path
import bpy,sys,math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from survey import paths,clearpath
from itinerary import takes

# Move the walking pair to the long outer pavement. The crossing
# student now enters with the first group and follows the long axis.
ROUTES={296:(13.9111,-262.1755,.023,math.pi),
        298:(13.4363,-249.8264,.023,math.pi),
        299:(8.4,-255.3,.023,0.),
        300:(22.7564,-272.142,.098,-math.pi*.5),
        301:(20.2576,-271.9895,.098,-math.pi*.5)}

def apply():
    t=takes[57]
    curves=[]
    for idx,(x,y,z,a) in ROUTES.items():
        actor=bpy.data.objects[f'南门 · 操场外 · 同行 {idx:03d}']
        if (actor['入镜帧'],actor['离镜帧'])!=(t.start,t.end):
            raise ValueError('Expected the original South Gate time span')
        if actor.library or actor.animation_data.action.users!=1:raise ValueError(actor.name)
        speed=actor.data['双步距离 (m)']*actor.scale.x/actor.data['双步帧数']
        for j,(o,v) in enumerate(zip((x,y,z),(-math.sin(a)*speed,math.cos(a)*speed,0.))):
            line=actor.animation_data.action.fcurves.find('location',index=j)
            if [p.co.x for p in line.keyframe_points]!=[t.start-1,t.end+1]:raise ValueError('Modified curves')
            curves.append((actor,a,line,o,v))
    for actor,a,line,o,v in curves:
        actor.rotation_euler.z=a
        for p in line.keyframe_points:
            p.co.y=o+v*(p.co.x-t.start)
            p.interpolation='LINEAR'
        line.update()
    bpy.context.scene.frame_set(t.start)
    print('Alternate South Gate paths in memory',sorted(ROUTES),flush=True)
    if '--check-gate' in sys.argv:
        out=Path(sys.argv[sys.argv.index('--check-gate')+1])
        paths.scan(out,shot=t,stride=1,reach=.352)
        import json
        dg=bpy.context.evaluated_depsgraph_get()
        nearby=clearpath.scan(dg,*clearpath.gather(bpy.context.scene,dg),t,{})
        out.with_suffix('.camera.json').write_text(json.dumps(nearby,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':apply()
