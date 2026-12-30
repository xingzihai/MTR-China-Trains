# SPDX-License-Identifier: AGPL-3.0-only
"""Split-stencil lettering from the CRRC photograph of GQ70 6619769.

Manufacturer's photograph, wagon class only, not the individual number:
https://www.crrcgc.cc/crrcgc/2026-05/08/ac9041233bdb4b61a4e47d6efe0f791b/2026050814525718372.JPG
The sample is (1688,1050)..(1898,1153). Traced after rectifying
the pitch and shear of the cylinder at the upper paint strip.
Frontal cross-check for spacing, proportions and stencil cuts:
https://commons.wikimedia.org/wiki/File:20230324_GQ70_6605609_on_Jingguang_Railway.jpg
"""
from PIL import Image, ImageDraw


# Each closed contour is one paint island. A pair denotes a straight
# segment and three pairs a cubic Bezier. The narrow bridges are unpainted.
_PATHS = (
    # G, including the tapered spur at the lower right.
    ((33,0),(13,1,0,14,0,39),(0,61,12,76,33,78),
     (33,65),(20,63,12,54,12,39),(12,22,19,13,33,12)),
    ((36,0),(49,1,58,10,62,26),(50,26),(48,18,43,13,36,12)),
    ((37,39),(48,39),(48,51),(37,51)),
    ((36,65),(40,65,43,63,47,60),(49,70),(46,74,41,77,36,78)),
    ((51,39),(61,39),(61,77),(54,77),(49,59),(51,53)),
    # Q, with the separate tail crossing the lower right arc.
    ((99,0),(83,1,73,15,73,39),(73,62,83,77,99,78),
     (99,66),(89,64,84,56,84,39),(84,21,89,14,99,12)),
    ((102,0),(119,1,129,16,129,39),(129,48,128,55,125,61),
     (117,53),(118,49,118,45,118,39),(118,23,114,14,102,12)),
    ((102,66),(104,66,106,65,107,64),(114,72),(111,76,107,78,102,78)),
    ((102,54),(109,46),(130,70),(124,79)),
    # Lowered 70. The 7 is split at the tip of its horizontal bar.
    ((143,31),(162,31),(162,38),(143,38)),
    ((164,31),(172,31),(172,36),(166,48,158,62,157,78),
     (149,78),(150,64,157,49,164,37)),
    ((194,31),(185,32,181,36,181,47),(181,62),
     (181,72,185,77,194,78),(194,71),(189,70,188,68,188,62),
     (188,47),(188,41,189,39,194,38)),
    ((196.5,31),(205.5,32,209.5,36,209.5,47),(209.5,62),
     (209.5,72,205.5,77,196.5,78),(196.5,71),(201.5,70,202.5,68,202.5,62),
     (202.5,47),(202.5,41,201.5,39,196.5,38)),
)


def _outline(path):
    pts = [path[0]]
    for seg in path[1:]:
        if len(seg) == 2:
            pts.append(seg)
            continue
        x, y = pts[-1]
        a, b, c, d, e, f = seg
        for i in range(1, 25):
            t = i / 24
            u = 1 - t
            pts.append((x*u**3 + 3*a*t*u**2 + 3*c*t*t*u + e*t**3,
                        y*u**3 + 3*b*t*u**2 + 3*d*t*t*u + f*t**3))
    return pts


def draw(ink='#1c2022', height=220):
    """Return the isolated class stencil as a tightly fitted RGBA image."""
    if height < 1:
        raise ValueError('height must be positive')
    width = max(1, round(height * 209.5 / 79 * .94))
    mask = Image.new('L', (width * 4, height * 4))
    pen = ImageDraw.Draw(mask)
    for path in _PATHS:
        pen.polygon([(round(x*(mask.width-1)/209.5), round(y*(mask.height-1)/79))
                     for x, y in _outline(path)], fill=255)
    result = Image.new('RGBA', (width, height), ink)
    result.putalpha(mask.resize(result.size, Image.Resampling.LANCZOS))
    return result
