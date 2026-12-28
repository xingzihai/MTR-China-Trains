> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../film/README.md)。

# 方块沿线 · 本地制作说明

本目录保存布景、三维渲染、合成、回读和网页源码。沿用 [Prism](../../README.md) 工程的车辆、摄影机、速度与拍号，背景由方块几何重建。各组保留原有的时长与画幅，包括分屏和风格转场。蓝图和磁浮沿用上版原有的工程线稿和三维镜头。两种声音直接从 [Atlas 成片](../../Atlas/README.md) 的对应 MP4 复制 AAC 数据。

## 依赖

从桌面 MTR 工作目录执行。工程依赖本机 Fine 模型和纹理、Promo 早期工程与 /tmp/speed、/tmp/shift、/tmp/prism、/tmp/prism-firstwatch 的模型及镜头缓存。蓝图、磁浮继续使用 /tmp/patlas/reels 内的四个相应带字片段，前灯片头取自 /tmp/prism-firstwatch/ignite，最后的桌面镜头取自 /tmp/prism/segments/table.mp4。重新制作前需要保留这些依赖，临时目录清理后需从早期工程生成。直接播放无需上述缓存。

本次使用 Python、C++、OpenGL、FFmpeg、PyAV 和项目已有的 Skia、Pillow、NumPy、SciPy 环境。测试网页另外使用 Playwright 和 Chromium。

```bash
export PYTHONPATH=Promo/Prism/Focus/source:Promo/Prism/source:/tmp/xzpromo/rail:/tmp/xzpromo/deps:Promo/Velocity/source:Promo/Shift/source:Promo/Prism/Review/source:Promo/Prism/Atlas/source
export OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=2 OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=1 THREADS=1
k=Promo/Prism/Focus/source
```

## 按镜头重建

各组的 README 说明如何导出无声组片。输出至 /tmp/pfocus/组名/all.mp4 或 short.mp4，统一 1920 × 1080、60p、BT.709、H.264，视频时基 1/60000。

| 全版拍号 | 分组与方法 |
| --- | --- |
| 1–25 | [银幕](silver/README.md) · [街景](street/README.md) |
| 26–45 | [像素](pixel/README.md) · [四季](pass/README.md) · [穿楼翻梁](cross/README.md) |
| 46–77 | [出库](yard/README.md) · [站厅与会车](platform/README.md) |
| 78–101 | [雨夜](monsoon/README.md) · [夜桥](lake/README.md) · [原蓝图](../../Atlas/source/trace/说明.md) |
| 102–133 | [工业与城轨](freightplus/README.md) · [木窗与水墨](ink/README.md) · [黄昏](sunset/README.md) |
| 134–154 | [双线竞速](dash/README.md) · [磁浮跟拍](../../Review/source/fly.py) |

## 完成组片后

post.py 负责加沿线角标，内嵌站牌和已带字的旧镜头直接复制。conform.py 可在各组仍在陆续输出时运行，检查有效帧数后再标记完成。若全部组片已到位则只需运行以下命令。master.py 使用流复制合片，输出目录为本层的上级目录。verify.py 逐帧读取无旁白版并生成选帧图，同时核对配音版的片头与主体、章节、时间戳、角标和原音轨。

```bash
python3 "$k/linebook.py"
python3 "$k/post.py"
python3 "$k/master.py"
python3 "$k/verify.py" > "$k/verification.txt"
python3 "$k/guide.py"
python3 "$k/comparison.py"
python3 "$k/player_test.py" "$k/../沿线放映室.html" > "$k/player-test.txt"
python3 "$k/compare_test.py" "$k/../背景对照.html" > "$k/compare-test.txt"
(cd "$k/.." && sha256sum Focus-*.mp4 > SHA256SUMS.txt)
```

成片输出与桌面开源追加包分开存放。以上命令只用于本地制作。
