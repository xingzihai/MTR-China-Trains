"""Decode every frame, check PTS and compare against the uncompressed scene."""
from pathlib import Path
import subprocess as sp
import json
from PIL import Image
import numpy as np
import av
from hashlib import sha256
base=Path(__file__).resolve().parent
folder=Path('/tmp/isle/city')
shot=folder/'scene.mp4'
s=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',shot]))['streams']
assert len(s)==1
assert tuple(s[0][k] for k in 'codec_name pix_fmt width height avg_frame_rate time_base color_space color_transfer color_primaries nb_frames'.split())==('h264','yuv420p',1920,1080,'60/1','1/60000','bt709','bt709','bt709','144')
pic=Image.new('RGB',(1620,1824))
gold=np.load(folder/'all.npz')
samples=[]
step=[]
prior=None
with av.open(str(shot)) as f:
 f.streams.video[0].thread_count=2
 for n,fr in enumerate(f.decode(video=0)):
  assert fr.pts*fr.time_base*60==n
  Y=np.frombuffer(fr.planes[0],dtype='u1').reshape(fr.height,-1)[:,:1920]
  ref=Y[::6,::6].astype(np.float32)
  assert 10<ref.mean()<222 and ref.std()>8
  if n:step.append(np.abs(prior-ref).mean())
  prior=ref
  if str(n) in gold:
   ix=['0','11','23'].index(str(n%24))
   sample=fr.reformat(format='rgb24',src_colorspace='ITU709').to_image()
   err=np.abs(np.asarray(sample)[::9,::9].astype('f')-gold[str(n)]).mean()
   samples.append(err)
   thumb=sample.resize((540,304),Image.Resampling.LANCZOS)
   pic.paste(thumb,(ix*540,n//24*304))
assert n==143 and 18==len(samples)
assert min(step)>.45 and max(samples)<6,(min(step),max(samples))
pic.save(folder/'review.jpg',quality=95,subsampling=0)
report=f'Scene only · 144 frames · 2.4 s · 60 fps H.264 · BT.709 1920 × 1080 · 1/60000\nMinimum luma delta {min(step):.3f}/255, maximum sampled RGB MAE {max(samples):.3f}/255 over 18 frames\nSHA-256 {sha256(shot.read_bytes()).hexdigest()}\n'
(base/'check.txt').write_text(report)
print(report)
