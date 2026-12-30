from pathlib import Path
import numpy as np
from PIL import Image
from hashlib import sha256
import sys
from retime import samples
folder=Path(__file__).resolve().parent
ref=folder.parent/'ref'
sheet=Image.new('RGB',(1024,1728))
index=0
hashes=[]
for key,start in [('nx70',2952),('x70',3048)]:
 for f,t in samples(start,start+24):
  if '--sample' in sys.argv and f not in (0,16,31):continue
  p=folder/'frames'/key/f'{f:03d}.png'
  im=Image.open(p)
  assert im.size==(3840,2160) and im.mode=='RGB'
  hashes.append((sha256(p.read_bytes()).hexdigest(),p.relative_to(folder)))
  im=im.resize((640,360),Image.Resampling.LANCZOS)
  if not ref.exists():continue
  old=Image.open(ref/f'{min(start+23,round(t)):04d}.jpg')
  a,b=[np.asarray(i,dtype=np.float32)[60:245,0:640].ravel() for i in [old,im]]
  print(key,f,'corr',round(np.corrcoef(a,b)[0,1],4),'light',round((b-a).mean(),2))
  if f in (0,16,31):
   for j,k in enumerate((old,im)):sheet.paste(k.resize((512,288),Image.Resampling.LANCZOS),(j*512,index*288))
   index+=1
if index:sheet.save(folder/'compare.jpg',quality=95,subsampling=0)
assert len(set(c[0] for c in hashes))==len(hashes)
if '--sample' not in sys.argv:(folder/'frames.sha256').write_text(''.join(f'{h}  {p}\n' for h,p in hashes))
