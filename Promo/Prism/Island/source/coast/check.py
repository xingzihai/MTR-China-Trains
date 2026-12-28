"""Verify decoded 60p timing and compare start/middle/end samples with renderer."""
import os,av,hashlib
from pathlib import Path
from PIL import Image
import numpy as np
work=Path(os.getenv('COAST_TMP','/tmp/isle/coast'))
src=work/'scene.mp4'
m=av.open(str(src)); assert len(m.streams)==1
v=m.streams.video[0];v.thread_count=2;v.thread_type='AUTO'
assert v.average_rate==60 and str(v.time_base)=='1/60000'
assert v.frames==144 and (v.width,v.height)==(1920,1080)
assert v.format.name=='yuv420p' and v.codec_context.name=='h264'
pic=Image.new('RGB',(480*3,270*6))
best=Image.new('RGB',(640*2,360*3))
mae=[];steps=[];last=None
for i,f in enumerate(m.decode(video=0)):
 assert f.pts==i*1000
 plane=f.planes[0]
 y=np.frombuffer(plane,np.uint8,count=plane.line_size*1080).reshape(1080,-1)[:,:1920]
 sample=y[::6,::6].astype('i2')
 assert 20<sample.mean()<235
 if last is not None:steps.append(np.abs(last-sample).mean())
 last=sample
 if i%24 in (0,11,23):
  im=f.reformat(format='rgb24',src_colorspace='ITU709').to_image()
  ref=Image.open(work/f'f{i:03d}.jpg')
  e=np.mean(np.abs(np.asarray(im)[::4,::4].astype('i2')-np.asarray(ref)[::4,::4]))
  mae.append(e)
  k=i//24
  pic.paste(im.resize((480,270),Image.Resampling.LANCZOS),((0,11,23).index(i%24)*480,k*270))
  if i%24==11:best.paste(im.resize((640,360),Image.Resampling.LANCZOS),(k%2*640,k//2*360))
assert i==143 and min(steps)>.18 and max(mae)<9.
pic.save(work/'cuts.jpg',quality=95,subsampling=0)
best.save(work/'review.jpg',quality=96,subsampling=0)
print('6 × 24 frames, 60p, 1080p timebase 1/60000. 18 samples max MAE',round(max(mae),3),'min motion',round(min(steps),3))
print(src,hashlib.sha256(src.read_bytes()).hexdigest())
