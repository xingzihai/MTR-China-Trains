# SPDX-License-Identifier: AGPL-3.0-only
"""Rebuild authored glyph masks from calibrated SVG tracings, no fonts required."""
from pathlib import Path
from io import BytesIO
from PIL import Image
import cairosvg
root=Path(__file__).parent
def read(name):
    return Image.open(BytesIO(cairosvg.svg2png(url=str(root/(name+'.svg')),scale=3))).getchannel('A')
def save(im,name,w,h):
    im.resize((w,h),Image.Resampling.LANCZOS).save(root/(name+'.png'))
def make():
    a=read('changchun')
    save(a.crop((0,0,2400,600)),'left',120,35)
    save(a.crop((0,600,2400,1200)),'right',120,35)
    save(read('qt003'),'qt003',139,43)
    save(read('tour'),'tour',286,42)
    save(read('tour_header'),'tour_header',284,32)
    save(read('g54'),'g54',129,71)
if __name__=='__main__':make()
