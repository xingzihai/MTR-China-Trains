"""Check output coverage, preservation of moving parts, and atlas identity across versions."""
# SPDX-License-Identifier: AGPL-3.0-only
import csv, json, sys
from pathlib import Path
from collections import Counter
from zipfile import ZipFile
from identity import BASE, FINE, INDEX, path, sha, layout
from finish import adjust,settings

def check(base,v4,v3):
    assert sha(base)==BASE
    for file in (v4,v3):
        assert sha(file)==file.with_suffix('.zip.sha256').read_text().split()[0]
    db=json.loads((FINE/'detail/identity_tiles.json').read_text())
    totals=Counter()
    with ZipFile(base) as src, ZipFile(v4) as new, ZipFile(v3) as old:
        assert src.namelist()==new.namelist()
        assert src.read(INDEX)==new.read(INDEX)
        for atlas,item in db.items():
            assert new.read(atlas)==old.read(atlas.replace('assets/mtr/','assets/mtr/ct3/'))
            totals['prints']+=len(item['print'])
            totals['paint_samples']+=sum(r[-1] is not None for r in item['print'])
            totals['tags']+=sum(len(r[2]) for r in item['plates'])
        layout(src,db)
        unique={}
        for c in json.loads(new.read(INDEX))['vehicles']:
            model=c['models'][0]
            unique.setdefault(path(model['modelResource']),(c['id'],db[path(model['textureResource'])]['size']))
        for f in src.namelist():
            if f in db:continue
            if f=='pack.mcmeta':
                assert new.read(f)==src.read(f).replace(b'1.2.0','实车精修版'.encode())
                assert '实车精修版' in old.read(f).decode()
                continue
            if not f.endswith('.obj'):
                assert src.getinfo(f).CRC==new.getinfo(f).CRC
                continue
            a,b=src.read(f),new.read(f)
            if f not in unique:
                assert a.count(b'\nf ')==b.count(b'\nf ')
                continue
            totals['bodies']+=1
            added=b.count(b'\nf ')-a.count(b'\nf ')
            assert added>0
            totals['new_triangles']+=added
            def parse(data):
                head,*g=data.split(b'\ng ')
                return head.split(b'\nvt ',1)[0],{k:v.rstrip() for k,v in (l.split(b'\n',1) for l in g)}
            cid,size=unique[f]
            head,*groups=a.split(b'\ng ')
            p,tail=head.split(b'\nvt ',1)
            t,n=tail.split(b'\nvn ',1)
            corrected,gs=adjust(cid,p,t,groups,size)
            if p!=corrected:
                # No changed position index may be referenced by a moving part.
                import numpy as np
                def vertices(blob):
                    return np.fromstring(blob.split(b'\nv ',1)[1].replace(b'\nv ',b' '),sep=' ').reshape(-1,3)
                affected=np.where(np.any(vertices(p)!=vertices(corrected),axis=1))[0]+1
                for g in gs:
                    if g.startswith((b'body\n',b'repeat_body_')):continue
                    ids=np.fromstring(g.split(b'\nf ',1)[1].replace(b'\nf ',b' ').replace(b'/',b' '),sep=' ',dtype=np.int32).reshape(-1,3)[:,0]
                    assert not np.isin(ids,affected).any(),(cid,g[:30])
                totals['refitted_bodies']+=1
            totals['duplicates_removed']+=sum(g.count(b'\nf ') for g in groups)-sum(g.count(b'\nf ') for g in gs)
            before,original=parse(b'\ng '.join([corrected+b'\nvt '+tail,*gs]))
            after,final=parse(b)
            assert after.startswith(before+b'\nv ') and original.keys()==final.keys()
            for k,faces in original.items():
                if k==b'body' or k.startswith(b'repeat_body_'):assert final[k].startswith(faces)
                else:assert faces==final[k],(f,k)
    with v4.with_suffix('.tsv').open() as stream:
        rows=list(csv.DictReader(stream,delimiter='\t'))
    assert len({r['key'] for r in rows})==170
    for r in rows:
        assert int(r['vehicles'])==int(r['plate'])>0
        assert bool(r['manufacturer'])==bool(int(r['maker']))
        for col in ['graphic','type','maker','plate']:totals[col]+=bool(int(r[col]))
    assert totals['duplicates_removed']==352
    print(dict(totals))
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
