# 成都 3 号线 · 4K 开门演示与客室吊环

在 MTR-China-Trains v1.2.0 仓库根目录运行 `python3 -B /path/to/station/doors/door.py`。准备 Python 3、Pillow、NumPy、ModernGL、glcontext、OpenGL 4.3 EGL、g++，提前构建 Fine/Metro 的 pack 和 gallery/catalog.js。渲染脚本将图像放在脚本同级，可断点续渲。需要替换模型或调整采样时另选空文件夹。运行时使用 GPU 模式，不会转为 CPU 软件光栅器。为保持工作站上其他任务的响应，原机运行命令使用 `taskset -c 8-15 nice -n 12`，OpenMP、BLAS 各限 1 至 2 线程。

- 25 帧站台开门采用 `Fine/Metro/tools/demo.py` 的场景、站台线条、MTR PLUG_FAST 门运动和同一组相机参数。读取 `cmetro_cd3_mid` 真实模型，光照程序读取各门的朝向和位移参数，包含闭合时与开启后的不同可见组。每像素 6 次采样。
- 客室镜头使用 `Fine/Metro/tools/interiors.py` 中 `cd3` 机位、`cmetro_cd3_head` 与相邻车辆，瞄准熊猫吊环。每像素 12 次采样。
- 预览程序 `Fine/All/tools/preview.cpp` 从实际三角面生成 BVH，Iris Xe 核显运行 `lighting.comp` 着色器，计算光照、遮挡、玻璃及反射。
- 原光轴和垂直视野保持不变。水平视野按画幅中心裁幅公式 `2 atan(tan(原水平角 / 2) × 新宽高比 / 原宽高比)` 计算。只渲染分屏所需的 2304 × 2496 光线，覆盖 4K 全高 2160 和最大 1.14 倍镜头推近（2462.4 像素）。叠印程序以原机位中心横坐标 1534 为基准，把主画幅坐标整体放大 2 倍，按片段高度等比采样。素材不含文字覆盖层，也未引用旧片或图鉴 JPG。
