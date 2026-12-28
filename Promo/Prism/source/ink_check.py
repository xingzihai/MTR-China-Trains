"""Conform the ink shots. Check direction sheet, decoded frames and source stills."""
from pathlib import Path
import os, sys, csv
from PIL import Image
import numpy as np
import av
from av.video.reformatter import Colorspace
from ink import tmp,here,story,speed
data=list(csv.reader((here.parents[1]/'Shift/逐拍表.tsv').open(encoding='utf-8-sig'),delimiter='\t'))[1:]
for version in sys.argv[1:] or ['short','all']:
 col=2 if version=='short' else 1
 first=11.2 if col==2 else 50.4
 order=story[version]
 for i,k in enumerate(order):
  line=next(r for r in data if r[-1]==k)
  assert abs(float(line[col])-(first+.4*i))<.001 and speed[k]==int(line[5])
 with av.open(str(tmp/f'{version}.mp4')) as video:
  st=video.streams.video[0];st.thread_count=1
  assert not video.streams.audio and st.frames==len(order)*24
  assert (st.width,st.height,st.average_rate,st.format.name,st.codec_context.name,st.colorspace)==(1920,1080,60,'yuv420p','h264',1)
  prev=None;motion=[];diff=[]
  for n,f in enumerate(video.decode(video=0)):
   assert f.pts*f.time_base*60==n
   p=f.planes[0];a=np.frombuffer(p,dtype=np.uint8,count=1080*p.line_size).reshape(1080,-1)[::12,:1920:12].astype('i2')
   if prev is not None:motion.append(abs(a-prev).mean())
   prev=a
   if n%24==12:
    ref=np.asarray(Image.open(tmp/f'{version}{n:03}.jpg'),dtype='i2')
    diff.append(abs(f.to_ndarray(format='rgb24',src_colorspace=Colorspace.ITU709)-ref).mean())
  print(version,n+1,'frames',len(diff),'trains','max MAE',round(max(diff),3),'min motion',round(min(motion),3),flush=True)
  assert n+1==st.frames and len(diff)==len(order) and max(diff)<6 and min(motion)>.1
