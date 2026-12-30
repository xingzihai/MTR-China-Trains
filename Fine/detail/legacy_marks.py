"""Compact press marks for pre-merger CSR and CNR builder plates.

Use 'native' for two inks or a six-digit hex colour for one ink.
Independent polygon studies for miniature etched plates. See docs/builders.md.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from PIL import Image, ImageDraw


def mark(key, color, size):
    if key not in ('csr', 'cnr'):
        return None
    n = max(768, size * 3)
    stamp = Image.new('RGBA', (n, n))
    d = ImageDraw.Draw(stamp)
    span = 310 if key == 'csr' else 402
    q = n / (span + 12)
    def path(ink, first, *parts):
        pts = [first]
        for p in parts:
            if len(p) == 2:
                pts.append(p)
                continue
            a = pts[-1]
            for i in range(1, 33):
                t = i / 32
                s = 1 - t
                pts.append(tuple(a[j]*s**3 + 3*p[j]*s*s*t + 3*p[j+2]*s*t*t + p[j+4]*t**3 for j in (0,1)))
        d.polygon([(round((x+6)*q), round(n/2 + (y-50)*q)) for x,y in pts],
                  ink if color == 'native' else '#' + color.lstrip('#'))
    if key == 'cnr':
        # One continuous C/N/R stem. The red chevron is the foot of the R.
        path('#24235b', (402,27), (294,27), (294,99), (242,99), (188,44),
             (188,99), (83,99), (-26,99,-25,1,83,1), (104,1), (130,25), (83,25),
             (49,25,49,75,83,75), (134,75), (134,1), (187,1), (241,56), (241,1), (363,1))
        path('#c72825', (348,27), (402,27), (365,63), (402,99), (346,99), (306,63))
    else:
        path('#c5312f', (0,60), (73,8,188,-8,310,6), (176,17,131,46,104,99))
        # Small geometric letters retained as contours, independent of host fonts.
        c = '#1d1d25'
        path(c,(209,66),(154,48,154,113,209,96),(209,87),(175,100,175,61,209,75))
        path(c,(252,67),(241,60,216,60,216,74),(216,87,241,83,241,89),
             (241,93,229,93,218,87),(212,95),(226,102,254,102,254,88),
             (254,75,229,78,229,73),(229,69,238,69,247,74))
        path(c,(261,99),(261,63),(282,63),(304,63,304,81,292,84),
             (307,99),(291,99),(277,81),(277,78),(291,78,291,70,279,70),
             (273,70),(273,99))
    return stamp.resize((size, size), Image.Resampling.LANCZOS)
