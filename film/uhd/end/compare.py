from PIL import Image
from pathlib import Path
import numpy as np
e=Path(__file__).resolve().parent
keys=[0,42,108,202,238,289,366,383]
board=Image.new('RGB',(960,270*len(keys)))
for r,i in enumerate(keys):
 pair=[]
 for j,p in enumerate([e.parent/'ref'/f'{4272+i:04d}.jpg',e/'frames'/f'{i:03d}.png']):
  im=Image.open(p).convert('RGB').resize((480,270),Image.Resampling.LANCZOS)
  board.paste(im,(480*j,270*r));pair.append(np.asarray(im.convert('L')).astype(float))
 a,b=pair
 print(i,'mean',round(a.mean(),1),round(b.mean(),1),'corr',round(np.corrcoef(a.ravel(),b.ravel())[0,1],4))
board.save(e/'compare.jpg',quality=95)
