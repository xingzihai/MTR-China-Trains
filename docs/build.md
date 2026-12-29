# 从源码构建 v1.2.0

[项目首页](../README.md)　·　[交付校验](validation.md)　·　[编组清单](formations.md)

只生成游戏追加包，完成第一节即可。自选包和离线图鉴都使用这次构建的完整 ZIP 及各系列的中间文件。以下命令在仓库根目录执行。

## 生成游戏包

参考环境为 Ubuntu 24.04、Python 3.12 和 g++ 13。构建脚本会在临时目录编译 C++17 工具，烘焙曲面时使用 OpenMP。Debian 或 Ubuntu 可安装以下依赖。车身文字使用系统字体，藏文排版还需要 Pillow 支持 RAQM。

```bash
sudo apt install python3-venv g++ fonts-noto-cjk fonts-noto-core fonts-dejavu-core fonts-dejavu-extra
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -c "from PIL import features; print('RAQM', features.check('raqm'))"
export OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B build.py
sha256sum -c ChinaTrains-All-MTR4-1.21.4.zip.sha256
```

`requirements.txt` 包含 NumPy、Pillow、fontTools 和 mapbox-earcut。生成游戏包无需安装 Minecraft、MTR 或图形驱动。构建会依次在 `Fine/Rail`、`Fine/Metro` 和 `Fine/Urban` 生成分包、车型目录和材质，再合并索引、添加署名、复用重复部件，写入根目录的 **ChinaTrains-All-MTR4-1.21.4.zip**。将这个 ZIP 原样放进游戏资源包目录。字体版本、图像库或压缩库不同，重建结果的校验值可能与发布文件不同。

如果只改了合并工具，可保留三份完整分包和对应目录，单独运行 `python -B Fine/All/tools/build.py`。车型清单发生变化时，用 `python -B formations.py` 更新 `docs/formations.md`。图标源文件为 `Fine/All/tools/icon.svg`，仓库已含 PNG，改图时可另装 CairoSVG 后运行 `python -m cairosvg Fine/All/tools/icon.svg -o Fine/All/pack.png`，再重新合并。

## 自选编组

先列出编组代号，再选择需要的车型。脚本会带上对应车厢、共用贴图、特殊轨道及许可文件。输出 ZIP 已存在时请换一个文件名。

```bash
python -B Fine/All/tools/select_pack.py
python -B Fine/All/tools/select_pack.py cr400af hxd3d bj1 cq3 --output my-trains.zip
python -B Fine/All/tools/select_pack.py --page MTR-China-Trains-Select.html
```

最后一行单独生成浏览器选车工具。用现代浏览器打开 HTML，选择生成该页面时所用的完整 ZIP。页面会在本机分块校验文件，重新构建后需同步更新 HTML。游戏中只启用完整包或一份自选包，避免相同车辆 ID 重复加载。

## 模型与兼容性检查

保留第一节的中间文件，在同一个 Python 环境中运行。检查使用 Python 断言，请勿加 `-O`。

```bash
python -B Fine/All/tools/build.py --check
python -B Fine/All/tools/check_fleet.py
python -B Fine/All/tools/audit.py --report fleet.csv
```

- `--check` 重新计算合并内容，检查 ZIP 成员、资源引用及已有校验文件。
- `check_fleet.py` 展开 MTR 的重复部件，与分包比对几何、法线及贴图位置，检查 170 款编组的铭牌和驾驶视线。旧入口 `check_additions.py` 也执行这项全车队检查。
- `audit.py` 检查三角面、显示屏朝向和遮挡，按模型导出统计。需要核对旧车存档所用的 ID、车长、碰撞范围、门区和轨道时，可在这条命令后追加 `--previous "$previous"`，旧包路径见下文。

### 用 MTR 原生解析器复查

另需 JDK 21 和启动过的 Fabric 1.21.4 实例，实例中应有 `mods/MTR-fabric-4.1.0-beta.2+1.21.4.jar`。把示例路径换成包含同名版本 JSON、`.fabric` 和 `mods` 的实例目录。第二条检查命令仅适用于上文生成的自选包。

```bash
export MTR_PROFILE="$HOME/.minecraft/versions/your-instance"
export MTR_CHECK_HEAP=5g MTR_CHECK_CPUS=2
bash Fine/All/tools/check_mtr.sh ChinaTrains-All-MTR4-1.21.4.zip
bash Fine/All/tools/check_mtr.sh my-trains.zip --subset
```

这两个变量设置检查进程的 Java 堆上限和可用处理器数，不会修改游戏设置。脚本在临时目录编译检查工具，一次加载整个索引，验证车辆、轨道、车灯、门区、地板和贴图。音效只核对内置配置路径。帧率、联机同步和光影效果仍需在游戏中验证。

## 可选的离线图鉴

完整图鉴含同机位新旧对照。请下载 [v1.1.1 原版游戏 ZIP](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/ChinaTrains-All-MTR4-1.21.4.zip)，单独存放，避免与新包同名覆盖。下例假设旧包放在 `$HOME/Downloads/v1.1.1/`。程序会核对旧包的 SHA-256。

在有 Intel 核显的 Linux 桌面上，安装支持 EGL 和 OpenGL 4.3 计算着色器的显卡驱动，并确保当前用户能访问渲染设备。以下示例把整组进程限制在三个逻辑核内并调低优先级，沿用第一节的线程限制。先运行 `taskset -pc $$` 查看可用核心，按本机情况替换 `0-2`。

```bash
previous="$HOME/Downloads/v1.1.1/ChinaTrains-All-MTR4-1.21.4.zip"
python -m pip install moderngl glcontext
export EGL_PLATFORM=surfaceless MTR_RAY_BATCH=49152 MTR_GPU_REST=0.21
nice -n 16 taskset -c 0-2 python -B gallery.py --backend gpu --previous "$previous" --resume
```

检查日志中的 `OpenGL compute` 设备名，确认使用预期的 GPU。`--backend gpu` 遇到软件渲染器会停止。CPU 仍负责准备场景和构建加速结构。调小 `MTR_RAY_BATCH` 或调大 `MTR_GPU_REST` 可以给桌面合成留出更多空隙。`--resume` 复用校验通过的外观图批次，其他步骤会重跑。

默认输出 `MTR-China-Trains-Gallery.zip` 和 `MTR-China-Trains-Select.html`。完整解压图鉴后用支持 WebGL 2 的浏览器打开 `Fine/列车总览.html`。仅更新三维模型数据和自选工具时可运行 `python -B gallery.py --steps web selector`，无需旧包或 EGL。安装 Node.js 后还可用 `node tests/practice.mjs` 检查网页练习的制动、停车与车门联锁。

## 复查发布图与自选包

完成所有外观图后，执行 `python -B Fine/All/tools/contact_sheets.py` 生成三个系列的完整外观长图。运行完图鉴的 `compare` 步骤后，使用 `python -B Fine/All/tools/showcase.py --comparisons Fine` 可以重新生成首页对照图和铭牌特写。保留图鉴与游戏包在默认路径时，以下命令可在本机 Chromium 中分别导出单编组和混合自选包，逐项核对资源，再用上文的 MTR 实例检查车门和轨道。输出目录必须是新目录。

```bash
python -m pip install playwright
python -m playwright install chromium
python -B tests/selector.py --keep sample-packs
bash Fine/All/tools/check_mtr.sh sample-packs/single.zip --subset
bash Fine/All/tools/check_mtr.sh sample-packs/mixed.zip --subset
```
