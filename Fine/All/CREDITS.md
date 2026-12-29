# 中国列车追加包 · 材质来源

仓库的 `Fine/assets/textures/` 目录保留五组外部材质库提供的原始 JPG 贴图，仅将文件名统一为材质与通道名称。以下链接指向素材页面、原始文件清单及许可说明。

| 文件名前缀 | 原始材质 | 署名 | 宽 × 高 | 原始数据 |
|---|---|---|---:|---|
| `fabric` | [Poly Haven · Rough Linen](https://polyhaven.com/a/rough_linen) | colormass 摄影，Rico Cilliers 处理 | 1024 × 1026 | [文件清单](https://api.polyhaven.com/files/rough_linen) |
| `wood` | [Poly Haven · Natural Walnut Veneer](https://polyhaven.com/a/natural_walnut_veneer) | Jenelle van Heerden | 1024 × 1024 | [文件清单](https://api.polyhaven.com/files/natural_walnut_veneer) |
| `rubber` | [Poly Haven · Rubber Tiles](https://polyhaven.com/a/rubber_tiles) | Amal Kumar | 1024 × 1024 | [文件清单](https://api.polyhaven.com/files/rubber_tiles) |
| `leather` | [Poly Haven · Brown Leather](https://polyhaven.com/a/brown_leather) | Rob Tuytel | 1024 × 1024 | [文件清单](https://api.polyhaven.com/files/brown_leather) |
| `metal` | [ambientCG · Metal 011](https://ambientcg.com/view?id=Metal011) | ambientCG | 1024 × 1024 | [1K JPG 压缩包](https://ambientcg.com/get?file=Metal011_1K-JPG.zip) |

[Poly Haven 的许可说明](https://polyhaven.com/license)和 [ambientCG 的许可说明](https://docs.ambientcg.com/license/)均将这些材质以 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 发布。许可针对上述素材，其他模型、代码与预览内容各自独立。

## 贴图通道

- `_diff.jpg` 是基础颜色贴图，来源为 Diffuse 或 Color，按 sRGB 解释。
- `_rough.jpg` 是粗糙度灰度图，取值按线性数据解释。
- `_nor_gl.jpg` 是 OpenGL 方向的切线空间法线贴图，按线性 RGB 数据解释。
- 实际着色按部件类别区分金属与非金属。

蓝色亚麻记录了摄影与后期处理分工。拉丝钢材质由 ambientCG 以程序化工艺创作。材质库提供的 1K 图像是源数据，实际显示效果取决于模型映射和渲染程序对相应通道的支持。

## 车辆细节与文字

本版的车身曲面、内装构件、仪表、门贴、线路图和设备铭牌由本仓库的建模与排版程序生成。车门、座套、橡胶封边、木饰面和金属拉丝纹理结合上列原始贴图制作。游戏版将部分材质明暗烘入颜色贴图，离线图鉴还会读取材质参数。实际光照由所用的客户端决定。

标识与仪表中的文字使用系统安装的 Noto Sans CJK、Noto Serif CJK、Noto Serif Tibetan 和 DejaVu Sans 系列字体栅格化。包内没有附带字体文件。车站、车次和车号供游戏内辨识与展示，线路图为节选，不能用于实际乘车。
