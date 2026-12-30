# 轨变 · 万象 4K 车辆信息图层

在空目录放好 `cards.py` 和 `words.py`，使用 Python 3.12、Pillow、NumPy、skia-python 144.1 和原工程要求的 Noto Sans CJK、Nimbus Sans Narrow、DejaVu 字体。

```bash
python3 cards.py /path/to/MTR-China-Trains mini
python3 words.py /path/to/MTR-China-Trains
```

两条命令均从已发布的剪辑表读取信息。第一条生成 125 张只含序号和速度榜的图层，第二条重现原片名称、速度口径和站点，生成 169 张包含车名、速度及序号等全部信息的图层，另写出 `words/labels.tsv`。图层文件均为 3840×2160 直通透明度 RGBA PNG，设计坐标沿用原 1920×1080 画布，Skia 绘图时将画布缩放至 2 倍。Pillow 的角标矢量图先以 6 倍栅格化，再用 Lanczos 缩至目标大小。

按 0 起算的帧号 f，在 96 ≤ f < 4224 范围内，拍号为 `min(170, (f - 96) // 24 + 1)`。无字底片用 `words/fullNNN.png`，仍保留原版文字的镜头用 `miniNNN.png`，NNN 为三位十进制拍号。第 50 至 82 拍的站牌已经在场景中，故不叠加左下方站名。第 69 至 74 拍含成都开门演示，原版有特殊速度表位置和动态分屏，请用原有画面叠加 mini 角标保留演示。第 170 拍角标共出现 72 帧，至 4224 帧消失。

如需导出以剪辑表简写命名的标准图层，可运行 `python3 cards.py /path/to/MTR-China-Trains full extra`，这些标准版均写在当前目录，与 `words/` 中的原片版区分。
