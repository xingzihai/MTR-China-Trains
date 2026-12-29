"""Interior nameplate mounts in local metres. Nose, tail and coupled copies
are rotated by MTR. Faces point toward the vestibule, aisle or driver's seat.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import re


def rack_position(raw, sign, desired):
    # Keep a margin around existing row numbers, which vary with seat pitch.
    row = rb'^v ' + (b'-' if sign < 0 else b'') + rb'0\.836 2\.93 ([-.0-9]+)$'
    ticks = sorted(set(float(z) for z in re.findall(row, raw, re.M)))
    if not ticks:
        return desired
    positions = [(left+right)*.5 for left,right in zip(ticks,ticks[1:])
                 if right-left > .656 and abs((left+right)*.5-desired)<1.65]
    if not positions:
        if all(abs(z-desired)>.33 for z in ticks):
            return desired
        raise ValueError('No unobstructed rack fascia')
    return min(positions,key=lambda z:abs(z-desired))


def placements(vehicle, raw, card):
    key = vehicle['id'].removeprefix('cn_')
    # All six use coaches.end_wall. Only the four express sets have a
    # continuous rack. Leave the hand straps of the commuter sets clear.
    family = key.partition('_')[0]
    express = family in ('tw700t','temu1000','temu2000','emu3000')
    commuter = family in ('emu800','emu900')
    tags = vehicle['tags']
    if 'kind:freight' in tags:
        return []
    if key == 'cr200j_power':
        # FXD1-J has a flat bulkhead behind its driver, unlike a freight loco.
        return [(0, 2.46, 3.447, 'z+', .76)]
    if 'kind:locomotive' in tags:
        # crew._room: locate the front skin of each acoustic service door.
        # The band between its handle and upper window is 254 mm high.
        faces = {}
        for match in re.finditer(rb'^v -0\.371 1\.018 ([-.0-9]+)$', raw, re.M):
            z = float(match[1])
            direction = 1 if z > 0 else -1
            faces[direction] = max(faces.get(direction, 0), abs(z))
        if len(faces) != (2 if 'type:cab_3' in tags else 1):
            raise ValueError('Missing engine-room hatch in '+key)
        return [(0, 2.056, s*(z+.004), 'z+' if s>0 else 'z-', .61)
                for s,z in faces.items()]

    # On vestibule wings the plate sits beside the gangway, well above
    # latches and away from the swept volume of the sliding door.
    end = vehicle['length']/2-.375
    ends = (-1,) if 'type:trailer' not in tags else (-1,1)
    if key.startswith(('crh2e_sleep','crh2eng_sleep')):
        # sleeper.vestibules: inset control cupboard and linen cupboard
        # face one another. The middle body alone changes with car length.
        corner, depth, width = .986, .332+.004, .51
    elif not (express or commuter or key.startswith(('cr','25b','qz25t','yz25g'))):
        # classic._fit_out: use the inner cream-coloured cupboard doors.
        corner, depth, width = .934, .604+.004, .53
    else:
        # coaches.end_wall: .054 m vestibule-side skin.
        corner, depth, width = .982, .054+.004, .574
    plates = [(s*corner, 2.40, d*(end-depth), 'z+' if d<0 else 'z-', width)
              for d in ends for s in ((1,-1) if len(ends)==1 else (-d,))]

    # The sign clears the lower 17 mm round handrail by 2.7 mm.
    # A second location within the saloon on the continuous rack fascia.
    # Pod sleepers have no luggage shelf. CRH6A is clear of door grab poles.
    if ((express or key.startswith(('cr','yz25g'))) and '_sleep' not in key
            and not key.startswith('crh2eng')):
        plates.extend([(.834, 2.913, rack_position(raw,1,-4.30), 'x-', .53),
                       (-.834, 2.913, rack_position(raw,-1,-2.3 if express or key.startswith('crh6a') else -.96), 'x+', .53)])
    elif key.startswith(('rz25','yz25','yw25','rw25')):
        plates.append((.881, 2.897, -3.35, 'x-', .59))
    return plates
