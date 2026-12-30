# SPDX-License-Identifier: AGPL-3.0-only
"""Guangzhou D1 and modernised M-Train front paint in finished metres."""
from PIL import Image, ImageDraw
from bisect import bisect_right

PLACE={'gz18':(0.,1.597,.237),'hkm':(0.,1.731,.250)}

def draw(k):
    if k=='hkm':
        # The belt sits between the projectors and the lower windscreen seal.
        # Keep the expansion joints on either side of the central escape door.
        im=Image.new('RGBA',(992,40))
        g=ImageDraw.Draw(im)
        g.rounded_rectangle((0,0,991,39),19,'#c92035')
        for i in [350,642]:g.rectangle((i-2,0,i+2,39),(0,0,0,0))
        yield 0.,1.731,2.37,im,0
    if k=='gz18':
        # Match the two existing gold wing tips and the blue above them.
        w=1.105
        scale=988/w
        lo,hi=1.233,1.326
        im=Image.new('RGBA',(989,1+round((hi-lo)*scale)))
        g=ImageDraw.Draw(im)
        def line(f):
            return [(i,round((hi-f(abs(i-494)/scale))*scale)) for i in range(989)]
        def lower(t):
            return 1.232+.340*t*t if t<.395 else 1.2858+.191*(t-.395)
        def upper(t):
            return 1.278+.180*t*t if t<.432 else 1.3116+.130*(t-.432)
        g.polygon(line(upper)+line(lower)[::-1],'#e4ae42')
        yield 0.,(lo+hi)*.5,w,im,0

# D1 shell stations (centre, first chine, cheek, lamp and wing).
_Y=(1.229,1.342,1.392,1.422,1.648,1.724,1.812)
_Z=(12.175,12.171558,12.168302,12.166,12.101,12.066143,12.011645)
_W=(1.33513,1.36059,1.37022,1.37637,1.42482,1.43113,1.43658)
def _at(q,x,y):
    i=min(len(x)-2,max(0,bisect_right(x,q)-1))
    return y[i]+(y[i+1]-y[i])*(q-x[i])/(x[i+1]-x[i])

def skin(stem,x,y,z,level):
    k=stem.split('_',1)[0]
    if k=='gz18':
        u=abs(x)/_at(y,_Y,_W)
        t=max(0.,min(1.,(y-1.422)/.226))
        sag=_at(u,(0,.176,.345,.49,.62),
            (0,.01242+.00055*t,.07235-.0017*t,.18522-.0039*t,.34412-.006*t))
        return _at(y,_Y,_Z)-sag+.017+.00083*level
    if k=='hkm':
        # Centre panel projects further than the outboard facing.
        offset=.030 if abs(x)<.353 else .018
        return 11.255-.06314*(y-1.667)-.061*(x/1.464)**2+offset+.00083*level
    return z
