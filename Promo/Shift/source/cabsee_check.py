from pathlib import Path
import av, numpy as np, os
from PIL import Image
p=Path(os.environ.get('SHIFT_TMP','/tmp/shift'))/'cabsee'
with av.open(str(p/'all.mp4')) as movie:
 assert len(movie.streams.audio)==0
 video=movie.streams.video[0]
 assert (video.width,video.height,video.frames,video.average_rate)==(1920,1080,192,60)
 assert video.codec_context.pix_fmt=='yuv420p'
 video.thread_count=1
 errors=[];diff=[];exposure=[]
 grid=Image.new('RGB',(3*480,8*270))
 for i,f in enumerate(movie.decode(video=0)):
  assert abs(f.time-i/60)<1e-5
  a=f.to_ndarray(format='rgb24')
  b=a[::8,::8].astype('i2')
  exposure.append(np.mean(b))
  if i:diff.append(np.mean(abs(prev-b)))
  prev=b
  if i%24==10:
   im=np.array(Image.open(p/f'f{i:03}.jpg'))
   err=np.mean(abs(im[::8,::8]-b))
   errors.append(err)
  if i%24 in (0,10,20):
   grid.paste(Image.fromarray(a).resize((480,270),Image.Resampling.LANCZOS),(480*((i%24)//10),270*(i//24)))
 assert i==191
 grid.save(p/'summary.jpg',quality=95)
 print('frames',i+1,'duration',video.frames/60)
 print('mean absolute deviation by beat',np.round(errors,2))
 print('frame changes',np.round(np.percentile(diff,[0,5,50,95,100]),2))
 print('change at beat',np.round(diff[23::24],2))
 print('mean luma',np.round(np.percentile(exposure,[0,50,100]),2))
 assert max(errors)<6 and min(diff)>.5 and min(exposure)>15 and max(exposure)<215
