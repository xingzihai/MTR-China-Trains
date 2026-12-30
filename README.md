# MTR China Trains · 中国列车追加包

**170 款示例编组**　·　**626 个车辆条目**　·　**5 种轨道外观**

从复兴号和 25G 客车到地铁、有轨电车和磁浮，两个版本都收录 170 款编组。官方版本永久免费，无需付费入群或购买激活码。powered by xingzihai

## 按游戏版本下载

| 资源包 | Minecraft Java · Fabric | 必装模组 | 使用说明 |
| --- | --- | --- | --- |
| **[下载 MTR 4 完整版](https://github.com/xingzihai/MTR-China-Trains/releases/latest/download/ChinaTrains-All-MTR4-1.21.4.zip)** | 1.21.4 | MTR 4.1.0-beta.2 | [逐节编组清单](docs/formations.md) |
| **[下载 MTR 3 + NTE 兼容版 · Beta 1](https://github.com/xingzihai/MTR-China-Trains/releases/download/mtr3-v1.2.1-beta.1/ChinaTrains-All-MTR3-NTE-1.20.1.zip)** | 1.20.1 | MTR 3.2.2-hotfix-1 **和** NTE 0.5.2 | [安装指南](compat/mtr3/README.md) · [停车轨长度表](compat/mtr3/formations.tsv) |

请选择与实例匹配的一份 ZIP，原样放入 `resourcepacks` 并启用。**MTR 3 版依赖 [Nemo’s Transit Expansion（NTE）](https://github.com/zbx1425/mtr-nte)**，两个版本请勿同时启用。

[MTR 3 测试版与源码](https://github.com/xingzihai/MTR-China-Trains/releases/tag/mtr3-v1.2.1-beta.1)　·　[MTR 4 自选打包工具](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.0/MTR-China-Trains-Select.html)　·　[离线三维图鉴](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.0/MTR-China-Trains-Gallery.zip)　·　[所有发布版本](https://github.com/xingzihai/MTR-China-Trains/releases)

**[《轨变 · 万象》原生 4K60 完整版](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.1/MTR-China-Trains-170-Native-4K60-DV-HDR10-ALAC.mp4)**　·　[制作源码与逐帧记录](film/uhd/README.md)　·　[170 款列车出场时间](film/uhd/coverage.tsv)

![v1.2.0 模型近景，复兴号、上海地铁、磁浮、驾驶室、客室、香港电车、转向架与有轨电车](docs/preview.jpg)

## v1.2.0 全车队精修

这次更新覆盖 **170 款编组**，沿用原有的 626 个车辆 ID、车长和 5 种轨道外观。MTR 4 玩家升级时请替换同名旧版资源包。每款编组的车厢顺序见[车厂编组清单](docs/formations.md)。

- **车外**　从车头斜前方看灯罩、驾驶窗黑边和车钩罩接缝。切换到车顶、转向架视角，查看受电弓关节、绝缘子、轴箱与轮缘。单轨、空轨和磁浮各有配套走行结构。
- **车内**　在复兴号二等座看头枕滚边、折叠桌和网袋。到卧铺、餐车或地铁，查看对应的铺具、吧台设备、扶手吊环和门区细节。
- **运营状态**　车灯与驾驶台指示灯随运行方向、回库和车门状态变化。部分车型增加了由 MTR 提供线路、目的地和下一站内容的显示屏，配置随车型而异。

[同机位新旧对照](docs/before-after.jpg)左侧为 v1.1.1，右侧为 v1.2.0。图鉴中还可拖动分界线，查看 36 组对照。图片从两份游戏包直接读取模型，以离线灯光和示例线路渲染。

## MTR 3 + NTE · 第一次发车

在铁路仪表板的车厂中选择停车轨，查找名称以「[中国]」开头的车型。MTR 3 按停车轨有效长度确定节数。例如，8 节 CR400AF 建议使用 209 格停车轨，9 节 HXD3D 牵引 25G 建议使用 226 格。[查看全部 170 款编组的建议长度](compat/mtr3/formations.tsv)。

兼容版使用 NTE 加载模型、控制车门和灯组，并在配有信息屏的车辆上显示线路或站名。车距按整格计算，长短车混编在急弯处可能错位。170 款编组均经过离线测试，游戏内画面、乘降、性能和联机仍待实测。建议先用独立测试世界试车。

[兼容版安装与限制](compat/mtr3/README.md)　·　[浏览适配代码](compat/mtr3/)　·　[下载独立源码和测试记录](https://github.com/xingzihai/MTR-China-Trains/releases/download/mtr3-v1.2.1-beta.1/MTR-China-Trains-MTR3-Source.zip)

## MTR 4 · 第一次发车

1. 安装匹配版本的 Fabric 和 Minecraft Transit Railway。在游戏中打开「选项 → 资源包 → 打开资源包文件夹」。
2. 把完整 ZIP 原样复制到 `resourcepacks`。停用同名旧包、分包和自选包，启用「中国列车追加包 1.2.0 · 免费」。GitHub 自动生成的 Source code 压缩包供开发使用。
3. 进入 MTR 铁路仪表板，在车厂选中停车轨并编辑车辆。打开[编组清单](docs/formations.md)，搜索城市、车型或车辆 ID，按车位顺序逐节添加。重复出现的车厢也要按数量添加。
4. 第一次可以用 CR400AF 的「01 头车 → 08 尾车」做两节试车，预留 60 格停车轨。铺好轨道、设置站台和路径，再安排发车。手动驾驶需启用可驾驶车辆并使用对应司机钥匙。

**只想加载常用车型**　用浏览器打开[离线自选工具](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.0/MTR-China-Trains-Select.html)，勾选喜欢的编组，读取下载好的 v1.2.0 完整 ZIP，点「保存自选包」。工具在本地校验文件并保留相应车厢、轨道和共用贴图。进入游戏时只启用生成的这一份 ZIP。

**看车和试驾**　解压[离线图鉴](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.0/MTR-China-Trains-Gallery.zip)，用支持 WebGL 2 的浏览器打开 `Fine/列车总览.html`，可查车位、看车厢和练习驾驶。选「客室漫游」后用 W、S 移动。试驾时用 ↑ 和 ↓ 换档，B 施加 B5 制动，观察预计制动距离，停车后按 ← 开关门。网页练习独立运行，游戏内操作仍由 MTR 提供。

## 收录内容

点击系列名可看该系列全部车型的外观长图。每张图下方标有自选工具使用的编组代号。

| 系列 | 示例编组 | 车辆条目 | 部分代表 |
| --- | ---: | ---: | --- |
| [铁路、高铁与货运](docs/fleet-rail.jpg) | 54 | 226 | 复兴号、和谐号、700T、普悠玛号、HXD3D、25 系客车和货车 |
| [地铁、捷运与市域列车](docs/fleet-metro.jpg) | 66 | 249 | 北京 1 号线、上海 14 号线、成都 3 号线、香港观塘线、台北 C381、桃园机场捷运 |
| [轻轨、单轨、磁浮与其他城轨](docs/fleet-urban.jpg) | 50 | 151 | 广州海珠电车、高雄环状轻轨、香港叮叮车、重庆单轨、武汉空轨、上海磁浮 |
| **合计** | **170** | **626** | 另含 5 种轨道外观 |

示例编组包括长度、用途与涂装变体，部分编组共用机车或车厢。全部列车使用 MTR 的 TRAIN 模式。窄轨和胶轮结构按游戏尺寸简化，部分无人驾驶车型也可手动操作。特殊轨道外观包括嵌入式槽轨、跨座式梁、悬挂式箱梁、中低速 F 轨和高速长定子梁。

| 复兴号客室 | 北京地铁客室 | 700T 驾驶室 |
| --- | --- | --- |
| ![复兴号客室的行李架铭牌](docs/interior-cr400af.jpg) | ![北京地铁窗上饰板](docs/interior-bj1.jpg) | ![700T 驾驶台](docs/plate-tw700t.jpg) |

列车驾驶室和车厢内可找到作者署名与仓库地址。[CR400AF 驾驶台](docs/plate-cr400af.jpg)　·　[香港电车驾驶台](docs/plate-hkt.jpg)　·　[C381 客室](docs/interior-tp381.jpg)　·　[文湖线端墙](docs/interior-tpbr.jpg)

## 《轨变 · 万象》原生 4K60 完整版

[![点击下载《轨变 · 万象》，水墨机车、蓝图地铁与漫画高铁](film/cover.jpg)](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.1/MTR-China-Trains-170-Native-4K60-DV-HDR10-ALAC.mp4)

**[下载 4K60 完整版 · MP4，约 717 MiB](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.1/MTR-China-Trains-170-Native-4K60-DV-HDR10-ALAC.mp4)**　·　[下载渲染源码](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.1/MTR-China-Trains-4K60-Source.zip)　·　[浏览制作工程](film/uhd/README.md)　·　[文件校验](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.1/SHA256SUMS.txt)

从 25 km/h 的银川云轨到 430 km/h 的上海磁浮，77.6 秒看遍 170 款列车。150 BPM，每 24 帧换一辆车。全部编组使用 v1.2.0 精修模型，共用[一张速度榜](film/ranking.md)，同速并列。片中各车按画面标注的速度口径排序，部分出场顺序按镜头交叉剪辑。

v1.2.1 更新宣传片与制作工程。已安装 v1.2.0 完整追加包的玩家无需重新安装。影片由模型离线渲染，保留 22 章、蓝图转场、像素画风、双线竞速和片尾沙盘。[查看八张成片抽帧](film/uhd/preview.jpg)

- **播放 4K**　3840 × 2160，60 帧/秒，HEVC Main 10，杜比视界 Profile 8.1 兼容 HDR10，ALAC 24 位 48 kHz 双声道无损音轨。建议下载后用支持 HEVC 和 ALAC 的播放器打开。
- **旧版与放映室**　[v1.1.1 的 1080p 版](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-170-Music.mp4)使用当时的模型。与[离线放映室](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Player.html)放在同一目录，可按车型或车站定位。
- **看制作**　[从四拍蓝图转场开始](film/handbook.md#先做一个四拍样片)，再看 [41 个跟拍镜头](film/edit/motion/README.md)怎样让近轨和远景按车速后退，以及[双线竞速的 96 帧运镜](film/edit/camera/README.md)怎样衔接下一个车头。
- **动手复剪**　[下载 1080p 复剪工程](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Edit.zip)，按[逐拍表和 XML 时间线说明](film/edit/README.md)调整顺序。更多内容见[单镜头渲染](film/render/README.md)、[配乐与拟音](film/audio.md)和[封面渲染源码](film/cover/README.md)。
- **保存封面**　[4K JPG](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Cover-4K.jpg)　·　[4K 无损 PNG](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Cover-4K.png)　·　[封面配套源码](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Source.zip)

## 构建与反馈

[从源码构建并校验追加包](docs/build.md)　·　[v1.2.0 校验记录](docs/validation.md)　·　[反馈问题](https://github.com/xingzihai/MTR-China-Trains/issues)

MTR 4 版使用 MTR 4.1.0-beta.2 的原生解析器离线检查。尚未进存档验证帧率、联机和光影兼容性。反馈时请注明 Minecraft、MTR 版本、车型和复现步骤。使用兼容版时请一并注明 NTE 版本。

## 免费声明与许可

这是分项授权的项目。**程序代码开源，原创美术资源限非商业使用。**

- **程序代码**采用 [GNU AGPL v3 only](Fine/All/LICENSES/AGPL-3.0-only.txt)。这份强著佐权许可允许商业使用。分发适用的修改版时应按许可提供相应源码。若修改后的程序支持通过网络远程交互，还须按第 13 条向相应用户提供获取对应源码的机会。
- **原创美术、影音与文档**采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans)。在作者有权许可的范围内可非商业分享和改编，第三方材料及生成素材详见[视频工程说明](film/README.md)。合理署名并注明来源、许可及改动情况，分享改编作品须遵守相同方式共享条款。购买本包不会使购买者获得额外的商业授权。
- **第三方内容**按其原条款使用。[贴图原素材](Fine/assets/textures/SOURCES.md)保留 CC0 许可。列车名称、标志和商标的相关权利归其权利人。本项目由社区独立制作，与游戏、模组和铁路运营方无官方隶属关系。

建议署名为 [MTR China Trains · powered by xingzihai](https://github.com/xingzihai/MTR-China-Trains)，并附 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 链接。详见[许可范围](LICENSE)和[包内免费声明](Fine/All/NOTICE.txt)。

如果发现疑似倒卖，请在 Issues 提交公开链接和已遮去个人信息的截图。
