# 中国列车追加包 · 实车精修版

本地开发版，覆盖 170 款编组。下面两份 ZIP 各自独立，按游戏版本选一份。请先停用同系列旧包，避免同名车辆和同路径贴图互相覆盖。将所选 ZIP 保持压缩放进对应实例的资源包目录，启用带有「实车精修版」字样的包。

| 游戏与模组 | 完整资源包 |
| --- | --- |
| Minecraft Java 1.21.4、MTR 4.1.0-beta.2 | ChinaTrains-Fidelity-MTR4-1.21.4.zip |
| Minecraft Java 1.20.1、MTR 3.2.2-hotfix-1、NTE 0.5.2 | ChinaTrains-Fidelity-MTR3-NTE-1.20.1.zip |

MTR 3 需要安装 NTE，详见[适配说明及已知差异](../compat/mtr3/README.md)。两版保留各自的车门、线路、操作和显示逻辑。

[下载逐编组复查表](fidelity.tsv)。表中用中文名称列出每款编组的厂别、标识面数和新旧遮挡情况。编组内按车体去重，共用的客车会出现在不同编组，不能把所有行相加当作全包总数。厂名仅对应本车型，不向前后挂车延伸。

## 车身和内饰复查

![上版和本版的同机位对照，直接从成品模型渲染](identity-comparison.jpg)

- 700T 的车侧标志移出车门开口，深圳 11 号线商务车的运营标与席别分开。大连、三亚、天水的部分车辆把铭牌移到通风格栅上方的实心面板，25B 的铭牌避开底部管线。CRH2E 两款卧车调整车侧标记位置。
- SS8 侧窗下方的车号避开窗框，印字底色随米色漆带变化。调整 HXD1、HXD1D 等车号与壳体的间隙。CR300BF 车头沿用连续印刷的完整车号，CR400AF-B、BF-A、BF-B 保留原有一等座字样。
- 广州海珠有轨电车的红色徽标以有厚度的曲面贴合前围，留出检修盖接缝。北京西郊线、长春 54 路、港铁等车的车号牌和标识更贴近车身。港铁 M-Train 和 Q-Train 的共用部件改用运营标志，避免把驾驶车编号印在中间车上。
- EMU800、EMU900、台北 C301、C381、高雄、哈尔滨、长春合计 7 处固定信息改成安全提醒、车型或运营方，不再和动态站名冲突。清除了 EMU800、EMU900 的重复门槛面和两款老式有轨电车重复的受电弓横杆面，共 352 个三角形。
- 在 26 张图集上为 319 块印刷区域重新分配像素，保留边缘延展区，减少小字模糊和相邻颜色渗入。其余区域保留原图集坐标，各图集宽高均不超过 4096 像素。按实际安装面比例修正标志拉伸。

[车头和车尾两侧的 CR300BF 车号](identity-cr300bf.jpg)由原尺寸模型分别渲染。另附[固定显示屏的贴图对照](identity-displays.png)，左边为上一版，右边为本版。为了读清小字，图中按贴图尺寸展示，实际车内的显示比例由安装面决定。

## 车标、厂牌和资料依据

![车侧及车头标志与金属铭牌近景](identity-preview.jpg)

- 共 626 条车辆定义、517 个独立车体模型。每款都有铭牌。压边、六角紧固件与侧壁来自立体网格，配合拉丝底纹、独立编号和项目署名。1,003 个源安装位随重复部件展开为 1,048 处可检查的铭牌。
- 对照原始发布包，本版有 122 款编组使用新增的图形标记，15 款使用新增的纯文字标记。图形包括铁路路徽、运营标、车型系列与制造方标志。并非每款都新增了独立运营商图案。
- 157 款有生产企业或联合制造方资料。中车、原南车、原北车分开处理。CR200J 动力车和客车分别标注株机和浦镇。合作制造的车型按资料列出厂名。不能由牵引机车推断整列客车的制造厂。
- 暂不指定统一厂别的 13 款为 HXD3、25G、25K、25T、25B、青藏 25T、C70、P70、NX70、X70、GQ70、大连 3001、长春 54 路复古专列。保留车号或车型信息，不填未经确认的出厂年月和认证编号。
- [逐编组核对表](identity.tsv)中的 vehicles 是本车型独立车体数。graphic 与 type 表示新图形、纯字标覆盖的车体数，plate 与 maker 分别表示有精修铭牌、有制造方名称的车体数。原本已有的标记不计入新增覆盖。图形包括路徽、车型、运营商或制造方标记，列之间有重叠。
- 核对记录包括[铁路车型](rail-marks.md)、[地铁运营标志](metro-marks.md)、[其他城轨运营标志](urban-marks.md)和[地铁与其他城轨的制造批次](builders.md)。批次资料只能确认部分信息。图形独立简化绘制，部分标志为单色，题字采用近似字体。铭牌排版、署名栏和部分安装位置为适应模型而调整。不能据此认定每节车的生产线、铭牌原文或尺寸。
- 标志和企业名称的权利归相应权利人。项目未获运营或制造单位背书。参考网站的实拍照片和矢量文件未收入资源包。原软件与创作素材沿用[项目许可](../LICENSE)。

## 从原包复现

使用 Python 3.12、Pillow、NumPy，系统需有 Noto Sans / Serif CJK 和 DejaVu Sans Condensed 字体。在源码根目录执行，输入为[项目发布页](https://github.com/xingzihai/MTR-China-Trains/releases)原版 ChinaTrains-All-MTR4-1.21.4.zip，SHA-256 为 `7a4eea42b79311fac8f241ebd59885d4d4826f8dd722ac7340a53bddb2482cb3`。源码压缩包附带三套图鉴的 catalog.js。

```bash
base=ChinaTrains-All-MTR4-1.21.4.zip
four=ChinaTrains-Fidelity-MTR4-1.21.4.zip
three=ChinaTrains-Fidelity-MTR3-NTE-1.20.1.zip
python3 Fine/All/tools/identity.py "$base" "$four"
python3 compat/mtr3/build.py --input "$four" --out "$three"
python3 Fine/All/tools/identity_check.py "$base" "$four" "$three"
python3 Fine/All/tools/check_print_uv.py "$base" "$four"
python3 Fine/All/tools/audit.py "$four" --report geometry.csv
python3 Fine/All/tools/inspect_decals.py "$four" panels.csv verification/more2.json
python3 Fine/All/tools/plate_doors.py "$four" panels.csv
python3 compat/mtr3/validate.py "$three"
python3 Fine/All/tools/fidelity_report.py "$four" "$three" verification fidelity.tsv
```

原包由 SHA-256 锁定。[安装坐标和 UV 表](../Fine/detail/identity_tiles.json)中的矩形为左上、右下像素边界，车体坐标以米为单位。原模型或图集调整后要重新核对零件组、UV 和安装面。复查清单 more2.json 含图集扩展后的坐标和额外车号。没有验证附件时，用 `python3 Fine/All/tools/inspect_decals.py "$four" panels.csv Fine/detail/identity_tiles.json "$base"` 检查核心标志及厂牌。

本机模组测试分别用 Fine/All/tools/check_mtr.sh 与 compat/mtr3/tests/check.sh。预览使用 ModernGL、glcontext 和 EGL。运行 `python3 Fine/All/tools/identity_view.py "$four" preview.jpg` 或 `python3 Fine/All/tools/fidelity_view.py "$previous" "$four" comparison.jpg`，其中 previous 指上一版 Livery 的 MTR 4 ZIP。

## 复查结果

| 离线检查 | 对照结果 |
| --- | --- |
| 相同规则检查 4,218 处标识面，包含车号和铭牌 | 上版关门时有 30 处被遮挡，本版 0 处。没有发现文字镜像 |
| 1,048 块铭牌与 517 个独立车体上的 4,582 扇活动门 | 按门扇每个三角形从起点到终点扫过的包围盒检查，未发现与铭牌正面及金属边框重叠 |
| 车门全开时的可见性 | 铭牌被挡从 10 处降至 0 处。车号、运营标等其余固定印刷面仍有 274 处至少一个采样点被滑开的门扇暂时挡住 |
| 585 个车辆及走行部模型的贴图迁移 | 3,270 个迁移三角面中没有不完整的贴图迁移 |
| 590 个 OBJ、11,954,770 个源三角形 | 未检出退化三角形、反向法线和受检动态显示遮挡 |

## 如何看检查结果

几何检查覆盖 590 个 OBJ，检查退化三角形、反向法线和动态显示被挡。贴图检查逐面比对新旧 UV，防止共用贴图只迁移一角。跨版本比对 27 张车体图集。预览使用核显离线渲染，未对模型画面后期修图。

在门扇关闭和完全打开时，对清单中的每块矩形印刷面分别采样 35 点，沿车侧或车头方向计算遮挡。对照表 oldfinal.csv 和 final.csv 的 cid 为实际车体，key 为贴图最初登记的车型，重复使用的图案可能与 cid 不同。closed 和 open 表示受遮挡的采样点数，upright 为 1 表示方向正确。unsupported 表示采样点后方 14 毫米内未遇到实体表面，曲面、饰板与凸出标牌需结合模型判断。玻璃不算遮挡，完全开门时滑出的外门可能正常挡住固定侧墙上的字样。

MTR 4 本机模组离线解析了 626 条车辆定义、5 种轨道和 43 张贴图。MTR 3 和 NTE 使用模拟列车状态与渲染接口，逐一检查 170 款编组的正反向、左右门、离线状态和资源释放。采样和离线测试无法替代在 Minecraft 世界中逐车实测。

### 加载测试的内存条件

本机将全部 626 条车辆定义一次性交给 MTR 4 的离线检查器。使用 `-Xmx3500m` 的试验遇到 Java 堆内存不足，按项目检查器默认值 `-Xmx5g` 进行完整验证。此处只记录检查器的 Java 堆上限。游戏还需加载世界、其他模组和资源包，所需内存会随环境变化。没有据此推算游戏的最低配置或实机帧率。
