# 工程蓝图 4K 版

第 104 至 111 拍对应完整版的第 2568 至 2759 帧。每拍 24 帧，八辆列车依次为佛山 2 号线、昆明 1 号线、重庆 1 号线、东风 DF4B、绍兴 1 号线、东风 DF8B、长沙磁浮快线和金义东线。

沿用原工程第 2328 至 2519 帧的灯光、速度和扫描时序。切入时间由剪辑表决定。Intel 核显在 3840 × 2160 下渲染 4 倍多重采样的车体，阴影分辨率 4096 × 4096。按几何材质、法向、景深和车身遮挡提取工程轮廓。三个 4864 × 2240 的剖面图层以矢量绘制，保留图纸刻度、结构剖面和边缘光。C++ 双线程程序依次计算轨道光照、结构图纸、扫光和镜头投影。输出 8 位 RGB 无字底片，交由后续工程合成 4K 车名与速度图层、调色及编码。

## 运行

在已生成三组车辆模型的 MTR-China-Trains v1.2.0 根目录执行。需要 Intel 核显的 Mesa EGL 驱动、Python 3.12、NumPy、Pillow、skia-python、ModernGL、glcontext 及支持 OpenMP 的 g++。保留同级 coast 目录中的 build.py。默认使用逻辑 CPU 8–15，可通过环境变量 MTR_CPUS 调整。

```bash
bash /path/to/blue/rebuild.sh
```

脚本会从项目重新构建车辆延迟光照缓存与天际线贴图。每一拍保存在 `frames/车型编号/000.png` 至 `023.png`，完成后由 verify.py 校验 192 帧的分辨率、内容去重和完整性，并输出 SHA-256 清单。加 `--test` 只渲每拍编号 016 的一帧。缺帧可再次调用脚本补齐。修改过模型或材质时建议复制脚本到新目录重建，避免沿用原有车体缓存。

如已安装 PyAV 且项目同级有 `Promo/Prism/SpeedRank/MTR-China-Trains-170-Music.mp4`，可运行 `python3 /path/to/blue/compare.py 16` 对照相同帧的画面主体。左列为发布版，右列为新底片。

源码采用 AGPL-3.0-only。powered by xingzihai
