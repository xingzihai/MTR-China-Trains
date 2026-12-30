# 中国列车图鉴 · Emblems

[离线 HTML 下载](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.4.0/ChinaTrains-Emblems.html)　·　[双版本重建](../../../../docs/emblems.md)

本版共 170 款，包含 160 组正视图和 170 组侧视图。拖动竖线对比 v1.3.0 和 v1.4.0 的模型，点击局部图或放大按钮查看细节。输入车型代号后回车可准确定位，例如输入 25G 能直接打开客车，也能在列表中找到包含 25G 车厢的编组。使用斜杠键搜索。实车参考只列出处，查看原始网页需联网。模型图与文字可离线使用。

## 从归档重建

在仓库根目录运行。需要 Python 3.11 或以上、支持 WebP 的 Pillow 与既有图鉴。编组表和 v1.3.0 相同，也能把第二个参数换成 v1.4.0 MTR 4 的 ZIP。

```bash
a=Fine/All/tools/emblems_gallery
python3 "$a/build.py" out/media docs/precision-formations.tsv out/gallery.html --extract docs/ChinaTrains-Emblems.html
```

脚本只读取图鉴里指定代号、角度和扩展名的图片及裁切信息，不执行 HTML 中的代码。每个视角保存一张共用背景，在有差异的位置分别覆盖新旧无损图块。共 330 组对照、1,262 个文件。修改模板或来源说明后，可以复用 out/media 并省略 --extract 参数。

## 更换模型图

准备两个目录 renders/old 与 renders/new，两者相机、光照及分辨率须一致。每个目录包括 170 张以代号命名的 PNG 主图，另有 160 张以代号加 -side.png 命名的侧视图。10 款只有侧视图的车使用主图。编码与组装命令如下。

```bash
a=Fine/All/tools/emblems_gallery
python3 "$a/encode.py" docs/precision.tsv out/media --renders renders --jobs 2
python3 "$a/build.py" out/media docs/precision-formations.tsv out/gallery.html
```

本项目校验车型代号、车厢数、顺序、可见变化记录和图块。编辑车型或更换版本时，应同步维护对应表格和检查项。离线交互测试另需 Python Playwright 与本地 Chromium。

```bash
python3 "$a/smoke.py" out/gallery.html --preview out/gallery.jpg
```

图鉴代码采用 AGPL-3.0-only，模型与素材请遵守[项目许可](../../../../LICENSE)及[字形](../../../detail/LETTERING.md)和[标志](../../../detail/OPERATOR_MARKS.md)的单独署名或许可。
