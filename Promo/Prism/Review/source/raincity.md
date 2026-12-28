> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../film/README.md)。

# 雨夜八城

全版 32.4 至 35.6 秒。八段原画分别采用运营城市的地标轮廓。高架、夜景、水面、地标与地铁的相对位置为艺术构图，不对应真实线路沿途所见。列车模型、轨道和雨滴在天际线前独立渲染。

| 切入秒 | 城市与意象 | 建筑参考 |
| --- | --- | --- |
| 32.4 | 天津之眼，摩天轮悬于桥上 | [天津政务网](https://www.tj.gov.cn/sq/yztj/jgtp/202005/t20200520_2468039.html) |
| 32.8 | 长春地质宫，红瓦屋顶与柱廊 | [中国吉林网](https://culture.cnjiwang.com/gxt/202505/3947300.html?cc=jw) |
| 33.2 | 南京紫峰大厦，错层灯带 | [SOM](https://www.somchina.cn/projects/%E7%B4%AB%E5%B3%B0%E5%A4%A7%E5%8E%A6/) |
| 33.6 | 武汉黄鹤楼，层叠飞檐 | [武昌区政府](https://www.wuchang.gov.cn/zjwc/wcly/you/zmjd/202005/t20200507_1241541.html) |
| 34.0 | 哈尔滨圣索菲亚教堂，穹顶与拱窗 | [哈尔滨建筑艺术馆](https://www.ciighrb.com/jtweb/web/culturedetail.do?id=5) |
| 34.4 | 乌鲁木齐国际大巴扎，塔楼与雪山 | [乌鲁木齐市政府](https://www.wlmq.gov.cn/wlmqs/c119290/202506/de5794d869d741d997780d3802909a58.shtml) |
| 34.8 | 芜湖，跨江斜拉桥 | [中国中铁](https://www.crecg.com/web/cyyfw/jcssjs88/ql/2025021110093983875/index.html) |
| 35.2 | 厦门世茂海峡大厦，双帆 | [世茂集团](https://www.shimaogroup.com/smlist/view.php?aid=254) |

在 Prism 渲染环境中运行 `python3 Promo/Prism/Review/source/raincity.py`，完成后运行同目录的 `raincity_check.py`。环境变量 `RAIN_CITY_TMP` 可重定向输出目录，默认保存在 `/tmp/prism-firstwatch/raincity`。
