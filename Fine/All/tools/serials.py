"""Stencil shared car classes and container types on the Fidelity atlas.

The same OBJ can occupy multiple slots in one consist. MTR 4.1.0-beta.2
has no car-index DisplayType (DEPARTURE_INDEX belongs to the whole train).
Never bake an individual serial, check digit or imaginary allocation into
these shared meshes. MTR 3 copies this atlas verbatim.

References for classification and size codes:
https://www.thepaper.cn/newsDetail_forward_26489239
https://www.bic-code.org/size-type-code/
"""
# SPDX-License-Identifier: AGPL-3.0-only
from PIL import Image
from detail.identity import typefit, L


SHEET = 'assets/mtr/cnrail/mainline.png'

# Measured from expanded OBJ face UVs. One island can serve two sides and
# multiple vehicles. Keep all body colours, unused margins and UVs untouched.
# The subscript identifies the series, independent of the vehicle number.
COACH = {
    'YZ': ('硬座车', ((7,2766,523,2819), (3554,2797,4068,2850), (2666,2864,3174,2917))),
    'RZ': ('软座车', ((556,2765,1074,2818), (3025,2797,3540,2850), (2142,2864,2652,2917))),
    'YW': ('硬卧车', ((3096,2663,3634,2716), (869,2698,1404,2751), (1418,2731,1948,2784))),
    'RW': ('软卧车', ((2542,2663,3082,2716), (1463,2664,2000,2717), (2542,2730,3074,2783))),
    'CA': ('餐车', ((1962,2734,2481,2787), (2495,2797,3011,2850), (537,2832,1048,2885))),
    'XL': ('行李车', ((1088,2798,1601,2851), (7,2833,517,2886), (1062,2865,1567,2918))),
}
EXTRA = (
    ((1615,2801,2128,2854), 'YZ','25B','硬座车'),
    ((7,2699,542,2752),     'YW','25B','硬卧车'),
    ((3188,2864,3696,2917), 'YZ','25T','高原硬座'),
    ((3088,2730,3620,2783), 'RW','25T','高原软卧'),
)
# C70 and P70 already have tare, volume and length tables by the side
# stencils. Keep those. The cylindrical GQ70 uses four consecutive UV bands.
FREIGHT = (
    ((579,3117,777,3154), 1.04/.27, '', '通用敞车'),
    ((791,3117,989,3154), 1.01/.216, '', '通用棚车'),
    ((3073,3065,3345,3102), 1.18/.17, 'C70', '载重 70 t'),
    ((3359,3065,3631,3102), 1.383/.18, 'P70', '载重 70 t'),
    ((3645,3065,3917,3102), 2.12/.193, 'NX70', '共用平车'),
    ((293,3100,565,3137), 2.12/.193, 'X70', '集装箱专用平车'),
    ((3645,3116,3917,3153), 1.527/.211, 'GQ70', '轻油罐车'),
)
# Keep the existing MAX GROSS tables, original size/type code beneath each
# side stencil and the large branding on the corrugated shell. The two 20'
# containers each have a separate door and side marking on different paint.
CONTAINER = (
    ((730,3066,1002,3103), (1016,3066,1288,3103), "20' GP", '6 058 mm', '22G1'),
    ((1302,3069,1574,3106), (7,3100,279,3137), "20' GP", '6 058 mm', '22G1'),
    ((3073,3116,3345,3153), (3359,3116,3631,3153), "40' GP", '12 192 mm', '42G1'),
)


def _layout():
    for code,(name,boxes) in COACH.items():
        for letter,box in zip('GKT',boxes):
            yield box, (1.58/.155 if code=='YZ' and letter=='G' else 1.65/.164), code,'25'+letter,name
    for box,code,series,name in EXTRA:
        yield box, 1.742/.192, code,series,name
    for box,aspect,code,name in FREIGHT:
        yield box, aspect, code,'',name
    for side,end,code,length,iso in CONTAINER:
        yield side, .912/.129, code,'',length
        yield end, .515/.13, '','',iso


def paint(path,im):
    if path != SHEET:
        return
    if im.size != (4096,4096):
        raise ValueError('Unexpected cnrail mainline atlas dimensions')
    for box,aspect,code,series,text in _layout():
        src=im.crop(box)
        bg=src.getpixel((0,0))
        # Preserve the original paint, excluding any resampling fringes.
        if series:
            ink=('#fff2cd' if text.startswith('高原') or series=='25B' else
                 '#314962' if series=='25T' else '#ece3c7')
        else:
            ink='#1b1e21' if code=='GQ70' else '#f7f4de'
        if not any(sum(abs(a-b) for a,b in zip(c,bg))>=180
                   for _,c in src.getcolors(src.width*src.height)):
            raise ValueError('Missing stencil at '+str(box))
        # Work in physical aspect first. Door-end tiles are much wider on
        # the atlas than they are on the container, the reverse of flatcars.
        w=round(144*aspect)
        tile=Image.new(im.mode,(w,144),bg)
        if series:
            typefit(tile,(w*.054,9,w*.236,135),code,ink,'din',1.13)
            typefit(tile,(w*.239,51,w*.432,135),series,ink,'din',1.18)
            typefit(tile,(w*.472,16,w*.958,131),' '.join(text),ink,'sc',1.16)
        elif code:
            split=.403 if text.isascii() else .342 if len(text)>4 else .408
            typefit(tile,(w*.014,10,w*split,133),code,ink,'din',1.08)
            typefit(tile,(w*(split+.043),15,w*.977,130),text,ink,
                    'din' if text.isascii() else 'sc',1.2)
        else:
            typefit(tile,(w*.032,12,w*.968,132),text,ink,
                    'din' if text.isascii() else 'sc',1.07)
        im.paste(tile.resize(src.size,L),box)
