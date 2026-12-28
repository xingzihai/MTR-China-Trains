"""Mux the two 1080p masters with chapter points."""
from pathlib import Path
import subprocess as sp,os
src=Path(__file__).resolve().parent
promo=src.parent
edit=Path(os.environ.get('FILM_TMP','/tmp/xzpromo'))/'edit'
chap=[(0,'下一站，你的世界'),(12,'高速与城际'),(32,'走进动卧'),(36,'机车与客货车辆'),(58,'客室铭牌与离线试驾'),(72,'四十四城地铁'),(84,'成都的熊猫吊环'),(88,'城市通勤'),(104,'隧道进站'),(108,'末班车'),(120,'有轨电车'),(144,'跨座与悬挂单轨'),(154,'磁浮列车'),(162,'五种轨道'),(166,'安装追加包'),(172,'查看编组清单'),(176,'下一站，你的世界')]
(edit/'chapters.txt').write_text(';FFMETADATA1\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={a*1000}\nEND={b*1000}\ntitle={t}\n' for (a,t),(b,_) in zip(chap,chap[1:]+[(180,None)])))
(promo/'章节.txt').write_text(''.join(f'{s//60:02}:{s%60:02}  {z}\n' for s,z in chap))
(promo/'无旁白版字幕.srt').write_text((promo/'中文字幕.srt').read_text().replace('曼波！','',1))
for variant,suffix,extra in [('mix','','曼波 AI 合成配音'),('clean','-instrumental','音乐与环境音')]:
 infile=(edit/'concat.txt').read_text()
 if variant=='clean':infile=infile.replace('part000.mp4','clean/part000.mp4')
 (edit/'mux.txt').write_text(infile)
 sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(edit/'mux.txt'),'-i',str(edit/(variant+'.wav')),'-f','ffmetadata','-i',str(edit/'chapters.txt'),'-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-metadata','title=下一站，你的世界｜中国列车追加包 · '+extra,'-metadata','artist=xingzihai','-metadata','comment=https://github.com/xingzihai/MTR-China-Trains   |   模型离线渲染与离线试驾','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-metadata:s:a:0','language=zho' if variant=='mix' else 'language=und','-movflags','+faststart',str(promo/('MTR-China-Trains-v1.0.0'+suffix+'.mp4'))],check=True)
