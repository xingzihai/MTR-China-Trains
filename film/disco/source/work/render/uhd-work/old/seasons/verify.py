# SPDX-License-Identifier: AGPL-3.0-only
"""UHD frame count, motion, matching, and aspect check for the four seasons."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(1,str(Path(__file__).resolve().parents[2]))
from filmclock import shot
import av,numpy as np,hashlib,csv
from PIL import Image
here=Path(__file__).resolve().parent
src=Path(sys.argv[1])
with Path('film/edit/170.tsv').open() as f:
 rows=list(csv.DictReader(f,delimiter='\t'))[31:39]
board=Image.new('RGB',(1280,720))
with av.open(str(src)) as v:
 st=v.streams.video[0]
 st.thread_count=1
 v.seek(int(14/st.time_base),stream=st)
 for frame in v.decode(st):
  n=round(frame.pts*frame.time_base*60)
  if n<840:continue
  if n>=1032:break
  if (n-840)%24!=11:continue
  j=(n-840)//24
  key=rows[j]['key']
  assert n==int(rows[j]['start_frame'])+11
  ref=frame.to_image().resize((320,180),Image.Resampling.LANCZOS)
  with Image.open(here/'frames'/key/f'{min(shot(key),key=lambda jt:abs(jt[1]-11))[0]:03d}.png') as im:
   still=im.resize((320,180),Image.Resampling.LANCZOS)
  area=np.s_[36:123,8:312,:]
  a,b=[np.asarray(i,dtype=float)[area] for i in (ref,still)]
  print(key,'correlation %.4f  MAD %.2f'%(np.corrcoef(a.ravel(),b.ravel())[0,1],abs(a-b).mean()),flush=True)
  x,y=640*(j%2),180*(j//2)
  board.paste(ref,(x,y));board.paste(still,(x+320,y))
  hashes=set()
  for i,_ in shot(key):
   file=here/'frames'/key/('%03d.png'%i)
   with Image.open(file) as im:
    assert im.size==(3840,2160) and im.mode=='RGB'
    im.verify()
   hashes.add(hashlib.sha256(file.read_bytes()).hexdigest())
  assert len(hashes)==len(shot(key))
board.save(here/'compare.jpg',quality=95,subsampling=0)
print('all',sum(len(shot(r['key'])) for r in rows),'validated')
