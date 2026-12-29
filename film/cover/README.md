# 《轨变 · 万象》4K 封面

[视频制作工程](../README.md) · [仓库预览](../cover.jpg) · [下载无损 PNG](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Cover-4K.png) · [下载 JPG](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Cover-4K.jpg)

三幅画面均从列车模型和原镜头重新渲染。脚本沿用[原版封面](../../Promo/Prism/source/poster.py)的斜切构图、标题、署名和仓库地址。[合成程序](project.py)读取[完整版编组表](../edit/170.tsv)，核对 170 个不同的编组编号后排印数量。

## 重新渲染

参考环境为 Linux 和 Python 3.12。按[追加包构建说明](../../docs/build.md)安装字体和支持 RAQM 的 Pillow。封面另需 Nimbus Sans Narrow 字体、FFmpeg、支持 OpenMP 和 C++17 的 g++，以及支持 EGL、OpenGL 3.3 和 4× MSAA 的图形驱动。Ubuntu 上可通过以下命令准备依赖。

```bash
sudo apt install python3-venv g++ ffmpeg libegl1 libegl-mesa0 libgl1-mesa-dri \
    fonts-noto-cjk fonts-noto-core fonts-dejavu-core fonts-dejavu-extra fonts-urw-base35
```

在仓库根目录运行以下命令。已构建 Rail、Metro 和 Urban 三个系列且保留了各自的 `pack`、`gallery` 目录时，可以跳过 `python3 -B build.py`。

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r film/cover/requirements.txt
python3 -B build.py
bash film/cover/rebuild.sh
```

仅使用 CPU 时可在 Mesa 环境运行 `LIBGL_ALWAYS_SOFTWARE=1 bash film/cover/rebuild.sh`。脚本在系统临时目录下新建独立工作目录，开头打印路径，结束时列出两张 3840 × 2160 成品的 SHA-256。工作目录保留 `cover.png`、`cover.jpg`、各面板和中间文件。可通过环境变量 `TMPDIR` 指定已有的输出父目录。字体、图形驱动和编码器版本可能影响像素或校验值。

## 三个镜头

帧号沿用原版 Prism 工程的 `short` 时间轴，仅供定位相机。封面可以单独构建，无需下载视频或预渲染的素材包。[全景生成器](../../Promo/Velocity/source/make.py)会在工作目录中生成 `sky.png`。

| 面板 | 原镜头 | 处理 | 输出 |
| --- | --- | --- | --- |
| 水墨 | 第 84 帧，和谐 HXD3D 0189 | 4K 渲染机车和山水，减轻描边对车身小字的遮盖 | [ink](ink/) → `ink/ink.png` |
| 蓝图 | 第 505 帧，上海地铁 11 号线，开往迪士尼 | 以 5760 × 3240 超采样，保留车窗线条和终点站字样 | [blue](blue/) → `blue/blue.png` |
| 漫画 | 第 131 帧，和谐号 CRH380D | 4K 重绘速度线与网点，保持原版网点间距和小字轮廓 | [comic](comic/) → `comic/comic.png` |

powered by xingzihai · [MTR-China-Trains](https://github.com/xingzihai/MTR-China-Trains)
