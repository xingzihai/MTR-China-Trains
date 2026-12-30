# 《普通MTR》原生 4K 工程

本目录对应《轨变 · 万象》的第二分 P。170 款车分 22 章出场。1 分 56.733 秒的画面按 60 Hz 重新采样相机和列车动作，直接从模型渲染 7,004 帧。重建过程只使用本地输入，不读取 P1 成片或联网下载音频。

## 准备文件

- 完整的 [MTR-China-Trains 仓库](https://github.com/xingzihai/MTR-China-Trains)。使用包含 `film/emblems` 的源码树。可选[原版制作时使用的公共工程快照](https://github.com/xingzihai/MTR-China-Trains/archive/bcdf0afa2776f19ede6cef8c6f34705cd3977175.zip)。解压后把 `--repo` 指向含 `Fine`、`Promo`、`film` 的仓库根目录。
- [车徽校正版 MTR 4 安装包](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.0/ChinaTrains-Emblems-MTR4-1.21.4.zip)。保留 ZIP，程序会校验原件并展开需要的模型。
- 自备与本版对应的最终混音 WAV，参见[音频制作目录](audio/)。要求 48 kHz、24 位、双声道 PCM，每声道 5,603,200 个采样。原始 PCM 的 SHA-256 是 `a9e350b45f2f036f83d99e7b252044022ce63a0f666c67de1be3b1704de1dcb8`。只改文件名或 WAV 标签不会影响音频校验。
- Linux x86-64，Python 3.12，Bash、flock、g++ 和 OpenMP、libdeflate、FFmpeg/ffprobe 6.1 及 [dovi_tool 2.3.5](https://github.com/quietvoid/dovi_tool/releases/tag/2.3.5)。FFmpeg 需要支持 hevc_vaapi、scale_vaapi、zscale、tonemap。Intel 核显需支持 Mesa EGL OpenGL 4.3、4 倍 MSAA、iHD VA-API 和 HEVC Main 10 编解码，且用户可读写 `/dev/dri/renderD128`。建议在独立磁盘目录预留 65 GiB 以上空间。
- Python 依赖包括 NumPy、Pillow、SciPy、PyAV、ModernGL、glcontext、skia-python、OpenCV、fontTools、mapbox-earcut 和 CairoSVG。可参照仓库 `film/emblems/VERSION.json` 的 `python_distributions` 字段。请提前安装 Noto Sans CJK Bold、DejaVu Sans、DejaVu Sans Mono 和 Nimbus Sans Narrow Bold 字体。

## 检查与重建

在包含 `restore.py` 的目录执行，可用已解压的发布源码包。准备工作不依赖图形设备。第一条命令仅检查仓库和时码，不要求音频或硬件工具。

```bash
repo="$HOME/src/MTR-China-Trains"
python3 -B restore.py --repo "$repo" --check

pack="$HOME/Downloads/ChinaTrains-Emblems-MTR4-1.21.4.zip"
mix="$HOME/mtr-p2-mix/mix.wav"
tool="$(command -v dovi_tool)"
work="$HOME/build/ordinary-mtr"

python3 -B restore.py --repo "$repo" --check --pack "$pack" --mix "$mix" --dovi-tool "$tool"
python3 -B restore.py --repo "$repo" --pack "$pack" --mix "$mix" --dovi-tool "$tool" --work "$work"
cd "$work"
bash launch.sh
```

`--check` 检查共享工程清单中的 680 个文件、新时码、车型出场顺序和额外指定的输入。实际准备时，`--work` 要指向仓库和源码包之外的全新目录。程序复制场景源码，恢复模型及编组，核对三类列车图鉴与资源索引，并建立独立的时钟模块目录。默认从仓库工程生成天空图。如已保留项目原始环境图，可加 `--sky /path/to/sky.png`，程序同样会检查 8192 × 1080 RGB 像素摘要。

启动器默认分配当前可用逻辑 CPU 的一半，渲染和编码共用这组 CPU。可在 CPU 编号合适的主机上改用 `bash launch.sh --cpus 4-7,12-15`。若默认分配不足 4 个逻辑 CPU，请显式指定至少 4 个可用编号。请在运行前进入装好依赖的 Python 环境，并且保持 Python 断言开启。

## 断点与复核

- 运行日志在 `scenes.log`、`work/logs/`、`work/encode.log` 和 `work/complete.log`。中断时在相同工作目录再次执行 `bash launch.sh`。已有成片需要单独重验时使用 `bash launch.sh check`。仅剩封装且尚未生成成片时可用 `bash launch.sh finish`。
- 每组编码完成后保留 HEVC 码流、测光记录和帧摘要。程序会在完成分镜、校验码流及相邻码率窗口后回收临时 PNG 和缓存。请为这次任务单独保留工作目录。
- 输出位于 `work/render/Promo/Prism/UHD/DISCO-4K/MTR-China-Trains-170-DISCO-4K60-DV-HDR10-ALAC.mp4`。同级「制作记录」保存 SDR 分镜。详细检查数据在 `work/render/uhd-work/` 的 `native.tsv`、`coverage.tsv`、`motion.tsv`、`inspection.json` 和 `qa-final.json`。
- 封装按 174 个区间重新测光，每帧带一份 Dolby Vision 8.1 动态元数据，兼容 HDR10。脚本核对逐帧图像、动态元数据回读、ALAC 解码采样与 43 个跟拍镜头的运动方向。软件验证不包含杜比认证或专业监视器调色。
- 发布版重建脚本使用《普通MTR》作为片名。标题标签、显卡驱动、编码器和字体版本变化可能导致输出文件的字节摘要与先前母版不同。请同时核对时长、分镜、信号参数和 PCM 摘要。
