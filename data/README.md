# 学院路校区 · 数据目录

- site.json、surface.json、street_nodes.json 和 osmbj.json.gz 源于 © OpenStreetMap contributors，沿用 Open Database License 1.0。见 [署名与版权](https://www.openstreetmap.org/copyright) 与 [许可](https://opendatacommons.org/licenses/odbl/1-0/)。
- globfp.json.gz 为 Che 等人 3D-GloBFP 的裁切、投影及简化，沿用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，源自 [2292](https://doi.org/10.6084/m9.figshare.28904453.v4) 和 [2350](https://doi.org/10.6084/m9.figshare.28906499.v3)。
- relief.json.gz 为 [Mapzen Terrain Tiles / Skadi](https://registry.opendata.aws/terrain-tiles/) 的远景采样。SRTM data courtesy of the U.S. Geological Survey.
- fonts/ 内有四种字体及各自许可。PNG 为项目绘制的台阶图形及片头片尾，作者署名 Miical。aerial* 与 ores.json 为相机估计、选点及拟合数据。

详细来源、作者、变更与条款见 [DATA.md](../docs/DATA.md)。

- `showers.npz` 存储程序计算的云层透射积分。可用 [cloud_prep.py](../src/cloud_prep.py) 与 [cumulus.cpp](../src/cumulus.cpp) 重算。
- `audio/` 保留 Sound 为本片生成的 28 个原始 WAV 及[生成记录](audio/creation.json)。各条用途、格式、长度与摘要见[声音来源](../docs/post/audio-sources.tsv)。混音素材中的环境声为声音设计。
- `plates/` 是[地名表](../docs/post/places.tsv)派生的透明字卡与淡变关键帧，供剪辑工程引用。具体步骤见[声音和地点标注](../docs/POST.md)。
- [plan-view.json](plan-view.json) 为 B01 正射总图的尺寸、中心、视线、两个屏幕基向量，取自重新打开的工程。供播放页将外景机位对齐到总图。
- [angles.json](angles.json) 与 CUGB-Views.blend（完整包 `data/CUGB-Views.blend`） 存放 19 个独立补充机位。后者为 Blender 相机集合库，可追加到校园的场景 02。操作见[重建说明](../docs/REBUILD.md)。
