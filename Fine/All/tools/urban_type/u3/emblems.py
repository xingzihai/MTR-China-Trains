"""Retouch the photographed Nanhai and Lijiang letter silhouettes.

No font substitution. Assets are monochrome coverage masks, not photographs.
These marks identify their respective operators, who retain their rights.
The Nanhai wordmark uses the four large characters on car 108, straightened
from source corners (3409,1605), (3420,1630), (3485,1618), (3475,1593).
Contrast separation and hand isolation remove touching strokes.
https://upload.wikimedia.org/wikipedia/commons/9/99/TNH1_108_at_Kangyigongyuan_Station.jpg

Lijiang 105: white LSRC letters sampled from the red channel around
(1425,920)–(1453,928), the dark number from blue around (1436,1069)–
(1465,1084). The perspective-corrected masks retain the sloping L,
rounded S and thin 105 with a plain upright 1.
https://geohub.ynsmhy.com/images/e8644e296924c6b46730b3ec90ea191921ebd580560002f0ed72da6f1a8cdf73.jpg
"""
# SPDX-License-Identifier: AGPL-3.0-only
from io import BytesIO
from pathlib import Path
from PIL import Image

ASSETS = Path(__file__).resolve().parent/'assets'
ATLAS = 'assets/mtr/cnurban/fleet3.png'


def _ink(image, key, size, xy, colour, *, cutout):
    mask = Image.open(ASSETS/(key+'.png'))
    if mask.mode!='L' or mask.size!=size:
        raise ValueError('Unexpected lettering stencil: '+key)
    layer = Image.new('RGBA',size,colour)
    layer.putalpha(mask)
    if cutout:
        image.paste(layer,xy)
    else:
        image.alpha_composite(layer,xy)


def apply(vs,read,write):
    im=Image.open(BytesIO(read(ATLAS))).convert('RGBA')
    if im.size!=(4096,2432):
        raise ValueError('Unexpected urban tram atlas')
    # Original islands at (600,102), (750,102), (968,102). No repacking.
    # Preserve the N and small line directly below the Chinese name.
    im.paste((18,18,21,0),(968,149,1060,178))
    _ink(im,'nh',(86,22),(971,155),'#10131a',cutout=True)

    # Erase only the old white letters within the oval, leaving its rim alone.
    for y in range(157,172):
        for x in range(641,702):
            r,g,b,a=im.getpixel((x,y))
            if r>10 and g>=83 and b>=169:
                im.putpixel((x,y),(8,83,172,a))
    _ink(im,'lj',(64,18),(638,155),'#ffffff',cutout=False)
    im.paste((8,31,62,0),(750,102,950,152))
    _ink(im,'ljbottom',(92,42),(804,106),'#081f3e',cutout=True)
    result=BytesIO()
    im.save(result,format='PNG',compress_level=3)
    write(ATLAS,result.getvalue())
    return 'Photographic letter contours: Nanhai 108, LSRC, Lijiang 105'
