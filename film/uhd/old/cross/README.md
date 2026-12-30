# 穿楼翻梁 4K 渲染
在 MTR-China-Trains 仓库根目录运行。输入为 v1.2.0 的 Fine/Metro 和 Fine/Urban 散装模型、相应图鉴及 Promo/Prism/Focus/source/cross 原脚本，另需 film/edit/170.tsv。验证图沿用桌面工程原位置的 ../Promo/Prism/SpeedRank/MTR-China-Trains-170-Music.mp4。需要装有 ModernGL、glcontext、NumPy、Pillow 和 PyAV 的 Python，并能用 EGL 访问 Intel GPU。执行前将 X 设为本目录绝对路径并确保 Python 依赖可导入。

```sh
bash "$X/run.sh"                 # 李子坝试拍，保存为 cq2-preview.png
bash "$X/run.sh" --render        # 8 拍 × 24 帧，已有 PNG 续跑
taskset -c 8-15 nice -n 14 python3 "$X/verify.py"
taskset -c 8-15 nice -n 14 python3 "$X/check.py"
```

全段文件位于 frames/车型编号/000.png … 023.png，均为正向 3840 × 2160 RGB，未叠印字幕。依次供第 40、42 至 48 拍使用，台中绿线第 41 拍来自另一机位。车身、车窗与模型 LED 从 Fine 中的相应系列选取，沿用原镜头的透视、弧光、雾效、站内浮雕、色彩、镜头光晕和运动时间。保留归一化的相机投影，改用 UHD 离屏渲染、4 倍多重采样及 8 倍各向异性纹理采样。check.py 比对各镜头第 12 帧，在 compare.jpg 左侧放原片、右侧放无字 4K 底片的缩略图。
