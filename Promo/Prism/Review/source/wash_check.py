"""Decode the final clip and check PTS continuity, exposure and RGB reference samples."""
from pathlib import Path
import csv,os,av
import numpy as np
from PIL import Image
src=Path(__file__).resolve().parent
out=Path(os.environ.get('TRIAL_TMP','/tmp/prism-firstwatch'))/'wash'
rows=list(csv.reader((src.parents[1]/'逐拍表.tsv').open(encoding='utf-8-sig'),delimiter='\t'))[1:]
rows=sorted((r for r in rows if r[2] and 9.6<=float(r[2])<13.6),key=lambda r:float(r[2]))
assert [r[-1] for r in rows]=='25g hxd1c sz11 hxd3c cd18 25k df4d hxd3d gz18 cr200j'.split()
assert [int(r[5]) for r in rows]==[120,120,120,120,140,140,145,160,160,160]
def rgb(fr):
 def ch(n):
  p=fr.planes[n]
  a=np.frombuffer(p,dtype='u1',count=p.line_size*p.height).reshape(p.height,-1)
  return a[np.ix_(np.arange(0,1080,9)>>int(n>0),np.arange(0,1920,9)>>int(n>0))].astype('f')
 y=(ch(0)-16)*255/219;u=(ch(1)-128)*255/224;v=(ch(2)-128)*255/224
 return np.clip(np.stack((y+1.5748*v,y-.187324*u-.468124*v,y+1.8556*u),-1),0,255)
stills=[10,37,60,81,85,88,93,97,110,133,156,179,202,213,220,225,232,239]
page=Image.new('RGB',(1296,1458))
delta=[];error=[];idr=[]
with av.open(str(out/os.getenv('WASH_FILE','wash.mp4'))) as file, np.load(out/'wash.npz') as ref:
 st=file.streams.video[0]; st.thread_count=1
 assert (st.frames,st.width,st.height,st.colorspace,st.average_rate,st.pix_fmt)==(240,1920,1080,1,60,'yuv420p')
 assert st.time_base*60000==1 and not file.streams.audio
 for i,fr in enumerate(file.decode(video=0)):
  if fr.key_frame:idr.append(i)
  assert fr.pts*fr.time_base*60==i
  p=fr.planes[0];a=np.frombuffer(p,dtype='u1',count=p.line_size*p.height).reshape(p.height,-1)[::16,:1920:16].astype('i2')
  if i:delta.append(np.abs(a-prev).mean())
  prev=a
  if i%24 in [0,11,23]:error.append(np.abs(rgb(fr)-ref[str(i+576)]).mean())
  if i in stills:
   j=stills.index(i)
   im=fr.reformat(width=432,height=243,format='rgb24').to_image()
   page.paste(im,(j%3*432,j//3*243))
 print('Frames',i+1,'reference samples',len(error),'max MAE',max(error),'min motion',min(delta),'IDR',idr,flush=True)
 assert i==239 and len(error)==30 and max(error)<7 and min(delta)>.15 and max(np.diff(idr))<=96
 if os.getenv('WASH_FILE'):assert 96 in idr
 page.save(out/'wash-approved.jpg',quality=96)
