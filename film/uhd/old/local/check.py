# SPDX-License-Identifier: AGPL-3.0-only
from PIL import Image
from pathlib import Path
import hashlib,numpy as np,av
d=Path(__file__).resolve().parent
for key in 'dhlrt tpbr tcgreen tp301'.split():
 files=sorted((d/'frames'/key).glob('*.png'))
 assert len(files)==24, (key,len(files))
 hashes=set()
 corr=[]
 with av.open(str(d.parent/'plates'/(key+'.mp4'))) as inp:
  st=inp.streams.video[0]
  st.thread_count=1
  for i,fr in enumerate(inp.decode(st)):
   file=files[i]
   assert file.name==f'{i:03d}.png'
   sums=hashlib.sha256(file.read_bytes()).hexdigest()
   assert sums not in hashes
   print(sums,' ',file.relative_to(d),sep='')
   hashes.add(sums)
   a=fr.reformat(format='rgb24',src_colorspace='ITU709').to_image()
   with Image.open(file) as b:
    assert b.mode=='RGB' and b.size==(3840,2160)
    first=np.asarray(a.resize((320,180),Image.Resampling.BILINEAR))
    second=np.asarray(b.resize((320,180),Image.Resampling.BILINEAR))
    corr.append(np.corrcoef(first.ravel(),second.ravel())[1,0])
 assert len(corr)==24
 print(key,min(corr),sum(corr)/24,max(corr),flush=True,file=__import__('sys').stderr)
