"""Translate MTR 4 light geometry to sided NTE signals and live DMI surfaces."""
# SPDX-License-Identifier: AGPL-3.0-only
import json
import struct
from math import hypot


def _records(raw, name):
    """OBJ exports use a compact v, vt, vn preamble, then indexed groups."""
    marker = b'\n' + name + b' '
    start = raw.find(marker)
    if start < 0:
        raise ValueError('missing OBJ section ' + name.decode())
    end = raw.find(b'\ng ', start)
    for token in (b'\nvt ', b'\nvn '):
        if token != marker:
            boundary = raw.find(token, start, end)
            if boundary > start:
                end = boundary
    # OBJ indices are one-based.
    return raw[start:end].split(marker)


def split_lamps(raw):
    """Split the warning lights, including interior step lights, by actual X.

    Positions stay in object space until lamps() accounts for reversed mounts.
    No vertex, texture coordinate or winding changes here.
    """
    marker = b'\ng entrylit\n'
    start = raw.find(marker)
    if start < 0:
        return raw
    end = raw.find(b'\ng ', start + len(marker))
    if end < 0:
        end = len(raw)
    points = _records(raw, b'v')
    left, right = [], []
    for line in raw[start + len(marker):end].splitlines():
        if line.startswith(b'f '):
            vertices = [int(i.split(b'/', 1)[0]) for i in line.split()[1:]]
            xs = [float(points[i].split()[0]) for i in vertices]
            if min(xs) > 0:
                left.append(line)
            elif max(xs) < 0:
                right.append(line)
            else:
                raise ValueError('entry lamp crosses vehicle centre')
        elif line:
            left.append(line)
            right.append(line)
    if not all(any(v.startswith(b'f ') for v in side) for side in (left, right)):
        raise ValueError('missing paired door lamps')
    return (raw[:start] + b'\ng entrylit_pos\n' + b'\n'.join(left) +
            b'\ng entrylit_neg\n' + b'\n'.join(right) + raw[end:])


def lamps(groups, condition, poses):
    if groups == ['entrylit']:
        if condition != 'DOORS_OPENED' or len(poses) != 1 or poses[0][1] != 0:
            raise ValueError('unexpected entrance lamp placement')
        # In train.js and NTE the positive side of the final mesh opens to
        # train.doorLeftOpen. A flipped tail swaps both door and lamp sides.
        for sign, tag in ((1, 'entrylit_pos'), (-1, 'entrylit_neg')):
            yield [tag], condition + ('_LEFT' if poses[0][0] == sign else '_RIGHT')
    elif groups in (['cabopen'], ['cabclosed']):
        yield groups, condition + '_ALL'
    else:
        yield groups, condition


def _screens(raw, w, h, poses):
    """Find only the sloped 288 x 186 digital dial, including mirrored cabs.

    The dial art has a one-pixel gutter. Recover its physical rectangle from
    the two UV-mapped triangles, avoiding a separate alignment table per stock.
    Analogue dials, door panels and ATC diagrams have other sizes.
    """
    points = _records(raw, b'v')
    uv = _records(raw, b'vt')
    coords = {}
    for group, mounts in poses.items():
        marker = b'\ng ' + group.encode() + b'\n'
        start = raw.find(marker)
        if start < 0:
            continue
        start += len(marker)
        end = raw.find(b'\ng ', start)
        corners = {}
        for line in raw[start:end if end >= 0 else len(raw)].splitlines():
            if not line.startswith(b'f '):
                continue
            indices = [(int(a), int(b)) for a, b, *_ in
                       (i.split(b'/') for i in line.split()[1:])]
            for _, b in indices:
                if b not in coords:
                    x, y = map(float, uv[b].split()[:2])
                    coords[b] = round(w*x), round(h*(1-y))
            xs, ys = zip(*(coords[b] for _, b in indices))
            if (max(xs)-min(xs), max(ys)-min(ys)) != (286, 184):
                continue
            for a, b in indices:
                x, y = coords[b]
                corners[(x == max(xs), y == max(ys))] = tuple(map(float, points[a].split()[:3]))
            if len(corners) != 4:
                continue
            for direction, ox, oy, oz in mounts:
                yield [(direction*x+ox, y+oy, direction*z+oz)
                       for x, y, z in (corners[i] for i in ((0, 0), (0, 1), (1, 1), (1, 0)))]
            corners.clear()


def speed_obj(car, read):
    """Fit a live readout inside the printed speed arc. Never cover the ticks."""
    model = next(m for m in car['models'] if m['modelResource'].endswith('.obj'))
    parts = json.loads(read(model['modelPropertiesResource']))['parts']
    if not any('cabopen' in p['names'] for p in parts):
        return None
    rows = json.loads(read(model['positionDefinitionsResource']))['positionDefinitions']
    positions = {r['name']: [(sign, sign*t.get('x', 0)/16, -t.get('y', 0)/16, -t.get('z', 0)/16)
                              for sign, side in ((1, 'positions'), (-1, 'positionsFlipped'))
                              for t in r.get(side, [])] for r in rows}
    poses = {g: [s for k in p['positionDefinitions'] for s in positions[k]]
             for p in parts for g in p['names'] if g == 'light' or g.startswith('repeat_light_')}
    w, h = struct.unpack('>II', read(model['textureResource'])[16:24])
    lines = ['# powered by xingzihai', 'g dmi', 'usemtl white.png']
    index = 1
    for tl, bl, br, tr in _screens(read(model['modelResource']), w, h, poses):
        dx = tr[0] - tl[0]
        dy = bl[1] - tl[1]
        dz = bl[2] - tl[2]
        height = hypot(dy, dz)
        if not (.12 <= abs(dx) <= .33 and .19 < height < .20 and dy < -.12 and abs(dz) > .08):
            raise ValueError('unexpected speed face on '+car['id'])
        ny, nz = abs(dz)/height, (1 if dz < 0 else -1)*dy/height
        for u, v in ((0, 0), (0, 1), (1, 1), (1, 0)):
            # Central 98 x 76 pixels. The offset above the sloped face avoids
            # z-fighting and keeps the original gauge and bezel untouched.
            a, b = (94+u*98)/286, (65+v*76)/184
            lines.append('v %.7f %.7f %.7f' %
                         (tl[0]+a*dx, tl[1]+b*dy+.0014*ny, tl[2]+b*dz+.0014*nz))
            lines.append('vn 0 %.7f %.7f' % (ny, nz))
            lines.append('vt %.4f %.4f' % (.005+u*.99, .005+v*.99))
        for tri in ((0, 1, 2), (0, 2, 3)):
            lines.append('f '+' '.join(f'{k}/{k}/{k}' for k in (index+j for j in tri)))
        index += 4
    if index == 1:
        return None
    return ('\n'.join(lines)+'\n').encode()
