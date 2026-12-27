"""Inspect the saved Blender edit, exercising file resolution, audio and preview output.

Run inside Blender from a reopened CUGB-Edit.blend. The optional exports are
made in the specified *evidence* directory. Nothing is saved to the .blend.
"""
from pathlib import Path
import bpy,sys,json,hashlib,argparse,csv,math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'post'))
sys.dont_write_bytecode=True
from edit import CHANNELS,TITLE,CHAPTERS,SOUND,inputs,display_name

def check(out,stills,mix,proxy):
    root=Path(bpy.data.filepath).parent
    shots,cards=inputs(root)
    s=bpy.context.scene
    editor=s.sequence_editor
    assert not bpy.data.libraries and not bpy.data.cache_files
    assert s.render.use_sequencer and s.render.fps==24 and s.render.fps_base==1
    assert s.use_audio and s.audio_volume==1 and s.frame_start==1 and s.frame_end==shots[-1][1]
    assert [(m.name,m.frame) for m in sorted(s.timeline_markers,key=lambda m:m.frame)]==[
        (name,shots[i-1][0])for i,name in CHAPTERS.items()]
    for i,c in enumerate(CHANNELS[1:],1):
        assert editor.channels[i].name==c and not editor.channels[i].mute
    groups={k:sorted([v for v in editor.strips if v.type==k],key=lambda v:(v.frame_final_start,v.channel)) for k in ('SOUND','MOVIE','IMAGE')}
    assert sum(map(len,groups.values()))==len(editor.strips)==len(shots)+len(cards)+len(SOUND)
    assert all(not t.mute for t in editor.strips)
    assert not any(t.use_module for t in bpy.data.texts)
    def resolve(name,expected):
        assert name=='//'+expected,name
        f=Path(bpy.path.abspath(name))
        assert f.is_file()and f.stat().st_size>0 and f.samefile(root/expected),name
        return f
    def span(o,a,b,ch):
        assert (o.frame_final_start,o.frame_final_end,o.channel)==(a,b+1,ch),(o.name,a,b,ch)
    for i,(o,k)in enumerate(zip(groups['SOUND'],SOUND,strict=True),1):
        span(o,1,s.frame_end,i)
        assert o.volume==1. and not o.sound_offset
        resolve(o.sound.filepath,'sound/'+k+'.wav')
    for o,(a,b,label) in zip(groups['MOVIE'],shots,strict=True):
        span(o,a,b,4)
        resolve(o.filepath,'CUGB-Tour-Clean.mp4')
        assert o.name==label and abs(o.fps-24)<.00001 and o.frame_start==1
        assert o.frame_offset_start==a-1 and o.frame_offset_end==s.frame_end-b
        assert o.frame_duration==s.frame_end and not o.use_reverse_frames
        expect=2 if proxy else 1
        assert o.transform.scale_x==o.transform.scale_y==expect
    perfile={x.elements[0].filename:x for x in groups['IMAGE']}
    assert len(perfile)==len(cards)
    curves={f.data_path:f for f in s.animation_data.action.fcurves}
    assert len(curves)==len(cards)
    err=0.;count=0
    for i,n in enumerate(cards,1):
        o=perfile[n['file']]
        a,b=n['start'],n['end']
        assert o.name==display_name(f'{i:02} · '+n['label']) and o.blend_type=='ALPHA_OVER'
        span(o,a,b,TITLE[n['anchor']])
        f=resolve(o.directory+n['file'],'data/plates/'+n['file'])
        assert hashlib.sha256(f.read_bytes()).hexdigest()==n['sha256']
        curve=curves[o.path_from_id('blend_alpha')]
        actuals=dict(n['alpha'])
        for q in range(a,b+1):
            err=max(err,abs(actuals.get(q,1.)-curve.evaluate(q)));count+=1
    assert err<1e-5,err
    report=dict(file=Path(bpy.data.filepath).name,blender=bpy.app.version_string,frames=s.frame_end,
                fps=s.render.fps,strips={k:len(v)for k,v in groups.items()},relative=True,
                view=s.view_settings.view_transform,sections=len(CHAPTERS),alpha_tests=count,
                alpha_peak_error=err,preview_frames=stills,mixdown=mix,proxy=proxy)
    out.mkdir(parents=True,exist_ok=True)
    if mix:
        target=out/'replay.wav'
        assert bpy.ops.sound.mixdown(filepath=str(target),check_existing=False,container='WAV',
            codec='PCM',channels='STEREO',format='F32',mixrate=48000)=={'FINISHED'}
        assert target.stat().st_size>0
    if stills:
        # Suppress machine-dependent PNG text fields for binary comparisons
        # between two machines or two differently named edit files. Keep the
        # actual frame number, timeline time, camera and scene in each PNG.
        s.render.use_stamp_filename=False
        s.render.use_stamp_date=False
        s.render.use_stamp_render_time=False
        s.render.image_settings.file_format='PNG'
        s.render.image_settings.color_mode='RGB'
        for f in stills:
            s.frame_set(f)
            dest=out/f'{f:04}.png'
            s.render.filepath=str(dest)
            bpy.ops.render.render(write_still=True,scene=s.name)
            assert dest.is_file()
    (out/'edit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('EDIT PASS',report,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path)
    p.add_argument('--stills',nargs='+',type=int,default=[])
    p.add_argument('--mixdown',action='store_true')
    p.add_argument('--proxy',action='store_true')
    d=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    check(d.out.resolve(),d.stills,d.mixdown,d.proxy)
