# SPDX-License-Identifier: AGPL-3.0-only
"""Reproduce the physical side stencil for eight photographed variants.

Exact UV and checksum anchors refer to the 1.21.4 Emblems mainline sheet.
In particular, never scale the whole side patch: the small freight marks
share it with the railway emblem traced separately from the 12306 header.
Reference photographs are listed with the respective hand-built outlines.
"""
import hashlib
import io
from PIL import Image
from .freight_arts import beam,cp,gq,qz,seat

SHEET='assets/mtr/cnrail/mainline.png'
_ISLANDS={
    '25t': ((2666, 2864, 3174, 2917),
        'a60136f42fac3648f1d80bea4dc561c0e04ff2e2c944ce41a8a43b85fcfcab38'),
    '25b': ((1615, 2801, 2128, 2854),
        '82d0e41b9cb815fe2e3b7c930dd2b1e3dd84be126dd7df75935aa3e5f1dc240d'),
    'qz25t': ((3088, 2730, 3620, 2783),
        'fe63630e1906549e5daaa41f8636354f9ea0fbd77624ef44512675f48e53a618'),
    'c70': ((579, 3117, 777, 3154),
        'fdddadfc9ea3b8847f97d1d683f0bb0f4482432c7d4cbf46d0b0b6ea613d77b8'),
    'p70': ((219, 1614, 302, 1651),
        'c9d649bc32864dc15a6f3f35e4b3ee91e659601098ba8c04562d58ec80b6f46d'),
    'nx70': ((3645, 3065, 3917, 3102),
        '3fa56fee203accc77aa86d3215be101947172e7ba5cca8b81e5b3e3bbf05fd87'),
    'x70': ((293, 3100, 565, 3137),
        '41f10f6eb3d71772fb1289ac73a8f9a969ce9114745294df586f7c719a43aad4'),
    'gq70': ((3645, 3116, 3917, 3153),
        '74184e64e00adf27497277437b6f13ae7a2dec901e74f59f06374be0dd0bc759'),
}
# Each span below is a type stencil only. The last column is the physical
# width per texture pixel divided by the height per texture pixel.
_SPAN={
    '25t': (0,240,44,1.65/.164*53/508),
    '25b': (0,240,44,1.742/.192*53/513),
    'qz25t':(0,240,44,1.742/.192*53/532),
    'c70': (0,110,26,1.04/.27*37/198),
    'p70': (0,83,21,.753/.354*37/83),
    'nx70':(97,159,28,2.12/.193*37/272),
    'x70': (97,141,28,2.12/.193*37/272),
    'gq70':(102,210,29,1.527/.211*37/272),
}


def _draw(k,ink):
    if k in ('25t','x70','nx70'):
        return beam.draw(k,ink,220)
    if k in ('c70','p70'):
        return cp.draw(k.upper(),ink,220)
    return {'25b':seat,'qz25t':qz,'gq70':gq}[k].draw(ink,220)


def _label(orig,k):
    x0,x1,h,stretch=_SPAN[k]
    base=orig.getpixel((0,0))
    ink={'25t':'#1a3550','25b':'#fff2cd','qz25t':'#f7ca25',
         'gq70':'#1c2022'}.get(k,'#f8f5e4')
    patch=orig.copy()

    def stamp(art,a,b):
        w=round(art.width*h/art.height/stretch)
        if w>b-a-4:
            raise ValueError('Stencil wider than verified UV:'+k)
        patch.paste(base,(a,0,b,orig.height))
        art=art.resize((w,h),Image.Resampling.LANCZOS)
        patch.alpha_composite(art,((a+b-w)//2,(orig.height-h)//2))

    stamp(_draw(k,ink),x0,x1)
    if k=='qz25t':
        stamp(qz.kind(ink,220),x1,orig.width)
    elif k=='25b':
        stamp(seat.kind(ink,220),x1,orig.width)
    return patch


def apply(vs,read,write):
    with Image.open(io.BytesIO(read(SHEET))) as src:
        im=src.convert('RGBA')
    if im.size!=(4096,4096):
        raise ValueError('Expected Emblems 4096 px railway atlas')
    for k,(box,digest) in _ISLANDS.items():
        orig=im.crop(box)
        patch=_label(orig,k)
        if patch.tobytes()==orig.tobytes():
            continue
        if hashlib.sha256(orig.tobytes()).hexdigest()!=digest:
            raise ValueError('Unexpected Emblems lettering: '+k)
        im.paste(patch,box[:2])
    data=io.BytesIO()
    im.save(data,'PNG',compress_level=3)
    write(SHEET,data.getvalue())
    return {'railway wagon and coach stencil islands':len(_ISLANDS)}
