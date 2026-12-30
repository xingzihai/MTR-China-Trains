"""Cabless adapters for non-standard MTR3 extensions of two-car units.

These are derived bodies for the siding-length fallback only. The ordinary
two-car formations still use their original driving cars and no adapter.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from collections import defaultdict
from copy import deepcopy

import numpy as np

from All.tools.instances import parse


def _rear(tri, end):
    """Clip at the join, retaining triangle winding and interpolated UVs."""
    z = tri[:, :, 2]
    inside = z < end
    full = inside.all(axis=1)
    cut = []
    for face in tri[inside.any(axis=1) & ~full]:
        points = []
        for j, b in enumerate(face):
            a = face[j-1]
            if (a[2] < end) != (b[2] < end):
                p = a + ((end - a[2]) / (b[2] - a[2])) * (b - a)
                p[2] = end
                norm = np.linalg.norm(p[3:6])
                p[3:6] = p[3:6] / norm if norm > 1e-7 else a[3:6]
                points.append(p)
            if b[2] < end:
                points.append(b)
        for j in range(2, len(points)):
            cut.append((points[0], points[j-1], points[j]))
    faces = tri[full]
    if cut:
        faces = np.concatenate([faces, np.asarray(cut)])
    faces[:, :, 2] -= end
    return faces


def _half(tri, key):
    # Centre cut in the 2 mm seal between halves of the middle door. Keep
    # both the end gangway and door opening dimensions. Distribute the extra
    # length across the window bays, leaving each door pocket rigid.
    centre = {'tcgreen': -.758, 'whsky': 0., 'red': .4975, 'cdsky': .42005}[key]
    tri = _rear(tri, centre)
    z = tri[:, :, 2]
    if key == 'tcgreen':
        z += np.interp(z, [-6.64, -5.54, -2.58, -1.48],
                       [centre, centre/2, centre/2, 0])
    elif key in ('red', 'cdsky'):
        z += np.interp(z, [-3.4, -1.48], [centre, 0])
    tri = tri.round(7)
    e = tri[:, 1:, :3] - tri[:, :1, :3]
    return tri[np.linalg.norm(np.cross(e[:, 0], e[:, 1]), axis=1) > 1e-11]


def _obj(raw, groups):
    """Deduplicate positions, UVs and normals separately for NTE's OBJ loader."""
    vertices = np.concatenate(list(groups.values())).reshape(-1, 8)
    assert np.isfinite(vertices).all()
    lines = [raw.split(b'\nv ', 1)[0].decode('ascii')]
    indices = []
    for chunk, fmt in [(vertices[:, :3], 'v %.7f %.7f %.7f'),
                       (vertices[:, 6:], 'vt %.8f %.8f'),
                       (vertices[:, 3:6], 'vn %.7f %.7f %.7f')]:
        rows, inverse = np.unique(chunk, axis=0, return_inverse=True)
        lines.extend(fmt % tuple(row) for row in rows.tolist())
        indices.append(inverse.ravel() + 1)
    corners = np.stack(indices, axis=1).reshape(-1, 9)
    i = 0
    for label, faces in groups.items():
        lines.extend(('g ' + label, 'usemtl default.png'))
        lines.extend('f %d/%d/%d %d/%d/%d %d/%d/%d' % tuple(f)
                     for f in corners[i:i+len(faces)].tolist())
        i += len(faces)
    assert i == len(corners)
    return ('\n'.join(lines) + '\n').encode('ascii')


def infill(cid, car, raw):
    """Return a new car dict and OBJ bytes. Do not alter the actual cab."""
    key = cid.split('_')[1]
    assert cid.endswith('_head')
    source = {g: v.astype('f8') for g, v in parse(raw)}
    result = deepcopy(car)
    result.update(screen=False, dial=False, gangways=[True, True])
    body, _, bogie = result['shapes']
    batches = defaultdict(list)
    for j, (names, stage, cond, dx, dz, poses) in enumerate(body[2]):
        for name in names:
            # Resolve instance locations before clipping. The glass in a
            # moving leaf must keep its separate translucent material pass.
            kind = 'pane' if name.startswith('pane_') else 'panel'
            batch = batches[(j if dx else None, stage, cond, dx, dz, kind)]
            for sign, x, y, z in poses:
                vertices = source[name].copy()
                vertices[:, [0, 2, 3, 5]] *= sign
                vertices[:, :3] += [x, y, z]
                batch.append(vertices)
    groups = {}
    leaves = defaultdict(list)
    for (j, stage, cond, dx, dz, kind), batch in batches.items():
        tri = _half(np.concatenate(batch).reshape(-1, 3, 8), key)
        if not len(tri):
            continue
        name = kind + '_' + str(len(groups))
        groups[name] = tri
        leaves[j, stage, cond, dx, dz].append(name)
    parts = []
    for (j, stage, cond, dx, dz), names in leaves.items():
        for sign in (1, -1):
            side = cond
            if sign < 0:
                if cond.endswith('_LEFT'):
                    side = cond[:-5] + '_RIGHT'
                elif cond.endswith('_RIGHT'):
                    side = cond[:-6] + '_LEFT'
            parts.append([names, stage, side, sign*dx, sign*dz, [[sign, 0, 0, 0]]])
    if sum(bool(p[3]) for p in parts) != sum(bool(p[3]) for p in body[2]):
        raise ValueError('Centre cut broke door pairing for ' + cid)
    if any(p[2] and not p[2].startswith('DOORS_OPENED') for p in parts):
        raise ValueError('Unexpected cab signal on ' + cid)
    body[2] = parts
    # Both ends now carry the original inner truck, with reversed axle order.
    other = deepcopy(bogie)
    for part in other[2]:
        part[5] = [[-sign, -x, y, -z] for sign, x, y, z in part[5]]
    result['shapes'][1] = other
    return result, _obj(raw, groups)
