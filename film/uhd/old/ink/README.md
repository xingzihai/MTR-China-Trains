# 水墨河山 UHD 底片

从 MTR-China-Trains 仓库根目录执行 `bash /path/to/ink/run.sh`。需 v1.2.0 Fine 模型和原有环境、C++17、Python 3、NumPy、Pillow、ModernGL、EGL、libdeflate 与可用的 Intel 核显。CPU 亲和设置适用于本次使用的 16 逻辑处理器主机。若换机，请调整为本机允许的处理器编号。

- 影片第 138 到 144 拍，共 168 帧。对应主时间线第 3384 到 3551 帧，包含首帧和末帧。输出是 `frames/<key>/000.png` 至 `023.png` 的无字 3840×2160 RGB 底片。
- `mesh.py` 来自本次海岸镜头的 UHD 渲染器。它从实际车辆模型生成车体与反光、深度缓冲，使用核显 4× MSAA、8× 各向异性过滤、4096² 阴影贴图。首次运行不需要历史临时素材。
- `rebuild.py` 使用原有 Focus 三层场景和 film/cover/ink 的 UHD 光学代码，按输出分辨率重新投影轨道、方块实景和水面倒影。独立光影层每输出像素保留四个几何采样点。宣纸、纸纹、鹤群、花瓣以原随机流和速度生成，末拍按原时序过渡至落日。场景和笔触合成采用 C++，限制两线程。
- `fastpng.py` 执行无损输出。`check.py` 检查 PNG 完整性、尺寸和文件指纹。`compare.py` 用原片和 `../cards/fullNNN.png` 检查中点帧及末帧的构图与衔接，额外需要 PyAV。
- 如果更新了模型，请指定新的空目录存放脚本和缓存，以免读取上一次的底片。合成后另行添加 4K 叠印文字及母版 HDR 调色。

powered by xingzihai
