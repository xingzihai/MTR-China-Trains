import sys,csv,subprocess,os,av
from pathlib import Path
import numpy as np
from PIL import Image
u=Path(__file__).resolve().parent
rows=list(csv.DictReader(Path('film/edit/170.tsv').open(),delimiter='\t'))
data=[r for r in rows if int(r['beat']) in [40,42,43,44,45,46,47,48]]
out=[]
with av.open(str(Path('../Promo/Prism/SpeedRank/MTR-China-Trains-170-Music.mp4'))) as f:
  st=f.streams.video[0];st.thread_count=1
  for r in data:
   k=r['key']; n=int(r['start_frame'])+12
   p=u/'frames'/k/'012.png'
   if not p.exists():p=u/(k+'-preview.png')
   if not p.exists():continue
   f.seek(round(n/(60*st.time_base)),stream=st)
   rf=next(i for i in f.decode(st) if round(i.pts*i.time_base*60)==n)
   base=rf.to_image().resize((560,315),Image.Resampling.LANCZOS)
   new=Image.open(p).resize((560,315),Image.Resampling.LANCZOS)
   a,b=[np.asarray(im)[65:220].reshape(-1).astype('d') for im in (base,new)]
   print(k,'corr',round(np.corrcoef(a,b)[1][0],4),'absolute delta',round(np.abs(a-b).mean(),2))
   out.append((base,new))
img=Image.new('RGB',(1120,len(out)*315))
for j,pair in enumerate(out):
 for i,p in enumerate(pair):img.paste(p,(i*560,j*315))
img.save(u/'compare.jpg',quality=95)
