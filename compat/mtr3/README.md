# 中国列车追加包 · MTR 3 + NTE 兼容版

powered by xingzihai　·　[项目仓库](https://github.com/xingzihai/MTR-China-Trains)　·　官方发布免费

## 在游戏中使用

目标环境为 Minecraft Java 1.20.1、Fabric、MTR 3.2.2-hotfix-1 和 [Nemo’s Transit Expansion 0.5.2](https://github.com/zbx1425/mtr-nte)。**需要同时安装 MTR 3 和 NTE。** 列车使用 NTE 的 OBJ 加载和脚本渲染功能。游戏包内不含模组。

1. 在上述实例中打开「选项 → 资源包 → 打开资源包文件夹」，把 `ChinaTrains-All-MTR3-NTE-1.20.1.zip` 原样放进去并启用。不要和 MTR 4 版或重复的自选包同时启用。
2. 打开 MTR 铁路仪表板，在车厂的停车轨选择名称带「[中国]」的车型。首次加载高精度模型可能需要等待，建议先在独立测试世界放一组短编列车。
3. 按随包 TSV 里的建议长度铺设停车轨。MTR 3 按停车轨长度计算车厢数，若多出或少了车厢，请先检查停车轨有效长度。原编组节数下按清单显示每节车，缩短或加长时按实际节数选取中间车。双端驾驶室的车型建议至少留两节。
4. 有轨电车、跨座式单轨、悬挂式空轨和两种磁浮轨道可用 NTE 刷子选择。手持刷子选中轨道后按住 Shift 右击轨道节点。选不到轨道外观时先检查 NTE 的 3D 轨道渲染设置。

| 车型 | 推荐节数 | 每节占格 | 建议停车轨长度 |
| --- | ---: | ---: | ---: |
| 香港港岛电车 | 1 | 9 | 10 格 |
| 武汉光谷空轨 | 2 | 12 | 25 格 |
| 北京 1 号线、成都 3 号线 | 6 | 20 | 121 格 |
| 重庆 3 号线 | 8 | 15 | 121 格 |
| 上海磁浮 | 5 | 26 | 131 格 |
| 复兴号 CR400AF | 8 | 26 | 209 格 |
| HXD3D 牵引 25G | 9 | 25 | 226 格 |

## 移植范围

- 铁路 54 款、地铁 66 款、其他城轨 50 款，共 170 个可选编组。保留 626 个车位定义、原有材质图集、内饰及署名。NTE 在列车创建时按车型加载，重复车厢共享车体数据。
- 车门使用 NTE 提供的每节开门侧及开度，灯组按出库、折返、回库和车门状态切换。584 个车位带动态信息屏，按原面板配置读取线路、终点或下一站。音效使用 MTR 3 内置 a_train 回放配置。
- MTR 3 使用整格车距。脚本按编组总长调整纵向比例和各节位置，转向架随车体运动。急弯和长短混编可能出现车间错位。乘降、驾驶、碰撞与运营沿用 MTR 3 机制，不含 MTR 4 的逐节自由配车、独立转向架和逐门碰撞区域。
- 已做离线脚本与资源检查。尚未在 Minecraft 存档内测试实际显示、乘降、帧率、联机或光影兼容性。建议以测试版分发。

## 重建和自选车型

独立源码包已附三套编组目录和所需的面板几何模块。准备 Python 3.12、NumPy、Pillow，把 [v1.2.0 原版完整 ZIP](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.2.0/ChinaTrains-All-MTR4-1.21.4.zip) 放在源码根目录，或用 `--input` 指向它。以下命令从源码根目录执行。完整构建和自选构建任选其一。

```bash
python3 compat/mtr3/build.py --out complete.zip
python3 compat/mtr3/validate.py complete.zip
python3 compat/mtr3/build.py --keys cr400af hxd3d bj1 smt hkt --out selected.zip
```

构建程序输出 ZIP、同名校验文件和编组表。测试脚本依赖 Bash、JDK 21 或更新版本和已启动过一次的上述 Fabric 实例。用 MC_INSTANCE 和 MC_LIBRARIES 指定实例与游戏库目录。执行 `bash compat/mtr3/tests/check.sh complete.zip` 遍历全部车型，或在末尾加车型代号抽查。脚本调用实际的 MTR 3 车距计算、NTE OBJ 解码器和 Rhino 引擎，模拟线路数据和 GPU 上传，不启动游戏。

参考 [NTE 列车模型](https://github.com/zbx1425/mtr-nte/blob/master/docs/trainmodel.md)、[列车脚本](https://github.com/zbx1425/mtr-nte/blob/master/docs/js-train.md)和[轨道模型](https://github.com/zbx1425/mtr-nte/blob/master/docs/railmodel.md)。程序沿用 AGPL-3.0-only，原创模型与美术沿用 CC BY-NC-SA 4.0，第三方内容遵循各自授权。
