"""Assemble the new cuts on frame boundaries. No processing of the original releases."""
from deliver import *
import json
D=base/'Prism-154-Impact.mp4'
parent=Path(os.getenv('PRISM_TMP','/tmp/prism'))/'segments'
def cards(full):
 if full:
  return [(0,'磁浮前灯'),(96,'城市银幕'),(312,'电车入城'),(696,'像素四城'),(792,'八城一瞬'),(984,'穿楼翻梁'),(1128,'隧道'),(1176,'七线十六城'),(1560,'停站开门'),(1752,'迎面会车'),(1944,'八城骤雨'),(2136,'倒影入夜'),(2328,'蓝图扫描'),(2520,'货场灯箱'),(2928,'车窗接力'),(3024,'水墨河山'),(3192,'落日镜桥'),(3288,'双车竞速'),(3768,'磁浮飞城'),(3888,'沙盘点灯'),(4272,'')]
 return [(0,'磁浮前灯'),(96,'城市银幕'),(288,'穿楼翻梁'),(384,'像素四城'),(480,'蓝图扫描'),(576,'车窗接力'),(672,'水墨河山'),(816,'落日镜桥'),(936,'破框超车'),(1224,'磁浮飞城'),(1344,'沙盘点灯'),(1728,'')]
def shotlist(full):
 if not full:
  return [('ignite/intro',96),('silver/silver-final',192),('~short-008',96),('draft/short-pixel',96),('draft/short-trace',96),('wash/wash',240),('~short-030',120),('surge/race',288),('fly/fly',120),('~table',384)]
 return [('ignite/intro',96),('silver/long-final',216),('~all-009',384),('draft/all-pixel',96),('scenic/scenic',192),('~all-037',144),('~all-043',48),('yardcity/yardcity',384),('platform/platform',384),('raincity/raincity',192),('nightcity/nightcity',192),('draft/all-trace',192),('cargocity/cargocity',504),('wash/mountains',168),('~all-129',96),('express',600),('~table',384)]
def path_for(x):
 return ((parent/x[1:]) if x.startswith('~') else (d/x)).with_suffix('.mp4')
def instrumental(path):return path.with_stem(path.stem+"-Music")
def process(full,music=False):
 dest=D if full else C
 order=shotlist(full);markers=cards(full)
 if music:
  order[0]=("ignite/intro-music",96); dest=instrumental(dest)
 assert sum(n for _,n in order)==markers[-1][0]
 txt=d/('D.txt' if full else 'C-final.txt')
 if music:txt=txt.with_stem(txt.stem+'-music')
 chapter=txt.with_suffix('.ffmeta')
 paths=[]
 for name,count in order:
  path=path_for(name)
  st=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams'][0]
  assert (st['width'],st['height'],st['time_base'],st['avg_frame_rate'],st['codec_name'],st['color_space'],int(st['nb_frames']))==(1920,1080,'1/60000','60/1','h264','bt709',count),(path,st)
  paths.append(path)
 txt.write_text(''.join("file '"+str(path)+"'\n" for path in paths))
 chapter.write_text(';FFMETADATA1\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/60\nSTART={lo}\nEND={hi}\ntitle={title}\n' for (lo,title),(hi,_) in zip(markers,markers[1:])))
 audio=(d/'voyage/voyage-music.wav' if full else d/'theme-music.wav') if music else (d/'voyage/voyage.wav' if full else B)
 args=['-f','concat','-safe',0,'-i',txt,'-i',audio,'-i',chapter,'-map','0:v:0','-map','1:a:0','-map_chapters',2,'-c:v','copy']
 args+=['-c:a','aac','-b:a','320k','-ar',48000] if full or music else ['-c:a','copy']
 new=dest.with_name('.temp-'+dest.name)
 suffix='154 款全版' if full else '48 款精剪'
 trans(args+['-metadata','artist=xingzihai','-metadata','title=轨变 · 万象 / '+suffix+' · 城市追速'+(' · 纯音乐与音效' if music else ''),'-metadata','comment=追加包模型离线渲染 | 城市意象 | '+('' if music else 'AI 配音 曼波 | ')+'https://github.com/xingzihai/MTR-China-Trains','-movflags','+faststart',new])
 new.replace(dest)
 print(dest,dest.stat().st_size,flush=True)
if __name__=='__main__':
 for v in (sys.argv[1:] or ['C','D']):process(v.startswith('D'),v.endswith('-music'))
