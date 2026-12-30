# SPDX-License-Identifier: AGPL-3.0-only
"""Photographic numeral masks; the SVG sources include the photo links.

Fixed serials are placed only on the existing UVs, with original surfaces
and colour pairs sampled from the current version of the livery. Runtime
destination and station displays are not baked into this atlas.
"""
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

ASSETS = Path(__file__).resolve().parent/'assets'

# x, y, width, height, profile, original enamel colour
_SERIALS=(
    (879,2113,244,53,'crt020281',(243,245,239)),
    (3033,2113,244,53,'crt030121',(243,245,239)),
    (263,2121,124,53,'hongkong120',(252,249,230)),
    (401,2121,124,53,'hongkong120',(252,249,230)),
    (3220,513,34,52,'pillar1',(252,249,230)),
    (2606,467,42,52,'pillar2',(252,249,230)),
    (3220,446,42,53,'pillar0',(252,249,230)),
    (1499,2116,164,53,'optics0101',(198,208,218)),
)


def apply(vs,read,write):
    path='assets/mtr/cnurban/fleet1.png'
    atlas=Image.open(BytesIO(read(path))).convert('RGBA')
    for x,y,w,h,profile,colour in _SERIALS:
        tile=np.array(atlas.crop((x,y,x+w,y+h)),dtype=float)
        if not (np.sum(np.all(tile[:,:,:3]==colour,axis=2))>100):
            raise ValueError('Unexpected number UV '+profile)
        # Plate backgrounds run horizontally. Keep the vertical variation
        # and eliminate the old glyphs using the uncovered margins.
        left=tile[:,0:1]
        right=tile[:,-1:]
        weights=np.linspace(0,1,w)[None,:,None]
        cover=Image.fromarray(np.rint(left*(1-weights)+right*weights).astype('uint8'))
        with Image.open(ASSETS/(profile+'.png')) as mask:
            glyph=mask.resize((w,h),Image.Resampling.LANCZOS)
        cover.paste((*colour,255),(0,0,w,h),glyph)
        atlas.paste(cover,(x,y))
    out=BytesIO()
    atlas.save(out,format='PNG',compress_level=4)
    write(path,out.getvalue())
    return 'cq2, cq3, hkt, whsky: 8 original numeral UVs'
