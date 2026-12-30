# 中国列车追加包 · Precision 双版本精修

powered by xingzihai　·　[项目仓库](https://github.com/xingzihai/MTR-China-Trains)　·　[v1.3.0 免费下载](https://github.com/xingzihai/MTR-China-Trains/releases/tag/v1.3.0)

两版均提供 170 套推荐编组，其中铁路 54 套、地铁 66 套、其他城轨 50 套。共 634 个车辆定义、525 个独立车体和 5 种轨道。相同车系的不同车位有时会共用车体。编组数量不等于独立原型或车体数量。

## 选用资源包

[170 款编组与停车轨](precision-formations.md)　·　[下载互动图鉴](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.3.0/ChinaTrains-Precision.html)　·　[文件校验](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.3.0/SHA256SUMS.txt)

| 环境 | 文件 | 组车 |
| --- | --- | --- |
| MC Java 1.21.4，MTR 4.1.0-beta.2 | [`ChinaTrains-Precision-MTR4-1.21.4.zip`](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.3.0/ChinaTrains-Precision-MTR4-1.21.4.zip) | 参考包内 `FORMATIONS.tsv` 从前往后选车 |
| MC Java 1.20.1，MTR 3.2.2-hotfix-1，NTE 0.5.2 | [`ChinaTrains-Precision-MTR3-NTE-1.20.1.zip`](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.3.0/ChinaTrains-Precision-MTR3-NTE-1.20.1.zip) | 按包内 `MTR3.tsv` 选整列并设停车轨长度 |

将对应的 ZIP 原样放进实例的资源包文件夹，在游戏内停用此前的同系列资源包，再启用对应的 Precision 版。两版使用不同的加载方式，只选其中一份。旧的 626 个车辆 ID 均保留。**旧存档中已排好的 MTR 4 列车不会自动替换车厢**。要使用新增车厢，请按编组表重新选择相应车位。建议在测试线路先确认站台和停车轨长度，尤其是窄体电车。

| 编组 | MTR 4 需要留意的车位 | 两版可见座位数 |
| --- | --- | --- |
| CR400AF、CR400BF 标准八节 | 第 4 车用新增无障碍区车厢。两端各有 5 席商务座 | 各 576 |
| 700T | 03、11 车为短客室，04 车带弓，05、07 车有独立布局。06 车为 66 席商务车 | 977 |
| EMU3000 | 升弓位按 03、07、10 车布置。06 车为 1+2 排列、30 席 | 538 |
| TEMU1000、TEMU2000 | 车体次序不变，更新座位和席号 | 376、372 |

座位数来自两包成品几何统计，不改变模组模拟载客量。参考 [CR400AF 编组](https://china-emu.cn/Trains/Model/CR400AF-1/)、[CR400BF 编组](https://china-emu.cn/Trains/Model/CR400BF-1/)、[700T 车厢设施](https://www.thsrc.com.tw/ArticleContent/52ffe06e-3e38-4352-8170-93a768905dbd)和[台铁编组资料](https://www.railway.gov.tw/tra-tip-web/tip/file/54864648-80c1-4b8b-af29-b0030ee9a6fa#page=3)。无障碍设施、隔断和旋转座椅按游戏空间静态表达。共用车体上的座号方向仍有简化。

## 实车细节

[逐编组检查表](precision.tsv)　·　[同机位前后对照](precision-comparison.jpg)　·　[驾驶室文字对照](precision-cab.png)　·　[制造资料及未确定项](precision-makers.md)

* 15 款机车和动力车重做走行部，20 个定义共用 11 种规格。[HXD3D](https://www.crrcgc.cc/dl/2016-04/20/article_D801B2B30B0E487880A9ED77E479BC3B.html) 从外到内按 2.35 米和 2.00 米不等轴距建模，轮径按 1.25 米新轮。地板以上的轮冠按模组空间隐藏。
* 31 款有轨电车的实体轮架与逻辑跟踪点分开。[海珠](https://www.crrcgc.cc/zj/28_1560/28_4298/28_4605/index.html) 的四个模块各有一架。[苏州 1 号线](https://www.crrcgc.cc/pz/2014-10/10/article_4D7F9B8136564A7FB516BAE17229FFDA.html) 五个模块共三架。两版各复测 104 组可见走行部、204 排轮位。香港电车 [120](https://hkrail.net/hk/RollingStockTram/?pageid=2) 和 [128](https://hkrail.net/hk/RollingStockTram/TRAM_CLASSIC/) 调整为长 8.890 米、宽 1.981 米，沿用公共轨面、双侧门及 2 格逻辑宽度，补站台踏板。
* 66 款地铁的 185 个独立车体补入冷凝器格栅、导流板、端子和走线。65 项中间车的车顶几何由 12 种扩展到 27 种。广州 1 号线 A1 参考[运营方论文](https://files.sciengine.com/pdfs/1000-128X/03554DA321DD43A4B36F42E8697CB49D.pdf)给出的空调机组外廓。其他车型风口、配线、部分轮架和制动件按车系与可用空间近似建模。
* 27 张贴图改善玻璃、金属、烤漆和紧固件的基础色表现。两包对应图集逐字节一致。全部 634 个定义都可以在实际引用的 UV 上检出改动。无需安装光影，未实现实时反射。修正 529 个贴花区域底色，去掉 14 块重复厂牌，调整驾驶室和客室用语、席号与停运提示。
* 158 款有制造方或联合方参考资料。其余 12 款仅标注已知的研制、供货或技术信息。厂牌位置和样式仍是模型表达。39 个共用车体定义的重复车号、箱号改用车种、席别、载重和箱型等非唯一字段。没有虚构逐车编号。
* 25B、25G、25K、25T 和青藏 25T 的 32 项车辆接入动态车次与终点牌，青藏 25T 客室另接下一站。7 对曾使用相同车辆顺序的机车和客货车示例，现采用不同搭配。推荐编组是游戏展示选项，不对应特定日期的运行图。

## 操作、声效与边界

* 597 个车辆定义按车端密封圈拟合贯通道。150 款包含 824 处贯通接口。MTR 4 使用原生连接参数。NTE 只在相邻两端均允许贯通时绘制渡板和风挡。连接补件为视觉模型，无法代替游戏的碰撞和路径判定。
* 5,946 扇活动门中，536 扇改为内藏、160 扇为外挂平移、312 扇改用慢速塞拉曲线。其他 4,938 扇沿用快塞拉。时间曲线取自模组。未逐车实测开关秒数。
* 611 个定义有门楣灯。MTR 4 原生条件提供全列状态，NTE 细分左右，302 个驾驶台灯组显示全列门状态。NTE 为 281 个车辆定义的数字速度表接入实时值与驾驶模式，可在多语线路上轮播。没有给传统表盘增加模拟读数。DF11、DF11G、CRH380CL 调整雨刷或密封条，离线图鉴另调 18 款视点。制动练习和触控属于三维图库源码的网页功能。本次发布的互动图鉴提供车型查询和图片对照。
* MTR 4 使用 16 组声音配置，MTR 3 按头车为整列选择 14 组配置。机械声音由程序合成，无实车录音。磁浮和胶轮类去除钢轮接缝声。
* NTE 重用同列中重复读取的 OBJ，修正缩编时的升弓车优先级。双节车优先按整组重联，非标准奇数加长时以无驾驶室中间车补位。推荐编组受整数车距约束，纵向比例绝对偏差最高约 4.54%，两端各使用至多 0.475 格停车余量。转向架跟随车体，长短车混编和小半径曲线仍可能有错位。详见 [NTE 适配说明](../compat/mtr3/README.md)。

## 检查范围

两版使用实际模组加载类、模型解析器及 NTE 的 Rhino 脚本引擎做离线验证。全部 647 个 OBJ 通过三角面绕序、索引与显示屏遮挡检查，1,050 块铭牌通过车门扫掠检查。开门时部分普通字标仍会被门叶暂时遮住。3,400 个编组长度工况、1,536 个门灯工况和图鉴视点的 11,900 条驾驶屏采样视线均通过相应测试。图鉴为成品模型离线渲染，路线和速度示范由检查器提供。未启动玩家存档实测过弯、站台、碰撞、音量或帧率。

## 从源码重建

解压 [Precision 完整源码包](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.3.0/MTR-China-Trains-Precision-Source.zip)，在包内源码根目录运行。该附件含 `inputs` 下的原包及 `verification` 中的验证数据。GitHub 自动生成的仓库快照不含这些大文件。输入为本轮使用的 Fidelity 原包，SHA-256 为 `6e80f320b8ebb4a9a61d1228d17f1462168d2ab179cbe1fd8f079042de8989ec`。如果要从更早发布版制备这个输入，请看[上一版构建过程](identity.md)。需要 Python 3.12、NumPy、Pillow、g++ 和 OpenMP、FFmpeg 和 libvorbis、Noto Sans / Serif CJK 及 DejaVu 字体。用 Node.js 跑脚本检查。核显预览需要 EGL、ModernGL 和 glcontext。

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$PWD/Fine/All/tools:$PWD/Fine"
base=inputs/ChinaTrains-Fidelity-MTR4-1.21.4.zip
pack4=ChinaTrains-Precision-MTR4-1.21.4.zip
pack3=ChinaTrains-Precision-MTR3-NTE-1.20.1.zip
python3 Fine/All/tools/precision.py "$base" "$pack4"
python3 compat/mtr3/build.py --input "$pack4" --out "$pack3"
python3 compat/mtr3/validate.py "$pack3"
node compat/mtr3/tests/sequence.js "$pack3"
python3 Fine/All/tools/precision_geometry.py "$pack4" geometry.csv
python3 Fine/All/tools/precision_check.py "$base" "$pack4" "$pack3" fleet.tsv
python3 Fine/All/tools/precision_cr_check.py "$pack4" "$pack3"
python3 Fine/All/tools/express_seats.py "$pack4" "$pack3"
python3 Fine/All/tools/tram_bogies.py "$pack4" "$pack3"
python3 Fine/All/tools/door_lamps.py "$pack4" "$pack3" --report lamps.csv
python3 Fine/All/tools/check_sight.py "$pack4" > sight.csv
python3 Fine/All/tools/inspect_decals.py "$pack4" final.csv verification/decals.json
python3 Fine/All/tools/plate_doors.py "$pack4" final.csv
```

如本机已有可用的两套游戏依赖，可按实际实例目录设置 MTR_PROFILE 与 MC_INSTANCE，分别运行 `bash Fine/All/tools/check_mtr.sh "$pack4"` 和 `bash compat/mtr3/tests/check.sh "$pack3" cr400af gz1`。验证记录随源码附在 verification 目录中。代码使用项目 AGPL-3.0-only 许可，原创美术与其他素材分别按包内 NOTICE、CREDITS 和许可证文件执行。
