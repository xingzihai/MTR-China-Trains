# SPDX-License-Identifier: AGPL-3.0-only
"""Check alignment, dimensions, frame identity and the outgoing transition."""
from pathlib import Path
import hashlib,numpy as np
from PIL import Image
import sys
from retime import samples,frame
home=Path(__file__).resolve().parent
folder=home/'frames'/'smt'
points=samples(4152,4272)
seq=[frame(4152+x)-frame(4152) for x in (0,21,50,71,72,94,119)]
sheet=Image.new('RGB',(960,270*len(seq)))
def corr(a,b):
 A,B=map(lambda im:np.asarray(im.convert('L').crop((0,76,640,235)),dtype='f4'),(a,b))
 return round(np.corrcoef(A.ravel(),B.ravel())[0,1],4),round(float(np.mean(abs(A-B))),2)
checksums={}
full='--full' in sys.argv
for i in range(len(points)) if full else seq:
 original=min(4271,round(points[i][1]))
 f=folder/f'{i:03d}.png'
 if not f.exists() and not full:continue
 im=Image.open(f)
 assert im.size==(3840,2160) and im.mode=='RGB'
 if full:
  digest=hashlib.sha256(f.read_bytes()).hexdigest()
  assert digest not in checksums
  checksums[digest]=str(f.relative_to(home))
 if (home.parent/'ref'/f'{original}.jpg').exists():
  sample=im.resize((640,360),Image.Resampling.LANCZOS)
  ref=Image.open(home.parent/'ref'/f'{original}.jpg')
  c,m=corr(ref,sample)
  print(i,c,m,flush=True)
  if i in seq:
   for j,a in enumerate((ref,sample)):sheet.paste(a.resize((480,270)),(480*j,270*seq.index(i)))
 elif full:im.verify()
if full:
 assert len(checksums)==len(points)
 (home/'frames.sha256').write_text(''.join(f'{digest}  {path}\n' for digest,path in checksums.items()))
print('Checked',len(checksums))
if (home.parent/'ref'/'4152.jpg').exists():
 sheet.save(home/'compare.jpg',quality=95)
 sheet.thumbnail((760,1140));sheet.save(home/'small.jpg',quality=91)
