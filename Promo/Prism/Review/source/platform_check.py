"""Verify the encoded city lightbox reel."""
import os,av,numpy as np
from pathlib import Path
from PIL import Image
p=Path(os.getenv('PLATFORM_TMP','/tmp/prism-firstwatch/platform'))
out=Image.new('RGB',(4*464,4*261))
motion=[];err=[]
with av.open(str(p/'platform.mp4')) as src,np.load(p/'platform.npz') as refs:
 v=src.streams.video[0];v.thread_count=1
 assert not src.streams.audio
 assert v.width==1920 and v.height==1080 and v.frames==384 and v.time_base*60000==1 and v.average_rate==60
 assert v.name=='h264' and v.colorspace==1
 for n,f in enumerate(src.decode(video=0)):
  assert f.pts*v.time_base*60==n
  y=np.frombuffer(f.planes[0],np.uint8,count=f.planes[0].line_size*1080).reshape(1080,-1)[::8,:1920:8].astype('i2')
  if n:motion.append(abs(y-last).mean())
  last=y
  if str(n) in refs:
   rgb=f.to_ndarray(format='rgb24')
   err.append(abs(rgb[::9,::9].astype('i2')-refs[str(n)]).mean())
   if n%24==10:
    j=n//24
    out.paste(Image.fromarray(rgb).resize((464,261),Image.Resampling.LANCZOS),(j%4*464,j//4*261))
print(n+1,len(err),min(motion),max(err))
assert n==383 and len(err)==48 and min(motion)>.15 and max(err)<12
out.save(p/'approved.jpg',quality=93,subsampling=0)
