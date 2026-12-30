# 第 170 拍 · 上海磁浮飞城

这一段接在第 169 拍复兴号之后，起点为全片第 4152 帧，终点为第 4271 帧，帧序从 0 算起，共 120 帧。摄影机沿 430 km/h 列车追拍，在第 55 帧之后逐渐抬升，衔接沙盘镜头。前 72 帧的车名、速度与榜单由 4K 总装环节叠加。此处只输出无字 RGB 画面。

从 MTR-China-Trains v1.2.0 的 `Fine/Urban/gallery/catalog.js` 读取 smt 编组，由 `Fine/Urban/tools/preview.py` 调用 `Fine/All/tools/photo.py` 加载实际模型、转向架、材质与 LED。车厢顺序为 curban_smt_head、curban_smt_mid、curban_smt_mid_vip、curban_smt_mid、curban_smt_tail。远景车辆使用 lj、byd、nh、wu1 和 tpbr 的 OBJ 生成等比微缩模型，与片尾共用 `end/mini.py` 和 `end/miniature.inc`。关键输入路径与 SHA-256 见 `inputs.sha256`。

保留原 `Promo/Shift/source/atlas.py` 中的世界坐标、方块布景和水面倒影，以及 `Promo/Prism/Review/source/fly.py` 的相机曲线和龙门架。渲染时按原机位将焦距与画幅加倍，在 3840 × 2160 帧内完成 4 倍多重采样、各向异性过滤与发光合成。第 1–54 帧按原快门曲线每帧取三个或七个时刻的样本，以 16 位累加器计算曝光。其余帧按原机位单时刻渲染。原片图像仅用于独立的构图核对。

请在 MTR-China-Trains 仓库根目录运行以下命令。设 UHD 为本工程目录的绝对路径，Python 环境需要 NumPy、Pillow、ModernGL、glcontext、Skia，系统需提供 Intel EGL 和 libdeflate。脚本复用 `end/fastpng.py`，输出到 `fly/frames/smt/`。已有 PNG 会自动跳过，指定数字可只渲染某几帧。

```bash
export EGL_PLATFORM=surfaceless OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2
taskset -c 8-15 nice -n 12 python3 "$UHD/fly/run.py"
taskset -c 8-15 nice -n 12 python3 "$UHD/fly/check.py" --full
```

若 `ref/4152.jpg` 至 `ref/4271.jpg` 存在，检查程序另输出可视区构图比对与预览。远景由新版车辆取代历史方块代用车，局部差别与此有关。
