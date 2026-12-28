> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../../film/README.md)。

# 七线出库 · 方块城景

全版 19.6 至 26.0 秒的 16 拍分别配有线路站牌和附近景物。原来的图集、墙面投影和灯箱图像已由新建的方块模型取代。库顶的中英文站名和字样、七股道调度、车辆模型、灯带、速度和切换节拍与上一版保持一致。

## 立体场景

[miniature.cpp](miniature.cpp) 使用原创的长方体网格搭建城景。远景包含天空、山脊、天际线和楼面窗格。各站前景加入体素化地标、台阶树冠、路灯、石桥、古建筑挑檐与屋脊。主机位与方向光机位分别渲染深度，计算遮挡、阴影及高光。远景与近景按横、纵各三倍采样渲染，缩小后以不同位移表现移动视差。有水岸的车站以新绘制的几何场景计算波纹倒影，其他站保留地面铺装。无旧图集或第三方游戏资产。

[yard.py](yard.py) 将立体景观和库顶发光站牌合成到原版出库镜头。底片来自 Shift 的七线三维场景，保留原模型车漆和车窗的[环境反射说明](../../../../../Fine/assets/textures/ENV.md)。不同城市的列车同框是影片调度，艺术化灯箱不代表真实车库的窗外风景。车头显示的是模型自带目的地，灯箱展示相应线路上的代表车站。英文为画面短译。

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

## 复现与检查

沿用万象原工程及其 Python 环境、FFmpeg、C++17 编译器、三维底片和共享着色器缓存。在 MTR 项目根目录依次执行以下命令。

```sh
export PYTHONPATH=Promo/Prism/Focus/source:Promo/Prism/source:/tmp/xzpromo/rail:/tmp/xzpromo/deps:Promo/Velocity/source:Promo/Shift/source:Promo/Prism/Review/source:Promo/Prism/Atlas/source
export OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=1 THREADS=1
python3 Promo/Prism/Focus/source/yard/yard.py test
python3 Promo/Prism/Focus/source/yard/yard.py
python3 Promo/Prism/Focus/source/yard/check.py
```

默认写入 /tmp/pfocus/yard，可通过 YARD_TMP 指定独立目录。检查脚本逐帧读取解码画面、校验时间戳和基础参数、将每拍第 1、12、24 帧与编码前的亮度参考对比，并将第 12 帧的灯箱回读样张保存在 wall-proof.jpg 中。

powered by xingzihai
