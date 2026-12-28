"""Final conform per reel. Overlay a line stop only where there is no physical station sign."""
from linebook import *
import sys,os,json,subprocess as sp,time
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
target=cache/'reels'
target.mkdir(exist_ok=True,parents=True)
full=dict(silver=9,street=16,pixel=4,**{'pass':8},cross=8,yard=16,platform=16,monsoon=8,lake=8,trace=8,freightplus=21,ink=7,sunset=4,dash=20,fly=1)
short=dict(silver=8,cross=4,pixel=4,trace=4,ink=10,sunset=5,dash=12,fly=1)
sheets={'all':full,'short':short}
def starts(v):
 i=0
 for name,count in sheets[v].items():
  yield name,i,count
  i+=count
 assert i==len(keys[v])
def probe(path):
 return json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(path)],stderr=sp.DEVNULL))['streams'][0]
def audit(path,n):
 st=probe(path)
 assert (int(st['nb_frames']),st['width'],st['height'],st['color_space'],st['avg_frame_rate'],st['time_base'],st['pix_fmt'])==(n,1920,1080,'bt709','60/1','1/60000','yuv420p'),(path,st)
def source(ver,name):
 if name in ('trace','fly'):return Path('/tmp/patlas/reels')/(ver+'-'+name+'.mp4')
 return cache/name/(ver+'.mp4')
def out(ver,name):return target/(ver+'-'+name+'.mp4')
S=3
W,H=434,86
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',33*S,index=2)
def station(ver,k):
 c=cars[k]; site=node(ver,k)[0]
 speed=int(c[5]);cc=('#7FFFF0' if speed<100 else '#DAFF91' if speed<200 else '#FFC36F' if speed<310 else '#FF8053')
 layer=Image.new('RGBA',(W*S,H*S))
 pen=ImageDraw.Draw(layer)
 def line(x,y,x1,y1,col,n):pen.line((x*S,y*S,x1*S,y1*S),fill=col,width=round(n*S))
 def disk(x,y,r,col):pen.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=col)
 # Track inset shares the baseline of the sequence number.
 line(16,47,56,47,'#0d1424b0',6)
 line(16,46,56,46,cc,3)
 disk(44,46,11,'#081626e3');disk(44,46,9,cc);disk(44,46,5,'#0f1b2c')
 pen.text((70*S,47*S),site,font=font,anchor='lm',fill='#f7fbff',stroke_width=5,stroke_fill='#070e1cc9')
 return layer.resize((W,H),Image.Resampling.LANCZOS).tobytes()
def render(v,name,i,n,trial=False):
 inp=source(v,name);cnt=(120 if name=='fly' else n*24)
 stream=out(v,name)
 if stream.exists() and inp.exists() and stream.stat().st_mtime>inp.stat().st_mtime and not trial:return True
 if not inp.exists():return False
 try:audit(inp,cnt)
 except (AssertionError,sp.CalledProcessError,KeyError,IndexError):return False
 if name in ('trace','fly','platform','yard'):
  import shutil
  shutil.copyfile(inp,stream)
  print('reused',v,name,cnt,flush=True)
  return True
 raw=stream.with_suffix('.rgba')
 part=stream.with_suffix('.tmp.mp4')
 labels=name not in ('yard','platform')
 if labels:
  with raw.open('wb') as file:
   for key in keys[v][i:i+n]:
    card=station(v,key)
    file.write(card)
    if name=='fly':
     file.write(card*2);file.write(bytes(len(card)*2))
 cmd='ffmpeg -hide_banner -v error -nostdin -y -threads 1 -filter_complex_threads 1 -filter_threads 1'.split()

 cmd+=['-i',str(inp)]
 if labels:
  cmd+=['-f','rawvideo','-video_size',f'{W}x{H}','-framerate','5/2','-pixel_format','rgba','-i',str(raw),'-filter_complex','[0:v][1:v]overlay=310:800:format=yuv420:alpha=straight:repeatlast=1[v]','-map','[v]']
 if trial:
  sp.check_call(cmd+['-frames:v','1',str(stream.with_suffix('.jpg'))])
  return True
 cmd+='-an -c:v libx264 -threads 2 -preset veryfast -crf 13 -maxrate 62M -bufsize 78M -profile:v high -level:v 4.2 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -pix_fmt yuv420p -g 72 -keyint_min 12 -video_track_timescale 60000 -frames:v'.split()+[str(cnt),str(part)]
 start=time.monotonic()
 sp.check_call(cmd);audit(part,cnt)
 part.replace(stream)
 print(v,name,cnt,round(time.monotonic()-start,2),flush=True)
 return True
if __name__=='__main__':
 names=sys.argv[1:]
 for v in ['short','all']:
  for name,i,n in starts(v):
   if names and name not in names:continue
   if not render(v,name,i,n,'test' in names):print(v,name,'waiting',flush=True)
