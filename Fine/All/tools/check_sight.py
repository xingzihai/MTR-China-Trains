"""Trace centre and display rays against the placed cab meshes in a full pack.

Run with one ZIP path. An optional --prepare applies only the production
wiper fix to an unmodified Fidelity pack in memory before measuring.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import argparse
import csv
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import instances

FINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(FINE))
from detail.signs import panels


def geometry(car, read, eye):
    model = car['models'][0]
    props, table = (json.loads(read(model[k])) for k in
                    ('modelPropertiesResource', 'positionDefinitionsResource'))
    visible = {name for p in props['parts'] for name in p['names']
               if p.get('condition') in (None, 'ON_ROUTE_FORWARDS', 'DOORS_CLOSED')
               and 'TRANSLUCENT' not in p.get('renderStage', '')}
    raw = instances.parse(read(model['modelResource']))
    mesh = instances.expanded({k: v.reshape(-1, 3, 8) for k, v in raw}, props, table)
    tris = []
    for name, values in mesh.items():
        if name not in visible or name == 'glass' or name.startswith(('pane_', 'hit_', 'ref_')):
            continue
        pts = values[:, :, :3]
        relevant = ((pts[:, :, 2].max(1) > eye[2]) & (pts[:, :, 1].max(1) > 1.3)
                    & (pts[:, :, 1].min(1) < 3.))
        tris.append(pts[relevant])
    return np.concatenate(tris).astype('f8')


def intersects(vertices, eye):
    # Test visible faces only and ignore the last .05% of a ray to a display.
    # The mask keeps the table from counting the intended display surface.
    a, b, c = (vertices-eye).transpose(1, 0, 2)
    n = np.cross(b-a, c-a)
    offset = np.einsum('ij,ij->i', n, a)
    m1 = np.cross(c-a, a)
    m2 = np.cross(a, b-a)
    def hit(v, limit=20):
        det = n @ v
        good = (det < -1e-10) & (offset < .018*det) & (offset > limit*det)
        if not np.any(good):
            return False
        u, w = m1[good] @ v, m2[good] @ v
        return np.any((u <= 1e-10) & (w <= 1e-10) & (u+w >= det[good]-1e-10))
    return hit


def inspect(pack, prepare=False):
    overrides = {}
    def fetch(key):
        return overrides[key] if key in overrides else pack.read(key)
    def read(resource):
        return fetch(instances.path(resource))
    fleet = json.loads(read('mtr:mtr_custom_resources.json'))['vehicles']
    if prepare:
        import eye_precision
        eye_precision.apply(fleet, fetch, overrides.__setitem__)
    vehicles = {v['id']: v for v in fleet}
    for folder in ('Rail', 'Metro', 'Urban'):
        data = (FINE/folder/'gallery/catalog.js').read_text(encoding='utf8')
        for card in json.loads(data.split('=', 1)[1].strip().rstrip(';')):
            car = vehicles[card['formation'][0]['id']]
            if card['key'] in ('hkt','hkt2'):
                from web_stock import presentation
                card.update(presentation(card, vehicles))
            eye = np.array(card['cab']['eye'], dtype='f8')
            if card['kind'] == 'fast':
                eye[1] += .105
            faces = geometry(car, read, eye)
            ray = intersects(faces, eye)
            horizon = ray((0., 0., 1.))
            # In the same plane as the eye, sample model datum y=0 at
            # integer intervals. This is not a player/collision simulation.
            near = max((i for i in range(15, 81)
                        if ray((0., -eye[1]/i, 1.), i)), default=14)+1
            samples = blocked = 0
            for slot, p, _ in panels(car, read):
                if slot not in (3, 8, 9, 10) or p[0, 2] < eye[2]:
                    continue
                for u in (.05, .20, .35, .50, .65, .80, .95):
                    for v in (.1, .3, .5, .7, .9):
                        samples += 1
                        blocked += int(ray(p[0]+u*(p[3]-p[0])+v*(p[1]-p[0])-eye, .9995))
            yield card['key'], car['id'], round(eye[1], 4), int(horizon), near, samples, blocked


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('zip')
    ap.add_argument('--prepare', action='store_true')
    args = ap.parse_args()
    out = csv.writer(sys.stdout)
    out.writerow('key lead eye_y blocked_horizon nearest_continuous_at_y0 panel_rays blocked'.split())
    with ZipFile(args.zip) as pack:
        lines = []
        for row in inspect(pack, args.prepare):
            out.writerow(row)
            lines.append(row)
    bad = [r for r in lines if r[3] or r[4] > 40 or r[5] < 70 or r[6]]
    if len(lines) != 170 or bad:
        raise ValueError((len(lines), bad))


if __name__ == '__main__':
    main()
