"""Lay out an editable, entirely relative companion to the 3D project.

blender -b -t 6 --factory-startup --app-template Video_Editing --disable-autoexec \
  --python-exit-code 1 -P src/post/edit.py -- --out CUGB-Edit.blend
Run after plates.py, the sound mix and the verified clean film.
"""
from pathlib import Path
import argparse,sys,bpy,csv,json,hashlib,os
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from cugb_meta import AUTHOR,credit
CHANNELS=['','原创音乐','环境声','动作拟音','校园 · 画面','地名 · 左下','地名 · 右下','地名 · 左上','地名 · 右上']
TITLE={'LB':5,'RB':6,'LT':7,'RT':8}
SOUND=['Music','Ambience','Foley']
CHAPTERS={1:'01 · 一叶',4:'02 · 破晓',13:'03 · 雨后',21:'04 · 一片岩石',27:'05 · 求索',
          36:'06 · 骑向图书馆',43:'07 · 野簿上的路',46:'08 · 回到院子',54:'09 · 邻里',
          59:'10 · 向上',64:'11 · 灯下',67:'12 · 西山'}

def display_name(text):
    return text.encode('utf-8')[:62].decode('utf-8','ignore')

def inputs(root):
    with (root/'docs/shots.tsv').open(encoding='utf8')as f:
        r=csv.reader(f,delimiter='\t');next(r)
        shots=[]
        for span,k,_,_,title,*etc in r:
            a,b=map(int,span.split('–'))
            assert a==(shots[-1][1]+1 if shots else 1)and int(k)==len(shots)+1
            shots.append((a,b,display_name(k+' · '+title)))
    plates=root/'data/plates'
    cards=json.loads((plates/'plates.json').read_text(encoding='utf-8'))
    return shots,cards

def configure(root,out):
    def rel(path):
        assert path.is_file(),path
        return '//'+os.path.relpath(path,out.parent).replace(os.sep,'/')
    shots,notes=inputs(root)
    video=root/'CUGB-Tour-Clean.mp4'
    s=bpy.context.scene
    assert all(o.type=='CAMERA'for o in bpy.data.objects) and bpy.context.workspace.name=='Video Editing','Use --app-template Video_Editing'
    credit(s)
    s.name='去往山河的路 · 画面与声音'
    s.frame_start=1;s.frame_end=shots[-1][1];s.frame_step=1
    r=s.render
    r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
    r.fps=24;r.fps_base=1
    r.use_sequencer=True;r.use_compositing=False;r.use_motion_blur=False
    r.filepath='//renders/edit-'
    r.image_settings.file_format='FFMPEG'
    r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.audio_codec='AAC'
    r.ffmpeg.audio_bitrate=320;r.ffmpeg.audio_mixrate=48000;r.ffmpeg.audio_channels='STEREO'
    r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
    s.view_settings.view_transform='Standard';s.view_settings.look='None'
    s.sequencer_colorspace_settings.name='sRGB'
    s.sync_mode='AUDIO_SYNC';s.use_audio=True;s.use_audio_scrub=False;s.audio_volume=1
    editor=s.sequence_editor_create()
    strips=editor.strips
    assert not len(strips)
    for i,name in enumerate(CHANNELS[1:],1):editor.channels[i].name=name
    for ch,key in enumerate(SOUND,1):
        file=root/'sound'/(key+'.wav')
        strip=strips.new_sound(CHANNELS[ch],file.relative_to(root).as_posix(),ch,1)
        assert strip.frame_duration==s.frame_end,(key,strip.frame_duration)
        strip.sound.filepath=rel(file)
        strip.volume=1.;strip.show_waveform=True;strip.color_tag='COLOR_0'+str(ch+3)
        strip.select=False
    print('EDIT stems',len(strips),flush=True)
    hue=0
    for n,(a,b,title) in enumerate(shots,1):
        if n in CHAPTERS:
            s.timeline_markers.new(CHAPTERS[n],frame=a)
            hue=(hue+1)%4
        strip=strips.new_movie(title,video.relative_to(root).as_posix(),9,1,fit_method='FIT')
        assert strip.frame_duration==s.frame_end and abs(strip.fps-24)<.00001
        strip.frame_offset_start=a-1
        strip.frame_offset_end=s.frame_end-b
        strip.channel=4
        strip.filepath=rel(video)
        strip.blend_type='REPLACE'
        strip.color_tag=('COLOR_04','COLOR_05','COLOR_06','COLOR_07')[hue]
        strip.select=False
        assert (strip.frame_final_start,strip.frame_final_end,strip.channel)==(a,b+1,4)
        if n%15==0:print('EDIT picture',n,flush=True)
    for j,note in enumerate(notes,1):
        path=root/'data/plates'/note['file']
        assert note['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
        ch=TITLE[note['anchor']]
        a,b=note['start'],note['end']
        strip=strips.new_image(display_name(f'{j:02} · '+note['label']),path.relative_to(root).as_posix(),ch,a)
        strip.directory=rel(path).rsplit('/',1)[0]+'/'
        strip.frame_final_duration=b-a+1
        strip.blend_type='ALPHA_OVER';strip.color_tag='COLOR_03';strip.alpha_mode='STRAIGHT'
        assert (strip.frame_final_start,strip.frame_final_end,strip.channel)==(a,b+1,ch)
        for frame,level in note['alpha']:
            strip.blend_alpha=level
            assert strip.keyframe_insert('blend_alpha',frame=frame,group='地名淡入淡出')
        strip.select=False
    for fc in s.animation_data.action.fcurves:
        for pt in fc.keyframe_points:pt.interpolation='LINEAR'
        fc.update()
    print('EDIT titles',len(notes),flush=True)
    start=next((t for t in strips if t.type=='MOVIE'and t.frame_final_start<=237<t.frame_final_end))
    editor.active_strip=start;start.select=True;s.frame_set(237)
    t=bpy.data.texts.new('00 · 剪辑使用说明')
    t.write(f"""去往山河的路　中国地质大学（北京）学院路校区
作者　{AUTHOR}
这是独立后期时间线。建模、调整相机与灯光请打开 CUGB-Campus.blend。
请保留本文件与 CUGB-Tour-Clean.mp4、data/plates 和 sound 的相对位置。
第 1 至 3 通道是音乐、环境和拟音，推子均为 1 时重现母带的三个分轨。
第 4 通道是按切点拆分的 67 段干净影片，共用同一视频文件。
第 5 至 8 通道是四角地名，可隐藏、移动、调透明度或替换图片。
修改汉字可编辑 docs/post/places.tsv，再运行 src/post/plates.py。
改时长或重新构建时间线前请另存工程，脚本不会保留人工调整。
默认从片名附近打开。跳到 1 帧回到开头，鼠标悬停在剪辑区按 Home 可看全片。
电影主版以原始渲染帧制作，编辑工程使用压缩过的干净影片作底片。
若再次导出，色彩、字幕透明度和编码噪声与主片可能有轻微差异。
""");t.cursor_set(0)
    for area in bpy.context.screen.areas:
        if area.type=='SEQUENCE_EDITOR':
            v=area.spaces.active
            v.show_region_ui=False
            if v.view_type=='SEQUENCER':
                region=next(x for x in area.regions if x.type=='WINDOW')
                with bpy.context.temp_override(area=area,region=region):
                    if bpy.ops.sequencer.view_all.poll():bpy.ops.sequencer.view_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
    print('EDIT saved',len(strips),out,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=ROOT)
    p.add_argument('--out',type=Path,default=ROOT/'CUGB-Edit.blend')
    d=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else [])
    out=d.out.resolve()
    assert out.suffix=='.blend'and out.name!='CUGB-Campus.blend'
    if out.exists():raise FileExistsError(out)
    # Resolve from the media directory from the outset. Long absolute input
    # paths can survive in unused fields of otherwise portable strips.
    media=d.root.resolve()
    previous=Path.cwd()
    try:
        os.chdir(media)
        configure(media,out)
    finally:
        os.chdir(previous)
