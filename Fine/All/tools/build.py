"""Build or verify the MTR 4 China Trains resource pack. Run after the three series builds."""
import argparse
from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from plates import overlays

HOME = Path(__file__).resolve().parents[1]
FINE = HOME.parent
OUTPUT = FINE.parent / 'ChinaTrains-All-MTR4-1.21.4.zip'
INDEX = 'assets/mtr/mtr_custom_resources.json'
CREDIT = 'powered by xingzihai'
REPO = 'https://github.com/xingzihai/MTR-China-Trains'
META = {'pack': {'pack_format': 46, 'description': '中国列车追加包 · 免费\n'+CREDIT}}
SIGNATURE = ('# '+CREDIT+'\n# '+REPO+'\n# Original artwork: CC BY-NC-SA 4.0 (see NOTICE.txt)\n').encode('ascii')
SHARED = {'pack.mcmeta', 'pack.png', INDEX}
SERIES = [
    ('Rail', 'cnrail', 48, 200, 0),
    ('Metro', 'cnmetro', 60, 231, 0),
    ('Urban', 'cnurban', 46, 137, 5),
]

def check(ok, message):
    if not ok:
        raise ValueError(message)

def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8')

def collect(stack):
    result = {'vehicles': [], 'rails': []}
    sources = {}
    ids = set()
    for group, sub, count, num_cars, num_rails in SERIES:
        path = FINE/group/f'China{group}-Fine-MTR4-1.21.4.zip'
        src = stack.enter_context(ZipFile(path))
        names = src.namelist()
        check(len(set(names)) == len(names) and SHARED <= set(names), f'Unexpected ZIP layout in {path}')
        check(json.loads(src.read('pack.mcmeta'))['pack']['pack_format'] == 46, f'Wrong pack format in {path}')
        definition = json.loads(src.read(INDEX))
        check(set(definition) <= result.keys(), f'Unrecognised MTR resource type in {path}')
        for key, n in [('vehicles', num_cars), ('rails', num_rails)]:
            items = definition.get(key, [])
            check(len(items) == n, f'Unexpected count of {key} in {path}')
            for obj in items:
                name = obj['id']
                check(name and name not in ids, f'Duplicate ID {name}')
                ids.add(name)
            result[key].extend(items)
        for name in set(names) - SHARED:
            check(re.fullmatch(r'assets/mtr/'+sub+r'/[-_.a-z0-9/]+', name) and '..' not in name,
                  f'Invalid asset path {name}')
            check(name not in sources, f'Asset collision {name}')
            sources[name] = src

        # A consist may contain the same entry several times. Preserve every position.
        cards = json.loads((path.parent / 'gallery/catalog.js').read_text('utf8').split('=', 1)[1].strip().rstrip(';'))
        check(len(cards) == count, f'Unexpected catalog size in {group}')
        cars = {c['id']: c for c in definition['vehicles']}
        tracks = {r['id'] for r in definition.get('rails', [])}
        check(set(cars) == {v['id'] for c in cards for v in c['formation']}, f'Missing entries in {group}')
        for card in cards:
            if tracks:
                check('curban_'+card['trackKey'] in tracks, f"Missing track for {card['key']}")
            previous = False
            for item in card['formation']:
                car = cars[item['id']]
                check(all(car[k] == item[k] for k in ('name','length','id')), 'Catalog mismatch '+item['id'])
                check(car['hasGangway1'] == previous, 'Gangway mismatch '+item['id'])
                previous = car['hasGangway2']
            check(not previous, 'Open gangway at end of '+card['key'])
        print(f'{group}: {count} consists, {num_cars} vehicles, {num_rails} rail styles')
    return result, sources

def members(index):
    credit = '\n' + CREDIT + ' · 免费下载\n' + REPO
    vehicles = [dict(v, description=v['description']+credit) for v in index['vehicles']]
    files = {'pack.mcmeta': encode(META), 'pack.png': (HOME/'pack.png').read_bytes(),
             INDEX: encode(dict(index, vehicles=vehicles))}
    for name in ('NOTICE.txt','CREDITS.md','LICENSES/CC-BY-NC-SA-4.0.txt','LICENSES/CC0-1.0.txt'):
        files[name] = (HOME/name).read_bytes()
    check(REPO.encode() in files['NOTICE.txt'] and CREDIT.encode() in files['NOTICE.txt'], 'Wrong distribution notice')
    return files

def asset(name, sources, plates):
    data = plates[name] if name in plates else sources[name].read(name)
    return SIGNATURE+data if name.endswith('.obj') else data

def write(output, headers, sources, plates):
    with ZipFile(output, 'w') as z:
        for name in list(headers) + sorted(sources):
            raw = headers[name] if name in headers else asset(name, sources, plates)
            info = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, raw, compress_type=ZIP_DEFLATED, compresslevel=6)

def verify(output, headers, sources, plates):
    with ZipFile(output) as z:
        files = z.namelist()
        check(len(files) == len(set(files)) and set(files) == headers.keys() | sources.keys(), 'Unexpected ZIP members')
        # Reading each member also runs zipfile's CRC validation.
        for name, payload in headers.items():
            check(z.read(name) == payload, f'Incorrect {name}')
        pending = [json.loads(z.read(INDEX))]
        seen = set()
        while pending:
            obj = pending.pop()
            if isinstance(obj, dict):
                pending.extend(obj.values())
            elif isinstance(obj, list):
                pending.extend(obj)
            elif isinstance(obj, str) and obj.startswith('mtr:'):
                name = 'assets/' + obj.replace(':', '/', 1)
                if name in seen:
                    continue
                check(name in sources, f'Unresolved resource {obj}')
                seen.add(name)
                raw = z.read(name)
                check(raw == asset(name, sources, plates), f'Asset changed {name}')
                if name.endswith('.json'):
                    pending.append(json.loads(raw))
        check(seen == sources.keys(), f'Unreferenced assets {sources.keys()-seen}')
        print(f'Checked {len(files)} ZIP members, including {len(seen)} referenced assets.')
        print(dict(Counter(Path(n).suffix for n in seen)))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify only, without changing the ZIP.')
    parser.add_argument('--output', type=Path, default=OUTPUT, help='Target ZIP path')
    args = parser.parse_args()
    output = args.output.resolve()
    with ExitStack() as stack:
        index, sources = collect(stack)
        headers = members(index)
        plates = overlays(index, lambda name: sources[name].read(name), CREDIT, REPO)
        check(plates and plates.keys() <= sources.keys() and
              all(n.endswith(('.obj','.png')) for n in plates), 'Unexpected cab overlay')
        print(f'Cab artwork applied to {len(plates)} model and texture files')
        if args.check:
            verify(output, headers, sources, plates)
        else:
            check(output.suffix.lower()=='.zip' and all(Path(z.filename).resolve()!=output for z in set(sources.values())), 'Choose a separate ZIP path')
            with NamedTemporaryFile(dir=output.parent, prefix='.ChinaTrains-', suffix='.tmp', delete=False) as f:
                temp = Path(f.name)
            try:
                write(temp, headers, sources, plates)
                verify(temp, headers, sources, plates)
                temp.chmod(0o644)
                temp.replace(output)
            finally:
                temp.unlink(missing_ok=True)
    digest = sha256()
    with output.open('rb') as file:
        for chunk in iter(lambda: file.read(1048576), b''):
            digest.update(chunk)
    print(f'{output.name}  {output.stat().st_size:,} bytes\nSHA-256  {digest.hexdigest()}')

if __name__ == '__main__':
    main()
