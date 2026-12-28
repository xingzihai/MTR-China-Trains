# MTR China Trains · 中国列车追加包

**powered by xingzihai**　·　Minecraft Java 1.21.4　·　Fabric　·　MTR 4.1.0-beta.2

**[免费下载追加包](https://github.com/xingzihai/MTR-China-Trains/releases/latest)　·　[逐节编组清单](docs/formations.md)　·　[构建与校验](docs/build.md)　·　[反馈问题](https://github.com/xingzihai/MTR-China-Trains/issues)**

本项目由 xingzihai 免费发布。下载和更新不需要购买、付费入群或激活码。请从本仓库的 Releases 获取成品。未经另行许可，不得倒卖本包中的原创美术作品，或将含有这些作品的追加包用于商业目的。

![模型离线渲染，展示复兴号 CR400AF、HXD3D、北京地铁、驾驶台、25G 客室和成都地铁](docs/preview.jpg)

## 收录内容

| 系列 | 示例编组 | 车辆条目 | 代表车型 |
| --- | ---: | ---: | --- |
| 国铁、高铁与货运 | 48 | 200 | 复兴号、和谐号、韶山、东风、25 系客车与货车 |
| 44 座城市的地铁及市域列车 | 60 | 231 | 北京 1 号线、上海 14 号线、成都 3 号线、香港观塘线 |
| 有轨电车、单轨与磁浮 | 46 | 137 | 广州海珠电车、香港叮叮车、重庆单轨、武汉空轨、上海磁浮 |
| 合计 | **154** | **568** | 另含 5 种轨道外观 |

示例包括不同编组长度、用途和涂装，部分列车共用机车或车厢。车体和驾驶室按方块尺度制作。预览图由模型离线渲染，场景为示意，反射与游戏内光影会有差异。

驾驶台和车厢内部的铭牌标有作者和仓库地址。根据车型，客室铭牌分布在窗上饰板、贯通道端墙、行李架内缘和柜门，机车在隔墙或检修门处也有署名。下图为本版模型的离线近景。

| 复兴号客室 | 北京地铁客室 |
| --- | --- |
| ![行李架内缘](docs/interior-cr400af.jpg) | ![窗上饰板](docs/interior-bj1.jpg) |

| CR400AF | 香港电车 |
| --- | --- |
| ![复兴号冷色铭牌](docs/plate-cr400af.jpg) | ![香港电车铜色铭牌](docs/plate-hkt.jpg) |

## 安装与第一次试车

1. 先安装适配的 Minecraft Transit Railway。到 [Releases](https://github.com/xingzihai/MTR-China-Trains/releases) 下载 **`ChinaTrains-All-MTR4-1.21.4.zip`**。GitHub 自动列出的 Source code 压缩包用于开发。
2. 在游戏中进入「选项 → 资源包 → 打开资源包文件夹」。把下载的 ZIP 原样复制到 `resourcepacks`。无需解压或放入 `mods`。
3. 停用旧的 ChinaRail、ChinaMetro、ChinaUrban 分包和含相同车辆的自选包，启用「中国列车追加包 · 免费」。本版沿用分包的车辆 ID。
4. 在 MTR 铁路仪表板中进入车厂，选中停车轨道并编辑车辆。按[编组清单](docs/formations.md)逐节添加，重复项也要按数量添加。还需自行铺轨、设置站台、线路和发车计划。

试车可用「CR400AF 01 头车 → 08 尾车」，预留 60 格停车轨。也可以给 HXD3D 加一辆 25G 硬座机后车和一辆硬座尾车，预留 80 格。

所有列车沿用 MTR 的 TRAIN 模式。按车型选择嵌入式槽轨、跨座式轨道梁、悬挂式箱梁、中低速 F 轨或高速长定子梁。更换车辆后请检查梁体和线路净空。手动驾驶使用 MTR 的可驾驶车辆设置与相应司机钥匙。资源包不包含游戏、模组、司机面板扩展或付费内容。

## 免费声明与许可

这是分项授权的项目。**程序代码开源，原创美术资源限非商业使用。**

- **程序代码**采用 [GNU AGPL v3 only](Fine/All/LICENSES/AGPL-3.0-only.txt)。这份强著佐权许可允许商业使用。分发适用的修改版时应按许可提供相应源码。若修改后的程序支持通过网络远程交互，还须按第 13 条向相应用户提供获取对应源码的机会。
- **原创美术与文档**采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans)。在许可范围内可非商业分享和改编。合理署名并注明来源、许可及改动情况，分享改编作品须遵守相同方式共享条款。购买本包不会使购买者获得额外的商业授权。
- **第三方内容**按其原条款使用。[贴图原素材](Fine/assets/textures/SOURCES.md)保留 CC0 许可。列车名称、标志和商标的相关权利归其权利人。本项目由社区独立制作，与游戏、模组和铁路运营方无官方隶属关系。

建议署名为 [MTR China Trains · powered by xingzihai](https://github.com/xingzihai/MTR-China-Trains)，并附 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 链接。详见[许可范围](LICENSE)和[包内免费声明](Fine/All/NOTICE.txt)。

如果发现疑似倒卖，请在 Issues 提交公开链接和已遮去个人信息的截图。
