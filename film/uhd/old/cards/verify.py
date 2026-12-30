from PIL import Image, ImageChops
import numpy as np, csv
from pathlib import Path
import sys
for key in ['005','149']:
 overlay=Image.open(f"full{key}.png").resize((1920,1080),Image.Resampling.LANCZOS)
 base=Image.open(f"plate{key}.png")
 ref=Image.open(f"ref{key}.png")
 new=Image.alpha_composite(base.convert('RGBA'),overlay).convert('RGB')
 diff=ImageChops.difference(new,ref)
 print(key,'mean',np.round(np.asarray(diff).mean((0,1)),2),'bright area',(np.asarray(diff).max(2)>80).mean().round(4))
 areas=[(52,53,390,180),(1496,41,1862,139),(35,812,794,1013),(1274,793,1868,1024)]
 output=Image.new('RGB',(1584,380))
 for y,x,k in [(0,0,0),(0,835,1),(133,0,2),(133,835,3)]:output.paste(new.crop(areas[k]),(x,y))
 output.save(f'check{key}.png')
if len(sys.argv)==2:
 p=Path(sys.argv[1])/'film/edit/170.tsv'
 for row in csv.DictReader(p.open(),delimiter='\t'):
  kind='full' if row['clean']=='1' else 'mini'
  src=Path(f"{kind}{int(row['beat']):03d}.png")
  im=Image.open(src)
  assert im.mode=='RGBA' and im.size==(3840,2160)
  im.verify()
 print('All 170 RGBA cards validated.')
