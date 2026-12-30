# 《普通MTR》声音制作

P2 用 60 fps 的画面时钟和 48 kHz 的声音时钟对齐镜头。全片共 7,004 帧，每帧对应每声道 800 个采样。车门、轮轨、风压、牵引电机、鸣笛和扫描声由程序生成，可以单独试听。

[拟音落点表](foley.tsv)记录 197 个事件。帧号从 0 开始。

| 时刻 | 帧号 | 声画设计 |
| --- | ---: | --- |
| 00:44.117 | 2647 | 双扇门解锁，弱化主奏，让开门声接过四拍 |
| 00:45.450 | 2727 | 车门滑到位，保留气阀声和室内余响 |
| 01:05.450 | 3927 | 进入蓝图画面，扫描声短暂靠前 |
| 01:26.450 | 5187 | 机车鸣笛，给山谷回声留出中高频空间 |
| 01:44.733 | 6284 | 站台掠过后恢复鼓点与风压，磁浮入画 |

## 本地运行

在本目录执行。参考环境为 Linux x86-64、Python 3.12.3、FFmpeg 6.1.1 与 libsndfile 1.2.2。请确保 FFmpeg 包含 ebur128 和 loudnorm 滤镜。每次运行请使用空目录或新目录，完整流程约需 350 MiB 临时磁盘空间。

```bash
python3 -m pip install -r requirements.txt
python3 -B rebuild.py --foley-only --out "$HOME/mtr-p2-effects"
```

纯拟音模式读取配套[剪辑时码](../source/work/render/uhd-work/)，不依赖音乐。输出 `foley/sfx.wav`、四条浮点分轨、车型时间码、章节时间码和逐事件清单。移动源码时可用 `--timeline` 指定含「逐拍剪辑表.tsv」「节拍帧.json」「变速锚点.json」的目录。

完整混音使用制作时提供的[《普通DISCO》伴奏](https://www.bilibili.com/video/BV1vW411G71B/)。请自行准备有权使用的同版 M4A 文件。脚本只处理本地输入，源码包不含伴奏、混音或音乐分轨。项目的代码和原创素材许可不涵盖这首歌曲及其录音。

```bash
python3 -B rebuild.py --input "/path/to/instrumental.m4a" --out "$HOME/mtr-p2-mix"
python3 -B rebuild.py --verify "$HOME/mtr-p2-mix/mix.wav"
```

脚本先检查源文件，再生成拟音、剪辑伴奏并合成。使用 [restore.py](../restore.py) 恢复渲染工程时，将输出的 `mix.wav` 传给 `--mix`。该文件已包含列车声和转场声，再叠加一次会重复。输出目录另有 `music.wav` 和 `fx.wav` 两条处理后的分轨，以及 `meters.json`、`analysis.json` 两份检测报告。

## 对照和检查

- 源 M4A 的 SHA-256 为 `05fdfe705964b19a1f84a9906c279920142acf95e387694c0be522432e5b8565`。
- 交付 WAV 为 48 kHz、24 位、双声道，每声道 5,603,200 个采样。按小端、声道交错排列的 24 位 PCM 数据计算，SHA-256 为 `a9e350b45f2f036f83d99e7b252044022ce63a0f666c67de1be3b1704de1dcb8`。此校验排除了 WAV 文件头。
- 参考混音综合响度为 −13.6 LUFS，真峰值为 −1.5 dBTP。若校验不一致，先核对解码器、数值库版本和输入。不同处理器和浮点计算环境可能产生细微差异。

[机器与环境声](field.py)　·　[拟音时间线](cues.py)　·　[剪辑和混音](polish.py)　·　[分段检测](qc.py)
