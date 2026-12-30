"""Rebuild the 170 formation cab and livery revision from the untouched v1.3.0 ZIP.

The shape files are compiled offline. No website access or Minecraft installation
is needed to reproduce either resource pack.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from importlib import import_module
import json
from precision import Overlay, INDEX, SIGNATURE, CREDIT, check_vehicles, tables, encode
from identity import sha

BASE = 'b1b5cf523cf1a61459ea1883dc05a427b98393038ee413a057358d931ca0452f'
STAGES = ('beijing_badges', 'nose_restoration', 'bjwh_uv', 'metro_side',
          'rail_revision', 'urban_revision')
DATA = Path(__file__).resolve().parents[2]/'detail'

def build(source, dest):
    if source.resolve() == dest.resolve() or dest.suffix != '.zip':
        raise ValueError('Use a different output ZIP')
    if sha(source) != BASE:
        raise ValueError('Expected ChinaTrains-Precision-MTR4-1.21.4.zip from v1.3.0')
    dest.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(source) as z, TemporaryDirectory(prefix='.marks-', dir=dest.parent) as t:
        ctx = Overlay(z, Path(t))
        index = json.loads(z.read(INDEX))
        vehicles = index['vehicles']
        ids = {v['id'] for v in vehicles}
        assert len(ids) == 634
        for stage in STAGES:
            print('Applying',stage,flush=True)
            ctx.apply(import_module(stage), vehicles)
        forms = check_vehicles(ctx,vehicles,ids)
        assert len(forms) == 170
        guide = tables(vehicles,forms)
        assert guide == z.read('FORMATIONS.tsv'), 'Formation or selected vehicle changed'
        ctx.write(INDEX, encode(index))
        meta = json.loads(z.read('pack.mcmeta'))
        meta['pack']['description'] = '中国列车 · Precision 车徽校正版 · 170 款 · 免费\n'+CREDIT
        ctx.write('pack.mcmeta', encode(meta))
        ctx.write('OPERATOR_MARKS.md',(DATA/'OPERATOR_MARKS.md').read_bytes())
        ctx.write('MARK_SOURCES.tsv',(DATA/'mark_sources.tsv').read_bytes())
        names = set(z.namelist()) | ctx.files
        assert len(names) >= len(z.namelist())
        stage = Path(t)/'pack.zip'
        print('Packaging',len(names),'entries',len(ctx.files),'writes',flush=True)
        with ZipFile(stage,'w',ZIP_DEFLATED,allowZip64=True) as out:
            for name in sorted(names):
                data = ctx.read(name)
                if name.endswith('.obj') and not data.startswith(SIGNATURE):
                    data = SIGNATURE+data
                out.writestr(ZipInfo(name,(2026,1,1,0,0,0)),data,
                             compress_type=ZIP_DEFLATED,compresslevel=4)
        with ZipFile(stage) as finished:
            assert finished.testzip() is None
        stage.replace(dest)
        dest.with_suffix('.tsv').write_bytes(guide)
        digest = sha(dest)
        dest.with_suffix('.zip.sha256').write_text(digest+'  '+dest.name+'\n',encoding='utf8')
        print(dest,len(vehicles),'cars',len(forms),'formations',digest)

if __name__=='__main__':
    cmd = ArgumentParser(description=__doc__)
    cmd.add_argument('--input', required=True, type=Path)
    cmd.add_argument('--out', required=True, type=Path)
    args = cmd.parse_args()
    build(args.input,args.out)
