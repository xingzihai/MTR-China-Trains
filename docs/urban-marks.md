# 城轨车辆标志考据

[返回项目](../README.md)　·　[车型清单](formations.md)　·　[标志绘制程序](../Fine/detail/urban_marks.py)

这些小尺寸图案以实车和运营方资料为参照，用曲线、几何形和字形独立重绘。光谷、深圳龙华、苏州高新的图案采用分色印刷，其他单色印刷会合并实车的渐变和局部细线。表中区分车身上可见的标记与只能确认单位身份的标志，便于按车型、批次和涂装选用。图案库有某个键并不说明所有车厢都应该印上该图案。

## 看得到标志的实车

| 代号 | 实车上的辨识细节 | 核对依据 |
| --- | --- | --- |
| `cq2` | 老式六节单轨采用窄白椭圆、蓝色 CRT 联字和反白数字 2，贴在前窗下方偏左，六位编号在其下。标志颜色与车身的绿腰线有区别。 | [重庆 2 号线 QKZ9 实拍](https://images.klwong.dev/trains/crt/qkz9-001.jpeg) |
| `cq2n`、`cq3` | 新 2 号线八节车 020601 在黑色面罩下部使用绿字白底椭圆，数字独占反白色块。3 号线用对应线路号，参考蓝色车身的相邻车系。不得把所有 2 号线列车同色处理。 | [020601 近照](https://images.klwong.dev/trains/crt/ccd-004.jpeg)和[2、3 号线车型图集](https://www.klwong.dev/trains/crt/monorail.html) |
| `smt` | 上海磁浮车鼻正中、黑色窗罩下的白漆面上有两道朝右收平的蓝色弧线，下方 SMT 字样靠右。 | [车头近照](https://commons.wikimedia.org/wiki/File:Shanghai_Maglev_Train,_right_front_view.JPG) |
| `csm` | 长沙磁浮快线红白版在风挡下沿与红腰线交界处有红色斜切弧面小徽。取其远景轮廓，保留车侧原有字标。 | [长沙磁浮实车](https://commons.wikimedia.org/wiki/File:Changsha_Maglev_Express_Train.jpg) |
| `bs1` | 北京 S1 早期车辆有上方「北京磁浮」、下方小型车型题字和独立车号。按唐山出厂报道取「玲龙」两字，以可读字体替代题字笔迹。 | [出厂报道](https://paper.people.com.cn/rmrbhwb/page/2016-12/17/02/rmrbhwb2016121702.pdf)、[北京旅游网实车图](https://www.visitbeijing.com.cn/article/47QrtwOLYDH) |
| `whsky` | 武汉光谷空轨 0101 的前窗下方有蓝绿相接的环形图案，号码另列在下，交叠处保留断口。下线图所示生产单位为中车四方。 | [中国中车下线报道](https://www.crrcgc.cc/crrcgc/2022-12/13/article_B4BAB644F8D344CB9993C818ED0B3756.html)、[0101 号照片](https://www.crrcgc.cc/Portals/36/BatchImagesThumb/2022/1213/638065240175730119.JPG) |
| `wht` | 光谷量子号车头前窗下方的两盏圆灯之间有同款蓝绿环形标，右侧印有「光谷交通」和小号英文。 | [武汉市交通运输局报道](https://jtj.wuhan.gov.cn/jtzx/zwdt/202311/t20231128_2309248.shtml)、[车辆正面近照](https://jtj.wuhan.gov.cn/jtzx/zwdt/202311/W020231128634449041101.jpg) |
| `byd` | 银川花博园开通涂装在头车侧面蓝色细带下方印有翼形图案及「云轨」，与会场背景板的 BYD 椭圆不同。 | [比亚迪开通图集](https://jg.byd.com/home/news/news-detail7)、[近侧图](https://jg.byd.com/material/byd-jg/jgsite/news/newsdetail-170831-4.jpg) |
| `lr1` | 香港轻铁 1066 号 35 周年复刻版，橙白涂装配红底白色港铁圆标，位置在前窗与白色折带之间。 | [港铁 35 周年资料第 4 页](https://www.mtr.com.hk/archive/corporate/en/press_release/PR-23-057-C.pdf#page=4) |
| `lr5` | 第五期轻铁的红色前脸中央为白色港铁符号，灯组和灰色防撞结构在标志下方。 | [港铁第五期车辆资料第 4 页](https://www.mtr.com.hk/archive/corporate/en/press_release/PR-20-075-C.pdf#page=4) |
| `khlrt` | 高雄环状轻轨第一阶段 Urbos 3 的白色 CAF 联字是厂标，位于车头最下方的深绿带中间。白色前围还可看到另一枚浅色标志。该厂标仅用于 CAF 车辆。 | [两辆 CAF 前脸并排照](https://commons.wikimedia.org/wiki/File:高雄捷運環狀輕軌CAF_Urbos_3_電聯車.jpg) |
| `hkt2` | 香港电车 128 号酒红色包车的侧面下层金框内，英文 Established 与 In 1904 之间有金色纹章。这里只近似表现纹章轮廓。车头单灯上方是金色车号。 | [128 号侧面](https://commons.wikimedia.org/wiki/File:HK_Tramways_128_at_Hillier_Street_(20190127154912).jpg)、[车头](https://commons.wikimedia.org/wiki/File:Hong_Kong_Tram_128.jpg) |

## 第二轮近照校正

- 重庆单轨 CRT 的 C 与 R 在底部是竖直的，T 斜向收笔，线路数字在独立的反白矩形中。对照[车头实拍](https://images.klwong.dev/trains/crt/ccd-004.jpeg)和[重庆轨道交通识别图形](https://www.logo9.net/userfiles/images/9crt1.jpg)，重画列车版本的三个笔画和两个车号。字脚之间保留透底。
- 武汉光谷的车徽按[交通运输局照片](https://jtj.wuhan.gov.cn/jtzx/zwdt/202311/W020231128634449041101.jpg)分成四叶。上、下两叶偏绿，左、右两叶为浅蓝。深色车头和浅色车侧采用不同明度。
- 海珠 `gzh` 在[前窗下的白色围板](https://n.sinaimg.cn/sinakd20241010s/609/w848h561/20241010/7669-3570bbf7997f4727c1cd3a2d83658b16.png)有红羊角。[广州有轨电车标志](https://zh.wikipedia.org/wiki/File:Guangzhou_Tram_logo.png)与广州地铁共用这一图案。没有把此实车证据扩展至黄埔的 `gzhp`。
- 深圳龙华 `szlh` 的[运营方标志](https://zh.wikipedia.org/wiki/File:ShenzhenTrams.png)由绿色圆盘和中心对称的两条白色飘带组成。参考[车头近照](https://www.sznews.com/news/pic/2022-02/24/2a003963-631f-403f-991b-3b3967c2969c.jpg)，带内保留白色，避免金色腰线透进负形。
- 淮安 `ha` 采用[列车前窗下方的白色回浪](https://static.jstv.com/gather/hl_dp/20181225/80/13931633755981912864.png)。运营字牌使用紫色正形以适配浅色底漆。
- 苏州高新 `szu1`、`szu2` 的[企业标志](https://zh.wikipedia.org/wiki/File:SND_Tram.png)有两条交叠的绿蓝折带。[0216 车实拍](https://static.jstv.com/img/2018/12/24/201812241545617735094_10000299.jpg)显示前窗下的带状线条。字牌上保留折返方向，适当加粗以便缩小后还能辨识。实车对照只涵盖图形，不代表所有车号、批次的安装位置相同。

## 需要限定使用的标志

- `hkt` 的电车剪影取自[香港电车的运营方识别](https://www.hktramways.com/tc/our-story)。[120 号实车](https://commons.wikimedia.org/wiki/File:HK_Tramways_120_at_Chun_Yeung_Street_(20181215091123).jpg)有明显的白色车号和广告位。现代剪影仅适合说明牌，不能据此覆盖历史涂装。
- `tpbr` 的台北捷运标志可用于文湖线运营方信息牌。参考[营运路线](https://tpweb.metro.taipei/)和[文湖线 VAL 256](https://commons.wikimedia.org/wiki/File:TRTC_VAL256_IN_Wenhu_Line.jpg)。请区分同一条线的不同列车批次。
- `dhlrt` 和 `tpyel` 的三道青色斜带用于新北捷运运营信息牌，分别参考[新北捷运列车介绍](https://www.ntmetro.com.tw/basic/?mode=detail&node=19)和[环状线移转说明](https://ptx.ntmetro.com.tw/basic/?mode=detail&node=404)。淡海轻轨与环状线的制造厂不同，不能互套厂标。车头是否加贴须看具体涂装。
- `wu1` 和 `wu2` 采用[芜湖轨道交通](https://www.wuhurailtransit.com/1hx/index.aspx?lcid=8)的圆形轨道徽记，用于运营方名称旁。[芜湖单轨供货报道](https://www.alstom.com/press-releases-news/2021/11/chinas-first-fully-automated-and-driverless-elevated-monorail-provided)说明了合资公司的供货关系，[0114 号前脸](https://commons.wikimedia.org/wiki/File:0114_at_ZHESHANGONGYUAN.jpg)清晰显示的是车号。不能用企业宣传页推定车头安装了阿尔斯通大字标。
- [中车株机的广州海珠 CNDDB](https://www.crrcgc.cc/zj/2015-07/20/article_3383CDD1A0AD4447B8D8BEF3C4EE694C.html)有突出的红木棉和小型前部标牌。车号小牌与下部的红羊角分开，保留原有花纹。运营线路、整车制造方和具体铭牌各自需要证据。

资料链接供追溯，程序不下载原照片或品牌图稿。图形的商标等权利归相应权利人，详见[许可范围](../LICENSE)。
