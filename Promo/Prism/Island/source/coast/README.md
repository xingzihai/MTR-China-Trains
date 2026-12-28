# 港口、海岸与高铁

镜头编号为素材内部位置。实际出场顺序与时间见[全片剪辑表](../../../../../film/edit/170.tsv)。

本段取自新包的车辆 OBJ、材质图集与头车至第三节编组。六个镜头沿同一条弧形轨迹跟拍，列车前景保留原车门、玻璃、灯组、座舱和走行部。每拍 24 帧，共 144 帧。近处的轨枕、承力索和桥面标记按车速运动。首五拍每秒推进 130 公里时速对应的距离，最后一拍按 300 公里时速推进。镜头速度是演示值，取景、光线与高架位置按构图调度。

| 拍号 | 实际模型编号 | 立体方块布景 |
| --- | --- | --- |
| 11 | emu800 | 基隆港的货轮、吊机、船桥与黎明码头 |
| 12 | emu900 | [新竹车站](https://nit.immigration.gov.tw/Multicultural/Detail/a8912367-ffc5-4adf-8419-b1399269c73c)的钟塔、双柱拱门与屋顶圆窗 |
| 13 | temu1000 | 花莲的太平洋海岸、层岩断崖和小艇 |
| 14 | temu2000 | 台东纵谷稻田与[鹿野高台热气球](https://www.taiwan.net.tw/m1.aspx?id=A12-00330&sNo=0001016) |
| 15 | emu3000 | 台北 101 的立面、城市快速路与河岸 |
| 16 | tw700t | 左营[莲池潭龙虎塔](https://khh.travel/zh-tw/travel/tour/152/)、九曲桥与椰林 |

参考链接用于核对取景特征。背景由 stationset.py、metropolis.py 生成三维几何，合计 22,825 个立方体实例，另计列车、轨道及桥梁。地标与山体独立参与投影、日照阴影和水面映射。新竹车站参考资料也见[国家文化记忆库](https://tcmb.culture.tw/zh-tw/detail?id=108000001983&indexCode=MOCCOLLECTIONS)。

## 复现

从 MTR 工作目录运行，前提为安装项目的 ModernGL、NumPy、Pillow、PyAV、FFmpeg，保留 Shift 和 Focus 共享的着色器。COAST_FINE 可指定已构建的新版 Fine 目录，默认先查找 Strait/Fine，再查找 Fine。COAST_TMP 默认为 /tmp/isle/coast。默认模式没有缺车替代，缺少任何一辆时会终止渲染。只有显式 --scout 使用旧车测试镜头，只输出单帧。

```bash
export OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=2 OMP_NUM_THREADS=1
export PYTHONPATH=/tmp/xzpromo/rail:/tmp/xzpromo/deps
d=Promo/Prism/Island/source/coast
python3 -B "$d/trainshot.py" --samples --edges
python3 -B "$d/trainshot.py"
python3 -B "$d/check.py"
```

scene.mp4 为不含字卡与声音的拍摄底片。回读图 review.jpg 取每拍第 12 帧，cuts.jpg 同时含首尾帧。check.py 检查全片帧数和逐帧时间戳，再抽取 18 帧与原渲染比对。最后一次导出的模型和图集摘要记录见 [拍摄记录](verification.txt)。

最后一次拍摄中，EMU800、EMU900 的车头行先显示屏位置作了微调。前 48 帧按新版实模重拍，后 96 帧在关键帧处原样拼接。前两列的目的地分别为新竹和基隆，场景取景点依次为基隆和新竹，车头显示的是目的地。正常重建可直接运行 trainshot.py，它会读取最终版网格并拍摄全六车。
