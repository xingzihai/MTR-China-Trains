"""Helpers for non-uniformly spaced section curves, in metres."""
# SPDX-License-Identifier: AGPL-3.0-only
from math import dist


def rounded(stations,counts,flat=()):
    """Split segments at fixed stations. Preserve every original datum.

    Shape-preserving at chines and belt lines, with an optional horizontal
    tangent (coordinate index) at the two symmetry seams. A common sampling
    schedule is important for windscreen clipping and cap gaskets.
    """
    assert len(counts)+1==len(stations)
    widths=[max(1.e-7,dist(a,b)) for a,b in zip(stations,stations[1:])]
    secants=[[(v-u)/w for u,v in zip(a,b)]
             for a,b,w in zip(stations,stations[1:],widths)]
    def tangent(i,j):
        if i==0 or i==len(counts):
            return 0. if j in flat else secants[0 if i==0 else -1][j]
        a,b=secants[i-1][j],secants[i][j]
        if a*b<=0.:return 0.
        u=2.*widths[i]+widths[i-1]
        v=widths[i]+2.*widths[i-1]
        return (u+v)/(u/a+v/b)
    slopes=[[tangent(i,j) for j in range(len(p))] for i,p in enumerate(stations)]
    out=[]
    for i,(a,b,n) in enumerate(zip(stations,stations[1:],counts)):
        out.append(a)
        for k in range(1,n):
            t=k/n
            h=t*t*(3.-2.*t)
            out.append(tuple(u+(v-u)*h+widths[i]*t*(1-t)*((1.-t)*l-t*r)
                         for u,v,l,r in zip(a,b,slopes[i],slopes[i+1])))
    return out+[stations[-1]]


def split_seal(m,path,axis,colour,radius=.004,reach=.0032):
    """Closed centreline gasket. Follow the tangent even at the hatch tip.

    path is ordered from the crown forward then back under the fairing.
    A strip offset in Z alone vanishes at the two vertical tangencies.
    """
    from .geometry import add,mul,sub,unit
    lip=[]
    for i,p in enumerate(path):
        _,y,z=sub(path[min(len(path)-1,i+1)],path[max(0,i-1)])
        n=unit((0,z,-y))
        a,b,c=add(p,mul(n,reach))
        lip.append(((-radius,b,min(c,axis)),(radius,b,min(c,axis)),n))
    for (a,b,n),(c,d,k) in zip(lip,lip[1:]):
        m.face([a,b,d,c],colour,normal=add(n,k))
