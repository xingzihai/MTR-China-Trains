"""Verify timings and handoff frame selections using the actual distribution-sized plate."""
from pathlib import Path
import subprocess as sp
import numpy as np
import os,sys,json
from PIL import Image
d=Path(os.getenv('CROSS_TMP','/tmp/patlas/cross'))
def verify(v):
 movie=d/(v+'.mp4')
 n={'short':96,'all':192}[v]
 p=json.loads(sp.check_output(['ffprobe','-hide_banner','-v','error','-show_streams','-show_packets','-of','json',str(movie)]))
 assert len(p['streams'])==1
 st=p['streams'][0]
 assert (st['width'],st['height'],st['time_base'],st['avg_frame_rate'],st['codec_name'],st['color_space'],st['color_primaries'],st['color_transfer'],int(st['nb_frames']))==(1920,1080,'1/60000','60/1','h264','bt709','bt709','bt709',n)
 assert sorted(k['pts'] for k in p['packets'])==list(range(0,n*1000,1000))
 cmd='ffmpeg -nostdin -loglevel error -threads 1 -i'.split()+[str(movie)]+ '-filter_threads 1 -vf scale=416:234:in_color_matrix=bt709:flags=area -f rawvideo -pix_fmt rgb24 -'.split()
 pipe=sp.Popen(cmd,stdout=sp.PIPE)
 raw=np.empty((234,416,3),'u1')
 board=Image.new('RGB',(416*3,234*(n//24)))
 prev=None;motion=[];residual=[]
 for i in range(n):
  assert pipe.stdout.readinto(raw)==raw.nbytes
  assert raw.std()>20
  if prev is not None:motion.append(abs(raw.astype('i2')-prev).mean())
  prev=raw.astype('i2')
  if i%24 in [0,12,23]:
   orig=Image.open(d/f'{v}{i}.jpg').resize((416,234),Image.Resampling.BOX)
   residual.append(abs(np.asarray(orig).astype('i2')-prev).mean())
   board.paste(Image.fromarray(raw),([0,12,23].index(i%24)*416,234*(i//24)))
 pipe.stdout.close();assert pipe.wait()==0
 print(v,n,'PTS checked, motion min/average',min(motion),sum(motion)/len(motion),'MAE max',max(residual),flush=True)
 board.save(d/f'{v}-check.jpg',quality=94)
 assert min(motion)>.05 and max(residual)<12
for ver in (sys.argv[1:] or ['all','short']):verify(ver)
