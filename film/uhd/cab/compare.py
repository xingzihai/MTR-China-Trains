"""Check final UHD plates against reference JPEGs, no transfer of image content."""
from pathlib import Path
import sys
from PIL import Image
import numpy as np
p=Path(__file__).resolve().parent
ref=p.parent/'ref'
keys='bs1 nb1 cd1 sy1 nt1 hh1 nn1 sjz1'.split()
frames=list(map(int,sys.argv[1:])) or list(range(11,192,24))
out=Image.new("RGB",(1280,360*len(frames)))
for n,i in enumerate(frames):
 k=keys[i//24]
 pic=p/'frames'/k/f'{i%24:03d}.png'
 if not pic.is_file():continue
 x=Image.open(ref/f'{i+1872:04d}.jpg').convert('RGB')
 y=Image.open(pic).resize(x.size,Image.Resampling.LANCZOS)
 out.paste(x,(0,n*360));out.paste(y,(640,n*360))
 a,b=[np.asarray(im,dtype='f')[64:260,40:575] for im in (x,y)]
 print(i,k,'correlation',round(np.corrcoef(a.ravel(),b.ravel())[0,1],4),'mae',round(float(np.abs(a-b).mean()),2),'delta',round(float((a-b).mean()),2))
out.save(p/'compare.jpg',quality=96)
out.thumbnail((880,1240));out.save(p/'small.jpg',quality=93)
