> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../../film/README.md)。

# 沿线四季 · 第 30–37 拍

全版 13.2–16.4 秒，画幅 1920 × 1080，60 帧每秒。每 24 帧换一款车，保持全版顺序、机位和列车速度标注。画面按线路周边环境创作，季节和天气配合剪辑，建筑、桥、线路高度及相对位置为艺术取景。此段不能作为实际站点或当前运营状态的记录。

| 秒 | 线路取景参考 | 效果 |
| --- | --- | --- |
| 13.2 | [港铁轻铁 751 线天逸方向](https://www.mtr.com.hk/archive/ch/services/LR_routemap.pdf#page=1) | 新界晨雾衬托密集屋邨，窗格透出暖光 |
| 13.6 | [沈阳浑南 5 号线奥体中心](https://www.amap.com/place/BV11386409) | 雪后银色弧顶、霜树和飘雪 |
| 14.0 | [淮安 1 号线河下站](https://www.amap.com/place/BV10646652)及[运河沿线](https://zx.huaian.gov.cn/col/14070_116627/art/m/17512992/1753667495280bOLqhNeG.html) | 双檐水亭、灯笼与运河人家 |
| 14.4 | [黄石 1 号线磁湖路](https://zjj.huangshi.gov.cn/xxgk_7967/fdzdgknr/qtzdgknr/hygq2021/202212/t20221228_977336.html) | 湖面波光、拱桥与方块山峦 |
| 14.8 | [南京麒麟线麒麟科创园片区](https://qilinpark.nanjing.gov.cn/xwzx/gzdt/202503/t20250311_5093085.html) | 秋天金叶、玻璃幕墙与青山 |
| 15.2 | [天水 1 号线藉河沿线](https://bdatct.bjtu.edu.cn/docs/2022-08/20220816203729249646.pdf#page=264) | 晚霞拂过河桥、黄土山丘与层叠坡地 |
| 15.6 | [黄埔 1 号线香雪一带](https://hpculturegroup.com/list/15/402.htm) | 勒杜鹃、榕树与街区绿化，红花接红色车身 |
| 16.0 | [三亚 1 号线三亚河东路一带](https://www.chinametro.net/index.php?aid=45498&id=539&m=mobilenewscon) | 椰林剪影与三亚河橙红夕照 |

## 美术和渲染

[neighborhood.py](neighborhood.py) 分别搭建八处原创立体环境，采用程序化方块建筑、玻璃幕墙、灯光窗格、分级山坡、桥面、树冠和云层。[draw.py](draw.py) 将每个方块作为三维实体提交到 OpenGL，先生成太阳深度贴图，再根据跟车距离为每帧重新投影。不同材质带有体素纹理、朝向明暗与距离雾。水面和车窗复用当帧景物作近似反光，车灯和轨道继续使用原来的运动模型。太阳、天色和水面在 [sky.cpp](sky.cpp) 中渲染。

[pan.py](pan.py) 使用原有 Velocity 车辆材质、法线信息和深度缓冲，并保留车型、速度、署名及转场。场景和反射均不读取上一版的生成图，不含第三方游戏资产。

## 复现

在原工程根目录和现有 Prism 依赖环境下运行，需预先保留 Prism、Shift 和 Velocity 的车辆及渲染缓存。片段默认写入 /tmp/pfocus/pass，可用 PASS_TMP 指向其他目录。

```bash
export PYTHONPATH="Promo/Prism/Focus/source:Promo/Prism/source:/tmp/xzpromo/rail:/tmp/xzpromo/deps:Promo/Velocity/source:Promo/Shift/source:Promo/Prism/Review/source"
export OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=1 OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=1 THREADS=1
python3 Promo/Prism/Focus/source/pass/pan.py test
python3 Promo/Prism/Focus/source/pass/pan.py
python3 Promo/Prism/Focus/source/pass/check.py
```

检查会逐帧解码，验证时间戳和帧间运动，核对每拍首、中、尾帧与原始渲染样本的误差，并从解码的成片输出 check.jpg。片段为无声画面，线路角标及音轨由全片工程另行合成。
