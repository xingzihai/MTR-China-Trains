# 轨变 · 万象　v1.4.1 原配乐版制作工程

powered by xingzihai　·　[MTR 中国列车追加包](https://github.com/xingzihai/MTR-China-Trains)

[下载 4K60 完整版](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-170-Emblems-4K60-DV-HDR10-ALAC.mp4)　·　[分镜索引](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-170-Emblems-4K60-Storyboard.jpg)　·　[170 款镜头清单](records/coverage.tsv)　·　[制作源码](source/work/render/uhd-work/)

影片版本为 v1.4.1，车辆模型来自 v1.4.0 Emblems。全片 77.600 秒，3840 × 2160，逐行 60 fps，22 章，4,656 帧。170 个编组按速度同榜出场，每拍 24 帧。以车徽校正版 MTR 4 完整包提供的新模型为基础，片头、片尾、机位、材质及风格化效果由独立场景程序渲染。MTR 3 兼容层和互动图鉴无需参与制作。

本制作档案仅对应项目原配乐版。影片、完整模型、音频、安装包和中间帧均不内嵌。恢复工具从原项目已发布的无损母版单独提取 ALAC，检查原文件和解码后的 24 位 PCM 校验值。视频全程重新渲染。

## 准备素材

- [完整 Git 仓库的固定提交](https://github.com/xingzihai/MTR-China-Trains/archive/24713dd3d5dca001afaa2495b214ff213580645f.zip)，选择同时含 Fine、Promo、film 的仓库目录。
- [v1.4.0 的 ChinaTrains-Emblems-MTR4-1.21.4.zip](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.0/ChinaTrains-Emblems-MTR4-1.21.4.zip)，保持压缩状态。
- [v1.2.1 原生 4K 完整版](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.1/MTR-China-Trains-170-Native-4K60-DV-HDR10-ALAC.mp4)，保留原文件直至验片结束。
- 环境图可由仓库 [Velocity 绘制程序](https://github.com/xingzihai/MTR-China-Trains/blob/24713dd3d5dca001afaa2495b214ff213580645f/Promo/Velocity/source/make.py) 按固定随机种子 8956 和 3693 重建。若已有本项目早期制作档案中的 `assets/Promo/Velocity/source/sky.png`，可在恢复命令中加入 `--sky` 和该文件路径。两种方式都会校验 8192 × 1080 RGB 像素摘要。

## 运行条件

本次使用 Linux x86-64、Intel Iris Xe、Mesa EGL、iHD VA-API 和逻辑 CPU 0 至 15。并发调度 3 个场景任务及硬件编码，要求允许使用至少 4 个逻辑 CPU，核显支持 OpenGL 4.3 与至少 4 倍 MSAA，并拥有 `/dev/dri/renderD128` 的读写权限。建议预留 65 GiB 以上可用空间放置临时模型、4K PNG 和多轮码流。

工具包括 Python 3.12、Bash、flock、g++ 13、OpenMP、libdeflate.so.0、带 hevc_vaapi、scale_vaapi、zscale、tonemap 的 FFmpeg/ffprobe 6.1.1 和 [dovi_tool 2.3.5](https://github.com/quietvoid/dovi_tool/releases/tag/2.3.5)。使用 Noto Sans CJK Bold、DejaVu Sans、DejaVu Sans Mono、Nimbus Sans Narrow Bold 等字体。Python 环境使用 NumPy、Pillow、SciPy、PyAV、ModernGL、glcontext、skia-python、OpenCV、fontTools、mapbox-earcut、CairoSVG。录制环境可检测的版本及模型索引校验值见 `VERSION.json`。

## 在新目录恢复

解压后，在本说明所在目录执行。将输入路径换为本地实际路径，输出选用仓库与档案之外的空白位置。首次执行恢复时，输出目录应当尚未创建。

```bash
repo="$HOME/build/MTR-China-Trains-24713dd3d5dca001afaa2495b214ff213580645f"
pack="$HOME/Downloads/ChinaTrains-Emblems-MTR4-1.21.4.zip"
master="$HOME/Downloads/MTR-China-Trains-170-Native-4K60-DV-HDR10-ALAC.mp4"
work="$HOME/build/emblems-original-score"
sha256sum --check --quiet SHA256SUMS.txt
python3 -B restore.py --repo "$repo" --check
python3 -B restore.py --repo "$repo" --pack "$pack" --master "$master" \
  --dovi-tool "$(command -v dovi_tool)" --work "$work"
cd "$work"
bash launch.sh check
bash launch.sh
```

`restore.py --check` 只校验档案和仓库输入。实际恢复会复制源码、生成环境图、按 FORMATIONS.tsv 重建三套模型及 634 个车辆定义，并复查三份图鉴编组目录和三个模型索引。保持 Python 环境一致并启用断言。原片通过本地符号链接用于核对音频包。

`launch.sh check` 检查核显能力及帧进度。正常启动会调度分镜，按 24 帧独立保存编码断点，随后合成、封装并验片。中断后在同一目录重新执行 `bash launch.sh`。若局部失败，请查看 `work/logs/` 和 `work/encode.log`。单独复验已完成的影片，可执行 `bash launch.sh qa`，需保留工作区码流及原音轨。

成片在 `work/render/Promo/Prism/UHD/Emblems-4K/MTR-China-Trains-170-Emblems-4K60-DV-HDR10-ALAC.mp4`。同级 `制作记录` 含分镜索引和 SDR 预览。相同参数在不同驱动、工具链或字体版本下可能产生差异。动态元数据根据浮点画面测光生成，软件回读未涵盖认证监视器的观感评估。

## 独立复核

在保留全部工作区文件的前提下，可从上一步的工作目录另做检查。沿用同一终端设置的 `pack` 和 `work` 变量，使用绝对路径。

```bash
cd "$work"
source work/env.sh
MTR_EMBLEMS_PACK="$pack" python3 -B independent.py source movie
```

脚本核对模型、车序、PNG 完整性、码流、章节和音频包。对照本次发布时生成的[模型与帧校验](records/verified.json)和[原生帧索引](records/native.tsv)，可区分渲染阶段与编码阶段的差异。原始分轨另见[原声工程说明](film/audio.md)。

## 查阅制作记录

| 路径 | 内容 |
| --- | --- |
| `manifests/project.tsv` 与 `manifests/render.tsv` | 固定提交的输入摘要，以及本次适配的场景和后期脚本清单。 |
| `source/work/render/uhd-work/` | 场景、着色器、文字、测光、编码、封装和验片源码。其下 `old/` 提供沿用机位的渲染程序与历史分镜定位表。 |
| `records/coverage.tsv` 与 `records/shots.tsv` | 本版 170 个编组的顺序、速度排名和出场帧。 |
| `records/gops.tsv`、`records/pq.tsv`、`records/final.json` | 194 组编码参数、4,656 份逐帧测光和 174 段动态元数据。 |
| `records/streams.json`、`records/qa-final.json`、`records/scores.tsv` | 视频轨、音轨和章节，码率及原配乐 PCM 摘要，256 × 144 回读样本的相邻帧比较。 |
| `records/motion.tsv` | 指定 43 段跟拍镜头在 640 像素宽画面上的背景光流。 |

软件采用 AGPL-3.0-only。原创画面、文档等在作者有权许可的范围内按 CC BY-NC-SA 4.0 发布。第三方材料、商标和环境纹理沿用原有条款。详见 [LICENSE](LICENSE)、[免费声明](Fine/All/NOTICE.txt) 和[原声音轨制作说明](film/audio.md)。
