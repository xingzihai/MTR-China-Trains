"""Recess the pocket-door stock and fit parallel runners to suspended doors.

Coordinates are in the authored +Z car frame, including when the car is a
flipped tail. Keep native doorway triggers, references and signed multipliers.
MTR's STANDARD curve ignores lateral travel. The sign is still needed by NTE.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import json
from collections import Counter
import numpy as np
import instances
from instances import as_bytes, path


# Fleet design, not a claim that animation durations were measured on site.
# https://www.sohu.com/a/259961728_391252  Guangzhou A1
# https://zh.wikipedia.org/wiki/北京地铁SFM04型电动车组
# https://zh.wikipedia.org/wiki/北京地铁DKZ16型电动车组
# https://zh.wikipedia.org/wiki/北京地铁DKZ53_/_SFM18型电动车组
# https://www.chinametro.net/index.php?aid=37986&id=539&m=newscon  AC01
# https://www.elione.com.cn/?p=23693  11A01
# https://www.elione.com.cn/?p=24010  14A01
# https://edl.csrzic.com/en/article/doi/10.13890/j.issn.1000-128x.2020.02.014/
# https://zh.wikipedia.org/wiki/和谐号CRH2型电力动车组
POCKET = frozenset('bj1 bj2 bj14 gz1 sh1 sh11 sh14 crh2a crh2e crh380a'.split())
# https://www.legco.gov.hk/yr2022/chinese/counmtg/floor/cm20221130-confirm-ec.pdf#page=20
# https://www.hkitalk.net/HKiTalk2/thread-2135321-6-1.html
HANGING = frozenset(('hkm', 'hkq'))
# https://www.fx361.com/page/2021/1206/9393475.shtml
# https://www.fx361.com/page/2022/0727/14612064.shtml
# https://china-emu.cn/Trains/Model/CR200J/
# Includes the plug-door CRH2G and new CRH2E. Do not apply the early CRH2
# pocket layout to either, even though they share body dimensions.
SEALED = frozenset(('cr200j', 'crh380b', 'crh2g', 'crh2eng', 'cr300af', 'cr300bf'))


def _guides(groups, props, table, width, rail):
    """Find the actual pocket travel in the expanded car, not the template.

    The original plug-door windows can start as little as 240 mm past the
    jamb. In a pocket conversion the leaf would show through those panes.
    Retain the same window count and mullions, extending the solid sidewall
    right up to the end of the pocket. Use the same map on both layers.
    """
    expanded = instances.expanded(groups, props, table)
    glass = expanded['glass']
    mask = (abs(glass[:, :, 0]).min(1) > width - .042)
    mask &= (glass[:, :, 1].max(1) > 2.3) & (glass[:, :, 1].min(1) < 2.67)
    z = glass[mask, :, 2].reshape(-1)
    pockets = []
    doors = [p for p in props['parts'] if p.get('doorAnimationType') and p['doorXMultiplier'] > 0]
    for p in doors:
        leaf = expanded[next(n for n in p['names'] if n.startswith('door_'))]
        travel = -p['doorZMultiplier'] / 16
        direction = np.sign(travel)
        jamb = (direction * leaf[:, :, 2]).max()
        distance = direction * z - jamb
        edge = distance[(distance > .115) & (distance < abs(travel) + .099)]
        if not edge.size:
            continue
        first = edge.min() - .044
        end = abs(travel) + .042
        if first <= .07 or first >= end:
            continue
        limit = 1.76 if rail else 1.205
        pockets.append((direction, jamb, first, end, limit, not rail and p is doors[-1]))
    return pockets


def _sidewalls(v, guides, width, rail):
    """Apply a monotone longitudinal map only to the glazed side strip."""
    a = v.copy()
    x, y, z = v.T
    q = (abs(x) > width * .923) & (abs(x) < width + .006)
    q &= (y >= (1.90199 if rail else 1.87999)) & (y <= (2.77301 if rail else 2.79001))
    # The stainless sill has a separate lower return just below the opening.
    if not rail:
        q |= (abs(x) > width * .914) & (np.abs(y - 1.855) < 1.e-6)
    flank = (abs(x) > width * .89) & (y > 1.26) & (y < 3.08)
    for sign, jamb, first, end, limit, cab in guides:
        t = sign * z - jamb
        sel = (flank if cab else q) & (t > .067) & (t < limit)
        if np.any(sel):
            mapped = np.interp(t[sel], [.067, first, limit], [.067, end, limit])
            a[sel, 2] = sign * (jamb + mapped)
    return a


def _convert(raw, props, table, key):
    from audit import decode
    points, tex, normals, groups = decode(raw)
    rail = key.startswith('crh')
    hanging = key in HANGING
    width = 1.42 if rail else 1.397 if key in ('bj1', 'bj2') else 1.464
    scale = width / 1.42
    templates = dict(instances.mounts(props, table))
    guides = [] if hanging else _guides(
        {name: points[f[:, :, 0]] for name, f in groups.items()}, props, table, width, rail)
    head, *blocks = raw.split(b'\ng ')
    pos_lines, rest = head.split(b'\nvt ', 1)
    added_v, added_n, removed = [], [], set()
    vcount, ncount = len(points), len(normals)
    changed = {}
    extra = {}
    def edit(f, v, flip=False):
        """Append local overrides so points shared with triggers stay intact."""
        nonlocal vcount, ncount
        f = f.copy()
        before = points[f[:, :, 0]]
        here = (np.abs(before - v).max(axis=2) > 5e-8)
        if here.any():
            unique, inv = np.unique(v[here].round(7), axis=0, return_inverse=True)
            added_v.append(unique)
            f[:, :, 0][here] = vcount + inv.ravel()
            vcount += len(unique)
        if flip:
            unique, inv = np.unique(f[:, :, 2], return_inverse=True)
            added_n.append(normals[unique] * [-1, 1, -1])
            f[:, :, 2] = ncount + inv.reshape(-1, 3)
            ncount += len(unique)
        return f
    for name, f in groups.items():
        if name.startswith(('door_', 'pane_', 'seal_')):
            v = points[f[:, :, 0]]
            x = abs(v[:, :, 0]) / scale
            # Keep each complete assembly in a single runner. Nominal inside
            # and outside skins on the stock drawing are 1.326 and 1.420 m.
            if hanging:
                target = 1.475 + (x - 1.345) * .68
            elif rail:
                target = 1.341 + (x - 1.314) * .44
            else:
                target = 1.341 + (x - 1.345) * .64
            v[:, :, 0] = np.copysign(target * scale, v[:, :, 0])
            changed[name] = edit(f, v)
            continue
        base, poses = templates.get(name, (name, [(1, (0, 0, 0))]))
        if not guides or base not in ('body', 'glass', 'interior'):
            continue
        v = points[f[:, :, 0].ravel()]
        if np.max(abs(v[:, 0])) < width*.905 and len(poses) == 1:
            continue
        # Keep instancing when all copies can still share their local mesh.
        # This is especially common across equal door pitches on metros.
        orientation = np.array([(s, 1, s) for s, _ in poses])[:, None, :]
        origin = np.array([t for _, t in poses])[:, None, :]
        placed = v * orientation + origin
        moved = _sidewalls(placed.reshape(-1, 3), guides, width, rail).reshape(placed.shape)
        local = (moved - origin) * orientation
        if np.max(abs(local - v)) < 5e-8:
            continue
        if np.max(abs(local - local[0])) < 1e-6:
            changed[name] = edit(f, local[0].reshape(-1, 3, 3))
        else:
            removed.add(name)
            for (sign, _), copy in zip(poses, moved):
                extra.setdefault(base, []).append(edit(f, copy.reshape(-1, 3, 3), sign < 0))
    def emit(rows, mark):
        return b''.join((mark + b'%.7f %.7f %.7f\n') % tuple(row)
                        for array in rows for row in array)
    data = bytearray(pos_lines + b'\n')
    data += emit(added_v, b'v ')
    data += b'vt ' + rest
    if added_n:
        data += b'\n' + emit(added_n, b'vn ').rstrip()
    for block in blocks:
        name = block.split(b'\n', 1)[0].decode()
        if name in removed:
            continue
        data += b'\ng '
        if name not in changed and name not in extra:
            data += block
            continue
        data += block.split(b'\nf ', 1)[0]
        for faces in [changed.get(name, groups[name])] + extra.get(name, []):
            data += b''.join(b'\nf %d/%d/%d %d/%d/%d %d/%d/%d' % tuple(row)
                             for row in (faces.reshape(-1, 9) + 1))
    return bytes(data).rstrip() + b'\n', removed


def apply(vehicles, read, write):
    done, counts = {}, Counter()
    for car in vehicles:
        key = car['id'].split('_')[1]
        sliding = key in POCKET or key in HANGING
        if not sliding and key not in SEALED and not key.startswith('cr400'):
            continue
        model = car['models'][0]
        obj = path(model['modelResource'])
        source = path(model['modelPropertiesResource'])
        props = json.loads(read(source))
        leaves = [p for p in props['parts'] if p.get('doorAnimationType')]
        if not leaves:
            continue
        if sliding:
            if obj not in done:
                table = json.loads(read(path(model['positionDefinitionsResource'])))
                mesh, done[obj] = _convert(read(obj), props, table, key)
                write(obj, mesh)
            removed = done[obj]
            props['parts'] = [p for p in props['parts'] if p['names'][0] not in removed]
        for part in leaves:
            assert part['doorXMultiplier'] and part['doorZMultiplier']
            part['doorAnimationType'] = 'STANDARD' if sliding else 'PLUG_SLOW_2'
            counts['pocket' if key in POCKET else 'hanging' if sliding else 'sealed'] += 1
        write(source, as_bytes(props))
    print('Door leaves in vehicle definitions', dict(counts), flush=True)
    return counts
