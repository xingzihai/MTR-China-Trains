# MTR China Trains · 中国列车追加包

**170 款示例编组**　·　**626 个车辆条目**　·　**5 种轨道外观**

Minecraft Java 1.21.4　·　Fabric　·　MTR 4.1.0-beta.2　·　powered by xingzihai

**[免费下载完整追加包](https://github.com/xingzihai/MTR-China-Trains/releases/latest/download/ChinaTrains-All-MTR4-1.21.4.zip)**　·　[逐节编组清单](docs/formations.md)　·　[离线三维图鉴](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Gallery.zip)　·　[全部发布文件](https://github.com/xingzihai/MTR-China-Trains/releases/latest)

从复兴号和 25G 客车到地铁、有轨电车和磁浮，在 MTR 车厂里按节编排自己的列车。只想在游戏里开车，下载上方的 **ChinaTrains-All-MTR4-1.21.4.zip** 就够了。官方版本永久免费，无需付费入群或购买激活码。

![复兴号、HXD3D、北京地铁、驾驶台、25G 客室与成都地铁的模型渲染](docs/preview.jpg)

## 第一次发车

1. 安装匹配版本的 Fabric 和 Minecraft Transit Railway。在游戏中打开「选项 → 资源包 → 打开资源包文件夹」。
2. 把完整 ZIP 原样复制到 `resourcepacks`。停用同名旧包、分包和自选包，启用「中国列车追加包 · 免费」。GitHub 自动生成的 Source code 压缩包供开发使用。
3. 进入 MTR 铁路仪表板，在车厂选中停车轨并编辑车辆。打开[编组清单](docs/formations.md)，搜索城市、车型或车辆 ID，按车位顺序逐节添加。重复出现的车厢也要按数量添加。
4. 第一次可以用 CR400AF 的「01 头车 → 08 尾车」做两节试车，预留 60 格停车轨。铺好轨道、设置站台和路径，再安排发车。手动驾驶需启用可驾驶车辆并使用对应司机钥匙。

不进游戏也可以选车。解压[离线图鉴](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Gallery.zip)，用支持 WebGL 2 的浏览器打开 `Fine/列车总览.html`，可查车位、看车厢和练习驾驶。网页和影片中的场景、光照及操作演示均为离线制作。

## 收录内容

| 系列 | 示例编组 | 车辆条目 | 部分代表 |
| --- | ---: | ---: | --- |
| 铁路、高铁与货运 | 54 | 226 | 复兴号、和谐号、700T、普悠玛号、HXD3D、25 系客车和货车 |
| 地铁、捷运与市域列车 | 66 | 249 | 北京 1 号线、上海 14 号线、成都 3 号线、香港观塘线、台北 C381、桃园机场捷运 |
| 轻轨、单轨、磁浮与其他城轨 | 50 | 151 | 广州海珠电车、高雄环状轻轨、香港叮叮车、重庆单轨、武汉空轨、上海磁浮 |
| **合计** | **170** | **626** | 另含 5 种轨道外观 |

v1.1.0 比上版增加 16 款编组、58 个条目。原有车辆 ID、5 种轨道和 1,210 项引用资源保持不变。示例编组包括长度、用途与涂装变体，部分编组共用机车或车厢。全部列车使用 MTR 的 TRAIN 模式。窄轨和胶轮结构按游戏尺寸简化，部分无人驾驶车型也可手动操作。特殊轨道外观包括嵌入式槽轨、跨座式梁、悬挂式箱梁、中低速 F 轨和高速长定子梁。

| 复兴号客室 | 北京地铁客室 | 700T 驾驶室 |
| --- | --- | --- |
| ![复兴号客室的行李架铭牌](docs/interior-cr400af.jpg) | ![北京地铁窗上饰板](docs/interior-bj1.jpg) | ![700T 驾驶台](docs/plate-tw700t.jpg) |

列车驾驶室和车厢内可找到作者署名与仓库地址。[CR400AF 驾驶台](docs/plate-cr400af.jpg)　·　[香港电车驾驶台](docs/plate-hkt.jpg)　·　[C381 客室](docs/interior-tp381.jpg)　·　[文湖线端墙](docs/interior-tpbr.jpg)

## 《轨变 · 万象》宣传片与制作工程

[![轨变 · 万象，170 款列车宣传片封面](film/cover.jpg)](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-170-Music.mp4)

**[170 款速度榜全片 · 77.6 秒](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-170-Music.mp4)**　·　[64 款精剪 · 35.2 秒](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-64-Music.mp4)　·　[制作手册](film/handbook.md)　·　[全部源码与素材](film/README.md)

[170 款速度总榜](film/ranking.md)按画面标注值统一排名。同速并列，两版从 25 加速到 430 km/h，精剪保留总榜名次。影片以 150 BPM 连续换车，每拍 24 帧。想试着重剪，可以从[四拍蓝图练习](film/handbook.md#先做一个四拍样片)开始。仓库还提供[车头跟拍与方块场景渲染](film/render/README.md)、[逐拍剪辑与 XML 时间线](film/edit/README.md)和[配乐、拟音与分轨重建](film/audio.md)。视频工程与游戏资源包可分开下载。

## 构建与反馈

[从源码构建并校验追加包](docs/build.md)　·　[v1.1.0 校验记录](docs/validation.md)　·　[反馈问题](https://github.com/xingzihai/MTR-China-Trains/issues)

本版经 MTR 4.1.0-beta.2 离线解析，并独立重建了相同 SHA-256 的完整 ZIP。尚未进存档验证帧率、联机和光影兼容性。反馈时请注明 Minecraft、MTR 版本、车辆 ID 与复现步骤。

## 免费声明与许可

这是分项授权的项目。**程序代码开源，原创美术资源限非商业使用。**

- **程序代码**采用 [GNU AGPL v3 only](Fine/All/LICENSES/AGPL-3.0-only.txt)。这份强著佐权许可允许商业使用。分发适用的修改版时应按许可提供相应源码。若修改后的程序支持通过网络远程交互，还须按第 13 条向相应用户提供获取对应源码的机会。
- **原创美术、影音与文档**采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans)。在作者有权许可的范围内可非商业分享和改编，第三方材料及生成素材详见[视频工程说明](film/README.md)。合理署名并注明来源、许可及改动情况，分享改编作品须遵守相同方式共享条款。购买本包不会使购买者获得额外的商业授权。
- **第三方内容**按其原条款使用。[贴图原素材](Fine/assets/textures/SOURCES.md)保留 CC0 许可。列车名称、标志和商标的相关权利归其权利人。本项目由社区独立制作，与游戏、模组和铁路运营方无官方隶属关系。

建议署名为 [MTR China Trains · powered by xingzihai](https://github.com/xingzihai/MTR-China-Trains)，并附 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 链接。详见[许可范围](LICENSE)和[包内免费声明](Fine/All/NOTICE.txt)。

如果发现疑似倒卖，请在 Issues 提交公开链接和已遮去个人信息的截图。
