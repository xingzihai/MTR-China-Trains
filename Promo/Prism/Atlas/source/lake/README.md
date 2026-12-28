> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../../film/README.md)。

# 夜桥 · 第 86 至 93 拍

全版 35.6–38.8 秒，8 款列车，192 帧。八处远景来自本轮为短片绘制的 AI 环境图集 banks.png（`banks.png`）。保留三维模型、时速、署名与蓝图切换，重做了桥梁、轨灯和环境光。轨道桥、河面、楼群与列车的位置按镜头构图组合，呈现沿线车站的地方特色。地下线路在片中采用露天展示机位，不能据此判断真实列车的窗外视野。

| 切入秒 | 列车 | 镜头设计和线路参考 |
|---|---|---|
| 35.6 | 苏州 1 号线 | [东方之门站与金鸡湖](https://jinjilake.sipac.gov.cn/zuixinzixun_article-342-3559.html)，门形建筑下的金色窗灯照进湖面。 |
| 36.0 | 广州 5 号线 | [珠江新城站](https://gz.bendibao.com/ditie/exit_218.shtml)，以江对面的广州塔作为城市远景，紫红色延伸到桥灯。5 号线画面不表示列车停靠广州塔站。 |
| 36.4 | 凤凰磁浮 | [凤凰等待站附近的万名塔与沱江两岸](https://www.fhxww.cn/content/646656/94/12109776.html)，屋檐与灯笼用暖色照亮磁浮车身。 |
| 36.8 | 济南 1 号线 | [济南西站](https://jtt.shandong.gov.cn/art/2019/6/18/art_16285_6569178.html)，以枢纽大厅的金色灯光和舒展的站房屋面作为转场。 |
| 37.2 | 重庆 10 号线 | [曾家岩及嘉陵江跨越段](https://sthjj.cq.gov.cn/zwgk_249/zfxxgkzl/fdzdgknr/hjyxpj/pzgcxx/sljsxmhpxxgg/201901/P020220914562460734710.pdf#page=57)，坡岸层叠灯火与江桥剪影。 |
| 37.6 | 韶山 SS4G | [双节八轴货运机车](https://www.crrcgc.cc/dt/2016-04/22/article_A475AB87D8524ABDA01FE195A9EB10DC.html)，以山区的输电塔和装卸设施表现重载铁路，未绑定具体站点。 |
| 38.0 | 上海 11 号线 | [上海赛车场站](https://english.shanghai.gov.cn/en-Sports-Venues/20261217/158bc6b789a140dca00f3389921b822e.html)，看台伞盖及泛光灯接上方拱索。 |
| 38.4 | 北京 19 号线 | [积水潭站与德胜门的联系](https://yewu.ghzrzyw.beijing.gov.cn/zkdncmsUploadFile/gwzykfile/ueditor/20211229/1476095089720737794.pdf#page=28)，以城楼和水岸垂柳收束，湛蓝扫光接工程线稿。 |

## 制作

[lake.py](lake.py) 复用原工程的镜桥机位及三维车辆。按相机俯仰、焦距和横滚角计算远岸取景，再以水面为镜像平面投影天空、桥和车体。车窗和车漆按各自法线采样沿线灯光，镜中水波叠加两种尺度的扰动，最后处理辉光。前三节车辆以内的可见部分参与绘制。各站建筑造型为艺术化近似，未直接引用站内壁画或第三方照片。

在保留原 PRISM 依赖、缓存和 PYTHONPATH 的本地工程中运行。

```bash
MIRROR_AA=4 python3 Promo/Prism/Atlas/source/lake/lake.py
python3 Promo/Prism/Atlas/source/lake/check.py
```

默认输出目录 /tmp/patlas/lake，可改用 LAKE_TMP。all.mp4 是无声画面，review.jpg 汇总八拍，edge.jpg 取每拍首、中、末帧的远岸部分。成片保留每拍 24 帧，便于与独立混音合并。
