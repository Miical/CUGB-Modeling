# 《去往山河的路》交付说明

**项目作者　Miical、OpenAI Codex（AI 共同作者）**　·　发行版 1.0.0　·　中国地质大学（北京）学院路校区

Miical 发起项目，负责创作指导与审片。OpenAI Codex 参与资料核对、建模、运镜、剪辑、声音制作及工程验证。影片署名与原创部分的版权标注均为 Miical。

离线导览（完整包 `index.html`）　／　正片（完整包 `CUGB-Tour.mp4`）　／　模型册（完整包 `docs/blocks/index.html`）　／　[重建说明](REBUILD.md)　／　[验收记录](AUDIT.md)

## 打开作品

| 内容 | 相对路径 | 字节 | SHA-256 前 16 位 |
| --- | --- | ---: | --- |
| 主片（完整包 `CUGB-Tour.mp4`） | `CUGB-Tour.mp4` | 792,685,696 | `c6096d9d30b1d8ca` |
| 纯画面版（完整包 `CUGB-Tour-Clean.mp4`） | `CUGB-Tour-Clean.mp4` | 786,053,814 | `83a6551e2eb0f82a` |
| 三维工程（完整包 `CUGB-Campus.blend`） | `CUGB-Campus.blend` | 1,482,061,291 | `0cb65ef70219761c` |
| 建筑集合库（完整包 `CUGB-Collections.blend`） | `CUGB-Collections.blend` | 151,279,082 | `739e78acefd00bfb` |
| 剪辑工程（完整包 `CUGB-Edit.blend`） | `CUGB-Edit.blend` | 96,658 | `f56abe65d018ea2d` |
| 补充机位（完整包 `data/CUGB-Views.blend`） | `data/CUGB-Views.blend` | 69,136 | `bf3690a6bb05298f` |
| 取景手记（完整包 `docs/CUGB-Frames.pdf`） | `docs/CUGB-Frames.pdf` | 54,244,878 | `6476f2d665840bf4` |

有声主片包含原声配乐、环境声、拟音和 47 处中文地点卡。纯画面版没有声音和地点卡。两版在同一帧切镜，均为 1920 × 1080、24 帧每秒、5,874 帧，长度 4 分 04 秒 18 帧。

- 直接播放任一 MP4。离线导览还可以按地点找机位、看南门路线或切换两个版本。
- 用 Blender 4.5.9 LTS 打开三维工程。时间线在场景 01。场景 02 提供独立取景，场景 03 提供正北视图。在文本编辑器内找「00 · 使用说明」。
- 剪辑工程通过相对路径读取干净版、[地名图层](../data/plates/)与[声音分轨](../sound/)。请保留目录层级，避免同时播放总混音与三个分轨。
- 若分开发行，将 `CUGB-Resources.zip` 解压到一个空目录，把名称为 `CUGB-` 开头的两个 MP4、三维工程和建筑集合库放入解压后的根目录，和 `README.md` 同级。若已拿到完整文件夹，无须再次解压或复制文件。

## 署名和复核

片头第 4 镜的署名在校名下方，片尾第 67 镜在数据署名右侧。两处 Miical 与相邻文字共用 Noto Sans CJK SC Medium 字体，分别沿用校名的暖白和片尾资料的冷白，细竖线与校址分隔一致。全显帧各为 207–280 和 5762–5874。按工程帧号计，均含首尾。两版分别检查 787 个区域读数，其中片头作者有 74 帧、片尾作者有 113 帧。两版作者字芯与邻近背景的平均亮度差最低为 109.8 个 Y 级，字芯 P10 与背景 P90 的差最低为 76.0 个 Y 级。见[署名字段与画面检验](verification/credits.json)。还可查阅[每个字母的读数和淡入淡出过程](verification/byline.json)。

| 检查项 | 结果 |
| --- | --- |
| 画面与剪辑 | 两部影片各逐镜解码对照 67 镜。署名处从 Blender 重渲 374 帧，余下 5,500 帧逐镜解码摘要与上次验收版一致。 |
| 实速播放 | [有声版](verification/playback.json)和[纯画面版](verification/clean-screen.json)均以原速播放到第 5,874 帧，浏览器的解码丢帧和损坏计数为零。回调的抽样限制见审计记录。 |
| 声音 | 主片 AAC 音包与改版前相同。综合响度 -16.0 LUFS，真峰值 -2.3 dBTP。[284 处同步检查](verification/sound.json)实测最大绝对偏差为 0 个采样。 |
| 三维工程 | 重新构建并比对 44,837 个数据块。移动工程后在无散装资源的目录渲染 10 个画面。另存试改副本，复核楼体、顶点、材质与机位变化。 |
| 元数据 | 两版电影、3 个场景、剪辑场景、90 组建筑资产、19 个补充相机、离线图册及 [PROJECT.json](../PROJECT.json) 使用 Miical 署名。 |

在完整文件夹根目录运行以下命令。第一条核对随附清单。第二条还核对 MP4 作者、音频包以及两部影片逐镜解码结果。第三条核查出处索引与模型源码的对应关系。所需工具为 Python 3.10 或以上版本、FFmpeg 和 FFprobe。

~~~sh
sha256sum -c SHA256SUMS
python3 -B src/survey/delivery.py --decode
python3 -I -B docs/references/catalog.py --verify-src
~~~

## 使用范围

公开资料年代不一，背面、屋顶、室内和远景含推断。90 个核查组中，正片内有 73 组可辨认到整体或局部，16 组无法可靠指认，另有 1 处绿地。19 个补充机位覆盖其中 15 组未能可靠指认的对象。详见[建筑记录](footprints.tsv)与[造型及取景判读](AUDIT.md)。作品用于空间展示与创作。

Copyright © 2026 Miical。原创部分采用 [MIT + NO CLAUDE License 1.0](../LICENSE)。地图、地理资料、字体及其他第三方内容均保留各自条款，见[第三方声明](../THIRD_PARTY_NOTICES.md)和[地理数据说明](DATA.md)。
