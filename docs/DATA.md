# 学院路校区 · 地图、高程与字体

**作品作者　Miical**　·　《去往山河的路》

Blender 重建直接读取 [data](../data/) 中的整理结果。地图、校外建筑数据、高程和字体各自沿用上游条款。Miical 的原创部分采用 [MIT + NO CLAUDE 1.0](../LICENSE)。[第三方声明](../THIRD_PARTY_NOTICES.md)列出各项来源和适用范围。

## 校园与城市底图

**© OpenStreetMap contributors** · [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [openstreetmap.org/copyright](https://www.openstreetmap.org/copyright) · [随附原文](licenses/ODbL-1.0.txt)

| OSM 派生数据 | 来源与处理 |
| --- | --- |
| [site.json](../data/site.json) | [OSM API 0.6 校区范围](https://api.openstreetmap.org/api/0.6/map?bbox=116.331,39.980,116.351,39.996)，北京时间 2026 年 12 月 26 日留存。筛选 1,300 条 way，保留轮廓与部分标签。键为本次 XML 中的顺序号，记录首项为原 way ID。 |
| [street_nodes.json](../data/street_nodes.json) | 同一 XML 中的 55 个车站、出入口等节点，以 OSM node ID 为键，保留选取的标签和本地坐标。 |
| [surface.json](../data/surface.json) | [layout.py](../src/layout.py) 从校区底图整理建筑索引、路网和铺装网格。部分线路、路宽与路缘经调整，周边树位由程序生成。 |
| [osmbj.json.gz](../data/osmbj.json.gz) | [Geofabrik 北京提取包](https://download.geofabrik.de/asia/china/beijing/) 的 [2026-12-25 PBF](https://download.geofabrik.de/asia/china/beijing-261225.osm.pbf)，文件头时间 `2026-12-25T21:21:35Z`。[city_prep.py](../src/city_prep.py) 筛选、投影、裁切、去重和简化后，保留 18,911 个建筑轮廓、12,472 段道路或水道、4,833 块地表及 64 条铁路记录。 |

平面坐标以东经 116.342°、北纬 39.990° 为原点。经纬差分别乘 85,400 和 111,035 得近似东、北向米数，再顺时针旋转约 2°。小数位仅用于几何拼接。校界、路宽和建筑尺寸不作为测绘成果。

[ODbL 第 4.2–4.6 节](https://opendatacommons.org/licenses/odbl/1-0/)区分派生数据库与渲染图、影片等作品。公开传递数据库时保留许可和署名。公开使用派生库或据其制作的作品时，派生库遵循第 4.4 节的相同方式共享条款，并向接收者提供机器可读的派生库或完整变更资料。本包随附上表四份 OSM 派生数据。公开展示作品时标注数据来源及许可，视频署名位置见 [OSMF 指南](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines#TV,_film,_or_video_productions)。

## 校外建筑体量

**3D-GloBFP** · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [随附原文](licenses/CC-BY-4.0.txt)。数据反映约 2020 年的建筑及预测高度。下列两个 Figshare 版本均发布于 2025 年 11 月 1 日。

Yangzi Che, Xuecao Li, Xiaoping Liu, Yuhao Wang, Weilin Liao, Xianwei Zheng, Xucai Zhang, Xiaocong Xu, Qian Shi, Jiajun Zhu, Honghui Zhang, Hua Yuan, Yongjiu Dai. [3D-GloBFP: the first global three-dimensional building footprint dataset](https://essd.copernicus.org/articles/16/5357/2024/). *Earth System Science Data* 16, 5357–5374 (2024).

| 版本 DOI | 网格与原文件 | 许可核对 | 保留条数 |
| --- | --- | --- | ---: |
| [10.6084/m9.figshare.28904453.v4](https://doi.org/10.6084/m9.figshare.28904453.v4) | 2292 · [54101543](https://ndownloader.figshare.com/files/54101543) | [DataCite](https://api.datacite.org/dois/10.6084/m9.figshare.28904453.v4) | 32,732 |
| [10.6084/m9.figshare.28906499.v3](https://doi.org/10.6084/m9.figshare.28906499.v3) | 2350 · [54107210](https://ndownloader.figshare.com/files/54107210) | [DataCite](https://api.datacite.org/dois/10.6084/m9.figshare.28906499.v3) | 14,722 |

[globfp.json.gz](../data/globfp.json.gz) 独立保存。转换时按范围、面积与高度筛选，取首个多边形部分，投影并简化外环，高度取至 0.1 米，保留网格号与源行号。[city.py](../src/city.py) 在建模时避开近区、既有楼廓、道路和部分地表，补入 6,372 个远景体量，限高 115 米。

[city.py](../src/city.py) 和 [urban.py](../src/urban.py) 也对缺少高度及层数的部分校外建筑查询 48 米内至多 3 个邻近样本。此次复算中，远景 14,181 个、校外近景 278 个建筑轮廓以此估高。结果经层高换算、限幅等处理，仅供背景造型。校内主体未据此逐楼定高。

校内有一处也参考了 2292 原件。眷 27 楼西侧在旧校园图上标为菜站，另见 2018 至 2020 年公开记录。3D-GloBFP 第 409865 条要素（从零计）的外环只用于估计该处量体。边界与路缘有冲突，建模按街道作东南方向约 4 米的让位，缩到约 8.3 × 15.7 米。预测高度约 20 米，周边密集住宅会影响估计，模型暂用一层。保留位置假设，不断言其在 2026 年底的存续、原貌或经营状态。详见 [homes.py](../src/homes.py) 与资料对照 C145。此项没有计入上表校外筛选数。

## 远山

**Mapzen Terrain Tiles / Skadi** · SRTM data courtesy of the U.S. Geological Survey.

[数据入口](https://registry.opendata.aws/terrain-tiles/)中的四块 [Skadi](https://github.com/tilezen/joerd/blob/master/docs/formats.md#skadi) 高程文件为 [N39E115](https://elevation-tiles-prod.s3.amazonaws.com/skadi/N39/N39E115.hgt.gz)、[N39E116](https://elevation-tiles-prod.s3.amazonaws.com/skadi/N39/N39E116.hgt.gz)、[N40E115](https://elevation-tiles-prod.s3.amazonaws.com/skadi/N40/N40E115.hgt.gz) 与 [N40E116](https://elevation-tiles-prod.s3.amazonaws.com/skadi/N40/N40E116.hgt.gz)。[USGS](https://www.usgs.gov/centers/eros/science/usgs-eros-archive-digital-elevation-shuttle-radar-topography-mission-srtm-1) 记载 SRTM 任务于 2000 年采集。[Tilezen 来源说明](https://github.com/tilezen/joerd/blob/master/docs/data-sources.md)和[覆盖索引](https://elevation-tiles-prod.s3.amazonaws.com/docs/footprints.geojson.gz)显示本区由 SRTM 覆盖，源标称约 90 米，输出网格间距 1 角秒。合成瓦片无法逐点确证来源。公有领域说明、美国境外版权提示及致谢格式见 [Tilezen 署名页](https://github.com/tilezen/joerd/blob/master/docs/attribution.md#srtm)。

[relief_prep.py](../src/relief_prep.py) 拼接四块 HGT，在半径 6.25–54.10 千米内采样 158 圈、每圈 1,856 点。以局部中值 55 米为参考，近似扣除曲率、限制近端高度并取整。[relief.json.gz](../data/relief.json.gz) 仅用于[远山轮廓](../src/relief.py)。

## 字体

[字体文件](../data/fonts/)均保留原字形和内嵌署名。前三款适用 [SIL Open Font License 1.1](https://openfontlicense.org/open-font-license-official-text/)，第四款随附 Bitstream Vera 条款。

| 工程文件 | 版本及来源 | 署名与随附许可 |
| --- | --- | --- |
| `NotoSansCJKsc-Medium.otf` | 2.004 · [Noto CJK](https://github.com/notofonts/noto-cjk/tree/main/Sans/OTF/SimplifiedChinese) | © 2014–2021 Adobe · [Noto-OFL.txt](../data/fonts/Noto-OFL.txt) |
| `MaShanZheng.ttf` | 2.003 · [Google Fonts](https://github.com/google/fonts/tree/main/ofl/mashanzheng) 原名 `MaShanZheng-Regular.ttf` | © 2018 The Ma Shan Zheng Project Authors · [MaShanZheng-OFL.txt](../data/fonts/MaShanZheng-OFL.txt) |
| `Iansui-Regular.ttf` | 1.012 · [Google Fonts](https://github.com/google/fonts/tree/main/ofl/iansui) | The Iansui Project Authors · [Iansui-OFL.txt](../data/fonts/Iansui-OFL.txt) 标注 2022 年，字体内嵌署名为 2025 年 |
| `DejaVuSerif.ttf` | 2.37 · 系统 `fonts-dejavu-core` 所附 [DejaVu Serif](https://github.com/dejavu-fonts/dejavu-fonts/releases/tag/version_2_37) | © 2003 Bitstream, Inc.，DejaVu 修改归公有领域 · [项目条款](https://dejavu-fonts.github.io/License.html) · [DejaVu-LICENSE.txt](../data/fonts/DejaVu-LICENSE.txt) |

[core.py](../src/core.py) 调用上述字体制作标识。[riser_print.py](../src/riser_print.py) 使用 Noto 绘制 `steps0.png`、`steps2022.png` 两张台阶图案。

## 模型估计与核对记录

[aerial.tsv](../data/aerial.tsv) 和 [aerial_camera.json](../data/aerial_camera.json) 记录航片 R302_001 的[选点与相机拟合](../src/calibration.py)。[ores.json](../data/ores.json) 保存由 P064–P077 [拟合的矿石参数](../src/survey/specimens.py)。这些量均为图像校准结果，素材出处见[参考索引](REFERENCES.md)。

2026-12-26 核对原 XML 的选定 ID、标签和坐标，按相同参数重建地表、街区、补景、远山与台阶图案，均与交付文件逐字节相同。三款中文字体及许可比对上游原件，DejaVu 比对系统包。两份许可证分别取自 [Open Data Commons](https://opendatacommons.org/licenses/odbl/odbl-10.txt) 和 [Creative Commons](https://creativecommons.org/licenses/by/4.0/legalcode.txt)，均已核验为 UTF-8 纯文本。API 查询会更新，提取包可能滚动下线。以下摘要对应实际使用的原始下载文件。

<details>
<summary>原始输入 SHA-256，按来源和文件号标识</summary>

~~~text
8833514cbf8eb81d366520996e410590e5b815fca7a2874db4476c87297595f1  OSM API bbox XML (map2)
1a7e83cd2f9fe73966d23cf82d71756750e705dc11839694f61e91a8205bd682  beijing-261225.osm.pbf
d299407d7917157e67f0becc3c4a926eb05fe7799eccf2fafb2526327fba458c  Figshare 54101543 (ZIP)
fff3005c9c38edc8b8014764028bdd66d21528d7c0e9afc8b53ea70cd8149bda  Figshare 54107210 (ZIP)
4d01c39206ab6aa7e9ced0f45bdf6b9e224ad972886c612b7468aeb2a29b330c  N39E115.hgt.gz
1795e26860f965d414ff8924cf47af100e950370335d9989dc81ad78c49d57bf  N39E116.hgt.gz
835f3af7ffd4918442e80e0936d460967a86ec808c3a5eedacf2b723cfe059ce  N40E115.hgt.gz
8845fa2156d785f7fecfc743770b22c2b345ee2af0890bc35234c725774ee349  N40E116.hgt.gz
~~~

</details>
