> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../../film/README.md)。

# 站内灯光与会车

全版第 62 至 77 拍，26.0–32.4 秒。车站名称对应线路节点。建筑、照明、导向牌和会车方式用于方块世界里的概念演绎，未按实景复原。各站链接用于核对线路及车站。

| 进入秒数 | 线路 | 站点及参考链接 | 立体布景 |
| --- | --- | --- | --- |
| 26.0 | 上海 14号线 | [豫园](https://www.sheitc.sh.gov.cn/gydt/20200927/0331bd1fd69141ab85b0bc011742f37c.html) | 粉蓝色波浪顶棚、月洞门与立体花树 |
| 26.4 | 常州 1号线 | [文化宫](https://cz.bendibao.com/traffic/2023720/64899.shtm) | 运河水镇墙面浮雕、朱红交错的撑梁 |
| 26.8 | 成都 3号线 | [熊猫大道](https://www.panda.org.cn/cn/service/transit/) | 竹林熊猫浮雕与盼达号开门分屏 |
| 27.2 | 徐州 1号线 | [彭城广场](https://js.people.com.cn/n2/2026/0129/c358232-41486842.html) | 汉代风格马匹浮雕与双层金色檐口 |
| 27.6 | 西安 2号线 | [钟楼](https://shxgdjt.com/news/info/49) | 宫灯、钟楼浮雕与朱漆梁柱 |
| 28.0 | 上海 1号线 | [人民广场](https://www.shanghai.gov.cn/nw17239/20251016/f1b184c983f748b989c80608257defb3.html) | 白瓷砖、红色腰线与银灰金属长椅 |
| 28.4 | 福州 1号线 | [东街口](https://gzw.fuzhou.gov.cn/zwgk/gqfc/202310/t20231019_4701255.htm) | 蓝绿马赛克海浪与扇贝形肋板 |
| 28.8 | 兰州 1号线 | [西关](https://www.lzgdjt.com/lzgd/detail.jsp?contentId=42732) | 金色灯槽和黄河岸边的层叠岩壁 |
| 29.2 | 北京 S1线 | [金安桥](https://www.bjsubway.com/station/xltcx/lines1/2017-12-29/516.html) | 棕色磁浮站名牌与暖光金属钢架 |
| 29.6 | 宁波 1号线 | [鼓楼](https://news.cnnb.com.cn/system/2021/09/07/030286423.shtml) | 蓝色站名带与波浪纹透光侧墙 |
| 30.0 | 成都 1号线 | [天府广场](https://www.cdmuseum.com/zhinan/) | 蓝色站名带与金色竖纹遮光翼 |
| 30.4 | 沈阳 1号线 | [中街](https://www.sypm.org.cn/daolan_1/21.html) | 朱红色站名带和暖金格栅 |
| 30.8 | 南通 1号线 | [和平桥](https://zh.wikipedia.org/wiki/%E5%92%8C%E5%B9%B3%E6%A1%A5%E7%AB%99) | 红色站名带与海蓝玻璃分格 |
| 31.2 | 呼和浩特 1号线 | [新华广场](https://www.hhhtmetro.com/hsdtwap/bmfw_lcskb) | 朱色站名带与青铜立面竖梁 |
| 31.6 | 南宁 1号线 | [会展中心](https://v.gxnews.com.cn/live2/44069?order=asc) | 翠绿色站名带与白色竖椽反光 |
| 32.0 | 石家庄 1号线 | [北国商城](https://www.metroman.cn/cities/shijiazhuang/lines/line-1) | 金橙色站名带与玻璃幕墙晚霞 |

## 模型和摄影

前八拍以 1,377–3,780 个长方体搭建每站的柱体、顶棚、灯具、台缘和浮雕。花树、月洞、熊猫、马匹与钟楼均有立体结构。轨道跟拍机位固定在车头附近，近柱与远墙有各自的透视与遮挡。环境采用 2048 × 1024 阴影贴图和 4 倍多重采样，站体的 1440 × 660 彩色缓冲区投影到 1080p 画面上方的可视区域，同时向车窗提供弱反射。列车、轨道、字幕和开门分屏保留全高清管线。

后八拍沿用原工程 Shift 的驾驶台、线路、车窗和迎面车辆三维镜头。在左侧窗外逐帧投影金属面板、格栅、支撑柱、线色条与中英站名牌，立面随各站的色彩变化。全段不使用图像生成素材及其在车身上的反射。驾驶窗仍以一组连续的城市轨道镜头为主，站点变化体现在侧墙和车站识别系统上。

## 本地重建

依赖原工程缓存和上级目录列出的 Python 模块、ModernGL、OpenGL 3.3、Skia、FFmpeg、PyAV、G++ 和 Noto Sans CJK 字体。在 MTR 工程根目录按主工程说明设置 Python 搜索路径并依次运行本目录内的 hall.py、cab.py、merge.py。设置 PLATFORM_FOCUS_TMP 可以改变临时输出目录，默认使用 /tmp/pfocus/platform。旧版场景目录与图片图集不参与本次渲染。

- hall.py 调用 architecture.py 建模，以新渲染的站厅替代旧镜头中隧道的着色分支，同时合成车体和 HUD。
- cab.py 读取 PRISM_TMP/segments/all-069.mp4 中无站牌的驾驶台镜头，按透视安装三维侧墙与站牌。
- merge.py 无损拼接两段 H.264 片段，再逐帧检查显示时间、相邻帧亮度差和 48 帧编码前后采样。最终输出 all.mp4 和 review.jpg。
