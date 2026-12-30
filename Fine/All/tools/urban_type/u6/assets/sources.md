## 长春和青岛的实拍字形

笔画和字距依据下列局部实拍手工描摹。所有 SVG 均由路径和几何图元组成，未嵌入图片，不调用字体。构建时只读同目录的蒙版 PNG。需要重建蒙版时，执行 `python3 build.py`，依赖 Pillow 和 CairoSVG。

- [CC55 红白车实拍](https://www.china-emu.cn/assets/imgs/Trains/Metro/Changchun/CC55.webp) 为 1366 × 768。侧面题字在 x=723–995、y=543–632，分左右两段校正斜拍的压缩，再沿可见笔画描出“长春公共”“交通集团”。较远半段存在透视压缩，毛边和不清晰的细笔按字义补全。SVG 为 `changchun.svg`。
- [QT003 同号原片](https://upload.wikimedia.org/wikipedia/commons/b/b7/Qingdao_Tram,_Line_Chengyang_QT003.jpg) 为 1695 × 1125。取 x=139–248、y=828–878 的橙色面板局部，按面板接缝与车号纵画校正后以曲线重建 Q、T、0、3，两个 0 使用同一轮廓。见[图片记录](https://commons.wikimedia.org/wiki/File:Qingdao_Tram,_Line_Chengyang_QT003.jpg)。SVG 为 `qt003.svg`。
- [文旅专列实拍](https://imgpai.thepaper.cn/pph/newpai/image/20260321/c822875f-6f05-483d-bd26-dd194fec8da9.jpg?pph_editor=1774102117685) 为 778 × 507。车头 x=370–457、y=344–390，顶牌 x=450–508、y=182–209。按照片中两行字的颜色、层次和可辨轮廓描摹，橙字不足十像素高，局部按字义重建。G54 采用七行点阵拟合，未核实 LED 面板实际像素数。未解析的小字未虚构。见[原报道](https://www.thepaper.cn/newsDetail_forward_32807952)。SVG 为 `tour_header.svg`、`tour.svg` 与 `g54.svg`。

以上均为对实拍字形的人工近似，不是运营方发布的字体文件。黄石未获同涂装同号字样特写，未更改。
