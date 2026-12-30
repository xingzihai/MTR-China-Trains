# 街景与车站 · 4K 重摄

使用 MTR-China-Trains v1.2.0 的 Urban 和 Metro 车辆、原镜位、4 倍多重采样和 8 倍各向异性过滤。在 3840 × 2160 画面上重算倒影、光晕、轨旁景物、轨道透视和淡水灯牌。无车名、榜单或速度角标。

| 拍号 | 素材 | 场景 |
|---|---|---|
| 23 | dhlrt | 淡海轻轨 |
| 41 | tcgreen | 台中绿线 |
| 49 | tpbr | 文湖线 |
| 66 | tp301 | 淡水 |

在仓库根目录运行 `bash 路径/run.sh --sample` 生成各镜第 11 帧，去掉 `--sample` 生成全部 96 帧。支持续渲，跳过已有成片帧。默认使用 Intel 核显 EGL，在 8–15 号逻辑核中使用低优先级，主要数值库至多两线程。使用 Python 3.12、Pillow、NumPy、SciPy、ModernGL、glcontext 和 skia-python，依赖体现在原镜头源文件和本目录的脚本中。预先生成 Fine/Metro 及 Fine/Urban 分包，需保留 pack 和 gallery。运行检查另需 PyAV 和复剪资源中的 plates/ 目录作为本目录的同级目录。使用 `python3 路径/check.py` 逐帧校验，`python3 路径/compare.py` 输出对照图。

源代码采用 AGPL-3.0-only。powered by xingzihai
