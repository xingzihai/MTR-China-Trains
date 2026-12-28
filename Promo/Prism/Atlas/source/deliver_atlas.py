"""The two mixes of a cut use identical video after the first 96 frames."""
from post import *
from journey import cards
def title(ver,voice):
 return home/('Atlas-'+str(len(keys[ver]))+('' if voice else '-Music')+'.mp4')
def track(v,voice):
 return cache/'legato'/(v+('-voice' if voice else '-music')+'.wav')
def paths(v,voice):
 yield old/'ignite'/('intro.mp4' if voice else 'intro-music.mp4'),96
 for name,i,c in starts(v):yield out(v,name),120 if name=='fly' else 24*c
 yield Path('/tmp/prism/segments/table.mp4'),384
def chapters(v):
 names={'货场灯箱':'钢铁与海港','城市银幕':'沿线银幕','新城':'沿线四季','八城一瞬':'沿线四季','双车竞速':'双线竞速','八城骤雨':'雨中的车站','七线十六城':'十六站出库','倒影入夜':'镜桥入夜','停站开门':'站厅与车门','蓝图扫描':'蓝图剖面','穿楼翻梁':'穿楼与翻梁','车窗接力':'流动的窗景'}
 return [(n,names.get(t,t)) for n,t in cards(v=='all')]
def mux(v):
 ch=chapters(v)
 cp=target/(v+'.ffmetadata')
 cp.write_text(';FFMETADATA1\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/60\nSTART={lo}\nEND={hi}\ntitle={t}\n' for (lo,t),(hi,_) in zip(ch,ch[1:])))
 for voice in [False,True]:
  movie=title(v,voice)
  if movie.exists() and all(movie.stat().st_mtime>=q.stat().st_mtime for q,c in paths(v,voice)) and movie.stat().st_mtime>track(v,voice).stat().st_mtime:continue
  files=movie.with_suffix('.ffconcat').name
  listing=target/files
  shots=list(paths(v,voice))
  assert sum(c for q,c in shots)==ch[-1][0]
  for q,c in shots:audit(q,c)
  listing.write_text('ffconcat version 1.0\n'+''.join("file '"+str(q)+"'\nduration %.6f\n"%(c/60) for q,c in shots))
  info='MTR 中国列车追加包 · 轨变 万象 / 沿线 '+str(len(keys[v]))+' 款 · '+('曼波 AI 配音' if voice else '音乐与音效')
  desc='模型离线渲染，站点与线路艺术化呈现 | powered by xingzihai | https://github.com/xingzihai/MTR-China-Trains'
  tmp=movie.with_name('.tmp-'+movie.name)
  sp.run(['ffmpeg','-nostdin','-y','-v','error','-f','concat','-safe','0','-i',listing,'-i',track(v,voice),'-i',cp,'-map','0:v:0','-map','1:a:0','-map_chapters','2','-c:v','copy','-c:a','aac','-ar','48000','-b:a','320k','-metadata','artist=xingzihai','-metadata','title='+info,'-metadata','comment='+desc,'-movflags','+faststart','-video_track_timescale','60000',tmp],check=True)
  audit(tmp,ch[-1][0])
  tmp.replace(movie)
  print(movie.name,movie.stat().st_size,flush=True)
if __name__=='__main__':
 for v in (sys.argv[1:] or ['short','all']):mux(v)
