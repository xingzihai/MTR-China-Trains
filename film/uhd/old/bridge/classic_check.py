# SPDX-License-Identifier: AGPL-3.0-only
"""Compare added native 4K shots to master. Similarity is computed under the graphics."""
from pathlib import Path
import sys,csv
from PIL import Image
import av,numpy as np
wd=Path(__file__).resolve().parent.parent
v=Path.cwd().parent/'Promo/Prism/SpeedRank/MTR-China-Trains-170-Music.mp4'
meta=list(csv.DictReader(Path('film/edit/170.tsv').open(),delimiter='\t'))
for section in sys.argv[1:]:
 keys={'bridge':'su1 gz5 fhm jn1 cq10','rain':'tj1 cc1 nj1 wh2 heb1 wl1 wu2 xm1'}[section].split()
 with av.open(str(v)) as a:
  shots=[(int(row['beat']),row['key'],int(row['start_frame'])+j,j) for row in meta if row['key'] in keys for j in ([11,22,23] if row['key']=='xm1' else [11])]
  out=Image.new('RGB',(960,270*len(shots)))
  st=a.streams.video[0];st.thread_count=2
  for i,(beat,k,n,j) in enumerate(shots):
   path=wd/section/'frames'/k/f'{j:03d}.png'
   if not path.is_file():continue
   a.seek(int(n*1000),stream=st)
   fr=next(f for f in a.decode(st) if f.pts>=n*1000)
   assert fr.pts==n*1000
   raw=fr.reformat(format='rgb24',src_colorspace='ITU709').to_image()
   new=Image.open(path)
   card=wd/'cards'/f'full{beat:03d}.png'
   if card.is_file():new=Image.alpha_composite(new.convert('RGBA'),Image.open(card)).convert('RGB')
   new=new.resize(raw.size,Image.Resampling.LANCZOS)
   A=np.array(raw,dtype='f')[235:725]
   B=np.array(new,dtype='f')[235:725]
   print(k,j,'abs difference %.1f, brightness %.1f -> %.1f'%(np.abs(A-B).mean(),A.mean(),B.mean()),flush=True)
   for col,y in enumerate((raw,new)):
    out.paste(y.resize((480,270),Image.Resampling.LANCZOS),(480*col,i*270))
  out.save(wd/section/'classic_compare.jpg',quality=94,subsampling=0)
