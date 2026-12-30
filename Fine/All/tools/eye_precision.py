"""Clear the near centre sight line in the supplied production cab meshes.

This patch touches only the parked wipers and DF11G lower glazing seal. It
changes no viewpoint, driver's floor, MTR collision or display positions.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import numpy as np

from instances import path


def _recess(df11g, vertices, groups):
    """Flatten the parked links about the fixed motors, following the glass rake."""
    x, y, z = vertices.T
    ax = np.abs(x)
    if df11g:
        rake = .45
        clearance = z - 10.412 + rake * (y - 2.67)
    else:
        rake = .454 / .97
        clearance = np.abs(z) - 10.05 + rake * (y - 2.56)
    # The rubber lips lie behind the 20 mm gasket rim. Flood one ring from
    # the swept linkage to include them. Don't move the pivot caps or lamps.
    blade = ((ax < .97) & (y > 2.43) & (y < 2.52) & (clearance > .0201)
             & ~((z == 10.575) & (y == 2.453)))
    for group in groups:
        if not group.startswith((b'body\n', b'repeat_body_0\n')):
            continue
        f = np.fromstring(group.split(b'\nf ', 1)[1].replace(b'\nf ', b' ').replace(b'/', b' '),
                          dtype='i4', sep=' ').reshape(-1, 3, 3)[:, :, 0] - 1
        ids = f[blade[f].any(axis=1)]
        blade[ids[y[ids] > 2.43]] = True
    if blade.sum() != (124 if df11g else 159):
        raise ValueError('Unexpected DF11 wiper geometry')
    drop = np.zeros_like(y)
    # The two links stay parallel. Keep the outboard tip above the DF11G
    # lamps. The sweep arm and rubber edge pivot together at the yoke.
    drop[blade] = (.021 if df11g else .050)
    tip = blade & ((clearance < .05) | (ax < .4))
    drop[tip] += np.clip(.532 - ax[tip], -.425, .43) * (.03 if df11g else .054)
    if df11g:
        # Retain the body cut-out and bevel the inside edge down by 12 mm,
        # including the glass. Both sides of the pane share this operation.
        depths = (-.056, -.046, .005, .010, .011, .014, .016, .020)
        seal = ((ax < 1.05) & (y > 2.452) & (y < 2.548) &
                np.isin(np.round(clearance, 6), depths) & ~blade)
        drop[seal] = np.interp(y[seal], [2.452, 2.495, 2.548], [0., .012, 0.])
    vertices[:, 1] -= drop
    vertices[:, 2] += np.sign(z) * rake * drop
    return drop > 0


def _pivot(vertices):
    # The CL single-arm pivot was proud of the ribbed fairing and obstructed
    # the direct centre ray. Seat it farther down the existing bonnet slope
    # while keeping the blade on the original curved windshield.
    x, y, z = vertices.T
    boss = ((np.abs(x) < .060) & (10.59 < z) & (z < 10.70)
            & (2.32 < y) & (y < 2.44))
    if boss.sum() != 72:
        raise ValueError('Unexpected CRH380CL wiper geometry')
    vertices[boss, 1] -= .040
    vertices[boss, 2] += .090
    return boss


def _edit(name, raw):
    preamble, obj = raw.split(b'\nv ', 1)
    coords, tail = obj.split(b'\nvt ', 1)
    lines = coords.split(b'\nv ')
    vertices = np.fromstring(b' '.join(lines), sep=' ').reshape(-1, 3)
    if name.startswith('cn_crh380cl_'):
        selected = _pivot(vertices)
    else:
        selected = _recess(name == 'cn_df11g', vertices, tail.split(b'\ng ')[1:])
    for i in np.flatnonzero(selected):
        lines[i] = ('%.7f %.7f %.7f' % tuple(vertices[i])).encode('ascii')
    return preamble + b'\nv ' + b'\nv '.join(lines) + b'\nvt ' + tail


def apply(vehicles, read, write):
    jobs = {}
    targets = {'cn_df11', 'cn_df11g', 'cn_crh380cl_head', 'cn_crh380cl_tail'}
    for car in vehicles:
        if car['id'] in targets:
            model = path(car['models'][0]['modelResource'])
            jobs[model] = car['id']
    for model, name in jobs.items():
        write(model, _edit(name, read(model)))
