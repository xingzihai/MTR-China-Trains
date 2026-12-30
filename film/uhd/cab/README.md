# 驾驶室会车镜头

对应 film/edit/170.tsv 第 75 至 82 拍，主时间线第 1872 至 2063 帧，帧号从零开始。每拍的 24 张正向 RGB 图像位于 frames/列车编号/。本段未加主时间线的 HUD 和统一调色。

在 MTR-China-Trains 仓库根目录执行本目录的 run.sh。需要 Python 3.11 或更高版本、moderngl、NumPy、Pillow、skia-python、支持 OpenMP 的 g++、libdeflate、原工程字体和可使用 EGL 的 Intel 核显。默认跳过已有帧。设置 FORCE=1 可重渲，START_FRAME 与 END_FRAME 指定本段从 0 开始、右端不含的帧范围，也可在命令行给出单独帧号。MTR_CPUS 默认为 8-15，可根据机器调整，默认单线程、nice 12。

render.py 从 Promo/Shift/source/cabsee.py 加载相机、轨道和光照代码，将场景直接渲到 3840×2160 缓冲区，采用 4 倍多重采样和 8 倍各向异性过滤。驾驶台采用 bj1，迎面列车依次采用 bs1、nb1、cd1、sy1、nt1、hh1、nn1、sjz1 的 Fine 模型，按行驶方向、车门状态和 LED 贴图显示。models.tsv 记录网格与材质文件的 SHA-256。站牌和迎面列车标识以原始平台脚本绘制，玻璃水滴和雨刷取自 Promo/Prism/source/glass.cpp 的原始参数，换算到 4K 像素坐标。

渲完后从同一仓库根目录运行 python3 加本目录 verify.py 的路径，检查模型文件、尺寸、PNG 校验码、帧连续性与重复帧，生成 framecheck.tsv。可选的 compare.py 仅读取相邻 ref 目录的预览图和已渲染帧进行缩略图对照，未被 render.py 调用。
