# SPDX-License-Identifier: AGPL-3.0-only
"""Hand-fitted outlines of two different CRRC freight type designations.

Reference images (crop x0,y0,x1,y1 in their native pixels):
C70, 108,142,135,163  https://www.crrcgc.cc/Portals/71/BatchImagesThumb/2015/0604/635690300761522595.jpg
P70, 333,220,366,249  https://www.crrcgc.cc/Portals/154/BatchImagesThumb/2016/0617/636017766487914272.jpg

Use the continuous CRRC sample lettering here. Service stencils vary; e.g.
the C70 at MYN has bridge cuts. The two smaller suffixes have distinct
outlines and spacing in the rectified photos. No serial digits or font.
"""
from PIL import Image, ImageDraw


# Each contour begins with a move, followed by lines or cubic Beziers.
# Coordinates are in hundredths of the cap height, after perspective correction.
_PATHS = {
    'C70': (
        ((73,36), (55,36), (54,24,48,17,37,17),
         (24,17,19,28,19,50), (19,72,24,83,37,83),
         (48,83,54,76,55,65), (73,65), (72,87,59,100,37,100),
         (12,100,0,82,0,50), (0,18,12,0,37,0), (59,0,72,14,73,36)),
        ((87,40), (128,40), (128,49), (117,63,111,80,109,100),
         (97,100), (99,80,106,63,116,50), (87,50)),
        ((157.5,40), (172,40,178,51,178,70), (178,89,172,100,157.5,100),
         (143,100,137,89,137,70), (137,51,143,40,157.5,40)),
        ((157.5,50), (150,50,149,59,149,70), (149,81,150,90,157.5,90),
         (165,90,166,81,166,70), (166,59,165,50,157.5,50)),
    ),
    'P70': (
        ((0,0), (34,0), (53,0,64,11,64,32),
         (64,52,53,64,34,64), (19,64), (19,100), (0,100)),
        ((19,17), (19,47), (33,47), (41,47,45,42,45,32),
         (45,22,41,17,33,17)),
        ((78,42), (115,42), (115,50), (106,63,98,78,95,100),
         (84,100), (86,82,92,67,103,52), (78,52)),
        ((142,42), (155,42,160,52,160,71), (160,90,155,100,142,100),
         (129,100,124,90,124,71), (124,52,129,42,142,42)),
        ((142,51), (136,51,134,58,134,71), (134,84,136,91,142,91),
         (148,91,150,84,150,71), (150,58,148,51,142,51)),
    ),
}


def _polygon(commands):
    x, y = commands[0]
    yield x, y
    for cmd in commands[1:]:
        if len(cmd) == 2:
            x, y = cmd
            yield x, y
        else:
            x1, y1, x2, y2, xx, yy = cmd
            for step in range(1, 25):
                t = step / 24
                s = 1 - t
                yield (s**3*x + 3*s*s*t*x1 + 3*s*t*t*x2 + t**3*xx,
                       s**3*y + 3*s*s*t*y1 + 3*s*t*t*y2 + t**3*yy)
            x, y = xx, yy


def draw(code, ink='#f8f5e4', height=220):
    """Return a tightly bounded RGBA marking, addressed by C70 or P70."""
    paths = _PATHS[code]
    height = max(1, round(height))
    width = max(1, round(height * (1.78 if code == 'C70' else 1.60)))
    factor = 4
    scale = height * factor / 100
    mask = Image.new('L', (width * factor, height * factor))
    pen = ImageDraw.Draw(mask)
    for i, path in enumerate(paths):
        hole = i == len(paths) - 1 or (code == 'P70' and i == 1)
        pen.polygon([(round(x*scale), round(y*scale)) for x, y in _polygon(path)],
                    fill=0 if hole else 255)
    out = Image.new('RGBA', (width, height), ink)
    out.putalpha(mask.resize((width, height), Image.Resampling.LANCZOS))
    return out
