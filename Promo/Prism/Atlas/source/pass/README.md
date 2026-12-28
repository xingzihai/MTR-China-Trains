> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../../film/README.md)。

# 【沿线四季】第 30–37 拍

全版 13.2–16.4 秒，画幅 1920 × 1080，60 帧每秒。每 24 帧换一款车，保持全版顺序、机位和列车速度标注。画面按线路周边环境创作，季节和天气配合剪辑，建筑、桥、线路高度及相对位置为艺术取景。此段不能作为实际站点或当前运营状态的记录。

| 秒 | 线路取景参考 | 效果 |
| --- | --- | --- |
| 13.2 | [港铁轻铁 751 线天逸方向](https://www.mtr.com.hk/archive/ch/services/LR_routemap.pdf#page=1) | 新界晨雾衬托密集屋邨，窗格透出暖光 |
| 13.6 | [沈阳浑南 5 号线奥体中心](https://www.amap.com/place/BV11386409) | 雪后银色弧顶、霜树和飘雪 |
| 14.0 | [淮安 1 号线河下站](https://www.amap.com/place/BV10646652)及[运河沿线](https://zx.huaian.gov.cn/col/14070_116627/art/m/17512992/1753667495280bOLqhNeG.html) | 水亭、垂柳与石拱桥 |
| 14.4 | [黄石 1 号线磁湖路](https://zjj.huangshi.gov.cn/xxgk_7967/fdzdgknr/qtzdgknr/hygq2021/202212/t20221228_977336.html) | 湖面波光、弧桥与绿山 |
| 14.8 | [南京麒麟线麒麟科创园片区](https://qilinpark.nanjing.gov.cn/xwzx/gzdt/202503/t20250311_5093085.html) | 秋天金叶、玻璃幕墙与青山 |
| 15.2 | [天水 1 号线藉河沿线](https://bdatct.bjtu.edu.cn/docs/2022-08/20220816203729249646.pdf#page=264) | 晚霞拂过河桥、黄土山丘与梯田果园 |
| 15.6 | [黄埔 1 号线香雪一带](https://hpculturegroup.com/list/15/402.htm) | 勒杜鹃、榕树与街区绿化，红花接红色车身 |
| 16.0 | [三亚 1 号线三亚河东路一带](https://www.chinametro.net/index.php?aid=45498&id=539&m=mobilenewscon) | 椰林剪影与三亚河橙红夕照 |

environments.png（`environments.png`） 采用内置 image_gen 新绘一张八景环境纹理，完整指令见 [prompt.txt](prompt.txt)。FFmpeg 在图集边缘预留采样区，按片段读取。车辆几何、深度、玻璃材质缓冲由原有 Velocity 模型渲染提供。C++ 摄影机按实际跟拍位移和各景的距离控制视差。车窗按照法线、材质与车厢纵深接收环境色和运动反光。轨旁设施和钢轨单独在三维空间中投射，并保留雪花与末拍过渡。

沿用原片 Prism 的 Python 环境和缓存，运行 `python3 pan.py` 渲染到 `/tmp/patlas/pass/all.mp4`，运行 `python3 check.py` 校验帧序、时标、运动和首中尾 24 张样本。可用 `PASS_TMP` 指向其他输出目录。仅画面，无音轨。
