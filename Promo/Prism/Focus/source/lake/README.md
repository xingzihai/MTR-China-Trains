> 制作档案 · 本文保留当时的参数与中间文件名。当前版本请看[速度榜影片及制作工程](../../../../../film/README.md)。

# 夜桥 · 立体沿线

全版 35.6–38.8 秒。8 款列车共 192 帧。

远岸建筑、天际线、斜坡、灯架、台阶、树木、桥梁和列车均在同一个三维空间中绘制。每一拍单独设置岸线位置和方向。远近地物随相机产生视差，水面反射采用镜像视图和时变波纹。沿线场景按站点的代表性景观创作，建筑比例和线路关系按镜头整合，地下线路采用露天展示机位。

| 切入秒 | 列车 | 镜头设计和线路参考 |
|---|---|---|
| 35.6 | 苏州 1 号线 | [东方之门站与金鸡湖](https://jinjilake.sipac.gov.cn/zuixinzixun_article-342-3559.html)，门形建筑下的金色窗灯照进湖面。 |
| 36.0 | 广州 5 号线 | [珠江新城站](https://gz.bendibao.com/ditie/exit_218.shtml)，以江对面的广州塔作为城市远景，紫红色延伸到桥灯。5 号线画面不表示列车停靠广州塔站。 |
| 36.4 | 凤凰磁浮 | [凤凰等待站附近的万名塔与沱江两岸](https://www.fhxww.cn/content/646656/94/12109776.html)，屋檐与灯笼用暖色照亮磁浮车身。 |
| 36.8 | 济南 1 号线 | [济南西站](https://jtt.shandong.gov.cn/art/2019/6/18/art_16285_6569178.html)，以枢纽大厅的金色灯光和舒展的站房屋面作为转场。 |
| 37.2 | 重庆 10 号线 | [曾家岩及嘉陵江跨越段](https://sthjj.cq.gov.cn/zwgk_249/zfxxgkzl/fdzdgknr/hjyxpj/pzgcxx/sljsxmhpxxgg/201901/P020220914562460734710.pdf#page=57)，坡岸层叠灯火与江桥剪影。 |
| 37.6 | 韶山 SS4G | [双节八轴货运机车](https://www.crrcgc.cc/dt/2016-04/22/article_A475AB87D8524ABDA01FE195A9EB10DC.html)，以山区的输电塔和装卸设施表现重载铁路，未绑定具体站点。 |
| 38.0 | 上海 11 号线 | [上海赛车场站](https://english.shanghai.gov.cn/en-Sports-Venues/20261217/158bc6b789a140dca00f3389921b822e.html)，看台伞盖及泛光灯接上方拱索。 |
| 38.4 | 北京 19 号线 | [积水潭站与德胜门的联系](https://yewu.ghzrzyw.beijing.gov.cn/zkdncmsUploadFile/gwzykfile/ueditor/20211229/1476095089720737794.pdf#page=28)，以城楼和水岸垂柳收束，湛蓝扫光接工程线稿。 |

## 实现与复现

[建筑模型](shore.py) 采用方块分层搭建。苏州东方之门用 70 个楼板层形成拱顶，广州塔用扭转桁条和分层环梁构成轮廓。凤凰磁浮镜头里的山坡通过分层杉林和错落楼阁表现高差，重庆嘉陵江布置两层桥面及三角桁架。上海赛车场的伞盖用退台圆盘、斜撑与泛光灯组成。北京德胜门包含箭孔、垛口、城砖、叠瓦和彩色斗拱。

[渲染器](focus.py) 引用原工程的列车网格、贴图、相机、字幕图形和水面投影，替换整个天幕、桥岸及相关光照。移除所有图像生成背景和反光采样，仅保留原车辆着色器的本地环境贴图。使用 [顶点着色器](build.vert) 和 [材质着色器](build.frag) 绘制建筑，4 倍多重采样抗锯齿，保持 1920 × 1080 的原生细节。

在原工程目录保留 PRISM 依赖与缓存。设置好本地 PYTHONPATH 后执行以下命令。

```bash
D=Promo/Prism/Focus/source/lake
export LP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 THREADS=1 MIRROR_AA=4
python3 "$D/focus.py" 11 35 59 83 107 131 155 179
python3 "$D/focus.py" all
python3 "$D/check.py"
```

默认输出目录 /tmp/pfocus/lake，可用 LAKE_TMP 配置。第一条命令仅渲染每拍的中间帧。第二条输出 60 fps 无声画面 all.mp4。第三条检查所有帧的显示时间、亮度变化及倒影，并逐拍抽检首、中、尾帧的颜色，生成 review.jpg 和 edge.jpg。

本轮先渲染第一稿，再单独更新凤凰磁浮和韶山 SS4G 的山岸与设施，成片使用分段编码。这里保留最终模型和一次渲完整段的命令，码流和片段渲染结果可能有细微差别。
