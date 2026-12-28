> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../../film/README.md)。

# 立体像素段

`blocks.py` 把八组城市装进独立的三维方块场景。建筑、窗墙、树木、灯具、桥塔、云层均使用新建的立方体实例。城市标志是游戏化小景，画面为创意合成，未按实际站点视线、建筑比例或真实线路位置测绘。

| 版本 | 车型 | 主景 |
|---|---|---|
| 完整 | 北京亦庄 T1 | 定海园经开区玻璃办公园区、分层白色挑檐 |
| 完整 | 松江 T1 | 方塔北路的九层塔、银杏与山廓 |
| 完整 | 海珠有轨电车 | 珠江南岸的广州塔、彩色腰身与群楼 |
| 完整 | 龙华有轨电车 | 清湖一带的折面雨棚、棕榈与街区高楼 |
| 精选 | 成都 3 号线 | 熊猫大道的方块熊猫、竹丛、远山 |
| 精选 | 上海 2 号线 | 陆家嘴东方明珠和阶梯扭转塔楼 |
| 精选 | 芜湖 2 号线 | 湖岸雕塑、远处双层斜拉桥 |
| 精选 | 广州 5 号线 | 珠江城市拼景，广州圆、棕榈和双塔 |

`arcworld.py` 用 ModernGL 在 EGL 环境渲染。将立方体分面阳光、阴影贴图和大气透视叠加，同一场景从水面镜像相机第二次投影，再以离散纹波采样。近岸栏杆、灯柱和树木采用连续运镜，远岸地标按每个节拍分别构图。遮罩保留覆盖率，避免暗边。每格场景在 768 × 432 超采样后缩到原有 384 × 216 像素舞台，按 5 倍整数映射到 1080p，保留像素格边界。

`diorama.py` 沿用 Review 的 `district` 车辆深度缓存、轨道投影、晶体和速度效果，以及 `draft` 转蓝图和 Prism 的 HUD。开场与离场的近景树冠也用新建方块树的三维投影。未引用旧版的生成图或外部游戏素材。

在 MTR 工作区根目录沿用上游 Velocity 的八车 `/tmp/speed/frames/*.buf` 缓存和 Prism 依赖，运行

```sh
export PYTHONPATH=Promo/Prism/Focus/source:Promo/Prism/source:/tmp/xzpromo/rail:/tmp/xzpromo/deps:Promo/Velocity/source:Promo/Shift/source:Promo/Prism/Review/source:Promo/Prism/Atlas/source
export OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=1 THREADS=1
python3 Promo/Prism/Focus/source/pixel/diorama.py test
python3 Promo/Prism/Focus/source/pixel/diorama.py
```

输出目录为 `/tmp/pfocus/pixel` 。两条无声片段各 96 帧、每秒 60 帧，后续由总装环节叠加站名、合并音乐和其余片段。
