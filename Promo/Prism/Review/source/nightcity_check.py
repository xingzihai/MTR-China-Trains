from pathlib import Path
import os,csv
import av
import numpy as np
from PIL import Image
src=Path(__file__).resolve().parent
dest=Path(os.getenv('TRIAL_TMP','/tmp/prism-firstwatch'))/'nightcity'
with (src.parents[1]/'逐拍表.tsv').open(encoding='utf-8-sig') as f:
 rows=[r for r in list(csv.reader(f,delimiter='\t'))[1:] if 35.6<=float(r[1])<38.8]
assert [r[-1]for r in rows]=='su1 gz5 fhm jn1 cq10 ss4g sh11 bj19'.split()
assert [int(r[5]) for r in rows]==[80,90,100,100,100,100,100,100]
b=Image.new('RGB',(1280,1440))
edge=Image.new('RGB',(600,1536))
with av.open(str(dest/'nightcity.mp4')) as f:
 v=f.streams.video[0];v.thread_count=1
 assert v.frames==192 and v.width==1920 and v.height==1080 and v.colorspace==1 and v.average_rate==60 and v.time_base*60000==1
 dif=[]
 for i,fr in enumerate(f.decode(video=0)):
  assert fr.pts*v.time_base*60==i
  p=fr.planes[0]
  y=np.frombuffer(p,np.uint8,count=p.line_size*p.height).reshape(p.height,-1)[::16,:1920:16].astype('i2')
  if i:dif.append(abs(y-prev).mean())
  prev=y
  if i%24 in (0,11,23):
   frame=Image.fromarray(fr.reformat(width=1200,height=675,format='rgb24').to_ndarray())
   tile=frame.crop((0,0,400,384)).resize((200,192),Image.Resampling.LANCZOS)
   edge.paste(tile,((i%24//11)*200,(i//24)*192))
  if i%24==11:
   raw=fr.reformat(width=640,height=360,format='rgb24').to_ndarray()
   b.paste(Image.fromarray(raw),((i//24)%2*640,(i//48)*360))
 assert len(dif)==191 and min(dif)>.25
 print(v.frames,v.average_rate,min(dif),flush=True)
b.save(dest/'review.jpg',quality=94,subsampling=0)
edge.save(dest/'edge.jpg',quality=95,subsampling=0)
