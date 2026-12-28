> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../../film/README.md)。

# 立体沿线 · 穿楼翻梁

全版 16.4 至 19.6 秒，精剪 4.8 至 6.4 秒。共九款列车、十二拍。车体使用追加包原模型及其贴图，保留翻梁光弧、原运镜、刻度、车名和速度。两版均在原生 1920 × 1080 三维场景中以 60 帧每秒重拍。

[场景与镜头](cross.py)负责车体、轨道、灯架、楼中站台、材质、视角、光弧、字幕和编码。[沿线建筑](districts.py)在同一三维空间搭建双拱桥、层叠住宅、林地、路灯、木栈道、站台壁饰及钟面。墙上图案由有厚度的方块组成，灯光与视差随三维摄像机运动。天空、云、雾及玻璃环境反光由着色器计算。未使用生成图片、旧背景贴图、环境照片或第三方游戏资产。远处车体和地形作了简化，阴影和反射采用近似的实时着色。

分镜依据是线路关联的地点、特色和交通制式。各处桥形、视野、站内装饰、位置及天气均作美术处理，尤其是地铁壁画、试验线周围山林和山城的建筑，不代表真实站台或沿线实景测绘。

| 全片秒数 | 精剪秒数 | 车与镜头 |
| --- | --- | --- |
| 16.4 | 5.2 | 重庆 3 号线，取[牛角沱与嘉陵江](https://fzggw.cq.gov.cn/zwxx/bmdt/202002/t20200212_5171444.html)的江岸、桥和沿山住宅。 |
| 16.8 | — | 北京 2 号线，[北京站](https://zdzqgw.beijing.gov.cn/zqfw/bjzdq/bjzjtjb/202008/t20200820_1987829.html)的双钟楼变成蓝金色立体钟楼浮雕。 |
| 17.2 | — | 重庆 2 号线八编组，取[大坪地下站](https://zh.wikipedia.org/wiki/%E5%A4%A7%E5%9D%AA%E7%AB%99)形式，翡翠色壁柱和金色桥形浮雕。 |
| 17.6 | 4.8 | 重庆 2 号线六编组，穿越[李子坝](https://www.cq.gov.cn/ywdt/jrcq/202606/t20260613_15751500_app.html)楼体的光栅。 |
| 18.0 | 5.6 | [江西兴国红轨试验线](https://dpc.ganzhou.gov.cn/gzsfgw/fgwzyzqszjj/202208/e9f44553125149eaa26f0f3ea013f182.shtml)，光弧翻上悬挂梁，雾中林地、竹林与木栈道。 |
| 18.4 | — | 洛阳 1 号线，参考[应天门站隋唐题材壁画](https://www.sohu.com/a/457787032_121019331)，以分层台基、宫阙与金檐组成浮雕，配以斗拱和红柱。 |
| 18.8 | — | 港铁荃湾线，借用[尖沙咀站的黄柱](https://picnicstory.tw/hong-kong-mtr-station-photo-route/)色彩，加上瓷砖拼贴和荃湾线红带。 |
| 19.2 | — | 南昌 1 号线，[八一广场](https://www.nc.gov.cn/ncszf/jrnc/202607/6743086a474c4740ada1a62088ef7e8b.shtml)主题与红金色壁雕，低机位驶向下一个车辆段镜头。 |
| — | 6.0 | 港铁观塘线，[九龙湾高架桥](https://www.ekeo.gov.hk/filemanager/ekeo/common/walkability-and-mobility/dev20220426cb1-209-7-e.pdf#page=8)、屋邨剪影与架空线。 |

## 重建

从 MTR 工作区启动。使用本地项目的 Python 环境及依赖，包括 EGL、ModernGL、Pillow、NumPy、Skia、PyAV 和 FFmpeg。需保留 Fine、Shift、Velocity 和 Prism 工程素材与原项目运行库。默认缓存为 /tmp/pfocus/cross，可通过 CROSS_TMP 单独指定空目录。

    export PYTHONPATH=Promo/Prism/Focus/source:Promo/Prism/source:/tmp/xzpromo/rail:/tmp/xzpromo/deps:Promo/Velocity/source:Promo/Shift/source
    export OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=1 THREADS=1
    python3 Promo/Prism/Focus/source/cross/cross.py test
    python3 Promo/Prism/Focus/source/cross/cross.py
    python3 Promo/Prism/Focus/source/cross/verify_cross.py

运行时会在指定缓存目录中生成 all.mp4、short.mp4。检测脚本 [verify_cross.py](verify_cross.py) 从编码后片段回读，校验时基、帧数、相邻帧差及对比每拍首帧、中帧和末帧，生成 all-check.jpg、short-check.jpg。
