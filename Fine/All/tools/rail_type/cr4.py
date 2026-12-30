# SPDX-License-Identifier: AGPL-3.0-only
"""Remap the Fuxing calligraphy and China Railway lettermark on existing decals.

UV boxes are from the actual OBJ faces in ChinaTrains-Emblems MTR4 1.21.4.
Printed aspect is based on the *physical* decal, not the region on a packed
atlas. Some BF faces project 196×70 pixels over 1529×158 millimetres.
Scale each mask inversely to that stretch; do not use a system typeface.
No new plates cover windows, swinging doors, or guides. Source records
and separated two-tone masks are kept beside this module in cr4_art/.
"""
from pathlib import Path
from io import BytesIO
from PIL import Image

_ART = Path(__file__).resolve().parent / 'cr4_art'
_SHEETS = {
    1: (3552,
        [(x,3146,528,82,1162,182) for x in (12,566,1120,1674)]
        + [(849,2595,196,70,1529,158)],
        [(1888,3429,392,113,1684,484),(2692,3429,476,113,1702,404)]
        + [(x,3429,182,113,348,234) for x in (2296,2494,3184)]),
    2: (3104,
        [(x,2698,528,82,1162,182) for x in (12,566,1120)]
        + [(1152,2100,196,70,1529,158)],
        [(8,2981,476,113,1702,404)]
        + [(x,2981,182,113,348,234) for x in (500,698)]),
    3: (3296,
        [(2119,2269,228,70,2060,366),(956,2272,196,70,1702,404)],
        [(1888,3173,182,113,348,234)]),
}

def _mask(key):
    with Image.open(_ART / (key+'-title.png')) as raw:
        a = raw.convert('RGBA').getchannel('A')
        return a.crop(a.getbbox())

def _replace(im,box,source,lettermark):
    x,y,w,h,mw,mh = box
    base = im.crop((x,y,x+1,y+h)).resize((w,h),Image.Resampling.NEAREST)
    # Keep the whole underlying metallic gradient. Its first pixel column is
    # clean on every measured sticker. Detect unexpected changes to the UV.
    if max(hi-lo for lo,hi in base.getextrema())>12:
        raise ValueError(f'Unexpected decal background at {box}')
    if lettermark:
        ink = '#f5f6f4'
        scale = .91 if mw>1000 else .95
    else:
        ink = '#f7f8fa' if base.getpixel((0,0))[1]<125 else '#14191f'
        scale = .951
    aspect = source.width/source.height
    physical_height = min(mh*scale,mw*.955/aspect)
    sw = round(w*physical_height*aspect/mw)
    sh = round(h*physical_height/mh)
    mark = source.resize((sw,sh),Image.Resampling.LANCZOS)
    left,top = (w-sw)//2,(h-sh)//2
    base.paste(ink,(left,top,left+sw,top+sh),mark)
    im.paste(base,(x,y))

def apply(vs,read,write):
    count = 0
    fx,cr = _mask('fux'),_mask('cr')
    for sheet,(height,titles,marks) in _SHEETS.items():
        path = f'assets/mtr/cnrail/speed{sheet}.png'
        with Image.open(BytesIO(read(path))) as raw:
            if raw.size != (4096,height):
                raise ValueError((path,raw.size))
            im = raw.convert('RGBA')
        for box in titles:
            _replace(im,box,fx,False)
        for box in marks:
            _replace(im,box,cr,True)
        buf=BytesIO()
        im.save(buf,'PNG',compress_level=3)
        write(path,buf.getvalue())
        count += len(titles)+len(marks)
    return {'Fuxing title and CR atlas regions': count}
