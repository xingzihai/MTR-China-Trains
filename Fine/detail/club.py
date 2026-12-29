"""Business-class pods with returned shells, reading lights and seat controls."""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from math import sin,cos,pi
from PIL import Image,ImageDraw
import numpy as np
from .parts import (I,L,SILVER,DARK,tile,turned,relief,label,end,flat,bend,
                    side,material,shade,uvpoint)
from .upholstery import _loft,headrest

LEATHER='80323e'
BOLE='693c35@wood'
PIPING='f4e6c7'
METAL='cfad73'


@lru_cache(None)
def _quilt(light):
    c='e5cfb3' if light else LEATHER
    im=material(c,'leather',148,228,.46)
    data=np.asarray(im,dtype='f')
    y,x=np.mgrid[0:228,0:148]
    t=np.minimum(abs(((x-y*.656)%39)-19.5),abs(((x+y*.656)%39)-19.5))
    light=(1.025-.147*np.exp(-t*t*.066)-.11*(t<.85)
           -.205*(abs(x-74)/74)**5-.136*((y-114)/114)**6+.044*np.cos(.026*y))
    data*=light[:,:,None]
    data+=((t<.94)&(y%6<3))[:,:,None]*29.
    return Image.fromarray(data.clip(0,255).astype('uint8'))


@lru_cache(None)
def _remote():
    im=Image.new('RGB',(72,236),'#192432')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,70,234),11,outline='#d7b57c',width=3)
    for row in range(4):
        j=row*54+9
        d.rounded_rectangle((10,j,62,j+48),7,'#253745')
        col='#ffda96' if row==2 else '#d0f4ec'
        if row==0:
            d.ellipse((27,j+12,45,j+30),outline=col,width=3)
            d.line((33,j+26,35,j+36,40,j+36,41,j+27),col,3)
            for i in range(7):
                a=i*pi/6+pi
                d.line((36+13*cos(a),j+21+13*sin(a),36+16*cos(a),j+21+16*sin(a)),col,2)
        elif row==3:
            d.line((21,j+20,21,j+32,49,j+32,49,j+27),col,4)
            d.ellipse((30,j+9,40,j+19),fill=col)
        else:
            t=13 if row==1 else 24
            d.line((15,j+t,26,j+31,47,j+31,55,j+38),col,4)
            d.ellipse((13,j+t-9,21,j+t-1),fill=col)
    return im


@lru_cache(None)
def _welcome(brand):
    w,h=280,167
    im=Image.new('RGB',(w,h),'#152731')
    d=ImageDraw.Draw(im)
    for r in range(180,0,-1):
        d.ellipse((-80-r,-60-r,-80+r*2,-60+r),fill='#'+shade('305270',1.26-.85*r/180))
    for j in range(4):
        d.line([(x,131+6*j+round(12*sin(x*.017+j*.21))) for x in range(w)],
               ('#e5ca91','#b2915c','#496f85','#537d83')[j],2)
    label(d,140,52,brand,34,'#f8e8c7',235)
    label(d,140,93,'欢迎乘车    WELCOME',20,'#e7ece8',255)
    return im


def shell(m,P):
    # Sweep the return wings toward the armrests, bringing the head-end
    # curves inwards. Each side has a solid wall with an inside and outside.
    ribs=[(1.058,1.,.383,.419,-.382),(1.687,1.,.421,.452,-.38),
          (1.754,1.,.427,.46,-.354),(1.81,1.,.43,.465,-.255),
          (1.912,1.,.431,.469,-.036),(2.183,1.,.426,.464,.067),
          (2.241,.995,.411,.451,.091),(2.278,.971,.389,.431,.122),
          (2.301,.926,.359,.408,.176),(2.31,.885,.329,.381,.251)]
    prev=None
    for j,(h,k,inside,outside,edge) in enumerate(ribs):
        half=[(.218*k,edge+.014),(.235*k,edge),(.246*k,edge+.006),(.255*k,edge+.03),
              (.255*k,outside-.084),(.249*k,outside-.051),(.236*k,outside-.029),
              (.209*k,outside-.011),(.168*k,outside),(-.168*k,outside),
              (-.209*k,outside-.011),(-.236*k,outside-.029),(-.249*k,outside-.051),
              (-.255*k,outside-.084),(-.255*k,edge+.03),(-.246*k,edge+.006),
              (-.235*k,edge),(-.218*k,edge+.014),(-.218*k,inside-.046),
              (-.21*k,inside-.023),(-.19*k,inside-.008),(-.157*k,inside),
              (.157*k,inside),(.19*k,inside-.008),(.21*k,inside-.023),(.218*k,inside-.046)]
        ring=[P(x,h,t) for x,t in half]
        if prev:
            for i in range(len(ring)):
                c='d9c4ab' if i in (3,4,14,15) else 'c9b69c' if i==0 or i>=18 else 'ecdeca'
                if i in (8,9,10):c='764941'
                if i in (2,16) or j==9:c=METAL
                if i in (4,14) and j==1:c=BOLE
                m.face([prev[i-1],ring[i-1],ring[i],prev[i]],c,I)
        if j in (0,len(ribs)-1):
            # Cap both ends of the U, never spanning the passenger opening.
            pairs=((0,25),(25,25),(25,25),(25,24),(24,23),(23,22),(22,22),(22,21))
            for k,(t1,t2) in enumerate(pairs):
                for rev in (False,True) if k<7 else (False,):
                    def pick(i):return ring[(17-i)%26] if rev else ring[i]
                    panel=[k+1,k+2,t2]+([] if t1==t2 else [t1])
                    m.face([pick(i) for i in panel],PIPING if j else '8b755e',I,
                           (0,1 if j else -1,0))
        prev=ring


def pod(m,x,z,d,stretch=False):
    def P(u,y,t):return (x+u*d,y,z+t*d)
    def block(l,r,y,h,a,b,c,g=I):
        m.box(*P(l,y,a),*P(r,h,b),c,g)
    ink='b9a28a' if stretch else LEATHER
    shell(m,P)
    block(-.222,.222,1.066,1.409,-.396,.33,BOLE)
    block(-.189,.189,1.013,1.091,-.359,.356,'493432')
    relief(m,lambda u,v,h:P(u,1.39+h,-.061-v),.421,.794,.044,.108,
           ('dfc9ac' if stretch else LEATHER)+'@leather',ink,segments=4,seal=True)
    mat=tile(m,'quilt',_quilt,stretch)
    _loft(m,P,[(1.434,.192,.063,.243),(1.516,.209,.054,.282),(1.713,.204,.104,.327),
               (2.064,.197,.156,.37),(2.176,.184,.179,.351),(2.226,.147,.209,.311)],
          ink,ink,mat,None)
    # Distinct leather neck cushion and linen cover.
    headrest(m,P,.472,'863344' if stretch else LEATHER,'963a34',True,2.242,.232)
    for t in (-1,1):
        block(t*.158,t*.222,1.346,1.694,-.345,.221,'f1dfc8')
        f=lambda u,v,h:P(.191*t+u,1.691+h,-.068-v)
        relief(m,f,.079,.583,.026,.052,BOLE,'b78c67',I,segments=3)
        if t==1:
            m.face([f(a,b,.054) for a,b in ((-.031,.178),(-.031,-.061),(.031,-.061),(.031,.178))],
                   None,L,(0,1,0),tile(m,'pod controls',_remote))
        else:
            m.disc(P(t*.191,1.746,-.203),(0,1,0),.034,METAL,I)
            m.disc(P(t*.191,1.748,-.203),(0,1,0),.028,'392e2d',I)
        block(t*.211,t*.22,1.781,1.913,.045,.146,'4d3632')
        m.face(side(-d*t,z+.1*d,1.852,.073,.067,x+t*d*.21),'d8ba84',I)
    turned(m,P(.222,2.14,.151),(-d,-.33,-.37*d),
           [(0,.032,'9c805a'),(.033,.034,METAL),(.053,.03,DARK),(.055,.026,'fff9ed')],I,10)
    m.disc(P(.17,2.122,.132),(-d,-.3,-.37*d),.019,'fff4d0',L)
    # Back-of-seat monitor, anodised bezel, tray release, and leather insert.
    relief(m,lambda u,v,t:P(u,1.912+v,.448+t),.327,.218,.022,.04,DARK,'b59568',segments=3)
    m.face(end(d,z+d*.49,1.917,.297,.18,x),None,L,
           uv=tile(m,'salutation',_welcome,m.profile['number'].split('-')[0]))
    relief(m,lambda u,v,t:P(u,1.584+v,.428+.06*v+t),.318,.279,.02,.034,'895548@wood','4c3b32',segments=3)
    bend(m,[P(u,y,.465+t) for u,y,t in ((-.09,1.674,-.016),(-.08,1.674,.029),
                                        (.08,1.674,.029),(.09,1.674,-.016))],.009,SILVER,n=7)
    if stretch:
        block(-.186,.186,1.057,1.281,-.663,-.48,BOLE)
        relief(m,lambda u,v,t:P(u,1.271+t,-.572-v),.424,.221,.034,.087,
               'a27c63@leather',ink,segments=3,seal=True)
