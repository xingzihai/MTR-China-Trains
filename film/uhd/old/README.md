# 轨变 · 万象 | 170 款 4K60 制作记录
powered by xingzihai

本地工程增量，配套 [MTR-China-Trains v1.2.0](https://github.com/xingzihai/MTR-China-Trains/tree/fa7c97c) 和已发布的 170 款完整版。保留原片 60 fps 的剪辑点、22 章和逐拍排序。目录里的测量数据对应本次输出。程序沿用主仓库 AGPL-3.0-only，画面和音乐按原工程各项授权处理。

## 画面来源

- 131 款车对应的 3,144 帧直接在 3840×2160 下重新渲染、合成，使用 v1.2.0 车辆资产与原机位。引擎按镜头采用 OpenGL 几何、镜面和阴影、分层渲染、C++ 光效以及 Skia 文字。原始纹理、材质缓存和局部特效各有自身的采样分辨率。
- 像素段、车库与站台会车段中保留原演示的部分、两个集装箱俯拍、磁浮飞城和首尾等，从已合成的 1080p60 原片重建。按 170 款中的第 28–31、50–65、67–82、120、124、170 拍统计，共 39 款。逐拍见 shots.tsv。
- 原生或放大均保持 60 fps 时间轴，未插帧。全片速度榜及序号按 4K 重新栅格化，170 拍延伸至第 4223 帧。带底片的镜头另绘车名、速度、出处、站名和署名，场内站牌保留在三维场景中。
- 图片仅用于 SDR 抽查。母版的 HDR 高光是从重渲的 RGB 与 SDR 素材重新设计的亮度分布，无法还原已剪切的源高光。未在杜比认证监视器上调色或实机验收。

## 输出

Intel Iris Xe 核显执行 EGL 绘制、GLSL 色彩运算及 VA-API HEVC Main 10 编码。D65 白点，BT.2020，ST 2084，有限范围，4:2:0，10 位，显示目标 0.0001–1000 nit。字幕漫反射白以 203 nit 为上限，按画风控制高光肩部。逐像素在编码前计算亮度、峰值和 PQ 域均值，按时间线切镜统计。以 dovi_tool 2.3.5 生成 CM v4.0 Level 1 元数据并注入 Profile 8.1 RPU，底层同时携带 HDR10 的 ST 2086 与内容亮度 SEI。没有使用杜比官方母版制作软件或认证流程。

音轨为复剪工程 sound/170.wav 无损编码得到的 24 位 48 kHz 双声道 ALAC。每帧 800 个样本，保持 3,724,800 个样本/声道。以解码后 s24le 的 SHA-256 作验证，未从旧版 AAC 转码或升频。

## 如需复现

本包仅归档本次使用的程序、参数与测量结果，不含软件、字体、上游素材、PNG 缓存和媒体文件。脚本按本机目录和硬件编写，移植时要先调整路径、CPU 编号及 VA-API 设备名。环境为 Linux、Python 3.12、NumPy、Pillow、SciPy、PyAV 12.3、ModernGL 5.13、glcontext、skia-python 144.1、OpenCV、g++、libdeflate 和 FFmpeg 6.1.1。dovi_tool 放在 dv/dovi_tool。请使用独立工作目录，保留主仓库同级的 Promo 目录与已构建的 Fine 三套车型资产。记录中的硬件并发限制使用 taskset -c 8-15 和 nice -n 12。

1. 从复剪包取 sound/170.wav 放入 audio，使用 ffmpeg -i audio/170.wav -c:a alac -sample_fmt s32p audio/170.m4a 生成音轨。原片位于主仓库上层 Promo/Prism/SpeedRank/MTR-China-Trains-170-Music.mp4。
2. 在 cards 下先执行 cards.py 的 mini 模式和 words.py，参见 UHD-CARDS.md。模型分镜从主仓库根目录运行各子目录的 run.sh、重建程序或 README 中的入口。coast/build.py 创建共享车辆代码，bridge/render.sh 同时处理 rain。blue/rebuild.sh、seasons/run.sh --build、local/run.sh、ink/run.sh、cross/run.sh、street/run.sh、coast/run.sh、freight/run.sh 及 silverplus/run.sh 各自生成镜头。silverplus 的 MTR_ROOT 指向仓库本身。银幕单拍用 silver/src/silver4k.py。竞速分别用 race/src/race4k.py all 和 dash/src/dash4k.py all。原生镜头以 RGB PNG 存放于各目录的 frames/ 下。
3. 总装切回本包根目录，设 MTR_ROOT 为主仓库的上层。master.py 接受章号与量化值，用逗号连接，章号自 0 开始。参见 encode.sh 与 records/bands 记录的逐章参数，tune.py 对部分网点和胶片镜头用原始帧重新编码。第 2 章等处的峰值以 60 帧滑动窗口核算。package.py 读完所有 22 章后生成最终 RPU 和单层 MP4。mux/mux.py 写入 dvvC、颜色与亮度信息、章标，验证时间戳和逐帧 RPU 数量。
4. qc.py full 使用核显解码检查帧数和对位，并验证 PCM。motion.py 后接成片路径，复用 film/edit/motion/track.py 的光流跟踪框。比对 RPU 时去掉 Annex B 分隔符和可选的末尾填充。实测值见 records。硬件与驱动会影响重新渲染后的结果。
