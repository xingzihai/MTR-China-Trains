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

夜景材质图集（`cities.png`）用内置 ImageGen 按[原始提示词](prompt.txt)生成。车体、法线、材质与轨道来自追加包工程。雨滴折射、近处轨道与路灯、远景、玻璃映射均按镜头分开渲染。渲染器根据车身材质、纵深和反射方向采样相应城市图集。每个地点的建筑照明颜色随镜头改变，地面湿痕增加低位反射，底图投影采用独立焦距与横移量。

## 重建

沿用 Prism 的 Python 环境，需已构建原工程 lens.cpp、glass.so、车辆帧缓存。确保 PYTHONPATH 能访问 Promo 下的 Prism、Shift、Velocity 的 source，设置 OPENBLAS_NUM_THREADS=1、OMP_NUM_THREADS=1、THREADS=1 后运行本目录的 monsoon.py，再运行 check.py。可设置 MONSOON_TMP 自定义输出目录，默认 /tmp/patlas/monsoon。all.mp4 为 192 帧无声片段，review.jpg 为每拍中点，edge.jpg 为每拍首、中、尾帧。
