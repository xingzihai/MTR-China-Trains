# 170 款完整版 · 跟拍与转场

[主时间线](../170.tsv)　·　[背景位移实测](background.tsv)　·　[竞速段轨迹](../camera/all-rig.tsv)

41 个镜头在原三维场景中重拍，每镜 24 帧，60 fps。所有新底片在[复剪包](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Edit.zip)的 `plates/` 目录中按车型编号存放。复剪可以直接用底片，制作脚本供进一步调整机位和场景使用。

## 镜头安排

| 第几拍 | 调整 | 拍摄脚本 |
| --- | --- | --- |
| 5、23 | 两个港湾分别沿用胶片套印和街景段机位。淡海轻轨轨道接缝改为 1 米，减少周期性倒转错觉 | `silver/rebuild.sh`、`street/dhlrt.py` |
| 41、49、66 | 台中绿线接重庆和北京，文湖线在出库前收向车头，淡水站牌引入站台段。成都 3 号线开门演示不再跳切 | `local/rig.py`、`local/rig.py port`、`local/canopy.py` |
| 83、87、91 | 板桥、松山和美丽岛沿用相邻列车的机位、雨丝和湿轨反射 | `rain/render.py` |
| 97、100–103、145–148 | 分离机位横摇和岸景位移，让岸景和水中倒影共用运动轨迹 | `taoyuan/taoyuan.py render`、`lake/shore_motion.py`、`sunset/track_sunset.py` |
| 112–137 | 重渲 19 个货运、市域与干线镜头，沿用两个集装箱俯拍。五款 130 km/h 车辆与四款 120 km/h 车辆同角度交叉剪辑 | `freight/render.py`、`coast/build.sh` |

第 149 拍开始沿用已有的追车段和片尾。700T 在第 152 拍紧接 CRH2E-2121，下一拍是 CR300AF。全片共用同一张速度榜。排名由标注速度计算，不受出场前后影响。

## 运动和检查方法

速度为 v km/h 时，每帧沿轨距离为 v ÷ 216 米。干线镜头的地景分层取样，近层按每米 16.8 像素，远层按每米 9.4 像素计算位移，再经过摄影机变换。车头向左时，采样窗口向左移，固定景物就向画面右侧退去。桥面灯钉还可通过 `coast/audit.py` 投回轨道坐标，测量每帧移动距离。

在装有 NumPy、OpenCV 和 FFmpeg 的环境中进入本目录，执行 `python3 track.py /path/to/MTR-China-Trains-170-Music.mp4`。默认使用上一级的 `170.tsv`，另选逐拍表可传入 `--table`。脚本检查 41 个重拍镜头和两个集装箱俯拍。画面缩至 640 × 360，逐帧跟踪车头左侧背景角点，以每对相邻帧的横向位移中位数统计方向。表中 p10、median、p90 分别是每个镜头 23 组测量的第 10、50、90 百分位，单位为像素/帧。正值代表右移。光流同时会捕捉遮挡物和摇镜运动，不能直接换算为列车时速。

43 个镜头的横移中位数均为正。989 组相邻帧中 983 组为正。已查看另外 6 组画面，其中 4 组在 NX70 前景集装箱移出时，2 组在 25K 和 HXD1D 的窗框或转场光带扫过时。保留了这三处前景动作。

## 单独生成带署名、速度和车名的镜头

在完整仓库根目录运行以下命令。示例假设已将复剪包中的 `plates/` 解压到 `media/` 下。需要安装 FFmpeg、NumPy、Pillow、skia-python，以及 Noto Sans CJK、DejaVu 和 Nimbus Sans Narrow 字体。

```bash
python3 film/edit/motion/cards.py --media ./media ./cards tp301 gz3 emu900
```

省略车型编号即处理全部 41 拍。脚本会覆盖输出目录下同名镜头。使用仓库中的 `Promo/Prism/Island/source/compose.py`、`schedule.py`、本包的 `badges.py` 和 `typography.py`，不需要历史缓存。

## 从三维场景重拍

底片渲染脚本需在完整仓库根目录运行，依赖 Fine 模型、Promo 目录下的 Prism、Focus、Island、Velocity、Shift 画面源码、材质与已构建的原镜头缓存。依赖项包括 Python、NumPy、SciPy、Pillow、Skia、ModernGL、EGL、PyAV、FFmpeg，以及支持 OpenMP 的 C++17 编译器。将本目录的 tools 加入 PYTHONPATH 以载入旧镜头参数。脚本运行时会在脚本旁生成工作文件，请使用副本。新剪辑所需底片已全部随包提供。

雨夜和干线场景沿用旧版 Velocity、Shift、Prism 的渲染链。重拍前需准备天空纹理 `sky.png`、山景 `mount.png`、车辆光照缓冲 `frames/*.buf` 和对应编译库 `frame.so`、`lens.so`、`glass.so`。可用 `VELOCITY_TMP`、`SHIFT_TMP` 和 `PRISM_TMP` 指定各自的工作目录。复剪包没有包含这些中间文件，已输出的无字底片可以直接使用。

[powered by xingzihai](https://github.com/xingzihai/MTR-China-Trains) · [许可说明](https://github.com/xingzihai/MTR-China-Trains/blob/v1.1.1/LICENSE)
