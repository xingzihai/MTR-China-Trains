#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Inventory upstream files, then verify every native image in the ending."""
from pathlib import Path
import hashlib,json,sys,retime
from PIL import Image

def digest(f):
    with f.open('rb') as src:
        sha=hashlib.sha256()
        for blk in iter(lambda:src.read(1048576),b''):sha.update(blk)
    return sha.hexdigest()

here=Path(__file__).resolve().parent
root=Path.cwd()
pack=root/'Fine/Urban'
cat=pack/'gallery/catalog.js'
db=pack/'pack/assets/mtr/mtr_custom_resources.json'
candidates={c['key']:c for c in json.loads(cat.read_text().split('=',1)[1].strip().rstrip(';'))}
models={c['id']:c for c in json.loads(db.read_text())['vehicles']}
files={cat,db,root/'Promo/Prism/source/table.py',pack/'tools/preview.py'}
files.add(root/'Fine/assets/textures/env.jpg')
for script in ('Prism/source/prism.py','Velocity/source/cut.py','Shift/source/travel.py','Shift/source/finish.py'):
    files.add(root/'Promo'/script)
files.add(root/'Fine/detail/signs.py')
for name in ('photo','web_stock','motion','instances'):
    files.add(root/'Fine/All/tools'/f'{name}.py')
for key in ('smt','qd','lj','byd','nh','wu1','tpbr'):
    card=candidates[key]
    ids=[s['id'] for s in card['formation']]
    if key not in ('smt','qd'):ids=[ids[0],ids[1],ids[-1]]
    print(key,card['city'],card['model'],' '.join(ids),flush=True)
    for id in ids:
        for mode in ('models','bogie1Models','bogie2Models'):
            for model in models[id][mode]:
                for item in ('modelResource','modelPropertiesResource','positionDefinitionsResource','textureResource'):
                    if item not in model:continue
                    f=pack/'pack/assets'/model[item].replace(':','/',1)
                    if f.is_file():files.add(f)
                    elif model==models[id][mode][0]:raise FileNotFoundError(f)
(here/'inputs.sha256').write_text(''.join(f'{digest(f)}  {f.relative_to(root)}\n' for f in sorted(files)))
print('sources',len(files),flush=True)
if '--inputs' in sys.argv:sys.exit()
results=[]
for i,_ in retime.samples(4272,4656):
    f=here/'frames'/f'{i:03d}.png'
    with Image.open(f) as im:
        assert im.size==(3840,2160) and im.mode=='RGB',f
        im.verify()
    results.append(digest(f))
assert len(set(results))==len(results)
(here/'frames.sha256').write_text(''.join(f'{v}  frames/{i:03d}.png\n' for i,v in enumerate(results)))
print(f'{len(results)} original RGB frames · 3840 × 2160 · all PNG CRCs verified · {len(set(results))} unique SHA-256 checksums')
