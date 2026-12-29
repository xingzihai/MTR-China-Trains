# 方块沿线 / 摄影与速度榜

[视频工程首页](../../../film/README.md)　·　[统一速度总榜](../../../film/ranking.md)　·　[全片逐拍表](逐拍表.tsv)　·　[沿线图录](沿线图录.tsv)　·　[资料来源](source/sources.md)

全片和精剪工程采用同一张速度榜，每拍保持 24 帧。完整版在第 125 至 133 拍交替展示 120 和 130 km/h 的编组，第 152 拍的 700T 在 CR300AF 之前。出场顺序服从镜头衔接，排名始终按速度计算。以下目录按渲染场景分类，底片内的原始机位顺序与播放顺序分开保存。数据表的 `plate_in` 指向摄影素材，`start_frame` 指向成片。

| 机位 | 画面与代码 |
| --- | --- |
| [跟拍与视差修正](../../../film/edit/motion/README.md) | 41 个重拍镜头、速度换算和背景位移实测 |
| [双线竞速](../../../film/edit/camera/README.md) | 连续 96 帧的机位、目标点和邻车距离 |
| [港湾](source/harbor/README.md) | 码头、斜拉桥、摩天轮、城市高架与反射 |
| [都市](source/city/README.md) | 夜航、站厅、桥面、彩色穹顶与航站楼 |
| [海岸](source/coast/README.md) | 港口、车站、海崖、田野、天际线与湖岸 |
| [片头与沙盘](source/ends/README.md) | 车灯、主标题与片尾拉杆 |
| [配乐过渡](source/sound/README.md) | 四小节旋律、拟音和连续节拍的实验 |

在仓库根目录运行 `python3 Promo/Prism/Island/source/schedule.py`，对照全片及精剪的剪辑表与站点数据。重新制作镜头可使用[独立渲染器](../../../film/render/README.md)，重新合成两版影片可使用[复剪工程](../../../film/edit/README.md)。画面按方块比例创作，部分地上景观借用地下站附近的城市地标，速度角标不能用于推断拍摄站点的实际通过速度。

如需单独生成透明车名卡，安装 NumPy、Pillow、skia-python 和 Noto Sans CJK、DejaVu Sans、URW Base35 字体。脚本会读取总榜，绘制速度、口径、站点、序号与排名。

```bash
python3 Promo/Prism/Island/source/compose.py cr400af -o card.png
```
