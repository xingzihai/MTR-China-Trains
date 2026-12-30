# SPDX-License-Identifier: AGPL-3.0-only
"""Build only the nine needed WebGL inputs from the same pack used by all shots."""
from pathlib import Path
import hashlib, json, sys
here = Path(__file__).resolve().parent
fine = Path.cwd()/'Fine'
sys.path.insert(0,str(fine/'All/tools'))
from web_stock import Edition, export

def ready(folder,keys):
    try:
        for key in keys:
            raw=(folder/(key+'.js')).read_text('ascii')
            data=json.loads(raw[raw.index('{'):raw.rindex('}')+1])
            assert data['key']==key and data['signs'] and data['instances']
            if not (folder/(data['atlas']+'.js')).is_file(): return False
        return True
    except (OSError, ValueError, KeyError, AssertionError):return False

for series,keys in [('Metro','bj1 nb1 cd1 sy1 nt1 hh1 nn1 sjz1'.split()),('Urban',['bs1'])]:
    edition=Edition(fine/series)
    edition.out=here/'stock'/series/'gallery/3d'
    stamp=edition.out/'pack.sha256'
    digest=hashlib.sha256()
    cfg=json.loads(edition.read('mtr:mtr_custom_resources.json'))
    catalog=(fine/series/'gallery/catalog.js').read_bytes()
    digest.update(catalog)
    ids={car['id'] for c in json.loads(catalog.split(b'=',1)[1].strip().rstrip(b';')) if c['key'] in keys for car in c['formation']}
    vehicles={v['id']:v for v in cfg['vehicles'] if v['id'] in ids}
    assert set(vehicles)==ids
    resources={'mtr:mtr_custom_resources.json'}
    for v in vehicles.values():
        for group in ('models','bogie1Models','bogie2Models'):
            for model in v[group]:
                resources.update(res for k,res in model.items() if k.endswith('Resource') and isinstance(res,str))
    for src in sorted(resources):digest.update(edition.read(src))
    for src in ('web_stock.py','instances.py','precision_formations.py'):digest.update((fine/'All/tools'/src).read_bytes())
    if not (stamp.is_file() and stamp.read_text()==digest.hexdigest() and ready(edition.out,keys)):
        export(edition,keys)
        assert ready(edition.out,keys)
        stamp.write_text(digest.hexdigest())
