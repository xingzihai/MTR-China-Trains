# 片头及片尾 · 170 款

更新片头、封面与桌面沙盘落版的收录总数。公开剪辑沿用无旁白片头、仓库地址与署名。封面使用无旁白片头第 9 帧的绘制结果，帧号从 0 开始。图中数字表示追加包总数。

在桌面 MTR 工作目录运行，依赖前期工程的环境及合成缓存。

```bash
export PYTHONPATH=Promo/Prism/source:/tmp/xzpromo/rail:/tmp/xzpromo/deps:Promo/Velocity/source:Promo/Shift/source:Promo/Prism/Review/source
export THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=1
python3 -B Promo/Prism/Island/source/ends/rebuild.py
```

使用原有的 /tmp/prism-firstwatch/ignite/lamp*.buf、/tmp/shift/launch.mp4 和 /tmp/prism/table/end.mp4 画面。合成脚本借用 ignite.py 的片头效果及 prism.py 的沙盘字幕，只替换编组总数。原版 /tmp/prism-firstwatch/ignite 中的无旁白片头与 /tmp/prism/segments/table.mp4 用于复制无需更新的帧组及解码对照。输出目录为 /tmp/isle/ends，封面在 [影片目录](../../../../../film/cover.jpg)。命令末尾加 check 可单独复核。

| 文件 | 帧数 | 逐像素不变的区间 |
| --- | ---: | --- |
| intro.mp4 | 96 | 72–95 |
| intro-music.mp4 | 96 | 67–95 |
| table.mp4 | 384 | 0–191 |

各片段 H.264、1080p60，BT.709，时基 1/60000，不含声音。逐帧检查呈现顺序与时间戳，直接复用的帧逐一核对三个颜色平面。其余帧在文字区域外每隔 4 个像素采样，比较重编码前后亮度，详见[检查结果](check.txt)。
