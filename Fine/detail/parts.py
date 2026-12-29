"""Shared trim profiles. Coordinates and edge radii are in metres."""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from math import sin,cos,pi
from PIL import ImageFont,Image,ImageDraw
import numpy as np
from .finishes import sample

I='interior'
L='light'
B='body'
SILVER='b2bdc6'
DARK='1c252e'


@lru_cache(None)
def font(size,bold=True):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+
                              ('Bold' if bold else 'Regular')+'.ttc',size,index=2)


def label(d,x,y,text,n,fill,limit=None,bold=True,anchor='mm'):
    face=font(n,bold)
    while n>7 and limit and face.getlength(text)>limit:
        n-=1
        face=font(n,bold)
    d.text((x,y),text,fill=fill,font=face,anchor=anchor)


def rgb(c):
    return tuple(bytes.fromhex(c.split('@')[0].lstrip('#'))[:3])


def shade(c,gain,tint=0):
    return bytes(min(255,max(0,round(a*gain+tint))) for a in rgb(c)).hex()


def material(col,kind,w,h,intensity=.68):
    grain,_=sample(kind)
    values=np.clip(np.array(rgb(col),dtype='f')*((grain-1)*intensity+1),0,255)
    return Image.fromarray(values.astype('uint8')).resize((w,h),Image.Resampling.LANCZOS)


def tile(m,key,make,*args):
    ident=('trim',key,*args)
    if ident not in m.atlas.tiles:
        im=make(*args)
        m.atlas.tile(ident,im.convert('RGBA'))
    return m.atlas.tiles[ident]


def side(s,z,y,w,h,offset):
    """Observer looking at the side from X of sign s, at x=offset."""
    return [(offset,y+b*h/2,z-s*a*w/2) for a,b in ((-1,1),(-1,-1),(1,-1),(1,1))]


def end(s,z,y,w,h,x=0):
    return [(x+s*a*w/2,y+b*h/2,z) for a,b in ((-1,1),(-1,-1),(1,-1),(1,1))]


def flat(z,x,w,h,y,up=1):
    return [(x+a*w/2,y,z-up*b*h/2) for a,b in ((-1,1),(-1,-1),(1,-1),(1,1))]


def uvpoint(art,u,v):
    a,b=art[0],art[2]
    return (a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*v)


def arc(w,h,r,n=3):
    """CCW, starting on the bottom edge at the right corner."""
    r=min(r,w*.499,h*.499)
    return [(sx*(w*.5-r)+r*cos((i+j/n)*pi/2),sy*(h*.5-r)+r*sin((i+j/n)*pi/2))
            for sx,sy,i in ((1,-1,-1),(1,1,0),(-1,1,1),(-1,-1,2))
            for j in range(n+1)]


def relief(m,place,w,h,r,depth,c,edge,group=I,art=None,segments=2,seal=False):
    """A rounded plate with a visible edge and optional UV-fitted face.
    place maps local right/up/outward coordinates to model space."""
    outline=arc(w,h,r,segments)
    cap=[place(x,y,depth) for x,y in outline]
    back=[place(x*1.01,y*1.01,0) for x,y in outline]
    a=place(0,0,0);b=place(0,0,1)
    normal=tuple(k-j for j,k in zip(a,b))
    tex=None if art is None else [uvpoint(art,x/w+.5,.5-y/h) for x,y in outline]
    m.face(cap,c,group,normal,tex)
    if seal:m.face(back,edge,group,tuple(-a for a in normal))
    for i in range(len(cap)):
        points=[cap[i-1],back[i-1],back[i],cap[i]]
        j,k=outline[i];l,q=outline[i-1]
        outward=place(k-q,l-j,0)
        m.face(points,edge,group,tuple(x-y for x,y in zip(outward,a)))


def turned(m,origin,axis,sections,group=I,segments=12,caps=True):
    """Lathe with independent corner radii and materials from base to top.
    Each section contains station, radius, and colour of the incoming ring.
    """
    from .geometry import unit,cross,mul,add
    d=unit(axis)
    u=unit(cross(d,(0,0,1) if abs(d[2])<.95 else (1,0,0)))
    v=cross(d,u)
    radial=[add(mul(u,cos(2*pi*i/segments)),mul(v,sin(2*pi*i/segments)))
            for i in range(segments)]
    rings=[]
    for off,r,c in sections:
        center=add(origin,mul(d,off))
        ring=[add(center,mul(q,r)) for q in radial]
        if rings:
            prev=rings[-1]
            for j in range(segments):
                m.face([prev[j-1],prev[j],ring[j],ring[j-1]],c,group)
        rings.append(ring)
    if caps:
        m.face(rings[0][::-1],sections[0][2],group)
        m.face(rings[-1],sections[-1][2],group)


def bend(m,path,r,c,g=I,n=8):
    """Sweep a tube through bends without individual end caps at joints."""
    from .geometry import sub,unit,add,mul,cross,dot
    tangents=[unit(sub(b,a)) for a,b in zip(path,path[1:])]
    tangents=[tangents[0]]+[unit(add(a,b)) for a,b in zip(tangents,tangents[1:])]+[tangents[-1]]
    u=unit(cross(tangents[0],(0,1,0) if abs(tangents[0][1])<.95 else (1,0,0)))
    prev=None
    for p,d in zip(path,tangents):
        u=unit(sub(u,mul(d,dot(u,d))))
        v=cross(d,u)
        ring=[add(p,add(mul(u,r*cos(2*pi*j/n)),mul(v,r*sin(2*pi*j/n)))) for j in range(n)]
        if prev:
            for j in range(n):m.face([prev[j-1],prev[j],ring[j],ring[j-1]],c,g)
        else:
            m.face(ring[::-1],c,g)
        prev=ring
    m.face(prev,c,g)


def screws(draw,points,r=3):
    for x,y in points:
        draw.ellipse((x-r-1,y-r,x+r+1,y+r+2),'#252d32')
        draw.ellipse((x-r,y-r,x+r,y+r),'#aab4bd',outline='#d1d8df')
        draw.line((x-r+1,y,x+r-1,y),'#5e6770',1)
