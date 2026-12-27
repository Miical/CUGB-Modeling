# 在本地重建、改镜头与验片

**作者　Miical**　·　《去往山河的路》　·　[许可](../LICENSE)　·　[第三方署名](../THIRD_PARTY_NOTICES.md)

要改一栋楼或一个机位，直接打开 CUGB-Campus.blend（完整包 `CUGB-Campus.blend`） 另存。只想改配乐、字幕或镜头顺序，可打开 CUGB-Edit.blend（完整包 `CUGB-Edit.blend`）。以下从源码重建的步骤适合批量修改或复核。直接按 F12 得到的是三维原片。要重现影片中的光照与空气，请用下方「从三维原片得到两套画面」中的命令。请在交付目录的**工作副本**中操作。命令从含有 `src` 与 `data` 的根目录执行，示例使用 Linux Bash。程序按相对位置找输入，命令中的帧号均从 1 开始，区间包含两端。

## 准备

|任务|需要安装的程序|
|---|---|
|打开、建模与抽帧|Blender 4.5.9 LTS。建模用它自带的 Python、NumPy 和 mathutils，读取包内的预处理数据。无需网络、插件或放开自动执行。|
|批量出片|外部 Python 3.10、Blender、FFmpeg 与 ffprobe，均在 PATH 中。FFmpeg 需支持 libx264、AAC。|
|声音、字幕、图册与扩展验证|系统 Python 的库版本见 [requirements.txt](../requirements.txt)。测试机用 Python 3.10.12、FFmpeg 4.4.2。分镜表和查楼页面可直接离线读。|
|更换原地图或重算遮挡|地表与城市预处理需 Shapely、osmium、mapbox-earcut 等。可见性图、云层预计算和天气后期用 C++17、OpenMP。现有地图、模型与成片可以直接使用。|

~~~bash
blender --version
ffmpeg -hide_banner -version
ffprobe -hide_banner -version
sha256sum -c SHA256SUMS
# 同时核对各表的文件关联、分镜、帧数以及声音和文字的时间范围
python3 -B src/survey/delivery.py
mkdir -p build
~~~

若需装外部 Python 包，可在单独环境使用下列命令。已有对应软件的机器可跳过安装。系统 Python 包无需装进 Blender。

~~~bash
python3 -m venv build/tools
source build/tools/bin/activate
python3 -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1
~~~

**已验证的正式渲染设备是 OptiX。** 实作使用四张 24 GB RTX 4090，按镜头分开。单卡也能出同样分辨率。可以先用一个进程测一帧内存与显存，统计时要算上每个进程独立读取校园和 Cycles 数据的开销。请为工程、原始 PNG 帧、两套分镜、两部整片和中间验收文件单独留出空间。只需改字幕时可以直接用现成的干净画面，见[后期说明](POST.md)。

这台开发机直接使用 Cycles CPU 渲染时，在 Embree 构建几何层次包围盒的阶段出现过 SIGBUS，总场景和局部工程均有遇到。使用普通内存页后完成了 3 个场景的 CPU 抽帧，详见下文。CPU 建模、读取、几何核查、静态可见性、剪辑与验收无须此选项。整片采用 OptiX，CUDA 选项仅随脚本提供。换到其他机器时先试小尺寸，确认能完成首帧并正常保存后再批量渲染。

## 抽一帧或一小段

示例分别渲东门的运动镜头、静帧机位和全校正北总图。常规镜头默认使用场景 01，主片时间线上的运动、快门、片名与署名都有效。第 2、3 个场景无绑定标记，选好相机后可以换帧看不同时段的光线。三维相机和实地地名对照见[分镜表](shots.tsv)与图册（完整包 `docs/atlas/index.html`）。

~~~bash
CUDA_VISIBLE_DEVICES=0 blender -b -t 8 --factory-startup --disable-autoexec CUGB-Campus.blend \
  --python-exit-code 1 -P src/render.py -- build/probe 32 50 370:375 --batch
CUDA_VISIBLE_DEVICES=0 blender -b -t 8 --factory-startup --disable-autoexec CUGB-Campus.blend \
  --python-exit-code 1 -P src/render.py -- build/probe 512 100 375 \
  --scene 2 --camera A05 --prefix A05- --adaptive .008
CUDA_VISIBLE_DEVICES=0 blender -b -t 8 --factory-startup --disable-autoexec CUGB-Campus.blend \
  --python-exit-code 1 -P src/render.py -- build/probe 512 100 3210 \
  --scene 3 --camera B01 --prefix B01- --adaptive .008
~~~

分隔符 `--` 后先给输出目录、最高采样数、分辨率百分比，再给帧号或起止帧段。默认设备为 OPTIX，替换设备可追加 `--device CUDA` 或 `--device CPU`。`--batch` 仅合并同一镜头的连续帧。`--clean` 也去掉合成器内的片名与地图署名，公开使用时仍需保留数据致谢。发行的纯画面版保留片名、两处作者署名和数据致谢。`--sharp` 临时关快门模糊。渲染脚本只改本次进程的副本。

## 可选的 Linux CPU 抽帧办法

本机有一次局部复现的故障页为 2 MiB 显式大页。若遇到相同组合且普通 CPU 路径报错，可在 Blender 4.5.9 Linux x86_64 后台进程里单独试以下命令。大部分工作站可先直接在 `render.py` 的命令末尾加 `--device CPU`。这台机器未修改系统设置和 Blender 安装。

~~~bash
CUDA_VISIBLE_DEVICES='' blender -b -t 10 --factory-startup --disable-autoexec CUGB-Campus.blend \
  --python-exit-code 1 -P src/survey/cpu_pages.py -- build/cpu 32 25 375:376 --batch --hold --device CPU
~~~

[cpu_pages.py](../src/survey/cpu_pages.py) 在空场景预热时临时隐藏顶层集合，不保存这张预热图。脚本恢复原可见性，向进程已加载的 Embree 4 传入 `hugepages=0`，再交回同一个 [render.py](../src/render.py)。实现依赖于此处 [Cycles 创建 CPU 设备的方式](https://github.com/blender/blender/blob/v4.5.9/intern/cycles/device/cpu/device_impl.cpp)、[Embree 设备选项](https://github.com/RenderKit/embree/blob/master/doc/src/api.md)和 [4.4.0 的进程内存分配实现](https://github.com/RenderKit/embree/blob/v4.4.0/common/sys/alloc.cpp)。进程结束即失效。重建设备或换用别的构建版本可能改变行为。

[试验记录](verification/cpu.json)包含场景 01 的 375、376 帧，场景 02 的 A05 和场景 03 的 B01。场景 01 又从改名迁移的工程连渲了两帧，与单独抽取的两帧逐像素相同。各次均为低分辨率 32 采样并启用降噪。记录中的 RGB 误差以缩小后的 OptiX 图为参考，单位为 8 位色阶。没有用此脚本出正式片。

## 从空场景重建并对照

~~~bash
blender -b -t 12 --factory-startup --disable-autoexec --python-exit-code 1 \
  -P src/build.py -- --samples 512 --sky 4096 \
  --out build/CUGB-Campus.blend --table build/shots.tsv
cmp docs/shots.tsv build/shots.tsv
blender -b -t 8 --factory-startup --disable-autoexec build/CUGB-Campus.blend \
  --python-exit-code 1 -P src/survey/project.py -- build/readback --inputs
python3 -B src/survey/glyphs.py build/readback/glyphs.tsv
blender -b -t 8 --factory-startup --disable-autoexec build/CUGB-Campus.blend \
  --python-exit-code 1 -P src/survey/embedded.py -- build/readback
cmp docs/DATA.md build/readback/DATA.md
cmp docs/shots.tsv build/readback/shots.tsv
~~~

[build.py](../src/build.py) 的 PHASES 为建模顺序，模型由基础轮廓、局部构件、人物、交通、远山、灯光和镜头共同组成。[edition.py](../src/edition.py) 组装 3 个场景、共享集合、3 份内嵌文本及打包资源。修改 `itinerary.py` 或片长后用新分镜表，随时点一起调整动画、地名、混音及片尾。默认不传 `--out` 会写根目录，请保留上面的新路径。

压缩后的工程文件会随写盘出现字节差异。检查同一版本 Blender 中的物体、网格、材质节点、镜头、动画曲线等选定字段，使用下面的内容比对。不同平台的浮点库和字体渲染库也会影响结果。检查范围见 [fingerprint.py](../src/survey/fingerprint.py)，原始对照见 [fingerprints.json](verification/fingerprints.json)。

~~~bash
blender -b -t 6 --factory-startup --disable-autoexec CUGB-Campus.blend \
  --python-exit-code 1 -P src/survey/fingerprint.py -- build/original.json
blender -b -t 6 --factory-startup --disable-autoexec build/CUGB-Campus.blend \
  --python-exit-code 1 -P src/survey/fingerprint.py -- build/rebuilt.json
python3 -B src/survey/fingerprint.py build/original.json build/rebuilt.json --output build/match.json
~~~

要重做移位测试，可将单独一份校园工程放到没有 `data` 子目录的新文件夹，用新路径运行 `embedded.py` 和前面的三个场景抽帧示例。要对照本版主时间线抽帧，首例的 `32 50 370:375 --batch` 改为 `512 100 237 1737 3210 4197 4671 5348 5831 --adaptive .008`。另有下文的 R302 机位。检查 [embedded.json](verification/embedded.json) 中的资源、外链与内嵌表。[rebuild.json](verification/rebuild.json) 给出了交付版本在含空格中文路径下的 10 张复开实渲摘要，含 7 张主时间线帧及 3 个固定机位。

## 只复算摄影机

如果只改焦距、轨道或切点，可以先不建楼群。在 Blender 里按分镜生成相机，输出摄影机通道的信息摘要。第二行检查从磁盘重开的完整工程。两次都不保存 Blender 文件。

~~~bash
blender -b -t 4 --factory-startup --disable-autoexec --python-exit-code 1 \
  -P src/survey/camera_keys.py -- build/from-camera-code.json
blender -b -t 6 --factory-startup --disable-autoexec CUGB-Campus.blend --python-exit-code 1 \
  -P src/survey/camera_keys.py -- build/from-disk.json
python3 -B - <<'PY'
from pathlib import Path
import json
a,b = [json.loads(Path('build',f'from-{k}.json').read_bytes()) for k in ('camera-code','disk')]
assert a.pop('mode') == 'camera_build'
assert b.pop('mode') == 'project'
assert a == b
print('已比对',len(a['shots']),'个时间线机位')
PY
~~~

[交付摘要](verification/camera-keys.json)记录了相机的静态光学参数，另以散列值记录位置、四元数、焦平面等动画通道的控制点、插值、左右手柄和曲线外推方式。镜头号相同但方向或速度不同，会在这里体现。手动调整片内运镜后，应先看这些差异是否符合预期，再选影响到的时间段渲染。刚体运动、光照、字体、地名或声音的差别不在这个检查范围内。

## 逐镜制作

先做一镜可播放的小样。下面用第 6 镜，出片目录独立。帧输出、日志、分镜 MP4 及校验单保留在目录内。用播放器回看运动，结合 `006.jpg`、`006-peaks.jpg` 的相邻画面和 `006.csv` 的差异点，检查边缘遮挡、反射、脚步、车辆、闪动与构图。

~~~bash
python3 -B src/produce.py build/pilot --gpus 0 --scale 50 --samples 32 \
  --batch --keep --crf 13 --preset medium --only 6
python3 -B src/survey/motion.py build/pilot build/pilot-review --only 6
~~~

正式参数如下。先给一张卡一镜，改镜号和卡号可并行做不同镜头。检查后才做下一镜和对应地点卡。执行首条命令创建版本记录后再给相同目录启动其他进程。要用重建的场景，可给每条 `produce.py` 命令加上 `--blend build/CUGB-Campus.blend --table build/shots.tsv`。只有 CPU 时加 `--device CPU`，一次一进程。

~~~bash
python3 -B src/produce.py build/raw --gpus 0 --only 6 --scale 100 --samples 512 \
  --adaptive .008 --preset slow --crf 13 --batch --threads 11 --reserve 4 --keep
python3 -B src/survey/motion.py build/raw build/review --only 6
python3 -B src/survey/flashes.py build/raw build/review/006.tsv --range 6 6
~~~


以下命令完成单镜的天气、地点标注和成对检查。建议先用有地点卡的第 6 镜跑通。正式渲染生成的 `build/raw` 包含原始画面、同编号 PNG 和时间记录。`build/picture` 是完成光照处理的纯画面，`build/titled` 在同一份已处理的 RGB 上加字。两套正式画面都只做一次 H.264 视频编码。

### 从三维原片得到两套画面

1. 先制作两个本地动态库。`air.so` 在 Blender 中读取静态三角形、实例、日光和相机，用于烘出空气层。`light.so` 由外部 Python 加载，将逐像素的照度、透射和柔光作用到原始渲染。这里使用本机 Linux x86_64 及支持 OpenMP 的 C++ 编译器。请勿把针对一台 CPU 编译的库直接拷到其他型号运行。两个库都不参与打开和编辑工程。
2. 从第 6 镜生成单独一组空气图，然后分别处理两版。`STEP=1` 使用每一帧的相机。`WIDTH=416` 为辅助场的横向尺寸，原始视频的 1920 × 1080 像素保持不变。重构工程时，请把 `CUGB-Campus.blend` 换成刚建好的版本。改过地点或机位后，要在新目录完整生成受影响镜头的数据。
3. 读回两条视频，检查字卡覆盖的每一帧，并单独做一个带声段落。此步骤不回写工程或原始 PNG。

~~~bash
mkdir -p build/sky build/review
c++ -O3 -march=native -fopenmp -shared -fPIC src/post/aerial.cpp -o build/air.so
c++ -O3 -ffp-contract=off -std=c++17 -shared -fPIC src/post/printlight.cpp -o build/light.so

cugb_air_fields() {
  RAYS="$PWD/build/air.so" WIDTH=416 STEP=1 THREADS=12 OMP_NUM_THREADS=12 \
    blender -b -t 8 --factory-startup --disable-autoexec CUGB-Campus.blend \
    --python-exit-code 1 -P src/post/airpass.py -- build/sky "$@"
}
cugb_air_fields --shots 6

cugb_finish_shots() {
  python3 -B src/post/develop.py build/raw build/sky build/light.so \
    build/picture build/titled --stills build/title-check --threads 8 "$@"
}
cugb_finish_shots --only 6
python3 -B src/survey/motion.py build/picture build/review/finished --only 6
python3 -B src/survey/caption_check.py build/titled/006.mp4 build/picture/006.mp4 \
  build/review/card-006.json --range 6 6 --strict
python3 -B src/post/conform.py build/picture build/titled build/watch --range 6 6
python3 -B src/post/audio_check.py build/watch/Shots-006-006.mp4 build/review/av-006.json --range 6 6
~~~

- 重要的参数是 `--keep`。地名叠印和光照处理都从未压缩 RGB 数据开始，不能拿原片 MP4 解码代替。每镜有输入帧摘要、H.264 摘要、帧数和时间戳检查。输出为 24 fps、BT.709 视频范围、H.264 4:2:0。镜内复用场景，渲染时只在内存中暂停该镜快门范围内不变的光照通道。需要逐帧重算时用新的目录和 `--live-lights`。
- 同一套工程、分镜、渲染与编码设置中断后可原命令再跑。核过分镜视频和摘要后跳过已完成镜头。未完成的镜头先验 PNG 尺寸、色深、完整性与校验码，剩余帧才加入队列。同一时间不要让多个 `produce.py` 写同一镜。长镜 58 可以单卡连续渲完。本次正式制作在互不重叠的区间并行存图，所有帧齐全后一次编码，只使用一台动画摄影机。
- `airpass.py` 在 52 个镜头中逐帧采样静态几何。其中第 37 镜额外追踪骑行者和车辆。骑行形态键、车轮或路线改变时，也应更新该段的缓存。其他 15 镜无需此项缓存。检查[光向与复算记录](verification/air.json)和[分镜后期表](verification/post.tsv)。空气数据按视线追踪场景、估计低层水汽分布，沿光源方向查询可见性，再由 [grade.py](../src/post/grade.py) 计算云隙、轻雾、室内窗光和局部柔光。更改建筑、植被、光照与运镜会影响遮挡和反射。可以从[建筑表](post/coverage.tsv)排查，室内外还要逐镜看。第 58 镜的最后几秒逐渐转为岩壁近景的参数，避免切换到 59 时产生光色断层。
- 小规模修改先用 `--only` 指定镜号。`develop.py` 对照输入、光照地图、代码、编译库、字体和字幕表跳过未改动的成对输出。为避免覆盖旧版，内容变化后默认要求换新目录或显式使用 `--redo`。发行用的分镜底片部分来自更早的制作编号，第 59–66 镜的时间位置顺延 408 帧，第 67 镜重渲时已按定剪编号。重新由本版工程开始时，所有输入都使用 1–5874 的时间线，无须 `--renumber` 或任何手工平移。不同制作版本的几何、人物相位和采样差别详见[审计记录](AUDIT.md)。
- 想重算光与空气（完整包 `docs/light.html`）里的一张对照图，先为所选镜头执行 `cugb_air_fields --shots 4`。下例读取随片附上、从移位工程复拍的第 237 帧。平台和编译器不同可能有少量舍入差异。交付版的七对原始 PNG 连同[对照页](../src/post/lightbook.py)都可离线查阅。

~~~bash
PYTHONPATH=src/post python3 -B - <<'PY'
from pathlib import Path
from PIL import Image
import grade, numpy as np
original = np.asarray(Image.open('stills/0237.png'))
frame = grade.expose(original, Path('build/sky'), 4, 237, Path('build/light.so'))
Image.fromarray(frame).save('build/0237.png')
published = np.asarray(Image.open('docs/verification/developed/0237.png'))
print('最大码值差',np.abs(frame.astype('i') - published).max())
PY
~~~

### 全片封装

已经逐镜确认全部正式渲染和两版输出时，从 `conform.py` 开始即可。要补齐其余镜头，可先执行前三条命令。若另开终端，需先定义上一节的两个函数。`produce.py` 在原片目录另产出一部未经空气处理的无声片，供对照。正式版由 `conform.py` 从经过光照处理的分镜合并。封装将各切点换算成整数微秒后取差值，避免累积舍入误差。编排时只编码一次全片 AAC。

~~~bash
python3 -B src/produce.py build/raw --gpus 0,1,2,3 --scale 100 --samples 512 \
  --adaptive .008 --preset slow --crf 13 --in-order --batch --threads 11 --reserve 4 --keep
cugb_air_fields
cugb_finish_shots
python3 -B src/post/conform.py build/picture build/titled build --check
python3 -B src/post/conform.py build/picture build/titled build
python3 -B src/post/audio_check.py build/CUGB-Tour.mp4 build/av.json --stems
python3 -B src/survey/caption_check.py build/CUGB-Tour.mp4 build/CUGB-Tour-Clean.mp4 \
  build/cards.json --strict
python3 -B src/survey/motion.py build/picture build/review/finished --compare
python3 -B src/survey/continuity.py build/CUGB-Tour.mp4 docs/shots.tsv build/sequence
~~~

`conform.py` 的输出文件名必须空闲。它比对所有源片段的帧数、时间线、处理代码、字体、两版 RGB 摘要和地点卡，再将干净版放入指定目录。需要调整音乐时，增加 `--mix build/sound/Mix.wav`。制作部分连续镜的试听文件可加 `--range 57 61`，输出 `Shots-057-061.mp4`。相应的 `audio_check.py` 加同样范围并去掉只适用于完整影片的 `--stems`。取自同一段完整混音的切口可能留有上一个镜头的尾音。

## 直接验收片子

以下验证可以在交付目录独立进行，无需制作期的原始帧。对照表使用发行版编解码器反解的完整 YUV 画面。若已重新编码，或更改了镜头、声音与字幕，请用新输出，原来的摘要仅适用于发行版。

~~~bash
python3 -B src/survey/match_frames.py CUGB-Tour-Clean.mp4 --check docs/verification/clean.tsv
python3 -B src/survey/match_frames.py CUGB-Tour.mp4 --check docs/verification/main.tsv
python3 -B src/post/audio_check.py CUGB-Tour.mp4 build/mix-check.json --stems
python3 -B src/survey/stereo.py CUGB-Tour.mp4 build/stereo.json
python3 -B src/survey/caption_check.py CUGB-Tour.mp4 CUGB-Tour-Clean.mp4 build/type-check.json --strict
python3 -B src/survey/reframe.py build/still-check.json --clean CUGB-Tour-Clean.mp4
python3 -B src/survey/flashes.py --test
python3 -B src/survey/flashes.py CUGB-Tour-Clean.mp4 build/light-check.tsv
cmp docs/verification/flashes.tsv build/light-check.tsv
~~~

`flashes.py` 在 1920 × 1080 画幅上只看同一镜头里的连续三帧。按前后帧各半径 10 像素内的亮度范围，找中间帧突出的明暗点。结果记录偏差最大的 12 × 12 小块中心和全幅超出 18 级的像素数。X 向右，Y 向下，图像左上角为零。快速横移、近处遮挡和水面反光也会产生峰值。用三个原帧查看这个位置才能决定是否重渲。

若保留了新制作的独立镜头，可以验证拼接。脚本给每个分镜建立一行与连续成片对应的摘要，不覆盖旧表。

~~~bash
python3 -B src/survey/match_frames.py build/CUGB-Tour-Clean.mp4 --clips build/picture --write build/clean.tsv
python3 -B src/survey/match_frames.py build/CUGB-Tour.mp4 --clips build/titled --write build/main.tsv
~~~

## 声音、地名和后期工程

[声音来源](post/audio-sources.tsv)对应 `data/audio` 内的实际文件。[后期说明](POST.md)有场次、声画同步与剪辑调整方法。下面将原始声音素材重新混音到单独的工作区，为新干净片制作透明卡和可编辑工程。若已完成上一节，`build/CUGB-Tour-Clean.mp4` 已存在，复制命令会跳过。使用新分镜时换成相应的 `shots.tsv`。

~~~bash
cp -n CUGB-Tour-Clean.mp4 build/CUGB-Tour-Clean.mp4
mkdir -p build/docs/post
cp docs/shots.tsv build/docs/shots.tsv
cp docs/post/places.tsv build/docs/post/places.tsv
python3 -B src/post/mix.py build/sound
python3 -B src/post/plates.py --out build/data/plates
blender -b -t 6 --factory-startup --app-template Video_Editing --disable-autoexec \
  --python-exit-code 1 -P src/post/edit.py -- --root build --out build/Review.blend
blender -b -t 6 --factory-startup --disable-autoexec build/Review.blend \
  --python-exit-code 1 -P src/survey/editcheck.py -- build/edit-check --mixdown \
  --stills 1 38 56 72 73 140 141 169 170 237 332 333 368 433 581 1177 1737 1772 1930 2247 2915 3210 3543 3863 4197 4387 4407 4468 4533 4575 4635 4671 4752 4834 4844 4845 4878 4919 4989 5078 5120 5253 5348 5478 5656 5664 5831 5869 5870 5871 5872 5873 5874
python3 -B src/survey/editmatch.py build/edit-check --root build
~~~

上文的 `conform.py` 默认使用 `sound/Mix.wav`。如改变了混音，显式加 `--mix build/sound/Mix.wav`，并给 `audio_check.py` 同样的选项。重建后的剪辑工程从自己的相对路径读取净片、字卡和三条分轨。工程不会在重建时保存之前的手工剪辑，输出须为新文件名。

剪辑时间线最后的运动很慢，核对时连取第 5869 至 5874 帧。脚本用 FFmpeg 的 `bicubic+full_chroma_int+accurate_rnd` 把有限范围的 BT.709 还原为全范围 RGB，再按同样的入出帧叠字。在原尺寸和缩小到 480 × 270 的画面上分别比较当前帧及其相邻帧，原尺寸结果在 [native_mae_by_offset](verification/edit-match.json) 中，键 0 表示当前帧。Blender 的测试导出临时关闭了 PNG 里的路径、日期和渲染耗时，便于比对改名、搬移后重新导出的文件。此设置只对离线测试进程生效。

### 左右声道与单声道

上文的 `stereo.py` 先核对主片左、右声道与混音母带是否对应，再每 6 帧检查一次[左右电平、声道关系和合并结果](verification/stereo.tsv)。用左右采样的均值得单声道信号，比较合并前后均方功率。表中的电平取未加权的均方根，以数字满幅为参考。另列二阶 150 Hz 高通后的读数，用于寻找在小扬声器播放时容易变弱的声音。需要看全片听感与响度范围时，请用 [EBU R128 读数](verification/sound.json)和实际回放。

## 逐栋和动作复查

以下 Bash 函数只加载已保存的校园工程。逐项运行可以减少峰值内存需求。若要测修改后的工程，换成它的路径。详细读法见[审计记录](AUDIT.md)。

~~~bash
mkdir -p build/check
function cugb_survey_scene() {
  local script="$1"
  shift
  blender -b --factory-startup --disable-autoexec -t 8 CUGB-Campus.blend \
    --python-exit-code 1 -P "src/survey/$script.py" -- "$@"
}
cugb_survey_scene footprints build/footprints.tsv
cugb_survey_scene contacts build/check
cugb_survey_scene letterfaces build/check
cugb_survey_scene canopy build/check
cugb_survey_scene paths build/check/ground.json
cugb_survey_scene clearpath build/check/clearpath.json
cugb_survey_scene performance build/check
cugb_survey_scene firstflight build/check/firstflight.json
cugb_survey_scene cues build/check/cues.json
cugb_survey_scene ocular build/check/ocular.json
cugb_survey_scene gait build/check
cugb_survey_scene steps build/check/steps.tsv
blender -b --factory-startup --disable-autoexec -t 5 --python-exit-code 1 \
  -P src/survey/contact_map.py -- build/check/cycling
cugb_survey_scene replay build/check/cycling
~~~

车辆部分从实际变换曲线和相机提取轨迹。占用内存及缓存较大。最后一条仅在有未遮挡候选时复核局部画面的物体编号。本版 75 个候选的 825 条探线均有遮挡，运行最后一条不会生成局部图。改镜头或车流后，请先看 `transitions.json`，按新的疑点设置复核区域。没有 GPU 时可把 `DEVICE` 设为 `CPU`。

~~~bash
cugb_survey_scene traffic_scan build/check/drive
python3 -B src/survey/traffic_check.py build/check/drive
cugb_survey_scene traffic_view build/check/drive
CHECK_ID=1 SPP=512 DEVICE=OPTIX CUDA_VISIBLE_DEVICES=0 cugb_survey_scene traffic_crop build/check/drive
~~~

用当前相机逐帧投射静态建筑编号图。它对每条视线记录最先碰到的静态表面，供查找遮挡和挑选画面。会把玻璃当实面，排除活动人物、车流和空气特效等。请对照实际渲染，尤其是玻璃、植物、快速横移和近景动体。用重建的成片时相应替换 `--clean` 输入。可用 `--raw build/raw` 直接从 RGB 序列取图。总图需要场景 03 的 B01 与当前工程同版。

~~~bash
g++ -O3 -march=native -fopenmp -shared -std=c++17 -fPIC \
  src/survey/visibility.cpp -o build/visibility.so
RAYS="$PWD/build/visibility.so" STEP=1 WIDTH=832 OMP_NUM_THREADS=12 \
  cugb_survey_scene sight build/ids
python3 -B src/post/coverage.py build/ids --out build/post --footprints build/footprints.tsv
python3 -B src/post/atlas.py build/ids --table build/post/coverage.tsv \
  --footprints build/footprints.tsv --clean CUGB-Tour-Clean.mp4 \
  --plan stills/B01-3210.png --out build/atlas
~~~

[资料核对表](references/checks.tsv)与[逐栋复核意见](post/remarks.tsv)是人工判读。若改地点、建筑分组、地名时段或镜头跨度，要重新检查 `coverage.py` 的代表帧、逐栋意见、`context.tsv` 中未单独标注建筑的镜号和代表帧，以及 `places.tsv` 的依据。

### 南门的两次入画

长镜头的开头掠过路口，转向后从高空又看见路口。先在上文定义 `cugb_survey_scene`，再运行下列命令。探针以画幅和静态几何筛掉出画或被遮挡的疑点，取地面以上 3.5、13、27 厘米三层检查脚步区域，另有六层检查到头顶。判据是沿每条视线在距试点至少 2 厘米的位置是否已碰到模型。结果不能保证每个像素的遮挡，尤其是半透明的边缘。

~~~bash
g++ -O3 -march=native -fopenmp -shared -std=c++17 -fPIC \
  src/survey/contact_view.cpp -o build/contact.so
RAYS="$PWD/build/contact.so" THREADS=6 OMP_NUM_THREADS=6 \
  cugb_survey_scene gatepaths build/check
~~~

在 [gate-screen.json](verification/gate-screen.json) 查看 `foot_window` 和 `candidate`。前者是鞋部可能入画的区间，后者列出其中偏差大于 18 毫米的整帧。`line_test.feet` 统计在这些帧中至少有一条低位探线未受挡的帧数。`distant_test` 列出回看阶段的整体情况。地面检测另见 [gate-ground.json](verification/gate-ground.json)。

### 在南门改拍

正片从树梢上方离开，镜头外的同学仍在继续走。有几处走位在俯瞰时被遮挡，若将摄影机停留在路边，有人会经过门柱或路沿。随包提供[另一套沿路走位](../src/survey/gate_edit.py)，供在路口继续拍摄时使用。它修改五个人的位置曲线和其中一人的方向。动作、速度与镜头时长沿用原版。开场时两人在室外步道上前后走，一人改为跟同学往校内走。两位从校内走出的人与门柱拉开距离。

以下第一条只在内存中应用变更，重新打开原文件即可回到成片的走位。要保留自选方案，请另存副本。第二条不打开图形界面，复算全部九条路径，额外检查至脚上方 35.2 厘米。可与[实测](verification/gate-alt.json)和[摄影机距离](verification/gate-alt.camera.json)对照。

~~~bash
blender --factory-startup --disable-autoexec CUGB-Campus.blend -P src/survey/gate_edit.py
cugb_survey_scene gate_edit --check-gate build/check/gate-alt.json
~~~

### 复查图书馆台阶

独立检查第 39 与 64 镜的上阶动作。以八分之一帧为间隔，在内存中把同一角色单独链接到临时场景，将变形后的双腿及鞋底和 [library.py](../src/library.py) 中的台阶剖面比较。保留跟鞋底承重有关的中段漂移上界。全身与鞋部的 error 是动画相对建模函数直接求解姿态的顶点差值。参见[交付记录](verification/stairs.json)。

~~~bash
blender -b -t 4 --factory-startup --disable-autoexec CUGB-Campus.blend --python-exit-code 1 \
  -P src/survey/stairs.py -- build/stairs.json
~~~

## 补充取景、看片页与逐栋图册

若想在工程里换角度看东北角院落、西院住宅等位置，可直接在 Blender 里切至场景 02，从「文件 → 追加」打开 CUGB-Views.blend（完整包 `data/CUGB-Views.blend`） 的 `Collection`，追加「补充视角 · 院落与楼群」。其中只有 19 台独立相机。选中一台相机，按数字小键盘 Ctrl + 0 设置为当前相机，按相机物体自定义属性里的「建议帧」跳到相应时间即可。可另存工作副本。D01 至 D19 的位置、朝向目标、焦距、时间、组号和取景说明都在 [angles.json](../data/angles.json)。

以下示例重新写出该相机库，测试追加，渲染各补图并生成对应的楼体轮廓。用 `--only D03 D04` 可以只做两张。渲染脚本在当前进程里向场景 02 临时添加相机，不写回原工程。相机方向使用 Blender 的局部负 Z 轴，取景感光面水平宽 36 毫米。重建编号图需先运行上一节的编译命令，并在同一个 shell 里定义上面的 `cugb_survey_scene`。

~~~bash
blender -b -t 4 --factory-startup --disable-autoexec --python-exit-code 1 \
  -P src/survey/angles.py -- --library build/Views.blend
blender -b -t 4 --factory-startup --disable-autoexec --python-exit-code 1 \
  -P src/survey/angles.py -- --verify build/Views.blend
CUDA_VISIBLE_DEVICES=0 cugb_survey_scene angles --out build/stills
RAYS="$PWD/build/visibility.so" OMP_NUM_THREADS=12 cugb_survey_scene angle_ids build/details
~~~

只想做页面，可直接复制交付的补图到 `build/stills`，略过渲染步骤。以下沿用前面生成的干净片、覆盖表与两组编号图，实景资料索引和分镜节奏来自源码所在的发布目录。若新画面里的相机或建筑已改动，需配套更新相关的表和图片。图册打开上级目录中的分镜表、逐栋表和参考索引，看片页按相对路径找两部 MP4。页面自身可离线使用。

~~~bash
mkdir -p build/docs/post build/stills
cp -n CUGB-Tour.mp4 CUGB-Tour-Clean.mp4 build/
cp -n stills/D??.png stills/B01-3210.png build/stills/
cp README.md build/
cp build/footprints.tsv build/docs/
cp build/post/coverage.tsv docs/post/places.tsv build/docs/post/
python3 -B src/post/atlas.py build/ids --table build/post/coverage.tsv \
  --footprints build/footprints.tsv --clean build/CUGB-Tour-Clean.mp4 \
  --plan build/stills/B01-3210.png --angles build/details --out build/docs/atlas
python3 -B src/post/filmguide.py --clean build/CUGB-Tour-Clean.mp4 --out build
~~~

在播放器按 M 展开机位。60 段外景以当前帧的摄影机投影到 B01，开场四段合并为一条路径，总计 5,421 个位置。标记画的是视轴在地平面上的方向，机身转弯时仍按总图正北向上显示。高度为模型里的 Z 坐标。在少数高空镜头里镜心已离开 B01 拍摄范围，图外用点阵显示。可拖动高度曲线定位，曲线纵向尺度随镜头调整，未给内景和独立特写推定地图位置。

默认使用 [plan-view.json](../data/plan-view.json) 的像素向量和中心。更改了总图相机后，在上条制片页命令后加 `--plan build/ids/B01.npz`，并替换 `build/stills/B01-3210.png`。可以加 `--html-only` 只重做 HTML。外景分类或路线有变时，还需更新 [filmguide.py](../src/post/filmguide.py) 与 [机位图](../src/post/locate.js)。

如保留了 RGB 序列，可对两个页面都把 `--clean build/CUGB-Tour-Clean.mp4` 换成 `--raw build/raw`。发行页面从净片解码取图。直接用 RGB 序列制图会有编码前后的细微差异。若用全新的分镜编排，修改 `filmguide.py` 的选帧和 `edit.py` 的章节后，给 `filmguide.py` 增加 `--root` 指向含新分镜表、地名表、覆盖表和分轨时间表的目录。

## 复拍与投影核对

对照页（完整包 `docs/projection/index.html`）使用场景 02 的 R302 相机，光照停在第 3210 帧。大图为 3840 × 2160，选点和偏差按原航片 5956 × 3350 计。可直接查看工程图与 39 个实景选点。如有权使用这张原图，可在自己电脑上选取同一文件，对齐叠看。页面核对文件摘要，不上传照片。原图来源、像素与摘要可按 `R302_001` 查[影像索引](references/images.tsv)。

前四条命令只需包内记录的参数。第一条按同一台相机重投初版与调整后的控制点。其余各条复算东门弧柱、十四组矿石与小学的观测关系。东门采用 P057 的三个透视方向，门顶标高固定为 7.822 米。小学最后两行更换机位假设，用来查看尺寸对假设的敏感程度。全景与航片都含透视误差，不宜从图上反推测量精度。

~~~bash
python3 -B src/calibration.py
python3 -B src/survey/gate.py
python3 -B src/survey/specimens.py
python3 -B src/survey/primary.py
mkdir -p build/docs/verification build/stills
cugb_survey_scene control build/docs/verification/control.tsv
CUDA_VISIBLE_DEVICES=0 blender -b -t 8 --factory-startup --disable-autoexec CUGB-Campus.blend \
  --python-exit-code 1 -P src/render.py -- build/stills 512 200 3210 \
  --scene 2 --camera R302 --prefix R302- --adaptive .008
python3 -B src/post/projection.py --points build/docs/verification/control.tsv \
  --out build/docs/projection/index.html
~~~

`cugb_survey_scene` 的定义在“逐栋和动作复查”。控制表输出必须为新文件。交付的复拍图还验证了上文的 CPU 路径，复现时可用相同的设备选项，或使用这里的 GPU 命令。仅改对照页时可直接复制 `stills/R302-3210.png` 和 [control.tsv](verification/control.tsv) 到 `build` 对应目录，跳过抽帧与重新取点。页面中的实景出处和组号取自发行版的资料索引与逐栋表。

## 可选数据准备

`data` 中有建模所需的地图、街区、远山、字体、图形、云层积分与标定参数。原始实景照片、视频帧和全景图只供判读，重建无需下载。若替换底图，先对照[来源、处理与许可](DATA.md)，保留当地投影、素地高度与索引映射。OSM 序号只对本次提取有效。改变原始提取范围或排序会影响引用它的造型模块。

- 地表和城区可查 [layout.py](../src/layout.py) 与 [city_prep.py](../src/city_prep.py)。西山从 [relief_prep.py](../src/relief_prep.py) 的四块高程数据按方位采样。
- [cloud_prep.py](../src/cloud_prep.py) 调用 [cumulus.cpp](../src/cumulus.cpp)，可用 `python3 -B src/cloud_prep.py build/showers.npz --width 5120 --threads 10` 重算。编译选项和浮点环境可能影响末位数值。
- [credits.py](../src/credits.py) 与 [riser_print.py](../src/riser_print.py) 重绘透明片头片尾和备选台阶版面。会写 `data` 中的文件，先留好副本。
- 离线检查出处索引及源码中的引用，可运行 `python3 -I -B docs/references/catalog.py --verify-src`。资料检索示例与日期口径见[参考资料](REFERENCES.md)。

## 另取一栋楼或一处院落

校园模型册（完整包 `docs/blocks/index.html`）列出 90 个可追加的集合，编号与[逐栋表](post/coverage.tsv)对应。[清单](verification/blocks.tsv)逐组记录建模脚本、根对象、独立网格、材质、父子层级所用的对象名和数据摘要。90 组包括校门、院落、绿地、临建与用地示意，不能当成 90 栋单体建筑。多间教学空间可以归在同一座楼内。建筑之外的树木、人物、街道与连续地形请在完整场景里编辑。

在 Blender 4.5 选择「文件 → 追加」，进入 `CUGB-Collections.blend → Collection`，用模型册里的集合名定位。普通追加保留原校区坐标，按小键盘句号定位选中对象。拖入集合实例会以平面包围盒中心为落点。模型库供追加使用，打开校园场景请用 `CUGB-Campus.blend`。

以下在交付根目录执行。首次导出便可追加，后面的步骤为资产浏览器制作预览图。每组使用统一棚灯和临时底面单独渲染，各图不共用比例。出图不会修改校园模型本身。文件名和集合名包含中文，请使用 UTF-8 环境。

~~~bash
mkdir -p build/library
blender -b -t 6 --factory-startup --disable-autoexec CUGB-Campus.blend --python-exit-code 1 \
  -P src/survey/blocks.py -- --out build/library/base.blend --table build/library/base.tsv
blender -b -t 6 --factory-startup --disable-autoexec --python-exit-code 1 \
  -P src/survey/blocks.py -- --check build/library/base.blend --table build/library/base.tsv
blender -b -t 16 --factory-startup --disable-autoexec --python-exit-code 1 \
  -P src/survey/block_views.py -- build/library/base.blend build/library/views --width 768 --samples 128
blender -b -t 6 --factory-startup --disable-autoexec CUGB-Campus.blend --python-exit-code 1 \
  -P src/survey/blocks.py -- --out build/library/CUGB-Collections.blend --table build/library/blocks.tsv \
  --thumbnails build/library/views
blender -b -t 6 --factory-startup --disable-autoexec --python-exit-code 1 \
  -P src/survey/blocks.py -- --check build/library/CUGB-Collections.blend --table build/library/blocks.tsv \
  --thumbnails build/library/views
python3 -B src/post/blockbook.py --table build/library/blocks.tsv --pictures build/library/views --out build/library/book
~~~

在本机还使用了本文 Linux CPU 小节所述的 `--ordinary-pages` 选项，放在 `block_views.py` 命令的最后。仅测试部分机位时可加 `--only 门01 229 300`，补渲同一版本未完的图可加 `--resume`。要保留网页内的相对链接，请将新版网页和图放在工作副本的 `docs/blocks` 下，清单置于 `docs/verification`，集合库置于根目录。

## 逐页看摄影机与底片

取景手记（完整包 `docs/CUGB-Frames.pdf`）把成片与独立机位放在一起。每幅的文件名和摘要列在[取景索引](verification/album.tsv)。按四位帧号命名的图来自三维工程，片头片名和片尾署名会随时间线出现。图中没有叠加后期地名与空气效果。索引中写着「镜」的视图可在场景 01 找到。用第 01 镜第 25 帧作例子，调用 `src/render.py` 时把本指南开头例子的帧参数改成 `512 100 25 --adaptive .008` 即可。复算时因硬件、版本与去噪等原因可能有细微差异。

[署名表](verification/still-metadata.tsv)分别记录 78 张渲染图发行前后的摘要。发行时把 PNG 的 File 文本块替换为 Author 和 Miical，逐块比较其余数据，并解码核对每个像素。文件原始摘要留在 render_sha256，附带的发行文件对应 public_sha256。运行 `python3 -B src/survey/still_metadata.py` 可复核发行文件。若另存有自己的原始渲染，可用 `--prepare 原图目录 新输出目录 新表路径` 另做一版。只读取输入目录顶层的 PNG。请把二十幅后期剧照保留在独立子目录。

场景 02 的 C01 至 C07 是独立拍摄的立面和构件，统一用第 1295 帧的光照。机位和名称由 [itinerary.py](../src/itinerary.py) 的 `lookouts` 提供，生成固定相机的代码在 [edition.py](../src/edition.py)。比如要单独看教三楼门旁的牌子，可用 C04。以下命令使用默认的 OptiX，CPU 方法见本指南前半部。

~~~bash
CUDA_VISIBLE_DEVICES=0 blender -b -t 8 --factory-startup --disable-autoexec CUGB-Campus.blend \
  --python-exit-code 1 -P src/render.py -- build/probe 512 100 1295 --adaptive .008 \
  --scene 2 --camera C04 --prefix C04-
~~~

已附带可直接读的 PDF 和网页版（完整包 `docs/frames.html`）。在网页版中，点画面开原图，点「镜」开头的帧号回到影片里的相应位置。页面使用包内字体和原始 PNG，配文和画面顺序在 [album.py](../src/post/album.py)，样式在 [album.css](../src/post/album.css)。重排时使用以下任一组命令。第一组只生成可打印的 HTML 和新版索引，用浏览器打印时开启背景、关掉页眉页脚，按 CSS 页宽高导出。第二组还输出 PDF，另需本机 Playwright 和 Chrome 或 Chromium。交付时用 Playwright 1.55.0 与 Chrome 140.0.7339.16。图版按原像素数嵌入 JPEG，质量 96，4:4:4。要逐像素查看，请用 PNG。

~~~bash
python3 -B src/post/album.py --html build/frames.html --index build/album.tsv

python3 -B src/post/album.py --html build/frames.html --index build/album.tsv \
  --chromium "$(command -v chromium)" --pdf build/CUGB-Frames.pdf
~~~

[图版复核表](verification/book.json)逐页记录了 PDF 内的 57 张照片。可选用 pypdfium2 5.16.0 和 Pillow 9.0.1 执行以下命令，独立读取每页的图像对象、核对画幅与顺序，并从原始 PNG 另行编码 JPEG，比对内嵌的全部字节。不同版本的 JPEG 库可能输出不同的二进制数据。如需核对重排后的图册，用 `--pdf` 和 `--index` 指定新文件。

~~~bash
python3 -B src/survey/bookcheck.py --out build/book.json
~~~

## 复核运镜衔接

~~~bash
python3 -B src/survey/continuity.py CUGB-Tour.mp4 docs/shots.tsv build/sequence
python3 -B src/survey/flow.py CUGB-Tour.mp4 build/flow docs/shots.tsv --live
python3 -B src/survey/flight_image.py CUGB-Tour.mp4 build/opening.tsv
python3 -B src/survey/flight_image.py CUGB-Tour.mp4 build/south.tsv --south
~~~

[顺序表](verification/cuts.tsv)显示各段进出时的亮度和切口处明暗变化。`cut*.jpg` 每行左侧是前镜最后半秒，右侧是后镜起初半秒，各取三个时点。`shot*.jpg` 在一镜里等间距取七格。第二条命令按实速读取有声影片并记录[光流](verification/flow.tsv)。计算机处理速度不够时可以省略 `--live`。只检查一段时请使用以该段首帧开始、末帧结束的有声短片，附加 `--range 1 6` 这类参数，两个镜号都包含在内。

横负为左，纵负为上。`p50` 与 `p90` 是选区位移长度的百分位数，`centreX` 和 `centreY` 取中部，后四列在左右边缘估计水平量、在下上边缘估计垂直量。光流按 480 × 270 算，数值乘 4 折回 1080p。行号是两帧中靠后的那一帧，真正切景时跳过跨切点的估计，开场共轨处保留。快速掠过的树枝、背景和被摄者可以同时向不同方向运动，判断衔接时还要看主体位置和景别。

第一段飞行在制作镜号切换时仍是同一个镜头。第三条命令另查三处交界，在 1080p 原始尺寸观测每个交界左右各半秒的 YUV、明暗峰值和纹理点位移，见[开场检查](verification/opening.tsv)。表内每行看连续三帧的中间一帧。straddle 为 1 代表三帧跨过两个相机，next_dY 是后两帧的均亮度差。tracked 为前后往返误差均在 0.75 像素内的角点数，prior_px、next_px 为这些点的位移长度中位数，accel 是相邻两次位移之差的长度中位数。遮挡、虚焦以及找不到角点的区域还要看原图。

南门上空的摄影机从第 4383 帧连续飞到第 4844 帧。第四条命令检查[途中每一帧](verification/south.tsv)，首尾各留一帧作参照。表中 landmark_after 是最近的检查点。4427 是原有航线与延长曲线的公共点，4469、4554、4626、4693 和 4765 是六批计算的交界，交界前后没有换机。可以将两条 flight_image 命令的影片文件名改成 `build/titled`，与成片读数逐行比较。

## 提取后期完成的 RGB 剧照

成片剧照（完整包 `stills/film`）与上面的图册用途不同。需要保留空气、云影和光照效果时，可以直接使用这二十张 PNG。每一幅都在地点标注、4:2:0 色度抽样与 H.264 压缩之前取出。片名等三维工程内的文字保留。文件名是四位定剪帧号。剧照索引（完整包 `stills/film/index.tsv`）同时列出制作时的原渲染帧号。第 59 至 66 镜两者相差 408 帧。第 67 镜已按定剪帧号重渲。

完成上述三维渲染、空气计算和分镜制作后，可按下面的命令重算。若只要其中几张，在末尾加 `--frames 989 2677 4703`。先逐帧计算整镜 RGB 摘要，与制作视频时的处理前后两份摘要比对，一致后才保存图片。PNG 用无损压缩。不同平台、渲染器或工程内容会改变像素，新渲染应始终使用各自配套的分镜收据。

~~~bash
python3 -B src/post/prints.py build/raw build/sky build/light.so build/picture build/prints --workers 2
~~~

## 从播放器回查亮度和色彩

下面的命令读取成片的 H.264 视频流，检查色彩标记，将限幅 BT.709 还原为全范围 RGB，再和同帧的[压制前记录](verification/weather.tsv)对照。会同时保存逐帧 TSV 表和 JSON 汇总，全程无需把解码图像另存为文件。

~~~bash
mkdir -p build/check
python3 -B src/survey/display.py CUGB-Tour-Clean.mp4 build/check/display-clean.json
python3 -B src/survey/display.py CUGB-Tour.mp4 build/check/display-main.json
~~~

先看干净版，再看有字幕的主版。每帧在全部像素上计算两项均值，一项是按 0.2126、0.7152、0.0722 加权的亮度，另一项是最大与最小 RGB 通道值之差。后者可以核对有没有整体推高颜色，不能直接换算成感知饱和度。文字、压缩和播放器的色度插值会改变局部像素。重拍后比较自己的版本时，传入 `--weather` 和新底片及新天气层的同格式逐帧表。只有图幅、剪辑顺序、帧号都相同才适合逐帧比较。

另用 [chroma.py](../src/survey/chroma.py) 计算 [CIELAB 彩度](verification/chroma.tsv)。输入为两组不含地点卡的 AVC 分镜，以每镜的先后顺序配对。每帧按面积缩到 480 × 270，按限幅 BT.709 解码，采用 D65 白点和桌面 sRGB 显示近似。L 是平均明度，C 是像素在 a、b 两轴上到中性轴的距离。C98 是每帧第 98 百分位再按镜头平均，C_gt50_pct 是 C 大于 50 的像素百分比。最后两列给出本镜逐帧平均彩度增量的最大值和相应帧号。除保留原色的镜下特写外，用来找意外增强的颜色。该比较包含两次独立压制的差异。

~~~bash
python3 -B src/survey/chroma.py build/raw build/picture build/check/chroma.tsv --workers 4
~~~

### 复核天气处理前后的局部闪变

如同时保留了渲染阶段和后期阶段的独立视频，可逐帧对照。两个输入都用不含地点卡的 1080p 分镜，结果表名需为空。尝试单镜时在末尾加 `--shots 37`。

~~~bash
python3 -B src/survey/airtime.py --test
python3 -B src/survey/airtime.py build/raw build/picture build/check/airtime.tsv
~~~

[光照变化表](verification/airtime.tsv)中每一行以相邻三帧的中间帧编号。跨真正的剪点停算，开篇四镜则连续计算。先取 6 × 6 像素小格的平均亮度，保留底片上相对前后两帧都未变动超过 3 级的格子。再看天气处理引起的差值是否越出相邻两帧的范围。在 7 × 7 格内将越界的带符号差值求和除以 49，至少 31 格符合底片稳定条件才参与。strongest_signed 是本帧绝对值最高的区域和方向，x 和 y 为该区中心。读数是视频范围的 Y 码值。移动的云影、树梢和压缩余差都可能出现在这里，仍需回看对应画面并结合渲染原图判断。

## 片头、片尾与地点卡

~~~bash
mkdir -p build
python3 -B src/survey/title_hold.py CUGB-Tour.mp4 build/ink.tsv
python3 -B src/survey/title_hold.py CUGB-Tour-Clean.mp4 build/clean-ink.tsv
python3 -B src/survey/caption_check.py CUGB-Tour.mp4 CUGB-Tour-Clean.mp4 build/captions.json --strict
~~~

片名和署名来自场景合成器，两版都有。对照[主片](verification/ink.tsv)和[干净版](verification/clean-ink.tsv)的表格可查看文字完全显现时，字面和周围几像素内的亮度差。最后一列取较暗的笔画与较亮的背景作比较，按视频的八位 Y 码值记。读数低时请放大看天空、云缘或窗灯对文字的影响。改过字号、透明度或时长时需更新 `title_hold.py` 里的 `LAYOUT`。

[逐字读数](verification/byline.json)把两个汉字和六个拉丁字母分别取样。两个 i 的圆点还单独计量。以每个字的笔画平均亮度减去附近背景的平均亮度，记录全显时最小差值和对应帧号。淡入淡出段另列八个字平均差的逐帧变化。亮度差用于定位需要回看的帧，不能代表所有设备或观看距离下的阅读感受。

~~~bash
python3 -B src/survey/byline.py --plates-only
python3 -B src/survey/byline.py --write build/byline.json
~~~

第一行从源码中的两幅字图提取笔画边界。第二行还要读取两版电影，需先建好输出目录。复测使用 Pillow、NumPy 与 FFmpeg。直接运行 `python3 -B src/survey/byline.py` 可检查随附记录对应的字体、字图、电影和排字源码摘要。

[地名卡](verification/captions.tsv)只在有声版中。第三条命令用纯画面版预测印字区域的变化并对照成片。两版独立编码，判断文字有没有遮挡人和建筑仍要看原画。

## 剪点回放页

两个镜头之间（完整包 `docs/cuts.html`）从同一份有声电影取片段，默认前后各一秒。静帧条来自 `flow.py` 的 11 张分镜图，含画面准确帧号。运动方向看画面中部，速度看全区。柱高表示原始分轨的电平，和播放器的音量旋钮无关。

~~~bash
python3 -B src/survey/cutview.py build/flow --html build/cuts.html --table build/pace.tsv
~~~

先按上面的“复核运镜衔接”生成 `build/flow`。生成的 HTML 放在影片和 `index.html` 所在目录的下一级。交付版在 `docs` 下。新混音可追加 `--sound build/remix`。网页和表格使用相同的数据。

[读数表](verification/pace.tsv)每行对应一个交界。前后各取十二格的十一对帧，先逐帧统计本区域运动幅度的中位数与第九十百分位数，再取时间中位数，分别得到速度中值和高速区两列。全幅估计省去边角和下方字卡易覆盖的部分。中心分量用于箭头，界面上向右和向下为正。各边的音乐、环境、拟音列是半秒内对应分轨两声道的均方根电平，单位 dBFS。页面与成片同步取样，浏览器能否逐格停准还取决于本机解码与显示调度。


## 署名与可编辑性验证

片头的作者行与校名左边缘对齐，片尾的作者行与左侧项目说明共用基线。中英文都用数据目录中的 Noto Sans CJK SC Medium，按 1080p 画幅分别以 25 和 28 像素排字，补偿拉丁字母和汉字的字面高度差。细竖线宽 2 像素。颜色随两处画面的校名和资料行变化。使用 [credits.py](../src/credits.py) 的 `signature` 函数调整两处，检查第 252 和 5831 帧的排字，并回看第 4、67 镜整个淡入和停留段。

[PROJECT.json](../PROJECT.json) 中的 `author` 控制署名字、Blender 自定义属性、素材库作者栏与 MP4 标签。分镜 04 和 67 的遮幅合成器读入 [title.png](../data/title.png)、[credits.png](../data/credits.png)。改版时，先在工作副本运行 `python3 -B src/credits.py`，再重建工程、集合、补充机位和剪辑工程。改动了打包字图时应重新出受影响的镜头，更新分镜来源记录和预览。若改动署名长度，复查 [字图版式](../src/credits.py) 与 [采样框](../src/survey/title_hold.py) 的对应关系。针对新版式还需更新 [单字检查](../src/survey/byline.py) 中的 LAYOUT。离线 HTML 模板、说明文件、发行许可与引用信息请一并核对。

以下命令在完整交付目录运行。默认检查使用发行时存档的读回结果。`--probe` 另用 FFprobe 和 FFmpeg 读取两部影片的媒体标签及主片音频包摘要。

~~~sh
python3 -B src/survey/credit_check.py --probe
python3 -B src/survey/delivery.py --decode
~~~

在 Blender 里重新检查四份工程的署名，输出独立的 JSON。此处不会改动磁盘中的工程。

~~~sh
mkdir -p build/byline
for file in CUGB-Campus.blend CUGB-Collections.blend data/CUGB-Views.blend CUGB-Edit.blend
do
  stem=$(basename "$file" .blend)
  blender -b -t 4 --factory-startup --disable-autoexec --python-exit-code 1 \
    -P src/survey/authorship.py -- "$file" "build/byline/$stem.json"
done
python3 -B src/survey/credit_check.py --properties build/byline --out build/byline/readback.json --probe
~~~

需要测试改模时，可在一个空目录另存再读。该测试会复制教五楼的一块网格与材质、调整建筑位置和飞行高度。请为副本和临时写盘留出空间。以下命令中的试改文件不用于成片。

~~~sh
blender -b -t 8 --factory-startup --disable-autoexec CUGB-Campus.blend --python-exit-code 1 \
  -P src/survey/editable.py -- save build/edit-test
blender -b -t 8 --factory-startup --disable-autoexec build/edit-test/试改.blend --python-exit-code 1 \
  -P src/survey/editable.py -- check build/edit-test
blender -b -t 8 --factory-startup --disable-autoexec build/edit-test/试改.blend --python-exit-code 1 \
  -P src/render.py -- build/edit-test 24 100 4542 --device OPTIX
~~~
