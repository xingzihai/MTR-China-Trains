"""Review every frame in the night cut and sample the eight raw camera references."""
from pathlib import Path
import av, csv, numpy as np, os
from PIL import Image
where=Path(os.environ.get('RAIN_CITY_TMP','/tmp/prism-firstwatch/raincity'))
target=['tj1','cc1','nj1','wh2','heb1','wl1','wu2','xm1']
with (Path(__file__).resolve().parents[2]/'逐拍表.tsv').open(encoding='utf-8-sig') as f:
 rows=list(csv.reader(f,delimiter='\t'))[1:]
rows=[r for r in rows if 32.4<=float(r[1])<35.6]
assert target==[v[-1]for v in rows] and {int(v[5])for v in rows}=={80}
board=Image.new('RGB',(1028,1164),'#131c2c')
changes=[];errs=[]
with av.open(str(where/'raincity.mp4')) as mov:
 v=mov.streams.video[0]
 assert not mov.streams.audio and v.time_base*60000==1
 assert (v.width,v.height,v.average_rate,v.frames,v.colorspace,v.pix_fmt,v.name)==(1920,1080,60,192,1,'yuv420p','h264')
 v.thread_count=1
 for i,fr in enumerate(mov.decode(video=0)):
  assert fr.pts*v.time_base*60==i
  p=fr.planes[0]
  a=np.frombuffer(p,dtype='u1',count=p.line_size*p.height).reshape(p.height,-1)[::14,:1920:14].astype('i2')
  assert 22<a.mean()<204 and a.std()>10
  if i>0:changes.append(abs(a-last).mean())
  last=a
  if i%24==12:
   j=i//24
   f=fr.reformat(width=896,height=504,format='rgb24')
   im=Image.fromarray(f.to_ndarray())
   board.paste(im.resize((512,288),Image.Resampling.LANCZOS),(516*(j%2),292*(j//2)))
   jpg=Image.open(where/(target[j]+'.jpg'))
   yy=jpg.convert('L').resize((128,72),Image.Resampling.LANCZOS)
   near=im.convert('L').resize((128,72),Image.Resampling.LANCZOS)
   errs.append(abs(np.asarray(yy,'i2')-np.asarray(near,'i2')).mean())
 assert i==191 and len(errs)==8 and len(changes)==191
board.save(where/'review.jpg',quality=94,subsampling=0)
print('192 frames, 60p 1080, BT.709, 60000 timescale, no audio. Minimum temporal luma change %.3f, max luma MAE %.3f.'%(min(changes),max(errs)))
assert min(changes)>.3 and max(errs)<10
