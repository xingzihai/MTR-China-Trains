"""Verify timeline and output against pre-encode samples and make a small contact sheet."""
import av, os, csv, json, subprocess as sp
import numpy as np
from PIL import Image
from pathlib import Path
w=Path(os.getenv("FOCUS_FREIGHT_OUT","/tmp/pfocus/freightplus"))
fn=w/'all.mp4'
tsv=Path(__file__).resolve().parents[3]/'逐拍表.tsv'
trains='c70 hxd3 25b hxd3c sz11 hz19 dg2 hxd2 hxd1 25g nx70 gq70 wzs1 p70 hxd1c gz3 x70 25k cd18 df4d hxd1d'.split()
with tsv.open(encoding='utf-8-sig') as fp:rows=list(csv.reader(fp,delimiter='\t'))[102:123]
assert [r[-1] for r in rows]==trains
assert [round(float(r[1])*60) for r in rows]==list(range(2520,3024,24))
info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(fn)]))['streams']
assert len(info)==1
s=info[0]
names='width height time_base codec_name color_space color_primaries color_transfer pix_fmt avg_frame_rate nb_frames duration'.split()
values=[s[k] for k in names]
assert values==[1920,1080,'1/60000','h264','bt709','bt709','bt709','yuv420p','60/1','504','8.400000'],values
print(values,flush=True)
thumb=Image.new('RGB',(3*432,7*243))
errs=[]; delta=[]; prev=None
with av.open(str(fn)) as f:
 v=f.streams.video[0];v.thread_count=1
 for j,a in enumerate(f.decode(video=0)):
  assert a.time_base*a.pts*60==j
  y=a.planes[0];p=np.frombuffer(y,dtype=np.uint8,count=y.height*y.line_size).reshape(y.height,-1)[::12,:1920:12].astype('i2')
  if prev is not None:delta.append(np.abs(prev-p).mean())
  assert 11<p.mean()<236 and p.std()>7,j
  prev=p
  if j%24==12:
   k=j//24
   im=a.reformat(format='rgb24',src_colorspace='ITU709',dst_colorspace='ITU709').to_image()
   ref=Image.open(w/('p%02d.jpg'%k))
   got=im.resize(ref.size,Image.Resampling.LANCZOS)
   err=np.abs(np.array(ref,'i2')-np.array(got,'i2')).mean()
   errs.append(err)
   print(k+102,rows[k][3],round(err,3),flush=True)
   thumb.paste(im.resize((432,243),Image.Resampling.LANCZOS),(k%3*432,k//3*243))
assert j==503
thumb.save(w/'review.jpg',quality=95)
print('frames',j+1,'mean delta minimum',min(delta),'maximum difference before compression',max(errs))
assert min(delta)>.19 and max(errs)<8
