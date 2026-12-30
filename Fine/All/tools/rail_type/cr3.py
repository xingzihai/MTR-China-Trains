# SPDX-License-Identifier: AGPL-3.0-only
"""CRH3, 5, 6 and 380 Harmony lettering on the nose and full-width side panels.

The shared calligraphic outlines, photographer credit, original URL and
CC BY 4.0 notice are in cr2.py. No system font is used. Retain the original
UV mapping, in particular the separately wrapped B/CL glyphs, the continuous
380A curved shell and white letters on 380D's dark windshield extension.
"""
from hashlib import sha256
from io import BytesIO
from PIL import Image
from .cr2 import harmony

# x, y, tile width, ink width, ink height, glyph (0 means word), RGB,
# digest of the original 66-row print area in the Emblems revision.
_SHEETS = {
    4: (
        (2450,2407,196, 186,54,0,'#1b2530','044284f4de7d2e99'), # 3C nose
        (2882,2371,196, 188,59,0,'#f6f7ee','2945f6700580e4ec'), # 3C side
        (2062,2414,196, 188,56,0,'#172435','aea0ee6bf8f63a3f'), # 5A nose
        (2660,2407,196, 188,59,0,'#233e5c','deaaab063360e4f4'), # 5A side
        (   7,2439,196, 112,62,0,'#243946','70ce114feb992310'), # 6A shoulder
        ( 757,2366,262, 242,55,0,'#192838','88df4fb8a0887da6'), # 380A nose
        ( 427,2441,196, 188,59,0,'#f6f7ee','90d2f0ed6b4203b6'), # 380A side
    ),
    5: (
        (2243, 591,68,  64,60,1,'#26394a','5be93f21ef38940d'), # 380B
        (3989,1120,68,  64,60,2,'#26394a','8386c1b3c4a489c2'),
        (2783,1127,68,  64,60,3,'#26394a','40fe614d5be7067d'),
        (3989,1200,68,  64,59,1,'#17222d','2d4f9f8470af4106'), # 380CL
        (2783,1207,68,  64,59,2,'#17222d','0f87537ac3899db4'),
        (1675,1308,68,  64,59,3,'#17222d','b1d0f7c1bb90f59c'),
        (3079,1975,225, 214,58,0,'#fafbfa','59f5d8c2c31d43ac'), # 380D nose
        ( 705,1978,196, 188,59,0,'#f6f7ee','2945f6700580e4ec'), # B/CL/D sides
    )
}

def _stamp(im, spec, masks):
    x,y,w,mw,mh,letter,ink,digest = spec
    tile = im.crop((x,y,x+w,y+66))
    if sha256(tile.tobytes()).hexdigest()[:16] != digest:
        raise ValueError('Unexpected Harmony decal at %d,%d' % (x,y))
    # The leftmost column of each decal is unprinted enamel. Carry the
    # vertical gradient through the replacement, including the clear edges.
    base = tile.crop((0,0,1,66)).resize(tile.size,Image.Resampling.NEAREST)
    mark = masks[letter].resize((mw,mh),Image.Resampling.LANCZOS)
    left,top = (w-mw)//2,(66-mh)//2
    base.paste(ink,(left,top,left+mw,top+mh),mark)
    im.paste(base,(x,y))

def apply(vs,read,write):
    alpha = harmony((1252,278),'#ffffff').getchannel('A')
    masks = [alpha]+[alpha.crop((2*x,0,2*x+356,278)) for x in (0,223,448)]
    for sheet,regions in _SHEETS.items():
        path = f'assets/mtr/cnrail/speed{sheet}.png'
        with Image.open(BytesIO(read(path))) as raw:
            im = raw.convert('RGBA')
        for region in regions:
            _stamp(im, region, masks)
        buf = BytesIO()
        im.save(buf,'PNG',compress_level=3)
        write(path,buf.getvalue())
    return {'CRH3/5/6 and 380 Harmony print areas':sum(map(len,_SHEETS.values()))}
