# P2《普通MTR》 · v1.4.2

**[下载 4K60 完整版 · 1.06 GiB](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/MTR-China-Trains-170-P2-PutongMTR-4K60-DV-HDR10-ALAC.mp4)**　·　[制作源码 ZIP](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/MTR-China-Trains-P2-PutongMTR-v1.4.2-Source.zip)　·　[170 款车出场表](records/coverage.tsv)　·　[全部分镜](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/MTR-China-Trains-170-P2-PutongMTR-4K60-Storyboard.jpg)　·　[P1 原创音乐版](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-170-Emblems-4K60-DV-HDR10-ALAC.mp4)

00:44，成都地铁 3 号线的车门在鼓点上打开。01:05，车头变成一张蓝图。到 01:44，复兴号从站台旁掠过，声音停了一瞬，上海磁浮接上下一拍。

[![《普通MTR》八张成片抽帧，含驾驶台、客室和沙盘](preview.jpg)](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/MTR-China-Trains-170-P2-PutongMTR-4K60-Preview.jpg)

P2 沿用 P1《轨变 · 万象》的[速度榜和出场顺序](https://github.com/xingzihai/MTR-China-Trains/blob/v1.4.2/film/ranking.md)，为 54 款铁路列车、66 款地铁和 50 款其他城轨列车重新安排镜头时长。两版都由 v1.4.0 Emblems 的 MTR 4 模型离线渲染。游戏中的光照、机位和帧率取决于玩家设置。

## 如何跟上音乐

P1 每 24 帧换一款车。P2 按 110 BPM 把 170 次出场分配到一拍和一拍半，逐一计算相机、背景与车辆在每个新时刻的位置。站台段另加 3 个变速点，车门动作按连续开度重新取样。全片 7,004 帧，22 章，片长 1 分 56.733 秒。

| 想看什么 | 入口 |
| --- | --- |
| 一款车何时出现 | [逐拍剪辑表](source/work/render/uhd-work/逐拍剪辑表.tsv) · [22 章边界](source/work/render/uhd-work/新版章节.ffmetadata) |
| 每帧的相机时钟如何算出 | [198 个锚点](source/work/render/uhd-work/变速锚点.json) · [时钟程序](source/work/render/uhd-work/retime.py) |
| 车门、汽笛和风压怎么卡点 | [197 个拟音事件](audio/foley.tsv) · [制作与混音](audio/README.md) |
| 如何从列车模型重建全片 | [依赖和运行步骤](REBUILD.md) · [恢复工具](restore.py) · [4K 场景及合成](source/work/render/uhd-work/) |
| 怎样核对画面运动和帧数 | [43 个跟拍镜头的运动方向](records/motion.tsv) · [每帧原始摘要](records/native.tsv) · [194 组编码记录](records/gops.tsv) |

## 母版与校验

- 3840 × 2160，60 fps 逐行，HEVC Main 10，BT.2020 / PQ。平均 76.46 Mbps，1 秒峰值 125.01 Mbps。使用 Intel Iris Xe 渲染与硬件编解码。
- Dolby Vision Profile 8.1，Level 9，兼容 HDR10。[174 个测光段](records/hdr.json)生成的动态元数据逐帧回读一致。MaxCLL 727、MaxFALL 157 cd/m²。没有经过杜比认证或专业监视器调色验收。
- ALAC 24 位、48 kHz 立体声。回读的每声道 5,603,200 个采样均与精修版混音相同。可查阅[媒体信息](records/streams.json)、[解码记录](records/decode.json)和[音视频封装核对](records/verified.txt)。
- 《普通MTR》是 P2 的发布名。保留确认版原片的内部标题与片尾《轨变 · 万象》字样，下载文件与渲染母版字节相同。SHA-256 为 `921625681c480f930b6755d4b365752b6061bd8d7dec151838a37c07363c2671`。[下载校验表](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/SHA256SUMS.txt)。

在本目录运行以下命令可以检查时码和工程输入。将路径换成包含 `film/emblems` 的完整仓库根目录。

```bash
python3 -B restore.py --repo /path/to/MTR-China-Trains --check
```

## 音乐与授权范围

P2 对[《普通DISCO》伴奏](https://www.bilibili.com/video/BV1vW411G71B/)重新剪辑、混音，加入项目制作的拟音。代码公开，第三方词曲与录音保留原有权利。源码包不含伴奏、成片或音乐分轨。仅需研究声音设计时，可以[单独重建拟音](audio/README.md)。完整混音需要自行提供有权使用的匹配音源。

[许可范围](https://github.com/xingzihai/MTR-China-Trains/blob/v1.4.2/LICENSE)　·　[免费声明](https://github.com/xingzihai/MTR-China-Trains/blob/v1.4.2/Fine/All/NOTICE.txt)　·　[项目主页](https://github.com/xingzihai/MTR-China-Trains)　·　powered by xingzihai
