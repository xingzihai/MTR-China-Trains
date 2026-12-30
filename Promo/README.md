# 宣传片制作档案

[当前影片、脚本和素材下载](../film/README.md)　·　[速度总榜](../film/ranking.md)　·　[从第一拍开始制作](../film/handbook.md)

最新一版采用 v1.4.0 的全部 170 款模型，制作程序、逐帧测光和验片数据见 [v1.4.1 原配乐版工程](../film/emblems/README.md)。

下表依照制作顺序整理。目录保留当时的工程名，前期版本使用当时的车辆清单和时码。当前完整版和复剪示例的出场顺序见 [170 款表](../film/edit/170.tsv)与 [64 款表](../film/edit/64.tsv)。

| 环节 | 读什么 | 可以复用的做法 |
| --- | --- | --- |
| 选车与车内功能演示 | [初版制作记录](初版制作记录.md) · [驾驶室动作](source/clips/drive/render_notes.md) | 按车位驱动界面，记录制动、开门、里程与车速 |
| 同机位卡点 | [逐速](Velocity/README.md) | 锚定车头，按速度确定相机位移，控制每拍 24 帧 |
| 转场与视线 | [画风设计](Shift/创作设计.md) · [轨变](Shift/README.md) | 遮挡切换、蓝图扫描、像素化与车窗接力 |
| 叙事节拍 | [万象分镜](Prism/制作分镜.md) · [审片与修改](Prism/Review/审片与修改.md) | 对比镜头长短、追越时机与音乐瞬态 |
| 每城一景与连续配乐 | [Atlas](Prism/Atlas/README.md) · [混音](Prism/Atlas/source/legato/README.md) | 从站点资料推导取景，检查图集边缘、节拍间的音量下陷 |
| 三维环境与景深 | [Focus](Prism/Focus/source/BRIEF.md) | 将建筑、水岸、树木与设施建为方块几何，检查遮挡、反射与视差 |
| 速度榜与场景合成 | [速度表与机位](Prism/Island/README.md) | 按车辆 ID 对齐图鉴、站点、拍号、母带和速度名次 |
| 跟拍与双线竞速 | [运动实测](../film/edit/motion/README.md) · [跟拍机位](../film/edit/camera/README.md) | 从车速换算背景位移，用一条连续轨迹对齐四个车头 |
| 4K 封面 | [渲染步骤](../film/cover/README.md) | 从车体模型分别重建水墨、蓝图、漫画面板，再统一排版 |

## 使用哪些文件

- 当前操作入口在 [film](../film/README.md)。希望从视频回到模型，可下载 [三维图鉴](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.1/MTR-China-Trains-Gallery.zip)。
- 档案保存源码、字幕、文字配音稿、剪辑表、验证方法和旧版网页布局。图像及原镜头在 [Visuals](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Visuals.zip) 与 [Reels](https://github.com/xingzihai/MTR-China-Trains/releases/download/v1.1.0/MTR-China-Trains-Reels.zip) 两个附件。前者的 Promo 目录保留制作时相对路径，后者附有独立清单。
- 旧脚本涉及的临时缓存、已淘汰的版本成片、带配音成片、第三方语音模型、合成语音、私有续作数据和系统依赖没有随源码提交。档案里的旧版时间和测量报告只对应相应实验。原工程常从上一次渲染结果继续处理，请在独立工作目录阅读和测试。
- 当前无旁白版本的重建从 [剪辑工程](../film/edit/README.md) 开始，音乐和拟音的重建从 [声音工程](../film/audio.md) 开始。仓库内的代码与素材使用[分项许可](../LICENSE)。
