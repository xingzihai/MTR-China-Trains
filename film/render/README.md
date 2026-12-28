# 从列车网格重渲染一拍

[返回视频工程](../README.md) · [单镜头脚本](shot.py) · [原始分镜代码](../../Promo/Prism/Island/source/coast/trainshot.py) · [逐拍速度表](../../Promo/Prism/Island/逐拍表.tsv)

在本地用同一个摄影机轨迹换车型、改布景、调速度。渲染器读取生成的 OBJ、材质图集与编组数据，实时计算车窗反光、轨旁视差、方块建筑的投影和倒影。可单独输出静帧，或渲染 24 帧无声镜头。无需下载已发布的成片和复剪素材。

![原始海崖镜头、北京地铁港口换景、广州有轨电车田野换景和 CR400AF 海岸换景](samples.jpg)

左上为原片海岸镜头。其余三幅依次为北京 1 号线、广州海珠电车、复兴号 CR400AF 的换景试拍，只演示不同车型的取景效果。

## 第一次运行

在仓库根目录执行下列命令。按[构建说明](../../docs/build.md)装好字体等依赖，使用支持 EGL 和 OpenGL 3.3 的 Linux 环境。MP4 输出另需带 libx264 的 FFmpeg。

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r film/render/requirements.txt
python -B build.py
python -B film/render/shot.py --list
python -B film/render/shot.py cr400af --scene cliffs --frame 11 -o still.png
python -B film/render/shot.py cr400af --scene cliffs --speed 350 -o shot.mp4
```

已经从源码生成过三个分包，且保留了每个系列的 `pack/` 和 `gallery/catalog.js` 时，可以跳过构建。仅有游戏用的合集 ZIP 还缺少分系列目录和编组清单。输出目录自动创建，目标文件已存在时脚本会退出。

无独立显卡时，可在装有 Mesa EGL 和软件光栅器的机器上尝试以下设置。只渲染 PNG 或 JPEG 时无需 FFmpeg。

```bash
export LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -B film/render/shot.py bj1 --scene port -o port.png
python -B film/render/shot.py gzh --scene balloons -o field.png
```

## 调整镜头

| 参数 | 作用 |
| --- | --- |
| 图鉴编号 | 用 `--list` 查看编号、分包、名称、片中标注的速度。当前布景面向双轨桥面，可选择 54 款 Rail、66 款 Metro 和 37 款采用槽轨外观的 Urban 编组。 |
| `--scene` | `port` 港口吊机、`clock` 车站钟楼、`cliffs` 海崖、`balloons` 田园热气球、`skyline` 城市天际线、`lake` 湖畔双塔。每套包含自身的地形、光照与运镜。 |
| `--speed` | 0 到 500 km/h。默认取逐拍表速度，包含试验、设计或运营值，各行的取值依据见表。调速仅用于镜头运动。 |
| `--frame` | 仅用于静帧，在 0 至 23 间选取。默认 11。开头和结尾可用来检查剪辑点的接触网杆、遮挡和车头位置。 |
| `-o` | 支持 .jpg、.png 和 .mp4。视频为 1920 × 1080、60 fps、H.264、BT.709、无声。每段 0.4 秒，正好对应 150 BPM 的一拍。 |

未指定场景时，原分镜中的六款车会采用对应的布景，其余车型采用海崖。试拍只装载编组最前面的至多三节，适合车头近景。所有换景共用带接触网的高架桥面。要严谨呈现第三轨或嵌入式轨道，还需在原脚本的 `track()` 中改写轨旁设施。其余 13 款单轨、悬挂或磁浮列车需要专用轨道梁，已从该入口中排除。

改变速度时，摄影机、瞄准点和列车同步沿纵向移动。第 `q` 帧的纵向偏移为 `(q - 11.5) × km/h ÷ 216` 米。以 350 km/h 为例，每帧约前进 1.62 米。保留原镜头转角、焦距与俯仰可使车头位置接近，背景速度和近处立柱的通过频率随之改变。

如要继续修改画面，可从以下文件入手。

- [布景生成器](../../Promo/Prism/Island/source/coast/stationset.py) 控制天色、光源、方块堆叠和地形。[城市模块](../../Promo/Prism/Island/source/coast/metropolis.py) 负责码头、楼宇与水岸。
- [镜头脚本](../../Promo/Prism/Island/source/coast/trainshot.py) 的 `camera()` 计算运镜，`set_dress()` 创建阴影和实例化几何。车身材质读取[共享网格解析器](../../Fine/Rail/tools/preview.py)和[环境反射贴图](../../Fine/assets/textures/ENV.md)。
- [车辆投影和着色器](../../Promo/Shift/source/race.py)、[立体景物顶点着色器](../../Promo/Prism/Focus/source/dash/land.vert) 与[成像处理](../../Promo/Prism/Island/source/coast/output.frag) 会共同影响车头的光泽和轮廓。

## 检查输出

```bash
ffprobe -v error -show_entries stream=codec_name,width,height,color_space,avg_frame_rate,nb_frames,duration shot.mp4
```

应只出现一条视频流，帧率为 `60/1`，帧数为 `24`，时长为 `0.400000`。不同的 OpenGL 驱动、编码器与字体可能导致像素或文件校验值不同。程序与素材按[仓库许可](../../LICENSE)分别授权。
