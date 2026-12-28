"""Read back all 384 frames and confirm the ordered city railcams."""
import os,csv,ast
import numpy as np, av
from pathlib import Path
dst=Path(os.getenv("YARDCITY_TMP","/tmp/prism-firstwatch/yardcity"))
src=Path(__file__).resolve().parent
with (src.parents[1]/'逐拍表.tsv').open(encoding='utf-8-sig') as f:r=list(csv.reader(f,delimiter='\t'))[46:62]
data=ast.parse((src/'yardcity.py').read_text())
cities=next(s.value.func.value.value.split() for s in data.body if isinstance(s,ast.Assign) and getattr(s.targets[0],"id","")=="cities")
assert all(row[3].startswith(k) and int(row[5])==80 and abs(float(row[1])-(19.6+.4*i))<.001 for i,(row,k) in enumerate(zip(r,cities)))
assert len(r)==len(cities)==16
diff=[];motion=[]
with av.open(str(dst/'yardcity.mp4')) as movie, np.load(dst/'yardcity.npz') as gold:
 v=movie.streams.video[0]
 assert len(movie.streams)==1 and (v.frames,v.width,v.height,v.average_rate,v.time_base*60000,v.colorspace,v.name,v.pix_fmt)==(384,1920,1080,60,1,1,'h264','yuv420p')
 v.thread_count=1
 for i,f in enumerate(movie.decode(v)):
  assert f.pts*f.time_base*60==i
  p=f.planes[0]
  yy=np.frombuffer(p,'u1',count=p.line_size*p.height).reshape(p.height,-1)[::9,:1920:9].astype('i2')
  if i:motion.append(np.abs(prev-yy).mean())
  if i%24 in (0,11,23):
   ref=gold[str(1176+i)]
   lum=16.+(219./255.)*(.2126*ref[:,:,0]+.7152*ref[:,:,1]+.0722*ref[:,:,2])
   diff.append(np.abs(lum-yy).mean())
  prev=yy
 assert i==383 and len(diff)==48 and max(diff)<6 and min(motion)>.10
 print(f'{i+1} frames 16 city plates 60p BT.709 1920x1080, min delta {min(motion):.3f}, 48/48 reference luma checks max MAE {max(diff):.3f}/255.')
