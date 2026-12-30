# SPDX-License-Identifier: AGPL-3.0-only
"""Handwritten Xingguo titles, read from the cab on BOTH sides.
Photo masks: glyph0 from Hubei Daily, glyph1 and glyph2 from The Paper.
https://news.cnhubei.com/a/10001/202208/a3dbb59a660a96252dc6266dd6763aec.jpeg
https://imagepphcloud.thepaper.cn/pph/image/210/496/558.jpg
https://news.cnhubei.com/a/10001/202208/8224d509ec15e0dad01ed49d6dfb8459.jpeg
"""
from PIL import Image
from io import BytesIO
from pathlib import Path

def apply(vs,read,write):
    atlas='assets/mtr/cnurban/fleet7.png'
    obj='assets/mtr/cnurban/red_head.obj'
    raw=read(obj)
    rows=raw.splitlines()
    # Left-facing cab (+X viewed from outside) reads normally. The opposite
    # flank needs reversed order, never mirrored glyphs. Reuse ONLY this car's
    # no-longer-rendered gold nose title UVs 716-719.
    lookup={34:716,35:717,36:718,37:719}
    n=0
    for i,r in enumerate(rows):
        if r.startswith(b'f ') and b'22288/34/1' in r:
            vals=[]
            for t in r.split()[1:]:
                a,b,c=t.split(b'/')
                vals.append(b'/'.join((a,str(lookup[int(b)]).encode(),c)))
            rows[i]=b'f '+b' '.join(vals)
            n+=1
    if n!=2:raise ValueError('Unexpected Xingguo title UV')
    im=Image.open(BytesIO(read(atlas))).convert('RGBA')
    glyphs=[Image.open(Path(__file__).parent/f'assets/glyph{i}.png').convert('L').resize((44,53),Image.Resampling.LANCZOS) for i in range(3)]
    bg=im.getpixel((3836,1186))
    for x,y,letters in [(3835,1185,glyphs),(598,1199,glyphs[::-1])]:
        im.paste(bg,(x-2,y-2,x+198,y+68))
        for k,mask in enumerate(letters):
            im.paste((167,13,41,255),(x+8+k*68,y+6,x+52+k*68,y+59),mask)
    out=BytesIO()
    im.save(out,'PNG',compress_level=1)
    write(atlas,out.getvalue())
    write(obj,b'\n'.join(rows)+b'\n')
    return {'red':'2 directional traced titles'}
