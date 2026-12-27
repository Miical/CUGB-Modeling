"""Resolve ambiguous appearance tests with two renders at the film pixel pitch.

Pass the directory of traffic_view.py results. No Blender data are saved.
"""
import os,json,sys
from pathlib import Path
import bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from render import device

def test(folder):
    s=bpy.context.scene
    r=s.render
    assert r.resolution_x==1920 and r.resolution_y==1080 and r.use_motion_blur
    device(os.getenv('DEVICE','OPTIX'),s.cycles)
    s.cycles.samples=int(os.getenv('SPP','512'))
    s.cycles.use_adaptive_sampling=False
    s.cycles.use_denoising=True
    s.cycles.denoiser='OPENIMAGEDENOISE'
    r.resolution_percentage=100
    r.use_border=r.use_crop_to_border=r.use_persistent_data=True
    r.use_compositing=False
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8'
    for q in json.loads((folder/'transitions.json').read_text(encoding='utf-8'))['candidates']:
        if not q['open_rays']:continue
        x0,x1,y0,y1=q['rect']
        if x1<0 or x0>=1920 or y1<0 or y0>=1080:continue
        f=q['frame']
        s.frame_set(f)
        car=s.objects[q['driver']]
        assert not car.hide_render
        left=max(0,min(1920-128,round(.5*(x0+x1)-64)))
        bottom=max(0,min(1080-96,round(1080-.5*(y0+y1)-48)))
        r.border_min_x=(left+.1)/1920
        r.border_max_x=min(1,(left+128+.1)/1920)
        r.border_min_y=(bottom+.1)/1080
        r.border_max_y=min(1,(bottom+96+.1)/1080)
        if os.getenv('CHECK_ID')=='1':
            # Independent primary-ray check. Two colour channels, green
            # for any primary hit, red for the candidate's object index.
            # Raw output, so an all-black red plane really means no hit.
            r.use_compositing=True
            s.use_nodes=True
            s.view_settings.view_transform='Raw'
            s.view_settings.look='None'
            r.dither_intensity=0
            s.cycles.samples=16
            s.cycles.use_denoising=False
            s.view_layers[0].use_pass_object_index=True
            s.frame_set(f)
            for ob in s.objects:ob.pass_index=1
            car.pass_index=2
            nt=s.node_tree
            nt.nodes.clear()
            src=nt.nodes.new('CompositorNodeRLayers')
            rgb=nt.nodes.new('CompositorNodeCombRGBA')
            test=nt.nodes.new('CompositorNodeMath')
            test.operation='GREATER_THAN'
            test.inputs[1].default_value=1.5
            composite=nt.nodes.new('CompositorNodeComposite')
            nt.links.new(src.outputs['IndexOB'],test.inputs[0])
            nt.links.new(test.outputs[0],rgb.inputs[0])
            nt.links.new(src.outputs['IndexOB'],rgb.inputs[1])
            nt.links.new(rgb.outputs[0],composite.inputs['Image'])
            r.filepath=str((folder/(str(f)+'-id.png')).resolve())
            bpy.ops.render.render(write_still=True,scene=s.name)
            print('CROP ID',f,car.name,left,1080-bottom-96,flush=True)
            continue
        attrs=['visible_'+a for a in ('camera','diffuse','glossy','transmission','shadow','volume_scatter')]
        values={k:getattr(car,k)for k in attrs if hasattr(car,k)}
        for label,original in [('on',True),('off',False)]:
            for k,v in values.items():setattr(car,k,v and original)
            r.filepath=str((folder/(str(f)+'-'+label+'.png')).resolve())
            bpy.ops.render.render(write_still=True,scene=s.name)
            print('CROP',f,label,car.name,left,1080-bottom-96,flush=True)
        for k,v in values.items():setattr(car,k,v)
if __name__=='__main__':
    test(Path(sys.argv[sys.argv.index('--')+1]))
