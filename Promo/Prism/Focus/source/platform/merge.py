"""Assemble lightbox cuts and verify packet/decoded frames against sampled masters."""
from pathlib import Path
import os,av,subprocess as sp,numpy as np
from PIL import Image
dst=Path(os.getenv('PLATFORM_FOCUS_TMP','/tmp/pfocus/platform'))
movies=['station','windscreen']
references={}
for name in movies:
 with np.load(dst/(name+'.npz')) as ref:references.update(ref)
txt=dst/'takes.txt'
txt.write_text(''.join("file '"+str(dst/(k+'.mp4'))+"'\n" for k in movies))
sp.check_call(['ffmpeg','-v','error','-nostdin','-y','-f','concat','-safe','0','-i',txt,'-map','0:v','-c:v','copy','-video_track_timescale','60000',dst/'staged.mp4'])
(dst/'staged.mp4').replace(dst/'all.mp4')
print("Merged",flush=True)
sheet=Image.new('RGB',(4*464,4*261))
motion=[];err=[]
with av.open(str(dst/'all.mp4')) as src:
 v=src.streams.video[0];v.thread_count=1
 assert not src.streams.audio
 assert v.width==1920 and v.height==1080 and v.frames==384 and v.time_base*60000==1 and v.average_rate==60
 assert v.name=='h264' and v.colorspace==1
 for n,f in enumerate(src.decode(video=0)):
  assert f.pts*v.time_base*60==n
  y=np.frombuffer(f.planes[0],np.uint8,count=f.planes[0].line_size*1080).reshape(1080,-1)[::8,:1920:8].astype('i2')
  if n:motion.append(abs(y-last).mean())
  last=y
  if str(n) in references:
   rgb=f.to_ndarray(format='rgb24')
   err.append(abs(rgb[::9,::9].astype('i2')-references[str(n)]).mean())
   if n%24==10:
    j=n//24
    sheet.paste(Image.fromarray(rgb).resize((464,261),Image.Resampling.LANCZOS),(j%4*464,j//4*261))
    print('beat',j+62,max(err),flush=True)
print(n+1,len(err),min(motion),max(err))
assert n==383 and len(err)==48 and min(motion)>.15 and max(err)<12
sheet.save(dst/'review.jpg',quality=93,subsampling=0)
