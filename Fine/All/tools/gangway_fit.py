"""Fit MTR4's native passage and its NTE equivalent to the physical end collar."""
# SPDX-License-Identifier: AGPL-3.0-only
from collections import Counter
import json
import re

# In our meshes the upper edge of each of the three 54 mm rubber folds is
# 3.142 above the rail datum. Fold pairs are spaced at an 82 mm pitch.
# Read their actual cross-section: the different metro bodyshell widths
# are baked into the OBJ. Do not infer this dimension from the class name.
EDGE = re.compile(rb'\nv ([+\-]?0?\.[67]\d*) 3\.1420* (\S+)')
SAMPLES = (0, .054, .082, .136, .164, .218)


def dimensions(mesh, length):
    points = {}
    for x, z in EDGE.findall(mesh.partition(b'\nvt ')[0]):
        dist = round(length*.5 - abs(float(z)), 5)
        if .04 < dist < .36:
            points.setdefault(abs(float(x)), set()).add(dist)
    lips = {}
    for x, samples in points.items():
        for d in samples:
            if all(round(d+k, 5) in samples for k in SAMPLES):
                lips.setdefault(d, []).append(x)
    for start, xx in sorted(lips.items()):
        if len(xx) == 2 and .056 < abs(xx[0]-xx[1]) < .087:
            # Use the centre of the last fold as the anchoring plane. This
            # closes all grooves without a coplanar side, floor or roof.
            return round(sum(xx), 7), round(start + .191, 5)
    return None


def apply(vehicles, read, write):
    """Only change open passenger passages. Leave buffers and barriers alone."""
    def path(key):
        return 'assets/' + key.replace(':', '/', 1)
    profiles, counts = {}, Counter()
    for car in vehicles:
        if not (car['hasGangway1'] or car['hasGangway2']):
            continue
        body, = [m for m in car['models'] if m['modelResource'].endswith('.obj')]
        key = path(body['modelPropertiesResource'])
        props = json.loads(read(key))
        if 'gangwayWidth' not in props:
            continue
        mesh = path(body['modelResource'])
        pair = (mesh, car['length'])
        if pair not in profiles:
            profiles[pair] = dimensions(read(mesh), car['length'])
        profile = profiles[pair]
        if profile is None:
            # Do not apply a universal size to future custom gangway meshes.
            print('Preserving bespoke gangway dimensions:', car['id'])
            continue
        width, depth = profile
        # RenderVehicles.renderConnection in MTR 4.1.0-beta.2 adds 0.003125
        # to the lower and upper levels. Seat the bridge at 1.007..3.130.
        props.update(gangwayWidth=width, gangwayHeight=2.123,
                     gangwayYOffset=1.003875, gangwayZOffset=depth)
        write(key, json.dumps(props, ensure_ascii=False, separators=(',', ':'),
                              allow_nan=False).encode('utf-8'))
        counts[profile] += 1
    print('Fitted gangways (width, inset)', dict(counts), flush=True)
