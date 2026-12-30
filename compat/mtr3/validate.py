"""Resource dependency and formation checks. Does not require the Minecraft client."""
# SPDX-License-Identifier: AGPL-3.0-only
import json,zipfile,sys,math,re
from pathlib import Path
from collections import Counter
from hashlib import file_digest
here=Path(__file__).resolve().parent
file=Path(sys.argv[1])
with file.open('rb') as f:
    digest=file_digest(f,'sha256').hexdigest()
assert file.with_suffix('.zip.sha256').read_text().split()[0]==digest
z=zipfile.ZipFile(file)
allfiles=set(z.namelist())
assert len(z.namelist())==len(allfiles) and z.testzip() is None
assert all(re.fullmatch(r'assets/[a-z0-9_./-]+',s) for s in allfiles if s.startswith('assets/'))
def load(n):
    return json.loads(z.read(n))
base='assets/mtr/ct3/'
assert load('pack.mcmeta')['pack']['pack_format']==15
assert z.read(base+'train.js')==(here/'train.js').read_bytes()
assert z.read('MTR3.tsv')==file.with_suffix('.tsv').read_bytes()
ts=load('assets/mtr/mtr_custom_resources.json')['custom_trains']
assets=set()
counts=Counter(trains=len(ts))
for code,t in ts.items():
    key=code[4:]
    assert t['script_texts']==['var ctKey = "'+key+'";']
    assert t['script_files']==['mtr:ct3/train.js']
    p=load(base+'trains/'+key+'.json')
    assert t['base_type']==f"train_{p['pitch']-1}_2"
    assert len(p['lengths'])==len(p['cars']) and min(p['lengths'])>0
    assets.update(p['cars'])
counts['cars']=len(assets)
for id in assets:
    car=load(base+'cars/'+id+'.json')
    assert len(car['shapes'])==3
    if car['screen']:
        assert base+'pis/'+id+'.obj' in allfiles
        counts['displayCars']+=1
    for mesh,texture,parts in car['shapes']:
        assert base+mesh in allfiles and base+texture in allfiles
        assert parts
        for groups,stage,condition,x,zoff,positions in parts:
            assert groups and positions and all(len(a)==4 and a[0] in (-1,1) and all(map(math.isfinite,a)) for a in positions)
            assert condition in ('','ON_ROUTE_FORWARDS','ON_ROUTE_BACKWARDS','AT_DEPOT','DOORS_OPENED','DOORS_CLOSED')
            if x:
                assert zoff and len(positions)==1
                counts['leaves']+=1
if 'assets/mtrsteamloco/rails/ct3.json' in allfiles:
    for rail in load('assets/mtrsteamloco/rails/ct3.json').values():
        for k in ['model','textureId']:assert 'assets/'+rail[k].replace(':','/') in allfiles
        counts['rails']+=1
if len(ts)==170:assert counts==dict(trains=170,cars=626,displayCars=584,leaves=5914,rails=5)
print(counts,digest)
