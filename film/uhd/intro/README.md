# 磁浮前灯 · 4K 开场

全片 0 至 95 帧，时长 1.6 秒，3840 × 2160，逐行 60 帧/秒。直接从 v1.2.0 的 Fine/Urban 生成上海磁浮头车 curban_smt_head 和中间车 curban_smt_mid 场景，共 148,448 个三角面。记录 models.sha256 包含本次编组资源的校验值。

- 使用 Promo/Shift/source/launch.py 的车辆和隧道、Promo/Prism/Review/source/ignite.py 的前照灯轨迹与转场。着色器直接写入 UHD 帧缓冲。两段摄像机的焦距按像素尺寸等比例调整，4× MSAA、4096² 阴影和 8× 各向异性过滤。
- 自第 40 帧起，按原始快门位置计算三次独立的三维时间采样。片头青蓝光晕、胶片齿孔、蓝图接触印样和立柱掠过效果等保留原切点，印刷颗粒、车灯和原版标题按 UHD 尺寸重绘。片名和 170 款字幕采用无旁白版文字。
- 旧片只供 verify.py 对比，render.py 无需旧片。帧号从 000 到 095，正向无损 RGB PNG 已含片头标题，待合片阶段做 HDR 处理。

## 重建与检查

在已构建完整车型的 MTR-China-Trains 仓库根目录运行以下命令。将 UHD 设为包含本目录的工作目录。需要 Intel EGL、ModernGL、Skia、Pillow、NumPy、libdeflate、g++ 和项目原配置中的字体。其他机器请按实际逻辑核调整 MTR_CPUS。

```bash
sha256sum -c "$UHD/intro/models.sha256"
bash "$UHD/intro/run.sh"
```

脚本会跳过已完成的帧。更换资产后请在新的空输出目录中执行。verify.py --full 检查帧数、尺寸、颜色通道及重复帧。若相邻 ref 目录中有旧版画面缩略图 0000.jpg 到 0095.jpg，另输出对位统计和哈希到 checks.tsv。不加 --full 可生成八组对照图。

powered by xingzihai
