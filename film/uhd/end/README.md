# PRISM · 沙盘点灯 4K 片尾

全片第 4272–4655 帧（从零计），片段内第 0–383 帧，60 fps，6.4 秒。这里提供的是 HDR 调色前的正向 RGB24 图像。通过真实的 3840 × 2160 帧缓冲与 4× MSAA 渲染，在 4K 画布上重绘矢量文字。原片的 17 帧城市解构叠化、机位、轨道灯光扫动、开关手势、标识、170 款编组、网址与署名淡出时机均保留。未将以往渲染的视频或像素图用作画面输入。

## 车辆来源

使用 MTR-China-Trains v1.2.0（fa7c97cb142cc7b2fd55abe92c432f79e2422d95）下 Fine/Urban 的车辆定义、OBJ、转向架、材质图集与动态标牌。主角上海磁浮 SMT TR08 全编组载入，前 33 帧按原速度驶出画面。沙盘 8 条线路、20 列微缩列车改用丽江雪山观光火车、银川花博园云轨、佛山南海有轨电车、芜湖单轨与台北捷运文湖线的头、中、尾车。轨道长度与列车运动沿用原脚本，故各车的长度和重复中间车节数按沙盘比例调整。桌面图纸上的列车为青岛城阳 SFY03。

部分景物在画面里仅宽数个像素，故对远景小车和桌面小车使用由新版网格派生的细节层级，按车等比缩放，量化极近顶点、去除亚像素退化三角形与不可见客室，生成相应材质多级纹理。主角列车保留模型原始面数与内饰。原场景里手工拼出的方盒列车均已替换。桌面与沙盘边缘分别执行裁切，避免列车在轨道终点外悬空。

## 重渲与验证

从上述版本的 MTR-China-Trains 仓库根目录运行。Linux，Intel Iris Xe，Mesa EGL，Python 3，NumPy、Pillow、SciPy、ModernGL、skia-python，系统 libdeflate.so.0，字体与字层依赖见 type/README.md。将 E 指向本目录。

```bash
export E=/absolute/path/to/end
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export EGL_PLATFORM=surfaceless TABLE_MSAA=4
taskset -c 8-15 nice -n 12 python3 "$E/run.py"
taskset -c 8-15 nice -n 12 python3 "$E/verify.py"
```

CPU 亲和性编号根据机器调整。脚本会检查 Intel 渲染器，避免意外进入软件光栅化。run.py 可选附加相对帧号，默认逐帧原子写入 frames/000.png 至 frames/383.png，断点续渲自动跳过已有文件。verify.py 写出相对于仓库根目录的 inputs.sha256 和相对于本目录的 frames.sha256，逐帧核对尺寸、通道、PNG CRC 与文件唯一性。compare.py 只用于可选的画面对照，需自行准备 ../ref/4272.jpg 等参考帧。

mini.py 与 miniature.inc 也供前一段上海飞越镜头调用。两段共用微缩列车模型与车灯着色。type/ 目录是片尾标识与署名的独立渲染程序。
