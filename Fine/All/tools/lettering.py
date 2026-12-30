"""Apply photographed lettering to the MTR4 emblem edition.

Supply the base emitted by emblems.py. Regenerate MTR 3 from the output
using compat/mtr3/build.py to translate the changed instance bindings. No modification of train plans or of global game fonts.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import argparse
import importlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZipFile
from precision import Overlay, INDEX, CREDIT, encode, check_vehicles
from identity import sha
from audit import decode, winding

HERE=Path(__file__).resolve().parent
DATA=HERE.parents[1]/'detail'
STAGES=('metro_lettering','metro_digits','rail_type','urban_type')
SOURCE4='ChinaTrains-Emblems-MTR4-1.21.4.zip'
def assert_matching(src):
    if sha(src)!=src.with_suffix('.zip.sha256').read_text().split()[0]:
        raise ValueError('Input digest mismatch: '+src.name)

def publish(source,stage,dest,changes):
    # Info-ZIP copies the unmodified streams without re-encoding gigabytes
    # of unrelated game resources. No archive member is extracted by a shell.
    env={**os.environ,'TZ':'UTC','ZIPOPT':''}
    work=stage.parent/(dest.stem+'.zip')
    for k in changes:
        os.utime(stage/k,(1767225600,1767225600))
    shutil.copyfile(source,work)
    subprocess.run(['zip','-X','-4','-q',str(work),*sorted(changes)],check=True,cwd=stage,env=env)
    with ZipFile(work) as z, ZipFile(source) as src:
        assert len(z.namelist())==len(set(z.namelist()))
        assert set(z.namelist())==set(src.namelist())|changes
        for name in z.namelist():
            if name in changes:assert z.read(name)==(stage/name).read_bytes(),name
            else:assert z.getinfo(name).CRC==src.getinfo(name).CRC,name
    work.replace(dest)
    shutil.copyfile(source.with_suffix('.tsv'),dest.with_suffix('.tsv'))
    digest=sha(dest)
    dest.with_suffix('.zip.sha256').write_text(digest+'  '+dest.name+'\n')
    print(dest.name,len(changes),digest,flush=True)

def build(base,out):
    base,out=base.resolve(),out.resolve()
    if base==out:raise ValueError('The output needs a separate directory')
    out.mkdir(exist_ok=True,parents=True)
    f4=base/SOURCE4
    assert_matching(f4)
    with tempfile.TemporaryDirectory(prefix='.type-',dir=out) as t, ZipFile(f4) as z4:
        root=Path(t)
        current=Overlay(z4,root/'v4')
        data=json.loads(z4.read(INDEX))
        vs=data['vehicles']
        assert len(vs)==634 and 'OPERATOR_MARKS.md' in z4.namelist()
        for stage in STAGES:
            print('Applying',stage,flush=True)
            current.apply(importlib.import_module(stage),vs)
        assert data==json.loads(z4.read(INDEX))
        assert len(check_vehicles(current,vs,{v['id'] for v in vs}))==170
        for k in sorted(current.files):
            assert k in z4.namelist() and k.startswith('assets/mtr/cn')
            if k.endswith('.obj'):
                stats=winding(decode(current.read(k)))
                if stats['reversed'] or stats['degenerate']:raise ValueError((k,stats))
        meta=json.loads(current.read('pack.mcmeta'))
        meta['pack']['description']='中国列车 · Precision 车徽与字标校正版 · MTR 4 · 170 款 · 免费\n'+CREDIT
        current.write('pack.mcmeta',encode(meta))
        current.write('LETTERING.md',(DATA/'LETTERING.md').read_bytes())
        current.write('LETTERING.tsv',(DATA/'lettering.tsv').read_bytes())
        publish(f4,current.stage,out/SOURCE4,current.files)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--base',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    build(args.base,args.out)
