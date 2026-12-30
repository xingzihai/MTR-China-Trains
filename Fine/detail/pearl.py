# SPDX-License-Identifier: AGPL-3.0-only
"""Two cab colour fields and their marks. Local XY in metres on the +Z cab.
The original identity plates stay beneath the field and are not covered.
Foshan, 02050 (2023): https://commons.wikimedia.org/wiki/File:F2_02x049-050_entering_Linyue_Xi_Station,_Foshan_Metro_20230528.jpg
Dongguan: https://commons.wikimedia.org/wiki/File:Dongguan_Rail_Transit_Line_2_CIVAS_Train.jpg
Colour fields follow the two cab photos. The paired official marks use the separate source stencils.
"""
from PIL import Image, ImageDraw

# (centre X, centre Y, total width) of the tightly cropped artwork, metres.
PLACE={'fs2':(0.,1.432,1.362),'dg2':(0.,1.357,1.282)}

def _path(a,*spec):
    result=[a]
    for p in spec:
        if len(p)==2:
            result.append(p)
            continue
        x0,y0=result[-1]
        x1,y1,x2,y2,x3,y3=p
        for j in range(1,49):
            t=j/48
            u=1-t
            result.append((u**3*x0+3*u*u*t*x1+3*u*t*t*x2+t**3*x3,
                           u**3*y0+3*u*u*t*y1+3*u*t*t*y2+t**3*y3))
    return result

def draw(key):
    """Render a 1,536 px wide transparent stencil for one of the two cabs."""
    _,cy,width=PLACE[key]
    h=(.484 if key=='fs2' else .388)
    W=1536
    H=round(W*h/width)
    im=Image.new('RGBA',(W*2,H*2))
    pen=ImageDraw.Draw(im)
    def paint(shape,colour):
        pen.polygon([(round((x/width+.5)*(W*2-1)),
                      round((.5-(y-cy)/h)*(H*2-1))) for x,y in shape],fill=colour)
    def half(edge,colour):
        paint(edge+[(-x,y) for x,y in reversed(edge)],colour)
    if key=='fs2':
        # The white pinstripe follows the low point of the windscreen surround.
        edge=_path((0,1.605),(.202,1.605,.530,1.622,.681,1.674),
                   (.673,1.472),(.677,1.411),(.480,1.190),(0.,1.190))
        half(edge,'#d62234')
    elif key=='dg2':
        # Black T sweeps into each lamp bowl. Keep the two lens stacks exposed.
        edge=_path((0.,1.457),(.202,1.458,.474,1.493,.641,1.551),
                   (.641,1.472),(.467,1.455,.510,1.335,.435,1.303),
                   (.322,1.268,.237,1.292,.221,1.163),(0.,1.163))
        ink='#151b23'
        half(edge,ink)
    else:
        raise KeyError(key)
    return im.resize((W,H),Image.Resampling.LANCZOS)
