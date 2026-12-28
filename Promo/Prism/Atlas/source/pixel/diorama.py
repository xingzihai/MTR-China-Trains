"""Native 384×216 pixel-art stage. Reuse the velocity buffer and near layers of the arcade shot."""
import os,sys
from pathlib import Path
os.environ['TRIAL_TMP']='/tmp/patlas/pixel'
import district as d
import numpy as np
from PIL import Image
import subprocess as sp
from prism import pix, spare, stamp, smooth,save
import draft
import inspect
stage=Path('/tmp/patlas/pixel'); folder=Path(__file__).resolve().parent
def tiles():
 bg=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(folder/'arcade.png'),'-filter_threads','1','-f','rawvideo','-pix_fmt','rgb24','-'])
 bg=np.frombuffer(bg,'u1').reshape(887,1774,3)
 y=[0,222,443,665,887]
 for j,k in enumerate(d.keys['all']+d.keys['short']):
  x=887*(j%2)+4
  I=np.ascontiguousarray(bg[y[j//2]+3:y[j//2+1]-4,x:x+878])
  buf=sp.check_output(['ffmpeg','-v','error','-threads','1','-f','rawvideo','-s',str(I.shape[1])+'x'+str(I.shape[0]),'-pix_fmt','rgb24','-i','-','-filter_threads','1','-vf','scale=451:137:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],input=I.tobytes())
  yield k,buf
store=dict(tiles())
src=inspect.getsource(d.render)
src=src[:src.index(' layer(cloud')]+src[src.index(' # Animated river'):]
src=src.replace('frame=sky.copy()',"""frame=sky.copy()
 pan=(i%24-12)
 anchor={'bjy':43,'sjt':12,'gzh':14,'szlh':34,'cd3':9,'sh2':10,'wu2':10,'gz5':20}[k]
 start=max(2,round(anchor-pan*.54))
 far=Image.frombytes('RGB',(451,137),store[k])
 frame.paste(far,(-start,11 if k=='cd3' else 0))""").replace('for j in range(99)','for j in range(18)')
exec(src,dict(d.__dict__,store=store),env:={})
for v in ('all','short'):
 prev='test' in sys.argv
 sheet=Image.new('RGB',(768,432))
 scene=d.scene(v=='short')
 if not prev:
  pipe=sp.Popen('ffmpeg -v error -nostdin -y -f rawvideo -pixel_format bgra -video_size 1920x1080 -framerate 60 -i - -an -c:v libx264 -preset veryfast -crf 13 -threads 1 -filter_threads 1 -vf scale=out_color_matrix=bt709,format=yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -g 96 -video_track_timescale 60000'.split()+[str(stage/(v+'.mp4'))],stdin=sp.PIPE)
 for i in ([12,36,60,84] if prev else range(96)):
  frame=env['render'](scene,v,i)
  if i%24==12:sheet.paste(frame,(384*((i//24)%2),216*(i//48)))
  if prev:continue
  m=np.asarray(frame)
  pix.reshape(216,5,384,5,4)[:,:,:,:,2::-1]=m[:,None,:,None,:];pix[:,:,3]=255
  start=384 if v=='short' else 696
  if v=='short' and i>=83:
   spare[:]=pix
   draft.so.digital(pix,spare,smooth((i-83)/12))
  stamp(v,'arcade',start+i,start,start+96,True)
  if i%24==12:save(stage/f'{v}-{i:02}.jpg',672)
  pipe.stdin.write(memoryview(pix))
 sheet.save(stage/(v+'.png'));print(v,'checked',flush=True)
 if not prev:
  pipe.stdin.close();assert pipe.wait()==0
