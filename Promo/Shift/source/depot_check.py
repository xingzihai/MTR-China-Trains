"""Decode the yard footage, match frame times, source order and rendered reference stills."""
from pathlib import Path
import os, csv
from PIL import Image
import av
import numpy as np
source=Path(__file__).resolve().parent
work=Path(os.environ.get('SHIFT_TMP','/tmp/shift'))/'depot'
with (source.parents[1]/'Velocity/车型与速度来源.tsv').open(encoding='utf-8-sig') as table:
 rows=list(csv.reader(table,delimiter='\t'))[46:62]
expected=[r[-1] for r in rows]
assert len(expected)==16
assert all(int(round(float(row[1])*60))==1176+i*24 and row[5]=='80' for i,row in enumerate(rows))
code=(source/'depot.py').read_text(encoding='utf-8')
assert code.split("roster='",1)[1].split("'",1)[0].split()==expected
with av.open(str(work/'all.mp4')) as movie:
 stream=movie.streams.video[0]
 stream.codec_context.thread_count=1
 assert len(movie.streams.audio)==0
 assert stream.average_rate==60 and stream.width==1920 and stream.height==1080
 assert stream.format.name=='yuv420p'
 assert stream.codec_context.name=='h264' and stream.colorspace==1
 sheet=Image.new('RGB',(480*4,270*4))
 scores=[]
 for i,frame in enumerate(movie.decode(video=0)):
  assert frame.time_base*frame.pts*60==i
  if i%24==10:
   photo=frame.to_image().resize((960,540),Image.Resampling.LANCZOS)
   ref=Image.open(work/f'qa{i:03d}.jpg')
   score=float(np.mean(np.abs(np.asarray(photo,dtype='i2')-np.asarray(ref,dtype='i2'))))
   assert score<8.,(i,score)
   scores.append(score)
   n=i//24
   sheet.paste(photo.resize((480,270),Image.Resampling.LANCZOS),(480*(n%4),270*(n//4)))
 assert i+1==384 and len(scores)==16
 sheet.save(work/'yard-check.jpg',quality=94,subsampling=0)
 print('depot 1920x1080 H264 bt709 yuv420p 60fps 384 frames, 6.400s, 16/16 index and still matches, max RGB MAE',round(max(scores),3))
 print(*expected)
