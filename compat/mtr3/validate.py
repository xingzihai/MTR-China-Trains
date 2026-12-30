"""Resource dependency and formation checks. Does not require the Minecraft client."""
# SPDX-License-Identifier: AGPL-3.0-only
import json,zipfile,sys,math,re,csv,io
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
assert z.read(base+'train.js')==b'\n'.join((here/f).read_bytes() for f in ('display.js','joints.js','train.js'))
assert base+'bellows.png' in allfiles and base+'bellows.obj' in allfiles
assert z.read('MTR3.tsv')==file.with_suffix('.tsv').read_bytes()
ts=load('assets/mtr/mtr_custom_resources.json')['custom_trains']
rows=list(csv.reader(io.StringIO(z.read("MTR3.tsv").decode("utf-8-sig")),delimiter="\t"))[1:]
registry={r[0]:r for r in rows}
assert len(rows)==len(registry)==len(ts)
assets=set()
adapters=set()
profiles=set()
consists=set()
counts=Counter(trains=len(ts))
for code,t in ts.items():
    key=code[4:]
    assert t['script_texts']==['var ctKey = "'+key+'";']
    assert t['script_files']==['mtr:ct3/train.js']
    p=load(base+'trains/'+key+'.json')
    assert t['base_type']==f"train_{p['pitch']-1}_2"
    assert len(p['lengths'])==len(p['cars']) and min(p['lengths'])>0
    consist=tuple(p['cars'])
    consists.add(consist)
    assert registry[key][5]==','.join(consist)
    assert registry[key][2:5]==list(map(str,[len(consist),p['pitch'],len(consist)*p['pitch']+1]))
    if len(consist)==2:
        assert p['infill'].endswith('_infill')
        adapters.add(p['infill'])
    profiles.add(t['bve_sound_base_id'])
    assert p['pitch']*.22<t['bogie_position']<p['pitch']*.37
    assets.update(consist)
counts['cars']=len(assets)
counts['infill']=len(adapters)
counts['sounds']=len(profiles)
for profile in profiles:
    if not profile.startswith('ct_'):continue
    folder='assets/mtr/sounds/'+profile+'/'
    cfg=z.read(folder+'sound.cfg')
    assert folder+'train.dat' in allfiles
    sounds=load('assets/mtr/sounds.json')
    for name in re.findall(rb'=\s*([a-z0-9]+)\.wav',cfg):
        for clip in sounds[profile+'_'+name.decode()]['sounds']:
            assert 'assets/mtr/sounds/'+clip['name'][4:]+'.ogg' in allfiles
for id in assets | adapters:
    car=load(base+'cars/'+id+'.json')
    assert len(car['shapes'])==3
    adapter=id in adapters
    assert len(car['fit'])==2 and all(math.isfinite(x) and x>0 for x in car['fit'])
    assert len(car['gangways'])==2 and all(isinstance(v,bool) for v in car['gangways'])
    assert car['motion'] in ('STANDARD','PLUG_FAST','PLUG_SLOW_2')
    if adapter:
        assert all(car['gangways']) and not car['dial'] and not car['screen']
    if car['dial']:
        assert base+'pis/'+id+'_dmi.obj' in allfiles
        counts['dials']+=1
    if car['screen']:
        assert base+'pis/'+id+'.obj' in allfiles
        counts['displayCars']+=1
    for mesh,texture,parts in car['shapes']:
        assert base+mesh in allfiles and base+texture in allfiles
        assert parts
        for groups,stage,condition,x,zoff,positions in parts:
            assert groups and positions and all(len(a)==4 and a[0] in (-1,1) and all(map(math.isfinite,a)) for a in positions)
            assert condition in ('','ON_ROUTE_FORWARDS','ON_ROUTE_BACKWARDS','AT_DEPOT') or re.fullmatch('DOORS_(OPENED|CLOSED)(_ALL|_LEFT|_RIGHT)?',condition)
            if x:
                assert zoff and len(positions)==1
                if adapter:
                    counts['infillLeaves']+=1
                else:
                    counts['leaves']+=1
                    counts[car['motion']]+=1
if 'assets/mtrsteamloco/rails/ct3.json' in allfiles:
    for rail in load('assets/mtrsteamloco/rails/ct3.json').values():
        for k in ['model','textureId']:assert 'assets/'+rail[k].replace(':','/') in allfiles
        counts['rails']+=1
if len(ts)==170:
    assert counts['rails']==5 and counts['infill']==4
    assert counts['cars']>=626 and counts['displayCars']>=584 and counts['leaves']>=5914
    if 'cn_cr400af_access' in assets:
        assert len(consists)==170
        assert counts['dials'] and counts['STANDARD'] and counts['PLUG_SLOW_2']
        assert counts['sounds']>1
    else:
        assert counts['cars']==626 and counts['leaves']==5914
assert {base+'cars/'+cid+'.json' for cid in assets|adapters}=={f for f in allfiles if f.startswith(base+'cars/')}
print(counts,digest)
