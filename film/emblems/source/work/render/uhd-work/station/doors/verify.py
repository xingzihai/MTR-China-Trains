"""Check native CD3 door plates and archive the render sources."""
from pathlib import Path
from PIL import Image
import hashlib,json,sys
base=Path(__file__).resolve().parent
files=[base/f'cd3_{j:02d}.png' for j in range(25)]+[base/'inside_cd3.png']
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
records={}
for f in files:
 with Image.open(f) as im:
  assert im.size==(2304,2496) and im.mode=='RGB'
  im.verify()
 records[f.name]=sha(f)
assert len(set(records.values()))==26
(base/'plates.sha256').write_text(''.join(f'{s}  {f}\n' for f,s in records.items()))
root=Path('Fine/Metro')
sys.path.insert(0,str(root/'tools'))
import interiors,preview
vehicles,cards=interiors.load()
v=vehicles['cmetro_cd3_head']
ix=[k['id'] for k in cards['cd3']['formation']]
paths=set()
for ident in sorted({ix[0],ix[-1],'cmetro_cd3_mid'}):
 for group in ['models','bogie1Models','bogie2Models']:
  for model in vehicles[ident][group]:
   for key in ['modelResource','modelPropertiesResource','textureResource','positionDefinitionsResource']:
    if key in model:
     path=preview.resource(model[key])
     if path.is_file():paths.add(path)
(base/'model.sha256').write_text(''.join(f'{sha(p)}  {p.relative_to(Path.cwd())}\n' for p in sorted(paths)))
print('Verified',len(files),'RGB frames and',len(paths),'source hashes')
