"""Restore operator emblems on the existing side inscriptions of the metro fleet.

Run on the v1.3.0 MTR 4 master, after beijing_badges and nose_restoration,
before deriving MTR 3. Only the artwork to the left of a label is repainted.
The manifest records the original exact RGBA checksums, the relevant mesh IDs
and a source for each mark. Do not assume a side mark uses the cab artwork.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from PIL import Image
import obj_side
import xiamen_side

BASE=Path(__file__).resolve().with_name('metro_side_marks')

def _paint(im,rec,meta):
    k=rec['symbol']
    x,y,r,b=rec['bounds']
    if not (0<=x<r<rec['label_x']<=im.width and 160<=y<b<=im.height):
        raise ValueError(('side area outside safe bounds',k))
    original=im.crop((x,y,r,b))
    if sha256(original.tobytes()).hexdigest()!=rec['before']:
        raise ValueError(('unexpected side panel or duplicate application',k,rec['atlas']))
    raw=(BASE/(k+'.png')).read_bytes()
    if sha256(raw).hexdigest()!=meta[k]['sha256']:
        raise ValueError(('changed emblem master',k))
    with Image.open(BytesIO(raw)) as source:
        symbol=source.convert('RGBA')
    # Restore the exact underlying paint independently on each scanline.
    background=original.crop((0,0,1,b-y))
    if background.tobytes()!=original.crop((r-x-1,0,r-x,b-y)).tobytes():
        raise ValueError(('background is not uniform across the mark',k))
    patch=background.resize(original.size,Image.Resampling.NEAREST)
    dx,dy,w,h=rec['dst']
    if dx<3 or dy<3 or dx+w>r-x-3 or dy+h>b-y-3:
        raise ValueError(('no gutter',k))
    patch.alpha_composite(symbol.resize((w,h),Image.Resampling.LANCZOS),(dx,dy))
    im.paste(patch,(x,y))

def apply(vs,read,write):
    spec=json.loads((BASE/'manifest.json').read_text(encoding='utf-8'))
    vehicles={v['id']:v['models'][0] for v in vs if v['id'].startswith('cmetro_')}
    sheets=defaultdict(list)
    for rec in spec['tiles']:
        atlas=rec['atlas']
        if not rec['side_faces'] or rec['label'] in ('METRO','KRTC'):
            raise ValueError(('unexpected cab label',rec))
        for key in rec['ids']:
            if vehicles[key]['textureResource']!='mtr:cnmetro/'+atlas:
                raise ValueError(('wrong atlas',key,atlas))
        sheets['assets/mtr/cnmetro/'+atlas].append(rec)
    for name,rows in sorted(sheets.items()):
        with Image.open(BytesIO(read(name))) as source:im=source.convert('RGBA')
        for rec in rows:_paint(im,rec,spec['art'])
        stream=BytesIO()
        im.save(stream,'PNG',compress_level=3)
        write(name,stream.getvalue())
    result={'metro side tiles':len(spec['tiles']),'side atlases':len(sheets)}
    result['cab sides']=obj_side.apply(vs,read,write)
    result["Xiamen"]=xiamen_side.apply(vs,read,write)
    return result
