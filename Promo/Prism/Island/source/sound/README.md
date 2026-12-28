# 四小节过渡与拟音

声轨按节拍混合，列车位置见[全片剪辑表](../../../../../film/edit/170.tsv)。

在连续速度榜时间线上，以下时间仅指混音乐句的起点。每拍 0.4 秒，150 BPM，时长 6.4 秒。沿用上版本地 Sound 原创器乐和已有列车音效。以电车铃开场，过桥风压、轮轨接缝和高速掠过声依次接力。旋律连续播放四小节，捷运段收窄声场，出隧道后拉开左右声道。未引入外部音乐、录音或新配音。

| 版本 | 新段起点 | 进入竞速 | 总时长 | 每声道采样数 |
| --- | ---: | ---: | ---: | ---: |
| 全版 | 54.8 秒 | 61.2 秒 | 77.6 秒 | 3,724,800 |
| 精剪 | 15.6 秒 | 22.0 秒 | 35.2 秒 | 1,689,600 |

在换车前 160 毫秒引入新段，返回竞速时保留原有下拍，提前完成 95 毫秒交叉淡化。精剪沿用[此前 AAC 编码前的轮轨声修正](../../../Atlas/source/finish_sound.py)，在 13.6 秒恢复被镲声盖住的触点。对照上版编码前母带，交叉淡化及新增段以外的声音逐采样一致。曼波版沿用原合成开场，公开发布建议使用无旁白版，详见[已有配音说明](../../../../../film/audio.md)。

## 回读与复现

使用本地上版母带、节奏声部与效果声部，来源见[上版制作说明](../../../Atlas/source/legato/README.md)。脚本依赖 Python、NumPy、SciPy、SoundFile 和 FFmpeg。下列命令在 MTR 工程根目录执行，四份 48 kHz、24 位、双声道 WAV 默认输出至 /tmp/isle/sound。

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export LEGATO_TMP=/tmp/patlas/legato ISLAND_SOUND=/tmp/isle/sound
s=Promo/Prism/Island/source/sound
python3 "$s/make.py"
python3 "$s/check.py" > "$s/measurements.txt"
```

[检查记录](measurements.txt)列出文件校验值、响度、真峰值、换车瞬态误差和短暂下陷。检查分别对 PCM 及其 320 kb/s AAC 试编码回读执行。在每个切入点前后 30 毫秒取 1.5–14.32 kHz 频段的 1 毫秒能量峰。连续性检查沿用此前标准，每 10 毫秒扫描一次，统计低于两侧 150 毫秒至少 8 dB 的 50 毫秒窗口。检测范围为第一辆车至最后一次站台过车前，不含原有的两次刻意留白。
