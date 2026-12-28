> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../film/README.md)。

# 逐速 · 一拍一车

24 秒精剪（`Velocity-48.mp4`） · 67.2 秒全收录（`Velocity-154.mp4`） · [逐拍回看](逐拍回看.html) · 封面（`逐速-封面.jpg`） · [车型与速度来源](车型与速度来源.tsv)

拍摄以列车前端为锚点，保持三分之四前视角。香港双层电车沿拍摄轴线略后退，让车顶也能入画。客车和货车对准车厢端部。镜头采用 MTR 中国列车追加包原始模型、贴图和离线渲染的灯光及环境，轨旁场景是为剪辑设置的虚构线路，不能用来判断游戏内性能。镜头将每一拍对应的速度换算成米每秒，按时间累计轨道位移，车窗高光、灯带和风噪随之变化。镜头剪辑切换速度时不模拟单台车辆真实加减速。

全收录版覆盖 154 款示例编组，含长度、用途、涂装和试验车型等变体。片头预闪上海磁浮。1.6 秒第一拍开始，150 BPM、每 24 帧切换一次，末车停留至片尾落版。精剪选 48 款，最末一辆留出冲刺时间。按住暂停或点选回看页的“点选定格”可查看单车。页面可在本机直接打开。

## 速度口径

拍号表逐项附公开资料，优先取对应车辆或线路可查的运营上限。机车数字只代表机车自身，整列还要考虑车辆和线路条件。车厢按对应客货车辆参数。缺少独立运行数据时取公开的设计值、同型车参数或历史值，表内另列依据。这是按不同公开口径编排的速度混剪，不能当作同一条件下的性能排名。

- 银川花博园的 25 km/h 是[观光线路速度](https://www.huawei.com/cn/huaweitech/publication/winwin/30/byd-cloud-track-convenient-and-intelligent)，云轨平台另有更高的车辆指标。
- 上海磁浮的 430 km/h 取[2019 年进博会交通指南](https://www.ciie.org/zbh/cn/19SER/TBS/QTS/TravelTips/20190823/18003.html)里的历史分时载客纪录。实际各班次速度会变。
- 部分和谐号按车型图鉴“运营速度”栏展示，例如 [CRH380A](https://www.china-emu.cn/Trains/Model/CRH380A/) 的 310。它与线路运行图上常用的速度等级可能不同。

## 配乐与配音

Sound 为本次剪辑生成原创器乐，精剪将原曲 0–1.6、27.2–35.2 和 52.8–67.2 秒按鼓点拼接，另混入随速度变化的风压与电机声。两条主片都只在第一拍前保留“坐稳咯”一句，取自原工程第 25 条曼波 AI 旁白。请在公开使用前核实[音色授权](../../film/audio.md)。纯音乐精剪（`Velocity-48-Music.mp4`）与纯音乐全收录（`Velocity-154-Music.mp4`）保留音乐、字幕和环境拟音，无曼波人声或配音署名。

## 在本地重剪

在桌面 MTR 目录内使用 Python 3.12，需安装 NumPy、SciPy、SoundFile、Pillow、ModernGL、glcontext、skia-python、PyAV、Noto Sans CJK、DejaVu、g++、OpenMP、EGL 和 FFmpeg。保留原有 Fine 文件树、Promo/source/takes/25.wav 和本目录音频。以下命令会更新同名成品，重排后需同步回看页中内嵌的索引。

```bash
export VELOCITY_TMP="$(mktemp -d)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 LP_NUM_THREADS=3
d=Promo/Velocity/source
g++ -O3 -ffast-math -march=native -std=c++17 -fopenmp -fPIC -shared "$d/speed.cpp" -o "$VELOCITY_TMP/frame.so"
for series in Rail Metro Urban; do python3 "$d/vehicle.py" "$series"; done
python3 "$d/cut.py" short all
python3 "$d/score.py"
python3 "$d/mux.py" short all
python3 "$d/poster.py"
python3 "$d/check.py" short all
```

[校验记录](source/verification.txt)含成片音轨瞬态、画面时间、各拍首尾帧和无旁白版画面一致性的检查结果。音乐原始 WAV 和私有续作数据仅作本地制作留档。
