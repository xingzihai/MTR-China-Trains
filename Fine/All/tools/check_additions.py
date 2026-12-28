"""Test the 16 added formations directly against the assembled ZIP and the three builds."""
# SPDX-License-Identifier: AGPL-3.0-only
from importlib.util import module_from_spec, spec_from_file_location
from hashlib import file_digest
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
from PIL import Image
from build import ADDITIONS, CREDIT, FINE, INDEX, OUTPUT, REPO, SERIES, SIGNATURE, check
import interior_credit, mark_metro, mark_rail, mark_urban, plates


def vertices(raw):
    data = raw.split(b'\nv ', 1)[1].split(b'\nvt ', 1)[0].replace(b'\nv ', b' ')
    return np.fromstring(data, sep=' ').reshape(-1, 3)


def triangles(raw, xyz):
    result = []
    for part in raw.split(b'\ng ')[1:]:
        if part.splitlines()[0] not in (b'body', b'interior'):
            continue
        array = part.split(b'\nf ', 1)[1].replace(b'\nf ', b' ').replace(b'/', b' ')
        ids = np.fromstring(array, dtype='i4', sep=' ').reshape(-1,3,3)[:,:,0] - 1
        result.append(xyz[ids])
    return np.concatenate(result)


def support(name, faces, panel, normal):
    """Check all four corners and centre against the original backing triangles."""
    axis = np.argmax(np.abs(normal))
    depth = (panel[0, axis] - faces[:, :, axis]) * normal[axis]
    candidates = faces[((depth > .0028) & (depth < .0042)).all(axis=1)]
    axes = [i for i in range(3) if i != axis]
    # A flush safety sign can mask the entire plaque despite having valid
    # support. Reserve a 3 cm gap in front of the enamel for flat artwork.
    flat = faces[((depth < 0) & (depth > -.03)).all(axis=1) & (np.ptp(depth,axis=1) < 1e-6)]
    if len(flat):
        near = flat[:, :, axes]
        lo,hi = panel[:, axes].min(axis=0), panel[:, axes].max(axis=0)
        overlap = (near.max(axis=1)>lo).all(axis=1) & (near.min(axis=1)<hi).all(axis=1)
        check(not overlap.any(), f'Obscured plaque on {name} at {panel.mean(axis=0).tolist()}')
    def cross(u, v):
        return u[:,0]*v[:,1] - u[:,1]*v[:,0]
    tri = candidates[:, :, axes]
    a = tri[:,0]
    b, c = tri[:,1] - a, tri[:,2] - a
    area = cross(b,c)
    valid = abs(area) > 1e-9
    area = np.where(valid, area, 1.)
    for pt in [*panel, panel.mean(axis=0)]:
        r = pt[axes]-a
        u,v = cross(r,c)/area, cross(b,r)/area
        hit = valid & (u >= -1e-6) & (v >= -1e-6) & (u+v <= 1.000001)
        check(hit.any(), f'Unsupported plaque on {name} at {pt.tolist()}')


def check_mesh(mode, card, vehicle, raw, signed, texture, ink):
    name = vehicle['id']
    check(signed.startswith(SIGNATURE), 'Missing OBJ author: '+name)
    placements = mode.placements(vehicle, raw, card)
    cab = int(any(t in vehicle['tags'] for t in ('type:cab_1', 'type:cab_2')))
    check(len(placements) >= 2 and cab == int(b'\ng cabopen\n' in raw),
          'Driving station or saloon missing on '+name)
    before, after = vertices(raw), vertices(signed)
    check(np.array_equal(before, after[:len(before)]), 'Existing geometry modified: '+name)
    extra = after[len(before):].reshape(-1,8,3)
    check(len(extra) == len(placements)+cab, 'Incorrect plate count on '+name)
    check(signed.count(b'\nf ')-raw.count(b'\nf ') == 12*len(extra),
          'Incorrect number of added triangles on '+name)
    faces = triangles(raw, before)
    for plate, (x,y,z,normal,w) in zip(extra[cab:], placements, strict=True):
        check(np.allclose(plate[:4].mean(axis=0),[x,y,z]), 'Incorrect position on '+name)
        check(abs(np.linalg.norm(plate[2] - plate[1]) - w) < 1e-5, 'Incorrect width on '+name)
        support(name, faces, plate[:4], interior_credit.NORMALS[normal])
    # Both plate designs are compiled into the car's own texture atlas. Compare
    # the exact image region selected by the appended UVs, including all text.
    seq = signed.split(b'\nvt ',1)[1].split(b'\nvn ',1)[0].replace(b'\nvt ',b' ')
    uv = np.fromstring(seq, sep=' ').reshape(-1,2)
    for offset, pattern in ((-5, ink[0]), (-10, ink[1]))[:1+cab]:
        u,v = uv[offset]
        x,y = round(u*texture.width)-1, round((1-v)*texture.height)-1
        image = texture.crop((x,y,x+pattern.width,y+pattern.height))
        check(image.tobytes() == pattern.tobytes(), 'Incorrect credit artwork on '+name)
    return cab, len(placements)


def inspect(z):
    cars = {v['id']: v for v in json.loads(z.read(INDEX))['vehicles']}
    ink = interior_credit.artwork(CREDIT,REPO), plates.artwork(CREDIT,REPO)
    totals = np.zeros(6, dtype=int)
    for group, sub, count, num_cars, num_rails in SERIES:
        root = FINE/group
        cards = json.loads((root/'gallery/catalog.js').read_text('utf8').split('=',1)[1].strip().rstrip(';'))
        added = [c for c in cards if c['key'] in ADDITIONS[group]]
        check(len(added) == len(ADDITIONS[group]), 'Missing formations in '+group)
        marker = {'Rail':mark_rail, 'Metro':mark_metro, 'Urban':mark_urban}[group]
        src = spec_from_file_location('cabcheck_'+group, root/'tools/check_cabs.py')
        validator = module_from_spec(src)
        src.loader.exec_module(validator)
        checked = set()
        atlas = None
        with ZipFile(root/f'China{group}-Fine-MTR4-1.21.4.zip') as separate:
            for card in added:
                totals[0] += 1
                for item in card['cars']:
                    name = item['id']
                    vehicle = cars[name]
                    ref = vehicle['models'][0]
                    obj, tex, cfg = ['assets/'+ref[k+'Resource'].replace(':','/') for k in ('model','texture','modelProperties')]
                    check(CREDIT in vehicle['description'] and REPO in vehicle['description'], 'Vehicle credit missing: '+name)
                    totals[1] += 1
                    if name == card['formation'][0]['id']:
                        totals[4:] += validator.check(card, z.read(obj), json.loads(z.read(cfg)))
                    if obj in checked:
                        continue
                    checked.add(obj)
                    if tex != atlas:
                        atlas = tex
                        with Image.open(BytesIO(z.read(tex))) as im:
                            texture = im.convert('RGBA')
                    totals[2:4] += check_mesh(marker, card, vehicle, separate.read(obj), z.read(obj), texture, ink)
    check(tuple(totals[:4]) == (16,58,23,174) and sum(totals[4:]) == 16*9, 'Incomplete additions check')
    print("OK. %d consists, %d entries, %d cab plates, %d saloon plates, %d clear rays and %d peripheral exceptions." % tuple(totals))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('The cab checks require Python assertions. Do not use -O.')
    target = Path(sys.argv[1]) if sys.argv[1:] else OUTPUT
    with target.open('rb') as stream:
        print('SHA-256 ', file_digest(stream, 'sha256').hexdigest())
        stream.seek(0)
        with ZipFile(stream) as assembled:
            inspect(assembled)
