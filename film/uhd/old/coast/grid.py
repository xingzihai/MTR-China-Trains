from pathlib import Path
import numpy as np
from PIL import Image
import csv
p=Path(__file__).parent
with Path('film/edit/170.tsv').open(encoding='utf-8-sig') as f:
 rows=list(csv.DictReader(f,delimiter='\t'))
def files(key):
 d=p if key in 'emu800 emu900 temu1000 temu2000 emu3000'.split() else p.parent/'freight'
 return [d/f'{key}-{i:02d}.png' for i in (0,11,23)]
for g in range(3):
 batch=[r for r in rows[111:137] if r['clean']=='1'][g*8:g*8+8]
 grid=Image.new('RGB',(1440,len(batch)*270))
 for j,r in enumerate(batch):
  for i,fn in enumerate(files(r['key'])):
   if not fn.exists():continue
   with Image.open(fn)as im:grid.paste(im.resize((480,270),Image.Resampling.LANCZOS),(i*480,j*270))
 grid.save(p/f'grid{g}.jpg',quality=92)
