# 《轨变 · 万象》4K 镜桥、落日和雨夜底片

第 83–103 拍和第 145–148 拍共 600 帧，按每拍 24 帧输出 3840 × 2160 的 RGB PNG。文件名从 000.png 到 023.png。文件未烘入车名、站名、速度、榜单、署名与 HDR 调色，这些图层留给总合成。

## 重建

在已完成模型构建的 MTR-China-Trains 项目根目录运行。保留本目录 bridge、相邻的 rain 和 coast。依赖 Python 3.12、NumPy、SciPy、Pillow、skia-python、ModernGL、glcontext、g++、OpenMP 和 Intel EGL。现有 PNG 会被复用，复现时可以选择新的空工作目录。

```bash
taskset -c 8-15 nice -n 12 bash /path/to/bridge/render.sh
```

- 第 83 至 93 拍的车辆由 coast/mesh.py 在 Intel 核显上以 4× MSAA 生成颜色、深度和反射信息。rain/rebuild.py 使用原场景的纵深层、灯光、雨滴折射和湿轨反光。CPU 负责 C++ 光学效果和叠印。原版相机的坐标以 1920 × 1080 为单位，车辆栅格、建筑绘制、后期和输出分辨率均独立翻倍。厦门末尾的擦拭转场按原拍点保留。
- 第 94 至 103 拍的岸景按原机位装配，镜头依次取自 classic、taoyuan 和 lake 三套轨迹。第 145 至 148 拍沿用落日跟拍。bridge/rebuild.py 调用 v1.2.0 车辆网格及原场景脚本，在 3840 × 2160 的 4× MSAA 帧缓冲区中分别绘制水面上下两个视点，再完成波纹、光晕和景深效果。

## 检查

在上述项目根目录运行 `python3 /path/to/bridge/verify.py`。此步骤需要 Python OpenCV，检查每帧尺寸、重复画面和画面左侧光流。正值代表背景向右运动。斜向移动的摄影机、雨滴、擦拭和水面反射也会影响光流，单个测量窗口不能代替看片。compare.py 和 classic_check.py 作为可选比对工具使用，需要桌面 MTR 目录下的原复剪包、完整宣传片及 PyAV。
