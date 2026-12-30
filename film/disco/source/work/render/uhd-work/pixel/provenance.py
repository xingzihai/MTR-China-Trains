# SPDX-License-Identifier: AGPL-3.0-only
"""Record the model identities and source hashes of the four rendered vehicles."""
from pathlib import Path
import hashlib,csv,json
out=Path(__file__).parent
fine=Path('Fine/Urban')
mtr=fine/'pack/assets/mtr'
catalog=fine/'gallery/catalog.js';db=mtr/'mtr_custom_resources.json'
fleet={c['key']:c for c in json.loads(catalog.read_text().split('=',1)[1].strip().rstrip(';'))}
vehicles={v['id']:v for v in json.loads(db.read_text())['vehicles']}
inputs={catalog,db,fine/'tools/preview.py',Path('Fine/All/tools/photo.py'),Path('Fine/assets/textures/env.jpg')}
with (out/'models.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['beat','key','item','model_id','model_file','texture'])
 for i,key in enumerate('bjy sjt gzh szlh'.split()):
  length=0.
  for j,v in enumerate(fleet[key]['formation']):
   car=vehicles[v['id']]
   for part in car['models']:
    for kind in ['modelResource','textureResource','modelPropertiesResource','positionDefinitionsResource']:
     path=part.get(kind,'')
     if path.startswith('mtr:'):inputs.add(mtr/path[4:])
    w.writerow([i+28,key,j,car['id'],part.get('modelResource',''),part.get('textureResource','')])
   length+=car['length']
   if length>46:break
with (out/'sources.sha256').open('w') as manifest:
 for path in sorted(inputs):print(hashlib.sha256(path.read_bytes()).hexdigest(),str(path),file=manifest)
