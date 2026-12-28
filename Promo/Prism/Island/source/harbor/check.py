"""Probe and sample the actual file issued from port.py."""
from pathlib import Path
from PIL import Image
import av, subprocess as sp, json, os, numpy as np
w=Path(os.getenv('ISLE_HARBOR','/tmp/isle/harbor'))
file=w/'scene.mp4'
md=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',file]))
assert len(md['streams'])==1
s=md['streams'][0]
fields='codec_name width height pix_fmt avg_frame_rate time_base nb_frames color_primaries color_space color_transfer duration'.split()
values=[s[k]for k in fields]
print(dict(zip(fields,values)))
assert values==['h264',1920,1080,'yuv420p','60/1','1/60000','96','bt709','bt709','bt709','1.600000']
reference=np.load(w/'reference.npz')
sheet=Image.new('RGB',(1536,1152),'#080e19')
last=None;delta=[];errs=[]
with av.open(str(file))as c:
 v=c.streams.video[0];v.thread_count=2
 for i,frame in enumerate(c.decode(video=0)):
  assert frame.pts*60*frame.time_base==i
  y=np.frombuffer(frame.planes[0],np.uint8,count=frame.planes[0].line_size*1080).reshape(1080,-1)[::9,:1920:9].astype('i2')
  assert y.std()>14 and y.mean()>15
  if last is not None:delta.append(abs(y-last).mean())
  last=y
  if str(i) in reference:
   rgb=frame.reformat(format='rgb24',src_colorspace='ITU709').to_ndarray()
   err=np.abs(rgb[::8,::8].astype('i2')-reference[str(i)]).mean()
   errs.append(err)
   row=i//24; col=(0,11,23).index(i%24)
   sheet.paste(Image.fromarray(rgb).resize((512,288),Image.Resampling.LANCZOS),(col*512,row*288))
assert i==95 and len(errs)==12
sheet.save(w/'review.jpg',quality=93,subsampling=0)
print('PTS validated. Minimum frame luma change',round(min(delta),4),'max sampled MAE',round(max(errs),4),flush=True)
assert min(delta)>.15 and max(errs)<8.
