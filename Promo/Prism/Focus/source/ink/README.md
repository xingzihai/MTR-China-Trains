> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../../film/README.md)。

# 木窗夜航、山河入墨

两版共有十四组独立场景。精剪从四扇木窗开始，在第 78 至 95 帧用纸面和飞白过渡到成都天府机场的晨光。全版从广州的珠江两岸切入。各版最后 20 帧让水墨渐染成霞光，与后续镜头衔接。

## 画面与取材

| 车型 | 精剪切入秒 | 全版切入秒 | 本组远景 |
| --- | ---: | ---: | --- |
| 25G | 9.6 |  | 积雪城楼与临水灯火 |
| HXD1C | 10.0 |  | 群山和港区桥吊 |
| 深圳 11 号线 | 10.4 |  | [深圳宝安机场](https://www.sz.gov.cn/xxgk/sydwxxgk/jt/jc/index.html)的航站楼、塔台与夜航 |
| HXD3C | 10.8 |  | 钢桥和重工业夜景 |
| 成都 18 号线 | 11.2 |  | [天府机场航站楼](https://tjxzf.gov.cn/xwzx/bmxx/13248491.html)、折线屋盖与晨航 |
| 25K | 11.6 |  | 江南红枫与石拱桥 |
| DF4D | 12.0 |  | [山海关方向客运](https://zh.wikipedia.org/wiki/东风4D型内燃机车)与秋山长城 |
| HXD3D | 12.4 | 51.2 | [京广干线](https://www.trainnets.com/archives/5433)旅客列车与武汉黄鹤楼 |
| 广州 18 号线 | 12.8 | 50.4 | [冼村与珠江新城](https://www.gz.gov.cn/zwfw/zxfw/content/post_7795841.html)、珠江对岸广州塔 |
| CR200J | 13.2 | 52.0 | 桂北喀斯特地貌。参考[广西长编 CR200J-C](https://gx.people.com.cn/n2/2025/0617/c179464-41262969.html)的地域，画面采用追加包的短编组 |
| 青藏 25T |  | 50.8 | [青藏铁路措那湖一带](https://nq.xzdw.gov.cn/jrnq/202104/t20210427_183320.html)的高原雪峰与蓝湖 |
| 25T |  | 51.6 | 黄土高原窑洞与河谷 |
| SS9G |  | 52.4 | 北方城楼、雉堞与远山 |
| SS8 |  | 52.8 | 江峡落日与山顶楼阁 |

这些镜头把真实线路、历史交路和同系列列车的地域特征组合成宣传片场景。广州 18 号线首通段在地下，广州塔是地面城市意象。两座机场的塔台和飞机也采用合成视角。国铁场景没有指定某一时刻、车次或车号的实际窗外景色。

## 实景搭建

- `world.py` 按车款生成独立的三维长方体集合，包括山地、建筑、登机区、桥吊、林木与河岸。广州塔的两圈斜向格栅以不同方向逐层转动，宝安机场屋顶和天府机场屋顶分别使用起伏与折面。
- `sandbox.cpp` 将远山、主体、近岸分成三层，分别光栅化、计算方向光投影与接触阴影。各层用 4608 × 1504 的深度和彩色缓冲生成 2304 × 752 的抗锯齿画面。列车速度驱动视差，水面映出本镜头的岸线和灯光。全程没有使用旧版风景图集或第三方游戏资产。
- `camera.py` 从本工程的 Prism、Review 和 Shift 复用车辆投影、钢轨、飞鸟、花瓣、镜头运动、纸面和 HUD。车窗与车身反光从新环境采样。木窗窗框叠加项目已有的 [胡桃木饰面贴图](../../../../../Fine/assets/textures/SOURCES.md)，原作者 Jenelle van Heerden，[Poly Haven](https://polyhaven.com/a/natural_walnut_veneer)，CC0。
- `director.py` 顺序输出静音 H.264 组片。精剪在全片第 576 帧起接入，长度 240 帧。全版在第 3024 帧起接入，长度 168 帧。这里所有帧号从零开始。
- `verify.py` 核对 Prism 的逐拍表、帧数、时间戳、画面尺寸和色彩空间。每拍取第 0、10、23 帧，比对编码前保留的 RGB 网格，检查相邻帧亮度差并输出总览图。

## 重建

在项目根目录执行，保留原工程的车辆、纸张、镜头和字体缓存。路径环境按 [Focus 制作说明](../BRIEF.md) 配置。需要 g++、FFmpeg、Python、NumPy、Pillow、PyAV、OpenCV 和 Skia。测试时可在版本名后增加从零开始的本段帧号。默认输出到 `/tmp/pfocus/ink`，可通过环境变量 `FOCUS_INK` 改写。

```sh
export PYTHONPATH=Promo/Prism/Focus/source:Promo/Prism/source:/tmp/xzpromo/rail:/tmp/xzpromo/deps:Promo/Velocity/source:Promo/Shift/source:Promo/Prism/Review/source
export OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=1 THREADS=1 PYTHONDONTWRITEBYTECODE=1
dir=Promo/Prism/Focus/source/ink
python3 "$dir/director.py" short 58
python3 "$dir/director.py" all short master
python3 "$dir/verify.py"
```

powered by xingzihai
