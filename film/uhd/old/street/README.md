# 4K 街景 · 第 11–22、24–27 拍

在已构建 Urban 和 Metro 的 MTR-China-Trains v1.2.0 仓库根目录运行。脚本直接读取 Shift 的车辆材质、Focus 街景布置和 Prism 的光学合成逻辑。运行目录指定为仓库根目录，所有输出均置于本脚本旁。同一组中，第 23 拍沿用 local 目录单独渲染的淡海轻轨。

- 需 Python 3.12、NumPy、Pillow、ModernGL、glcontext、SciPy、skia-python、g++ 和 libdeflate.so.0。GPU 需支持 Intel EGL 和 4× MSAA。脚本的 CPU 亲和性默认绑定本机 8–15 号逻辑核。
- `bash 路径/run.sh --trial` 渲染七张含普通、近景分屏、网点套色及车站的试帧。用 `--sample` 渲染全部 16 拍中间帧。省略参数渲染 16 × 24 帧无字 RGB 底片，已存在的成帧会保留。
- `python3 路径/compare.py` 用 PyAV 读取原成片，对照中间帧。该脚本另需同级的 cards 目录内相应全幅角标。原成片位置为仓库上级的 Promo/Prism/SpeedRank/MTR-China-Trains-170-Music.mp4。
- `python3 路径/check.py` 逐帧核对尺寸、模式、文件唯一性和与原版构图的相似性，校验表写入 SHA256SUMS.txt。

原版从单独编码的 1080p 车辆底片取色。这一版把车辆和街景放在同一块 3840 × 2160 多重采样深度缓冲中绘制，用相同镜头曲线驱动两者，近处车窗直接展示新客室。车辆和楼宇阴影贴图均提升到 3072 × 3072。保留渐变光、暖冷侧分屏和四版印刷效果。旧底片单独的 YUV 软化与光晕处理改由硬件多重采样和材质高光处理替代，车辆玻璃的通透感、灯光与暗部略有变化。片头文字和榜单交由总装。

源代码使用 AGPL-3.0-only。powered by xingzihai

`run.sh` 默认使用 `gpu.py` 和 `press.frag`。套印特效来自原工程 `glass.cpp` 的第 2 模式，光学采样坐标扩大两倍，保留原版网点和色阶。前几组套印帧用 `render.py` 的 CPU 光学参考实现，其余帧使用核显着色器。两种实现都用 Intel 核显完成车辆和场景几何渲染。参考实现与核显版本对同一张 4K 原始底片的 RGB 差值均值约 0.00021 个 8 位色阶，受浮点舍入和驱动版本影响。保留 `szu2/011.png` 参考帧时，可用 `bash 路径/run.sh --verify` 重新验证。PNG 编码采用 `print.cpp` 的 RGB Sub 行预测和无损 DEFLATE。
