# SPDX-License-Identifier: AGPL-3.0-only
"""HK Light Rail running numbers. See the two MTR release pages in assets/*.svg."""
from pathlib import Path
from io import BytesIO
from PIL import Image


def apply(vs,read,write):
    # The eight triangles of each number are shared by both sides at both ends.
    # Use the underlying body colour in those locations. The 1133 cab has
    # plain black digits. The MTR oval is further down the side.
    for n,num,x,y,bg,fg in ((5,'1066',589,2370,(212,92,36),'#ffffff'),
                              (6,'1133',2962,2696,(208,209,205),'#121921')):
        path=f'assets/mtr/cnurban/fleet{n}.png'
        with Image.open(BytesIO(read(path))) as sheet:
            if sheet.size!=(4096,2496 if n==5 else 3104):
                raise ValueError(path)
            sheet.paste((*bg,255),(x,y,x+453,y+113))
            with Image.open(Path(__file__).with_name('assets')/(num+'.png')) as m:
                sheet.paste(fg,(x+99,y+8,x+353,y+104),m)
            b=BytesIO()
            sheet.save(b,'PNG',compress_level=3)
            write(path,b.getvalue())
