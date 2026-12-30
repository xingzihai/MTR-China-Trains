# SPDX-License-Identifier: AGPL-3.0-only
"""Restore the car numbers from the photographs in assets/SOURCES.md."""
from pathlib import Path
from io import BytesIO
from PIL import Image
ART=Path(__file__).resolve().parent/'assets'

def place(im,box,mask,ink,width,height):
    x,y,r,b=box
    mask=mask.resize((width,height),Image.Resampling.LANCZOS)
    tile=im.crop((x,y,x+1,b)).resize((r-x,b-y))
    tile.paste(Image.new('RGBA',mask.size,ink),((r-x-width)//2,(b-y-height)//2),mask)
    im.paste(tile,(x,y))

def apply(vs,read,write):
    for num in (6,7):
        p=f'assets/mtr/cnurban/fleet{num}.png'
        with Image.open(BytesIO(read(p))) as src:
            im=src.convert('RGBA')
        if num==6:
            with Image.open(ART/'128.png') as pic:
                mask=pic.convert('L')
            ink=(254,201,55,255)
            place(im,(3977,1528,4087,1581),mask,ink,105,47)
            for box,a,b,w in [((4037,398,4071,450),0,11,14),((4036,332,4078,384),16,34,25),((4036,199,4078,252),38,57,26)]:
                place(im,box,mask.crop((a,0,b,29)),ink,w,49)
        else:
            with Image.open(ART/'gm.png') as pic:
                mask=pic.getchannel('A')
            place(im,(991,1102,1081,1153),mask,(244,244,239,255),86,42)
            place(im,(2651,1267,2880,1320),mask,(36,52,67,255),173,47)
        stream=BytesIO()
        im.save(stream,'PNG',compress_level=2)
        write(p,stream.getvalue())
