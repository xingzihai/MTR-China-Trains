# SPDX-License-Identifier: AGPL-3.0-only
"""Check model provenance, PNG dimensions, CRCs and unique timeline frames."""
from pathlib import Path
import hashlib,csv
from PIL import Image
here=Path(__file__).resolve().parent
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with (here/'models.tsv').open() as f:
 assets=list(csv.DictReader(f,delimiter='\t'))
 assert len(assets)==18
 for row in assets:assert digest(Path(row['asset']))==row['sha256'],row['asset']
rows=list(csv.DictReader(Path('film/edit/170.tsv').open(),delimiter='\t'))[74:82]
rec=[]
for row in rows:
 for i in range(24):
  f=here/'frames'/row['key']/f'{i:03d}.png'
  with Image.open(f) as im:
   assert (im.size,im.format,im.mode)==((3840,2160),'PNG','RGB'),str(f)
   im.verify()
  rec.append((int(row['start_frame'])+i,row['key'],str(f.relative_to(here)),digest(f)))
assert len(set(r[-1] for r in rec))==192 and [r[0] for r in rec]==list(range(1872,2064))
with (here/'framecheck.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n')
 w.writerow(['frame','key','file','sha256']);w.writerows(rec)
print('192/192 unique RGB 3840x2160 PNG verified. All 18 model and atlas hashes verified.')
