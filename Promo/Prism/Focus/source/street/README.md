> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../../film/README.md)。

# 街景 | 16 组方块实景

全版第 10 至 25 拍，5.2–11.6 秒，384 帧。保留之前的车头角度、速度、分屏放大和四色套印。16 组地景以实心几何逐帧绘制。光线和阴影在世界坐标中计算，云层、树冠、栏杆、压板、雨棚、站台、空调外机和塔楼都有对应的空间位置。本片段没有使用生成图片作背景或反射。

| 拍号 | 轨旁美术 |
| --- | --- |
| 10–13 | 香山秋叶与层檐、屯门住宅楼与商铺、川西花田、佛山湖滨花树与楼群 |
| 14–17 | 苏州新区雨棚、天津开发区箱堆和门吊、普者黑湖塘、嘉兴瓦屋 |
| 18–21 | 丽江雪松、苏州水岸楼阁、青岛红瓦坡屋、武汉车都厂棚 |
| 22–25 | 天安门东半高站台门与铝条吊顶、南京奥体双拱、佛山高明绿荫、武汉光谷灯环 |

[线路索引](../../../Atlas/source/tram.tsv)中列出了各个线路节点的参考资料。北京地铁的红色石材柱、白色吊顶借鉴[天安门东站建筑介绍](https://zh.wikipedia.org/wiki/天安门东站)，半高式站台门和岛式站台参考[车站纪录照片](https://commons.wikimedia.org/wiki/File:Platform_of_Tiananmen_East_station_Platform_20181124.jpg)。没有使用该照片作贴图。其他线路使用运营城市或旧线意象，构图、轨型、距离和地标位置经过缩放、调整。场景是宣传片原创建模，未逐站测绘。

## 制作

- crane.py 从 Fine 的列车网格单独构造车体、轮架和玻璃几何，采用原版曲线相机和速度，投影矩阵在全部 384 帧中逐值对照。无字幕三维底片只按车辆网格提供相应表面颜色。
- way.py 搭出轨道、桥架、道床、第三轨及岛式站台。diorama.py 为每个线路切换不同的街区模型。
- solid.py 将建筑部件批量提交 OpenGL。lit.frag 完成方块表面纹理、日照阴影、接触暗部、金属高光、水面反射色、门窗发光和空气透视。
- render.py 先画列车，再按同一深度缓冲合成各个实景，最后重新生成原版分屏、套色和车型字样。站名由总装环节加入。

使用主工程 Python 环境、Fine 资源、Shift 街景底片和既有影片公共运行库。在 MTR 工作区根目录运行。

```sh
d=Promo/Prism/Focus/source/street
python3 "$d/crane.py"
python3 "$d/preflight.py"
python3 "$d/render.py"
python3 "$d/check.py"
```

默认的组片为 /tmp/pfocus/street/all.mp4。FOCUS_STREET 可指定其他缓存目录。preflight.py 输出独立车辆投影预览，check.py 回读全部帧的时间戳、亮度和帧差，比较 16 个换车中点的图像，并生成中点总览 proof.jpg 及各拍首尾帧总览 cuts.jpg。

试帧可另行运行以下两条命令。第一条会将各拍中点原尺寸截图存入 previews 目录，第二条拼出 board.jpg。

```sh
python3 "$d/render.py" $(seq 12 24 372)
python3 "$d/samples.py" "${FOCUS_STREET:-/tmp/pfocus/street}/previews"
```
