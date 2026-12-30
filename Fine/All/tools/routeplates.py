"""Use the original 25-series sign housings on player-built routes.

The vehicle OBJ retains its enamel, metal fasteners and LED recesses. Only
the printed itineraries are retired. Each field uses MTR's native display
renderer and is also read by detail.signs for the NTE converter.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import json
from collections import Counter
from detail.display import template
from PIL import ImageDraw


PREFIX = 'mtr:cnrail/'
FAMILIES = {'25b': ('front', 'mid', 'yw', 'tail'),
            'qz25t': ('front', 'mid', 'rw', 'tail')}
CLASSIC = {f'cn_{role}25{series}{end}' for series in 'gkt'
           for role in ('yz', 'rz', 'yw', 'rw', 'ca', 'xl')
           for end in (('', '_front', '_tail') if role == 'yz' else ('',))}
# Seven original blue boards in the mainline atlas. All 24 coaches
# carry separate class labels at the doors. Those remain in place.
PLATES = ((2571, 1954, 3145, 2021), (997, 1994, 1507, 2061),
          (3159, 2032, 3669, 2099), (737, 2237, 1247, 2303),
          (3081, 2275, 3591, 2341), (409, 1956, 983, 2023),
          (2283, 2035, 2793, 2102))


def _path(uri):
    return 'assets/' + uri.replace(':', '/')


def _remove_fixed_ink(raw, plateau):
    """Identify decal planes, including the shared, half-turned 25B instance.

    Keep source vertex and UV indices stable for the other finish passes.
    slow._signage prints at |x|=1.433. The optional Tibetan and Chinese /
    English panels in slow._screen are 4 mm in front of the black backing.
    """
    indices, removed = {}, Counter()
    vertex_id = 0
    kept = []
    for line in raw.splitlines(keepends=True):
        if line.startswith(b'v '):
            vertex_id += 1
            x, y, z = map(float, line.split()[1:])
            if abs(x) == 1.433 and 1.07 < y < 1.33 and abs(z) <= 1.056:
                indices[vertex_id] = 'right' if x > 0 else 'left'
            if plateau and abs(z) == 9.841 and 2.84 < y < 3.01 and abs(x) <= 1.23:
                indices[vertex_id] = 'positive' if z > 0 else 'negative'
        elif line.startswith(b'f '):
            fields = line.split()[1:]
            category = indices.get(int(fields[0].partition(b'/')[0]))
            if category and all(indices.get(int(f.partition(b'/')[0])) == category
                                for f in fields[1:]):
                removed[category] += 1
                continue
        kept.append(line)
    expected = [{'left': 2}]
    if plateau:
        expected = [dict(left=2, right=2, positive=n, negative=n) for n in (2, 4)]
    if removed not in expected:
        raise ValueError('Unrecognised 25-series itinerary planes: ' + repr(removed))
    return b''.join(kept)


def _field(key, kind, width, height, colour, standby, x, y, z, side):
    """Create a centred sign on both cheeks or both cabin bulkheads.

    Local right points towards -Z on the +X side of the car. A flipped MTR
    placement negates its X coordinate, but not Z. In a sleeper the aisle
    stays on the same side of the vehicle at both ends.
    """
    bb, props = template()
    bb['name'] = key
    el = bb['elements'][0]
    el.update({'from': [-width/2, -height/2, 0], 'to': [width/2, height/2, 0],
               'rotation': [0, 90 if side else 0, 0]})
    for f in el['faces'].values():
        f['uv'] = [0, 0, width, height]
    name = 'coach_' + kind.lower()
    bb['outliner'][0]['name'] = name
    props['parts'][0].update(names=[name], positionDefinitions=['mount'],
        displayType=kind, displayMaxLineHeight=height*.80, displayColor=colour,
        displayColorCjk=colour, displayDefaultText=standby)

    def pose(s):
        return dict(x=round((1 if side else s)*x*16, 6),
                    y=round(-y*16, 6), z=round(-s*z*16, 6))

    mount = dict(name='mount', positions=[pose(1)], positionsFlipped=[pose(-1)])
    return bb, props, dict(positionDefinitions=[mount])


def prepare(vehicles, read, write):
    """Patch each target definition once, sharing display models by family."""
    cars = {f'cn_{family}_{role}': (family, role) for family, roles in FAMILIES.items()
            for role in roles}
    models = {}

    def attach(vehicle, key, *args):
        if key not in models:
            stem = PREFIX + key
            models[key] = dict(modelResource=stem+'.bbmodel', textureResource=PREFIX+'led.png',
                               modelPropertiesResource=stem+'.json', positionDefinitionsResource=stem+'_pos.json')
            for suffix, data in zip(('.bbmodel', '.json', '_pos.json'), _field(key, *args)):
                write(_path(stem+suffix), json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode())
        vehicle['models'].append(dict(models[key]))

    for vehicle in vehicles:
        if vehicle['id'] in CLASSIC:
            if (len(vehicle['models']) != 1 or
                vehicle['models'][0]['textureResource'] != PREFIX+'mainline.png'):
                raise ValueError('Check the existing blue plates on '+vehicle['id'])
            attach(vehicle, 'coach_plate_number', 'ROUTE_NUMBER', 9, 3, 'EEF4E1',
                   '—', 1.433, 1.212, .59375, True)
            attach(vehicle, 'coach_plate_destination', 'DESTINATION', 17, 3, 'EEF4E1',
                   '回送|Out of service', 1.433, 1.212, -.34375, True)
            continue
        if vehicle['id'] not in cars:
            continue
        family, role = cars[vehicle['id']]
        plateau = family == 'qz25t'
        base = vehicle['models'][0]
        if len(vehicle['models']) != 1 or base['modelResource'] != PREFIX+family+'_'+role+'.obj':
            raise ValueError('Check the existing 25-series displays on '+vehicle['id'])
        obj = _path(base['modelResource'])
        write(obj, _remove_fixed_ink(read(obj), plateau))
        # Original face extends to ±1.233 m (25B) or ±1.197 m (25T).
        # Keep clear of the bolts at ±1.156 m, even on a full 23-unit text run.
        colour, y = ('FFBD5D', 1.2025) if plateau else ('243E65', 1.193)
        attach(vehicle, family+'_plate_number', 'ROUTE_NUMBER', 10, 4, colour, '—',
               1.431, y, .78125, True)
        attach(vehicle, family+'_plate_destination', 'DESTINATION', 23, 4, colour,
               '回送|Out of service', 1.431, y, -.375, True)
        if plateau:
            sleeper = role == 'rw'
            attach(vehicle, 'qz25t_plate_'+('sleeper' if sleeper else 'saloon'),
                   'NEXT_STATION', 12 if sleeper else 18, 3, 'FFC470', '待发|Standby',
                   .852 if sleeper else 0, 2.928, -9.841, False)


def paint(path, im):
    """Restore blue enamel under the two dynamic fields and their divider."""
    if path != 'assets/mtr/cnrail/mainline.png':
        return
    draw = ImageDraw.Draw(im)
    for x, y, r, b in PLATES:
        if im.getpixel((x, y))[:3] != (40, 78, 115):
            raise ValueError('Unexpected mainline plate at '+repr((x, y)))
        for j in range(y, b):
            light = round(7 - 14*(j-y)/(b-y-1))
            draw.line((x, j, r-1, j), fill=(40+light, 78+light, 115+light, 255))
        draw.rounded_rectangle((x+3, y+2, r-4, b-3), radius=4, outline='#b9cac9', width=1)
        # Position the divider in the 125 mm gap between fields.
        divider = round((x+r)*.5 - (r-x)*.25/1.929)
        draw.line((divider, y+8, divider, b-9), fill='#8ba8ba', width=2)
        mid = (y+b)//2
        for k in (x+10, r-11):
            draw.ellipse((k-3, mid-3, k+3, mid+3), fill='#9ca8aa', outline='#243a4f')
            draw.line((k-1, mid-1, k+1, mid+1), fill='#45586a')
