"""Inspect exact rate, frames, PTS and key HUD samples against the rendering."""
import av,os,numpy as np
from pathlib import Path
from PIL import Image
work=Path(os.getenv('FOCUS_STREET','/tmp/pfocus/street'))
board=Image.new('RGB',(4*432,4*243))
cuts=Image.new('RGB',(4*336,8*189))
with av.open(str(work/'all.mp4')) as f:
 v=f.streams.video[0];v.thread_count=1
 assert v.width==1920 and v.height==1080 and v.colorspace==1 and v.average_rate==60 and v.frames==384 and v.time_base.denominator==60000
 assert len(f.streams.audio)==0 and v.codec_context.name=='h264' and v.pix_fmt=='yuv420p'
 errs=[];prev=None;diff=[]
 for i,p in enumerate(f.decode(video=0)):
  assert p.pts*p.time_base*60==i
  pl=p.planes[0]
  y=np.frombuffer(pl,dtype='u1',count=pl.line_size*pl.height).reshape(pl.height,-1)[::16,:1920:16].astype('i2')
  assert 18<y.mean()<230
  if prev is not None:diff.append(abs(y-prev).mean())
  prev=y
  if i%24 in (0,23):
   n=i//24
   edge=p.reformat(336,189,format='rgb24',src_colorspace='ITU709').to_ndarray()
   cuts.paste(Image.fromarray(edge),((n%4)*336,(n//4*2+int(i%24==23))*189))
  if i%24==12:
   n=i//24
   s=p.reformat(928,522,format='rgb24',src_colorspace='ITU709').to_ndarray()
   z=np.array(Image.open(work/f'f{i:03}.jpg'))
   errs.append(np.abs(z.astype('i2')-s).mean())
   board.paste(Image.fromarray(s).resize((432,243),Image.Resampling.LANCZOS),((n%4)*432,(n//4)*243))
 board.save(work/'proof.jpg',quality=94,subsampling=0)
 cuts.save(work/'cuts.jpg',quality=94,subsampling=0)
 print('Frames',i+1,'worst mean RGB deviation',max(errs),'min luma change',min(diff))
 assert i==383 and max(errs)<8 and min(diff)>.2
