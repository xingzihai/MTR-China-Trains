"""Corporate lettering for existing metro side panels. No font rasterizer is used.

Run after metro_side on the master, before producing MTR3. These masks never
include a logo, route number, LED display or extra branded side panel.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
from io import BytesIO
import json
from PIL import Image
ROOT=Path(__file__).resolve().parent

def _render(sheet,row,brands):
    key=row['brand']
    x,y,right,bottom=row['box']
    if not (0<=x<right<=sheet.width and 160<y<bottom<=sheet.height):
        raise ValueError(('lettering outside atlas',key))
    original=sheet.crop(row['box'])
    if sha256(original.tobytes()).hexdigest()!=row['before']:
        raise ValueError(('old lettering mismatch',row['key'],row['atlas']))
    data=(ROOT/'masks'/(key+'.png')).read_bytes()
    if sha256(data).hexdigest()!=brands[key]['sha256']:
        raise ValueError(('wordmark mask changed',key))
    with Image.open(BytesIO(data)) as src:
        mask=src.convert('L')
    w,h=original.size
    bg=original.crop((0,0,1,h))
    if bg.tobytes()!=original.crop((w-1,0,w,h)).tobytes():
        raise ValueError(('not flat at both label boundaries',key))
    patch=bg.resize((w,h),Image.Resampling.NEAREST)
    # One uniform scale for each original wordmark; no synthetic tracking or stretching.
    scale=min((w-6)/mask.width,(h-16)/mask.height)
    size=(round(mask.width*scale),round(mask.height*scale))
    mask=mask.resize(size,Image.Resampling.LANCZOS)
    dx=(w-mask.width)//2;dy=(h-mask.height)//2
    if min(dx,dy)<2:raise ValueError(('invalid gutter',key))
    patch.paste(tuple(row['ink']),(dx,dy,dx+mask.width,dy+mask.height),mask)
    sheet.paste(patch,(x,y))

def apply(vs,read,write):
    spec=json.loads((ROOT/'marks.json').read_text(encoding='utf-8'))
    vehicles={v['id']:v['models'][0] for v in vs if v['id'].startswith('cmetro_')}
    pages=defaultdict(list)
    for row in spec['tiles']:
        if row['name'].isascii():raise ValueError('Not a Chinese name')
        for v in row['vehicles']:
            if vehicles[v]['textureResource']!='mtr:cnmetro/'+row['atlas']:
                raise ValueError(('side panel atlas moved',v))
        pages['assets/mtr/cnmetro/'+row['atlas']].append(row)
    for file,rows in sorted(pages.items()):
        with Image.open(BytesIO(read(file))) as src:sheet=src.convert('RGBA')
        for row in rows:_render(sheet,row,spec['brands'])
        buf=BytesIO()
        sheet.save(buf,'PNG',compress_level=3)
        write(file,buf.getvalue())
    return {'side names':len(spec['brands']),'side plates':len(spec['tiles']),'atlases':len(pages)}
