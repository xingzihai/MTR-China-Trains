# 轨变 · 万象 ｜ 速度榜复剪工程

[项目主页](https://github.com/xingzihai/MTR-China-Trains)　·　[下载素材](https://github.com/xingzihai/MTR-China-Trains/releases)　·　[全片逐拍表](170.tsv)　·　[精剪逐拍表](64.tsv)

在 Releases 下载 **`MTR-China-Trains-Edit.zip`**，解压到可写文件夹。包里已有两个版本的无声画面、无旁白音乐与音效、剪辑表、章节、时间线和下方脚本。复剪不需要模组、显卡渲染环境、网络、字体文件或旧工程缓存。

## 一张速度榜，两套剪辑

全片与精剪都从 25 km/h 逐步加速到 430 km/h。不同城市、线路和车型按同一张速度表穿插出场。逐拍表中 `beat` 表示该版的出场次序，`rank` 表示 170 款全榜名次。每款车的名次等于 1 加上全榜速度严格高于它的车型数。同速并列，下一档按前面已有的车型总数排位。精剪保留同一名次。

例如，最高一档 430 km/h 排第 1，八款 350 km/h 的车型并列第 2，下一档 310 km/h 从第 10 开始。表中 `speed_type` 保留最高运营速度、车辆上限、设计时速、历史运营等资料口径。排名仅按影片标示数值计算，不代表当前线路区间的实际车速。

## 先看一遍，再动手

用 Python 3.10 及以上版本运行脚本。合成、切片和校验媒体还要能从终端运行 `ffmpeg` 与 `ffprobe`。要导出自选片段，请使用包含 libx264 的 FFmpeg。Python 只用标准库。进入解压后与 `cut.py` 同级的目录，先试 35.2 秒的精剪版。

```bash
python3 cut.py check
python3 cut.py build 64
python3 cut.py build 170
```

输出是 `MTR-China-Trains-64-Music.mp4` 和 `MTR-China-Trains-170-Music.mp4`。默认写入当前工作目录，成功后替换已有同名输出。也可以加 `-o preview.mp4` 指定输出文件。直接从仓库使用脚本时，指定已解压素材的位置。

```bash
python3 film/edit/cut.py --media ./media build 170 -o preview.mp4
```

合成时按表顺序把 H.264 镜头直接拼接，每个画面只经过一次封装。声音从 24 位 WAV 重新编码为 320 kb/s 立体声 AAC。成片为 1920 × 1080、60 帧/秒、BT.709。换用其他版本的 FFmpeg，容器或 AAC 字节可能不同。

## 把一拍变成自己的镜头

在逐拍表中按车名或站名搜索，取 `key` 列。每个编号占 24 帧，可以任意排序、重复，同次命令可选 1 到 32 拍。输出为静音 H.264，按帧解码并重新编码。例中第一条提取 0.4 秒的复兴号，第二条用五拍完成从电车到高速磁浮的 2 秒加速，第三条输出 1.2 秒的无角标底片。

```bash
python3 cut.py remix 170 cr400af -o train.mp4
python3 cut.py remix 170 hkt cq3 cr300bf cr400af smt -o rush.mp4
python3 cut.py remix 64 khlrt tp381 tw700t --clean -o plate.mp4
```

- `video/` 下有两版共用的片头和片尾，以及按章节连续排列的 `band` 镜头。车名、速度、榜单名次、署名和部分转场已合成在画面上，自选片段继续显示全榜名次。
- `plates/` 下的港区、城市、沿海三段另有未加片名、速度和编号的车景底片，共 16 款。表中 `clean=1` 才可用 `--clean`。站牌和车体涂装属于场景本身。其余镜头没有随此包提供独立无字层。
- `sound/170.wav` 和 `sound/64.wav` 与各自的第 0 帧对齐，已混入音乐和轮轨等效果。如果需要独立调整音乐或拟音，可另取 Releases 中的 `MTR-China-Trains-Audio.zip`。
- `MEDIA.sha256` 列出所有视频与音频的校验值。脚本 `check` 还会检查帧数、尺寸、色彩、无声底片的流数量与 WAV 长度。修改媒体前先校验一次，修改后与原始校验值不同属于正常情况。

## 在剪辑软件里改节奏

包内两个 `MTR-China-Trains-*.xml` 是 xmeml v5 时间线模板，按相对文件名引用素材。推荐先在解压目录执行以下命令，生成使用本机文件路径的版本。复制到其他电脑后重新运行即可。

```bash
python3 cut.py xml 170 -o timeline-170.xml
python3 cut.py xml 64 -o timeline-64.xml
python3 cut.py xml 170 --plates -o timeline-plates.xml
```

1. 用编辑器的 Final Cut Pro 7 XML 导入功能打开时间线。若提示重新链接，分别选择 `video/` 与 `sound/`。请勿将带个人目录的本机 XML 提交到公共仓库。
2. 工程设为 60 fps、逐行、非丢帧时码。V1 已拆成片头、逐车切点、磁浮延长镜头和片尾。逐车片段名称含编号、车名、时速和全榜名次。全片共有 173 个画面区间，精剪有 67 个。A1 和 A2 分别取同一 WAV 的左、右声道。若软件自动合成立体声，请保持左右映射且只播放一份母带。
3. 想试两车互换，可锁住音轨，把 V1 两段各 24 帧的片段交换。使用 `--plates` 可自动把有底片的 16 个镜头换为无角标版本，其余镜头保持原样。若要手动替换，先找到 `clean=1` 的行。按 `plate` 列打开 `plates/镜头名.mp4`，从 `plate_in` 帧取 24 帧。原始底片按拍摄顺序存放，`reel` 和 `reel_in` 则指向按速度重排后的合成段。
4. 想让一辆车停留两拍，可在其第 12 帧做 24 帧定格，再挪去另一拍保持时长。避免把整条立体声母带切成碎片。导出前在剪辑软件中检查片尾是否正好落在总帧数上。

模板已用脚本回读帧范围和声道，未在各商业剪辑软件中逐个测试。只使用播放器时，直接运行 `build` 即可。

## 为什么每车恰好 24 帧

150 BPM 时一拍为 0.4 秒，在 60 fps 下等于 24 帧，在 48 kHz 下每声道等于 19,200 个采样。片头占 96 帧，所以第 i 拍从 `96 + 24 × (i − 1)` 帧开始。拍号从 1 数，帧号从 0 数，区间包含起点、排除终点。譬如全片的第 169 拍 CR400AF 从总时间线第 4128 帧开始，取 `video/170-band19.mp4` 的第 168 到 191 帧。最后一车展示后延续 96 帧，桌上沙盘再占 384 帧。

| 版本 | 总帧数 | 时长 | 章节 | 每声道采样 |
| --- | ---: | ---: | ---: | ---: |
| 170 款 | 4,656 | 77.6 秒 | 22 | 3,724,800 |
| 64 款 | 2,112 | 35.2 秒 | 15 | 1,689,600 |

修改章节名称可编辑 [170.ffmetadata](170.ffmetadata) 或 [64.ffmetadata](64.ffmetadata)。`START`、`END` 的单位均为帧。`build` 需要各段底片完整顺序播放才能直接复制视频流。自定义逐车顺序请用 `remix` 或时间线。

## 复核与署名

```bash
python3 test_edit.py
python3 test_edit.py --media .
```

第一条核对两套剪辑表、速度递增、同速并列、全榜名次、章节边界和原始底片位置。第二条再校验媒体，回读两种剪辑的常规 XML 与底片替换版 XML。上面的单拍、五拍重排与三拍无角标样例应分别得到 24、120 和 72 帧。

**[powered by xingzihai](https://github.com/xingzihai/MTR-China-Trains)**。原创软件使用 AGPL-3.0-only。原创美术、画面和文档按项目 CC BY-NC-SA 4.0 条款分享，请保留署名、链接和修改说明。音频使用项目内 Sound 原创器乐与已有拟音的无旁白混音。第三方素材、商标及服务相关权利按各自条款处理。详见项目 [LICENSE](https://github.com/xingzihai/MTR-China-Trains/blob/main/LICENSE)。
