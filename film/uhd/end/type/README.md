# 沙盘片尾字层

MTR China Trains · powered by xingzihai

`endtype.apply(rgb, i)` 接收顶端在上的 3840 × 2160 RGB24 画面及沙盘相对帧号 0–383，返回带署名、网址、标题与渐隐的 RGB24 画面。原工程帧 212 的混合系数为 0，后续按原曲线淡入。第 227–370 帧复用同一透明字层，最后 13 帧按原曲线淡出。

`endtype.py` 和 `blend.cpp` 放在同一目录并加入 Python 搜索路径。程序从矢量字形按原始版式和两倍栅格尺寸直接绘制，在 Linux x86-64 上用 g++ 编译单线程 SSSE3 混合函数。如果无法编译，则用 NumPy 合成。需 NumPy、skia-python、Pillow、Noto Sans CJK Bold 和 DejaVu 字体。

如需从仓库源代码重新提取样式，在 MTR-China-Trains 根目录运行 `python3 /path/to/end/type/build.py`。该脚本读取原项目的 Velocity、Shift、Prism 字体和排版函数，按 170 款影片制作工程修正编组数，再与 `assembly.inc` 合并成 `endtype.py`。合成过程不读取旧版成片和截图。
