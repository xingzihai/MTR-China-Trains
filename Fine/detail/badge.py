"""Raised letters for the cast locomotive numerals and enamel nameboards.

Tessellate the actual font outlines. The negative spaces show the livery
underneath, even on a sloping nose with a continuous paint gradient.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from math import hypot
import mapbox_earcut
import numpy as np
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

from .geometry import add, sub, mul, cross, unit, font_path


def _mid(a,b):
    return ((a[0]+b[0])/2,(a[1]+b[1])/2)


def _det(a,b,p):
    return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])


class _Contours(BasePen):
    """Adaptive quadratic/cubic subdivision in font units."""
    def __init__(self,glyphs,tolerance):
        super().__init__(glyphs)
        self.tolerance=tolerance
        self.rings=[]

    def _moveTo(self,p):
        self.path=[p]

    def _lineTo(self,p):
        if self.path[-1]!=p:self.path.append(p)

    def _curve(self,b,depth=0):
        start,end=b[0],b[-1]
        size=hypot(start[0]-end[0],start[1]-end[1])
        if depth>=9 or (size and max(abs(_det(start,end,p)) for p in b[1:-1])<=size*self.tolerance):
            self._lineTo(end)
            return
        l,r=[start],[end]
        while len(b)>1:
            b=[_mid(a,c) for a,c in zip(b,b[1:])]
            l.append(b[0])
            r.append(b[-1])
        self._curve(l,depth+1)
        self._curve(r[::-1],depth+1)

    def _qCurveToOne(self,c,p):
        self._curve([self.path[-1],c,p])

    def _curveToOne(self,c,d,p):
        self._curve([self.path[-1],c,d,p])

    def _closePath(self):
        p=self.path
        if p[0]==p[-1]:p.pop()
        # Avoid zero-area facets at the join of a straight and a curve.
        p=[a for i,a in enumerate(p) if _det(p[i-1],a,p[(i+1)%len(p)])!=0]
        if len(p)>=3:self.rings.append(p)
    _endPath=_closePath


def _area(p):
    return sum(p[i-1][0]*y-p[i-1][1]*x for i,(x,y) in enumerate(p))/2


def _inside(p,ring):
    x,y=p
    hits=0
    for i,(a,b) in enumerate(ring):
        c,d=ring[i-1]
        if (b>y)!=(d>y) and x<a+(c-a)*(y-b)/(d-b):hits+=1
    return hits%2


@lru_cache(4)
def _font(style):
    file=font_path(style)
    font=TTFont(file,fontNumber=2 if file.suffix=='.ttc' else 0,lazy=True)
    return font.getGlyphSet(),font.getBestCmap(),font['head'].unitsPerEm


@lru_cache(160)
def _glyph(style,char):
    glyphs,cmap,em=_font(style)
    glyph=glyphs[cmap[ord(char)]]
    pen=_Contours(glyphs,em*.0025)
    glyph.draw(pen)
    rings=sorted(pen.rings,key=lambda p:-abs(_area(p)))
    # Process rings from outside in. A glyph can have multiple disjoint
    # strokes, counters, and solid islands nested inside those counters.
    groups=[]
    parent=[]
    for i,ring in enumerate(rings):
        outer=next((j for j in reversed(range(i)) if _inside(ring[0],rings[j])),None)
        if outer is None or parent[outer] is None:
            parent.append(len(groups))
            groups.append([ring if _area(ring)>0 else ring[::-1]])
        else:
            groups[parent[outer]].append(ring if _area(ring)<0 else ring[::-1])
            parent.append(None)
    parts=[]
    for group in groups:
        ends=np.cumsum([len(r) for r in group],dtype=np.uint32)
        pts=[p for r in group for p in r]
        ids=mapbox_earcut.triangulate_float64(np.asarray(pts,dtype=np.float64),ends)
        faces=ids.reshape(-1,3).tolist()
        sides=[]
        prev=0
        for end in ends.tolist():
            sides.extend((i-1 if i>prev else end-1,i) for i in range(prev,end))
            prev=end
        parts.append((pts,faces,sides))
    return glyph.width,parts


@lru_cache(96)
def _shape(text,style):
    offset=0
    vertices,faces,edges=[],[],[]
    for char in text:
        width,parts=_glyph(style,char)
        for points,triangles,sides in parts:
            n=len(vertices)
            vertices.extend((x+offset,y) for x,y in points)
            faces.extend((i+n,j+n,k+n) for i,j,k in triangles)
            edges.extend((a+n,b+n) for a,b in sides)
        offset+=width
    x,y=zip(*vertices)
    x0,y0=min(x),min(y)
    w,h=max(x)-x0,max(y)-y0
    # Preserve a narrow margin around the castings and keep subscripts.
    pad=min(.05,.051*h/w)
    return ([(pad+(1-2*pad)*(u-x0)/w,.05+.9*(v-y0)/h) for u,v in vertices],faces,edges)


def cast(mesh,points,text,fg,font):
    tl,bl,br,tr=points
    axis=unit(cross(sub(br,bl),sub(tl,bl)))
    tint=bytes.fromhex(fg.lstrip('#'))
    flank=bytes(round(v*.49+12) for v in tint).hex()
    def position(x,y,depth):
        a=add(mul(bl,1-x),mul(br,x))
        b=add(mul(tl,1-x),mul(tr,x))
        return add(add(mul(a,1-y),mul(b,y)),mul(axis,depth))
    outline,faces,sides=_shape(text,font)
    top=[position(x,y,.0065) for x,y in outline]
    foot=[position(x,y,-.016) for x,y in outline]
    for a,b,c in faces:mesh.face([top[a],top[b],top[c]],fg,normal=axis)
    # Front panels are closed. Sink the unseen backs into the panel to
    # avoid a strip of air where the nose is inclined.
    for a,b in sides:mesh.face([foot[a],foot[b],top[b],top[a]],flank)
