> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../film/README.md)。

# 国铁宣传片的三个跟拍镜头

| 文件 | 逐帧镜头 | 编组中实际可见的前部车型 |
|---|---|---|
| cr400af.mp4 | 城市高架，低视点由车头至车侧 | 复兴号 CR400AF |
| hxd3d.mp4 | 秋日田野，从侧前方下降至轨面附近 | HXD3D，YZ25G、RZ25G、CA25G |
| cr400bf.mp4 | 河上高架，航拍拉升 | 复兴号 CR400BF |

离线渲染使用 Fine/Rail 的模型与贴图、Fine/assets/textures/env.jpg 中的 CC0 环境贴图。三维摄像机、车体运动、反射、阴影、景深方向的运动模糊及环境布景用于宣传片。它们不能代表游戏内的实时光影效果。为减少后方不可见部分的计算量，每组仅生成图鉴推荐编组的前五辆车。

每个镜头是 4 秒 96 帧的无声 BT.709 H.264 片段。CRF 13，1920 × 1080，24 fps。首镜镜头脚本保留在 stable.py，motion.py 会自动调用。

## 重现

在有 Fine/Rail、Fine/assets 的工作区根目录下运行。需要 Python 3、NumPy、Pillow、ModernGL、glcontext、OpenGL 3.3 EGL、FFmpeg 和 ffprobe。输出会写入脚本所在目录，同名视频会被覆盖。

```bash
dir=Promo/source/clips/rail
for train in cr400af hxd3d cr400bf
do
    python3 -B "$dir/motion.py" "$train" 1920 4 movie
done
python3 -B "$dir/validate.py" "$dir"/{cr400af,hxd3d,cr400bf}.mp4
```

只想导出试帧时，将命令末尾的 `1920 4 movie` 改为 `896 4 0,48,95`。
