# 港湾四镜

镜头编号为素材内部位置。实际出场顺序与时间见[全片剪辑表](../../../../../film/edit/170.tsv)。

场景配色沿着橙色、薄暮粉、蓝紫、深夜靛色切换城市。轨面和城市在各自拍摄期间固定，取景器跟随列车。每款车占 24 帧，使用资料表的数值为镜头运动设计相对速度。城市、轨道和水面为方块缩景，位置、距离和视野作了艺术化调整。

| 帧号 | 车型 | 取景 |
| --- | --- | --- |
| 0–23 | khlrt 高雄环状轻轨 CAF Urbos 3 | [驳二大义](https://www.krtc.com.tw/KLRT/station_info?n=C12)附近的[港湾意象](https://khh.travel/zh-tw/travel/lightrail-artery/)，红砖仓库、起重机和八五大楼。 |
| 24–47 | dhlrt 新北淡海轻轨行武者号 | [淡水渔人码头](https://www.ntmetro.com.tw/basic/?mode=detail&node=447)，白色[情人桥](https://newtaipei.travel/file/1652/#page=1)、扇形钢索和系泊帆船。 |
| 48–71 | tpbr 台北文湖线 VAL 256 | 剑南路的[美丽华摩天轮](https://www.travel.taipei/zh-tw/media/audio-guide/details/209/)，屋顶上布置 48 个小吊舱和分色灯带。 |
| 72–95 | tpyel 新北环状线一期 | [板桥新板特区](https://newtaipei.travel/zh-tw/attractions/detail/302753)，节日广场的灯树和行政区高楼。 |

影片从 Fine/Urban/pack 和 gallery/catalog.js 加载正式追加包的完整编组模型及共用材质。轨道与近景专为本段建模，四个岸景合计由 12,379 个实体构成。场景灯、楼窗、钢索、树冠和天际线经过独立几何投影。对岸和车体以水面为对称平面再绘制一次，水波使用噪声扰动镜面采样。车漆环境光复用原工程素材。自建方块景观没有使用照片、生成图和第三方游戏资产。画面不含后置的影片字幕，车身上的原始标识保留。

## 制作

需已完成的 Urban 分组、Prism 共享着色器、Fine 纹理和本地渲染环境。源码从 MTR 工作区根目录执行。

```bash
export PYTHONPATH=/tmp/xzpromo/rail:/tmp/xzpromo/deps
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 LP_NUM_THREADS=2
d=Promo/Prism/Island/source/harbor
python3 -B "$d/port.py" test 0 11 23 24 35 47 48 59 71 72 83 95
python3 -B "$d/port.py"
python3 -B "$d/check.py"
```

默认输出到 /tmp/isle/harbor/scene.mp4，设置环境变量 ISLE_HARBOR 可改变工作目录。最终版使用 4 倍多重采样抗锯齿，编码 1920 × 1080，60p，H.264，BT.709，时间基准 1/60000。check.py 读取全部帧，逐一核验时间戳，并用每拍首、中、尾三个样本比较压制前后像素。

本轮拍摄还使用过 retake.py。初次检查发现高雄和淡海五模块列车的尾部可能入画，遂重新渲染第 0–47 帧，保留第 48–95 帧原生四节中运量列车并在关键帧拼接。port.py 已直接按完整编组构建，正常重制全片时无需调用补拍工具。
