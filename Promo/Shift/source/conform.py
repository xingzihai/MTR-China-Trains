"""Encode on shot boundaries, then join the same post-intro frames to the two masters."""
from finish import *
stage=D/'segments'
stage.mkdir(exist_ok=True)
def slug(ver,b,talk):
 return ('cue' if talk else 'clean') if b==-1 else f'{ver}-{b:03d}'
def shotfile(ver,b,talk=True):
 return stage/(slug(ver,b,talk)+'.mp4')
def caption(name):
 return {'launch':'轨变','river':'城市之光','gravity':'穿楼翻梁','street':'街角','window':'窗外','alps':'飞雪','span':'跨江','tunnel':'隧道','depot':'多线出库','cabsee':'迎面会车','storm':'雨夜','night':'桥上','trace':'蓝图','freight':'港口货场','race':'双车竞速','atlas':'全线点亮'}[name]
def render_plate(ver,stuff,talk=True):
 b,name,i,j=stuff
 path=shotfile(ver,b,talk)
 track=slug(ver,b,talk)
 if path.exists() and (stage/(track+'.npz')).exists():return
 cmd=['ffmpeg','-y','-nostdin','-v','error','-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r','60','-i','-','-an','-filter_threads','2','-vf','scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p','-c:v','libx264','-threads',os.getenv('ENC_THREADS','6'),'-preset','veryfast','-g','96','-keyint_min','12','-crf','14','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','60000',str(path)]
 p=sp.Popen(cmd,stdin=sp.PIPE)
 golden={}
 t=time.monotonic()
 for n in frames(ver,name,b,i,j):
  paint_frame(ver,n,name,i,j,talk)
  if n%24 in (0,11,23):
   golden[str(n)]=pix[::9,::9,2::-1].copy()
  p.stdin.write(memoryview(pix))
 p.stdin.close();assert p.wait()==0
 assert n+1==j
 np.savez(stage/(track+'.npz'),**golden)
 print(track,name,i,j,round(time.monotonic()-t,1),flush=True)
def mux(ver,talk):
 count=len(sheets[ver])
 voices='mambo' if talk else 'beat'
 manifest=stage/f'concat-{ver}-{voices}.txt'
 manifest.write_text(''.join("file '"+shotfile(ver,b,talk).name+"'\n" for b,*rest in shots(ver)))
 chap=stage/f'titles-{ver}.txt'
 chap.write_text(';FFMETADATA1\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/60\nSTART={i}\nEND={j}\ntitle={caption(name)}\n'for _,name,i,j in shots(ver)))
 name=f'Shift-{count}'+('' if talk else '-Music')+'.mp4'
 path=root/name
 sp.run(['ffmpeg','-y','-nostdin','-v','error','-f','concat','-safe','0','-i',str(manifest),'-i',str(D/f'{ver}-{voices}.wav'),'-i',str(chap),'-map','0:v','-map','1:a','-map_chapters','2','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-metadata','artist=xingzihai','-metadata',f'title=轨变  /  MTR 中国列车 · {count} 款编组'+(''if talk else ' · 无旁白'),'-metadata','comment=模型离线渲染  /  https://github.com/xingzihai/MTR-China-Trains','-movflags','+faststart',str(path)],check=True)
 print(path,path.stat().st_size,flush=True)
def run(ver):
 for s in shots(ver):
  b,name,i,j=s
  if name in external or name=='launch':
   render_plate(ver,s)
   if b==-1:render_plate(ver,s,False)
 for s in shots(ver):
  b,name,i,j=s
  if name in external or name=='launch':continue
  raw=D/f'clip-{ver}-{b}.raw'
  done=time.monotonic()+800
  while not raw.exists() or raw.stat().st_size!=(j-i)*W*H*4:
   if time.monotonic()>done:raise RuntimeError('Missing plate '+str(raw))
   time.sleep(1)
  render_plate(ver,s)
 for talk in [True,False]:mux(ver,talk)
if __name__=='__main__':
 for ver in sys.argv[1:]:run(ver)
