# 字形及来源说明

车头题字、静态号牌和车侧企业字标使用照片提取、官方标准图形及按实车字形描摹的轮廓。只复原可辨认的字形，参考车和模型的编号可能不同。字迹过小、被遮挡或没有对应实物依据的部分仍保留旧版。动态行先和到站信息继续由游戏更新。逐车情况见 LETTERING.tsv。

照片与标识的原有权利和署名要求保留。以下注明单独授权的素材按所列条款使用，项目的其他许可不改变这些素材的许可。照片中的笔画经过分离、透视校正、清理、描摹或重新着色。

# 列车题字与专用字标

字形按车头、车侧近照或运营方图稿调整，车号、车身结构和字标位置存在批次差别。请随对应字形及其衍生素材保留下列署名、来源和许可。铁路标志及商标权益归各自权利人。

## 依据实拍提取的题字

- **和谐号**。4084470 0.smil 摄 [CRH380D-1518 at Kunshannan Railway Station 20250330](https://commons.wikimedia.org/wiki/File:CRH380D-1518_at_Kunshannan_Railway_Station_20250330.jpg)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。cr2.py 中的轮廓经截取、透视校正、矢量化和重新着色。cr3.py 共用此题字。
- **复兴号**。Sparktour 摄 [“Fuxing” Sign on CR400AF](https://commons.wikimedia.org/wiki/File:%22Fuxing%22_Sign_on_CR400AF.jpg)。截取、去透视、亮度分离和蒙版重着色。原图及字形采用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。见 cr4_art/fux-title.txt。
- **和谐**。Changzhensky 摄 [China Railways HXD1C 6217 20150606](https://commons.wikimedia.org/wiki/File:China_Railways_HXD1C_6217_20150606.jpg)。提取车侧红字，校正基线和字形透视，转为浮雕及车侧轮廓。原图及字形采用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。见 hxd_art/ATTRIBUTION.txt。
- **跨越**。MNXANL 摄 [201604 “Kuayue” Sign on DF11G-0032](https://commons.wikimedia.org/wiki/File:201604_%22Kuayue%22_Sign_on_DF11G-0032.jpg)。按实拍测量斜体与弧线，去透视后矢量化。原图及字形采用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。
- **东风**。DKMcLaren 摄 [DF4B-7687 and DF4DD-0089 at Huainan Tianji Depot](https://commons.wikimedia.org/wiki/File:DF4B-7687_and_DF4DD-0089_at_Huainan_Tianji_Depot.jpg)。仅提取东风二字，去透视后矢量化。原图及字形采用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。

## 其他字标的依据

- **CR** 采用[中国铁路字标](https://commons.wikimedia.org/wiki/File:CR-logo.svg)的原路径生成透明蒙版。详见 cr4_art/cr-title.txt。
- **CRH** 参照 [CRH5A-5057](https://commons.wikimedia.org/wiki/File:CRH5A-5057%40BJX_%2820150504070534%29.JPG)、[CRH6A-0616](https://commons.wikimedia.org/wiki/File:Platform_3%2C_Zhuhai_Railway_Station_20260109.jpg)及[组合标样](https://www.3wen.com/userfiles/files/11h.jpg)，按 C 开口、R 左上角及 H 横画比例独立构造轮廓。
- **Taroko 和 800** 依据[台铁商标授权种类标准表](https://www.railway.gov.tw/tra-tip-web/tip/file/cf70dd71-1109-4f4f-9068-5ca9276149e9)，按实拍位置调整。
- **客货车** 参照中车产品照与实拍，按车型分别重描。各款依据见 freight_arts 下各模块的文件头。


## 车头实拍题字与号牌

本目录存放六张单通道字形蒙版。仅提取字迹，未收入原始照片。下表记录原照片像素坐标，原点为左上，右边和下边不计入。局部同比放大八倍后按亮度分离笔画，调整倾斜并裁去周围留白，涂色和边距由脚本控制。保留原有车模 UV 和双端映射。小字受源图分辨率限制。

| 蒙版 | 原图 | 区域 | 亮度分界 | 校正 |
|---|---|---|---|---|
| bs1-title 北京磁浮 | [新华社 2017-12-30，S1 004](https://www.xinhuanet.com/english/2017-12/30/136861997_15146435431541n.jpg) | 505,225,628,254 | 183 以上 | 无 |
| bs1-linglong 玲龙 | 同上 | 560,400,586,416 | 111 以上 | 无 |
| dlold-3001 车号 | [央广网 3001](https://mediabluk.cnr.cn/img/cnr/CNRCDP/2026/0220/b71eff5bdfb2d177157563644896420710.jpg?auth=4409512f41153ef7710e0c3a1215bf03&scale=1.58) | 872,594,1008,636 | 142 以上 | 无 |
| dlold-201 顶牌 | 同上 | 711,198,785,242 | 105 以下 | 顺时针 1.8° |
| dlold-route 黄牌 | 同上 | 566,591,634,625 | 142 以下 | 逆时针 1° |
| sjt-stock 松江车号 | [Shanghai Keolis，SJ0127](https://assets.bobitstudios.com/image/upload/ChinaTrambysign-Copyright-Shanghai-Keolis_1768130765959_ui4uiy.jpg) | 617,2133,759,2179 | 177 以上 | 顺时针 3.1° |

[新华社原报道](https://www.xinhuanet.com/english/2017-12/30/c_136861997_9.htm) · [央广网原报道](https://finance.cnr.cn/jjgd/20260220/t20260220_527531485.shtml) · [松江实拍出处](https://www.metro-magazine.com/news/keolis-inaugurates-final-section-of-chinese-tram-network)


# 有轨电车车头编号字形

按实车画面的数字轮廓、笔画与字距手工矢量化，保留可编辑的 SVG 和缩放后贴图蒙版。SVG 为路径，没有字体依赖。实拍图仅作本地比对，未将照片嵌入本补丁。

- **嘉兴 001**　001 的 1 不带脚横，0 的边缘近乎垂直。 [YuDiao1118 · CC BY-SA 4.0](https://commons.wikimedia.org/wiki/File:Jiaxing_Tram_001.jpg) · [实拍原图](https://upload.wikimedia.org/wikipedia/commons/3/34/Jiaxing_Tram_001.jpg)
- **大连 7-2241**　原图曝光偏高，以细笔连线和窄身 1 为依据近似描摹。 [unsonique · CC BY-SA 3.0](https://commons.wikimedia.org/wiki/File:DL6WA.jpg) · [实拍原图](https://upload.wikimedia.org/wikipedia/commons/7/74/DL6WA.jpg)
- **天水 013**　参考 001 号字形，白色 0、1 按实拍描录，3 为依据笔宽补画。保留原实拍提取的“伯约号”题字和官网 CRSC。 [Takatsuki225 · CC BY 4.0](https://commons.wikimedia.org/wiki/File:%E5%A4%A9%E6%B0%B4%E6%9C%89%E8%BD%A8%E7%94%B5%E8%BD%A6%E4%B8%80%E5%8F%B7%E7%BA%BF_%E5%88%97%E8%BD%A6_%E6%91%84%E4%BA%8E%E5%A4%A9%E6%B0%B4%E7%81%AB%E8%BD%A6%E7%AB%99%E7%AB%99.jpg) · [实拍原图](https://upload.wikimedia.org/wikipedia/commons/9/91/%E5%A4%A9%E6%B0%B4%E6%9C%89%E8%BD%A8%E7%94%B5%E8%BD%A6%E4%B8%80%E5%8F%B7%E7%BA%BF_%E5%88%97%E8%BD%A6_%E6%91%84%E4%BA%8E%E5%A4%A9%E6%B0%B4%E7%81%AB%E8%BD%A6%E7%AB%99%E7%AB%99.jpg)
- **天津 003**　参考 001 号，0 依实拍斜面校正，3 按同风格补画。保留原 BMT 矢量标记。 [Unsonique · CC BY-SA 3.0](https://commons.wikimedia.org/wiki/File:New_Tram_in_Tianjin.jpg) · [实拍原图](https://upload.wikimedia.org/wikipedia/commons/1/13/New_Tram_in_Tianjin.jpg)


## 长春和青岛的实拍字形

笔画和字距依据下列局部实拍手工描摹。所有 SVG 均由路径和几何图元组成，未嵌入图片，不调用字体。构建时只读同目录的蒙版 PNG。需要重建蒙版时，执行 `python3 build.py`，依赖 Pillow 和 CairoSVG。

- [CC55 红白车实拍](https://www.china-emu.cn/assets/imgs/Trains/Metro/Changchun/CC55.webp) 为 1366 × 768。侧面题字在 x=723–995、y=543–632，分左右两段校正斜拍的压缩，再沿可见笔画描出“长春公共”“交通集团”。较远半段存在透视压缩，毛边和不清晰的细笔按字义补全。SVG 为 `changchun.svg`。
- [QT003 同号原片](https://upload.wikimedia.org/wikipedia/commons/b/b7/Qingdao_Tram,_Line_Chengyang_QT003.jpg) 为 1695 × 1125。取 x=139–248、y=828–878 的橙色面板局部，按面板接缝与车号纵画校正后以曲线重建 Q、T、0、3，两个 0 使用同一轮廓。见[图片记录](https://commons.wikimedia.org/wiki/File:Qingdao_Tram,_Line_Chengyang_QT003.jpg)。SVG 为 `qt003.svg`。
- [文旅专列实拍](https://imgpai.thepaper.cn/pph/newpai/image/20260321/c822875f-6f05-483d-bd26-dd194fec8da9.jpg?pph_editor=1774102117685) 为 778 × 507。车头 x=370–457、y=344–390，顶牌 x=450–508、y=182–209。按照片中两行字的颜色、层次和可辨轮廓描摹，橙字不足十像素高，局部按字义重建。G54 采用七行点阵拟合，未核实 LED 面板实际像素数。未解析的小字未虚构。见[原报道](https://www.thepaper.cn/newsDetail_forward_32807952)。SVG 为 `tour_header.svg`、`tour.svg` 与 `g54.svg`。

以上均为对实拍字形的人工近似，不是运营方发布的字体文件。黄石未获同涂装同号字样特写，未更改。


- 128.png 取自香港电车公司[128 号左侧原图](https://www.hktramways.com/images/servicesCharters2/landing/tram_RedAntiqueTram.png)的 (296,343) 至 (353,372)，提取金色数字轮廓。两侧及两端使用该样式，端部未获等清晰的近照。
- gm.svg 依[同批 GM105](https://image.thepaper.cn/www/image/39/724/304.jpg)透视校正描摹 GM10。末位 4 保留原模型的开口形式并统一笔宽，非 GM104 原车照片。前后和车侧套用同一组字形，颜色随原车体底色。gm.png 由 SVG 栅格化。


