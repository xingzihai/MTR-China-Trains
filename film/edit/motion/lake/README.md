# 镜桥后半段的岸景跟拍

原镜头从桥侧低位绕回车头，尾段的水平回摇会盖过远岸建筑的视差。新镜头保留近景列车、轨道和桥灯的原始运动，让远岸使用每拍第 12 帧的水平朝向与视场角，继续跟随原俯仰角、横滚角和相机高度。建筑与镜像建筑共用同一台远岸摄影机，在 60 fps 下按 100 ÷ 216 米每帧的轨道位移推进。不同距离的楼体和灯塔会产生不同的横向速度。

在 MTR 项目根目录使用原 Focus 的 Python 和 EGL 环境，运行本目录的 `shore_motion.py`。依赖 `Promo/Prism/Focus/source/lake`、`Promo/Prism/source/mirror.py` 与编译好的 Fine 模型和材质。默认输出 sh11、bj19、ss4g 三个独立无字幕镜头，也可在命令行给出需要渲染的车辆 ID。每个镜头为 1920×1080、60 fps、24 帧、BT.709。

在仓库根目录执行 `python3 film/edit/motion/lake/check.py --plates ./media/plates` 可通过 OpenCV 和 FFmpeg 测量复剪包里三个镜头的位移。另加 `--previous 旧版成片.mp4` 可与原版比较。脚本将画面缩到宽 640 像素，在车头左侧的岸景区域匹配相邻帧的特征点，报告逐帧的横移中位数。正值表示景物向右，符合列车朝左行进的跟拍方向。初次输出见 `flow.txt`。

powered by xingzihai
