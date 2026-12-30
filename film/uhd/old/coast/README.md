# 海岸与干线 4K 镜头

这两套脚本适用于 MTR-China-Trains v1.2.0，使用相同的 4K 车体缓冲、4 倍多重采样和 4096 × 4096 阴影贴图。保留原摄影机的偏轴主点、各层景物的位移与脉冲反光。每个镜头为 24 张独立的 3840 × 2160 RGB PNG，无角标，60 fps 下正好 0.4 秒。PNG 为 8 位 SDR，进入后续调色与编码环节后输出 HDR。

- 海岸镜头位于第 125、127、129、131、133 拍。EGL 在核显上分别渲染车辆和水岸建筑、天空、海面及倒影，再由 C++ 光照程序按车辆的深度和法线合成。
- 干线与货运镜头位于第 112 至 119、121 至 123、126、128、130、132、134 至 137 拍。EGL 渲染车辆，C++ 程序渲染两层 4480 × 2000 景片、光照和轨道，Skia 恢复镜头移动、扫光、雨雪及窗口遮挡。

## 复现

保留相邻的 `coast` 和 `freight` 两个目录。使用已构建 Rail 和 Metro 系列并保留 pack 与 gallery 的仓库。Linux 需安装 Intel 核显的 Mesa EGL 驱动、g++ 及 OpenMP。Python 3.12 使用 NumPy、Pillow、Moderngl 和 glcontext，干线镜头还需 skia-python。以下示例均在仓库根目录执行。默认 CPU 亲和性为 8–15，其他机器请按可用逻辑核调整 MTR_CPUS。两组脚本均以低优先级运行，数值计算限制为两线程。

```bash
bash /path/to/coast/run.sh
bash /path/to/freight/run.sh
```

加 `--samples` 只生成各镜头的第 11 帧。每组写到该目录的 `frames/车型编号/000.png` 至 `023.png`。原始镜位、车辆或材质有变化时请在新的空目录中构建，避免复用已缓存的图片或车体缓冲。默认生成完成后检查每张图片的尺寸、RGB 格式、PNG 校验和和帧间重复，并输出 SHA-256 清单。可选用安装了 OpenCV 和 NumPy 的 Python 运行 `python3 /path/to/coast/motion_check.py`，按原项目的统计区域计算每镜头背景横向位移中位数。

源码采用 AGPL-3.0-only。powered by xingzihai
