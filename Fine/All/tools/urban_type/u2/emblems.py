"""Transfer six photo-derived stencils into the existing cab UV islands.

The calibration data and source photo URLs are in assets/SOURCES.md.
Only the ink is transferred. In particular, the windshield reflection and
daylight on the real vehicles are not baked into the MTR lighting.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
from io import BytesIO
from PIL import Image

SLOTS=(
    ('bs1-title', (740,1767,901,1834), '#f4f6f3', '#273039',14,2),
    ('bs1-linglong', (641,1767,730,1834), '#fffcf7','#252d35',4,4),
    ('dlold-3001', (3885,2034,3974,2087), '#f6fcff','#205d40',3,5),
    ('dlold-201', (1654,2050,1778,2103),'#a31f35','#e7eaf3',14,5),
    ('dlold-route', (3992,2044,4037,2077),'#9a3417','#f4d656',1,2),
    ('sjt-stock', (3266,1878,3402,1943),'#fcfcf5','#22282e',13,3),
)


def apply(vs,read,write):
    name='assets/mtr/cnurban/fleet2.png'
    atlas=Image.open(BytesIO(read(name))).convert('RGBA')
    if atlas.size!=(4096,2976):raise ValueError('Urban type: unexpected atlas size')
    root=Path(__file__).with_name('assets')
    for tag,box,ink,ground,px,py in SLOTS:
        x,y,X,Y=box
        shape=(X-x-2*px,Y-y-2*py)
        mask=Image.open(root/(tag+'.png')).convert('L').resize(shape,Image.Resampling.LANCZOS)
        atlas.paste(ground,box)
        atlas.paste(ink,(x+px,y+py,X-px,Y-py),mask)
    buf=BytesIO()
    atlas.save(buf,'PNG',compress_level=3)
    write(name,buf.getvalue())
    return tuple(record[0] for record in SLOTS)
