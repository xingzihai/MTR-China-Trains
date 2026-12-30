"""Re-fit the two conventional eight-car 400 km/h design families.

CR400AF-2007 and CR400BF-5001, production layout, not the high-density,
intercity or long formations. Reference seating totals and car allocation:
https://china-emu.cn/Trains/Model/CR400AF-1/
https://china-emu.cn/Trains/Model/CR400BF-1/
The new bulkheads and wheelchair bay are adaptations to the MTR shell.
Seat geometry is visual only and independent of the simulated passenger limit.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from copy import deepcopy
import json
import numpy as np
from instances import path, parse, expanded, mounts, as_bytes

LAYOUT = ('head', 'mid', 'panto', 'access', 'cafe', 'fold', 'mid', 'tail')
TARGET = (33, 90, 90, 75, 63, 90, 90, 45)


def _load(car, read):
    m = car['models'][0]
    if m['textureResource'] != 'mtr:cnrail/speed1.png':
        raise ValueError('Unexpected seat atlas')
    raw, props, table = (read(path(m[k])) for k in
                         ('modelResource', 'modelPropertiesResource', 'positionDefinitionsResource'))
    p, t = json.loads(props), json.loads(table)
    groups = {g: a.reshape(-1, 3, 8) for g, a in parse(raw)}
    return raw, p, t, groups, expanded(groups, p, t)


def _rows(a, reverse):
    # Paired 32 mm armrest posts give a stable pivot in every row.
    l = np.ptp(a[:, :, :3], axis=1)
    idx = ((abs(l[:, 0]-.032) < .0001) & (abs(l[:, 1]-.244) < .0001) &
           (l[:, 2] < .0001) & (abs(a[:, :, 1].min(1)-1.381) < .0001))
    z = np.sort(a[idx, 0, 2])
    return np.array([round(float(q.mean()) + (-.124 if reverse else .124), 5)
                     for q in np.split(z, np.where(np.diff(z) > .1)[0]+1)])


def _numbering(a):
    return ((abs(abs(a[:, :, 0])-.836) < .0001) & (abs(a[:, :, 1]-2.898) < .0321)).all(1)


def _seats(a, rows):
    # Include the controls, outlet, enclosure, convector and floor bolts.
    x, y, z = abs(a[:, :, 0]), a[:, :, 1], a[:, :, 2]
    mask = (((x >= .26) & (x < 1.309) & (y >= 1.0018) & (y <= 2.262)).all(1) |
            ((x >= 1.287) & (x <= 1.3375) & (y >= 1.024) & (y <= 1.205)).all(1))
    return mask & (np.ptp(z, 1) < .8) & (np.min(abs(z.mean(1)[:, None]-rows), 1) < .405)


def _suite(a):
    # Only the original BF has the donor pods. Their controls, lamp and
    # monitors are in a second, emissive, group and move with the seats.
    x, y, z = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    return ((x >= -1.21) & (x <= 1.10) & (y >= 1.011) & (y <= 2.315)
            & (z > -.246) & (z < 2.17)).all(1)


def _pod(data):
    out = {}
    for part, count in (('interior', 1373), ('light', 14)):
        a = data[part]
        q = a[_suite(a) & (a[:, :, 0].mean(1) > .3) & (a[:, :, 2].mean(1) < .95)].copy()
        if len(q) != count:
            raise ValueError('Unexpected business-class shell')
        q[:, :, 0] -= .824
        q[:, :, 2] -= .264
        out[part] = q
    return out


def _glyphs(a):
    # Extract both orientations of the existing rack labels. This preserves
    # the original digit and letter atlas, including the different colours.
    z = _rows(a, False)
    rack = a[_numbering(a)]
    out = {}
    for i, center in enumerate(z):
        for s, letters in [(-1, 'DF'), (1, 'ABC')]:
            text = f'{i+1:02d}' + letters
            for j, c in enumerate(text):
                dz = s * .045 * (j-(len(text)-1)*.5)
                q = rack[(rack[:, 0, 0]*s > 0) &
                         (abs(rack[:, :, 2].mean(1)-center-dz) < .012)].copy()
                if len(q) != 2:
                    raise ValueError('Missing rack glyph')
                q[:, :, 2] -= center + dz
                out[s, c] = q
    return out


def _number(parts, glyphs, z, row, left, right):
    for s, letters in [(-1, left), (1, right)]:
        if not letters:
            continue
        text = f'{row:02d}' + letters
        for i, c in enumerate(text):
            q = glyphs[s, c].copy()
            q[:, :, 2] += z + s * .045 * (i-(len(text)-1)*.5)
            parts.append(q)


# Opaque 16px swatches in speed1.png, reused for trim and fixtures only.
_PALETTE = dict(wood=(2024, 72), brass=(2040, 72), ivory=(1848, 72),
                dark=(2008, 72), steel=(2024, 8), slate=(1464, 40),
                blue=(712, 40), silver=(968, 8), red=(56, 8))


def _box(parts, x, y, z, X, Y, Z, finish):
    lo = np.minimum([x, y, z], [X, Y, Z])
    hi = np.maximum([x, y, z], [X, Y, Z])
    u, v = _PALETTE[finish]
    a = np.empty((12, 3, 8), np.float32)
    for i in range(3):
        for side in (0, 1):
            points = np.tile(lo, (4, 1))
            if side:
                points[:, i] = hi[i]
            for ax, idx in [((i+1) % 3, [1, 2]), ((i+2) % 3, [2, 3])]:
                points[idx, ax] = hi[ax]
            b = a[4*i+2*side:4*i+2*side+2]
            b[:, :, :3] = points[[[0, 1, 2], [0, 2, 3]]][:, ::1 if side else -1]
            b[:, :, 3:6] = 0
            b[:, :, 3+i] = 1 if side else -1
    a[:, :, 6:] = [u/4096., 1-v/3552.]
    parts.append(a)


def _divide(parts, z):
    # Open, walk-through partition. Stop short of the overhead rack and
    # retain a clear centre for the MTR passenger aisle.
    for s in (-1, 1):
        def panel(x, y, d, X, Y, D, mat):
            _box(parts, s*x, y, z+d, s*X, Y, z+D, mat)
        panel(.494, 1.005, -.034, 1.28, 2.788, .034, 'wood')
        panel(.474, 1.005, -.037, .497, 2.799, .037, 'brass')
        panel(.48, 2.785, -.037, 1.28, 2.807, .037, 'brass')
        for side in (-1, 1):
            panel(.53, 1.093, .035*side, 1.258, 2.738, .043*side, 'ivory')
            panel(.53, 1.874, .044*side, 1.258, 1.897, .049*side, 'brass')
            for h in (1.643, 2.124):
                panel(.59, h, .04*side, .618, h+.026, .106*side, 'steel')
            panel(.59, 1.65, .098*side, .618, 2.143, .122*side, 'brass')


def _luggage(parts, s, z, length):
    def rail(x, y, d, X, Y, D, mat):
        _box(parts, s*x, y, z+d, s*X, Y, z+D, mat)
    for x in (.486, 1.221):
        for end in (0, length-.036):
            rail(x, 1.005, end, x+.036, 2.075, end+.036, 'steel')
    for y in (1.043, 1.538, 2.033):
        rail(.522, y, .005, 1.221, y+.029, length-.005, 'blue')
        rail(.498, y+.028, .036, .523, y+.045, length-.036, 'silver')
    # Rounded bags are represented on the existing service cars. Keep
    # these open for passengers instead of cloning the same bags all over.
    for end in (0, length-.036):
        for y in (1.167, 1.661):
            rail(.52, y, end+.004, 1.224, y+.022, end+.031, 'steel')


def _access(parts):
    # Service end of 04: closed toilet module with a recessed, sliding door
    # and a largely open opposite wall. Keep 1.29 m of clear wheelchair bay.
    def b(*args):
        _box(parts, *args)
    b(.424, 1.005, -10.151, 1.284, 2.815, -8.006, 'ivory')
    b(.417, 1.05, -10.05, .426, 2.746, -8.951, 'blue')
    b(.406, 1.068, -10.027, .418, 2.725, -8.975, 'silver')
    b(.397, 1.075, -10.019, .408, 2.714, -9.0, 'ivory')
    b(.393, 1.891, -10.019, .397, 1.92, -9.0, 'blue')
    b(.392, 1.702, -9.158, .397, 1.822, -9.067, 'dark')
    b(.389, 1.746, -9.148, .392, 1.774, -9.082, 'brass')
    for h in (1.554, 1.849):
        b(.35, h, -9.932, .397, h+.026, -9.909, 'steel')
    b(.34, 1.55, -9.934, .355, 1.88, -9.906, 'silver')
    _luggage(parts, 1, -7.94, 1.232)
    _luggage(parts, -1, -10.12, 1.227)
    b(-1.285, 1.011, -8.81, -1.229, 2.062, -6.753, 'blue')
    b(-1.229, 1.077, -8.77, -1.217, 1.82, -6.8, 'silver')
    for d in (-8.65, -6.91):
        b(-1.216, 1.42, d, -1.149, 1.712, d+.062, 'dark')
        b(-1.149, 1.447, d+.005, -1.14, 1.562, d+.057, 'red')
    for d in (-8.531, -7.131):
        b(-1.23, 1.853, d, -1.123, 1.885, d+.036, 'steel')
    b(-1.143, 1.856, -8.526, -1.116, 1.885, -7.096, 'silver')
    for d in (-8.718, -6.884):
        b(-1.214, 1.005, d, -.434, 1.007, d+.032, 'blue')
    b(-.463, 1.005, -8.686, -.434, 1.007, -6.884, 'blue')


def _instance(props, table, additions, parent, tag, shape, offsets):
    # The local OBJ frame always faces +Z. Tail cars reverse the complete
    # placement after these local translations (including the lamp stage).
    group = 'repeat_'+parent+'_'+tag
    tag = 'fit_'+parent+'_'+tag
    base, = [p for p in props['parts'] if p['names'] == [parent]]
    flip = base['positionDefinitions'] == ['back']
    pos = [{'x': round(x*16, 6), 'z': round((16 if flip else -16)*z, 6)}
           for x, z in offsets]
    table['positionDefinitions'].append(
        {'name': tag, 'positionsFlipped' if flip else 'positions': pos})
    props['parts'].append(dict(base, names=[group], positionDefinitions=[tag]))
    additions[group] = shape


def _carpet(a, rows, role, key):
    # Reproject side floor strips into a clean strip of the same floor tile
    # where the old baked feet would otherwise appear in newly exposed areas.
    # The centre runner, door threshold and separately modelled cab stay put.
    x, y, z = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    select = ((abs(y-1.001) < .0001).all(1) & (abs(np.ptp(x, 1)-.97) < .0001))
    tile = a[select]
    if not len(tile):
        raise ValueError('Missing passenger floor')
    j = tile[:, :, 2].mean(1).argmin()
    vz = tile[j, :, 2]
    tex = tile[j, :, 7]
    rate = (tex.min()-tex.max())/np.ptp(vz)
    # The first floor section lies in the unobstructed rear vestibule.
    z0 = tile[:, :, 2].mean(1)
    if role in ('head','tail'):
        start = (.304 if key == 'cr400af' else -.882)-1.030
        end = start - (6*1.205 if role == 'head' else 7*1.032)
        shift = rows[0]-end
        bank = (z0 > end-.5) & (z0 < start+.45)
        select[select] = z0 < (5.42 if key == 'cr400af' else 4.04)
    else:
        shift = rows[4] + 5.82
        bank = (z0 > -6.18) & (z0 < 9.25)
    tile[bank, :, 7] += rate*shift
    plain = ~bank
    tile[plain, :, 7] = tex.max()+rate*(.426+tile[plain, :, 2]-z0[plain, None])*.30+rate*.52
    if role in ('head','tail'):
        tile = tile[z0 < (5.42 if key == 'cr400af' else 4.04)]
    return select, tile


def _serialize(raw, keep, additions):
    """Keep all original geometry outside the edited groups byte-identical."""
    header, *groups = raw.rstrip().split(b'\ng ')
    pos, rest = header.split(b'\nvt ', 1)
    uv, normals = rest.split(b'\nvn ', 1)
    out = [block for block in groups if block.split(b'\n', 1)[0].decode() in keep]
    verts = np.concatenate(list(additions.values())).reshape(-1, 8).astype('f8')
    indices = np.empty((len(verts), 3), np.int32)
    for i, (start, end, name) in enumerate([(0, 3, b'v'), (6, 8, b'vt'), (3, 6, b'vn')]):
        values, idx = np.unique(verts[:, start:end], axis=0, return_inverse=True)
        indices[:, i] = idx.ravel() + header.count(b'\n'+name+b' ') + 1
        fmt = b'\n'+name + b' %.7f' * (end-start)
        block = b''.join(fmt % tuple(row) for row in values.tolist())
        if i == 0:
            pos += block
        elif i == 1:
            uv += block
        else:
            normals += block
    f = indices.reshape(-1, 9).tolist()
    start = 0
    for tag, a in additions.items():
        end = start + len(a)
        chunk = b''.join(b'\nf %d/%d/%d %d/%d/%d %d/%d/%d' % tuple(row)
                         for row in f[start:end])
        if tag == 'interior':
            i, = [i for i, block in enumerate(out) if block.startswith(b'interior\n')]
            out[i] += chunk
        else:
            out.append(tag.encode()+b'\nusemtl default.png'+chunk)
        start = end
    return b'\ng '.join([pos + b'\nvt ' + uv + b'\nvn ' + normals, *out]) + b'\n'


def _fit(car, key, role, pods, glyphs, read, write):
    raw, p, t, g, data = _load(car, read)
    first = role == 'head'
    cab = role in ('head', 'tail')
    lounge = cab and key == 'cr400bf'
    a = data['interior']
    rows = _rows(a, key == 'cr400bf' and role == 'tail')
    standard = _seats(a, rows)
    per_row = 3840 if first else 4504 if key == 'cr400bf' and role == 'tail' else 4496
    if standard.sum() != len(rows)*per_row:
        raise ValueError('Seat bay includes fixtures or is incomplete: '+car['id'])
    donor = a[standard & (abs(a[:, :, 2].mean(1) - rows[0]) < .405)].copy()
    donor[:, :, 2] -= rows[0]
    if len(donor) != per_row:
        raise ValueError('Missing seat bank')
    remove = _numbering(a) | standard
    if lounge:
        remove |= _suite(a)
    # Repeat templates can include seat labels in addition to a seat.
    # Their identity pose is always present. Check the classification on
    # the fully expanded result before discarding any placement set.
    def cut(group, parent):
        a = g[group]
        mask = (_seats(a, rows) | _numbering(a)) if parent == 'interior' else np.zeros(len(a), bool)
        if lounge:
            mask |= _suite(a)
        return mask
    drop = set()
    static = {}
    for base in ['interior', 'light'] if lounge else ['interior']:
        static[base] = cut(base, base)
    totals = {base: mask.sum() for base, mask in static.items()}
    for tag, (parent, offsets) in mounts(p, t):
        if parent not in static:
            continue
        remove_here = cut(tag, parent)
        if remove_here.any():
            if not remove_here.all():
                raise ValueError('Interior template also includes other fixtures: '+tag)
            drop.add(tag)
            totals[parent] += len(offsets)*len(g[tag])
    if totals['interior'] != remove.sum() or (lounge and totals['light'] != 84):
        raise ValueError('Unexpected repeated interior fixture')
    furniture = []
    if cab or role == 'access':
        floor, carpet = _carpet(g['interior'], rows, role, key)
        static['interior'] |= floor
        furniture.append(carpet)
    oldsets = {name for part in p['parts'] if part['names'][0] in drop for name in part['positionDefinitions']}
    p['parts'] = [part for part in p['parts'] if part['names'][0] not in drop]
    used = {name for part in p['parts'] for name in part['positionDefinitions']}
    t['positionDefinitions'] = [entry for entry in t['positionDefinitions']
                                if entry['name'] not in (oldsets-used)]
    keep = {block.split(b'\n', 1)[0].decode() for block in raw.split(b'\ng ')[1:]}-drop
    # Preserve the old parent faces in the OBJ rather than re-quantising
    # the cab, signage and interior. New non-repeated details are appended.
    for tag, mask in static.items():
        prefix, part = raw.split(b'\ng '+tag.encode()+b'\n', 1)
        lines, sep, tail = part.partition(b'\ng ')
        material, *faces = lines.rstrip().split(b'\nf ')
        if len(faces) != len(mask):
            raise ValueError('Interior group length mismatch')
        raw = prefix+b'\ng '+tag.encode()+b'\n'+material+b''.join(
            b'\nf '+f for f, flag in zip(faces, mask) if not flag)+sep+tail

    new = {}
    if cab:
        # The BF saloon ends 1.576 m before the cab root (second doorway).
        # Keep the two suites away from both the leaf and the cab partition.
        wall = -.882 if key == 'cr400bf' else .304
        business = [wall+3.185, wall+1.035]
        row_z = [wall-1.030-i*(1.205 if first else 1.032) for i in range(7 if first else 8)]
        _divide(furniture, wall)
        slots = [(-.87, business[0]), (.97, business[0]),
                 (-.87, business[1]), (.97, business[1]), (.416, business[1])]
        for x, z in slots:
            _box(furniture, x-.197, 1.0005, z-.36, x+.197, 1.024, z+.366, 'slate')
        for part, shape in pods.items():
            q = shape.copy()
            if key == 'cr400af' and part == 'light':
                # The shared atlas says CR400BF above the bilingual welcome.
                # Select only the neutral welcome on AF and avoid stretching it.
                screen = (abs(q[:, :, 2]+.49) < .0001).all(1)
                if screen.sum() != 2:
                    raise ValueError('Unexpected pod monitor')
                v = q[screen, :, 7]
                q[screen, :, 7] = v.min() + (v-v.min()) * .53
                q[screen, :, 1] = 1.917 + (q[screen, :, 1]-1.917)*.53
            x, z = slots[0]
            q[:, :, 0] += x
            q[:, :, 2] += z
            _instance(p, t, new, part, 'pod', q, [(X-x, Z-z) for X, Z in slots])
        _number(furniture, glyphs, business[0], 1, 'F', 'A')
        _number(furniture, glyphs, business[1], 2, 'F', 'AC')
    elif role == 'access':
        row_z = [-5.82+i*1.032 for i in range(15)]
        _access(furniture)
    elif role == 'cafe':
        row_z = [-9.668+i*1.032 for i in range(6)] + [3.806+i*1.015 for i in range(6)]
        half = donor[donor[:, :, 0].mean(1) > 0].copy()
        half[:, :, 2] += 9.896
        furniture.append(half)
        _number(furniture, glyphs, 9.896, 13, '', 'ABC')
    else:
        row_z = [-8.6175+i*1.015 for i in range(18)]
        _luggage(furniture, -1, -10.034, .894)
        _luggage(furniture, 1, 9.116, .898)
    for i, z in enumerate(row_z):
        _number(furniture, glyphs, z, i+(3 if cab else 1), 'DF', 'AC' if first else 'ABC')
    donor[:, :, 2] += row_z[0]
    _instance(p, t, new, 'interior', 'bank', donor, [(0., z-row_z[0]) for z in row_z])
    new['interior'] = np.concatenate(furniture)
    if role == 'access':
        m = car['models'][0]
        for field in ('modelResource', 'modelPropertiesResource', 'positionDefinitionsResource'):
            m[field] = m[field].replace(key+'_mid', key+'_access')
    m = car['models'][0]
    obj = _serialize(raw, keep, new)
    for key, value in (('modelResource', obj), ('modelPropertiesResource', as_bytes(p)),
                       ('positionDefinitionsResource', as_bytes(t))):
        write(path(m[key]), value)


def apply(vehicles, read, write):
    cars = {v['id']: v for v in vehicles}
    pods = _pod(_load(cars['cn_cr400bf_head'], read)[-1])
    glyphs = _glyphs(_load(cars['cn_cr400af_mid'], read)[-1]['interior'])
    for key in ('cr400af', 'cr400bf'):
        base = 'cn_'+key+'_'
        if base+'access' in cars:
            raise ValueError('Seating conversion was already applied')
        car4 = deepcopy(cars[base+'mid'])
        car4['id'] = base+'access'
        car4['name'] = key.upper()+' 04 · 二等座 · 无障碍区'
        car4['description'] = car4['description'].replace('02 / 04 / 07 车，二等座', '04 车，二等座 75 席，轮椅区')
        vehicles.append(car4)
        cars[car4['id']] = car4
        # 03 already has its full 90 seats and the original sanitary module.
        # Process 04 before editing the shared 02/07 source files.
        for role in ('access', 'head', 'tail', 'mid', 'fold', 'cafe', 'panto'):
            car = cars[base+role]
            if role != 'panto':
                _fit(car, key, role, pods, glyphs, read, write)
            if role == 'mid':
                car['name'] = car['name'].replace('02/04/07', '02/07')
                car['description'] = car['description'].replace('02 / 04 / 07', '02 / 07')
            if role != 'access':
                tip = {'head':'一等座 28 席、商务座 5 席，驾驶室向前',
                       'tail':'二等座 40 席、商务座 5 席，驾驶室向后',
                       'cafe':'餐吧、二等座 63 席'}.get(role)
                first, credits = car['description'].split('\n', 1)
                if tip:
                    first = first.split('，', 1)[0]+'，'+tip
                else:
                    first = first.replace('二等座', '二等座 90 席')
                car['description'] = first+'\n'+credits
