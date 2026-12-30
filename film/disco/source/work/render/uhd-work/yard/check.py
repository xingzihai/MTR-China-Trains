# SPDX-License-Identifier: AGPL-3.0-only
"""Check 4K frames & cross-reference source OBJ/PNG bytes with the uninstanced series source packs."""
from pathlib import Path
import retime
import csv, hashlib, json, zipfile, sys, io, functools, time
import numpy as np
from PIL import Image

d = Path(__file__).resolve().parent
refs = d.parent/'ref'
roster = list(csv.DictReader(open('film/edit/170.tsv'),delimiter='\t'))[49:65]
series=('Metro','Urban')
@functools.lru_cache(None)
def info(section):
    root=Path('Fine')/section
    cards=json.loads((root/'gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';'))
    vs={v['id']:v for v in json.loads((root/'pack/assets/mtr/mtr_custom_resources.json').read_text())['vehicles']}
    return root,vs,{c['key']:c for c in cards}
def models():
    with zipfile.ZipFile('Fine/Metro/ChinaMetro-Fine-MTR4-1.21.4.zip') as metro, zipfile.ZipFile('Fine/Urban/ChinaUrban-Fine-MTR4-1.21.4.zip') as urban,open(d/'models.tsv','w') as f:
        print('beat','key','series','vehicle','asset_path','sha256','series_zip_match',sep='\t',file=f)
        files = {}
        for beat,key in [(r['beat'],r['key']) for r in roster]+[('side','nn1'),('side','hkm')]:
            section='Urban' if key=='wu1' else 'Metro'
            z=urban if section=='Urban' else metro
            root,vs,cards=info(section)
            c=cards[key]
            ids=[car['id'] for car in c['formation'][:2]]
            for i,veh in enumerate(ids):
                if veh not in vs:veh='cn_'+veh
                v=vs[veh]
                if not i and '--models' not in sys.argv:
                    evidence=json.loads((d/(key+'.json')).read_text())
                    assert evidence[:5]==[section,key,veh,v['models'][0]['modelResource'],v['models'][0]['textureResource']],key
                for a in ('models','bogie1Models','bogie2Models'):
                    for kind in (('modelResource','textureResource') if a=='models' else ('modelResource',)):
                        rel='assets/'+v[a][0][kind].replace(':','/')
                        if rel not in files:
                            raw=(root/'pack'/rel).read_bytes()
                            assert z.read(rel)==raw,rel
                            files[rel]=hashlib.sha256(raw).hexdigest()
                        print(beat,key,section,veh,rel,files[rel],'yes',sep='\t',file=f)
    print('Verified',len(files),'unique files against',series,'raw series packs')
def frames():
    hashes=set()
    board=Image.new('RGB',(1280,8*180))
    with open(d/'frames.sha256','w') as stream,open(d/'frames.tsv','w') as stats:
        print('beat','key','frame','source_start','center_luma_corr','mean_y','source_mean_y',sep='\t',file=stats)
        for j,r in enumerate(roster):
            beat,key=r['beat'],r['key']
            for q,clock in retime.samples(1272+j*24,1296+j*24):
                p=d/'frames'/key/f'{q:03d}.png'
                if '--follow' in sys.argv:
                    start=time.monotonic()
                    while not p.exists() and time.monotonic()-start<90:time.sleep(1.)
                raw=p.read_bytes()
                value=hashlib.sha256(raw).hexdigest()
                assert value not in hashes,p
                hashes.add(value)
                print(value,' '+str(p.relative_to(d)),file=stream)
                with Image.open(io.BytesIO(raw)) as im:
                    assert im.size==(3840,2160) and im.mode=='RGB',p
                    im.verify()
                if q not in (0,12,23):continue
                ref=refs/f'{int(clock):04d}.jpg'
                if not ref.is_file():continue
                new=Image.open(io.BytesIO(raw)).resize((320,180),Image.Resampling.LANCZOS)
                old=Image.open(ref).resize((320,180),Image.Resampling.LANCZOS)
                if q==12:
                    board.paste(old,((j%2)*640,j//2*180))
                    board.paste(new,((j%2)*640+320,j//2*180))
                a,b=(np.array(f.convert('L'))[45:130].astype(float) for f in (new,old))
                corr=np.corrcoef(a.ravel(),b.ravel())[0,1]
                print(beat,key,q,r['start_frame'],round(corr,5),round(a.mean(),2),round(b.mean(),2),sep='\t',file=stats)
    assert len(hashes)==retime.frame(1656)-retime.frame(1272)
    if refs.is_dir():board.save(d/'comparison.jpg',quality=93)
    print('Verified',len(hashes),'unique 3840 x 2160 RGB frames')
if '--models' not in sys.argv:frames()
models()
