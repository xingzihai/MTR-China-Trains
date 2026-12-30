# SPDX-License-Identifier: AGPL-3.0-only
"""Cab lettering traced from vehicle photographs. See embedded SVG metadata.
The packaged RGBA masks are rasterizations of these paths, never system fonts.
"""
from pathlib import Path
from io import BytesIO
from PIL import Image

ART = Path(__file__).with_name('assets')
# Existing isolated islands only. Keep the left-hand Optics Valley emblem.
PATCHES = {4: {'wht': ((184,2242,637,2355), (189,2259,614,2339))},
           5: {'sy': ((2273,1601,2397,1654), (2276,1603,2394,1652)),
               'szu1': ((1748,1599,1912,1652), (1762,1601,1898,1650)),
               'szu2': ((1369,1601,1533,1654), (1385,1603,1517,1652))}}


def apply(vs, read, write):
    for page, patches in PATCHES.items():
        path = 'assets/mtr/cnurban/fleet%d.png' % page
        with Image.open(BytesIO(read(path))) as src:
            im = src.convert('RGBA')
        if im.size != (4096,2368 if page == 4 else 2496):
            raise ValueError(path)
        for k,(clear,box) in patches.items():
            with Image.open(ART/(k+'.png')) as glyphs:
                ink = glyphs.convert('RGBA').resize((box[2]-box[0],box[3]-box[1]), Image.Resampling.LANCZOS)
            im.paste((0,0,0,0),clear)
            im.paste(ink,box)
        out = BytesIO()
        im.save(out,'PNG',compress_level=3)
        write(path,out.getvalue())
        im.close()
    return 'Optics Valley bilingual lettering, Shenyang 001, Suzhou 0106 and 0206'
