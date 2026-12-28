> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../film/README.md)。

# 沿线版的本地制作工程

本目录包含 14 张新绘环境图集、场景渲染、合成、配乐剪辑和放映室生成脚本。继承[万象原工程](../../README.md)和[城市追速工程](../../Review/审片与修改.md)的几何模型、字体、音效与原始镜头，运行环境及所需依赖见原工程。保留 Fine、Promo 目录的相对位置。此目录并非独立构建包。

工程在桌面 MTR 工作目录中运行。依赖此前的 /tmp/speed、/tmp/shift、/tmp/prism、/tmp/prism-firstwatch 镜头及模型缓存。分组文件默认写入 /tmp/patlas。若系统清理了临时目录，需要重建对应缓存并重新设置 Python 库路径。

```bash
export PYTHONPATH=Promo/Prism/source:/tmp/xzpromo/rail:/tmp/xzpromo/deps:Promo/Velocity/source:Promo/Shift/source:Promo/Prism/Review/source
export OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=2 OMP_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE THREADS=1
a=Promo/Prism/Atlas/source
```

各段的镜头设计和场景重渲方法在各自子目录。像素段运行 pixel/diorama.py，会使用原有车辆缓冲与新图集。双车追越段运行 dash/sprint.py all 和 dash/sprint.py short，会单独输出两段不含磁浮的 H.264 素材。货运先构建 freight，随后构建 freightplus。渲染阶段实际采用了按段并行的方式，避免在低内存主机同时开启多个三维渲染进程。

## 完成各段后

以下命令会更新本版同名产物。先使用 legato/render.sh 生成母带。合成时会复用上版磁浮、片头和沙盘的原始片段，最后再检查 AAC 编码器对瞬态的影响。首次合成使用的轮轨局部补偿由 finish_sound.py 记录，若已补偿则跳过。封面为无旁白精剪第 10 帧。没有在空缓存下完整重跑全部场景。

```bash
bash "$a/legato/render.sh"
python3 "$a/linebook.py"
python3 "$a/post.py"
python3 "$a/deliver_atlas.py"
python3 "$a/finish_sound.py"
python3 "$a/inspect_film.py" > "$a/verification.txt"
python3 "$a/guide_atlas.py"
python3 "$a/stills_atlas.py"
python3 "$a/player_test.py" "$a/../沿线放映室.html" > "$a/player-test.txt"
(cd "$a/.." && sha256sum Atlas-*.mp4 > SHA256SUMS.txt)
```

用于网页交互测试的 Python 环境还要有 Playwright 和 Chromium。播放器本身为本地 HTML，浏览和搜索不需要后台服务。
