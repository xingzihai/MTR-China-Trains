# 连续跟拍 · 170 款完整版

[96 帧轨迹与第 97 帧衔接点](all-rig.tsv)　·　[跟拍脚本](rig.py)　·　[复剪包](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Edit.zip)

第 149 至 152 拍依次为 CR300BF、CRH5A、CRH2E-2121 和 700T，每拍 24 帧。第 153 拍接回 CR300AF 的原始素材。复剪包里的 `plates/race170.mp4` 是这四拍的无字幕底片，可直接使用，无需重新渲染。

## 运镜设计

将原先的 72 帧运镜平滑延展至 96 帧，保持起点和终点的变化率。主车前 72 帧以 250 km/h 行进，最后 24 帧以 300 km/h 行进。邻线列车全程以 310 km/h 行进。左营的双塔和湖岸以立体几何布置在双线桥旁。

表中 `z` 是主线纵向位置，`gap` 是邻线车头相对主线的纵向距离。机位及目标点用相对于主车的坐标表示，长度单位为米，视场角和横滚角单位为度。帧号从 0 开始，表中第 96 号帧只用于核对与下一拍的接点。

## 从源码重新渲染

请使用同一版本的完整仓库，进入仓库根目录。需要支持 EGL 和 OpenGL 3.3 的 Linux 环境、带 OpenMP 的 g++、带 libx264 的 FFmpeg，以及仓库 `docs/build.md` 中列出的字体。以下命令只构建国铁系列，已有 `Fine/Rail/pack` 和 `Fine/Rail/gallery/catalog.js` 的用户可跳过模型构建。

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r film/render/requirements.txt scipy
(cd Fine/Rail && python -B tools/build.py)
python -B film/edit/camera/rig.py all
```

脚本从仓库的 `Promo` 目录加载场景和摄影机代码，在临时目录中编译 `comic.cpp` 与 `surge.cpp`，完成后自动清理。默认输出到脚本同级的 `rushes` 目录，可设置环境变量 `MATCH_SHOTS` 更换输出目录。再次运行会覆盖同名文件。

输出包括 1920 × 1080、60 fps、时长 1.6 秒的无声底片 `all.mp4`、每拍一张的预览图和轨迹表。用以下命令核对默认输出中的轨迹和帧数，预期为 96 帧。图形驱动或编码器版本会影响最终画面和文件校验值。

```bash
cd film/edit/camera
cmp all-rig.tsv rushes/all-rig.tsv
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames rushes/all.mp4
```

powered by xingzihai
