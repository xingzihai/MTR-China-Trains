# SPDX-License-Identifier: AGPL-3.0-only
import csv,av,sys
from pathlib import Path
from PIL import Image
import numpy as np
d=Path(__file__).resolve().parent
rows=list(csv.DictReader(open('film/edit/170.tsv'),delimiter='\t'))
orig=Path('../Promo/Prism/SpeedRank/MTR-China-Trains-170-Music.mp4')
items=[]
for j in range(11,28):
 if j==23:continue
 r=rows[j-1]
 p=d/'frames'/r['key']/'011.png'
 if p.exists():items.append((j,r['key'],p,int(r['start_frame'])+11))
print(len(items),flush=True)
out=Image.new('RGB',(960,270*len(items)))
with av.open(str(orig)) as con:
 st=con.streams.video[0];st.thread_count=2
 for ix,(j,k,p,f) in enumerate(items):
  con.seek(int(f/60/st.time_base),stream=st)
  old=next(frame for frame in con.decode(st) if round(frame.time*60)>=f).reformat(format='rgb24',src_colorspace='ITU709').to_image()
  new=Image.open(p).resize(old.size,Image.Resampling.LANCZOS)
  a,b=[np.array(y)[210:746].astype('f') for y in (old,new)]
  print(j,k,round(float(np.corrcoef(a.ravel(),b.ravel())[1,0]),3),round(float(np.abs(a-b).mean()),2),a.mean(),b.mean())
  new.paste(card:=Image.open(d.parent/'cards'/f'full{j:03}.png').resize(new.size,Image.Resampling.LANCZOS),mask=card)
  for col,y in enumerate((old,new)):
   out.paste(y.resize((480,270),Image.Resampling.LANCZOS),(480*col,270*ix))
out.save(d/'compare.jpg',quality=94,subsampling=0)
