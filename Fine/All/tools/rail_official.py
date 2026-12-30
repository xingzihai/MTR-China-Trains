# SPDX-License-Identifier: AGPL-3.0-only
"""Trace of the railway insignia at the left of the operator's 400x100 header.
Source https://www.12306.cn/index/images/logo@2x.png . No page lettering.
The 84x96 mark has two independent pieces. Coordinates follow its actual
pixel grid, with smooth concentric conics and reflected foot/neck fillets.
"""
from math import sin,cos,pi,acos
from PIL import Image, ImageDraw

def contours():
    # Source x=0..84 and y=2..98 within the 400x100 @2x logo.
    def arc(x,y,r,t,b,n):
        return [(x+r*cos(t+(b-t)*i/n), y+r*sin(t+(b-t)*i/n)) for i in range(n+1)]
    def bez(xy,c,d,e,n=7):
        x,y=xy[-1]
        for i in range(1,n+1):
            a=i/n;b=1-a
            xy.append(tuple((v*b**3+3*c[k]*a*b*b+3*d[k]*b*a*a+e[k]*a**3)
                             for k,v in enumerate((x,y))))
    def mirror(half):
        return half+[(84-x,y) for x,y in reversed(half)]
    outer=42.05;inner=31.23;cy=49.06
    half=arc(34.5,4.5,2.5,-pi/2,-pi,5)
    half+=arc(42,cy,outer,-acos(-10/outer),-4*pi/3,40)
    half+=arc(42,cy,inner,2*pi/3,3*pi/2,42)
    upper=mirror(half[:-1])+[]
    lower=[(31.05,38.30)]
    bez(lower,(28.4,38.35),(25.25,39.9),(25.25,43.2))
    lower.append((25.25,53.72))
    bez(lower,(30.3,54.9),(37.8,58),(37.8,61.92))
    lower.append((37.8,81.78))
    bez(lower,(37.65,87.6),(25,91.5),(12.0,91.95),10)
    lower.append((12,98))
    return upper,mirror(lower)

def outlines():
    """Two polygons with horizontal centre 0, vertical centre 0 and width 1."""
    return [[((x-42)/84,(50-y)/84) for x,y in f] for f in contours()]

def draw(ink='#ff2600',width=672):
    height=round(width*96/84)
    im=Image.new('RGBA',(width*3,height*3))
    p=ImageDraw.Draw(im)
    for line in contours():
        p.polygon([(round(x*3*width/84),round((y-2)*3*height/96)) for x,y in line],fill=ink)
    return im.resize((width,height),Image.Resampling.LANCZOS)

def svg():
    path=''.join('M'+' '.join(f'{x:.4f},{y-2:.4f}' for x,y in f)+'Z' for f in contours())
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 84 96">'
            '<title>Railway insignia</title><desc>Traced from https://www.12306.cn/index/images/logo@2x.png</desc>'
            f'<path d="{path}" fill="#ff2600"/></svg>\n')
