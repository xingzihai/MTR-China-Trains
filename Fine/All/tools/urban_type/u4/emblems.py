# SPDX-License-Identifier: AGPL-3.0-only
"""Hand-traced front fleet numbers, using only the previous four number UVs."""
from pathlib import Path
from io import BytesIO
from PIL import Image

ASSETS = Path(__file__).resolve().parent/'assets'
NUMBERS = {
    'fleet3': {'jx': (1550,104,140,63,'#180e0b','#cbb77f')},
    'fleet4': {'dl202':(729,104,189,38,'#a73342','#dce2e3'),
               'ts':(729,150,78,34,'#f9f7ea','#ba8c43'),
               'teda':(815,150,82,34,'#30291f','#cbb176')}
}


def apply(vs,read,write):
    ids = {v['id']:v['models'][0] for v in vs}
    result = {}
    for atlas,items in NUMBERS.items():
        path = 'assets/mtr/cnurban/'+atlas+'.png'
        page = Image.open(BytesIO(read(path))).convert('RGBA')
        for key,(x,y,w,h,fg,bg) in items.items():
            assert ids['curban_'+key+'_head']['textureResource'] == 'mtr:cnurban/'+atlas+'.png'
            tile = Image.new('RGBA',(w,h),bg)
            if page.getpixel((x,y)) != tile.getpixel((0,0)):
                raise ValueError('Unexpected number plate backing '+key)
            with Image.open(ASSETS/(key+'.png')) as mask:
                u = (w-mask.width)//2
                v = (h-mask.height)//2
                assert u >= 1 and v >= 1
                tile.paste(fg,(u,v,u+mask.width,v+mask.height),mask)
            page.paste(tile,(x,y))
            result[key] = (x,y,w,h)
        buf = BytesIO()
        page.save(buf,format='PNG',compress_level=4)
        write(path,buf.getvalue())
    return result
