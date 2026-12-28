> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../film/README.md)。

# 试驾镜头复现

在本工作目录运行。原始资源读取自桌面 MTR/Fine 下 Rail 和 Metro 的三维看车页面。所有画面均为离线练习，不连接游戏，不表示实际线路景观或真实车型性能。

1. 所需工具包含 Python Playwright 和 Chromium、Pillow、moderngl / glcontext、Mesa EGL、FFmpeg。
2. 执行 `python3 -Bu states.py run cruise tunnel brake`，导出原线路几何、控制状态、相机和网页界面。每步以 1/24 秒调用原版 stepRun，设定镜头起始位置、速度和真实操作命令。界面增加操作瞬间的按键高亮。
3. 执行 `SAMP=4 ./go run cruise brake tunnel`。重用页面的 GL 着色器、列车几何、材质、仪表、灯光和线路，按其绘制顺序用 EGL 逐帧绘制。GLSL 只适配版本声明和精度限定。4 倍 MSAA，1600×900，24 帧每秒，H.264 CRF 14。页面文字和仪表控制栏由 Chromium 逐帧截取。
4. 执行 `python3 verify.py cruise brake tunnel` 检查编码、帧数、时间、亮度与帧间变化。各镜头子目录会生成 12 帧缩略图 sheet.jpg。

| 文件 | 时长 | 展示 |
| ---- | ---- | ---- |
| cruise.mp4 | 4 秒 | CR400AF 操纵台特写，P4 加到 P7，抬头望向钢桁架桥 |
| brake.mp4 | 6 秒 | 北京地铁 1 号线 SFM04，B5 制动、停稳、4.33 秒按下开门；可见完整网页控制栏 |
| tunnel.mp4 | 4 秒 | 上海地铁 14 号线 14A01，从隧道驶入站台并施加 B5 制动 |
