# SPDX-License-Identifier: AGPL-3.0-only
"""Front identity details for six trams. See assets/SOURCES.md for references.

The existing head mesh is reused at both ends. The new UVs live only in the
unused first strip of the relevant page. Old faces are checked against the
published reference mesh before modification.
"""
import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from PIL import Image

ASSETS = Path(__file__).resolve().parent / 'assets'
PREFIX = 'assets/mtr/cnurban/'
PLAN = json.loads((ASSETS / 'calibration.json').read_text())


def _trim(key, ordinal, corners, rgb):
    """Only repaint complete windscreen or fairing rows. Keeping each
    original pair of triangles together avoids sawteeth at the boundaries.
    """
    lo = min(c[1] for c in corners)
    hi = max(c[1] for c in corners)
    z = sum(c[2] for c in corners)/len(corners)
    r, g, b = rgb
    if key == 'dl202' and z > 4.12 and .81999 < lo and hi < 1.44:
        if g > r + 50 and b > r + 50:
            return '#dce2e3'
    if key == 'gzhp' and ordinal < 9750 and z > 1.63 and lo > .74999:
        if r > g + 75 and r > b + 65:
            return '#dfe4e5' if lo > .90999 else '#cfd6d9'
    if key == 'teda':
        if 9730 < ordinal < 10947 and z > 3.78 and lo > .927 and hi <= 1.31301:
            return '#cbb176'
        if ordinal < 9750 and z > 1.55 and g > b + 31 and r > b + 21 and g > 120:
            return '#cbb176' if lo > .75001 else '#c7aa6a'
    if key == 'ws' and (11170 <= ordinal < 11214 or 11822 <= ordinal < 11866):
        return '#1b2228'


def _mesh(key, obj, page):
    lines = obj.splitlines()
    prefix = (b'v ', b'vt ', b'vn ')
    coords = [[None] + [tuple(map(float, row.split()[1:])) for row in lines
                        if row.startswith(label)] for label in prefix]
    old_count = [len(c) for c in coords]
    xyz, uv, norms = coords
    indices = []
    body = set()
    group = None
    for line_no, row in enumerate(lines):
        if row.startswith(b'g '):
            group = row.split()[1]
        if row.startswith(b'f '):
            if group == b'body':
                body.add(line_no)
            indices.append(line_no)
    anchor = indices[PLAN['cuts'][key][0][0]]
    for first, stop, digest in PLAN['cuts'][key]:
        chosen = indices[first:stop]
        if not body.issuperset(chosen) or sha256(b'\n'.join(lines[i] for i in chosen)).hexdigest() != digest:
            raise ValueError(f'{key} head no longer matches the reviewed faces {first}:{stop}')
        for i in chosen:
            lines[i] = b''
    W, H = page.size
    def point(mark, u, v):
        x, y, w, h = PLAN['marks'][mark]
        return (x + .5 + (w - 1)*u) / W, 1 - (y + .5 + (h - 1)*v) / H
    if key in ('dl202', 'teda', 'gzhp', 'ws'):
        paints = {}
        for ordinal, i in enumerate(indices):
            if i not in body or not lines[i]:
                continue
            face = [list(map(int, v.split(b'/'))) for v in lines[i].split()[1:]]
            p = [xyz[j[0]] for j in face]
            if max(a[2] for a in p) < 1.4:
                continue
            t = [uv[j[1]] for j in face]
            if any(max(a)-min(a) > .055 for a in zip(*t)):
                continue
            a, b = (sum(c)/len(t) for c in zip(*t))
            rgb = page.getpixel((round(W*a),round(H*(1-b))))[:3]
            paint = _trim(key, ordinal, p, rgb)
            if not paint:
                continue
            if paint not in paints:
                paints[paint] = len(uv)
                uv.append(point(paint, .5, .5))
            lines[i] = b'f ' + b' '.join(b'%d/%d/%d' % (q, paints[paint], r)
                                          for q, _, r in face)
    added = []
    def patch(name, width, height, cy, surface, columns=8, rows=3, side=0, band=False):
        n = len(norms)
        norms.append((side, 0, 0 if side else 1))
        start = len(xyz)
        tex = len(uv)
        for j in range(rows+1):
            for i in range(columns+1):
                u, v = i/columns, j/rows
                x, y = (u-.5)*width, cy+(.5-v)*height
                xyz.append(surface(x, y))
                uv.append(point(name, .012 if band else u, v))
        for j in range(rows):
            for i in range(columns):
                a = j*(columns+1)+i
                b = a + columns + 1
                for corners in [(a, b, b+1), (a, b+1, a+1)]:
                    added.append(b'f '+b' '.join(b'%d/%d/%d'%(start+c,tex+c,n) for c in corners))
    if key == 'jx':
        patch('jx', .256, .253, 1.367,
              lambda x,y:(x,y,4.052-.28*(y-1.367)-.40*(y-1.367)**2-.06*x*x))
        patch('jx_no', .786, .139, 1.071,
              lambda x,y:(x,y,4.067-.106*(y-1.07)-.056*x*x), band=True)
        patch('jx_no', .3, .135, 1.071,
              lambda x,y:(x,y,4.07-.106*(y-1.07)-.056*x*x))
    elif key == 'dl202':
        patch('dl', .280, .193, 1.296,
              lambda x,y:(x,y,5.17-.076*(y-1.296)-.043*x*x))
        patch('dl_no', .526, .112, 1.023,
              lambda x,y:(x,y,5.154-.025*(y-1.023)-.043*x*x))
    elif key == 'ts':
        patch('ts_no', .296, .130, 1.116,
              lambda x,y:(x,y,3.624+.135*(y-1.116)-.11*x*x))
        patch('ts_name', .681, .158, 3.355,
              lambda x,y:(x,y,3.029-.881*(y-3.355)-1.18*(y-3.355)**2-.125*x*x),12,5)
        for s in (-1,1):
            patch('ts_crsc', .484, .135, 1.671,
                  lambda x,y:(s*1.443,y,1.764-s*x),1,1,s)
    elif key == 'gzhp':
        patch('hp', .265, .256, 1.095,
              lambda x,y:(x,y,5.019+.116*(y-1.095)-.441*(y-1.095)**2-.10*x*x))
    elif key == 'teda':
        patch('teda_no', .237, .096, 1.24,
              lambda x,y:(x,y,4.163-.3*(y-1.295)-.085*abs(x)-.146*x*x))
        patch('bmt', .851, .161, 1.083,
              lambda x,y:(x,y,4.222-.305*(y-1.101)-.079*abs(x)-.242*x*x),16,4)
    if added:
        lines[anchor] = b'\n'.join(added)
    for tag, group, count in zip(prefix, coords, old_count):
        pos = next(i for i in reversed(range(len(lines))) if lines[i].startswith(tag)) + 1
        lines[pos:pos] = [tag + b' '.join(b'%.8f' % value for value in v) for v in group[count:]]
    return b'\n'.join(line for line in lines if line)+b'\n'


def apply(vs, read, write):
    vehicles = {v['id']:v['models'][0] for v in vs}
    result = {}
    for atlas, height, keys in (('fleet3',2432,['jx']), ('fleet4',2368,['dl202','ts','gzhp','teda','ws'])):
        path = PREFIX + atlas + '.png'
        page = Image.open(BytesIO(read(path))).convert('RGBA')
        if page.size != (4096,height):
            raise ValueError((path, page.size))
        with Image.open(ASSETS/(atlas+'.png')) as strip:
            page.alpha_composite(strip,(1454 if atlas=="fleet3" else 516,100))
        for k in keys:
            model = vehicles['curban_'+k+'_head']
            if model['textureResource'] != 'mtr:cnurban/'+atlas+'.png' or model['modelResource'] != 'mtr:cnurban/'+k+'_head.obj':
                raise ValueError(k)
            objpath = PREFIX + k + '_head.obj'
            obj = read(objpath)
            modified = _mesh(k, obj, page)
            write(objpath, modified)
            result[k] = (obj.count(b'\nf '), modified.count(b'\nf '))
        out = BytesIO()
        page.save(out,format='PNG',compress_level=4)
        write(path, out.getvalue())
    return result
