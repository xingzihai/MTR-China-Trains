# SPDX-License-Identifier: AGPL-3.0-only
"""Geometry provenance, file completeness and alignment tests for frames 1680 through 1871."""
from pathlib import Path
import csv,hashlib,json,sys
from PIL import Image
import numpy as np
from retime import samples,frame
d=Path(__file__).resolve().parent
sys.path.insert(0,str(Path.cwd()/'Fine/Metro/tools'))
import preview
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
catalog=json.loads(Path('Fine/Metro/gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';'))
vehicles={v['id']:v for v in json.loads(preview.resource('mtr:mtr_custom_resources.json').read_text())['vehicles']}
assets=set()
reel=list(csv.DictReader(Path('film/edit/170.tsv').open(),delimiter='\t'))[66:74]
for row in reel:
 card=next(v for v in catalog if v['key']==row['key'])
 total=0.
 for car in card['formation']:
  v=vehicles[car['id']]
  for field in ('models','bogie1Models','bogie2Models'):
   for x in v[field]:
    for key in ('modelResource','modelPropertiesResource','positionDefinitionsResource','textureResource'):
     if key in x:assets.add(preview.resource(x[key]))
  total+=v['length']
  if total>46:break
(d/'models.sha256').write_text(''.join(f'{sha(p)}  {p.relative_to(Path.cwd())}\n' for p in sorted(assets)))
print('source assets:',len(assets),flush=True)
films={}
ref=d.parent/'ref'
do_compare=(ref/'1680.jpg').is_file()
if do_compare:
 t=Image.new('RGB',(960,2160))
 profile=[]
for j,row in enumerate(reel):
 key=row['key']
 start=int(row['start_frame'])
 for i,t in samples(start,start+24):
  file=d/'frames'/key/f'{i:03d}.png'
  number=round(t)
  if '--partial' in sys.argv and not file.is_file():continue
  with Image.open(file) as im:
   assert im.size==(3840,2160) and im.mode=='RGB'
   im.verify()
  films[file]=sha(file)
  if do_compare and i in (2,11,21):
   refim=Image.open(ref/f'{number:04d}.jpg').convert('RGB')
   newim=Image.open(file).resize(refim.size,Image.Resampling.LANCZOS)
   if i==11:
    t.paste(refim.resize((480,270)),(0,j*270))
    t.paste(newim.resize((480,270)),(480,j*270))
   a=np.asarray(refim.convert('L'),dtype=float)[67:257]
   b=np.asarray(newim.convert('L'),dtype=float)[67:257]
   score=np.corrcoef(a.ravel(),b.ravel())[0,1]
   profile.append((number,key,round(score,5),round(float(np.abs(a-b).mean()),4)))
 print(key,len(films),flush=True)
if do_compare:
 t.save(d/'compare.jpg',quality=94,subsampling=0)
 t.thumbnail((640,1440));t.save(d/'small.jpg',quality=90)
 with (d/'comparison.tsv').open('w') as f:
  csv.writer(f,delimiter='\t',lineterminator='\n').writerows([('frame','key','corr','mae')]+profile)
 if profile:print('Lowest central luma correlation',min(r[2] for r in profile))
if '--partial' not in sys.argv:
 assert len(set(films.values()))==len(films)==frame(1872)-frame(1680)
 (d/'frames.sha256').write_text(''.join(f'{s}  {p.relative_to(d)}\n' for p,s in films.items()))
 print('Verified',len(films),'unique UHD RGB frames')
