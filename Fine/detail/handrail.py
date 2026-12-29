"""Moulded hand straps. Keep the aperture, side angle and colour of each fleet."""
# SPDX-License-Identifier: AGPL-3.0-only
from .parts import I, shade


def outline(points):
    if len(points)>=12:return list(points)
    # Cut back both sides of each moulding corner. Preserve the straight
    # lower contact bar and leave a flat shoulder for the strap.
    result=[]
    for j,(x,y) in enumerate(points):
        for a,b in (points[j-1],points[(j+1)%len(points)]):
            k=min(.324,.016/max(.001,((x-a)**2+(y-b)**2)**.5))
            result.append((x+(a-x)*k,y+(b-y)*k))
    return result


def grip(m,point,shape,inset,color,depth):
    """Bevels on both faces make a real lip around the hole in the grip."""
    outer,inner=map(outline,(shape,inset))
    light=shade(color,.97,12)
    edge=shade(color,.75,5)
    def ring(a,t):
        return [point((x+a*(u-x),y+a*(v-y)),depth*t) for (x,y),(u,v) in zip(outer,inner)]
    def connect(u,v,paint,normal):
        for i in range(len(outer)):
            m.face([u[i-1],u[i],v[i],v[i-1]],paint,I,normal(i))
    def direction(u,h,t):
        x=point((u,h),t)
        p=point((0,0),0)
        return tuple(a-b for a,b in zip(x,p))
    def around(j):
        x,y=outer[j-1]
        a,b=outer[j]
        return direction(b-y,x-a,0)
    connect(ring(0,-.57),ring(0,.57),color,around)
    connect(ring(1,-.57),ring(1,.57),edge,lambda i:tuple(-a for a in around(i)))
    for s in (-1,1):
        face=direction(0,0,s)
        a,b=ring(.18,s),ring(.815,s)
        connect(ring(0,.57*s),a,light,lambda i:face)
        connect(a,b,color,lambda i:face)
        connect(b,ring(1,.57*s),color,lambda i:face)
