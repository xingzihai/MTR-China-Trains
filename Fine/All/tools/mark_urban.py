"""Saloon maker's marks in city rolling stock, before MTR's tail reversal.

Locations are on the passenger-facing skins emitted by metro.fit and
saloon.wooden/lounge. The 3 mm offset keeps the print clear of the backing.
"""


def placements(vehicle, raw, card):
    key = card['key']
    if len(card['formation']) == 1:
        # Single cars have no gangway surround. Use the lintel between
        # doorways; it is clear of the double-deck trams' sash windows.
        # x = backing, y = inscription, z = offset from car centre.
        if key in ('hkt', 'hkt2'):
            # Keep clear of the centred 1.25 m safety notice and brass trim.
            x, y, z, width = 1.302, 2.997, 1.055, .608
        elif key == 'dlold':
            # Varnished timber moulding between the two horizontal brass strips.
            x, y, z, width = 1.221, 3.021, 2.55, .50
        elif key == 'ccold':
            # The Changchun club lounge has its own dark wood valance.
            x, y, z, width = 1.247, 3.039, 3.03, .56
        elif key in ('lr1', 'lr5'):
            # The HK light rail centre door and safety decals remain untouched.
            x, y, z, width = 1.302, 3.024, 1.78, .80
        elif key == 'cc54':
            x, y, z, width = 1.302, 3.024, 2.90, .80
        else:
            raise ValueError('Check saloon lintel for '+key)
        return [(round(s*(x-.003), 6), y, s*z, 'x-' if s==1 else 'x+', width)
                for s in (1,-1)]

    # All articulated cabs and middle sections have a rigid end panel
    # 0.335 + 0.098 metres inside the rear coupling plane. Use the band
    # above the 2.555 m glazed dividers but below the 2.663 m route stripe.
    # The 0.44 m plate fits between the grab rail (x=0.852) and wall (1.32).
    end = round(vehicle['length']/2-.335-.098-.003, 6)
    # Intermediate modules have a second panel instead of a cab. Stagger
    # the two plaques to serve passengers travelling in either direction.
    front = -1 if b'\ng cabopen\n' in raw else 1
    return [(1.086, 2.610, -end, 'z+', .44),
            (-1.086, 2.610, front*end, 'z-' if front==1 else 'z+', .44)]
