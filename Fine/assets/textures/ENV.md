# 三维看车 · 城市环境反射

离线查看器使用 Andreas Mischok 拍摄的 [Canary Wharf](https://polyhaven.com/a/canary_wharf) 全景。伦敦金丝雀码头的玻璃幕墙、浅蓝色云层和灰色铺地为车窗与金属表面提供反射参考。该图仅用于预览，不能代表任何一条中国线路的沿线实景。

[Poly Haven 许可说明](https://polyhaven.com/license)将该素材以 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 发布。可查阅[原始文件清单](https://api.polyhaven.com/files/canary_wharf)或下载[已进行色调映射的 8K JPG](https://dl.polyhaven.org/file/ph-assets/HDRIs/extra/Tonemapped%20JPG/canary_wharf.jpg)。

## 本地文件

- `env.jpg` 是由上述 8192 × 4096 JPG 使用 FFmpeg 的 Lanczos 滤镜缩至 2048 × 1024 的 8 位等距柱状投影全景，保留原朝向和 2∶1 画幅。它使用标准动态范围，不能还原原始 HDRI 中的绝对亮度。
- `../../Urban/gallery/env.js` 以 Base64 封装同一张 JPG，供浏览器直接从本地文件打开时使用，不需要联网。

## 重新生成

在本目录下运行以下命令，输入文件为从上方链接取得的 `canary_wharf.jpg`。先将已有的输出文件移至别处保存。

```bash
ffmpeg -n -i canary_wharf.jpg -vf scale=2048:1024:flags=lanczos -frames:v 1 -q:v 2 -pix_fmt yuvj444p env.jpg
{
  printf "window.environment='data:image/jpeg;base64,"
  base64 -w0 env.jpg
  printf "';\n"
} > ../../Urban/gallery/env.js
```
