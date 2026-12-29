"""Sections through a bonded bodyside pane and a smaller plug-door light.

Panel coordinates are in metres from the vehicle centreline. The outside
paint, the rolled return, the glass and the cabin liner have separate
surfaces. A moving return always belongs to its original door part.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from .parts import B,I,arc


@lru_cache(384)
def _loop(w,h,r,steps):
    return arc(w,h,r,steps)


def _section(m,s,z,y,w,h,steps,profile):
    prev=None
    panes=[]
    for x,inset,radius,colour,group,face in profile:
        pts=[(s*x,y+b,z+a) for a,b in _loop(w-inset*2,h-inset*2,radius,steps)]
        if prev is not None:
            for j,p in enumerate(pts):
                if face:n=(s*face,0,0)
                else:n=(0,y-(p[1]+pts[j-1][1])*.5,z-(p[2]+pts[j-1][2])*.5)
                paint=colour[int(p[1]>y)] if isinstance(colour,tuple) else colour
                m.face([prev[j-1],prev[j],p,pts[j-1]],paint,group,n)
        if face==0:panes.extend((prev,pts))
        prev=pts
    return panes


def window(m,s,z,y,w,h,cr,frame,tint,rail=False,skin=None):
    old=not cr or m.profile.get('series') in ('coach','heritage')
    heritage=m.profile.get('series')=='heritage'
    shade='9b8772' if heritage else 'b7b7ac' if old else 'c9cdd0'
    rim='ae9d77' if heritage else 'a0a7a6' if old else '46535e'
    radius=min(.063 if old else .116,w*.3,h*.3)
    # A narrow reveal bevels in toward the inner face of the laminate.
    outside,inside=_section(m,s,z,y,w,h,6,[
        (1.420,0,0,None,B,1),
        (1.420,0,radius,skin or frame,B,1),
        (1.424,.012,radius*.9,rim if old else frame,B,1),
        (1.420,.021,radius*.85,'222c34',B,1),
        (1.406,.040,radius*.72,'101922' if not old else '585d5e',B,1),
        (1.367,.040,radius*.72,'2d3740',I,0),
        (1.348,.031,radius*.79,'69747b' if not old else '837f71',I,-1),
        (1.319,.010,radius*.96,shade,I,-1),
        (1.326,0,0,'dfdfd7' if not old else 'cac2ae',I,-1)])
    m.face(outside,tint,'glass',(s,0,0))
    m.face(inside,'95b5be35' if rail else '95b5be21','glass',(-s,0,0))


def door(m,s,z,y,w,h,g,pane,rail=False,modern=True,skin=None,liner=None):
    old=not modern or m.profile.get('series')=='heritage'
    base=1.431 if rail else 1.428
    back=1.367 if rail else 1.355
    radius=min(.067 if old else .102,w*.28,h*.3)
    lip=1.438 if rail else 1.434
    border='695b4b' if old else '202a32'
    metal='aaa081' if old else '667783'
    outside,inside=_section(m,s,z,y,w,h,5,[
        (base,0,0,None,g,1),
        (base,0,radius,skin or border,g,1),
        (lip,.006,radius*.945,metal,g,1),
        (lip-.002,.022,radius*.81,border,g,1),
        (1.414,.033,radius*.735,'303c46',g,1),
        (1.382,.033,radius*.735,'384651',g,0),
        (back-.005,.021,radius*.827,'19242c',g,-1),
        (back-.002,0,radius,metal,g,-1),
        (back,0,0,liner or border,g,-1)])
    m.face(outside,'1c394e79' if not rail else '19384894' if modern else '42717b78',pane,(s,0,0))
    m.face(inside,'96b8c834',pane,(-s,0,0))
