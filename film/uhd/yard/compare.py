from pathlib import Path
from PIL import Image
import numpy as np
import csv
d=Path(__file__).resolve().parent;refs=d.parent/'ref'
roster=list(csv.DictReader(open('film/edit/170.tsv'),delimiter='\t'))[49:65]
plate=Image.new('RGB',(1024,4*288))
for j,i in enumerate([12,108,227,380]):
 k=roster[i//24]['key']
 im=Image.open(d/f'frames/{k}/{i%24:03d}.png')
 old=Image.open(refs/f'{i+1272:04d}.jpg')
 a=old.resize((512,288),Image.Resampling.LANCZOS)
 b=im.resize(a.size,Image.Resampling.LANCZOS)
 plate.paste(a,(0,288*j));plate.paste(b,(512,288*j))
 p,q=[np.asarray(t.convert('L'))[68:206].astype(float) for t in [a,b]]
 print(i,k,old.size,'corr',round(np.corrcoef(p.ravel(),q.ravel())[0,1],4),'mean',round(p.mean()-q.mean(),2))
plate.save(d/'compare.jpg',quality=93,subsampling=0)
