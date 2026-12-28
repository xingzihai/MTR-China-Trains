"""Check the first-person lens cut and export the actual encoded review sheet."""
from pathlib import Path
import os,av,numpy as np
from PIL import Image
work=Path(os.getenv('IGNITE_TMP','/tmp/prism-firstwatch/ignite'))
grid=[0,7,16,23,24,32,38,46,48,55,62,70,73,75,78,80,81,82,88,95]
board=Image.new('RGB',(4*400,5*225))
with av.open(str(work/'intro.mp4')) as mov:
 assert not mov.streams.audio
 v=mov.streams.video[0];v.thread_count=2
 assert v.average_rate==60 and v.frames==96 and v.time_base*60000==1
 assert (v.width,v.height,v.pix_fmt,v.colorspace)==(1920,1080,'yuv420p',1)
 diff=[];lum=[]
 for i,f in enumerate(mov.decode(video=0)):
  assert f.pts*f.time_base*60==i
  p=f.planes[0]
  a=np.frombuffer(p,np.uint8,count=p.line_size*p.height).reshape(p.height,-1)[::10,:1920:10].astype('i2')
  if i:diff.append(np.abs(a-prev).mean())
  prev=a;lum.append(a.mean())
  if i in grid:
   j=grid.index(i)
   board.paste(Image.fromarray(f.reformat(width=400,height=225,format='rgb24').to_ndarray()),(j%4*400,j//4*225))
 assert i==95 and min(diff)>.3 and min(lum)>13 and max(lum)<229
 print('96 frames BT.709 1920x1080/60p. Min delta, min & max luma:',min(diff),min(lum),max(lum))
board.save(work/'decoded.jpg',quality=96,subsampling=0)
