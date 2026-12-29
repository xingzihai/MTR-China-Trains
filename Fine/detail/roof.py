"""Pressed carlines, cable runs, access aprons and rooftop return grilles."""
# SPDX-License-Identifier: AGPL-3.0-only
from math import ceil
from . import service
from .parts import B, bend, flat, shade, side, tile


def section(stations,n=3):
    """Hold a vertical tangent at the bodyside and a level crown."""
    def tangent(j,axis):
        if j==0:return 0 if axis==0 else stations[1][1]-stations[0][1]
        if j==len(stations)-1:return stations[-1][0]-stations[-2][0] if axis==0 else 0
        l=stations[j][axis]-stations[j-1][axis]
        r=stations[j+1][axis]-stations[j][axis]
        return 2*l*r/(l+r) if l*r>0 else 0
    def sample(j,t,axis):
        return ((2*t-3)*t*t+1)*stations[j][axis]+(3-2*t)*t*t*stations[j+1][axis]+(1-t)**2*t*tangent(j,axis)+(t-1)*t*t*tangent(j+1,axis)
    return [tuple(sample(j,k/n,axis) for axis in (0,1))
            for j in range(len(stations)-1) for k in range(n)]+[stations[-1]]


def skin(m,s,a,b,profile,paints):
    points=section(profile)
    for i,((x,y),(u,v)) in enumerate(zip(points,points[1:])):
        m.face([(x*s,y,a),(u*s,v,a),(u*s,v,b),(x*s,y,b)],paints[i//3],B,(s,1,0))
    for z,t in ((a,-1),(b,1)):
        m.face([(x*s,y,z) for x,y in points]+[(0,profile[0][1],z)],paints[1],B,(0,0,t))


def apron(m,s,a,b,base,cab,single):
    """Turn the side apron down smoothly towards each cab quarter.

    The fins on the cooling intake have their own depth. Preserve the
    established width of the straight body and the colour over the windows.
    """
    trim=shade(base,.62,20)
    cap='838e94'
    r=min((b-a)*.24,1.064)
    a+=.018
    b-=.018
    low=a+(r if single else .062)
    high=b-(r if cab else .062)
    def shoulder(z,d,deep):
        result=[]
        for i in range(9 if deep else 3):
            t=i/(8 if deep else 2)
            length=r if deep else .062
            y=3.727-(.414 if deep else .051)*(1-t*t*(3-2*t))
            outer=1.406-(.014 if deep else .005)*(1-t)**2
            result.append((z+d*t*length,y,outer))
        return result
    stations=shoulder(a,1,single)+shoulder(b,-1,cab)[::-1]
    def ring(z,y,x):
        return [(s*u,v,z) for u,v in [(1.287,3.255),(x,3.255),(x,y-.028),
                                        (x+.004,y-.026),(x+.004,y-.007),(x-.003,y),
                                        (x-.119,y),(x-.129,y-.012),(x-.129,y-.047)]]
    for left,right in zip(stations,stations[1:]):
        v=ring(*left)
        w=ring(*right)
        for i,c in enumerate((base,base,trim,cap,'bac3c8',cap,'6b787d',trim,trim)):
            j=(i+1)%len(v)
            hint=(s,0,0) if i in (1,3) else (0,-1,0) if i in (0,2) else (-s,0,0) if i>=7 else (0,1,0)
            m.face([v[i],v[j],w[j],w[i]],c,B,hint)
    for sta,d in ((stations[0],-1),(stations[-1],1)):
        pts=ring(*sta)
        for j in range(1,len(pts)-1):
            m.face([pts[0],pts[j],pts[j+1]],trim,B,(0,0,d))
    # Access panel seams with inset turn-locks. The perforated intake sits
    # on the first flat plate so the grille cannot protrude at a sloped end.
    length=high-low
    count=max(1,round(length/2.07))
    span=length/count
    for i in range(count):
        lo=low+span*i
        if i==0 or (i==count-1 and count>4):
            w=min(1.21,span-.202)
            if w>.232:service.louvre(m,s,1.407,lo+.096+.5*w,3.486,w,.184,4,True)
        if i:
            m.face(side(s,lo,3.487,.012,.407,s*1.407),trim,B)
            m.face(side(s,lo-.009,3.487,.006,.407,s*1.407),shade(base,1.04,9),B)
        for z in (lo+.055,lo+span-.055):
            m.face(side(s,z,3.647,.043,.043,s*1.408),None,B,uv=tile(m,'hatch',service._release))
    m.face(side(s,(a+b)*.5,3.283,b-a-.018,.008,s*1.407),trim,B)


def conduit(m,s,a,b,metro=False):
    """Closed cable trough with removable lids following the outer roof rib."""
    lo=a+.111
    hi=b-.111
    if hi-lo<.64:return
    n=max(1,round((hi-lo)/2.64))
    span=(hi-lo)/n
    x=1.063
    # Longitudinal runs are clear of the raised centre cooling pods.
    m.box(s*(x-.075),3.518,lo,s*(x+.075),3.586,hi,'6b747a')
    for i in range(n):
        z=lo+span*(i+.5)
        m.box(s*(x-.078),3.586,z-span*.5+.012,s*(x+.078),3.608,z+span*.5-.012,'b6bec3')
        for t in (-1,1):
            q=z+t*(.5*span-.071)
            m.face(flat(q,s*x,.133,.033,3.61),'7d868a',B)
        if metro and i%2==0:
            m.face(flat(z,s*x,.104,.172,3.612),None,B,uv=tile(m,'hatch',service._release))
    for t,z in ((1,lo),(-1,hi)):
        k=z-.054*t
        bend(m,[(s*x,3.577,z+.021*t),(s*x,3.578,k),(s*x,3.567,k-.018*t),
                (s*x,3.516,k-.018*t)],.014,'414a52',B,6)


def joints(m,s,a,b,profile,light=False):
    """Two bead lines over the curved end return, fitted to the actual skin."""
    points=section(profile)
    for z in (a+.108,b-.108):
        for color,d,w in [(('acb7be' if light else '727d85'),0,.014),('dbe0e2',.01,.005)]:
            for (x,y),(u,v) in zip(points[3:],points[4:]):
                m.face([(s*(px+.002),py+.003,z+d+dz*w) for px,py,dz in
                        [(x,y,-.5),(u,v,-.5),(u,v,.5),(x,y,.5)]],color,B,(s,1,0))


def rail_cover(m,s,a,b):
    """Drain cover retainers and lift points on the edge of the flush roof."""
    x=.917
    n=max(1,ceil((b-a)/3.54))
    for i in range(n):
        z=a+(i+.5)*(b-a)/n
        m.box(s*(x-.031),3.571,z-.041,s*(x+.034),3.614,z+.041,'7b888e')
        m.face(flat(z,x*s,.038,.052,3.615),None,B,uv=tile(m,'hatch',service._release))
