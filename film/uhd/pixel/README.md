# 像素四城 · 第 28–31 拍

本段使用 v1.2.0 的 Fine/Urban 模型。从原位跟车的机位拍摄北京亦庄 T1、上海松江 T1、广州海珠有轨电车 1 号线、深圳龙华有轨电车 1 路。每拍有 24 帧，四段合计 96 帧，影片中的帧号从 744 到 839，首帧计为 0。

在原仓库根目录用 Python 3、Pillow、NumPy、ModernGL、EGL 和 libdeflate 运行。最新车辆资产与 gallery/catalog.js 需已构建。依赖工作目录的 old/coast/mesh.py 与 old/ink/fastpng.py，也支持与像素段目录并列的 coast 和 ink。工作进程绑定本机 CPU 8–15，核显渲染使用 Intel EGL。

```bash
bash "$UHD/pixel/run.sh"
python3 "$UHD/pixel/verify.py"
```

渲染时，coast/mesh.py 读取每列车完整编组的车辆和材质，以 3840×2160、4 倍多重采样、4096² 阴影图和 8 倍各向异性过滤输出固定机位的车体及材质缓冲。车辆列表和源文件校验分别见 models.tsv 和 sources.sha256。

pixel.py 使用 Focus/source/pixel 的三维建筑及原相机逐帧投射直视场景和倒影，两个目标都是 3840×2160。原版 384×216 逻辑美术格负责配色和几何像素节奏，palette.frag 在每格 10×10 个实际片元上采样原生车窗、灯屏和场景材质，逐点控制颜色、窗内反射、光面、像素晶格和描线。星芒、晶体、速度线和前景树冠沿用原动画时序。最终帧不含 HUD，交由母版 4K 图层统一合成。

验证入口会逐帧读取 RGB 帧、检查完整性和重复帧。若提供 ref 下的参考缩略图，会附加中心画面的亮度相关性比较。原片未参与任一底片的绘制。修改车辆、镜头或贴图后，请将本目录中的脚本移到同结构的空目录并重新运行，以便重新生成缓存。

powered by xingzihai
