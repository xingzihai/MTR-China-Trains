> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../../film/README.md)。

# 七线出库 · 十六座站

全版 19.6–26.0 秒，共 384 帧。每 24 帧变换一次主车、站名和对应站点附近的城市风景。

十六幅城市原画（`skyline.png`）为本片用图像生成工具新绘的连续天幕素材。舞台中央的挂式站牌使用中英文双行字、金属收边和随车切换的灯光。灯箱及侧墙投影在不同深度移动，灯光投到库顶与立柱。列车、股道、飞越车顶的机位沿用追加包模型和原始三维镜头。中央橙色轨光按三维投影变化。

景物为艺术化布景，部分建筑体量经过调整。灯带只表示影片色调，英文为画面用短译。车头目的地牌沿用模型所示终点站，库顶悬牌对应沿途站点。异地列车同库是混剪构图，未复原真实车站或站外视角。

| 全版秒数 | 主车 | 站点参考 | 天幕设计 |
| --- | --- | --- | --- |
| 19.6 | 青岛 3号线 | [五四广场](https://www.qingdao.gov.cn/zwgk/xxgk/gaj/ywflxx_561/jtgl/202412/t20241230_8760310.shtml) | 五四广场的红色螺旋与浮山湾白帆 |
| 20.0 | 长沙 2号线 | [橘子洲](https://whhlyt.hunan.gov.cn/whhlyt/news/sxxw/202609/t20260923_34070837.html) | 暮色湘江穿过桥孔，橘子洲绿意层叠 |
| 20.4 | 郑州 1号线 | [二七广场](https://zzjt.zhengzhou.gov.cn/mtjj/7875203.jhtml) | 二七广场双塔钟面与层层檐灯 |
| 20.8 | 武汉 6号线 | [江汉路](https://fgw.wuhan.gov.cn/xwzx/mtgz/202001/t20200116_864867.html) | 江汉路老建筑的穹顶和亮灯的步行街 |
| 21.2 | 芜湖 1号线 | [鸠兹广场](https://www.wuhurailtransit.com/1hx/info.aspx?itemid=331) | 鸠兹广场的铜雕，镜湖畔天光映水 |
| 21.6 | 贵阳 1号线 | [观山湖公园](https://m.thepaper.cn/baijiahao_18429606) | 观山湖畔的滨水木径与朦胧山影 |
| 22.0 | 深圳 1号线 | [世界之窗](https://www.szmc.net/szmc_m/home/xinweenzhongxin/gonggaoxinwen/202412/104600.html) | 世界之窗铁塔与远处深圳楼群 |
| 22.4 | 合肥 1号线 | [包公园](https://m.hf.bendibao.com/traffic/49304.shtm) | 包公园水色衬托清风阁的飞檐 |
| 22.8 | 北京 14号线 | [园博园](https://www.mtr.bj.cn/service/line/station/5d5a13a4b1ea0278b8fffcfe.html) | 园博园林梢秋色，永定塔映入水面 |
| 23.2 | 广州 1号线 | [陈家祠](https://xfj.gz.gov.cn/lxwm/index.html) | 陈家祠屋脊上的岭南彩塑与红灯笼 |
| 23.6 | 无锡 1号线 | [南禅寺](https://www.wuxi.gov.cn/doc/2025/06/25/4600414.shtml) | 南禅寺塔影与江南运河沿岸灯火 |
| 24.0 | 太原 2号线 | [开化寺街](https://ty.bendibao.com/tour/20231130/71166.shtm) | 钟楼街老城塔楼与成串红灯笼 |
| 24.4 | 大连 2号线 | [中山广场](https://www.amap.com/place/BV10101796) | 中山广场弧形车流与石砌老建筑 |
| 24.8 | 上海 2号线 | [陆家嘴](https://www.shanghai.gov.cn/pdwl/index.html) | 陆家嘴塔群在黄浦江中映出霞光 |
| 25.2 | 杭州 1号线 | [龙翔桥](https://zfgb.hangzhou.gov.cn/131/106220253/t101220253064/524963.shtml) | 西湖的柳枝画舫和山间塔影 |
| 25.6 | 香港 觀塘線 | [黃埔](https://www.mtr.com.hk/ch/corporate/operations/detail_network.html) | 黃埔花園住宅群中的白色船形商場 |

## 渲染

在原工程目录将 Prism、Shift、Velocity 以及本地依赖加入 Python 搜索路径。需保留原镜头缓存中的 depot/all.mp4、车辆缓存和着色器。使用相同的离线环境依次运行本组的 yard.py 和 check.py。可用 YARD_TMP 指定独立输出位置。参考样本取自每拍第 1、12、24 帧，回读全部画面检查时间戳和帧间运动。渲染器不改动旧版成片。

powered by xingzihai
