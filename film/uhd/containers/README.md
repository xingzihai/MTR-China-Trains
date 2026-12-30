# 港口俯拍 4K 复现

本组负责第 120 拍 NX70 和第 124 拍 X70，共 48 帧 3840 × 2160 RGB PNG。第 120 拍保留开头红箱遮幅和擦镜。第 124 拍保留从俯视至平视的起重机下穿运镜。源场景按原工程 120 km/h 计算列车位置，轨旁灯、接触网、龙门吊、建筑、道路和轨道均按相机重新投影。

在 MTR-China-Trains v1.2.0 仓库根目录执行以下命令。所需工具包括 Python 3、ModernGL、Skia、NumPy、Pillow、libdeflate、g++ 和支持 EGL 的 Intel 核显。请按本机线程拓扑适配 run.sh 里的 8–15 逻辑核编号。下例中 UHD 指向本渲染增量的根目录。

```bash
bash "$UHD/containers/run.sh"
python3 "$UHD/containers/verify.py"
python3 "$UHD/containers/trackcheck.py"
```

- 车型来自 Fine/Rail/gallery/catalog.js 及 Fine/Rail/pack 的原生 MTR 资源。Fine/Rail/tools/preview.py 调用 Fine/All/tools/photo.py 的 train 装配车体、转向架和纹理。遵循原场景的先导平车机位，NX70 使用 cn_nx70 × 2 和 cn_nx70_empty，X70 使用 cn_x70 × 4。两列车体网格分别为 103078 和 134960 个三角面，对应原始 4096 × 3968 贴图。
- 渲染程序从 Promo/Shift/source/freight.py 逐帧构建港口，使用原版 dolly 曲线的局部帧 240–263 和 384–407。核显原生 4K 4×MSAA，启用 8× 各向异性采样。钢制箱体使用金属着色，关闭乘客列车专用的车窗色相猜测，保留原瓦楞与字样纹理。
- Promo/Prism/Focus/source/freightplus/render.py 的 port 负责场景光晕。原版玻璃冲击和脉冲变焦由 Promo/Prism/source/prism.py、glass.cpp 在 4K 下计算。数值坐标映射、运动轨迹、灯晕半径与原镜头保持一致。HUD 和 HDR 调色由外层合成。
- 原版只在 verify.py 中作为构图对照。若相邻 ref 文件夹不存在，验证器仍会检查 48 张 PNG 文件的尺寸、读取完整性和唯一性。trackcheck.py 需要 Python OpenCV，以 film/edit/motion/track.py 中的窗口测量连续帧内轨旁背景方向。

powered by xingzihai
