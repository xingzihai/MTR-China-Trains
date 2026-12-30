# SPDX-License-Identifier: AGPL-3.0-only
"""Validate all native frames in chronological order against the speed-rank master."""
from pathlib import Path
import hashlib, csv,sys,time,av,numpy as np
from PIL import Image
d=Path(__file__).resolve().parent
rows=list(csv.DictReader(open('film/edit/170.tsv'),delimiter='\t'))
keys={int(r['start_frame'])+q:(r['key'],q) for r in rows if 11<=int(r['beat'])<=27 and r['beat']!='23' for q in range(24)}
master=Path('../Promo/Prism/SpeedRank/MTR-China-Trains-170-Music.mp4')
seen=set()
with av.open(str(master)) as movie,(d/'SHA256SUMS.txt').open('w') as sums:
 st=movie.streams.video[0]; st.thread_count=1
 movie.seek(int(min(keys)/60/st.time_base),stream=st)
 for f in movie.decode(st):
  n=round(f.time*60)
  if n>max(keys):break
  if n not in keys:continue
  k,q=keys[n]
  if q==0: corrs=[]
  path=d/'frames'/k/f'{q:03d}.png'
  if '--follow' in sys.argv:
   until=time.monotonic()+120
   while not path.exists() and time.monotonic()<until:time.sleep(1)
  digest=hashlib.sha256(path.read_bytes()).hexdigest()
  assert digest not in seen
  seen.add(digest)
  print(digest,' ',path.relative_to(d),sep='',file=sums)
  ref=f.reformat(width=320,height=180,format='rgb24',src_colorspace='ITU709').to_ndarray()[36:124]
  with Image.open(path) as pic:
   assert pic.size==(3840,2160) and pic.mode=='RGB'
   new=np.asarray(pic.resize((320,180),Image.Resampling.BILINEAR,reducing_gap=2.))[36:124]
  corr=np.corrcoef(ref.ravel(),new.ravel())[1,0]
  corrs.append(corr)
  if q==23: print(k,len(corrs),np.argmin(corrs),round(min(corrs),4),round(np.mean(corrs),4),flush=True)
assert len(seen)==384
