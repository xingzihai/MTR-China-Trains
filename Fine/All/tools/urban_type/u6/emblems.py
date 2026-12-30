# SPDX-License-Identifier: AGPL-3.0-only
"""Letterforms reconstructed from photo outlines. No system fonts at build time."""
from io import BytesIO
from pathlib import Path
from PIL import Image

def apply(vs,read,write):
    folder=Path(__file__).with_name('assets')
    for n,h in ((5,2496),(6,3104)):
        path='assets/mtr/cnurban/fleet%d.png'%n
        with Image.open(BytesIO(read(path))) as im:
            if im.size!=(4096,h):raise ValueError('unexpected atlas '+path)
            im.load()
            def ink(name,x,y,col):
                with Image.open(folder/(name+'.png')) as mask:
                    im.paste(col,(x,96+y,x+mask.width,96+y+mask.height),mask)
            def field(x,y,X,Y,bg):
                im.paste(bg,(x,y+96,X,Y+96))
            if n==5:
                # Reuse only the original QT003 label and the two ivory side rectangles.
                field(1980,12,2158,82,'#de8032')
                ink('qt003',1998,26,'#40251c')
                field(2172,2,2301,94,'#eeefed')
                ink('left',2176,6,'#182223')
                ink('right',2176,54,'#182223')
            else:
                field(1146,8,1307,89,'#152224')
                ink('g54',1161,12,'#ff8456')
                field(1344,6,1651,41,'#174033')
                ink('tour_header',1354,8,'#ea945e')
                field(1344,41,1651,92,'#174033')
                ink('tour',1352,44,'#e5efdd')
            out=BytesIO()
            im.save(out,'PNG',compress_level=3)
            write(path,out.getvalue())
    return 'cc54 handwritten lettering, QT003 narrow number, G54 route and tourism lettering'
