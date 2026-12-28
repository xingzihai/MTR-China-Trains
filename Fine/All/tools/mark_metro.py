"""Passenger plaques on the upper saloon fascia and the rear vestibule panels."""
import re

# metro.fit emits a pair of corners at y=2.801 on every fascia above the
# side windows. The inner X coordinates already include the gauge adjustment.
_CORNERS = re.compile(rb'^v (1\.\d+) 2\.801 (-?[0-9.]+)$', re.M)


def placements(vehicle, raw, card):
    corners = [(float(x), float(z)) for x, z in _CORNERS.findall(raw)]
    x = min(a for a, _ in corners)
    edges = sorted(z for a, z in corners if a == x)
    if len(edges) < 4 or len(edges) % 2:
        raise ValueError('Unexpected metro fascia: '+vehicle['id'])
    gauge = x / 1.302
    gaps = list(zip(edges[::2], edges[1::2]))
    hk = vehicle['id'].startswith(('cmetro_hkm_', 'cmetro_hkq_'))
    tw_warning = vehicle['id'].startswith(('cmetro_tp301_', 'cmetro_tp381_', 'cmetro_khred_'))
    result = []
    for s, face in ((-1, 'x+'), (1, 'x-')):
        # Keep the credit clear of the route maps, safety signs and city prints.
        # Alternate bays carry the existing art; on short cars both bays do.
        for i, (a, b) in enumerate(gaps):
            z = (a+b)*.5
            if hk or i%2 == 0 or len(gaps)==2:
                if len(gaps)>2 and (not hk or i%2==0):
                    continue
                space = (b-a)*.5 - .86
                if space < .44:
                    continue
                width = min(.79, space)
                z -= s*(.75 + width*.5)
            else:
                width = min(.86,b-a-.40)
                # These cars have a centred 1.49 m door warning on the
                # middle bay. Leave a clear margin on both ends of the badge.
                if tw_warning and abs(z)<3.25:
                    z -= s*(.88 + width*.5)
                    if not a+.10 <= z-width*.5 < z+width*.5 <= b-.10:
                        raise ValueError('No free fascia space: '+vehicle['id'])
            result.append((s*(x-.003),2.966,z,face,width))
        # Every car has an inward facing bulkhead at its local negative end.
        # Centre the badge between its vertical handrail and outside edge.
        result.append((s*1.088*gauge,2.396,-vehicle['length']/2+.436,'z+',.44))
    return result
