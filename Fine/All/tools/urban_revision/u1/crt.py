# SPDX-License-Identifier: AGPL-3.0-only
"""Traced monorail-only CRT marks. Do not reuse on the metro fleet.
020286 https://images.klwong.dev/trains/crt/qkz9-001.jpeg
020601 https://images.klwong.dev/trains/crt/ccd-004.jpeg
030121 https://2427junction.com/62j-1c301.jpg
030701 https://images.klwong.dev/trains/crt/ccd-009.jpeg
The round-cornered rectangular numeral touches both edges. The lower leg
of R slopes to the right on the monorails. The enclosing enamel ellipse
and its lighting, fairing and car-specific number remain on their own UVs.
"""
from io import BytesIO

import numpy as np
from PIL import Image,ImageDraw

# Hand trace in the 174:44 photogram crop rescaled 6x. The inner white
# stroke of C and the narrow white separations follow the blue 020286
# front, cross-checked against the green 020601 view.
_C=((0,262),(103,0),(318,0),(278,95),(192,95),(182,120),(219,120),
    (258,262),(0,262))
_CUT=((49,222),(132,37),(238,37),(227,62),(170,62),(127,155),
      (185,155),(202,222))
_R=((246,120),(298,120),(345,0),(470,0),(424,122),(352,122),
    (393,262),(285,262))
_T=((409,262),(511,0),(729,0),(679,122),(604,122),(548,262))
_NUM=((775,0),(1044,0),(1044,262),(775,262))
_TWO=((827,97),(824,38,858,0,903,0),(948,0,981,27,981,80),
      (981,117,967,133,926,168),(901,189,883,202,878,224),
      (990,224),(990,262),(826,262),(826,217,846,186,890,147),
      (928,115,940,99,940,77),(940,49,927,35,904,35),
      (881,35,869,51,869,97))
_THREE=((825,73),(830,26,864,0,908,0),(952,0,984,25,984,68),
        (984,94,973,111,950,123),(976,132,992,157,992,184),
        (992,230,958,262,906,262),(858,262,829,239,820,192),
        (861,184),(868,210,882,227,908,227),
        (932,227,950,209,950,183),(950,158,932,142,906,142),
        (882,144),(882,107),(904,107),(929,107,943,94,943,71),
        (943,52,930,35,908,35),(883,35,871,53,866,81))


def _curve(points):
    out=[]
    for pt in points:
        if len(pt)==2:
            out.append(pt)
        else:
            p0,q0=out[-1]
            a,b,c,d,e,f=pt
            for i in range(1,17):
                t=i/16
                u=1-t
                out.append((u**3*p0+3*t*u*u*a+3*t*t*u*c+t**3*e,
                            u**3*q0+3*t*u*u*b+3*t*t*u*d+t**3*f))
    return out


def _mask(num):
    mask=Image.new('L',(374*6,113*6))
    draw=ImageDraw.Draw(mask)
    for path,fill in ((_C,255),(_CUT,0),(_R,255),(_T,255),(_NUM,255),
                      (_TWO if num==2 else _THREE,0)):
        draw.polygon([(round((5+x*364/1044)*6),round((9+y*95/262)*6))
                      for x,y in _curve(path)],fill=fill)
    return mask.resize((374,113),Image.Resampling.LANCZOS)


def _stamp(atlas,x,y,number,color):
    region=(x,y,x+374,y+113)
    # Regenerate only the underlying neutral panel, from the top/bottom
    # strips of the exact UV in the input. No collateral atlas changes.
    panel=np.asarray(atlas.crop(region),dtype=float)
    if panel.shape!=(113,374,4):
        raise ValueError('Unexpected monorail UV')
    weight=np.linspace(0,1,113)[:,None,None]
    bg=(1-weight)*panel[:4].mean(0)+weight*panel[-4:].mean(0)
    stamp=Image.fromarray(np.rint(bg).astype('uint8'))
    stamp.paste((*color,255),(0,0,374,113),_mask(number))
    atlas.paste(stamp,(x,y))


def apply(vs,read,write):
    blue=(21,87,146)
    green=(16,114,71)
    for n,jobs in [(1,((1572,2918,2,blue),(1962,2918,3,blue))),
                   (6,((948,2982,2,green),))]:
        path=f'assets/mtr/cnurban/fleet{n}.png'
        im=Image.open(BytesIO(read(path))).convert('RGBA')
        for job in jobs:
            _stamp(im,*job)
        out=BytesIO()
        im.save(out,format='PNG',compress_level=4)
        write(path,out.getvalue())
    return 'cq2, cq3 and cq2n: photographic CRT monorail outlines and numerals'
