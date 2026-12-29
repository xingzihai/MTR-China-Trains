"""Underfloor enclosures, return grilles, roof fans and connector hardware.

Hatches take measured edge coordinates of each existing equipment bay. Geometry
defines the edge, latch and sill. Stencils, punched mesh, ribbing and lock
slots live on the face UVs and share texels across the cars of a set.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from math import pi,cos,sin,sqrt
import numpy as np
from PIL import Image, ImageDraw
from .parts import (B,DARK,flat,side,screws,material,tile,uvpoint,relief,turned,
                    label,bend,shade,rgb)


@lru_cache(None)
def _mesh(wide):
    w,h=(384,132) if wide else (220,170)
    image=material('424d55','metal',w,h,.64)
    d=ImageDraw.Draw(image)
    d.rounded_rectangle((1,1,w-2,h-2),5,outline='#889299',width=3)
    d.rounded_rectangle((4,4,w-5,h-5),3,outline='#1c232d',width=3)
    for y in range(9,h-9,6):
        for x in range(9+(y//6%2)*4,w-9,8):
            d.ellipse((x-2,y-2,x+2,y+2),'#182027')
            d.arc((x-2,y-1,x+2,y+3),20,160,'#879198')
    for x in range(w//4,w,w//4):
        d.line((x,8,x,h-9),'#2f3d44',4)
        d.line((x+2,7,x+2,h-8),'#748187',1)
    screws(d,[(x,y) for x in (6,w-7) for y in (6,h-7)],2)
    return image


@lru_cache(None)
def _release():
    im=material('525c63','metal',88,54,.58)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((2,1,85,52),5,outline='#222d32',width=3)
    d.rounded_rectangle((7,5,80,48),5,outline='#9ba8b2',width=2)
    d.rounded_rectangle((9,7,78,46),6,'#1a262b')
    d.rounded_rectangle((13,11,73,40),5,'#8b969e',outline='#cbd4d8',width=2)
    d.ellipse((17,15,38,36),'#333a40')
    d.polygon([(27,17),(20,31),(34,31)],fill='#cdd3d6')
    d.rectangle((45,16,69,34),'#485255')
    d.line((52,18,52,33),'#ab3932',5)
    d.line((46,23,68,23),'#c8d2d5',2)
    return im


@lru_cache(None)
def _plate(kind):
    choices=(('辅助电源','AUXILIARY'),('冷却单元','COOLING'),('蓄电池','BATTERY'),
             ('制动控制','BRAKE UNIT'),('控制箱','CONTROL'),('空气过滤','FILTER'))
    title,code=choices[kind]
    im=material('d6d7c8','metal',184,85,.18)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,183,84),outline='#313c40',width=4)
    d.line((47,42,175,42),'#354447',2)
    d.rectangle((7,7,42,77),fill='#28414c' if kind%2 else '#e9b934')
    if kind in (0,2,4):
        d.polygon([(26,12),(17,42),(24,42),(17,68),(35,33),(27,33),(34,12)],'#293034')
    else:
        for y in range(19,71,15):
            d.line((12,y,37,y),fill='#dce6e9',width=3)
            d.line((13,y+4,37,y+4),fill='#9ab3bc',width=1)
    label(d,111,22,title,26,'#20282f',122)
    label(d,111,59,code,18,'#263640',124)
    return im


@lru_cache(None)
def _tag(code):
    im=material('232f36','metal',264,93,.47)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((3,3,260,89),3,outline='#959d9c',width=2)
    d.line((19,49,246,49),'#8d9b9f',2)
    label(d,132,25,code,29,'#edf0e9',217)
    label(d,132,65,'powered by xingzihai',19,'#b6cad3',220)
    screws(d,[(10,16),(10,76),(253,16),(253,76)],3)
    return im


def tag(m,s,x,z,y,width=.312,number=None):
    """Small anodised equipment label with the vehicle's own designation."""
    code=str(number or m.profile.get('number') or m.profile.get('key','MTR')).strip()
    m.face(side(s,z,y,width,width*.35,x*s),None,B,uv=tile(m,'builder',_tag,code))


def louvre(m,s,x,z,y,w,h,n=4,bright=False):
    m.face(side(s,z,y,w,h,s*x),None,B,uv=tile(m,'mesh',_mesh,w>h*2.1))
    d=1 if y>.93 else -1
    for j in range(n):
        cy=y+h*((j+.5)/n-.5)
        k=min(.016,h/n*.194)
        c='879199' if bright else '5c666c'
        # Return the slat forward; its metal edge catches the shallow light.
        m.face([(s*(x+q),cy+a,z+w*b) for a,b,q in
                ((k,-.477,.002),(-k,-.477,.011),(-k,.477,.011),(k,.477,.002))],
               c,B,(s,1,0))
        m.face(side(s,z,cy-k,.953*w,k*.48,s*(x+.0115)),
               'b8c0c5' if bright else '879198',B,(s,0,0))


def bay(m,s,x,z,y,w,h,index,vent=False,handle=True,maker=False):
    """Fit within a fixed-size equipment door, leaving the door gap clear."""
    if w<.274 or h<.115:return
    w,h=w-.021,h-.011
    old=m.profile.get('series') in ('heritage','coach')
    def rect(z0,y0,sz,sy,c,depth):
        m.face(side(s,z0,y0,sz,sy,s*(x+depth)),c,B)
    high=y+h*.5
    low=y-h*.5
    edge='989f9d' if old else 'b9c2c5'
    # Lower sill, painted gasket and a pair of hinge knuckles.
    rect(z,low+.014,w-.009,.006,'485057',.002)
    rect(z,high-.013,w-.008,.005,edge,.002)
    for t in (-1,1):
        pos=z+t*w*.377
        rect(z+t*(w*.5-.011),y,.005,h-.034,'454b4c' if old else '596166',.0025)
        rect(pos,low+.024,min(.106,w*.2),.015,'3a4247',.004)
        rect(pos,low+.027,min(.084,w*.163),.008,edge,.0055)
        if handle and w>.534:
            p=z+t*(w*.5-.075)
            m.face(side(s,p,high-.056,.081,.048,s*(x+.004)),None,B,
                   uv=tile(m,'hatch',_release))
            m.box(s*(x+.002),high-.078,p-.023,s*(x+.011),high-.071,p+.023,'778189')
    if vent and w>.55:
        louvre(m,s,x+.003,z,y-.003,w-.274,h-.071,5 if h>.29 else 3,True)
    elif maker and w>.79 and h>.189:
        tag(m,s,x+.005,z,y,.298 if h>.21 else .242)
    elif w>.61 and h>.154:
        t=index%6
        v=min(.207,w*.24,h*1.06)
        m.face(side(s,z+s*(w*.5-.173-v*.5),y,v,v*.463,s*(x+.005)),None,B,
               uv=tile(m,'service',_plate,t))
        if w>=1.025:
            rect(z-s*.183,y-.01,.137,.023,'475258',.003)
            for j in (-1,1):rect(z-s*.183+j*.023,y-.01,.009,.019,edge,.004)
    elif w>.31:
        m.face(side(s,z,y,.081,.048,s*(x+.003)),None,B,uv=tile(m,'hatch',_release))


@lru_cache(None)
def _fan():
    """Stator, curved rotor blades, cast hub and wire-mesh finger guard."""
    size=624
    y,x=np.mgrid[0:size,0:size]
    x,y=(x+.5-size/2)/(size/2),(y+.5-size/2)/(size/2)
    r=np.hypot(x,y)
    a=np.arctan2(y,x)
    phase=(a*.5/pi*11-.662*r**1.57)%1
    mask=(phase>.12)&(phase<.714)&(r<.897)
    c=np.array(material('1b262d','metal',size,size,.67),dtype='f')
    c+=mask[...,None]*((.6+.41*np.cos((phase-.15)*5)+.22*r)[...,None]*np.array([53,61,64]))
    c+=(r>.92)[...,None]*np.array([54,52,54])
    c+=(74*np.exp(-((r-.946)*73)**2))[...,None]
    im=Image.fromarray(c.clip(0,255).astype('uint8'))
    d=ImageDraw.Draw(im)
    for radius in range(57,296,16):
        for shift,ink,w in ((3,'#1f2529',6),(0,'#788287',4),(-1,'#abb6ba',1)):
            d.ellipse((312-radius+shift,312-radius+shift,312+radius+shift,312+radius+shift),
                      outline=ink,width=w)
    for j in range(16):
        theta=pi*j/8
        x,y=cos(theta),sin(theta)
        d.line((312+x*43,312+y*43,312+x*288,312+y*288),'#77848a',5)
        d.line((311+x*43,311+y*43,311+x*288,311+y*288),'#b4babe',1)
    for r,c in ((66,'#202a30'),(57,'#68767e'),(48,'#8b989d')):
        d.ellipse((312-r,312-r,312+r,312+r),fill=c)
    screws(d,[(312+38*cos(j*pi/3),312+38*sin(j*pi/3)) for j in range(6)],5)
    return im.resize((312,312),Image.Resampling.LANCZOS)


def fan(m,z,y,r,bridges=True,x=0):
    """Recessed rotor and grille below three protective crossbars."""
    axis=(0,1,0)
    turned(m,(x,y,z),axis,[(0,r,'38434b'),(.019,r,'66727b'),(.023,r*.985,'b7c1c6'),
                          (.023,r*.93,'818e94'),(.015,r*.914,'333d42')],B,32,False)
    art=tile(m,'fan',_fan)
    ring=m._ring((x,y+.016,z),axis,.918*r,32)
    m.face(ring,None,B,axis,[uvpoint(art,.5+(u-x)/(r*1.836),.5+(v-z)/(r*1.836)) for u,_,v in ring])
    if bridges:
        for f in (-.465,0,.465):
            half=r*sqrt(1-f*f)
            m.box(x-half,y+.022,z+r*f-.011,x+half,y+.031,z+r*f+.011,'858e93')
    for j in range(8):
        a=(j+.5)*pi/4
        X,Z=x+r*.961*cos(a),z+r*.961*sin(a)
        m.disc((X,y+.025,Z),axis,min(.011,r*.024),'c9cfd1',B,n=6)


def cover(m,z,y,w,d):
    """Separate cap rails, seam returns, lifting sockets and a data decal."""
    if d<.92:return
    for s in (-1,1):
        x=s*(w*.5-.046)
        m.box(x-.018,y,z-d*.5+.062,x+.018,y+.013,z+d*.5-.062,'738188')
        for t in (-1,1):
            cx=s*(w*.5-.129)
            cz=z+t*(d*.5-.132)
            m.face(flat(cz,cx,.098,.129,y+.003),'74818a',B)
            m.face(flat(cz,cx,.071,.071,y+.006),None,B,uv=tile(m,'hatch',_release))
        for j in (-1,0,1):
            m.face(flat(z+j*d*.25,x-.055*s,.016,.154,y+.004),'616b74',B)
    if w>1.21:
        m.face(flat(z-d*.421,-w*.343,.199,.093,y+.004),None,B,uv=tile(m,'service',_plate,1))
    for x in (-.412*w,.412*w):
        m.face(flat(z,x,.008,d-.224,y+.003),'707c82',B)


def grille(m,x,y,z,w,d,n=12):
    m.face(flat(z,x,w,d,y),None,B,uv=tile(m,'mesh',_mesh,w>d*2.1))
    for j in range(n):
        loc=z+d*((j+.5)/n-.5)
        h=min(.024,d/n*.21)
        m.face([(x+w*a,y+b,loc+u*h) for a,b,u in
                ((-.5,.002,-1),(-.5,.021,1),(.5,.021,1),(.5,.002,-1))],
               '7c858b',B,(0,1,0))
        m.face(flat(loc+h,x,w,.009,y+.022),'b4bcbf',B)
