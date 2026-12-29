"""Build or verify the MTR 4 China Trains resource pack. Run after the three series builds."""
import argparse
from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile, TemporaryDirectory
import instances
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from plates import overlays

HOME = Path(__file__).resolve().parents[1]
FINE = HOME.parent
OUTPUT = FINE.parent / 'ChinaTrains-All-MTR4-1.21.4.zip'
INDEX = 'assets/mtr/mtr_custom_resources.json'
CREDIT = 'powered by xingzihai'
REPO = 'https://github.com/xingzihai/MTR-China-Trains'
META = {'pack': {'pack_format': 46, 'description': '中国列车追加包 1.2.0 · 免费\n'+CREDIT}}
SIGNATURE = ('# '+CREDIT+'\n# '+REPO+'\n# Original artwork: CC BY-NC-SA 4.0 (see NOTICE.txt)\n').encode('ascii')
SHARED = {'pack.mcmeta', 'pack.png', INDEX}
SERIES = [
    ('Rail', 'cnrail', 54, 226, 0),
    ('Metro', 'cnmetro', 66, 249, 0),
    ('Urban', 'cnurban', 50, 151, 5),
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
    keys = set()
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
        series_keys = {card['key'] for card in cards}
        check(len(series_keys) == count and not keys & series_keys, f'Duplicate formation key in {group}')
        keys.update(series_keys)
        cars = {c['id']: c for c in definition['vehicles']}
        tracks = {r['id'] for r in definition.get('rails', [])}
        check(set(cars) == {v['id'] for c in cards for v in c['formation']}, f'Missing entries in {group}')
        for card in cards:
            check(card['formation'], f"Empty formation: {card['key']}")
            order = [cars[v['id']] for v in card['formation']]
            # Single cars, coupled locomotives, passenger trains and distributed
            # traction use different arrangements of MTR cab direction flags.
            roles = [next(t for t in v['tags'] if t.startswith('type:')) for v in order]
            check(roles[0] in ('type:cab_3','type:cab_1'), f"Missing lead cab: {card['key']}")
            if roles[0]=='type:cab_3':
                first_trailer=1
                last=len(roles)
            elif len(roles)==1:
                first_trailer=last=1
            elif 'kind:locomotive' in order[0]['tags'] and roles[1]=='type:cab_2':
                first_trailer=2
                last=len(roles)
            else:
                check(roles[-1]=='type:cab_2',f"Missing rear cab: {card['key']}")
                first_trailer=1
                last=len(roles)-1
            check(all(r=='type:trailer' for r in roles[first_trailer:last]),
                  f"Unexpected intermediate cab: {card['key']}")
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

def read(name,sources,plates):
    if name not in plates:return sources[name].read(name)
    item=plates[name]
    return item.read_bytes() if isinstance(item,Path) else item

def asset(name, sources, plates):
    data = read(name,sources,plates)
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
                elif name.endswith('.obj') and b'\nmtllib ' in raw:
                    check(raw.count(b'\nmtllib ')==1 and b'\nmtllib coats.mtl\n' in raw,
                          'Wrong material file: '+name)
                    pending.append(obj.rsplit('/',1)[0]+'/coats.mtl')
                elif name.endswith('.mtl'):
                    check(raw==instances.LIBRARY,'Incorrect texture alias '+name)
        check(seen == sources.keys(), f'Unreferenced assets {sources.keys()-seen}')
        print(f'Checked {len(files)} ZIP members, including {len(seen)} referenced assets.')
        print(dict(Counter(Path(n).suffix for n in seen)))

def check_previous(previous, output):
    """Validate every existing entry, movement group and hit volume."""
    from audit import compatibility
    with ZipFile(previous) as a, ZipFile(output) as b:
        compatibility(a,b)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify only, without changing the ZIP.')
    parser.add_argument('--output', type=Path, default=OUTPUT, help='Target ZIP path')
    parser.add_argument('--previous', type=Path, help='Compare dimensions, IDs, doorways, running gear and track assets with v1.1.1.')
    args = parser.parse_args()
    output = args.output.resolve()
    if args.previous:
        check(output != args.previous.resolve(strict=True), 'The previous and new files must be distinct')
    with ExitStack() as stack:
        index, sources = collect(stack)
        scratch = Path(stack.enter_context(TemporaryDirectory(prefix="mtr-positions-")))
        plates,protected = overlays(index, lambda name: sources[name].read(name), scratch, CREDIT, REPO)
        check(plates and plates.keys() <= sources.keys() and
              all(n.endswith(('.obj','.png')) for n in plates), 'Unexpected cab overlay')
        print(f'Cab artwork applied to {len(plates)} model and texture files')
        instances.compact(index,sources,plates,protected,scratch,lambda name: read(name,sources,plates))
        headers = members(index)
        if args.check:
            verify(output, headers, sources, plates)
            if args.previous:
                check_previous(args.previous, output)
        else:
            check(output.suffix.lower()=='.zip' and all(Path(z.filename).resolve()!=output for z in set(sources.values())), 'Choose a separate ZIP path')
            with NamedTemporaryFile(dir=output.parent, prefix='.ChinaTrains-', suffix='.tmp', delete=False) as f:
                temp = Path(f.name)
            try:
                write(temp, headers, sources, plates)
                verify(temp, headers, sources, plates)
                if args.previous:
                    check_previous(args.previous, temp)
                temp.chmod(0o644)
                temp.replace(output)
            finally:
                temp.unlink(missing_ok=True)
    digest = sha256()
    with output.open('rb') as file:
        for chunk in iter(lambda: file.read(1048576), b''):
            digest.update(chunk)
    checksum = output.with_suffix('.zip.sha256')
    content = f'{digest.hexdigest()}  {output.name}\n'
    if args.check:
        if checksum.is_file():
            check(checksum.read_text(encoding='utf8') == content, 'ZIP checksum mismatch')
    else:
        checksum.write_text(content, encoding='utf8')
    print(f'{output.name}  {output.stat().st_size:,} bytes\nSHA-256  {digest.hexdigest()}')

if __name__ == '__main__':
    main()
