# SPDX-License-Identifier: AGPL-3.0-only
"""Side stencils on the Precision 1.3 freight fleet, with existing UV islands.

Operating marks: https://www.12306.cn/index/images/logo@2x.png
Container operator: https://www.crexpress.cn/assets/logo-CYkCdRAH.png
The X70 has a blue 40' container already labelled CR Express.
The carrier's blue box was photographed on NX70 5462717. It is cargo
branding, independent of either the wagon or the model of flatcar.
References for placement:
https://commons.wikimedia.org/wiki/File:C70_1618678@MYN_(20150106163052).JPG
https://commons.wikimedia.org/wiki/File:P70_3817696@ZIP_(20150630122602).JPG
https://commons.wikimedia.org/wiki/File:NX70_5462717@SRP_(20231204093715).jpg
https://commons.wikimedia.org/wiki/File:20230324_CRCT_containers_on_X70_5249278_on_Jingguang_Railway.jpg
https://commons.wikimedia.org/wiki/File:20230324_GQ70_6605609_on_Jingguang_Railway.jpg
Shared meshes intentionally omit individual wagon numbers.
"""
import hashlib
import io
from PIL import Image
from detail.identity import typefit
from rail_official import draw as railway
from freight_express import draw as express

SHEET="assets/mtr/cnrail/mainline.png"
BOXES = {
    'c70': ((579,3117,777,3154), 1.04/.27),
    'c70_original_type': ((411,1335,494,1372), .758/.328),
    'p70': ((791,3117,989,3154), 1.01/.216),
    'p70_type': ((219,1614,302,1651), .753/.354),
    'nx70': ((3645,3065,3917,3102), 2.12/.193),
    'x70': ((293,3100,565,3137), 2.12/.193),
    'gq70': ((3645,3116,3917,3153), 1.527/.211),
    'express': ((1703,2516,2347,2577), 11.984*.676/.706),
}
HASHES = {
    'c70': '8e2b66d19410e9d3b21f3872e9e002351ff1ac8dbb519b99d4ffd4a43736c257',
    'c70_original_type': '60be871e689ee1bbcb31dee4f6ac75b4c3628616817e6c0d7cd344b908aa8771',
    'p70': 'b7c7a8c1444251460ddf47571eebf3d4e928850f7ffcee7cf5152b7450b91d38',
    'p70_type': '819d15718da034a75a6f7859f3d55823042804d8644ebe6885b65ceb34504516',
    'nx70': '4321d31296d370bfdd3546e7c7d0ae67607b912c6de74b5b913a2faf70e014ff',
    'x70': '8cc80e839334470e24d857aa33429723ea0ec7aab8a3c94acb1e91fd6acaf299',
    'gq70': '37827c6a68b8fb4dfcf18bbc1c9d967d0f700dcf71dc79cb3f2ff7591d2baf76',
    'express': '8bc48537cad8ede17635a452ec61b507cd7362e75d3586228cae872830374dfe',
}
L = Image.Resampling.LANCZOS


def _type(tile,code,ink,x,y,h):
    """Compact class letters with smaller lowered numerals."""
    w=round(h*(.79 if len(code)==1 else 1.76))
    typefit(tile,(x,y,x+w,y+h),code,ink,'din',.98)
    x+=w+round(h*.055)
    typefit(tile,(x,y+h*.39,x+h*1.01,y+h*1.03),'70',ink,'din',.98)


def _tile(k,aspect,base):
    # Work in the physical proportions of the print; undo UV stretching
    # only at the end. The GQ70 label wraps across four contiguous strips.
    h=256
    w=round(h*aspect)
    # Match the old C70 decal to the exposed iron walls beside it.
    if k in ('c70','c70_original_type'):
        base='#363a3e'
    out=Image.new('RGBA',(w,h),base)
    ink='#1c2022' if k=='gq70' else '#f8f5e4'
    if k=='express':
        logo=express(round(564/86*235))
        out.alpha_composite(logo,((w-logo.width)//2,(h-logo.height)//2))
    elif k=='p70_type':
        _type(out,'P',ink,135,55,145)
    elif k!='c70_original_type':
        stamp=railway(ink,width=199)
        if k=='c70':
            # Pair the class and insignia in the left bay. Blank the old
            # full-size C70 label to avoid repeating it across the ribs.
            _type(out,'C',ink,93,35,184)
            x=654
        elif k=='p70':
            # The class code remains on the adjoining panel.
            x=(w-stamp.width)//2
        elif k=='gq70':
            x=341
            _type(out,'GQ',ink,790,28,195)
        else:
            # Leave clearance for the inspection plate at the right.
            x=770
            _type(out,'NX' if k=='nx70' else 'X',ink,x+271,42,188)
        out.alpha_composite(stamp,(x,(h-stamp.height)//2))
    return out


def paint(path,im):
    if path!=SHEET:
        return
    if im.size!=(4096,4096) or im.mode!='RGBA':
        raise ValueError('Expected Precision cnrail/mainline.png in RGBA')
    for k,(box,aspect) in BOXES.items():
        orig=im.crop(box)
        patch=_tile(k,aspect,orig.getpixel((0,0))).resize(orig.size,L)
        if patch.tobytes()==orig.tobytes():
            continue
        if hashlib.sha256(orig.tobytes()).hexdigest()!=HASHES[k]:
            raise ValueError('Freight label UV or texture changed: '+k)
        im.paste(patch,box[:2])


def apply(vs,read,write):
    with Image.open(io.BytesIO(read(SHEET))) as src:
        im=src.convert('RGBA')
    paint(SHEET,im)
    buf=io.BytesIO()
    im.save(buf,'PNG',compress_level=3)
    write(SHEET,buf.getvalue())
    return {'freight stencils':5,'CR Express containers':1}
