> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../film/README.md)。

# 城市轨道三维镜头

在包含 Fine/Urban 和 Fine/assets 的 MTR 工作区根目录运行。环境需有 Python 3、Pillow、NumPy、FFmpeg（libx264）与 EGL（OpenGL 3.3）。本文件夹的 py 目录可选。生成器按需加载同级的 Python 依赖，也可直接从虚拟环境加载。

```bash
python3 -m pip install moderngl==5.13.0 glcontext==3.3.0
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
for key in cq2 smt hkt; do
    python3 -Bu Promo/source/clips/urban/render.py "$key"
done
```

在车型参数之后加上 test 可仅生成 0、47、95 帧的 JPG 样照。脚本与输出视频位于同一目录，重新执行会覆盖同名文件。所有片段均为 1280 × 720、24 fps、96 帧、4 秒、H.264 CRF 13、无声、无字幕。

- cq2 采用重庆轨道交通 2 号线单轨列车，在李子坝标牌前由穿楼出站逐渐切为仰视。
- smt 采用上海磁浮列车，镜头从河面高架旁的俯视跟拍进入低机位。
- hkt 采用香港电车 120 号双层车，在街道中从侧面转向车头。

镜头通过追加包的 OBJ 网格、原车纹理图集、轨道与图鉴中的程序化三维城市模型离线渲染。光影使用多重采样、方向光阴影、环境反射和距离雾。城市是示意性场景，车速与场景尺度为分镜调节，视频不代表实际游戏运行画面。环境反射使用工作区内 Fine/assets/textures/env.jpg，来源为 Andreas Mischok（Poly Haven）发布的 Canary Wharf 全景，采用 CC0 1.0 授权。详情见 Fine/assets/textures/ENV.md。
