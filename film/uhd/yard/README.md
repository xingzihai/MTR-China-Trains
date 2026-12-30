# 七线出库  ·  第 50–65 拍

本组保留《轨变 · 万象》的 384 帧连续升降镜头。全片第 1272–1655 帧，时长 6.4 秒。仅使用本地三维工程生成无字幕底片。镜头自身有中英文站牌、车辆目的地和灯箱光效，合成时无需重复叠加站名。

## 素材和分辨率

车辆来自 MTR-China-Trains v1.2.0（fa7c97c）的 Fine/Metro、Fine/Urban 和 Fine/All/tools/photo.py。与追加包的三个分系列工程一致，读取每款车的头车和第二节几何、转向架、动态显示牌及对应纹理。主车轮换 16 款，其余六条线的列车同样使用 1.2.0 资产。保留原场景的远侧网格减面和中间车重复布置。GPU 缓存以车型和视距为键，避免将第一台车的车身图集用在其他线路。models.tsv 对车头、中间车、转向架和车身图集的实际文件记录 SHA-256，并与构建生成的原始 Metro、Urban 分系列 ZIP 比对。合并发行版的署名、材质整理和实例化步骤在此之后执行，因此表里记录的是分系列原始网格。

车库、轨道、光晕、城市远景和车辆运动沿用 Promo/Shift/source/depot.py，在 3840×2160 帧缓冲上利用 Intel EGL 渲染。4 倍多重采样，车辆纹理采用 8 倍各向异性过滤。保留原摄影机曲线、反射、行进轨距与换车时序。

站景沿用 Promo/Prism/Focus/source/yard 的场景设计。miniature4k.cpp 对每座城市的几何模型重新投影，在双层景深缓冲上每像素做 2×2 超采样，分层计算水面反光、行进视差和光照。Skia 直接在 4K 画布绘制站牌、金属框、照明和导轨光带，结尾保留柱子擦拭转场。

## 运行

在已经构建分系列模型的 MTR-China-Trains 仓库根目录运行。依赖 g++、libdeflate、Intel 核显 EGL、Python、ModernGL、NumPy、Pillow、skia-python、Noto Sans CJK Bold 和 DejaVu Sans Bold。以下命令假设 YARD 指向本目录。run.sh 沿用本机处理器 8–15 的限制，迁移硬件时按实际逻辑核编号调整。

```bash
bash "$YARD/run.sh" 12 108 227 380
bash "$YARD/run.sh"
python3 "$YARD/check.py"
```

指定帧号时按组内 0–383 取帧，默认渲染全部。已有完整 PNG 会跳过，需要改变参数重新生成时请使用独立输出目录。结果位于 frames/车型编号/000.png 到 023.png。check.py 校验模型来源、PNG 完整性、4K 尺寸和帧指纹。可将旧版完整宣传片的对照小图按从零起算的全片帧号放在 ../ref/0000.jpg 至 4655.jpg，使用 compare.py 检查代表帧，或通过 check.py 检查全部切点。两个对照程序均不参与拍摄。

powered by xingzihai
