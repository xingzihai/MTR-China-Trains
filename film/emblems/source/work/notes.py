from pathlib import Path
import json,subprocess as sp,hashlib,shutil,csv,sys
w=Path(__file__).resolve().parent
u=w/'render/uhd-work'
folder=w/'render/Promo/Prism/UHD/Emblems-4K'
out=folder/'制作记录'
out.mkdir(exist_ok=True,parents=True)
movie,=folder.glob('*.mp4')
meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_format','-show_chapters','-show_streams','-of','json',movie]))
video,audio=meta['streams'][:2]
assert (video['codec_name'],video['profile'],video['width'],video['height'],video['r_frame_rate'],int(video['nb_frames']))==('hevc','Main 10',3840,2160,'60/1',4656)
assert (video['color_primaries'],video['color_transfer'],video['color_space'])==('bt2020','smpte2084','bt2020nc')
assert (audio['codec_name'],audio['channels'],audio['sample_rate'],str(audio['bits_per_raw_sample']))==('alac',2,'48000','24')
assert abs(float(meta['format']['duration'])-77.6)<.0001
assert len(meta['chapters'])==22
dv=next(r for r in video['side_data_list'] if r['side_data_type']=='DOVI configuration record')
assert [dv[k] for k in ('dv_profile','dv_level','dv_bl_signal_compatibility_id','rpu_present_flag')]==[8,9,1,1]
qa=json.loads((u/'qa-final.json').read_text())
conf=json.loads((u/'final.json').read_text())
assert qa['model']=='v1.4.0 Emblems' and not qa['identical']
rates=qa['rate']
assert rates['frames']==4656 and rates['max_1s_mbps']<130
assert len(conf['shots'])==174
with (u/'coverage.tsv').open(encoding='utf-8-sig') as f: shots=list(csv.reader(f,delimiter='\t'))[1:]
assert len(shots)==len(set(r[1] for r in shots))==170 and all(r[8]==qa['model'] for r in shots)
with (u/'motion.tsv').open() as f: motion=list(csv.DictReader(f,delimiter='\t'))
assert len(motion)==43 and all(float(r['median_px_640'])>0 for r in motion)
for s,t in [('coverage.tsv','170款镜头清单.tsv'),('motion.tsv','跟拍方向检查.tsv'),('qa-final.json','解码校验.json')]:
 shutil.copyfile(u/s,out/t)
s=f"""# 轨变 · 万象　Emblems v1.4.0 全片母版

powered by xingzihai　·　[项目主页](https://github.com/xingzihai/MTR-China-Trains)　·　[配套发行版](https://github.com/xingzihai/MTR-China-Trains/releases/tag/v1.4.0)

这份完整版以 Emblems 的 MTR 4 成品包为模型来源，沿用原剪辑中的 170 个出场顺序、22 章、每拍 24 帧及原有风格切换。全片含片头、片尾和延伸镜头共 4,656 帧，全部重新渲染。MTR 3 与 MTR 4 共用本次列车精修成果，宣传片为独立离线渲染，实机运行效果会随游戏环境改变。

## 媒体信息

| 项目 | 成片实测 |
| --- | --- |
| 片长 | 77.600 秒 |
| 画面 | 3840 × 2160，逐行 60 fps，HEVC Main 10，BT.2020 / PQ |
| 动态元数据 | Dolby Vision Profile 8.1，Level 9，单层 HDR10 兼容，{len(conf['shots'])} 段，逐帧 RPU 回读一致 |
| 亮度元数据 | MaxCLL {conf['level6']['max_content_light_level']} cd/m²，MaxFALL {conf['level6']['max_frame_average_light_level']} cd/m² |
| 视频码率 | 平均 {rates['average_mbps']:.2f} Mbps，1 秒滑窗峰值 {rates['max_1s_mbps']:.2f} Mbps |
| 音轨 | ALAC 24 位 / 48 kHz 双声道，每声道 3,724,800 个采样，与原片解码后 PCM 校验值一致 |
| 核显 | Intel Iris Xe，Mesa EGL 渲染和合成，VA-API 硬件编码及解码复核 |

动态元数据按渲染信号测算，未经过杜比认证或专业监视器人工调色验收。SDR 缩略图用于普通屏幕选帧，亮度与 HDR 显示会不同。

## 检查方法

- [镜头清单](170款镜头清单.tsv)列出每拍的车型、起始帧、速度、排名和来源。对应[分镜索引](170款列车分镜索引-SDR.jpg)从最终视频逐车取样。
- 194 组画面编码与封装后的视频内容逐帧核对。全片核显解码，在 256 × 144 的 10 位检查画面中未发现相邻完全重复帧。[解码记录](解码校验.json)保留了视频和无损音频校验值。
- [跟拍检查](跟拍方向检查.tsv)追踪 43 个指定镜头，利用轨道和背景区域的水平光流检验相对运动方向。全部通过原工程的正向中位数判定。
- [抽帧预览](精修版抽帧-SDR.jpg)包含片头、像素画、出库、站厅、驾驶室、货运、磁浮和片尾。
"""
(out/'母版说明.md').write_text(s)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert digest(movie)==qa['sha256']
check=out/'SHA256SUMS.txt'
data=[f"{digest(p)}  {p.relative_to(folder)}" for p in sorted(folder.rglob('*')) if p.is_file() and p!=check]
check.write_text('\n'.join(data)+'\n')
print(qa['sha256'],len(data),'files',movie.stat().st_size)
