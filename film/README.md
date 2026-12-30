# 170 款列车的两版 4K 宣传片

[项目与免费追加包](../README.md)　·　[速度榜与两版出场时间](ranking.md)　·　[制作手册](handbook.md)　·　[最新发行版](https://github.com/xingzihai/MTR-China-Trains/releases/tag/v1.4.2)

[![水墨、蓝图与漫画三种画风的封面](cover.jpg)](ranking.md)

54 款铁路列车、66 款地铁与 50 款其他城市轨道列车，用同一批 Emblems 模型讲两次不同节奏的故事。两版均有 22 章，保留列车拟音，无旁白。

| 分 P | 4K 原片 | 查找镜头 | 动手制作 |
| --- | --- | --- | --- |
| P1《轨变 · 万象》原创音乐版 | [1:17.60 · 819 MiB](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-170-Emblems-4K60-DV-HDR10-ALAC.mp4) | [出场表](emblems/records/coverage.tsv) · [分镜图](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-170-Emblems-4K60-Storyboard.jpg) | [工程说明](emblems/README.md) · [源码 ZIP](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-Emblems-OriginalScore-4K60-v1.4.1-Source.zip) |
| P2《普通MTR》 | [1:56.73 · 1.06 GiB](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/MTR-China-Trains-170-P2-PutongMTR-4K60-DV-HDR10-ALAC.mp4) | [出场表](disco/records/coverage.tsv) · [分镜图](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/MTR-China-Trains-170-P2-PutongMTR-4K60-Storyboard.jpg) | [工程说明](disco/README.md) · [源码 ZIP](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/MTR-China-Trains-P2-PutongMTR-v1.4.2-Source.zip) |

P1 的原创音乐为 150 BPM。P2 选用[《普通DISCO》伴奏](https://www.bilibili.com/video/BV1vW411G71B/)重新剪辑，按 110 BPM 排列长短镜头，在 00:44、01:05 和 01:44 分别用车门、扫描声和列车风压强调动作。P1 有 4,656 帧，P2 从模型重新渲染 7,004 帧。

两版均为 3840 × 2160、60 fps、HEVC Main 10、Dolby Vision 8.1 兼容 HDR10，音轨为 24 位 48 kHz 双声道 ALAC。建议下载后使用支持相应格式的播放器。已核对动态元数据和无损音轨，未做杜比认证或专业监视器调色验收。

[![P2 成片抽帧，车灯、像素、出库、车门、驾驶室、货运、磁浮与沙盘](disco/preview.jpg)](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/MTR-China-Trains-170-P2-PutongMTR-4K60-Preview.jpg)

左上角是速度榜名次，左下角是出场序号。右下角区分最高运营速度、历史记录、车辆设计值或线路上限。详见 [P1 逐拍表](edit/170.tsv)、[P2 逐拍表](disco/source/work/render/uhd-work/逐拍剪辑表.tsv)和[线路资料](../Promo/Prism/Island/source/sources.md)。

**沿用的封面和历史工程**　[v1.2.1 原生 4K 和早期工程](uhd/README.md)　·　[4K JPG](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Cover-4K.jpg)　·　[4K 无损 PNG](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Cover-4K.png)　·　[旧版 1080p 成片](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-170-Music.mp4)　·　[旧版复剪包](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Edit.zip)

将 v1.1.1 的 1080p MP4 和[离线放映室](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Player.html)放进同一文件夹并保留原文件名，打开 HTML，按车型、站名或名次定位镜头。要从模型直接跳到影片，可把 MP4 放进[三维图鉴](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Gallery.zip)解压后的 `film/` 目录，再打开 `Fine/列车总览.html`。

## P1 的三个镜头与 P2 的对应位置

| P1 时间 | P2 时间 | 画面 | 制作方法 |
| --- | --- | --- | --- |
| 42.8–46.0 秒 | 65.45–69.82 秒 | 八款列车接力完成四次蓝图扫描 | [按 24 帧设计一拍](handbook.md#先做一个四拍样片) |
| 46.0–56.4 秒 | 69.82–85.08 秒 | 货运、市域与干线接力，120 与 130 km/h 两档列车穿插出场 | [按速度和景深控制背景位移](edit/motion/README.md)，[查看实测值](edit/motion/background.tsv) |
| 60.8–62.4 秒 | 91.63–93.82 秒 | 四辆车沿同一条摄影机轨迹交接，随后切入 CR300AF | [96 帧机位与衔接点](edit/camera/README.md) |

## 选择一条制作路线

| 想做什么 | 从这里开始 | 所需文件 |
| --- | --- | --- |
| 研究或重渲 P2《普通MTR》 | [重建画面](disco/REBUILD.md)与[重建混音](disco/audio/README.md) | [P2 源码 ZIP](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/MTR-China-Trains-P2-PutongMTR-v1.4.2-Source.zip)、v1.4.2 仓库、Emblems MTR 4 包和自备的匹配音源 |
| 研究或重渲 P1《轨变 · 万象》 | [恢复制作环境](emblems/README.md)和[制作脚本](emblems/source/) | [本版工程包](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-Emblems-OriginalScore-4K60-v1.4.1-Source.zip)、固定版本的仓库源码、v1.4.0 的 MTR 4 资源包和 v1.2.1 的无损原声母版，详见工程说明 |
| 重排 1080p 镜头、修改节奏、导入剪辑软件 | [剪辑与 XML 时间线](edit/README.md) | [下载复剪工程](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Edit.zip)，内含视频、无字底片、母带和脚本 |
| 从模型重建 4K 封面 | [三联画渲染说明](cover/README.md) | [下载源码](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Source.zip)，生成车辆后运行 `bash film/cover/rebuild.sh` |
| 换车、换景、改速度 | [从 OBJ 渲染单镜头](render/README.md) | 本版仓库源码和构建出的车辆 |
| 修改 P1 的配乐、拟音或混音 | [声音与分轨](audio.md) | [声音工程](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Audio.zip)，含 35 个 WAV 和重建脚本 |
| 研究车灯、蓝图、镜桥和片尾沙盘 | [场景合成笔记](../Promo/Prism/Focus/source/BRIEF.md) | [镜头工程素材](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Reels.zip)，含 27 份原镜头和 24 帧车灯缓冲区 |
| 学习图集、分镜与清晰度对比 | [制作迭代记录](../Promo/README.md) | [视觉素材](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Visuals.zip)，含原画、早期封面、逐车选帧及早期 10 段无声素材 |

P1 的早期声音、原镜头和视觉素材沿用 v1.1.0。复剪、封面和放映室请使用 v1.1.1 对应的文件。

## 从 v1.1.1 的 1080p 复剪包开始

解压后进入包含 `cut.py` 的文件夹。安装 Python 3.10 或更新版本、FFmpeg 和 ffprobe，执行下列命令校验素材、合成完整版，再剪出一段 2 秒的静音样片。

```bash
python3 cut.py check
python3 cut.py build 170
python3 cut.py remix 170 hkt cq3 cr300bf cr400af smt -o rush.mp4
```

完整版的 41 个重拍镜头和 4 拍双线竞速均提供无字底片，可在逐拍表中筛选 `clean=1`。其他镜头已合成车名、速度和名次。可参考[角标合成](edit/badges.py)、[三维场景](../Promo/Prism/Island/README.md)与[放映室生成工具](tools/player.py)继续制作。

P1 与 P2 均发布 170 款完整版。旧版工程另保留一个 64 款剪辑示例，运行 `python3 cut.py build 64` 可自行导出。旧版示例的第 51 至 55 拍与本版顺序不同，使用放映室时请配套使用当前工程。

## 素材范围和使用说明

- 用于制作的程序、着色器、剪辑表、字幕、原始分镜、方案和实验记录在仓库中。大体积素材按用途放到 Releases，P2 见 [v1.4.2 校验表](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/SHA256SUMS.txt)，P1 见 [v1.4.1 校验表](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/SHA256SUMS.txt)，早期 4K 版见 [v1.2.1 校验表](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.1/SHA256SUMS.txt)，1080p 与封面可用 [v1.1.1 校验表](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/SHA256SUMS.txt) 校验，沿用的上游素材请用 [v1.1.0 校验表](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/SHA256SUMS.txt)。
- [Promo](../Promo/README.md) 保留历代设计和渲染过程。旧版部分脚本需要当时的字体、Linux 路径、GPU 驱动和上游中间文件。发布包未逐版存放每一次导出、临时渲染缓存、字体、第三方软件或模型权重。当前复剪、单镜头渲染和无旁白混音分别有独立入口。
- 车体、客室与驾驶室使用追加包模型离线渲染，场景按镜头构图搭建。早期 Atlas 版本使用 14 张为本项目生成的 ImageGen 图集，Focus 及后续镜头以三维方块几何重做主要沿线布景。反射使用[标注为 CC0 的环境全景](../Fine/assets/textures/ENV.md)。
- P1 使用本项目的 Sound 原创素材，详见[声音工程](audio.md)。P2 使用[《普通DISCO》伴奏](https://www.bilibili.com/video/BV1vW411G71B/)与列车拟音。对应的词曲和录音不在本项目许可范围内。P2 制作源码不附第三方伴奏或音乐分轨。旧版[台词与时间点](../Promo/source/voice.tsv)和[混音脚本](../Promo/source/mix.py)供接入有权使用的配音。
- [许可范围](../LICENSE)按材料区分。程序采用 AGPL-3.0-only，作者有权授权的原创画面、影音及文档采用 CC BY-NC-SA 4.0。保留第三方标注和原许可。分享改编作品时请保留作者、来源、许可及修改说明。

[powered by xingzihai](https://github.com/xingzihai/MTR-China-Trains)
