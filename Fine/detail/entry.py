"""Saloon faces of the city stock's moving plug doors.

All trim lives in the appropriate door group. Keep the inner relief behind
the door gasket during plug-out and entirely off the platform hit surface.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from .parts import material, screws, label, side, tile, shade

_HK={'hkm','hkq','hkt','hkt2','lr1','lr5'}
_TRAD=_HK|{'tp301','tp381','khred','tcgreen','tyexp','tyloc','tpbr','tpyel','khlrt','dhlrt'}


@lru_cache(None)
def _warning(traditional,edge,old,hk):
    """On glass the warning is backed by an opaque strip, never a separate
    translucent card. One icon for the moving edge, one for the lower panel."""
    im=Image.new('RGB',(320,72),'#3c3328' if old else '#34393a')
    d=ImageDraw.Draw(im)
    gold='#e8c88c' if old else '#fcd251'
    panel='#f7f0d8' if old else '#fff5d5' if hk else gold
    ink='#523622' if old else '#1b2b36'
    d.rounded_rectangle((1,1,318,70),5,panel)
    d.rounded_rectangle((5,5,314,66),3,outline='#95753d' if old else '#c3993b')
    if edge:
        zh='小心夾手' if traditional else '当心夹手'
        en='MIND YOUR HANDS'
        d.polygon(((13,59),(39,12),(65,59)),fill=ink)
        d.line((39,30,39,43),panel,width=5)
        d.ellipse((36,48,42,54),panel)
    else:
        zh='請勿倚靠車門' if traditional else '请勿倚靠车门'
        en='DO NOT LEAN ON DOORS'
        d.line((51,17,51,53),ink,3)
        d.ellipse((33,18,42,27),ink)
        d.line([(39,30),(34,42),(24,49)],ink,5)
        d.line([(39,31),(47,34),(50,29)],ink,4)
        d.ellipse((13,10,65,62),outline='#ab3924',width=4)
        d.line((22,18,57,54),'#ab3924',4)
    label(d,189,23,zh,29,ink,225)
    label(d,189,52,en,14,ink,225)
    return im


@lru_cache(None)
def _panel(theme):
    """Draw the pressed field inside the return flange, with horizontal
    brushed grain on the steel versions and two inset rails on varnished wood."""
    w,h=208,234
    wood=theme in ('oak','teak')
    base={'steel':'b4bec3','cream':'d9d9d0','cool':'bec7cb','blue':'b3bdc3',
          'oak':'9a6239','teak':'785133'}[theme]
    im=material(base,'wood' if wood else 'metal',w,h,.88 if wood else .32)
    p=np.asarray(im,dtype='f')
    y,x=np.mgrid[0:h,0:w]
    d=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))
    a=(.89+.084*(1-np.exp(-d/10))+.082*np.exp(-((x-y*.32-24)/43)**2)
       +.045*np.exp(-((x-y*.32-171)/21)**2)-.085*(y/h)**8)
    if not wood:
        a+=.009*np.cos(y*2.8)
    im=Image.fromarray((p*a[:,:,None]).clip(0,255).astype('uint8'))
    dr=ImageDraw.Draw(im)
    if theme in ('steel','oak','teak','cream'):
        r=11 if wood else 18
        for k,c in ((0,shade(base,.7)),(2,shade(base,1.,22)),(5,shade(base,.8)),(6,shade(base,1.09))):
            dr.rounded_rectangle((11+k,13+k,196-k,220-k),max(3,r-k),outline='#'+c,width=2)
        if wood:
            dr.line((20,104,188,104),'#543923',5)
            dr.line((20,109,188,109),'#c79661',3)
    else:
        for j in range(5):
            X=19+j*9
            dr.line((X,152,X,202),'#96a1a4',3)
            dr.line((X-1,151,X-1,200),'#c8cbcd')
        dr.line((12,218,195,218),'#8a989d',1)
    screws(dr,[(7,8),(200,8),(7,225),(200,225)],2)
    return im


@lru_cache(None)
def _trim(wood):
    im=material('946038' if wood else 'b7c0c2','wood' if wood else 'metal',40,298,.58)
    d=ImageDraw.Draw(im)
    for x,c in ((1,'55483d' if wood else '667179'),(5,'c29865' if wood else 'dde3df'),
                (33,'664732' if wood else '929ca2'),(38,'d1a46b' if wood else 'e7eeef')):
        d.line((x,0,x,297),'#'+c,2)
    screws(d,[(20,11),(20,286)],3)
    return im


@lru_cache(None)
def _grip(old):
    im=material('c5a56a' if old else 'bdc6c8','metal',72,160,.64)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((2,2,69,157),7,outline='#59554c' if old else '#46545b',width=4)
    d.rounded_rectangle((12,26,59,135),11,fill='#3d332d' if old else '#303942')
    d.rounded_rectangle((22,31,50,130),8,outline='#ceab69' if old else '#b6c0c4',width=5)
    d.line((25,39,25,123),'#fce3b4' if old else '#ebefee',2)
    screws(d,[(36,14),(36,146)],3)
    return im


@lru_cache(None)
def _hazard(local):
    im=Image.new('RGB',(50,286),'#f9d75e')
    d=ImageDraw.Draw(im)
    for y in (-10,268):
        for j in (0,21):
            d.polygon(((0,y+j),(50,y+j+19),(50,y+j+29),(0,y+j+10)),'#212a31')
    d.rectangle((0,36,49,250),fill='#f9d75e')
    for j,ch in enumerate('小心夾手' if local else '当心夹手'):
        label(d,25,72+j*46,ch,34,'#222831',46)
    return im


def finish(m,key,unit,s,z,h,t,group,low,high):
    """h is one leaf width, t is the longitudinal direction of travel."""
    old=unit.get('kind')=='heritage'
    local=key in _TRAD
    hong_kong=key in _HK
    middle=z+t*(h*.5-.0015)
    span=h-.063
    def image(center,y,w,height,x,art):
        m.face(side(-s,center,y,w,height,s*x),None,group,uv=art)
    # Stile and lower panel are narrower than the gasket on both edges.
    if old:
        theme='teak' if hong_kong else 'oak'
    elif hong_kong or key.startswith(('sh','gz','bj')):theme='steel'
    elif unit.get('kind') in ('tram','sky') or key.startswith(('cd','cq','sz')):theme='cream'
    elif local:theme='blue'
    else:theme='cool'
    trim=tile(m,'door extrusion',_trim,old)
    for u in (.052,h-.052):
        image(z+t*u,1.997,.033,1.839,1.353,trim)
    # A genuine through-opening for the glass is preserved. In particular
    # the threshold of a low-floor tram is too short for a recessed panel.
    H=low-1.098
    if H>.24:
        image(middle,1.079+H/2,span-.052,H,1.353,tile(m,'door pressing',_panel,theme))
    if old:
        cap='aa7b44' if hong_kong else 'c59c5c'
        for y in (1.11,low-.019,high+.026,2.904):
            m.box(s*1.349,y-.012,middle-span/2,s*1.355,y+.012,middle+span/2,cap,group)
        # An inlaid finger cup with brass returns stays close enough to
        # slide over the fixed exterior without crossing a window.
        image(z+.106*t,1.326,.081,.165,1.348,tile(m,'door cup',_grip,True))
    elif not unit.get('luggage'):
        # Narrow black stripes on the aluminium edge remain visible from
        # the platform even when the leaf is fully open.
        m.face(side(s,z+t*.047,2.308,.03,.229,1.437*s),None,group,
               uv=tile(m,'pinch stripe',_hazard,local))
        if low>1.355:
            image(z+.104*t,1.273,.054,.126,1.348,tile(m,'door cup',_grip,False))
        if t!=s:
            m.face(side(-s,z+t*h*.48,2.871,.071,.056,s*1.35),'838f92',group)
            m.disc((s*1.348,2.871,z+t*h*.48),(-s,0,0),.021,'4e5b62',group,n=9)
            m.face(side(-s,z+t*h*.48,2.871,.022,.005,s*1.347),'c4cac7',group)
    # The printed side of the door is readable from the passenger aisle.
    w=min(.382,span-.069)
    y=min(1.694,low-.101) if low>1.4 else 1.698
    art=tile(m,'inner door warning',_warning,local,t!=s and not old and not hong_kong,old,hong_kong)
    image(middle,y,w,w*.225,1.345,art)
