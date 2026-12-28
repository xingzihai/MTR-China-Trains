# 轨变 · 万象 / 速度榜

[项目首页](../README.md)　·　[170 款速度总榜](ranking.md)　·　[制作手册](handbook.md)　·　[本版下载](https://github.com/xingzihai/MTR-China-Trains/releases/tag/v1.1.0)

[![轨变 · 万象](cover.jpg)](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-170-Music.mp4)

| 影片 | 时长 | 帧数 | 章节 | 时间线 |
| --- | ---: | ---: | ---: | --- |
| [170 款全片](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-170-Music.mp4) | 77.6 秒 | 4,656 | 22 | [逐拍表](edit/170.tsv) |
| [64 款精剪](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-64-Music.mp4) | 35.2 秒 | 2,112 | 15 | [逐拍表](edit/64.tsv) |

影片从 25 km/h 加速到 430 km/h。左上角是 170 款速度榜的名次，左下角是本片出场序号。同速并列，精剪不重新排位。右下角注明速度口径，包含最高运营速度、历史记录、车辆设计值或线路上限。取景地、数据和出处可在[线路资料](../Promo/Prism/Island/source/sources.md)里逐项查阅。

把两支 MP4 和[独立放映室网页](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Player.html)放进同一目录，用浏览器打开网页。搜索车型、车站或名次，可以定位到相应画面。想从模型跳到影片，可把 MP4 放进[三维图鉴包](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Gallery.zip)解压后的 `film/` 目录，打开 `Fine/列车总览.html`。

## 选择一条制作路线

| 想做什么 | 从这里开始 | 所需文件 |
| --- | --- | --- |
| 把几款车剪成一段蓝图转场 | [四拍练习与制作手册](handbook.md) | [复剪包](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Edit.zip) |
| 导入剪辑软件、调序、输出完整影片 | [剪辑表和 XML 导出](edit/README.md) | 同一复剪包，自带两条母带与 35 个无声视频文件，另有 3 段无角标底片 |
| 给同一台摄影机换车、换景、改速度 | [从 OBJ 渲染单镜头](render/README.md) | [本版源码](https://github.com/xingzihai/MTR-China-Trains/archive/refs/tags/v1.1.0.zip)和构建出的车辆，无需成片 |
| 改配乐、拟音或混音 | [声音与分轨](audio.md) | [声音工程](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Audio.zip)，含 35 个 WAV 和重建脚本 |
| 研究车灯、蓝图、镜桥和片尾沙盘 | [场景合成笔记](../Promo/Prism/Focus/source/BRIEF.md) | [镜头工程素材](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Reels.zip)，含 27 份原镜头和 24 帧车灯缓冲区 |
| 学习图集、分镜与清晰度对比 | [制作迭代记录](../Promo/README.md) | [视觉素材](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Visuals.zip)，含原画、封面、逐车选帧及早期 10 段无声素材 |

## 从复剪包开始

解压复剪包，打开包含 `cut.py` 的目录。安装 Python 3.10 以上、FFmpeg 和 ffprobe 后，先校验文件，再输出一段两秒钟的加速混剪和一支完整精剪。

```bash
python3 cut.py check
python3 cut.py remix 170 hkt cq3 cr300bf cr400af smt -o rush.mp4
python3 cut.py build 64
```

大多数原镜头已经包含车名、速度、名次和特效。逐拍表中 `clean=1` 的镜头保留可分离的无字底片。要重新设计其余镜头的车身和背景，可参考[三维场景与着色器](../Promo/Prism/Island/README.md)。[合成角标代码](edit/badges.py)负责 BT.709 亮度与色度的分层混合。[播放器生成工具](tools/player.py)从两份表及章节数据更新网页，运行 `python3 film/tools/player.py --check` 可检查总榜名次和跳转。

## 素材范围和使用说明

- 用于制作的程序、着色器、剪辑表、字幕、原始分镜、方案和实验记录在仓库中。大体积素材按用途放到 Releases，下载后可用 [SHA256SUMS.txt](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/SHA256SUMS.txt) 校验。
- [Promo](../Promo/README.md) 保留历代设计和渲染过程。旧版部分脚本需要当时的字体、Linux 路径、GPU 驱动和上游中间文件。发布包未逐版存放每一次导出、临时渲染缓存、字体、第三方软件或模型权重。当前复剪、单镜头渲染和无旁白混音分别有独立入口。
- 车体、客室与驾驶室使用追加包模型离线渲染，场景按镜头构图搭建。早期 Atlas 版本使用 14 张为本项目生成的 ImageGen 图集，Focus 及后续镜头以三维方块几何重做主要沿线布景。反射使用[标注为 CC0 的环境全景](../Fine/assets/textures/ENV.md)。
- 器乐使用本项目的 Sound 原创素材，音效来自项目拟音。公开成片无旁白。没有收录未确认可公开分发的语音、音色模型、参考音频和服务私有续作数据。旧版[台词与时间点](../Promo/source/voice.tsv)和[混音脚本](../Promo/source/mix.py)供接入有权使用的配音。
- [许可范围](../LICENSE)按材料区分。程序采用 AGPL-3.0-only，作者有权授权的原创画面、影音及文档采用 CC BY-NC-SA 4.0。保留第三方标注和原许可。分享改编作品时请保留作者、来源、许可及修改说明。

[powered by xingzihai](https://github.com/xingzihai/MTR-China-Trains)
