"""Pantograph mounting trays, insulator sockets and flexible feeder links.

The tray stops below the feet of the separately modelled current collector.
Its raised perimeter follows the roof, with a drain at each end of the bed.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from PIL import Image,ImageDraw
import numpy as np
from .parts import (B, SILVER, arc, material, turned, flat, tile, bend, uvpoint,
                    label,screws)
from .loft import rounded


@lru_cache(None)
def _tray(train):
    # Stamped satin aluminium ribs and dirt traps by the mounting pads.
    h,w=380,216
    colour='c6cfd2' if train else '7e8d96'
    y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j]
    shade=(1.-.18*np.exp(-((abs(y)-.965)/.035)**2)
            -.14*np.exp(-((abs(x)-.96)/.045)**2)
            -.42*np.exp(-((abs(x)-.744)/.205)**2-(y/.861)**16)
            -.35*np.exp(-((abs(y)-.531)/.162)**2-(x/.762)**8))
    shade-=.146*np.exp(-(x/.284)**2-((y-.31)/.66)**2)
    base=np.array(material(colour,'metal',w,h,.39),float)
    im=Image.fromarray(np.uint8(np.clip(base*shade[:,:,None],0,255)))
    d=ImageDraw.Draw(im,'RGBA')
    for i in (35,51,165,181):
        d.rounded_rectangle((i-2,17,i+3,361),3,fill=(42,60,76,94))
        d.rounded_rectangle((i-1,18,i+2,360),2,fill=(235,239,246,61))
    for j in (10,363):
        for i in (35,138):
            for k in range(9):
                d.rounded_rectangle((i+5*k,j,i+5*k+2,j+7),1,fill='#303c45')
    for i in (8,207):
        for j in range(17,370,34):
            d.ellipse((i-2,j-2,i+2,j+2),fill='#485765')
            d.line((i,j-1,i,j+1),'#d8e4ed',1)
    return im


@lru_cache(None)
def _danger():
    im=Image.new('RGB',(127,73),'#e4c155')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,126,72),7,outline='#242932',width=3)
    d.polygon([(30,7),(53,57),(7,57)],outline='#181d21',width=3)
    d.polygon([(30,22),(20,40),(29,39),(29,54),(40,34),(31,35),(37,22)],fill='#181d21')
    label(d,88,24,'高压',24,'#1a2226',58)
    label(d,88,50,'危险',23,'#1a2226',58)
    screws(d,[(6,7),(121,7),(6,65),(121,65)],2)
    return im


def bed(m,z,y,length=2.816,train=True):
    width=1.702 if train else 1.617
    art=tile(m,'roof collector frame',_tray,train)
    layers=((.026,-.072,'75858f'),(.025,-.006,'8e9da5'),(.018,.016,'57636e'),
            (.012,.022,'d8dfe2'),(.003,.022,'606e77'),(0.,.011,'434951'))
    prev=None
    for pad,h,c in layers:
        line=arc(width+pad*2,length+pad*2,.155+pad,4)
        ring=[(x,y+h,z+p) for x,p in line]
        if prev:
            for j,(x,p) in enumerate(line):
                dx=x-line[j-1][0]
                dz=p-line[j-1][1]
                m.face([prev[j-1],prev[j],ring[j],ring[j-1]],c,B,
                       (dz,1,-dx) if h>=.016 or h<0 else (-dz,1,dx))
        prev=ring
    uv=[uvpoint(art,x/width+.5,.5+p/length) for x,p in line]
    m.face(prev,None,B,(0,1,0),uv)
    for s in (-1,1):
        for d in (-1,1):
            p=z+d*(length*.5-.107)
            m.box(s*.419,y+.01,p-.063,s*.497,y+.024,p+.063,'59656b')
            m.disc((s*.458,y+.025,p),(0,1,0),.025,SILVER,B,8)
            m.disc((s*.458,y+.026,p),(0,1,0),.018,'3e434c',B,6)
        p=z+s*(length*.5-.123)
        m.face(flat(p,0,.24,.138,y+.0124),None,B,
               uv=tile(m,'voltage sign',_danger)[2:]+tile(m,'voltage sign',_danger)[:2] if s<0
               else tile(m,'voltage sign',_danger))


def feeder(m,z,y,d,transit=False):
    """Paired ceramic stand-offs on sealed plinths, a rounded conductor and
    bolted lug. Socket and cable endpoints remain continuous in both poses.
    """
    from .running import _insulator
    for s in (-1,1):
        x=(.687 if transit else .472)*s
        t=z-d*(1.366 if transit else 2.292)
        for station in ((t,) if transit else (t,z-d*1.689)):
            p=station
            m.box(x-.105,y-.058,p-.104,x+.105,y+.019,p+.104,'586675')
            m.box(x-.093,y+.016,p-.093,x+.093,y+.037,p+.093,'828e96')
            _insulator(m,x,y,p)
            m.rod((x,y+.162,p),(x,y+.233,p),.045,'848685',n=10)
            m.disc((x,y+.234,p),(0,1,0),.035,'43494e',B,6)
        end=z-d*.865
        curve=[(x,y+.223,t),(x,y+.223,t+d*.126)]
        if not transit:
            curve.extend([(x,y+.223,z-d*1.689),(x+.003*s,y+.245,z-d*1.461)])
        curve.extend([(x+.016*s,y+.257,end-d*.263),(.595*s,y+.267,end-d*.116),
                      (.575*s,y+.24,end)])
        bend(m,rounded(curve,[4]*(len(curve)-1)),.022,
             '92583f' if transit else '79523e',B,8)
        m.box(s*.508,y+.209,end-.079,s*.643,y+.238,end+.075,'59565a')
        m.disc((s*.575,y+.26,end),(0,1,0),.031,'c3a175',B,8)
        m.disc((s*.575,y+.264,end),(0,1,0),.02,'36424c',B,6)
