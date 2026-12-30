"""Build a paired Precision edition from the pinned Fidelity atlas and OBJ set.

No game directory is touched. All resource writes are staged before publication.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from argparse import ArgumentParser
import csv, hashlib, importlib, io, json, os, sys
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from PIL import Image

HOME=Path(__file__).resolve().parent
FINE=HOME.parents[1]
sys.path[:0]=[str(HOME),str(FINE)]
from build import INDEX,SIGNATURE,CREDIT,REPO
from identity import path,sha
from precision_formations import catalogue

BASE='6e80f320b8ebb4a9a61d1228d17f1462168d2ab179cbe1fd8f079042de8989ec'
ART=('surface_finish','decal_repair','makers_precision','serials','routeplates','cab_text')
MESH=('eye_precision','hk_tram','tram_bogies','loco_precision','metro_roofs',
      'cr_seats','express_seats','door_modes','gangway_fit','stock_sound')
EXPECTED={'cn_cr400af_access','cn_cr400bf_access','cn_tw700t_short','cn_tw700t_express_panto',
          'cn_tw700t_family','cn_tw700t_access','cn_emu3000_access_panto','cn_emu3000_family_panto'}

def encode(data):
    return json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()

class Overlay:
    def __init__(self,z,stage):
        self.z,self.stage=z,stage
        self.files=set()
        self.touched=set()
    def read(self,k):
        return (self.stage/k).read_bytes() if k in self.files else self.z.read(k)
    def write(self,k,v):
        if PurePosixPath(k).is_absolute() or '..' in PurePosixPath(k).parts or '\\' in k:raise ValueError(k)
        if not isinstance(v,(bytes,bytearray)) or not v:raise ValueError('Expected nonempty bytes at '+k)
        target=self.stage/k
        target.parent.mkdir(exist_ok=True,parents=True)
        target.write_bytes(v)
        self.files.add(k); self.touched.add(k)
    def apply(self,module,vs):
        self.touched.clear()
        before={v['id']:encode(v) for v in vs}
        fn=getattr(module,'apply',getattr(module,'prepare',None))
        result=fn(vs,self.read,self.write) if fn else None
        if result:print(module.__name__,str(result)[:260],flush=True)
        modified=sum(before.get(v['id'])!=encode(v) for v in vs)
        print(module.__name__,len(self.touched),'assets,',modified,'vehicle metadata changes',flush=True)
    def paint(self,art,atlases):
        for k in sorted(atlases):
            with Image.open(io.BytesIO(self.read(k))) as source:
                im=source.convert('RGBA')
            for module in art:
                if hasattr(module,'paint'):module.paint(k,im)
            if im.size!=source.size or im.mode!='RGBA':raise ValueError(k)
            buf=io.BytesIO()
            im.save(buf,'PNG',compress_level=3)
            self.write(k,buf.getvalue())
            print('Atlas',k,im.size,flush=True)

def check_vehicles(ctx,vs,old_ids):
    ids={v['id'] for v in vs}
    assert len(vs)==len(ids) and ids==old_ids|EXPECTED,(len(ids),ids-old_ids,old_ids-ids)
    for v in vs:
        if not all(x in v['description'] for x in (CREDIT,REPO)):raise ValueError(v['id'])
        assert v['length']>0 and v['bogie1Position']<v['bogie2Position']
        for group in ('models','bogie1Models','bogie2Models'):
            assert v[group] and sum(m['modelResource'].endswith('.obj') for m in v[group])==1
            for model in v[group]:
                for key,val in model.items():
                    if key.endswith('Resource'):
                        name=path(val)
                        if name not in ctx.files and name not in ctx.z.NameToInfo:raise ValueError((v['id'],name))
    return catalogue(vs)

def tables(vs,forms):
    by={v['id']:v for v in vs}
    stream=io.StringIO()
    t=csv.writer(stream,delimiter='\t',lineterminator='\n')
    t.writerow(['代号','编组','节数','车长合计（格）','从前至后选车','车辆 ID 顺序'])
    for key,(_,label,seq) in forms.items():
        t.writerow([key,label,len(seq),round(sum(by[i]['length'] for i in seq),3),
                    ' → '.join(by[i]['name'] for i in seq),','.join(seq)])
    return stream.getvalue().encode('utf-8-sig')

def build(source,dest):
    assert sha(source)==BASE,'Use ChinaTrains-Fidelity-MTR4-1.21.4.zip, not a repacked ZIP'
    assert source.resolve()!=dest.resolve()
    dest.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(source) as z,TemporaryDirectory(prefix='.precision-',dir=dest.parent) as tmp:
        ctx=Overlay(z,Path(tmp))
        data=json.loads(z.read(INDEX))
        vs=data['vehicles']
        old={v['id'] for v in vs}
        atlases={path(v['models'][0]['textureResource']) for v in vs}
        assert len(old)==626 and len(atlases)==27
        art=[importlib.import_module(n) for n in ART]
        for module in art:ctx.apply(module,vs)
        for n in MESH:ctx.apply(importlib.import_module(n),vs)
        forms=check_vehicles(ctx,vs,old)
        guide=tables(vs,forms)
        ctx.write('FORMATIONS.tsv',guide)
        ctx.write(INDEX,encode(data))
        meta=json.loads(z.read('pack.mcmeta'))
        meta['pack']['description']='中国列车 · 实车精修版 Precision · 170 款 · 免费\n'+CREDIT
        ctx.write('pack.mcmeta',encode(meta))
        ctx.paint(art,atlases)
        # Only drop outdated unreferenced OBJ / property triples. Never drop
        # nested resources such as bellows textures, credits or sound tables.
        def resources(cars):
            return {path(m[k]) for v in cars for g in ('models','bogie1Models','bogie2Models')
                    for m in v[g] for k in ('modelResource','modelPropertiesResource','positionDefinitionsResource')}
        obsolete=resources(json.loads(z.read(INDEX))['vehicles'])-resources(vs)
        keys=(set(z.namelist())|ctx.files)-obsolete
        f=Path(tmp)/'pack.zip'
        with ZipFile(f,'w',ZIP_DEFLATED,allowZip64=True) as out:
            for k in sorted(keys):
                raw=ctx.read(k)
                if k.endswith('.obj') and not raw.startswith(SIGNATURE):raw=SIGNATURE+raw
                out.writestr(ZipInfo(k,(2026,1,1,0,0,0)),raw,compress_type=ZIP_DEFLATED,compresslevel=4)
        f.replace(dest)
        print(len(vs),'cars',len(forms),'formations',len(keys),'entries',len(obsolete),'superseded files removed')
        dest.with_suffix('.tsv').write_bytes(guide)
        dest.with_suffix('.zip.sha256').write_text(sha(dest)+'  '+dest.name+'\n',encoding='utf8')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    build(args.source,args.out)
