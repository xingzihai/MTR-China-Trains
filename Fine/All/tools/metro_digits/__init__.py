# SPDX-License-Identifier: AGPL-3.0-only
"""Static cab-number transfers, compiled from individual vehicle outlines.

All number islands were inspected on the Emblems OBJ. Do not use these
coordinates on other releases. The source checksums also prevent overwriting a
different livery on a shared atlas. No operating display or font is replaced.
"""
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json

from PIL import Image

ROOT = Path(__file__).resolve().parent


def apply(vs, read, write):
    cars = {v['id']: v for v in vs}
    pages = defaultdict(list)
    data = json.loads((ROOT/'numbers.json').read_text(encoding='utf8'))
    for rec in data:
        car = cars['cmetro_' + rec['key'] + '_head']
        tex = 'assets/' + car['models'][0]['textureResource'].replace(':', '/', 1)
        if tex != rec['atlas']:
            raise ValueError('Wrong metro number page for '+rec['key'])
        pages[tex].append(rec)
    for path, rows in sorted(pages.items()):
        with Image.open(BytesIO(read(path))) as im:
            page = im.convert('RGBA')
        for rec in rows:
            box = tuple(rec['box'])
            existing = page.crop(box)
            if sha256(existing.tobytes()).hexdigest() != rec['src']:
                raise ValueError('Cab number has already been modified: '+rec['key'])
            with Image.open(ROOT/(rec['art']+'.png')) as im:
                tile = im.convert('RGBA')
            if tile.size != existing.size or sha256(tile.tobytes()).hexdigest()!=rec['dst']:
                raise ValueError('Unexpected cab lettering: '+rec['key'])
            page.paste(tile, box)
        out = BytesIO()
        page.save(out, 'PNG', compress_level=3)
        write(path, out.getvalue())
    return dict(cabs=len({rec['key'] for rec in data}), transfers=len(data), pages=len(pages))
