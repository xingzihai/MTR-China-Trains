# 轨变 · 万象 ｜ 配乐、拟音与分轨

[中国列车追加包](https://github.com/xingzihai/MTR-China-Trains)　·　[进入 Releases](https://github.com/xingzihai/MTR-China-Trains/releases)　·　[混音脚本](audio_rebuild.py)

这里介绍 **P1《轨变 · 万象》** 的原创音乐。P2《普通MTR》的伴奏剪辑、节拍和拟音另见 [P2 混音工程](disco/audio/README.md)。

P1 沿用 [v1.1.0 的原始声音工程](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Audio.zip)。包内共 35 个 WAV，全部为 48 kHz 立体声。解压后直接试听 `sfx/` 中 12 个可单独拖进时间线的拟音，或用下方脚本重建 170 款与 64 款无旁白混音。视频复剪包里已有两条最终母带，音频包保留上游素材，避免重复下载。

## 在新目录重建两条母带

打开解压后的目录，应能同时看到 `film/`、`Promo/` 和 `stems/`。在该目录执行以下命令。可在运行前选一个新的输出目录，已有同名输出会被覆盖。

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install numpy scipy soundfile
python -B film/audio_rebuild.py --out rendered --parts
```

依赖为 Python、NumPy、SciPy 和 SoundFile。实测版本为 Python 3.12、NumPy 2.5.4、SciPy 1.18.1、SoundFile 0.14.0。重建不使用 FFmpeg、第三方采样库、旧工程临时缓存或联网服务。也可直接执行仓库里的脚本，追加 `--input /path/to/unpacked-audio` 指向解压根目录。

- 默认重建全片和精剪。只需要其一时加 `--edit all` 或 `--edit short`。
- `--parts` 额外导出两条分轨。以全片为例，将 `all-score.wav` 和 `all-fx.wav` 分别放在两条立体声音轨上，都从第 0 帧开始，音量推子都设为 0 dB。保持原声道映射并关闭自动响度、归一化和总线效果。静音其中一条就能听到另一条。单独使用成品 `all-music.wav` 时请关闭两条分轨，避免重复叠加。
- `--sfx` 额外用随包附带的 `Promo/source/effects.py` 将各类拟音单独输出到 `rendered/sfx/`。
- `--strict` 要求 24 位成品 WAV 的 SHA-256 与发布母带一致。不同数值库版本可能带来极低电平的舍入差异，跨平台重混时可省去此选项。校验包内输入文件可在解压根目录运行 `sha256sum -c SHA256SUMS.txt`。

### 输出与对齐

| 版本 | 24 位 PCM 音乐与效果 | 32 位浮点音乐和效果分轨 | 时长 | 每声道样本 |
| --- | --- | --- | ---: | ---: |
| 170 款 | `all-music.wav` | `all-score.wav`、`all-fx.wav` | 77.6 秒 | 3,724,800 |
| 64 款 | `short-music.wav` | `short-score.wav`、`short-fx.wav` | 35.2 秒 | 1,689,600 |

这里的分轨按原混音的双声道联动限幅增益计算。音乐轨沿用合成前的器乐轨和原增益包络，效果轨由最终母带减去处理后的音乐得到，包含触点修正和量化尾差。回读实测两轨之和相对 24 位母带的最大样本差为 2.98×10⁻⁸，按数字满幅为 1 计。要从头调整动态，可从下表的 Legato 浮点轨开始。

两条无旁白 WAV 均已和视频工程留存的编码前母带逐字节核对。成片的 AAC 为有损编码，不能用下表的哈希值验证。

| 母带 | SHA-256 |
| --- | --- |
| `all-music.wav` | `82029e5386eb792727cb4333fddba100fa7f5bb1c0454e8ac04f7decc474b986` |
| `short-music.wav` | `0f144fca4be21c73312c3b69c1f16165e56ea9c16d196cf23100480bd3dadc38` |

## 素材与来历

以下名称均相对于音频包根目录。四首器乐由本项目使用 Sound 生成，保留未剪辑的 16 位 PCM 原件，公开文件名按时长统一。电机、道岔、风压、钟铃等是本项目用振荡器、滤波噪声和合成空间响应制作的拟音。没有使用 Minecraft 原声或外部列车录音。

| 路径 | 内容与用途 |
| --- | --- |
| `Promo/audio/music-180s.wav`、`music-54s.wav` | 初版三分钟介绍片主曲与钢琴、钟琴点缀。后者在开头、卧铺与片尾叠入。 |
| `Promo/source/effects.wav`、`events.tsv`、`effects.py` | 同一初版的 180 秒拟音、事件起止表和合成器。独立执行 effects.py 会在脚本所在目录重写拟音及表格，试验时请先复制脚本。 |
| `Promo/Velocity/source/audio/music-67.2s.wav` | 逐速版 150 BPM 节奏底。此后的完整版从中抽取较长的连续段落。 |
| `Promo/Prism/Review/source/audio/music-28.8s.wav` | 万象改版加入的旋律素材。最终版的开头和回奏均由此编排。 |
| `stems/tour/clean.wav` | 180 秒初版无旁白混音，便于比较介绍片与快剪的听感。 |
| `stems/velocity/`、`stems/shift/` | 每版提供 short-beat.wav 和 all-beat.wav。二者分别为 24 秒和 67.2 秒的无旁白参考混音。 |
| `stems/prism/`、`stems/review/` | 各含 28.8 秒与 71.2 秒的参考混音。Prism 使用 -beat 文件名，Review 使用 -music 文件名。可与 Legato 比较重触发、鼓组密度和连贯性。 |
| `stems/legato/` | 连续乐句版两套原始工程，short 为 28.8 秒，all 为 71.2 秒。-bed 是纯配乐，-fx 是拟音总线，-premix 是两者做过音量自动化的预混，-music 是旧版 24 位无旁白母带。前三项均为浮点 WAV。`voyage/place.wav` 是更早一层的 71.2 秒机械及环境声。 |
| `sfx/` | 将原拟音函数逐个单独运行所得的 12 个新导出样例。依次为电车铃、鸣笛、车门、制动、排气、牵引电机、手柄、轮轨接缝、掠过、客室、街道与风声。示例峰值统一为 −6 dBFS，进混音时需按距离重新定音量。 |

## 剪辑方法

1. 60 fps 与 48 kHz 正好是每帧 800 个样本。150 BPM 对应一拍 24 帧，即 19,200 个样本。第一辆车从第 96 帧、1.6 秒开始。按从零起算的车次索引 i，第 i 次触点落在样本 `76800 + 19200 × i`。
2. 新增四小节时，在全片 54.8 秒、精剪 15.6 秒处插入同一段 6.4 秒过渡。取连续器乐的上行乐句，电车铃、桥面、轮轨和风压四层各带出一小节。入口提前 160 毫秒交叉淡化，末端用 95 毫秒还原竞速前的引子。精剪在 13.6 秒额外补回被镲声盖住的轮轨瞬态。
3. 导出后对换车点前后各 30 毫秒的 1,500–14,320 Hz 频段，以 1 毫秒为单位找能量峰。实测两版最大偏差均为 5 毫秒。该指标只能校验声音瞬态与切点，最终仍应在耳机和小扬声器上回听。如果只是某一拍被盖住，先调那一拍的轮轨声，避免给整轨反复压低音量。
4. 独立脚本从已导出的 Legato 分轨开始工作。旧版连续混音脚本曾使用 LEGATO_TMP 保存这些文件，原来位于临时目录的必要输入现已放在 `stems/legato/`。前几代混音、配音版和质检脚本另有工作目录、旁白、缓存等依赖。它们用于研究制作方法，直接重建最终无旁白混音只需本包。

## 授权与署名

**powered by xingzihai** · [MTR China Trains](https://github.com/xingzihai/MTR-China-Trains)

在项目作者有权许可的范围内，原创新增音频、编排、拟音、混音和文档按 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 提供。程序代码采用 [AGPL-3.0-only](https://www.gnu.org/licenses/agpl-3.0.html)。音频包的 `LICENSES/` 目录附有条款全文。软件和素材分项授权，第三方权利保留。

本包没有收录未确认可公开分发的语音、音色样本、模型或私有续作数据。希望加入旁白时，可将有权使用的录音放在独立声轨，按对白调整背景轨，保留原有节拍位置。
