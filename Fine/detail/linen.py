"""Sewn and folded bedding, reading controls and soft seat backs."""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from math import sin,cos,pi
from PIL import Image,ImageDraw
import numpy as np
from .parts import I,L,tile,uvpoint,material,shade,screws,side,end,flat,bend,label


@lru_cache(None)
def _ticking(color,plain):
    im=material(color,'fabric',200,108,.47)
    r=np.asarray(im,dtype='f')
    y,x=np.mgrid[0:108,0:200]
    radius=np.abs(y/53.5-1)
    k=1.031-.187*radius**6-.122*(abs(x/99.5-1))**8
    k+=.048*np.sin(.21*x+.71*np.sin(.086*y))*(.4+.6*radius)
    if not plain:
        ridge=np.abs((np.mod(x+.57*y,26.0))-13)
        k-=.123*np.exp(-.305*ridge*ridge)
        k+=.054*np.exp(-.606*(ridge-2)**2)
    else:
        k+=.046*np.cos(.42*y-.024*x)*np.exp(-x*.018)
    d=Image.fromarray((r*k[:,:,None]).round().clip(0,255).astype('uint8'))
    dr=ImageDraw.Draw(d)
    for Y in (6,101):
        dr.line((7,Y,193,Y),'#'+shade(color,.87))
        for X in range(7,194,6):dr.line((X,Y+1,X+2,Y+1),'#'+shade(color,1.15))
    return d


def pillow(m,x,z,y,w,h,loft=.096):
    # Twill falls in toward the centre. One side of the cover is a
    # slightly projecting stitched flange, not a faceted white box.
    art=tile(m,'ticking',_ticking,'ebe7dc',True)
    prev=None
    for u,depth,fold in ((-.495,.06,.89),(-.42,.59,1.),(-.23,.915,.987),
                         (.014,1.,.957),(.289,.935,1.),(.429,.67,1.),(.495,.044,.921)):
        ring=[]
        for t,f in ((-.5,.06),(-.45,.68),(-.29,.949),(.075,1.),(.313,.941),(.456,.63),(.5,.06)):
            ring.append((x+u*w,y+loft*depth*f,z+t*fold*h))
        if prev:
            for i in range(1,len(ring)):
                tex=[uvpoint(art,(a[0]-x)/w+.5,(a[2]-z)/h+.5)
                     for a in (prev[i-1],prev[i],ring[i],ring[i-1])]
                m.face([prev[i-1],prev[i],ring[i],ring[i-1]],None,I,(0,1,0),tex)
        prev=ring


def blanket(m,x1,x2,bottom,z,w,ink):
    shade0=ink.split('@')[0]
    art=tile(m,'ticking',_ticking,shade0,False)
    pleat=tile(m,'ticking',_ticking,'ede8d9',True)
    prev=None
    for u,height in ((0,.034),(.053,.071),(.149,.076),(.159,.055),(.292,.074),
                     (.518,.064),(.746,.073),(.957,.064),(1.,.039)):
        x=x1+u*(x2-x1)
        ring=[]
        for t,k in ((-1.,.47),(-.912,.88),(-.525,.949),(-.162,1.),
                    (.296,.945),(.783,1.),(.941,.816),(1.,.406)):
            ring.append((x,bottom+height*k+.004*sin(t*12+u*8),z+t*w))
        if prev:
            for j in range(1,len(ring)):
                pts=[prev[j-1],prev[j],ring[j],ring[j-1]]
                tex=[uvpoint(pleat if u<.158 else art,(p[0]-x1)/(x2-x1),(p[2]-z)/(2*w)+.5)
                     for p in pts]
                m.face(pts,None,I,(0,1,0),tex)
            for i,d in [(0,-1),(-1,1)]:
                m.face([prev[i],ring[i],(x,bottom,z+w*d),(prev[i][0],bottom,z+w*d)],
                       shade(shade0,.81),I,(0,0,d))
        if u in (0,1.):
            for j in range(1,len(ring)):
                m.face([ring[j-1],ring[j],(x,bottom,ring[j][2]),(x,bottom,ring[j-1][2])],
                       shade(shade0,.9),I,(1 if u else -1,0,0))
        prev=ring


@lru_cache(None)
def _socket(old):
    im=material('d8cebf' if old else 'dadfe2','metal',174,89,.28)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,172,87),8,outline='#535b62',width=3)
    d.rounded_rectangle((13,10,77,78),8,fill='#f2ede2',outline='#736b60',width=2)
    d.line((44,26,44,42),'#2f3542',6)
    for s in (-1,1):d.line((44+s*21,48,44+s*13,63),'#2f3542',6)
    d.rounded_rectangle((91,13,151,73),6,fill='#424c57')
    if old:
        d.rounded_rectangle((98,21,141,64),5,'#ebe6d7')
        d.line((110,29,131,29),'#648578',6)
    else:
        for i in (22,45):d.rounded_rectangle((99,i,142,i+17),5,'#121e26',outline='#bac7c9',width=2)
        for i in (27,50):d.line((107,i,136,i),'#64bed3',4)
    screws(d,[(8,43),(163,43)],3)
    return im


def module(m,x,y,z,d,old=False):
    p=tile(m,'supply',_socket,old)
    m.box(x-.097,y-.048,z+d*.008,x+.097,y+.048,z-d*.008,'706f69',I)
    m.face(end(-d,z-d*.01,y,.191,.093,x),None,I,uv=p)


def hardware(m,s,t,z,x,y,color,count=2,depth=.235):
    """Soft welt along a vinyl end and a short formed handle at the aisle."""
    paint=color.split('@')[0]
    metal='acaeaa'
    bend(m,[(s*(x-.012),y+h,z+t*d) for h,d in ((-.321,.026),(-.296,.005),
          (-.154,.008),(-.127,.035),(-.124,.095),(-.146,depth*.67))],
         .012,metal,n=7)
    width=(1.291-x)/count
    for j in range(count):
        mid=s*(x+width*(j+.5))
        m.face(end(t,z+t*depth,y-.211,width-.026,.075,mid),shade(paint,.9),I)
        m.face(end(t,z+t*(depth+.001),y-.189,width-.062,.009,mid),'c8bfae',I)
