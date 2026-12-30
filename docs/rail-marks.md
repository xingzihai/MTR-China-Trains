# 铁路车辆的标识与制造批次

[车辆表](formations.md) · [绘制程序](../Fine/detail/rail_marks.py) · [动车组车号](../Fine/Rail/tools/emu.py) · [其他动车组车号](../Fine/Rail/tools/twrail.py)

车型代号按原编组表。车辆标记中，经营标志、系列标志、制造商铭牌和配属局段是四项独立信息。保留原车号，不能从列车经由的车站推算所属局段，也不能根据牵引机车推算客货车生产厂家。[车辆标记的项目示例](https://source.nra.gov.cn/xxgk/gkml/ztjg/gfzd/bmgz/202206/t20220624_327439.shtml)见旧版《铁路技术管理规程》第 139 条。

## 识别图形

| 适用车系 | 造型依据及使用边界 |
| --- | --- |
| CR400、CR300、CR200J | [CR400AF 车侧实拍](https://commons.wikimedia.org/wiki/File:%22Fuxing%22_Sign_on_CR400AF.jpg)展示了黑色窗带中的银白连笔 [CR](https://commons.wikimedia.org/wiki/File:CR-logo.svg) 与窗上方的黑色中文题字。车鼻另用铁路路徽，特殊涂装须避让原车图案。 |
| CRH 系列 | 以[高速铁路飞翼图形](https://commons.wikimedia.org/wiki/File:CRH-logo.svg)衔接原车的 CRH 字样。按[车标对照](https://www.3wen.com/userfiles/files/11h.jpg)分出五股弧线、横向收尾的 C 和界限清晰的负形。浅色外皮上可用深蓝，深色带上可用浅色。参考 [CRH2A 实车](https://commons.wikimedia.org/wiki/File:CRH2A--京沪普速线.jpg)。 |
| 干线机车、25 系客车及货车 | [铁路路徽](https://commons.wikimedia.org/wiki/File:China_Railways.svg)的拱环下方分开，中央为[钢轨断面](https://www.3wen.com/userfiles/files/99g.jpg)，轨头和轨底须经弧线过渡到轨腰。旧车已有立体铸件或厂牌时应保留原有位置。 |
| 700T | [高铁企业识别](https://www.thsrc.com.tw/ArticleContent/605d1cb2-2d98-4d73-9586-7e8363ee44e3)为橙灰双色系的飘旗和 T 形组合，缩小版用留白区分两组线条。 |
| TEMU1000、TEMU2000、EMU3000、EMU800、EMU900 | [台铁轮轨标志](https://commons.wikimedia.org/wiki/File:ROC_Taiwan_Railways_Administration_Logo.svg)保留外环顶部开口、双横轨及中央轨腰。另见 [EMU900 实车](https://commons.wikimedia.org/wiki/File:TRA_EMU900.jpg)。 |
| 中车制造批次 | [中车企业标志](https://www.crrcgc.cc/)按[标志样式](https://www.ychrjc.cn/uploads/allimg/20230302/1-23030222302BM.jpg)保留上下短凸台，中部方框和横杠都由竖向留白分开。仅供相应时期的制造商铭牌，早期合资、南车、北车及其他厂商不套用。 |

程序以独立圆弧、直线和三次曲线绘制单色轮廓，未打包参考站点的图稿或照片。形状和线宽为适应游戏像素密度做过简化。参考图片用于查证造型，制造企业信息用于识别车型，均不能证明每一节车的铭牌尺寸、安装位置或历次检修后的状态。标识及商标权利归相应权利人。

## 按本包车号核对厂别

下列链接以制造商、运营方和行业车辆资料为依据。车型汇总页可能以企业现名归类，早期车型尽量使用出厂时期的厂名或简称。

| 车号或系列 | 制造厂及依据 |
| --- | --- |
| CR400AF-2007、AF-A-2065、AF-B-2116、AF-Z-2251、CR300AF-2004 | 中车青岛四方。分别见 [2007](https://china-emu.cn/Trains/Model/CR400AF-1/)、[2065](https://china-emu.cn/Trains/Model/CR400AF-A/)、[2116](https://china-emu.cn/Trains/Model/CR400AF-B/)、[2251](https://china-emu.cn/Trains/Model/CR400AF-Z/)、[2004](https://china-emu.cn/Trains/Model/CR300AF-1/) 的厂商批次。AF 系还有其他厂商的车组。 |
| CR400BF-5001、BF-A-5082、BF-B-5097、BF-C-5162 | 中车长客。对照[中车产品说明](https://www.crrcgc.cc/crrcgc/2026-05/09/article_2026050916470529267.html)及 [5001](https://china-emu.cn/Trains/Model/CR400BF-1/)、[5082](https://china-emu.cn/Trains/Model/CR400BF-A/)、[5097](https://china-emu.cn/Trains/Model/CR400BF-B/)、[5162](https://china-emu.cn/Trains/Model/CR400BF-C-5162/) 批次。 |
| CR300BF-3008 | [3001 至 3026](https://china-emu.cn/Trains/Model/CR300BF-1/) 为中车唐山。 |
| CR200J1-A-2038 | [2002 至 2047](https://china-emu.cn/Trains/Model/CR200J1-A/) 的动力车由中车株机制造，客车由中车浦镇制造。整组不指定单一厂家。模型内的 FXD1-J0056 为动力车标号，目前缺少它与 2038 组固定配对的实车记录。 |
| CRH1A-1025、CRH380D-1517 | [四方庞巴迪 1022 至 1040](https://china-emu.cn/Trains/Model/CRH1A-200/)及 [1511 至 1570](https://china-emu.cn/Trains/Model/CRH380D-T/)。 |
| CRH2A-2212、CRH2E-2121、CRH2E-2463、CRH380A-2885 | [2212](https://china-emu.cn/Trains/Model/CRH2A-T/) 和 [2121](https://china-emu.cn/Trains/Model/CRH2E/) 沿用南车四方厂名。[2463](https://china-emu.cn/Trains/Model/CRH2E-Z/) 与 [2885](https://china-emu.cn/Trains/Model/CRH380A-T/) 为中车四方批次。 |
| CRH3C-3001、CRH5A-5054、CRH380B-5678、CRH380CL-5617 | [3001 为唐山制造](https://china-emu.cn/Trains/Model/CRH3C-Gen1/)，[5054](https://china-emu.cn/Trains/Model/CRH5A/)、[5678](https://china-emu.cn/Trains/Model/CRH380B/) 与 [5617](https://china-emu.cn/Trains/Model/CRH380CL/) 为长客早期批次。 |
| CRH2G-2418 | [逐组制造方记录](https://emu.passearch.info/?keyword=CRH2G&type=model)把 2418 列入青岛四方批。另见[国家铁路局制造许可名录第 37 项](https://www.nra.gov.cn/webbs/xzxk/xzxkxm/jkxk/202203/P020241016663174262270.pdf#page=3)。厂牌按制造方现名缩写，未确定原车是否已换成中车标。 |
| CRH6A-0616 | 按[实际编号 0611 至 0622](https://china-emu.cn/Trains/Model/CRH6A-Gen2/)选中车浦镇。原车参数引用的[另一批次](https://china-emu.cn/Trains/Model/CRH6A-Gen3/)从 0624 起。 |
| 700T-03 | [交通年鉴](https://www.motc.gov.tw/uploaddowndoc?file=yearbook%2F106%2F106YB03%2F106YB030302.pdf&filedisplay=106YB030302.pdf&flag=doc)记载由川崎重工、日本車輌、日立三家承制。联合署名只描述全型，不推定各车单独的厂别。 |
| TEMU1000、EMU3000、TEMU2000 | [日立交付太鲁阁号并获得 600 辆城际车订单](https://www.hitachi.com/en/press/articles/2019/01/0115a/)。[日本車輌制造普悠玛号](https://www.n-sharyo.co.jp/business/tetsudo/topics/tp141225.html)。 |
| EMU800-801、EMU900-901 | [801 所属的首批 16 辆原型车](https://www.motc.gov.tw/uploaddowndoc?file=news%2F201307300858150.pdf&filedisplay=201307300858150.pdf&flag=doc)由日本車輌制造，后续量产车需另外核对。[EMU900](https://www.railway.gov.tw/tra-tip-web/tip/tip005/tip511/detail/2006766300000)采用 Hyundai Rotem 厂名。 |

## 机车

- [HXD1](https://www.crrcgc.cc/crrcgc/2026-05/08/article_2026050815432386368.html) 和 [HXD1D](https://source.nra.gov.cn/ztzl/hd/cxdh/cxcg/tkjj/201705/t20170502_146744.shtml)采用株洲厂名。[HXD1C 6217](https://www.trainfanz.com/h-col-432.html) 落在资阳 6001 至 6425 号段。不能仅凭车型中的数字 1 判定制造厂。
- [HXD2](https://www.crrcgc.cc/crrcgc/2010-09/25/article_2B35EDFD40684547901EA16BEF29B63E.html) 对应大同厂，[HXD3D](https://www.crrcgc.cc/dl/2016-04/20/article_D801B2B30B0E487880A9ED77E479BC3B.html) 与 [HXD3C](https://www.crrcgc.cc/dl/2016-04/20/article_0EA2A47D78B54CDB8810B68035FF5438.html) 对应大连厂的常规型。
- [SS8](https://www.crrcgc.cc/crrcgc/2015-12/08/article_B57417F7FE3443D09BB8CF6798D5D4CF.html) 与 [SS9 系列](https://www.crrcgc.cc/zj/2013-11/24/article_DB1AA9424293475C9B2FE20D8CDCE99F.html) 沿用株洲电力机车厂的旧式铭牌。[DF4D 0488](https://kknews.cc/zh-cn/history/5em29l8.html) 属于大连厂提速客运批次。[DF8B](https://www.tdpress.com/cms/book/2799) 和 [DF11、DF11G](https://www.crrcgc.cc/crrcgc/2015-12/04/article_3F676320356943F4A99F4F1B2CCE0019.html) 使用戚墅堰厂名。
- SS4-0968 采用株洲电力机车厂。参照[中车的 SS4G 说明](https://www.crrcgc.cc/crrcgc/2015-12/08/article_63150F675BDB4100A9B90ABDAB065DBC.html)、[改进型厂别号段](https://zh.wikipedia.org/wiki/韶山4型电力机车)和[其他三厂的号段](https://www.trainnets.com/archives/6289)，0968 落在株洲的 0159 至 1104 批，车体沿用 SS4 字样。
- DF4B-7668 采用大连机车车辆厂。[生产号段表](https://zh.wikipedia.org/wiki/东风4B型内燃机车)将 7366 至 7796 列为大连批。对其中 7701 至 7732 的重号改造车应另查厂牌。另见[车身局部标记资料](https://www.auroraminiature.com/p/578.html)。
- HXD3-0426 落在[第三批合同](https://zh.wikipedia.org/wiki/和谐3型电力机车)的号段中。考虑到[扩大生产阶段的分包](https://www.trainfanz.com/h-col-442.html)，保留车号，未把[产品所属的大连公司](https://www.crrcgc.cc/dl/2017-03/27/article_499F77968AAC4C8BBDD7F056EAFD9CF3.html)直接写为该车的总装厂。
- 25 系客车、敞车、棚车、平车和罐车有多家工厂生产。仅凭编组代号不能确认逐节制造企业，暂不追加统一厂标。
