"""Read back all 384 frames and confirm the ordered city railcams."""
import os,csv,ast
import numpy as np, av
from PIL import Image
from pathlib import Path
dst=Path(os.getenv("YARD_TMP","/tmp/pfocus/yard"))
src=Path(__file__).resolve().parent
with (src.parents[2]/'逐拍表.tsv').open(encoding='utf-8-sig') as f:r=list(csv.reader(f,delimiter='\t'))[46:62]
data=ast.parse((src/'yard.py').read_text())
cities=next(s.value.func.value.value.split() for s in data.body if isinstance(s,ast.Assign) and getattr(s.targets[0],"id","")=="cities")
assert all(row[3].startswith(k) and int(row[5])==80 and abs(float(row[1])-(19.6+.4*i))<.001 for i,(row,k) in enumerate(zip(r,cities)))
assert len(r)==len(cities)==16
diff=[];motion=[]
wallproof=Image.new('RGB',(1920,4*248))
def proof(f,i):
 # Read from the shipped 4:2:0 stream. The miniature's 480x238 centre lies to the right of the station sign.
 def plane(k):
  p=f.planes[k];z=2 if k else 1
  data=np.frombuffer(p,'u1',count=p.line_size*p.height).reshape(p.height,-1)
  value=data[:238//z,940//z:1420//z].astype('f')
  return value.repeat(2,0).repeat(2,1) if k else value
 y=(plane(0)-16)*(255/219);u=(plane(1)-128)*(255/224);v=(plane(2)-128)*(255/224)
 rgb=np.stack((y+1.5748*v,y-.18732*u-.46812*v,y+1.8556*u),2)
 wallproof.paste(Image.fromarray(np.clip(rgb+.5,0,255).astype('u1')),(i%4*480,i//4*248))

with av.open(str(dst/'all.mp4')) as movie, np.load(dst/'samples.npz') as gold:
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
  if i%24==11:proof(f,i//24)
  prev=yy
 assert i==383 and len(diff)==48 and max(diff)<6 and min(motion)>.10
 print(f'{i+1} frames 16 city plates 60p BT.709 1920x1080, min delta {min(motion):.3f}, 48/48 reference luma checks max MAE {max(diff):.3f}/255.')
wallproof.save(dst/'wall-proof.jpg',quality=96,subsampling=0)
