# 四季有轨电车，完整版第 32–39 拍

复用原工程 `Promo/Prism/Focus/source/pass` 的街区、光照、湖岸、机位和天气。原生输出 3840 × 2160 RGB 无字画面，全片帧 840 至 1031，共 192 帧。镜头内每帧沿轨前进 70/216 米。按原剪辑在沈阳保留飘雪，三亚最后 7 帧保留进入下一章节的光带。

使用 v1.2.0 的 Fine/Urban 列车模型。车体和场景分别经 Intel 核显 4×MSAA 采样，使用 4096 × 4096 阴影贴图。水面倒影、移动车窗环境反射、轨道射线和照明以两倍水平及垂直采样率重绘。C++ 光学与 PNG 存储单线程处理，最后在全片中合成速度、名次和站名并进行 HDR 输出。

在仓库根目录、配好 ModernGL、Pillow、NumPy、Skia、PyAV、g++ 及 Intel EGL 的环境运行。先在相邻的 `coast` 目录生成共享的 `mesh.py`。以 `UHD` 指向这些脚本共同的工作目录。

```bash
bash "$UHD/seasons/run.sh" --build
python3 "$UHD/seasons/verify.py" /path/to/MTR-China-Trains-170-Music.mp4
```

可在脚本后加 `--sample` 仅渲染每拍第 12 帧。默认跳过已完成帧，需要重新渲染时可加 `--force`。校验脚本检查各拍的帧数、分辨率、文件完整性及重复帧，并生成原片与新画面中部的对比数据和 `compare.jpg`。新画面不含 HUD。
