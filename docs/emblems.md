# 中国列车追加包 · 车徽与字形校正版

[v1.4.0 下载与校验](https://github.com/xingzihai/MTR-China-Trains/releases/tag/v1.4.0)　·　[逐车改动](../Fine/detail/lettering.tsv)　·　[图鉴生成器](../Fine/All/tools/emblems_gallery/README.md)

以 v1.3.0 Precision 的 MTR 4 资源包为输入，保留 170 个编组和 634 个车辆定义。后续按同一份改动生成 MTR 3 + NTE 版本。无需联网读取商标或照片，全程不向游戏实例写入文件。

## 重建

源码归档的 inputs 目录内保留了本次使用的原始输入。直接从仓库重建时，请使用 [v1.3.0 的完整 MTR 4 发行包](https://github.com/xingzihai/MTR-China-Trains/releases/tag/v1.3.0) 并将其路径作为第一个参数传入。输入文件的 SHA-256 应为 `b1b5cf523cf1a61459ea1883dc05a427b98393038ee413a057358d931ca0452f`。请保留 ZIP 内的目录、文件名和原始字节。

运行环境为 Linux、Bash、Python 3.11 或以上、Info-ZIP 的 zip 命令、Cairo、Noto CJK 和 DejaVu 系列字体。除 requirements.txt 外还需要 CairoSVG。源包使用已处理的透明字模、矢量轮廓和数字区块，不依赖网络字体。原始渲染环境使用 Pillow 12.3.0、NumPy 2.5.4 与 CairoSVG 2.9.1。字体文件版本、FreeType 和图像库会影响中间图块的像素校验。

```bash
python3 -m pip install -r requirements.txt CairoSVG
bash Fine/All/tools/rebuild_emblems.sh inputs/ChinaTrains-Precision-MTR4-1.21.4.zip out
```

输出的两个可安装 ZIP 位于 out 根目录。out/intermediate 只供重建使用，其中的包还没有应用最后的字形修订。运行脚本会验证本版的贴图区块、模型几何、NTE 资源依赖和输出校验值。若字模输入校验失败，应核对上游文件和字库版本。强行套用其他版本的贴图坐标可能覆盖车窗、门灯或行先牌。

## 修改依据

- `Fine/detail/mark_sources.tsv` 为实车和标志图样的来源。每个车型的本次修改及仍待考证的字形见 `Fine/detail/lettering.tsv`。
- `Fine/All/tools/emblems.py` 先定位原几何与贴图，将原来的错误车标面片替换为按曲面细分的轮廓。车头与车侧使用独立依据，无正面徽标的车辆不强行添加。地铁车头原始面片索引及摘要见 `Fine/detail/nose_targets.json`。官方图形的处理结果在 `Fine/detail/nose_art`。已编译的轮廓在 `Fine/detail/nose_vectors.json`。按需运行 `nose_art.py` 重新生成轮廓，需额外安装 OpenCV 和 mapbox-earcut。
- `Fine/All/tools/lettering.py` 将企业标准字、车次号牌、书法题字及专用数字叠加至车徽修订包。各组输入在同级 metro_lettering、metro_digits、rail_type 和 urban_type 目录。metro_digits/vectors 保存 42 套字形参考，numbers.json 对应实际装车的 43 处图块。实拍分辨率有限时只取能够辨认的笔画，部分数字参照同批次造型补绘。MTR 3 转换在全部图文和实例修改完成后进行。
- 静态标记和动态显示独立处理。保留原来的车站、线路、行先和速度更新。动态屏由 MTR 或 NTE 绘制，未替换游戏全局字体。
- 查看 `Fine/detail/OPERATOR_MARKS.md`、`Fine/detail/LETTERING.md`、各子目录中的来源说明和原包署名。第三方商标、字形、照片和单独授权的衍生素材保留各自权利及条款。代码沿用 AGPL-3.0-only。核查册中的实拍资料仅供本地核对，未打入游戏包或源码归档。

## 复核

发行包与 v1.3.0 的 170 条编组顺序及 634 个车辆 ID 一致。[逐车画面差异](emblems-changes.tsv)按相同机位检查车头和侧面。任一颜色通道变化超过 12 级即计为变化像素，164 款有变化。25G、25K、成都蓉 2 号线、北京西郊线、黄石有轨电车 1 号线和成都双流空铁试验线保持原样。

| 离线检查 | 结果 |
| --- | --- |
| MTR 4.1.0-beta.2 | 634 个车辆定义、5 种轨道、43 张贴图读入成功。647 个 OBJ 共 13,001,602 个三角面，未检测到退化或反向三角面 |
| MTR 3.2.2-hotfix-1 + NTE 0.5.2 | 170 款编组、3,400 次长度工况、1,536 次门灯状态检查通过 |
| [两版地铁车头回读](emblems-metro.csv) | 66 款中 62 款的静态区域逐像素相同，其余 4 款的最大单通道差为 4 级，满量程为 255。另核对了 43 处号码贴图 |

车头比较区域为模型高度 0.75 至 2.70 米，车窗上方动态屏不计入静态结果。MTR 与 NTE 的动态内容和游戏运行表现可能不同。未在游戏世界测试乘降、联机及帧率。

### 实车还原范围

部分车型仅有同线同批的照片。例如上海 14 号线用 14001 参考标志，保留模型 14017 的编号。东莞旧版组合字缺少清晰依据，保留原字形。北京 2 号线的门窗划分、部分复兴号 BF 和 CRH380CL 的侧标与门窗关系、部分机车侧面号码仍有差异。字形处理和运营商图样的署名分别见[字形说明](../Fine/detail/LETTERING.md)和[车徽说明](../Fine/detail/OPERATOR_MARKS.md)。

### 复核命令

`Fine/All/tools/inspect_noses.py`、`metro_views.py` 和 `inspect_units.py` 从包中直接读取 OBJ、实际贴图和实例变换，使用 ModernGL、glcontext 和硬件 EGL 驱动。运行时可通过 taskset 绑定最多三个可用逻辑核。复核用的正交视图没有模拟完整的游戏运行时、光影包或线路调度。

```bash
tools=Fine/All/tools
v4=out/ChinaTrains-Emblems-MTR4-1.21.4.zip
v3=out/ChinaTrains-Emblems-MTR3-NTE-1.20.1.zip
python3 "$tools/inspect_noses.py" "$v4" out/front4
python3 "$tools/inspect_noses.py" "$v3" out/front3 --compare out/front4
python3 "$tools/check_emblem_pair.py" "$v4" "$v3" out/front4 out/front3 out/face-check.csv
```

审校册构建程序在 `Fine/All/tools/proofbook`。源码归档内 audit 目录包含核查记录，可结合另备的本地对照图、模型渲染图使用。完整实拍审校册单独存放。
