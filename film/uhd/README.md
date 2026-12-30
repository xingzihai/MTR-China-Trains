# 轨变 · 万象　v1.2.1 原生 4K60 制作档案

> 当前版本见 [v1.4.1 原配乐完整版](../README.md)和[车徽校正版渲染工程](../emblems/README.md)。本目录保留 v1.2.1 的制作记录，供重现旧版及提取当时的无损音轨。

powered by xingzihai

[下载 4K60 完整版](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.1/MTR-China-Trains-170-Native-4K60-DV-HDR10-ALAC.mp4)　·　[渲染工程](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.1/MTR-China-Trains-4K60-Source.zip)　·　[仓库完整源码](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.1/MTR-China-Trains-Source.zip)　·　[版本与校验](https://github.com/xingzihai/MTR-China-Trains/releases/tag/v1.2.1)

![从最终 MP4 提取的八帧 SDR 预览，含片头、像素段、出库、开门分屏、会车、货运、磁浮和沙盘](preview.jpg)

## 版本与剪辑

影片长 77.600 秒，3840 × 2160，逐行 60 fps，共 4,656 帧。原片 22 章，车型顺序、速度榜、每拍 24 帧的切点及音频同步均保留。与 [MTR-China-Trains v1.2.0](https://github.com/xingzihai/MTR-China-Trains/tree/fa7c97cb142cc7b2fd55abe92c432f79e2422d95) 下的三份车辆目录逐一核对，铁路 54 款、地铁 66 款、其他城市轨道 50 款，170 个不同编号全部匹配。见[中文镜头清单](coverage.tsv)与[渲染表](shots.tsv)。下表帧号从零开始，包含首尾两端。

| 帧号 | 本次原生渲染场景 | 对应拍号 |
| --- | --- | --- |
| 0–95 | 磁浮前灯与隧道 | 片头 |
| 744–839 | 像素四城 | 28–31 |
| 1272–1655 | 七线出库 | 50–65 |
| 1680–1871 | 站厅、开门与熊猫吊环分屏 | 67–74 |
| 1872–2063 | 驾驶室会车 | 75–82 |
| 2952–2975、3048–3071 | NX70、X70 俯拍 | 120、124 |
| 4152–4271 | 上海磁浮飞城与延续镜头 | 170 |
| 4272–4655 | 立体沙盘、灯光和署名 | 片尾 |

本次补渲 1,512 帧，覆盖余下 39 款及首尾。另 131 款已使用同版模型在 4K 渲染，保留 3,144 帧的 HEVC 图像数据，逐帧比对通过。合成阶段没有沿用 1080p 成片放大镜头。原生 4K 指画面渲染和输出画幅，材质、反射和特效会独立采样。像素段先用新版模型渲染再做像素化。片尾沙盘远景采用新版网格派生的低细节模型。镜头按原机位与特效重建，车辆细节、涂装和局部光影随新版模型变化。

## 母版验证

- Intel Iris Xe 核显执行 EGL 绘制、GLSL 调色及 VA-API HEVC Main 10 编码。渲染进程限制在 16 个逻辑核中的 8 个，低优先级运行。
- 10 位、4:2:0、BT.2020 PQ，平均视频码率约 75.48 Mbps。HDR10 基础层与 Dolby Vision Profile 8.1、Level 9、CM v4.0。按 174 段亮度测量生成动态元数据，从最终封装回读并逐帧验证 4,656 份 RPU。使用开源 dovi_tool 2.3.5，未使用杜比认证母版流程，未在杜比视界显示设备上实测。抽帧图已转换至 SDR，只供核对构图。
- 24 位、48 kHz 双声道 ALAC，910 个音频包与上一版逐字节一致。解码为 s24le 后每声道 3,724,800 个采样，SHA-256 与原无损音源相符。
- 全片核显解码并在缩小的校验帧上比较相邻画面，未检出相邻相同帧。对 43 个跟拍镜头按原遮罩测光流，每个镜头的位移中位数方向均正确。详见 qa-final.json、motion.tsv、unchanged.log 和 package.log。scores.tsv 是剪辑构图对照数据。

## 快速检查与复用

[本版渲染工程](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.1/MTR-China-Trains-4K60-Source.zip)包含场景程序、着色器、4K 文字、编码和封装脚本、逐镜头及逐帧测量数据。完整仓库的 `film/uhd` 下也有相同文件。[old](old/README.md) 保存前一阶段的程序与参数，包含 131 款车的原生渲染源码。该目录中的 39 款放大记录只描述中间版本。最终版本请以顶层 [shots.tsv](shots.tsv)、[gops.tsv](gops.tsv) 和 [qa-final.json](qa-final.json) 为准。

复用已确认的 131 个镜头时，从本次发布的 MP4 读取原生图像与 ALAC 数据即可。公开版 `reuse.py` 支持直接校验这份成片，省去制作时使用的中间母版。它检查完整 MP4 的 SHA-256 和 3,144 个视频帧的图像摘要，再将原生镜头分组写入 `base/`，音轨写入 `audio/170.m4a`。请保留输入文件，另用空目录输出。

在 Linux 上准备 Python 3.12、PyAV 12.3 和 FFmpeg。将[仓库源码](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.1/MTR-China-Trains-Source.zip)解压到工作区，确保仓库文件夹名为 `MTR-China-Trains`。在工作区另建 `input`，将本版 MP4 原名放入其中。在工作区执行以下命令，后续脚本都在工程副本中运行。

```bash
export MTR_ROOT="$PWD"
export MTR_MASTER="$MTR_ROOT/input/MTR-China-Trains-170-Native-4K60-DV-HDR10-ALAC.mp4"
export UHD="$MTR_ROOT/uhd-work"
cp -a MTR-China-Trains/film/uhd "$UHD"
cd "$UHD"
python3 reuse.py
```

## 从模型渲染与封装

1. 按[游戏包构建说明](https://github.com/xingzihai/MTR-China-Trains/blob/v1.2.1/docs/build.md)在仓库内生成三套车型资产与图鉴目录。需另装 NumPy、Pillow、SciPy、ModernGL、glcontext、skia-python、OpenCV、g++、libdeflate 和字体。原环境采用 Intel 核显、Mesa EGL、VA-API 与 FFmpeg 6.1.1。将 dovi_tool 2.3.5 放在 `$UHD/dv/dovi_tool`。按本机环境调整脚本中的 CPU 编号、设备名和路径。
2. 设置 `export EGL_PLATFORM=surfaceless`。在仓库根目录依次执行 `$UHD` 下 intro、pixel、yard、station、cab、containers 各自的 `bash run.sh`（使用脚本绝对路径），以及 `python3 "$UHD/fly/run.py"` 和 `TABLE_MSAA=4 python3 "$UHD/end/run.py"`。详见各目录说明。重做其他 131 款时参考 [old/README.md](old/README.md) 的原生场景入口。
3. 在 `$UHD/cards` 下运行 `python3 restore.py "$MTR_ROOT/MTR-China-Trains"` 重绘信息图层。新版合成使用上表列出的 1,512 帧和先前提取的 131 个镜头。
4. 回到 `$UHD` 执行以下命令。输出目录为 `$MTR_ROOT/Promo/Prism/UHD/Native-4K`。仅构图比对需要将 [v1.1.1 的 MP4](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-170-Music.mp4) 放入 `$MTR_ROOT/Promo/Prism/SpeedRank/`。驱动和字体版本可能影响渲染结果。

```bash
python3 master.py intro pixel nx70 x70 station cab fly yard end
python3 join.py
python3 windows.py
python3 package.py
python3 join.py verify
python3 qc.py full
python3 motion.py "$MTR_ROOT/Promo/Prism/UHD/Native-4K/MTR-China-Trains-170-Native-4K60-DV-HDR10-ALAC.mp4" > motion.tsv
python3 coverage.py
python3 preview.py
```

程序按 AGPL-3.0-only 发布，作者有权许可的原创画面、影音与文档采用 CC BY-NC-SA 4.0。第三方材料沿用原许可，详见[许可范围](https://github.com/xingzihai/MTR-China-Trains/blob/v1.2.1/LICENSE)。本工程不打包驱动、工具二进制文件、字体或中间渲染缓存。
