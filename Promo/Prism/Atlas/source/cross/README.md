> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../../film/README.md)。

# 穿楼翻梁 · 两岸与地底

本段用追加包实际车头和后续车体重拍。原先所有列车通过同一栋建筑，本版只让重庆 2 号线六编组穿过光栅楼体。地铁站内用了不同的立柱截面、砖面、高光、灯带和沿线文化题材。程序从原摄像机和模型系统读取三维几何，配合彩色壁画及远景原画集 environment.png（`environment.png`），保留梁底向梁顶翻转的光弧。原画由 ImageGen 为本片生成，远处环境作布景，近处梁柱、车体、反光和轨道在三维空间渲染。

分镜依据是线路关联的地点、特色和交通制式。各处桥形、视野、站内装饰、位置及天气均作美术处理，尤其是地铁壁画、试验线周围山林和山城的建筑，不代表真实站台或实景测绘。

| 全片秒数 | 精剪秒数 | 车与镜头 |
| --- | --- | --- |
| 16.4 | 5.2 | 重庆 3 号线，取[牛角沱与嘉陵江](https://fzggw.cq.gov.cn/zwxx/bmdt/202002/t20200212_5171444.html)的江岸、桥和沿山住宅。 |
| 16.8 | — | 北京 2 号线，[北京站](https://zdzqgw.beijing.gov.cn/zqfw/bjzdq/bjzjtjb/202008/t20200820_1987829.html)的双钟楼变成蓝金色站台壁画。 |
| 17.2 | — | 重庆 2 号线八编组，取[大坪地下站](https://zh.wikipedia.org/wiki/%E5%A4%A7%E5%9D%AA%E7%AB%99)形式，翡翠色壁柱和山水金线。 |
| 17.6 | 4.8 | 重庆 2 号线六编组，穿越[李子坝](https://www.cq.gov.cn/ywdt/jrcq/202606/t20260613_15751500_app.html)楼体的光栅。 |
| 18.0 | 5.6 | [江西兴国红轨试验线](https://dpc.ganzhou.gov.cn/gzsfgw/fgwzyzqszjj/202208/e9f44553125149eaa26f0f3ea013f182.shtml)，光弧翻上悬挂梁，清晨雾色与山林。 |
| 18.4 | — | 洛阳 1 号线，参考[应天门站隋唐题材壁画](https://www.sohu.com/a/457787032_121019331)，重画宫阙与金云，加上斗拱和红柱。 |
| 18.8 | — | 港铁荃湾线，借用[尖沙咀站的黄柱](https://picnicstory.tw/hong-kong-mtr-station-photo-route/)色彩，加上瓷砖拼贴和荃湾线红带。 |
| 19.2 | — | 南昌 1 号线，[八一广场](https://www.nc.gov.cn/ncszf/jrnc/202607/6743086a474c4740ada1a62088ef7e8b.shtml)主题与红金色壁雕，低机位驶向下一个车辆段镜头。 |
| — | 6.0 | 港铁观塘线，[九龙湾高架桥](https://www.ekeo.gov.hk/filemanager/ekeo/common/walkability-and-mobility/dev20220426cb1-209-7-e.pdf#page=8)、屋邨剪影与架空线。 |

使用工程 Python 环境，运行 cross.py 生成两段，verify_cross.py 检验编码、连贯性和每拍的首、中、尾帧。输出位置默认 /tmp/patlas/cross，CROSS_TMP 可指定其他目录。需要保留原工程的 Fine、Shift、Prism、Velocity 依赖。
