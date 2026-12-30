# SPDX-License-Identifier: AGPL-3.0-only
"""Paint extensions in model metres, aligned to the original cab skins."""
from PIL import Image, ImageDraw
from math import sqrt
from bisect import bisect_right

# The main emblem on each field. Keep the small Taoyuan roundel separately.
PLACE={'tcgreen':(0.,1.487,.341),'khred':(0.,1.817,.286),
       'tyexp':(0.,1.18,.486),'tyloc':(0.,1.18,.486)}
TYTOP=(0.,1.606,.170)

def draw(k):
    """Yield (x,y,width,image,0) fitting nose_art.stencils."""
    def band(w,top,bottom,ink,trim=None):
        scale=988/w
        lo,hi=bottom(0.),top(w/2)
        im=Image.new('RGBA',(989,1+round((hi-lo)*scale)))
        g=ImageDraw.Draw(im)
        def line(f):
            return [(i,round((hi-f(abs(i-494)/scale))*scale)) for i in range(989)]
        g.polygon(line(top)+line(bottom)[::-1],'#'+ink)
        if trim is not None:
            edge,col=trim
            g.polygon(line(edge)+line(bottom)[::-1],'#'+col)
        return (0.,(lo+hi)/2,w,im,0)
    if k=='tcgreen':
        # A wide U, tangent to the dark lower edge below the wipers.
        yield band(1.868,lambda a:1.738,lambda a:1.266+.467*(1-sqrt(max(0.,1-(a/.934)**2))),'22303c')
    if k=='khred':
        # Swept white lip on both sides of the central escape door.
        yield band(2.398,lambda a:1.801,lambda a:1.553+.232*(a/1.199)**1.85,
                   '232c35',(lambda a:1.645+.149*(a/1.199)**1.8,'e8eeee'))
    if k in ('tyexp','tyloc'):
        # Bowed silver belt continuing all the way to the cockpit corners,
        # with a slim expansion joint on both edges of the escape hatch.
        w=2.56
        x,y,w,im,n=band(w,lambda a:1.488+.213*(a/1.28)**2,
                        lambda a:.914+.303*(max(0.,a-.505)/.775)**1.17,'cbd1d7')
        yield x,y,w,im,n
        im=Image.new("RGBA",im.size)
        g=ImageDraw.Draw(im)
        for s in (-1,1):
            m=494+s*185
            g.rectangle((m-2,73,m+2,im.height-1),fill='#465563')
        g.line((309,im.height-5,679,im.height-5),fill='#465563',width=4)
        yield x,y-.5*(73/988*w),w*(375/989),im.crop(im.getbbox()),1

# Sag of the shell between successive x and y stations in tyairport,
# twclassic and taichung, after the finished MTR gauge transformation.
def _at(q,x,y):
    i=min(len(x)-2,max(0,bisect_right(x,q)-1))
    return y[i]+(y[i+1]-y[i])*(q-x[i])/(x[i+1]-x[i])

def skin(stem,x,y,z,level):
    """Position coloured cuts directly above the underlying 3-D front."""
    k=stem.split('_',1)[0]
    a=abs(x)
    if k=='tcgreen':
        base=8.665+(2.353-.124*(y-1.51)**2)*(1-(a/1.464)**2)**.345
    elif k=='khred':
        base=_at(y,(1.434,1.63,1.745,1.79,1.95),(10.500715,10.497654,10.494771,10.493084,10.484575))
        base-=_at(a,(0,.20929,.35878,.40518,.55879,.74334,.97325,1.09903,1.17223,1.24749),
                  (0,.001484,.004362,.005566,.010658,.019527,.039100,.059468,.077628,.103852))
    elif k in ('tyexp','tyloc'):
        bow=_at(a,(0,.19589,.39177,.5722,.75262,.87732,1.00006,1.06363,1.12584,1.18461,1.23925,1.29356),
                (0,.002973,.007,.016405,.033,.054483,.087,.111217,.143,.180314,.225,.282477))
        rake=_at(y,(.91,1.12,1.27,1.389,1.422,1.465,1.66,1.818),
                 (.088,.039376,.016254,.004466,.00239,.00009,.005393,.019974))
        base=10.228-bow-rake*(1-(bow/3.018)**.85)
        base+=max(0.,a-1.15)*.048
    else:return z
    return base+.0045+level*.00073
