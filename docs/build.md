# 从源码生成追加包

[返回项目首页](../README.md)

本仓库提供三个系列的模型生成器、材质原素材、追加包生成器及校验工具。源码树不带 Minecraft、MTR 模组、字体文件或编译产物。生成游戏包不依赖图鉴、视频工具或可选的驾驶台扩展。公开的[视频制作工程](../film/README.md)可使用此处构建出的模型。

## 构建成品

参考环境为 Linux、Python 3.12、NumPy、Pillow。安装系统字体 Noto CJK、Noto Serif Tibetan、DejaVu Sans 和 DejaVu Sans Condensed，藏文排版使用支持 RAQM 的 Pillow。在 Debian 或 Ubuntu 上可使用 fonts-noto-cjk、fonts-noto-core、fonts-dejavu-core、fonts-dejavu-extra。请在仓库根目录运行。

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -B build.py
```

程序依次生成 Rail、Metro 和 Urban 的中间包，最后将三个索引合并、添加署名铭牌和许可文本，并写入根目录的 `ChinaTrains-All-MTR4-1.21.4.zip` 与同名的 `.sha256` 校验文件。分包、展开文件和图集在 `Fine/<系列>/` 下。重建会更新相应产物。字体版本、图像库和压缩库可能使自行生成的 ZIP 与发布文件的校验值不同。

如已完成三个系列的生成，可用下列命令单独重建合集，检查其内容，再导出编组清单。

```bash
python -B Fine/All/tools/build.py
python -B Fine/All/tools/build.py --check
python -B Fine/All/tools/check_additions.py
python -B formations.py
```

`check_additions.py` 使用三个分包及其编组清单，比对新增 16 款的成品网格、署名贴图和驾驶视线。要和 154 款旧版核对，可为 `build.py --check` 追加 `--previous /path/to/old.zip`。

`Fine/All/tools/icon.svg` 是资源包图标的矢量源文件，已包含生成好的 PNG。如需换图，可另装 CairoSVG 后执行 `python -m cairosvg Fine/All/tools/icon.svg -o Fine/All/pack.png`，再重新打包。使用本项目的署名和仓库地址时，请避免造成修改版由原作者发布的误解。

## 使用 MTR 离线检查

另需 JDK 21+ 和已启动过的 Fabric 1.21.4 实例，其中装有 MTR 4.1.0-beta.2。脚本按实例名读取对应的 JSON、Fabric 映射客户端和游戏依赖。将路径换为本机该版本实例目录。

```bash
export MTR_PROFILE="/path/to/.minecraft/versions/your-instance"
bash Fine/All/tools/check_mtr.sh ChinaTrains-All-MTR4-1.21.4.zip
```

该工具使用临时编译目录，加载一次合并索引，检查车辆、轨道、门区、地板和贴图。音效仅检查 MTR 内置配置路径。检查通过不代表已验证游戏内性能、联机同步或每种光影的兼容性。
