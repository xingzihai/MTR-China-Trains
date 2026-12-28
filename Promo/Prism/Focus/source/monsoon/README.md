> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../../film/README.md)。

# 骤雨掠城

全版 32.4–35.6 秒，第 78–85 拍。八幅夜景沿同一侧前跟拍机位更换，镜头从上一段驾驶室雨刷接入，最后由立柱转向镜桥。

## 取景与美术

各站的线路依据、节点和取景要素见 [routes.tsv](routes.tsv)。取材于地面环境的场景属于艺术化合成，实景经过压缩与取舍。部分站点在地下。尤其是[武汉地铁 2 号线的江汉路至积玉桥区间](https://3g.wuhan.gov.cn/sy/whyw/202212/t20221228_2120501.shtml)，车身经过江汉关钟楼前的景象将地下过江段和地面街区置于同一镜头。芜湖的红色抽象雕塑为原创造型，不对应公园中的特定藏品。

| 切入秒 | 场景 |
|---|---|
| 32.4 | [天津 1 号线小白楼](https://www.tj.gov.cn/zmhd/wmfkxd/202412/t20241211_6802652.html)的[音乐厅穹顶与立柱](https://s.visitbeijing.com.cn/attraction/120358) |
| 32.8 | [长春 1 号线人民广场](https://zh.wikipedia.org/wiki/%E4%BA%BA%E6%B0%91%E5%B9%BF%E5%9C%BA%E7%AB%99_%28%E9%95%BF%E6%98%A5%E5%B8%82%29)的[纪念塔意象](https://whhlyt.jl.gov.cn/zwgk/spgs_1/202604/t20260403_9478795.html) |
| 33.2 | [南京 1 号线鼓楼站外的紫峰大厦](https://www.nanjing.gov.cn/xxgkn/jytabljggk/2023njytabl/shirddbjy/202312/t20231205_4115599.html) |
| 33.6 | [武汉 2 号线江汉路的江汉关钟楼](https://3g.wuhan.gov.cn/sy/whyw/202212/t20221228_2120501.shtml) |
| 34.0 | [哈尔滨 1 号线工程大学](https://heucice.hrbeu.edu.cn/info/1037/3256.htm)的[飞檐与碧瓦](https://news.hrbeu.edu.cn/info/1028/1360.htm) |
| 34.4 | [乌鲁木齐 1 号线二道桥附近的国际大巴扎](https://www.wlmq.gov.cn/wlmqs/c123097/202504/93b026da851b4ccca951adff4841dc11.shtml) |
| 34.8 | [芜湖 2 号线神山公园站的雕塑公园](https://www.wuhurailtransit.com/StationInformation/info.aspx?itemid=352) |
| 35.2 | [厦门 1 号线集美学村跨海段](https://www.xmrd.gov.cn/zt/xmsj/wzbd/202402/t20240226_5589340.htm) |

## 方块场景

八城均按上述线路环境重建。楼群的窗格、檐口、柱廊、雪线和树冠都由独立长方体构成。天津的音乐厅用水平切片构建半球穹顶，江汉关钟面在两个朝向铺设方格，哈工程和集美学村用不同的瓦色和屋檐层数。芜湖的红色金属雕塑在深度方向错开两支曲梁。

[world.hpp](world.hpp) 对各层的透视三角形进行深度测试。每个输出像素采样四次，在屋檐、窗框和墙角加入近邻遮蔽，利用窗格亮度估计雨雾中的光散射。建筑群、远山与近处滨水步道沿三条深度带移动，分层视差为摄影近似。玻璃和湿地反射重新采样当前的方块建筑和灯光。没有采用之前生成的城市原画与贴图，车辆材质、雨刷、字幕及转场沿用项目原有内容。

## 重建

使用 Prism 环境和既有的 lens.cpp、glass.so 及车辆缓存。在能导入 Prism、Velocity、Shift 制作模块的工程环境中运行以下命令。输出目录可通过 FOCUS_MONSOON_TMP 更改，默认 /tmp/pfocus/monsoon。

```bash
export PYTHONPATH=Promo/Prism/Focus/source:Promo/Prism/source:/tmp/xzpromo/rail:/tmp/xzpromo/deps:Promo/Velocity/source:Promo/Shift/source:Promo/Prism/Review/source
export OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=1 OMP_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE THREADS=1
python3 Promo/Prism/Focus/source/monsoon/monsoon.py
python3 Promo/Prism/Focus/source/monsoon/check.py
```

第一步生成 192 帧无声视频 all.mp4。第二步解码全部视频，验证每帧的时间、帧间亮度变化和车款顺序，并将八个中点与编码前的渲染图比较。review.jpg 显示每拍中点，edge.jpg 显示每拍首、中、尾帧。
