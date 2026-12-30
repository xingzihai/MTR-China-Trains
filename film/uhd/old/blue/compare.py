# SPDX-License-Identifier: AGPL-3.0-only
import csv,av,sys
from pathlib import Path
from PIL import Image
from av.video.reformatter import Colorspace
import numpy as np
d=Path(__file__).resolve().parent
v=Path.cwd().parent/'Promo/Prism/SpeedRank/MTR-China-Trains-170-Music.mp4'
keys='fs2 km1 cq1 df4b sx1 df8b csm jh1'.split()
idx=int(sys.argv[1]) if len(sys.argv)>1 else 16
board=Image.new('RGB',(2*528,len(keys)*162))
with av.open(str(v)) as f:
 s=f.streams.video[0];s.thread_count=1
 f.seek(round(2568/(60*s.time_base)),stream=s)
 for fr in f.decode(s):
  n=round(fr.pts*fr.time_base*60)-2568
  if n<0 or n%24!=idx:continue
  if n>=192:break
  k=keys[n//24]
  a=Image.fromarray(fr.reformat(format='rgb24',src_colorspace=Colorspace.ITU709).to_ndarray()).crop((0,212,1920,800)).resize((528,162),Image.Resampling.LANCZOS)
  path=d/'frames'/k/f'{idx:03d}.png'
  if not path.exists():continue
  b=Image.open(path).crop((0,424,3840,1600)).resize((528,162),Image.Resampling.LANCZOS)
  x,y=np.asarray(a,dtype=np.float32),np.asarray(b,dtype=np.float32)
  print(k,idx,'MAE %.2f, cor %.3f, brightness %.2f'%(abs(x-y).mean(),np.corrcoef(x.ravel(),y.ravel())[0,1],(y-x).mean()))
  for j,im in enumerate([a,b]):board.paste(im,(528*j,n//24*162))
board.save(d/f'compare{idx}.jpg',quality=94)
