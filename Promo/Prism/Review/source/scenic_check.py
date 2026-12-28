"""Verify 8 districts, shot order, actual encoded contact sheet and motion."""
import os,csv
from pathlib import Path
from PIL import Image
import av,numpy as np
work=Path(os.getenv('SCENIC_TMP','/tmp/prism-firstwatch/scenic'))
rows=list(csv.reader((Path(__file__).resolve().parents[2]/'逐拍表.tsv').open(encoding='utf-8-sig'),delimiter='\t'))[30:38]
assert [x[-1]for x in rows]=='lr5 sy ha hs njql ts gzhp sytr'.split()
assert all(float(x[1])==round(13.2+i*.4,1) and int(x[5])==70 for i,x in enumerate(rows))
with av.open(str(work/'scenic.mp4')) as vid:
 v=vid.streams.video[0]
 assert (v.width,v.height,v.average_rate,v.frames,v.name,v.pix_fmt,v.colorspace)==(1920,1080,60,192,'h264','yuv420p',1)
 assert v.time_base*60000==1 and not vid.streams.audio
 v.thread_count=1
 ref=Image.open(work/'scenic.jpg')
 board=Image.new('RGB',(1120,1260))
 motion=[];errs=[]
 for n,f in enumerate(vid.decode(video=0)):
  assert f.pts*f.time_base*60==n
  p=f.planes[0];y=np.frombuffer(p,np.uint8,count=1080*p.line_size).reshape(1080,-1)[::13,:1920:13].astype('i2')
  if n:motion.append(abs(y-prev).mean())
  prev=y
  if n%24==11:
   frame=Image.fromarray(f.reformat(width=560,height=315,format='rgb24').to_ndarray())
   x0=(n//24%2)*560;y0=(n//48)*315
   board.paste(frame,(x0,y0))
   errs.append(np.abs(np.asarray(frame,'i2')-np.asarray(ref.crop((x0,y0,x0+560,y0+315)),'i2')).mean())
 assert n==191 and len(errs)==8 and min(motion)>.1 and max(errs)<10,(n,min(motion),errs)
 board.save(work/'check.jpg',quality=95,subsampling=0)
 print('Scenic: 8/8 cities 70 km/h beat order | H264 1080p60 192/192 PTS BT709 no audio | min motion %.2f/255 | max RGB deviation %.2f/255'%(min(motion),max(errs)))
