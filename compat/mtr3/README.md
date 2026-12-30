# 中国列车追加包 · MTR 3 + NTE 兼容版

powered by xingzihai　·　[项目仓库](https://github.com/xingzihai/MTR-China-Trains)　·　官方发布免费

## v1.3.0 Precision

**[下载 MTR 3 + NTE 完整版](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.3.0/ChinaTrains-Precision-MTR3-NTE-1.20.1.zip)**　·　[停车轨长度表](../../docs/precision-formations.md)　·　[下载 TSV](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.3.0/ChinaTrains-Precision-MTR3-NTE-1.20.1.tsv)　·　[互动图鉴](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.3.0/ChinaTrains-Precision.html)　·　[完整源码](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.3.0/MTR-China-Trains-Precision-Source.zip)

这一版提供 170 个推荐编组。两版共用 MTR 4 成品中的车体、内饰、贴图、车门类型和编组顺序。634 个车辆定义里包含同车系的不同车厢，车型总数仍为 170。本版保留原有 626 个车辆 ID，新增 8 个独立车厢定义。

| 项目 | MTR 3 + NTE | MTR 4 |
| --- | --- | --- |
| 资源包 | `ChinaTrains-Precision-MTR3-NTE-1.20.1.zip` | `ChinaTrains-Precision-MTR4-1.21.4.zip` |
| 目标环境 | MC Java 1.20.1、Fabric、MTR 3.2.2-hotfix-1、NTE 0.5.2 | MC Java 1.21.4、MTR 4.1.0-beta.2 |
| 组车方式 | 在车厂选整列，停车轨长度决定节数。按包内 `MTR3.tsv` 铺轨 | 按包内 `FORMATIONS.tsv` 的顺序逐车组合 |
| 车距和转向架 | 整格车距，脚本按车长拟合，转向架跟随车体 | 逐节长度和原生转向架挂点 |
| 贯通道 | 根据相邻车厢的端部尺寸和姿态绘制渡板与风挡 | 使用原生贯通道参数 |
| 动态显示 | NTE 读取列车速度、手动模式、线路和车门侧别 | 由 MTR 原生信息屏和灯组条件控制，车门提示沿用原生联动 |

### 安装与发车

1. 准备 Minecraft Java 1.20.1、Fabric、MTR 3.2.2-hotfix-1 和 [Nemo’s Transit Expansion 0.5.2](https://github.com/zbx1425/mtr-nte)。资源包不含模组。
2. 在「选项 → 资源包 → 打开资源包文件夹」中放入 `ChinaTrains-Precision-MTR3-NTE-1.20.1.zip`，保留压缩格式。停用旧版和自选包，只启用「实车精修版 Precision · MTR 3 + NTE」。v1.2.0 的 MTR 4 自选工具不适用于此包。
3. 在铁路仪表板的车厂中选择停车轨，查找「[中国]」开头的整列车型。首次加载高精度模型可能需要等待。建议先在独立测试世界试车，按表核对车厢节数和车门侧别。
4. 有轨电车、单轨、空轨和磁浮可用 NTE 刷子选择轨道外观。手持刷子，按住 Shift 右击轨道节点。选不到时先检查 NTE 的 3D 轨道渲染设置。

| 编组 | 节数 | 停车轨建议有效长度 |
| --- | ---: | ---: |
| 香港港岛电车 | 1 | 10 格 |
| 武汉光谷空轨 | 2 | 25 格 |
| 复兴号 CR400AF | 8 | 209 格 |
| HXD3D 牵引 25G | 9 | 226 格 |

### 在 MTR 3 中体验

- **停车轨**　优先使用推荐节数。缩编时保留双端驾驶车，位置允许时保留升弓车。双节重联机车优先保留 B 节。四款原型只有两节的列车加长时先拼完整车组，奇数长度需要的中间车由车体非驾驶端旋转拼接而成，仅供非标准编组展示。单节车仍使用原车，长编列车强制缩到一节时只显示首车。
- **车门与驾驶台**　内藏门沿车身滑动，两种塞拉门采用不同开启曲线。门楣灯跟随本节开放侧，驾驶台提示灯汇总全列开门状态。有匹配表盘的驾驶台显示速度和 `MAN` / `AUTO`，由游戏的列车状态更新。气压等印刷仪表用于展示，开关、乘降、碰撞及驾驶操作仍由 MTR 处理。
- **站名与线路**　显示内容来自存档的路线数据，站名用 `|` 隔开时每 4.5 秒轮换。优先读取独立线路编号，缺失时尝试从线路名提取短编号。缺少终点资料时显示运行状态。
- **运行声音**　按头车动力类型选择整列音效。声音由程序合成，同类列车共享声库，未逐车实录。
- **运行边界**　整格车距会带来比例误差。脚本允许两端各使用至多 0.475 格停车余量，并根据相邻车辆的朝向和坡度修正模型姿态。逻辑车位仍由 MTR 3 决定。极小半径弯道、急变坡和长短车混编仍可能出现车体或站台错位。离线检查覆盖资源、脚本和模型装载，游戏内乘降、联机及帧率仍需实测。

### 从 Precision 的 MTR 4 成品构建

先准备完整的项目源码、Python 3.12、NumPy、Pillow 和上表中的 MTR 4 包。下例假定 ZIP 与源码目录相邻，在源码根目录执行。选车可在构建命令末尾加 `--keys cr400af hxd3d gz1 whsky`，并另取输出文件名。构建会输出 ZIP、编组表和 SHA-256 校验文件。

```bash
python3 compat/mtr3/build.py --input ../ChinaTrains-Precision-MTR4-1.21.4.zip --out ../ChinaTrains-Precision-MTR3-NTE-1.20.1.zip
python3 compat/mtr3/validate.py ../ChinaTrains-Precision-MTR3-NTE-1.20.1.zip
```

安装 Node.js 后可做编组和显示回归检查。最后一条命令另需已启动过一次的上述 Fabric 实例及 JDK 21 或更新版本。用 `MC_INSTANCE` 和 `MC_LIBRARIES` 指定实例和游戏库目录。测试脚本使用实际 NTE OBJ 解码器和 Rhino，模拟线路、车辆姿态与 GPU 上传。

```bash
node compat/mtr3/tests/sequence.js ../ChinaTrains-Precision-MTR3-NTE-1.20.1.zip
cat compat/mtr3/display.js compat/mtr3/tests/display_cases.js | node
bash compat/mtr3/tests/check.sh ../ChinaTrains-Precision-MTR3-NTE-1.20.1.zip
```

[双版本验证与已知限制](../../docs/precision.md)　·　[旧版 Beta 1 说明](https://github.com/xingzihai/MTR-China-Trains/blob/mtr3-v1.2.1-beta.1/compat/mtr3/README.md)　·　[项目许可](../../LICENSE)
