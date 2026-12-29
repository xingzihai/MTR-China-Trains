"""Passenger-facing fixtures. The aisle, exits and MTR wall contacts stay clear."""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from math import ceil, pi, cos, sin
from PIL import Image, ImageDraw
import numpy as np
from .parts import (I, L, DARK, SILVER, label, flat, side, end, tile, relief, screws,
                    shade, rgb, material, turned, uvpoint, bend)


@lru_cache(None)
def _return(old):
    im=material('d1c9b9' if old else 'd0d4d3','metal',288,118,.24)
    d=ImageDraw.Draw(im)
    for margin,c in [(0,'#737571'),(2,'#fcf9ed'),(6,'#9c9f9e'),(8,'#f4f2eb')]:
        d.rounded_rectangle((margin,margin,287-margin,117-margin),9,outline=c,width=2)
    for y in range(16,104,8):
        for x in (18,105,192):
            d.rounded_rectangle((x,y,x+77,y+5),2,'#494b4d')
            d.line((x+2,y+1,x+75,y+1),'#717675')
            d.line((x+2,y+6,x+75,y+6),'#ffffff')
    screws(d,[(12,12),(275,12),(12,105),(275,105)])
    return im


@lru_cache(None)
def _speaker(old):
    c='dbcdb1' if old else 'dcdedb'
    im=material(c,'metal',124,124,.11)
    d=ImageDraw.Draw(im)
    for r,c in [(61,'#a6a29b'),(58,'#faf7ee'),(50,'#898e8e'),(48,'#fcf9f0')]:
        d.ellipse((62-r,62-r,62+r,62+r),outline=c,width=2)
    for r in range(0,47,5):
        k=max(1,int(2*pi*r/5))
        for i in range(k):
            x=round(62+r*cos(2*pi*i/k)); y=round(62+r*sin(2*pi*i/k))
            d.ellipse((x-2,y-2,x+2,y+2),'#4b555d')
            d.line((x-1,y+2,x+1,y+2),'#f8f8f3')
    return im


@lru_cache(None)
def _flute(warm):
    base=np.array([255,238,203] if warm else [240,248,255],dtype='f')
    v,x=np.mgrid[0:80,0:288]
    # A fine opal lens with a rolled aluminium shoulder.
    t=abs(v/79-.5)*2
    k=1.026-.118*t**5-.038*(x%6<.9)-.14*((x<2)|(x>285))
    im=Image.fromarray((k[:,:,None]*base).clip(0,255).astype('uint8'))
    d=ImageDraw.Draw(im)
    for y,c in ((0,'#9a9d98'),(2,'#fdfdf7'),(77,'#fdfdf7'),(79,'#898f94')):
        d.line((0,y,287,y),c,2)
    return im


@lru_cache(None)
def _beam(old):
    im=Image.new('RGB',(212,44),'#8d8a7e' if old else '#8a9aa1')
    d=ImageDraw.Draw(im)
    for y in (5,17,29):
        d.rounded_rectangle((3,y,208,y+7),3,'#343c3e')
        d.line((7,y+1,204,y+1),'#272c30')
        d.line((4,y+8,207,y+8),'#d2d8d7',2)
        for x in range(16,205,36):
            d.line((x,y,x+3,y+6),'#a7a9a7',2)
    return im


def _strip(m,z,x,w,h,y,art,g=I):
    # The picture runs along the car, not across it.
    p=flat(z,x,w,h,y,-1)
    m.face(p,None,g,(0,-1,0),art[1:]+art[:1])


def ceiling(m,a,b,rail=False,old=False,warm=False,compact=False):
    if b-a<1.77:return
    n=max(1,round((b-a)/2.11))
    pitch=(b-a)/n
    y=3.136 if rail else 3.143
    warm=warm or old
    sand='b0a088' if old else 'a8b0b1'
    lens=tile(m,'cell diffuser',_flute,warm)
    ducts=tile(m,'supply damper',_beam,old)
    grill=tile(m,'return grille',_return,old)
    speaker=tile(m,'PA speaker',_speaker,old)
    # The centre return-air modules alternate with circular PA grilles.
    for j in range(n):
        z=a+pitch*(j+.5)
        for s in (-1,1):
            if rail:
                _strip(m,z,s*.707,.155,pitch-.002,3.096,lens,L)
                _strip(m,z,s*.53,.065,pitch-.01,3.119,ducts)
            else:
                _strip(m,z,s*.884,.248,pitch-.003,3.104,lens,L)
                _strip(m,z,s*.575,.105,pitch-.015,3.117,ducts)
        if j:
            z0=z-pitch/2
            if abs(z0)>.093:
                m.face(flat(z0,0,.97,.009,y-.011,-1),sand,I)
        if abs(z)<.34 or compact:continue
        if (j%3==1 or old and j%2==1):
            m.face(flat(z,0,.571,.217,y-.015,-1),None,I,uv=grill)
        elif j%3==2:
            m.face(flat(z,0,.165,.165,y-.012,-1),None,I,uv=speaker)
        if old:continue
        for s in (-1,1):
            x=s*(.378 if rail else .384)
            # Independent downlights, lit discs stay readable with no shaders.
            m.disc((x,y-.008,z),(0,-1,0),.048,'777d7e',I,12)
            m.disc((x,y-.011,z),(0,-1,0),.042,'dddcd5',I,12)
            m.disc((x,y-.013,z),(0,-1,0),.034,'fff2ce' if warm else 'fffef3',L,12)
    if not compact:
        for s in (-1,1):
            x=.444 if rail else .449
            m.face(flat((a+b)/2,s*x,.012,b-a-.01,y-.005,-1),sand,I)
            if rail:
                # A folded light cove, with two small radii and true return.
                profile=[(.447,y-.002),(.472,y-.008),(.5,y-.018),(.548,y-.041),
                         (.57,y-.047),(.589,y-.048),(.608,y-.046),(.63,y-.039)]
                for i,((x,h),(X,H)) in enumerate(zip(profile,profile[1:])):
                    col=('e0e0da','d4d3c8','c4c5bf','969d9c','747e83','b2b7b8','ebe7dc')[i]
                    if i==4:col='ebca87' if warm else 'd7dfdf'
                    m.face([(s*x,h,a),(s*x,h,b),(s*X,H,b),(s*X,H,a)],col,I,(0,-1,0))
                for j in range(n):
                    _strip(m,a+(j+.5)*pitch,s*.52,.044,pitch-.013,3.1,ducts)
    if not old and b-a>4.6 and not compact:
        for d,z in ((1,a+.64),(-1,b-.64)):
            if abs(z)<.38:continue
            x=.206*d
            turned(m,(x,y,z),(0,-1,0),[(0,.087,'d3d3ca'),(.025,.082,'d3d3ca'),(.034,.068,'acafac'),
                    (.039,.061,'505354'),(.067,.051,'253441'),(.086,.026,'15222d')],I,12)
            m.disc((x,y-.056,z+.054*d),(0,-.26,d),.019,'111822',I)
            m.disc((x,y-.056,z+.056*d),(0,-.26,d),.011,'5c879c',I)


@lru_cache(None)
def _hammer(traditional):
    im=Image.new('RGB',(88,188),'#b6342b')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((2,2,85,185),8,'#e7e5dd',outline='#f9eae1',width=3)
    d.rounded_rectangle((5,5,82,53),5,'#b13229')
    label(d,44,18,'安全錘' if traditional else '安全锤',19,'#fff2e6',71)
    label(d,44,39,'HAMMER',12,'#fce1d4')
    d.rounded_rectangle((15,60,73,178),8,'#8d8783')
    d.rounded_rectangle((18,63,70,174),7,'#5c5d5c')
    return im


def hammer(m,s,z,x=1.326,h=2.456):
    trad=m.profile.get('key') in ('emu900','emu800','emu3000','temu2000','temu1000','tw700t')
    art=tile(m,'emergency hammer',_hammer,trad)
    m.box(s*(x-.012),h-.159,z-.074,s*x,h+.159,z+.074,'b03b30',I)
    m.face(side(-s,z,h,.147,.317,s*(x-.014)),None,I,uv=art)
    m.box(s*(x-.04),h-.114,z-.025,s*(x-.012),h+.054,z+.025,'652c28',I)
    m.rod((s*(x-.045),h-.13,z),(s*(x-.045),h+.019,z),.018,'dc402a',I,7)
    m.rod((s*(x-.045),h+.019,z-.048),(s*(x-.045),h+.019,z+.048),.021,'ce3828',I,7)
    m.rod((s*(x-.045),h+.019,z-.056),(s*(x-.045),h+.019,z-.046),.012,'d7d7d5',I,7)
    for dy in (-.122,-.034):
        m.rod((s*(x-.045),h+dy,z),(s*(x-.045),h+dy+.012,z),.019,'862d23',I,6)


def pillars(m,s,panes):
    for i,((z,w),(Z,W)) in enumerate(zip(panes,panes[1:])):
        a,b=z+w*.5,Z-W*.5
        if b-a<.157:continue
        pos=(a+b)/2
        if (i==1 or len(panes)==2 or i==len(panes)-3 and i>2) and not (
                m.profile.get('role') in ('C','D') and s<0 and abs(pos)<3.36):
            hammer(m,s,pos)
        elif b-a>.175:
            m.box(1.318*s,2.458,pos-.011,1.328*s,2.584,pos+.011,'9f9e96',I)
            m.rod((1.322*s,2.478,pos),(1.272*s,2.478,pos),.009,'b6bcc0',I)
            m.rod((1.272*s,2.477,pos),(1.277*s,2.503,pos),.011,'8b9296',I)


@lru_cache(None)
def _blind(warm):
    im=material('e0d8c1' if warm else 'd3d5d1','fabric',184,54,.27)
    d=ImageDraw.Draw(im)
    for y in range(2,48,4):
        d.line((0,y,183,y),'#c1bbae' if warm else '#bdc1c1',1)
    d.line((0,49,183,49),'#fcfbf5',2)
    d.line((0,52,183,52),'#989994',2)
    return im


def blind(m,s,z,y,w,h):
    if w<.41:return
    low=y+h*.5-.027
    n=int(abs(217*z+13*s))
    drop=(.144 if n%13==0 else .08 if n%4==0 else .044)
    face=tile(m,'fabric blind',_blind,m.profile.get('premium',False))
    for t in (-1,1):
        m.face(side(t,z,low-drop/2,w-.113,drop,s*1.305),None,I,uv=face)
    m.box(1.292*s,low-drop-.015,z-w/2+.048,1.312*s,low-drop+.008,z+w/2-.048,'b3b0a8',I)
    m.box(1.283*s,low-drop-.027,z-.067,1.31*s,low-drop+.008,z+.067,'888b89',I)
    m.face(side(-s,z,low-drop-.008,.093,.012,s*1.281),'c5c5bf',I)


@lru_cache(None)
def _lcd(number,accent,traditional):
    """A static safety slide, intentionally independent of the live MTR sign."""
    w,h=480,192
    v=np.arange(h)/h
    base=np.array((21,55,82))+np.exp(-v**2*3.2)[:,None]*np.array((15,65,84))
    im=Image.fromarray(np.tile(base[:,None,:],(1,w,1)).astype('uint8'))
    d=ImageDraw.Draw(im)
    for i,(c,t) in enumerate((('#7ebac0',34),('#507f91',65),('#274d67',74))):
        p=[(x,round(88+19*sin(x*.026+i*1.85)+9*sin(x*.057+2*i)+.14*t)) for x in range(0,w+6,6)]
        d.polygon([(0,h),*p,(w,h)],c)
    d.rectangle((0,119,w,191),'#0e263b')
    d.rectangle((0,115,w,118),'#ffd388')
    d.polygon([(55,107),(72,98),(94,83),(122,77),(470,77),(470,105)],'#e8eeed')
    d.polygon([(80,95),(99,82),(121,79),(139,79),(118,87)],'#183248')
    d.polygon([(60,105),(98,94),(469,95),(469,99),(100,99)],'#'+accent)
    for i in range(146,468,24):
        d.rounded_rectangle((i,81,i+16,91),2,'#294c62')
    for x in (148,273,409):
        d.line((x,77,x,105),'#627784',2)
    d.line((49,108,479,108),'#182733',4)
    d.line((23,22,28,22),'#ffdb83',8)
    label(d,42,26,number,27,'#ffffff',334,anchor='lm')
    for x in range(383,454,12):
        d.polygon([(x,34),(x+7,19),(x+11,19),(x+4,34)],'#cbeae4')
    label(d,18,141,'請保管好隨身物品' if traditional else '请保管好随身物品',26,'#ffdf94',412,anchor='lm')
    label(d,18,173,'Keep your belongings with you',17,'#e1edf1',432,False,'lm')
    d.ellipse((395,126,451,182),outline='#82c3d5',width=3)
    d.rounded_rectangle((406,144,440,167),4,'#d4e6e8')
    d.rounded_rectangle((416,138,430,147),3,outline='#d4e6e8',width=3)
    for x in (414,431):d.line((x,146,x,162),'#658997',2)
    return im


def screens(m,a,b):
    k=m.profile.get('key','')
    if b-a<7 or k=='crh2eng':return
    accent=m.profile.get('accent','25526c')
    traditional=k in ('emu800','emu900','emu3000','temu1000','temu2000','tw700t')
    uv=tile(m,'safety',_lcd,m.profile.get('number','CR'),accent,traditional)
    for d,z in ((1,a+2.285),(-1,b-2.285)):
        if abs(z)<1.08:continue
        m.box(-.208,3.06,z-.024,.208,3.133,z+.024,'b3b5b1',I)
        m.box(-.407,2.727,z-.027,.407,3.069,z+.027,'3d4b54',I)
        def place(u,v,h):
            return (d*u,2.896+v+.075*h,z+d*(.021-.075*v+h))
        relief(m,place,.798,.346,.025,.034,'11191c','4c5659',I,segments=3)
        m.face([place(u,v,.036) for u,v in ((-.374,.15),(-.374,-.15),(.374,-.15),(.374,.15))],
               None,L,(0,0,d),uv)
        m.face(end(d,z+.070*d,2.733,.014,.006,d*.338),'aeeab5',L)
        m.face(end(-d,z-.029*d,2.934,.336,.113),None,I,uv=tile(m,'return grille',_return,False))


def rail(m,a,b,cr,racks):
    modern=cr and m.profile.get('series')=='express'
    compact=m.profile.get('key')=='crh2eng'
    ceiling(m,a,b,True,not modern,m.profile.get('premium',False),compact)
    if modern:screens(m,a,b)
    if not racks:return
    for s in (-1,1):
        # The rack-number band is kept entirely visible.
        m.rod((s*.847,2.846,a+.39),(s*.847,2.846,b-.017),.017,
              'b1babe' if cr else 'a58c62',I,9)
        m.face(side(-s,(a+b+.4)/2,2.878,b-a-.4,.009,s*.8364),
               '677685' if modern else '755a47',I)
        for j in range(int((b-a-.62)/1.224)):
            z=a+.81+j*1.224
            m.face(flat(z,1.209*s,.137,.184,2.837,-1),None,I,uv=tile(m,'PA speaker',_speaker,not cr))
            m.face(flat(z,1.09*s,.054,.142,2.836,-1),'575e5d',I)
            for p in (-1,1):
                m.disc((1.09*s,2.834,z+p*.036),(0,-1,0),.02,'ffe5b1',L,8)


@lru_cache(None)
def _exit(traditional):
    im=Image.new('RGB',(178,62),'#195646')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((2,2,175,59),5,outline='#d4ebdb',width=2)
    label(d,89,29,'出口   EXIT',23,'#f2ffef',155)
    return im


@lru_cache(None)
def _no_smoke():
    im=Image.new('RGB',(124,130),'#f5f2ea')
    d=ImageDraw.Draw(im)
    d.rectangle((35,54,91,62),'#263139')
    d.line((30,55,30,61),'#222b31',3)
    d.line((23,55,23,61),'#222b31',3)
    d.line([(25,48),(28,44),(31,37),(29,31),(22,23)],'#263139',3)
    d.ellipse((16,3,108,95),outline='#c23532',width=7)
    d.line((31,16,94,83),'#c23532',7)
    label(d,62,111,'NO SMOKING',14,'#414644',116)
    return im


def vestibule(m,z,d):
    """An open end screen between the seating and the entrance. The player
    retains the entire 0.74 m aisle and the full width of both exit paths.
    """
    key=m.profile.get('key')
    if key in ('crh2eng','crh6a','emu800','emu900') or m.profile.get('role') in ('U','S','V'):return
    p=z+.69*d
    premium=m.profile.get('premium')
    timber='774432@wood' if premium else 'c9c6b8'
    trim='d5b07b' if premium else '8b9c9f'
    for s in (-1,1):
        def block(x,y,o,X,Y,O,c):
            m.box(s*x,y,p+d*o,s*X,Y,p+d*O,c,I)
        # Rounded passage top, narrow smoked vertical window and kick plate.
        block(.525,1.007,-.042,1.296,1.8,.042,timber)
        block(.525,1.798,-.042,.634,2.746,.042,timber)
        block(.954,1.798,-.042,1.295,2.746,.042,timber)
        block(.525,2.746,-.042,1.296,2.826,.042,timber)
        block(.511,1.008,-.049,.547,2.804,.049,trim)
        block(.554,1.013,-.044,1.274,1.094,.044,'949e9e')
        for x in (.628,.963):
            block(x-.016,1.782,-.048,x+.005,2.756,.048,'505653')
        for sign in (-1,1):
            m.face(end(sign,p,2.274,.324,.954,.794*s),'6d98a673','glass',(0,0,sign))
            m.face(end(sign,p+.049*sign,2.691,.292,.01,s*.795),'e0ded5',I)
            m.face(end(sign,p+.049*sign,1.823,.292,.01,s*.795),'e0ded5',I)
            m.face(end(sign,p+.046*sign,2.406,.18,.189,1.117*s),None,I,uv=tile(m,'clean air',_no_smoke))
            bend(m,[(s*.576,y,p+sign*t) for y,t in
                    ((1.632,.037),(1.658,.079),(1.679,.092),(1.895,.092),(1.915,.079),(1.944,.037))],
                 .011,trim,n=6)
        for v in (1.815,2.742):
            block(.632,v-.013,-.049,.955,v+.013,.049,'62676a')
    m.box(-.836,2.791,p-.058,.836,3.082,p+.058,'46494b' if premium else '687175',I)
    m.box(-.805,2.811,p-.061,.805,3.061,p+.061,'26343c',I)
    for sign in (-1,1):
        m.face(end(sign,p+.064*sign,2.939,.377,.132),None,L,uv=tile(m,'exit',_exit,False))
        for t in (-1,1):
            bend(m,[(t*x,2.931+y,p+.065*sign) for x,y in ((.402,.032),(.437,0),(.402,-.032))],
                 .006,'b7f3df',g=L,n=5)
