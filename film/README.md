# 轨变 · 万象 / 170 款原配乐完整版 · v1.4.1

[项目首页](../README.md)　·　[统一速度榜](ranking.md)　·　[制作手册](handbook.md)　·　[本版下载](https://github.com/xingzihai/MTR-China-Trains/releases/tag/v1.4.1)

[![轨变 · 万象，水墨、蓝图与漫画三幅画面的 4K 封面](cover.jpg)](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-170-Emblems-4K60-DV-HDR10-ALAC.mp4)

**[下载原生 4K60 完整版 · 819 MiB](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-170-Emblems-4K60-DV-HDR10-ALAC.mp4)**　·　[影片制作源码 ZIP](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-Emblems-OriginalScore-4K60-v1.4.1-Source.zip)　·　[170 款镜头清单](emblems/records/coverage.tsv)　·　[完整分镜图](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-170-Emblems-4K60-Storyboard.jpg)　·　[渲染步骤和校验记录](emblems/README.md)

54 款铁路列车、66 款地铁与 50 款其他城市轨道列车，全部使用 v1.4.0 Emblems 模型重新渲染。77.6 秒，[22 章](edit/170.ffmetadata)，原剪辑、速度榜、器乐和拟音保持不变。片中不含旁白。

4,656 帧，3840 × 2160，60 fps，HEVC Main 10，平均 86.60 Mbps。杜比视界 Profile 8.1，兼容 HDR10。音轨为 24 位 48 kHz 双声道 ALAC。建议下载后播放。已核对逐帧动态元数据和无损音轨，未做杜比认证或专业监视器调色验收。

[![成片抽帧，依次为磁浮、像素、出库、车门、驾驶台、货运、磁浮过城和片尾沙盘](emblems-preview.jpg)](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-170-Emblems-4K60-Preview.jpg)

左上角是速度榜名次，左下角是出场序号。右下角区分最高运营速度、历史记录、车辆设计值或线路上限。详见[逐拍表](edit/170.tsv)和[线路资料](../Promo/Prism/Island/source/sources.md)。

**沿用的封面和历史工程**　[v1.2.1 原生 4K 和早期工程](uhd/README.md)　·　[4K JPG](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Cover-4K.jpg)　·　[4K 无损 PNG](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Cover-4K.png)　·　[旧版 1080p 成片](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-170-Music.mp4)　·　[旧版复剪包](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Edit.zip)

将 v1.1.1 的 1080p MP4 和[离线放映室](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Player.html)放进同一文件夹并保留原文件名，打开 HTML，按车型、站名或名次定位镜头。要从模型直接跳到影片，可把 MP4 放进[三维图鉴](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Gallery.zip)解压后的 `film/` 目录，再打开 `Fine/列车总览.html`。

## 三处值得逐帧看的地方

| 时间 | 画面 | 制作方法 |
| --- | --- | --- |
| 42.8–46.0 秒 | 八款列车接力完成四次蓝图扫描 | [按 24 帧设计一拍](handbook.md#先做一个四拍样片) |
| 46.0–56.4 秒 | 货运、市域与干线接力，120 与 130 km/h 两档列车穿插出场 | [按速度和景深控制背景位移](edit/motion/README.md)，[查看实测值](edit/motion/background.tsv) |
| 60.8–62.4 秒 | 四辆车沿同一条摄影机轨迹交接，随后切入 CR300AF | [96 帧机位与衔接点](edit/camera/README.md) |

## 选择一条制作路线

| 想做什么 | 从这里开始 | 所需文件 |
| --- | --- | --- |
| 研究或重渲 v1.4.1 | [恢复制作环境](emblems/README.md)和[制作脚本](emblems/source/) | [本版工程包](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-Emblems-OriginalScore-4K60-v1.4.1-Source.zip)、固定版本的仓库源码、v1.4.0 的 MTR 4 资源包和 v1.2.1 的无损原声母版，详见工程说明 |
| 重排 1080p 镜头、修改节奏、导入剪辑软件 | [剪辑与 XML 时间线](edit/README.md) | [下载复剪工程](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Edit.zip)，内含视频、无字底片、母带和脚本 |
| 从模型重建 4K 封面 | [三联画渲染说明](cover/README.md) | [下载源码](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Source.zip)，生成车辆后运行 `bash film/cover/rebuild.sh` |
| 换车、换景、改速度 | [从 OBJ 渲染单镜头](render/README.md) | 本版仓库源码和构建出的车辆 |
| 改配乐、拟音或混音 | [声音与分轨](audio.md) | [声音工程](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Audio.zip)，含 35 个 WAV 和重建脚本 |
| 研究车灯、蓝图、镜桥和片尾沙盘 | [场景合成笔记](../Promo/Prism/Focus/source/BRIEF.md) | [镜头工程素材](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Reels.zip)，含 27 份原镜头和 24 帧车灯缓冲区 |
| 学习图集、分镜与清晰度对比 | [制作迭代记录](../Promo/README.md) | [视觉素材](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Visuals.zip)，含原画、早期封面、逐车选帧及早期 10 段无声素材 |

声音、原镜头和早期视觉素材沿用 v1.1.0。复剪、封面和放映室请使用 v1.1.1 对应的文件。

## 从 v1.1.1 的 1080p 复剪包开始

解压后进入包含 `cut.py` 的文件夹。安装 Python 3.10 或更新版本、FFmpeg 和 ffprobe，执行下列命令校验素材、合成完整版，再剪出一段 2 秒的静音样片。

```bash
python3 cut.py check
python3 cut.py build 170
python3 cut.py remix 170 hkt cq3 cr300bf cr400af smt -o rush.mp4
```

完整版的 41 个重拍镜头和 4 拍双线竞速均提供无字底片，可在逐拍表中筛选 `clean=1`。其他镜头已合成车名、速度和名次。可参考[角标合成](edit/badges.py)、[三维场景](../Promo/Prism/Island/README.md)与[放映室生成工具](tools/player.py)继续制作。

本次只发布 170 款完整版成片。工程另保留一个 64 款剪辑示例，运行 `python3 cut.py build 64` 可自行导出。旧版示例的第 51 至 55 拍与本版顺序不同，使用放映室时请配套使用当前工程。

## 素材范围和使用说明

- 用于制作的程序、着色器、剪辑表、字幕、原始分镜、方案和实验记录在仓库中。大体积素材按用途放到 Releases，当前影片与源码见 [v1.4.1 校验表](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/SHA256SUMS.txt)，早期 4K 版见 [v1.2.1 校验表](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.1/SHA256SUMS.txt)，1080p 与封面可用 [v1.1.1 校验表](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/SHA256SUMS.txt) 校验，沿用的上游素材请用 [v1.1.0 校验表](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/SHA256SUMS.txt)。
- [Promo](../Promo/README.md) 保留历代设计和渲染过程。旧版部分脚本需要当时的字体、Linux 路径、GPU 驱动和上游中间文件。发布包未逐版存放每一次导出、临时渲染缓存、字体、第三方软件或模型权重。当前复剪、单镜头渲染和无旁白混音分别有独立入口。
- 车体、客室与驾驶室使用追加包模型离线渲染，场景按镜头构图搭建。早期 Atlas 版本使用 14 张为本项目生成的 ImageGen 图集，Focus 及后续镜头以三维方块几何重做主要沿线布景。反射使用[标注为 CC0 的环境全景](../Fine/assets/textures/ENV.md)。
- 器乐使用本项目的 Sound 原创素材，音效来自项目拟音。公开成片无旁白。没有收录未确认可公开分发的语音、音色模型、参考音频和服务私有续作数据。旧版[台词与时间点](../Promo/source/voice.tsv)和[混音脚本](../Promo/source/mix.py)供接入有权使用的配音。
- [许可范围](../LICENSE)按材料区分。程序采用 AGPL-3.0-only，作者有权授权的原创画面、影音及文档采用 CC BY-NC-SA 4.0。保留第三方标注和原许可。分享改编作品时请保留作者、来源、许可及修改说明。

[powered by xingzihai](https://github.com/xingzihai/MTR-China-Trains)
