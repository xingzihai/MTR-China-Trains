"""Retool the two Hong Kong double-deckers in the assembled MTR pack.

The published body envelope for both number 120 and number 128 is
8,890 x 1,981 x 4,877 mm.  The latter figure excludes the collector.
https://hkrail.net/hk/RollingStockTram/?pageid=2
https://hkrail.net/hk/RollingStockTram/TRAM_CLASSIC/
https://www.td.gov.hk/mini_site/atd/2025/tc/section5-12.html

MTR's two-block logical width, platform height, symmetric door operation and
street rails are retained. This is not a conversion of the track to 1,067 mm.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import json
import numpy as np
import instances

_LENGTH = 8.890
_HALF = 1.981 / 2
_TOP = .26428 + 4.877       # running surface of the pack's street rail
_MAIN = {'positionDefinitions': [{'name': 'main', 'positions': [{}]}]}

# Sample the middle of existing, opaque paint swatches. No new textures or
# resampling of the original Hong Kong Tramways lettering is needed.
_CHIPS = {
    'fleet1.png': (3040, [(770, 2405), (4087, 953), (3801, 1148), (1744, 1158), (2913, 2405)]),
    'fleet6.png': (3104, [(3109, 326), (871, 1083), (1668, 1164), (4005, 1176), (2053, 2417)]),
}


def _unpack(m, read):
    raw, props, poses = [read(instances.path(m[k])) for k in
                         ('modelResource', 'modelPropertiesResource', 'positionDefinitionsResource')]
    props, poses = json.loads(props), json.loads(poses)
    header, *groups = raw.split(b'\ng ')
    intro, data = header.split(b'\nv ', 1)
    points, data = data.split(b'\nvt ', 1)
    tex, normal = data.split(b'\nvn ', 1)

    def array(data, tag, cols):
        return np.fromstring(data.replace(tag, b' '), sep=' ').reshape(-1, cols)

    p, u, n = array(points, b'\nv ', 3), array(tex, b'\nvt ', 2), array(normal, b'\nvn ', 3)
    arrays, materials = {}, {}
    for record in groups:
        key, material, faces = record.split(b'\n', 2)
        k = key.decode('ascii')
        f = np.fromstring(faces[2:].replace(b'\nf ', b' ').replace(b'/', b' '),
                          dtype=np.int32, sep=' ').reshape(-1, 3, 3) - 1
        arrays[k] = np.concatenate((p[f[..., 0]], n[f[..., 2]], u[f[..., 1]]), axis=2)
        materials[k] = material
    # Resolve translations in the original coordinates. In particular, a
    # repeated seat and its attachment points can lie on opposite sides of
    # a change in section. Simply scaling the OBJ would detach these parts.
    arrays = instances.expanded(arrays, props, poses)
    props = instances.original_parts(props, poses)
    props['parts'] = [p for p in props['parts'] if not p['names'][0].startswith('repeat_')]
    if any(part['positionDefinitions'] != ['main'] for part in props['parts']):
        raise ValueError('Unexpected double-decker body placement')
    return intro, materials, props, arrays


def _pack(m, write, intro, materials, props, arrays):
    if set(arrays) != {g for p in props['parts'] for g in p['names']}:
        raise ValueError('Unassigned double-decker mesh')
    all_faces = np.concatenate(list(arrays.values()))
    xyz = all_faces[..., :3].round(8)
    # Recompute transformed face normals, retaining the input's smooth vertex
    # normals wherever the surface and the supplied normals already agree.
    normal = np.cross(xyz[:, 1]-xyz[:, 0], xyz[:, 2]-xyz[:, 0])
    area = np.linalg.norm(normal, axis=1)
    if np.min(area) < 1e-11:
        raise ValueError('Degenerate Hong Kong tram detail')
    normal /= area[:, None]
    n = all_faces[..., 3:6]
    fix = (normal[:, None] * n).sum(axis=2).min(axis=1) < .999
    n[fix] = normal[fix, None]
    out = [intro]
    def emit(a, fmt):
        a = a.reshape(-1, a.shape[-1])
        unique, ids = np.unique(a, axis=0, return_inverse=True)
        out.extend(fmt % row for row in map(tuple, unique.tolist()))
        return ids.reshape(-1) + 1
    v = emit(xyz, b'v %.8f %.8f %.8f')
    vt = emit(all_faces[..., 6:], b'vt %.10f %.10f')
    vn = emit(n.round(7), b'vn %.7f %.7f %.7f')
    indices = np.stack([v, vt, vn], axis=1).reshape(-1, 9)
    offset = 0
    for g, a in arrays.items():
        out.extend((b'g ' + g.encode('ascii'), materials[g]))
        f = indices[offset:offset + len(a)].tolist()
        out.extend(b'f %d/%d/%d %d/%d/%d %d/%d/%d' % row for row in map(tuple, f))
        offset += len(a)
    for key, content in (('modelResource', b'\n'.join(out) + b'\n'),
                         ('modelPropertiesResource', instances.as_bytes(props)),
                         ('positionDefinitionsResource', instances.as_bytes(_MAIN))):
        write(instances.path(m[key]), content)


def _boxer(m, parts):
    height, samples = _CHIPS[m['textureResource'].split('/')[-1]]
    unit = np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],
                     [0,0,1],[1,0,1],[1,1,1],[0,1,1]], dtype=float)
    indices = [[0,2,1],[0,3,2],[4,5,6],[4,6,7],[0,1,5],[0,5,4],
               [2,3,7],[2,7,6],[0,4,7],[0,7,3],[1,2,6],[1,6,5]]
    def box(x, y, z, X, Y, Z, colour):
        lo = np.minimum((x,y,z), (X,Y,Z))
        spans = np.abs(np.subtract((X,Y,Z), (x,y,z)))
        shape = np.zeros((12,3,8))
        shape[..., :3] = (lo + unit * spans)[indices]
        u, v = samples[colour]
        shape[..., 6:] = u / 4096, 1-v/height
        parts.append(shape)
    return box


def _equipment(m, body, postwar):
    pieces = [body]
    box = _boxer(m, pieces)
    # One continuous riveted side frame under the timber deck. The axleboxes
    # and wheels are separate so both native rail followers stay functional.
    for s in (-1,1):
        box(s*.858,.684,-1.808, s*.944,.786,1.808, 1)
        box(s*.944,.712,-1.796, s*.951,.747,1.796, 2)
        for end in (-1,1):
            q = 1.4*end
            for dz in (-.281,.281):
                z = q + dz
                box(s*.862,.644,z-.027, s*.947,.806,z+.027, 0)
                box(s*.949,.717,z-.015, s*.957,.743,z+.015, 3)
            for j in range(4):
                span = .249 - .03*j
                y = .665 - .023*j
                box(s*.902,y,q-span, s*.947,y+.017,q+span, 2 if j%2 else 1)
    if postwar:
        # The resistor cabinet on 120 was moved from the rear to the roof.
        # Louvres, supports and covers are an interpretation, not shop plans.
        for x in (-.37,.37):
            box(x-.038,_TOP-.081,1.22, x+.038,_TOP+.049,2.79, 1)
        box(-.534,_TOP+.033,1.152, .534,_TOP+.245,2.86, 0)
        box(-.551,_TOP+.245,1.13, .551,_TOP+.267,2.884, 2)
        for s in (-1,1):
            for i in range(6):
                y = _TOP+.054+i*.031
                box(.534*s,y,1.167, .551*s,y+.011,2.843, 2)
            for z in (1.153,1.715,2.278,2.846):
                box(.551*s,_TOP+.036,z-.017, .558*s,_TOP+.245,z+.017, 1)
            for j in range(15):
                z = 1.22 + .110*j
                box(s*.033,_TOP+.267,z, s*.483,_TOP+.274,z+.057, 1)
    return np.concatenate(pieces)


def _axles(car, read, write, postwar):
    source = car['bogie1Models'][0]
    intro, mats, props, shapes = _unpack(source, read)
    # Keep one complete wheelset from the heritage donor. Split by connected
    # geometry so an end face of a long spring cannot be left hanging in space.
    a = shapes['body']
    pts, idx = np.unique(a[..., :3].reshape(-1,3).round(7), axis=0, return_inverse=True)
    idx = idx.reshape(-1,3)
    parent = list(range(len(pts)))
    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i,j,k in idx.tolist():
        parent[root(j)] = parent[root(k)] = root(i)
    groups = np.array([root(i) for i in range(len(pts))])
    lo = np.full(len(pts), np.inf)
    np.minimum.at(lo, groups, pts[:,2])
    wheel = a[lo[groups[idx[:,0]]] > .38].copy()
    wheel[..., 2] -= .69
    # Do not narrow the tread or flange off the common rail. Tuck the oil
    # boxes, axle caps and outer brake links under the narrower skirt.
    x = wheel[...,0]
    x[:] = np.sign(x) * np.interp(abs(x), [0,.821,1.194], [0,.821,.977])
    if not (len(wheel)>1800 and abs(wheel[...,1].min()-.24028)<1e-6):
        raise ValueError('Lost Hong Kong wheel assembly')
    target = source.copy()
    # The party tram shares its previous geometry with a Changchun car.
    if not postwar:
        for k in ('modelResource','modelPropertiesResource','positionDefinitionsResource'):
            target[k] = target[k].replace('bogie_heritage_', 'bogie_hkt_')
    # The same asset can be used twice. Turn the second end about the centre
    # so both sets of brake shoes and their links face the outward direction.
    _pack(target, write, intro, mats, props, {'body': wheel})
    other = target.copy()
    loc = target['positionDefinitionsResource'].replace('_positions.json', '_reverse_positions.json')
    other['positionDefinitionsResource'] = loc
    write(instances.path(loc), instances.as_bytes(
        {'positionDefinitions': [{'name':'main','positionsFlipped':[{}]}]}))
    car['bogie1Models'] = [target]
    car['bogie2Models'] = [other]


def _saloon(key, a, zscale, postwar):
    x, y, z = (a[...,i] for i in range(3))
    z *= zscale
    if key.startswith('ref_'):
        # Match the exact inner edge of the corresponding DOORWAY.
        x[:] = np.sign(x)*(abs(x)-1.06+.778)
        return
    if key.startswith('hit_door_'):
        x[:] = np.sign(x)*np.where(abs(x)>1.3,1.526,.778)
        return
    if key.startswith('hit_'):
        x *= _HALF / 1.42
        return
    # Only the non-boardable upper deck is lowered. Retain the lower floor,
    # driver's eye line, walking clearance and precise LED mounting heights.
    old_x = x.copy()
    x *= _HALF / 1.42
    if key in ('body','glass','light','interior','headlight','taillight') or key.startswith('cab'):
        # Preserve circular lamps, the central driving desk and the printed
        # destination aperture. The two angled returns absorb the change.
        ends = (abs(z)>3.33) & (y<3.307)
        ax = abs(old_x)
        inner = np.minimum(ax,.575)
        front = np.sign(old_x)*(inner+(ax-inner)*(_HALF-.575)/(1.42-.575))
        x[ends] = front[ends]
        # The passengers' hanging display is already narrower than the aisle.
        led = ((abs(z)<.066) & (ax<.634) & (y>2.86) & (y<3.151)).all(1)
        x[led] = old_x[led]
        # The transverse bench on 120 retains two places on one side and
        # one on the other, narrowing the original oversize central passage.
        if postwar and key=='interior':
            seats = (y>3.226) & (y<4.17) & (abs(z)<3.29)
            scaled = np.sign(old_x)*np.interp(ax,[0,.268,.763,1.313,1.42],[0,.094,.474,.916,_HALF])
            x[seats] = scaled[seats]
    y[:] = np.interp(y, [0.,3.31,5.41,5.75,6.2,6.31],
                        [0.,3.31,_TOP,_TOP+.34,6.2,6.31])


def _displays(car, read, write, scale):
    for model in car['models'][1:]:
        name = model['modelResource']
        if name.endswith('/led.bbmodel'):
            continue
        front = '_front_' in name
        p = instances.path(model['positionDefinitionsResource'])
        table = json.loads(read(p))
        for row in table['positionDefinitions']:
            for field in ('positions','positionsFlipped'):
                for t in row.get(field,[]):
                    if 'z' in t:
                        t['z'] = round(t['z']*scale,7)
                    if front:
                        t['y'] = -3.10*16
        write(p, instances.as_bytes(table))
        if not front:
            continue
        # Replace the painted English destination and overlaid Chinese text
        # with one tall, fully route-driven face on each end of 120.
        path = instances.path(name)
        bb = json.loads(read(path))
        el, = bb['elements']
        el['from'][1] = -2
        el['to'][1] = 2
        for f in el['faces'].values():
            f['uv'][3] = 4
        write(path, instances.as_bytes(bb))
        path = instances.path(model['modelPropertiesResource'])
        props = json.loads(read(path))
        props['parts'][0]['displayMaxLineHeight'] = 3.6
        props['parts'][0]['displayDefaultText'] = '筲箕灣|Shau Kei Wan'
        write(path, instances.as_bytes(props))


def apply(vehicles, read, write):
    """Patch MTR 4 definitions before the MTR 3 builder consumes the same mesh."""
    for car in vehicles:
        if car['id'] not in ('curban_hkt_single','curban_hkt2_single'):
            continue
        postwar = car['id']=='curban_hkt_single'
        m = car['models'][0]
        intro, mats, props, arrays = _unpack(m, read)
        zscale = _LENGTH / np.ptp(arrays['body'][...,2])
        if postwar:
            light = arrays['light']
            board = ((abs(light[...,2])>4.339) & (light[...,1]>2.919) &
                     (light[...,1]<3.284)).all(1)
            if board.sum()!=8:
                raise ValueError('Unexpected painted destination on 120')
            arrays['light'] = light[~board]
        for key, a in arrays.items():
            _saloon(key, a, zscale, postwar)
        for p in props['parts']:
            if 'doorZMultiplier' in p:
                p['doorZMultiplier'] = round(p['doorZMultiplier']*zscale,7)
        arrays['body'] = _equipment(m, arrays['body'], postwar)
        # Narrow bodies leave a half-block gap at an MTR platform. A lit
        # threshold bridges this only while the entrance lamps are active.
        # NTE also splits the lamp group by side. Native MTR 4 uses the
        # vehicle-wide DOORS_OPENED condition on the two sides.
        steps = [arrays['entrylit']]
        box = _boxer(m, steps)
        for key, a in arrays.items():
            if not key.startswith('hit_door_'):
                continue
            s = np.sign(a[...,0].mean())
            lo, hi = a[...,2].min()+.007, a[...,2].max()-.007
            box(s*1.012,.958,lo,s*1.492,.987,hi,1)
            box(s*1.026,.987,lo,s*1.491,.990,hi,2)
            for i in range(6):
                x = 1.053 + .066*i
                box(s*x,.990,lo,s*(x+.009),.993,hi,1)
            box(s*1.455,.990,lo,s*1.489,.994,hi,4)
        arrays['entrylit'] = np.concatenate(steps)
        _pack(m, write, intro, mats, props, arrays)
        _axles(car, read, write, postwar)
        _displays(car, read, write, zscale)
        car['length'] = _LENGTH
