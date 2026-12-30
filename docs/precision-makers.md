# Precision 版的车辆铭牌考证

[上版清单](identity.tsv)中，13 款的制造方栏为空。新版在原有金属铭牌上补入制造方、供货方、研制方或车型技术参数，按证据分别标注。长春 54 路新增原厂记录，因此可标制造方的编组从 157 款增至 **158 款**。下列其他 12 款尚无逐车总装厂结论。没有按生产许可、修理单位或某一家厂商的产品页推断单车归属。

[绘制脚本](../Fine/All/tools/makers_precision.py)使用成品图集中的 13 个独立纹理位置，覆盖 42 个车体模型。每个位置先比对旧图的像素摘要，再重绘两行蚀刻区，螺钉、边框、底部署名和 UV 均沿用原图。MTR 3 与 MTR 4 取同一套图。铭牌排版是适合游戏近景的重排，未按实物铭牌照片逐字复刻。

## 厂别与身份

| 编组 | 车上呈现 | 依据及适用范围 |
|---|---|---|
| `ccold` 长春 54 路 | 沈阳新阳光，仿 200 型，953 号车 | [中国青年网的采购与上线报道](https://t.m.youth.cn/transfer/index/url/news.youth.cn/jsxw/201708/t20170823_10569590.htm)确认 2015 年向沈阳新阳光购入三辆仿古电车，其中两辆为 16 米仿 200 型，与模型长度一致。[中国吉林网车型记录](https://news.cnjiwang.com/jlxwdt/sn/201706/2442407.html)同样指向沈阳新阳光。[长春交通百科的运营记录](https://ccbus.huijiwiki.com/wiki/公交文旅)将 2024 年初的复古专列对应到 953，车号采用这一资料。车头圆牌 54 表示线路。后增的东北虎号、红旗号在[吉林省交通运输厅报道](https://jtyst.jl.gov.cn/zx_133250/jtyj/202501/t20250109_9029370.html)中另列。 |
| `hxd3` 和谐 3 | 历史北车标识与「大连机辆供货」，HXD3 0426 | [中车的第三批采购记录](https://www.crrcgc.cc/crrcgc/2010-09/25/article_D367B42081F04D42A6D40EAFCC910D7F.html)确认前两批共 240 台，第三批 400 台由北车大连机辆签约供应。[编号资料](https://zh.wikipedia.org/wiki/和谐3型电力机车)列出 0241 至 0640 的合同范围。[生产历史](https://www.trainfanz.com/h-col-442.html)另有北京二七、大同等厂参与，故只标供货方。 |
| `25g` | 长春客车厂研制，25G，120 km/h | [长客产品介绍](https://www.crrcgc.cc/cccl/2017-11/08/article_F4560A3ED74948ED92359E3F4A094DF3.html)明确 25G 在 25A 基础上由长春客车厂研制。铭牌使用研制时的厂名，适用于车型沿革，未加总装厂标。 |
| `dlold` 大连 201 路 | 大连公交 201 路，DL3000，3001 | [央广网运营介绍](https://finance.cnr.cn/jjgd/20260220/t20260220_527531485.shtml)与[车系档案](https://www.china-emu.cn/Trains/UrbanRails/Model/M-161-T.html)支持线路及车型。[3001 影像记录的附注](https://www.bilibili.com/video/BV1LrJVzhEq7/)记载大修与换号，缺少大修前后原始车体的完整对应表。保留模型既有 3001，不将同号文旅车和早期车体混为一辆。 |

## 客车与货车

常规 25 系刻的是最高运营速度。实际运行速度还会受区间、牵引机车及编组限制。[中国中车 25 型客车资料](https://www.crrcgc.cc/crrcgc/2026-05/09/article_2026050913223522162.html)列出 25G、25K、25T 的速度及多个参与研制的企业。货车铭牌按车型标记载重，未绑定某个货箱或货物重量。

| 编组 | 铭牌信息 | 核对依据 |
|---|---|---|
| `25b` | 普通客车，120 km/h | [长客的 25B 普通客车表](https://www.crrcgc.cc/cccl/2017-11/08/article_A770C0CFA0D542939E66CA31489F9C96.html)，仅用普通客车一列。 |
| `25k` | 快速客车，140 km/h | [长客的 25K 资料](https://www.crrcgc.cc/cccl/2017-11/08/article_52D30819DE2242E2959146A57186C44C.html)另列 160 km/h 构造速度，铭牌使用上方运营速度表。 |
| `25t` | 提速客车，160 km/h | [长客的 25T 资料](https://www.crrcgc.cc/cccl/2017-11/08/article_B963ADCB0B044ED1A5F22D660C30924B.html)。 |
| `qz25t` | 高原供氧客车，25T，青藏铁路 | [高原车辆的两种供氧装置说明](https://www.thepaper.cn/newsDetail_forward_9473905)。车上改用 25T，内部检索键仍为 `qz25t`。 |
| `c70` | 通用敞车，载重 70 t | [中车太原 C70 参数表](https://www.crrcgc.cc/ty/2016-04/29/article_99134D9C092D4B5BBCC9A2E13556E863.html)。 |
| `p70` | 通用棚车，载重 70 t | [中车长江 P70 参数表](https://www.crrcgc.cc/cj/2013-12/06/article_576D452E0044498AADF0A83FA0632D7A.html)。 |
| `nx70` | 共用平车，均布 70 t | [中车西安 NX70 参数表](https://www.crrcgc.cc/xa/2016-07/12/article_FD5B877BE3DF4E35835ADCD4FAF70B14.html)明确标为均布载重。 |
| `x70` | 集装箱专用平车，载重 70 t | [中车长江 X70 参数表](https://www.crrcgc.cc/cj/2013-12/07/article_C89AC0EF3EC54DBC9D5ED19209F5D9AB.html)。 |
| `gq70` | 轻油罐车，载重 70 t | [中车石家庄 GQ70 参数表](https://www.crrcgc.cc/sjz/2016-05/03/article_029C7A7521A1454CB2A57AEDB3BD2F85.html)。 |
