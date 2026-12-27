# 去往山河的路 · CUGB-Modeling

**Miical** · **OpenAI Codex** (AI co-author)　/　中国地质大学（北京）学院路校区　/　Blender 4.5.9 LTS

![The title and Miical’s credit above the campus at sunrise](gallery/opening.jpg)

*The Road to Mountains and Rivers* follows a day at China University of Geosciences, Beijing. The camera slips past a ginkgo leaf at dawn, follows students from a wet street into a laboratory, then flies through the south gate and circles back to the climbing wall. The last view looks west across the floodlit grounds.

The editable campus, the camera animation and the film share one [67-shot timeline](docs/shots.tsv). The film runs **4 minutes 4.75 seconds** at 24 fps, or 5,874 frames.

[中文说明](#中文说明) · [交付清单](docs/DELIVERY.md) · [Build guide](docs/REBUILD.md) · [Scene and film audit](docs/AUDIT.md) · [Data credits](THIRD_PARTY_NOTICES.md) · [Release instructions](docs/RELEASES.md)

## Watch or edit

The source checkout includes the modeling code, scene inputs, fonts, camera paths, titles and verification records. The large downloads travel as five release assets. Choose the matching **1.0.0** set from the distribution supplied with this checkout or the project's Releases page once published.

| File | Use |
| --- | --- |
| `CUGB-Tour.mp4` | Watch the 1080p film with Chinese location titles, original score, ambience and foley. |
| `CUGB-Tour-Clean.mp4` | Use the same edit without sound or location titles. The film title, Miical credit and data credits remain. |
| `CUGB-Campus.blend` | Open the animated campus, still cameras and north-up plan in Blender. The scene resources are packed. |
| `CUGB-Collections.blend` | Append any of 90 independently editable architectural groups. |
| `CUGB-Resources.zip` | Restore the edit project, 19 extra cameras, source, audio inputs and stems, location graphics, stills, offline player and audit records. |

For an offline edition that is already assembled, open `release/index.html` or play either MP4 directly. For separate downloads, put the five files together in `dist/`, then run these commands from the repository root in Python 3.10 or later.

~~~sh
python3 -B tools/release.py verify
python3 -B tools/release.py restore
python3 -B release/src/survey/delivery.py --decode
~~~

Restoration uses an empty destination and checks all files against the [asset inventory](docs/assets.json). Keep the restored folder together for the relative media paths in `CUGB-Edit.blend`. The final decoding check requires FFmpeg and FFprobe.

![After rain, in the laboratory, and above the south gate](gallery/campus.jpg)

## Build the campus from source

The three-dimensional scene builds offline from this checkout. Stock Blender supplies its own Python interpreter. Start at the repository root.

~~~sh
mkdir -p build
blender -b --factory-startup --disable-autoexec -t 12 --python-exit-code 1 \
  -P src/build.py -- --samples 512 --sky 4096 \
  --out build/CUGB-Campus.blend --table build/shots.tsv
blender -b --factory-startup --disable-autoexec -t 8 build/CUGB-Campus.blend \
  --python-exit-code 1 -P src/survey/project.py -- build/readback --inputs
~~~

For the full film workflow, restore the assets and follow [the rendering guide](docs/REBUILD.md) from inside the restored folder. The [post-production notes](docs/POST.md) cover the weather pass, score, sound bridges and caption timing. Optional Python packages are pinned in [requirements.txt](requirements.txt).

| Where to start | What you can change |
| --- | --- |
| [src/build.py](src/build.py) and [src/edition.py](src/edition.py) | Modeling stages, shared geometry, light and embedded guides |
| [src/itinerary.py](src/itinerary.py) and [src/film.py](src/film.py) | Camera routes, framing and timing |
| [src/credits.py](src/credits.py) and [PROJECT.json](PROJECT.json) | Opening and closing artwork, author and film metadata |
| [docs/post/places.tsv](docs/post/places.tsv) and [sound/cues.tsv](sound/cues.tsv) | Location captions and synchronized sound cues |
| [docs/REFERENCES.md](docs/REFERENCES.md) and [docs/DATA.md](docs/DATA.md) | Evidence, processing decisions and data provenance |

## 中文说明

《去往山河的路》是一部展现地大北京学院路校区的三维短片。**Miical** 发起项目，指导影片创作并参与多轮审片。**OpenAI Codex** 作为 AI 共同作者，参与资料核对、三维建模、运镜设计、剪辑、声音制作与工程验证。

主片有中文地点说明、配乐、环境声和拟音。纯画面版去掉声音和地点卡，保留片名、作者与数据来源。片长 4 分 04 秒 18 帧，共 67 镜。

拿到完整交付目录后，打开 `release/index.html` 可按地点、镜号和声响查找画面。第 58 镜从南门穿入校园，打开路线图可对照摄影机的高度和朝向。用 Blender 打开 `CUGB-Campus.blend`，场景 01 是影片，02 用于取景，03 是正北总图。剪辑工程需要同目录的媒体和子目录。

工程依据不同时期的公开实景资料重建。建筑高度、遮挡面、室内及远景含估计，人物与天气为创作。全片以校园空间为主，家属区集中展示。逐栋辨认情况见[覆盖表](docs/post/coverage.tsv)，未在片中可靠辨认的建筑可查模型册与补充机位。此项目不适合测绘、施工或导航。

## Authors

| Author | Contribution |
| --- | --- |
| [Miical](https://github.com/Miical) | Initiated the project, directed the film and reviewed successive cuts. |
| OpenAI Codex (AI co-author) | Researched the campus, wrote the Blender modeling and camera code, assembled the picture and sound, and tested the release. |

## Film credits and license

![Miical’s end credit over the floodlit track, facing the Western Hills](gallery/closing.jpg)

The opening credit sits below the university name. The closing credit shares a baseline with the campus description. Both use the same Noto Sans CJK SC Medium lettering as the surrounding text. The [credit report](docs/verification/credits.json) lists the author fields and the frames where the name is fully visible. [Letter-by-letter measurements](docs/verification/byline.json) cover the moving backgrounds and fades in both films.

Copyright © 2026 **Miical**. Original contributions use the [MIT + NO CLAUDE License, MITNC-1.0](LICENSE). Section 2 restricts who may use the work. Please retain the [third-party notices](THIRD_PARTY_NOTICES.md), including © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), Che et al. [3D-GloBFP](https://doi.org/10.5194/essd-16-5357-2024) and Mapzen Terrain Tiles / Skadi, with SRTM data courtesy of the U.S. Geological Survey. [Citation metadata](CITATION.cff) is included.
