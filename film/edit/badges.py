# SPDX-License-Identifier: AGPL-3.0-only
"""Generate the position and chart badges on a 1920 x 1080 BT.709 frame.
Ranking always uses the complete list, including in shorter highlights.
The existing speed and station stay with their original 24-frame shot.
"""
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SCALE = 3
CHINESE = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
NUMBERS = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-BoldOblique.ttf'


def ranking(rows):
    speeds = [int(r['speed_kmh']) for r in rows]
    return {v: 1 + sum(s > v for s in speeds) for v in set(speeds)}


@lru_cache(maxsize=10)
def font(size, cn=False):
    return ImageFont.truetype(CHINESE if cn else NUMBERS, size*SCALE, index=2 if cn else 0)


def layers(r, count):
    pos, place, speed = (int(r[k]) for k in ('beat', 'rank', 'speed_kmh'))
    accent = ('#56F6FF' if speed < 100 else '#E2FF74' if speed < 200 else
              '#FFB447' if speed < 310 else '#FF754D')
    s = SCALE
    for x,y,w,h in [(56,810,276,64),(66,114,274,62)]:
        im = Image.new('RGBA',(w*s,h*s))
        d = ImageDraw.Draw(im)

        def bar(x0,y0,width,height,slant,color):
            a,b,c,e = x0, y0, x0+width, y0+height
            d.polygon([(round(u*s),round(v*s)) for u,v in
                       [(a+slant,b),(c+slant,b),(c,e),(a,e)]],fill=color)

        def label(x0,y0,word,size,fill='#F7FAFF',cn=False):
            d.text((x0*s,y0*s),word,fill=fill,font=font(size,cn),anchor='mm')

        if y==810:
            bar(2,4,257,57,13,'#030D1B')
            bar(3,5,5,55,13,accent)
            for j in range(4):
                bar(21+18*j,37,14,6,2,accent if j==(pos-1)%4 else '#4E6277')
            label(138,33,f'{pos:03}',34)
            label(214,34,'/ '+str(count),21,'#CCD7E5')
        else:
            bar(3,5,234,50,12,'#031222E6')
            bar(3,5,6,50,12,accent)
            label(72,29,'速度榜',26,'#FAFDFF',True)
            bar(124,17,2,26,6,'#64798A')
            label(183,30,'#'+str(place),32,accent)
        yield x,y,im.resize((w,h),Image.Resampling.LANCZOS)


def patches(r, count):
    """Return subsampled, limited-range, straight-alpha BT.709 patches."""
    for x,y,im in layers(r,count):
        src=np.asarray(im,dtype=np.float32)
        rgb,alpha=src[:,:,:3],src[:,:,3]/255
        luma=rgb@np.array([.2126,.7152,.0722],dtype='f')
        def half(z):
            return z.reshape(z.shape[0]//2,2,z.shape[1]//2,2).mean(axis=(1,3))
        for j,values in enumerate((16+219/255*luma,128+(112/(255*.9278))*(rgb[:,:,2]-luma),
                                    128+(112/(255*.7874))*(rgb[:,:,0]-luma))):
            a=alpha if not j else half(alpha)
            b=alpha*values if not j else half(alpha*values)
            yield j,x>>bool(j),y>>bool(j),1-a,b+.5


def apply(planes, masks):
    for j,x,y,a,b in masks:
        sub=planes[j][y:y+a.shape[0],x:x+a.shape[1]]
        sub[:]=a*sub+b
