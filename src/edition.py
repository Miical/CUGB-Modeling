"""Package the animated scene and two linked working views. No handlers."""
from pathlib import Path
import bpy,math,sys,os,json
from mathutils import Vector,Matrix
from core import DB,ROOT,DATA,scene,collection,obj,log
import film,lens
from cugb_meta import AUTHOR,credit
from itinerary import takes,P,M,L
FPS=24

def render_settings(s,samples):
    credit(s)
    r=s.render
    r.engine='CYCLES'
    c=s.cycles
    c.device='GPU'                       # OptiX in the render workers, UI device set by the editor.
    c.samples=samples
    c.use_adaptive_sampling=False
    c.use_denoising=True
    c.denoiser='OPENIMAGEDENOISE'
    c.denoising_use_gpu=False
    c.preview_samples=12
    c.volume_step_rate=4.3
    c.volume_max_steps=72
    c.max_bounces=4
    c.diffuse_bounces=2
    c.glossy_bounces=2
    c.sample_clamp_indirect=3
    c.seed=1952
    c.use_animated_seed=False
    r.resolution_x=1920
    r.resolution_y=1080
    r.resolution_percentage=100
    r.pixel_aspect_x=r.pixel_aspect_y=1
    r.use_motion_blur=True
    r.motion_blur_shutter=.423
    r.use_persistent_data=True
    r.fps=FPS
    r.fps_base=1.
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='8'
    r.image_settings.compression=15
    r.filepath='//renders/tour/'
    s.frame_step=1
    s.render.film_transparent=False
    s.unit_settings.system='METRIC'
    s['作品']='去往山河的路 · 中国地质大学（北京）学院路校区三维重建'
    s['数据']='© OpenStreetMap contributors · openstreetmap.org/copyright · ODbL 1.0 · 3D-GloBFP (Che et al., CC BY 4.0) · Mapzen Skadi / USGS'
    s['阅读']='文本编辑器 → 00 · 使用说明。用场景选择器切换时间轴、取景和总图。'

def fixed(name,lens,eye,aim=None):
    c=DB.cameras.new(name)
    c.clip_start=.076;c.clip_end=65000
    c.sensor_fit='HORIZONTAL';c.sensor_width=36
    c.lens=lens;c.passepartout_alpha=.945
    c.display_size=.41 if eye[2]<10 else 1.7
    o=obj(name,c)
    o.location=eye
    if aim is not None:o.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    return o

def stills():
    collection('13 · 光影与镜头/定机位/地面与空中')
    cams=[]
    for i,t in enumerate(takes,1):
        p,b=t.at(.5)
        o=fixed('A%02d · %s'%(i,t.title),t.lens,p,b)
        lens.configure(o.data,t,still=.5)
        o['建议帧']=(t.start+t.end)//2
        o['地点']=t.title
        cams.append(o)
    collection('13 · 光影与镜头/定机位/对照与总图')
    ref=fixed('R302 · 航拍对照机位',L,P)
    ref.rotation_euler=Matrix(M).to_euler()
    ref['说明']='对照 2025-09-23 的 R302_001，手选控制点重投影见 docs/AUDIT.md。此机位保留估计横滚角。'
    from itinerary import lookouts
    for i,t in enumerate(lookouts,1):
        eye,aim=t.at(.5)
        o=fixed('C%02d · %s'%(i,t.title),t.lens,eye,aim)
        o['地点']=t.title
        o['建议帧']=next(s.start for s in takes if s.code=='fourth')
        o['说明']='独立对照机位，非影片时间线。'
    plans=[]
    for label,x,y,w,az in [('B01 · 正北向上 · 全校',-120,-39,1142,-2),
          ('B02 · 校园道路方向 · 全校',-120,-39,1113,0),
          ('B03 · 东区教学与运动场',195,-36,802,0),
          ('B04 · 中西区与家属区',-313,11,756,0)]:
        o=fixed(label,45,(x,y,1120))
        o.data.type='ORTHO';o.data.ortho_scale=w
        o.rotation_euler.z=math.radians(az)
        o['说明']='按米建立。按制图北向或沿路网旋转。边界及高程有估计，非测绘成果。'
        plans.append(o)
    return cams,plans

def studio(name,cam,frame):
    s=scene.copy()
    s.name=name
    s.use_fake_user=True
    # Keep the two studios free from animation paths targeting film-only
    # overlays, even when Blender linked both slots on scene.copy().
    copies={}
    for owner in [s,s.node_tree]:
        ad=owner.animation_data
        if not ad or not ad.action:continue
        act=ad.action;slot=ad.action_slot.identifier
        if act not in copies:copies[act]=act.copy()
        ad.action=copies[act]
        ad.action_slot=next(item for item in ad.action.slots if item.identifier==slot)
    assert s.world==scene.world and s.node_tree!=scene.node_tree
    for marker in list(s.timeline_markers):s.timeline_markers.remove(marker)
    s.camera=cam
    s.frame_current=frame
    s.render.use_motion_blur=False
    s.sync_mode='NONE'
    s.render.filepath='//renders/studio/'
    return s

def design():
    for i,group in enumerate(sorted(scene.collection.children,key=lambda g:g.name)):
        group.color_tag='COLOR_%02d'%([3,1,2,4,7,4,2,6,3,8,5,6,5][i%13])
        log('集合',group.name,len(group.all_objects))
    for screen in DB.screens:
        for area in screen.areas:
            if area.type=='TEXT_EDITOR':
                area.spaces.active.text=DB.texts.get('00 · 使用说明')
                area.spaces.active.show_word_wrap=True
            if area.type!='VIEW_3D':continue
            v=area.spaces.active
            v.clip_start=.068
            v.clip_end=16000
            v.shading.type='SOLID'
            v.shading.color_type='MATERIAL'
            v.shading.light='STUDIO'
            v.shading.show_cavity=False
            v.overlay.show_overlays=False
            v.region_3d.view_location=(-125,-49,6)
            v.region_3d.view_distance=763
            v.region_3d.view_rotation=(.94476,.32740,0,0)
            v.region_3d.view_perspective='CAMERA'
            v.region_3d.view_camera_zoom=8.558
    win=bpy.context.window
    if win is not None:
        win.scene=scene
    for o in bpy.context.selected_objects:o.select_set(False)
    bpy.context.view_layer.objects.active=scene.camera

def tc(f):
    m,r=divmod(f-1,60*FPS)
    s,t=divmod(r,FPS)
    return f'{m:02d}:{s:02d}:{t:02d}'

def breakdown():
    table=[['帧范围','镜头','入点_分秒帧','时长_秒','地点','机位','焦距_mm','位移_m','太阳参数','运镜']]
    for i,t in enumerate(takes,1):
        table.append([f'{t.start}–{t.end}',f'{i:02d}',tc(t.start),f'{t.length/FPS:.3f}',t.title,t.code,
                      f'{t.lens:.2f}',f'{t.travel():.2f}',f'{t.sun:.3f}',t.move])
    return ''.join('\t'.join(row)+'\n' for row in table)

def notes():
    t=DB.texts.new('00 · 使用说明')
    frames=takes[-1].end
    t.write(f"""去往山河的路
中国地质大学（北京）学院路校区
作者　{AUTHOR}
─────────────────────────────────────
01   去往山河的路
片长 {frames//FPS//60} 分 {frames//FPS%60} 秒又 {frames%FPS} 帧。每秒 {FPS} 帧，从第 1 帧到第 {frames} 帧。
小键盘 0 进入相机，空格预览，时间线标记负责切换镜头。可直接选择镜头、
移动关键帧或编辑曲线。合成器末端有两处叠印，分别控制含作者署名的片名和带有数据致谢的片尾。
01–04 为同一段连续运镜，从银杏叶脉拉开到学院路校区，四台摄影机共用同一条轨迹。片头有云影移动。雨后晨雾与路面积水均可编辑。光照在切点前半帧切换。西操场段场灯分批开启，最后一镜可见日落与窗灯渐亮。F12 渲染当前帧。
实习簿是独立微距场景，在校园地表下方约 8.5 米。请从“14”开头的集合找到组件。
骑行、投篮、攀登均由形态键和关键帧控制，需以原帧率预览。
地点字幕和声音为独立后期。docs/post/places.tsv 可改中文标注。sound/ 内含总混音及三条分轨。
有声片请播放 CUGB-Tour.mp4。无地点字幕的画面版为 CUGB-Tour-Clean.mp4。
工程默认使用 GPU。请在首选项的系统页勾选可用的 Cycles 设备。可在渲染属性改为 CPU。
固态模式预览不显示程序纹理、灯光和合成。
02   取景
没有绑定相机的时间线标记。相机列表中 A01 至 A{len(takes):02d} 对应同序镜头的中点。
先换相机，再跳到“建议帧”查看原时段的光照。在其他帧，同一机位可看不同光线。
R302 是用于航片比对的相机。02 和 03 不显示片头、片尾，没有运动模糊。
03   总图
B01 向上为近似正北。B02 平行校内道路。B03 和 B04 分看东西两片。
三个场景链接同一套建筑和植被。在任何一个场景改动几何，另两处都会同步。
─────────────────────────────────────
Shift Alt Z（切换叠加显示） 或右上角叠加图标控制辅助线。可从大纲视图搜索楼名、铭文或组名。
小键盘句点聚焦选中物体。重场景编辑可暂时收起校外远景与植物的眼睛开关。
树木、窗组、车辆等重复使用网格数据。单改一件时，请先在网格名称旁单击用户数按钮。
七十周年留影侧字和图书馆两套印花立板默认隐藏。素石台阶参考 2024 迎新照，印花立板最多开启一套。
时间、季相及人车为艺术安排。施工、楼背、屋顶和周边城市含推定。
仅用于校园空间展示。请参阅随附的 docs/AUDIT.md、docs/DATA.md 和 docs/REFERENCES.md。
""")
    t.cursor_set(0)
    t=DB.texts.new('01 · 分镜表')
    t.write(breakdown())
    t.cursor_set(0)
    t=DB.texts.new('02 · 地理数据与字体')
    t.write((ROOT/'docs/DATA.md').read_text(encoding='utf8'))
    t.cursor_set(0)

def assemble(light,samples):
    render_settings(scene,samples)
    cameras=film.cameras(light)
    film.ripples()
    presets,plans=stills()
    entry=next(i for i,t in enumerate(takes) if t.code=='threshold')
    second=studio('02 · 取景 · 校园静帧',presets[entry],presets[entry]['建议帧'])
    third=studio('03 · 总图 · 正北俯视',plans[0],next(t.start for t in takes if t.code=='overview'))
    third.render.resolution_x=3840
    third.render.resolution_y=1920
    third.render.filepath='//renders/plans/'
    assert len(scene.timeline_markers)==len(takes)
    # Initialize render passes in the linked views too. In 4.5 a layer
    # that never became active can otherwise be evaluated on shutdown.
    window=bpy.context.window
    for view in (second,third,scene):
        window.scene=view
        bpy.context.view_layer.update()
        view.frame_set(view.frame_current)
    film.captions()
    scene.frame_set(1)
    notes();design()
    log('场景',[(s.name,len(s.objects),s.camera.name,len(s.timeline_markers)) for s in DB.scenes])

def archive(dest):
    dest=Path(dest).resolve()
    dest.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.file.pack_all()
    for group in [DB.fonts,DB.images]:
        for ob in group:
            if ob.filepath and not ob.filepath.startswith('<'):
                log('依赖',ob.name,ob.filepath,ob.packed_file is not None)
                assert ob.packed_file,(ob.name,ob.filepath)
    for db,folder in [(DB.images,'data/'),(DB.fonts,'data/fonts/')]:
        for f in db:
            if f.filepath and not f.filepath.startswith('<'):
                target='//'+folder+Path(f.filepath).name
                # Short assignments can leave the tail of a workstation
                # path in Blender's fixed-length string buffers.
                for field in [f,*getattr(f,'packed_files',())]:
                    field.filepath=' '*len(field.filepath.encode('utf8'))
                    field.filepath=target
                    assert field.filepath==target
    bpy.context.preferences.filepaths.save_version=0
    log('保存',dest)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    log('完成',dest.stat().st_size,'bytes')
