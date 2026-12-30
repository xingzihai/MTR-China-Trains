# SPDX-License-Identifier: AGPL-3.0-only
"""CRH letters on the existing wing emblems, in their original UV islands.

The C aperture, R spur, leg and H crossbar are manually measured on CRH5A-5057
and checked against CRH6A-0616. Horizontal spacing compensates for the
separate left/right side projections of CRH1A and CRH2. No font is used.
https://commons.wikimedia.org/wiki/File:CRH5A-5057%40BJX_%2820150504070534%29.JPG
https://commons.wikimedia.org/wiki/File:Platform_3%2C_Zhuhai_Railway_Station_20260109.jpg
https://www.3wen.com/userfiles/files/11h.jpg
"""
from hashlib import sha256
from io import BytesIO
import cairosvg
from PIL import Image

_MARK=b'''<svg xmlns="http://www.w3.org/2000/svg" width="186" height="74" viewBox="0 0 186 74">
<path fill-rule="evenodd" d="M52 3 L52 18 C46 16 41 15 35 15 C23 15 18 24 18 37 C18 51 24 59 36 59 C43 59 49 58 54 56 L53 72 C47 73 40 74 33 74 C11 74 0 60 0 37 C0 14 12 0 35 0 C40 0 47 1 52 3 Z
M64 2 H92 C109 2 116 9 116 23 C116 34 111 39 104 41 C110 44 113 50 116 57 L122 72 H103 L96 54 C94 48 92 45 87 45 H85 V72 H68 V15 H65 Z
M85 16 H91 C97 16 100 18 100 23.5 C100 29.5 97 31.5 91 31.5 H85 Z
M133 2 H150 V28 H169 V2 H186 V72 H169 V44 H150 V72 H133 Z"/></svg>'''
_PLAN=(
    (3, (2086, 3173, 2357, 3286), 125, 263, 75, '83306a4023fb37bb4f6a'),
    (3, (2373, 3173, 2555, 3286), 93, 173, 32, '7dcc36dcb9a16d01a390'),
    (3, (2571, 3173, 2815, 3286), 115, 236, 62, '2c37f1730ae1a835e4a2'),
    (3, (2831, 3173, 3013, 3286), 93, 173, 32, '8295fbb7b738dabfdda8'),
    (3, (3029, 3173, 3295, 3286), 123, 258, 61, 'b28072a24d710e72f1f0'),
    (3, (3311, 3173, 3493, 3286), 93, 173, 32, '5e844d9b5f687a9473e2'),
    (3, (3509, 3173, 3745, 3286), 112, 228, 47, '67df673519649be0a59c'),
    (4, (948, 3045, 1184, 3158), 112, 228, 47, 'b1969170a91143e1547f'),
    (4, (1200, 3045, 1466, 3158), 123, 258, 60, 'b28072a24d710e72f1f0'),
    (4, (1482, 3045, 1664, 3158), 93, 173, 32, '8295fbb7b738dabfdda8'),
    (4, (1680, 3045, 1862, 3158), 93, 173, 32, 'de34630fe81401148a7d'),
    (4, (1878, 3045, 2148, 3158), 106, 261, 62, 'de1a09e88fe1c058b16d'),
    (4, (2164, 3045, 2346, 3158), 93, 173, 32, '2375a76422a1c5bf9ca0'),
    (4, (2362, 3045, 2622, 3158), 121, 252, 54, '2ff6b5e24865ea050f6c'),
    (4, (2638, 3045, 2820, 3158), 93, 173, 32, 'cb4c478b9c1ae49763e8'),
    (5, (8, 2533, 190, 2646), 93, 173, 32, 'de34630fe81401148a7d'),
)

def apply(vs, read, write):
    art=Image.open(BytesIO(cairosvg.svg2png(bytestring=_MARK,scale=8))).getchannel('A')
    for sheet in (3,4,5):
        path='assets/mtr/cnrail/speed%d.png'%sheet
        image=Image.open(BytesIO(read(path))).convert('RGBA')
        for page,box,start,end,height,pin in _PLAN:
            if page!=sheet:continue
            tile=image.crop(box)
            if sha256(tile.tobytes()).hexdigest()[:20]!=pin:
                raise ValueError('Unexpected CRH wordmark in '+path+' at '+str(box))
            mid=tile.height//2
            ink='#142138' if tile.getpixel((0,mid))[0]>120 else '#f6f8fa'
            # The existing wing graphic and all four bleed edges stay untouched.
            blank=tile.crop((0,0,1,tile.height)).resize((tile.width-start+2,tile.height))
            y=(tile.height-height)//2
            mask=art.resize((end-start,height),Image.Resampling.LANCZOS)
            blank.paste(ink,(2,y,end-start+2,y+height),mask)
            image.paste(blank,(box[0]+start-2,box[1]))
        buf=BytesIO()
        image.save(buf,'PNG',compress_level=2)
        write(path,buf.getvalue())
    return {'CRH wing lettering':len(_PLAN),'sheets':3}
