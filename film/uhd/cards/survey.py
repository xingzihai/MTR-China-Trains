from PIL import Image
import numpy as np
from pathlib import Path
import csv,sys
rows=list(csv.DictReader((Path(sys.argv[1])/'film/edit/170.tsv').open(),delimiter='\t'))
def xcorr(a,b,coords):
 x,y,w,h=coords
 aa=a[y:y+h,x:x+w].reshape(-1)
 bb=b[y:y+h,x:x+w].reshape(-1)
 return round(float(np.corrcoef(aa,bb)[0,1]),3)
with open('layout.tsv','w') as out:
 print('beat','label','src','station','speed','label-fit','model-fit','speed-fit','station-fit','qualifier-fit',sep='\t',file=out)
 for row in rows[:-1]:
  n=int(row['beat']); full=Path(f'full{n:03d}.png');src=Path(f'comps/{n:03d}.jpg')
  if not full.exists() or not src.exists():break
  ref=Image.open(src).convert('L')
  hud=Image.open(full).crop((0,1560,3840,2040)).convert("RGB").convert('L').resize((960,120),Image.Resampling.LANCZOS)
  a=np.asarray(ref,dtype='f');b=np.asarray(hud,dtype='f')
  corrs=[xcorr(a,b,coords) for coords in [(32,43,322,40),(36,90,235,22),(716,26,115,75),(165,21,126,22),(844,54,82,24)]]
  data=[n,row['key'],'clean' if row['clean']=='1' else 'baked','in-world' if 50<=n<=65 or 67<=n<=82 else 'normal','left' if 69<=n<=73 else 'left 12 frames' if n==74 else 'right',*corrs]
  print(*data,sep='\t',file=out)
