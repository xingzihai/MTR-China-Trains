# 银幕段 4K 无字底片

处理 170 款完整版第 1–4、6–10 拍。第 5 拍高雄环状轻轨见相邻的 silver 目录。本目录把历史九拍的局部时间保持在 0 至 215 帧，合片时由主时间线插入高雄段。

从 v1.2.0 的 Fine/Urban、图鉴、Velocity 和 Prism 原始源码生成。需要 G++、ModernGL、EGL、Skia、NumPy、Pillow、libdeflate 和 FFmpeg。使用适配脚本相邻的 coast/mesh.py 与 ink/fastpng.py。旧版 Velocity 程序绘制的天空贴图放在 MTR-China-Trains 的同级 Promo/Velocity/source/sky.png，或通过 MTR_SKY 指向该文件。如从源码恢复，可在独立目录运行 Promo/Velocity/source/make.py。

将 MTR_ROOT 设为仓库路径，在本目录执行下列命令。run.sh 以单线程执行，核显渲染要求 Intel EGL，系统软件渲染会被拒绝。

```bash
taskset -c 8-15 nice -n 14 bash run.sh
taskset -c 8-15 nice -n 14 python3 verify.py
```

车辆按 3840 × 2160、4× MSAA、4096² 日光阴影、8× 各向异性纹理过滤输出。原始三层几何建筑以 4608 × 1640 的环境缓冲、每像素四次采样分别计算，保留景深相关位移、反光和相机角度。银盐颗粒、卷片齿孔、染色套印和灼光在 UHD 像素上重算，模型玻璃反射与印刷色阶采用平滑过渡。每拍以 frames/图鉴编号/000.png 至 023.png 输出 RGB，叠字、HDR 制作与混音由主程序完成。
