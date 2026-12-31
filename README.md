# MTR China Trains · 中国列车追加包

**资源包 v1.4.0 Emblems · 车徽与字形校正版**　·　170 款编组　·　634 个车辆定义　·　5 种轨道外观

从复兴号、25G 客车到地铁、有轨电车和磁浮，MTR 3 与 MTR 4 均收录全部 170 款编组。**官方发布永久免费**，无需付费入群或购买激活码。powered by xingzihai

[爱发电自愿支持](https://afdian.com/a/xingzihai) · 资源包和更新永久免费

**原生 4K60 宣传片**　[P1《轨变 · 万象》原创音乐版](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-170-Emblems-4K60-DV-HDR10-ALAC.mp4)　·　[P2《普通MTR》](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/MTR-China-Trains-170-P2-PutongMTR-4K60-DV-HDR10-ALAC.mp4)　·　[按车型查两版出场时间](film/ranking.md)　·　[影片制作源码](film/README.md)　·　[最新发布 v1.4.2](https://github.com/xingzihai/MTR-China-Trains/releases/tag/v1.4.2)

## 按游戏版本下载

| 完整资源包 | Minecraft Java · Fabric | 必装模组 | 车厂设置 |
| --- | --- | --- | --- |
| **[下载 MTR 4 · 395 MiB](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.0/ChinaTrains-Emblems-MTR4-1.21.4.zip)** | 1.21.4 | MTR 4.1.0-beta.2 | [逐节选车](docs/precision-formations.md) |
| **[下载 MTR 3 + NTE · 396 MiB](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.0/ChinaTrains-Emblems-MTR3-NTE-1.20.1.zip)** | 1.20.1 | MTR 3.2.2-hotfix-1 和 [NTE 0.5.2](https://github.com/zbx1425/mtr-nte) | [整列选车与停车轨](compat/mtr3/README.md) |

**[下载互动图鉴 · HTML](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.0/ChinaTrains-Emblems.html)**　·　[双版本源码、构建输入与图鉴工具](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.0/MTR-China-Trains-Emblems-Source.zip)　·　[文件校验](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.0/SHA256SUMS.txt)　·　[资源包发布页](https://github.com/xingzihai/MTR-China-Trains/releases/tag/v1.4.0)　·　[历史版本](https://github.com/xingzihai/MTR-China-Trains/releases)

图鉴是独立的 HTML 文件。保存到本地后用浏览器打开，搜索车型、城市或制造单位，查看每款车的模型对照、车厢顺序与停车轨长度。图片来自资源包中的模型。实拍与官方图稿的出处见[逐车资料表](Fine/detail/mark_sources.tsv)。

[![下载图鉴，查看车头、车侧和编组](docs/emblems-gallery.jpg)](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.0/ChinaTrains-Emblems.html)

## v1.4.0 更新了什么

对照实车资料复核了全部 **170 款**。其中 **164 款** 有可见改动，涉及标志与相关涂装的有 163 款，涉及题字、字标或静态车号的有 127 款。两项有重叠。

- **地铁**　分开核对车头徽标与车侧企业标识。53 款更新了车侧标准字，42 款重绘了静态车号。实车没有正面标志的车型，按资料去掉多余图案。
- **国铁与高铁**　按实拍提取或描摹「复兴号」「和谐号」「跨越」等字样，调整路徽、机车型号字与客车小下标。
- **其他城轨**　调整有轨电车、单轨、磁浮等车型的标记和字形。车载动态行先、速度和站名仍由 MTR 或 NTE 刷新。

部分车型参考同线、同批次车辆。25G、25K、北京西郊线、成都蓉 2 号线、黄石有轨电车 1 号线、成都双流空铁试验线本轮维持原样。可按车型代号查阅[逐车改动与待考证项](Fine/detail/lettering.tsv)、[运营商标志说明](Fine/detail/OPERATOR_MARKS.md)和[字形来源](Fine/detail/LETTERING.md)。

## 安装与升级

1. 按上表准备对应实例和模组。在「选项 → 资源包 → 打开资源包文件夹」中放入一份完整 ZIP，保留压缩格式。源码 ZIP 和 HTML 图鉴无需放进游戏。
2. 停用同系列的旧包、分包和自选包，按实例版本只启用带有「**Precision 车徽与字标校正版**」字样的资源包。v1.2.0 自选工具不适用于本版。
3. 在铁路仪表板进入车厂，按[编组与停车轨表](docs/precision-formations.md)设置车辆。首次使用建议在测试线路确认站台、车门及轨道位置。

### MTR 4 逐节选车

选中停车轨并编辑车辆，按车位顺序逐节添加。例如 CR400AF 的第 02、07 车使用相同的二等座车厢，第 04 车选带无障碍区的专用车厢。可下载[包含名称与车辆 ID 的完整清单](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.0/ChinaTrains-Emblems-MTR4-1.21.4.tsv)，包内也附有 `FORMATIONS.tsv`。

从 v1.3.0 升级时，634 个车辆 ID 与推荐编组顺序不变，可以保留已有配置。从更早的版本升级时，如需使用 v1.3.0 新增的 8 个车厢定义，请按表调整 CR400AF、CR400BF、700T 和 EMU3000 的对应车位。

### MTR 3 + NTE 整列选车

选择名称以「[中国]」开头的车型。停车轨有效长度决定节数，8 节 CR400AF 建议 209 格，9 节 HXD3D 牵引 25G 建议 226 格。[下载全部停车轨长度](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.0/ChinaTrains-Emblems-MTR3-NTE-1.20.1.tsv)，包内也附有 `MTR3.tsv`。详见[安装与操作指南](compat/mtr3/README.md)。

## 继承自 v1.3.0 的车体与客室细节

- **客室**　CR400AF、CR400BF 标准八节编组各有 576 个可见座位，头尾各设 5 席商务座。700T 第 6 车调整为 66 席，EMU3000 第 6 车改为 1+2 排列。模型座位数不改变游戏模拟载客量。
- **车身和走行部**　细化 66 款地铁的车顶设备，重做 15 款机车及动力车、31 款有轨电车的轮架。调整 27 张图集上的车漆、玻璃和金属表现，修正 529 处贴花底色。部分车型按车系近似建模。
- **行车细节**　调整 1,008 扇门的动作与安装位置，25 系客车增加动态行先牌。两版使用分车型合成的机械声。MTR 4 使用原生贯通道和全列门灯条件，NTE 新增动态渡板、左右门灯和部分驾驶台的实时速度显示。

[查看同机位对照大图](docs/precision-comparison.jpg)　·　[驾驶室文字对照](docs/precision-cab.png)　·　[逐编组检查表](docs/precision.tsv)　·　[实车资料与建模边界](docs/precision.md)

[![精修前后同机位对照，含贯通道、客室、机车轮架、地铁车顶、车号底色和有轨电车](docs/precision-comparison.jpg)](docs/precision-comparison.jpg)

## 收录内容

系列链接可查看早期车型长图。精修版外观和编组以[本版图鉴](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.0/ChinaTrains-Emblems.html)为准。

| 系列 | 示例编组 | 车辆条目 | 部分代表 |
| --- | ---: | ---: | --- |
| [铁路、高铁与货运](docs/fleet-rail.jpg) | 54 | 234 | 复兴号、和谐号、700T、普悠玛号、HXD3D、25 系客车和货车 |
| [地铁、捷运与市域列车](docs/fleet-metro.jpg) | 66 | 249 | 北京 1 号线、上海 14 号线、成都 3 号线、香港观塘线、台北 C381、桃园机场捷运 |
| [轻轨、单轨、磁浮与其他城轨](docs/fleet-urban.jpg) | 50 | 151 | 广州海珠电车、高雄环状轻轨、香港叮叮车、重庆单轨、武汉空轨、上海磁浮 |
| **合计** | **170** | **634** | 另含 5 种轨道外观 |

示例编组包括长度、用途与涂装变体，部分编组共用机车或车厢。全部列车使用 MTR 的 TRAIN 模式。窄轨和胶轮结构按游戏尺寸简化，部分无人驾驶车型也可手动操作。特殊轨道外观包括嵌入式槽轨、跨座式梁、悬挂式箱梁、中低速 F 轨和高速长定子梁。

| 复兴号客室 | 北京地铁客室 | 700T 驾驶室 |
| --- | --- | --- |
| ![复兴号客室的行李架铭牌](docs/interior-cr400af.jpg) | ![北京地铁窗上饰板](docs/interior-bj1.jpg) | ![700T 驾驶台](docs/plate-tw700t.jpg) |

列车驾驶室和车厢内可找到作者署名与仓库地址。[CR400AF 驾驶台](docs/plate-cr400af.jpg)　·　[香港电车驾驶台](docs/plate-hkt.jpg)　·　[C381 客室](docs/interior-tp381.jpg)　·　[文湖线端墙](docs/interior-tpbr.jpg)

## 一张速度榜，两版宣传片

[![水墨机车、蓝图地铁与漫画高铁，点击进入两版制作工程](film/cover.jpg)](film/README.md)

从银川云轨的 25 km/h 到上海磁浮的历史运营速度 430 km/h，170 款编组共用[一张速度榜](film/ranking.md)。点片名下载原片，按车型查表可以看到 P1 和 P2 各自的出场时间。

| 4K60 完整版 | 时长 | 看点 | 工程与下载 |
| --- | ---: | --- | --- |
| [P1《轨变 · 万象》](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-170-Emblems-4K60-DV-HDR10-ALAC.mp4) | 1:17.60 | 原创音乐，每 24 帧换一款车 | [源码](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.1/MTR-China-Trains-Emblems-OriginalScore-4K60-v1.4.1-Source.zip) · [分镜](film/emblems/records/coverage.tsv) · [v1.4.1](https://github.com/xingzihai/MTR-China-Trains/releases/tag/v1.4.1) |
| [P2《普通MTR》](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/MTR-China-Trains-170-P2-PutongMTR-4K60-DV-HDR10-ALAC.mp4) | 1:56.73 | 《普通DISCO》伴奏精修，车门、汽笛和风压接过鼓点 | [源码](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/MTR-China-Trains-P2-PutongMTR-v1.4.2-Source.zip) · [分镜](film/disco/records/coverage.tsv) · [v1.4.2](https://github.com/xingzihai/MTR-China-Trains/releases/tag/v1.4.2) |

**P2 推荐从 00:44 听起。** 成都地铁 3 号线车门打开，右侧镜头带你看进车厢。01:05 切入蓝图剖面，01:31 两车并行，01:44 复兴号掠过站台，声音短暂停顿后切到磁浮。

两版都用 v1.4.0 车徽校正版模型离线渲染，游戏内效果随光影和设置变化。[P1 工程](film/emblems/README.md)保留 4,656 帧的原剪辑。[P2 工程](film/disco/README.md)按新节拍重新生成 7,004 帧，保留 22 个章节。查看 [P2 分镜图](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/MTR-China-Trains-170-P2-PutongMTR-4K60-Storyboard.jpg)、[混音方法](film/disco/audio/README.md)与[文件校验](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.2/SHA256SUMS.txt)。

- **播放 4K**　3840 × 2160，60 帧/秒，HEVC Main 10，杜比视界 Profile 8.1 兼容 HDR10，ALAC 24 位 48 kHz 双声道无损音轨。建议下载后用支持 HEVC 和 ALAC 的播放器打开。
- **旧版与放映室**　[v1.2.1 原生 4K 版](https://github.com/xingzihai/MTR-China-Trains/releases/tag/v1.2.1)提供 P1 使用的原声。[v1.1.1 的 1080p 版](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-170-Music.mp4)使用当时的模型。与[离线放映室](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Player.html)放在同一目录，可按车型或车站定位。
- **看制作**　[从四拍蓝图转场开始](film/handbook.md#先做一个四拍样片)，再看 [41 个跟拍镜头](film/edit/motion/README.md)怎样让近轨和远景按车速后退，以及[双线竞速的 96 帧运镜](film/edit/camera/README.md)怎样衔接下一个车头。
- **动手复剪**　[下载 1080p 复剪工程](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Edit.zip)，按[逐拍表和 XML 时间线说明](film/edit/README.md)调整顺序。更多内容见[单镜头渲染](film/render/README.md)、[配乐与拟音](film/audio.md)和[封面渲染源码](film/cover/README.md)。
- **保存封面**　[4K JPG](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Cover-4K.jpg)　·　[4K 无损 PNG](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Cover-4K.png)　·　[封面配套源码](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Source.zip)

## 构建与反馈

[下载带构建输入的源码包](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.0/MTR-China-Trains-Emblems-Source.zip)　·　[重建与检查步骤](docs/emblems.md#重建)　·　[反馈问题](https://github.com/xingzihai/MTR-China-Trains/issues)

MTR 4 原生加载器离线解析全部 634 个车辆定义，MTR 3 + NTE 离线加载全部 170 款编组。3,400 个编组长度工况和 1,536 个门灯工况通过测试。游戏存档内的急弯、乘降、联机、帧率和光影兼容性尚待实测。[查看双版本验证范围](docs/emblems.md#复核)。反馈时请注明 Minecraft、MTR 和 NTE 版本、车型及复现步骤。

## 免费声明与许可

这是分项授权的项目。**程序代码开源，原创美术资源限非商业使用。**

- **程序代码**采用 [GNU AGPL v3 only](Fine/All/LICENSES/AGPL-3.0-only.txt)。这份强著佐权许可允许商业使用。分发适用的修改版时应按许可提供相应源码。若修改后的程序支持通过网络远程交互，还须按第 13 条向相应用户提供获取对应源码的机会。
- **原创美术、影音与文档**采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans)。在作者有权许可的范围内可非商业分享和改编，第三方材料及生成素材详见[视频工程说明](film/README.md)。合理署名并注明来源、许可及改动情况，分享改编作品须遵守相同方式共享条款。购买本包不会使购买者获得额外的商业授权。
- **第三方内容**按其原条款使用。P2 所用[《普通DISCO》伴奏](https://www.bilibili.com/video/BV1vW411G71B/)的词曲与录音权利归相应权利人，项目许可不涵盖这些权利。[贴图原素材](Fine/assets/textures/SOURCES.md)保留 CC0 许可。列车名称、标志、商标和字形的相关权利归其权利人。[车徽](Fine/detail/OPERATOR_MARKS.md)与[题字](Fine/detail/LETTERING.md)所附的其他许可和署名要求继续适用。本项目由社区独立制作，与游戏、模组和铁路运营方无官方隶属关系。

建议署名为 [MTR China Trains · powered by xingzihai](https://github.com/xingzihai/MTR-China-Trains)，并附 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 链接。详见[许可范围](LICENSE)和[包内免费声明](Fine/All/NOTICE.txt)。

如果发现疑似倒卖，请在 Issues 提交公开链接和已遮去个人信息的截图。
