"""Saloon return wall at the outer side of an EMU entrance."""
# SPDX-License-Identifier: AGPL-3.0-only
from PIL import Image, ImageDraw
from detail import information
from detail.parts import bend,side,label,tile,relief,shade,I


def _diagram(local,tint):
    """A general end/aisle pictogram rather than a fixed car or route number."""
    im=Image.new('RGB',(248,184),'#eeeae1')
    dr=ImageDraw.Draw(im)
    dr.rectangle((0,0,247,38),'#'+shade(tint,.58,11))
    label(dr,124,18,'車廂平面圖' if local else '车厢平面图',23,'white',210)
    dr.rounded_rectangle((14,54,233,126),13,'#fafaf4',outline='#374855',width=4)
    for x in range(52,202,14):
        for y in (63,103):
            dr.rectangle((x,y,x+7,y+13),'#85939a')
    for x in (31,214):
        dr.ellipse((x-6,84,x+6,96),'#237855')
        for t in (1,-1):
            y=90+t*24
            dr.line((x,90,x,y),'#217157',4)
            dr.polygon([(x,y+8*t),(x+8,y-5*t),(x-8,y-5*t)],'#217157')
    label(dr,68,152,'出口   EXIT',18,'#1d614a',95)
    dr.rectangle((134,142,152,162),'#85939a')
    label(dr,193,152,'SEAT',17,'#304b52',59)
    return im


def fit(m,s,z,d,clear):
    key=m.profile.get('key','')
    if clear<1.08 or clear>1.86 or key in ('crh2eng','crh6a','emu800','emu900'):return
    local=key in ('tw700t','emu3000','temu1000','temu2000')
    sign=m.profile.get('role') not in ('C','D','U','V','S')
    tint=m.profile.get('accent') or '275c84'
    trim='998262' if m.profile.get('premium') else '657580'
    def pt(u,h,x):return (s*x,h,z-d*u)
    def box(u,h,x,v,H,X,c):
        m.box(*pt(u,h,x),*pt(v,H,X),c,I)
    # The fixed wall panel is beyond the retracted door's *inner* edge.
    box(.523,1.005,1.306,clear-.071,3.061,1.331,'c8c7bd')
    box(.534,1.084,1.302,clear-.085,2.994,1.314,'e7e5dc')
    box(.529,1.012,1.296,clear-.080,1.095,1.312,'8c9396')
    box(.539,2.983,1.295,clear-.083,3.012,1.31,trim)
    for y in (1.285,2.659):
        box(.551,y-.052,1.287,.644,y+.052,1.311,trim)
        m.disc(pt(.599,y,1.286),(-s,0,0),.033,'aeb6b9',I)
    bend(m,[pt(.598,y,x) for y,x in ((1.285,1.30),(1.285,1.239),(1.292,1.217),
          (1.318,1.2),(1.337,1.197),(2.607,1.197),(2.632,1.202),
          (2.652,1.221),(2.659,1.24),(2.659,1.30))],.016,'aab6bf',n=8)
    for y in (1.37,2.558):
        m.rod(pt(.598,y,1.197),pt(.598,y+.022,1.197),.0178,trim,I,10)
    span=min(.39,clear-.802)
    u=.706+.5*span
    if sign:
        def loc(a,b,r):
            return (s*(1.303-r),2.693+b,z-u*d+s*a)
        relief(m,loc,span,span*.745,.009,.009,trim,trim,
               art=tile(m,'EMU vestibule',_diagram,local,tint))
    # Keep the SOS call unit below the diagram. The light is passive.
    information.call_button(m,s,z,.717,-d)
    # A separate, lower inspection door and key slot.
    box(.696,1.266,1.294,.708+span,1.878,1.305,trim)
    box(.706,1.277,1.288,.698+span,1.868,1.298,'d8d5c8')
    m.rod(pt(.748,1.736,1.291),pt(.748,1.736,1.279),.022,'8b9393',I,10)
    m.face(side(-s,z-.748*d,1.736,.006,.025,1.278*s),'2f393e',I)
    for i in range(4):
        y=1.323+i*.032
        m.face(side(-s,z-d*u,y,span-.068,.012,1.286*s),'747a79',I)


def pelmet(m,s,a,b):
    """Rolled fairing above the luggage rack. Leave the lower 130 mm clear
    for individual seat codes and for the final combined-pack plaques."""
    k=m.profile.get('key','')
    if m.profile.get('series')!='express' or k in ('crh6a','emu800','emu900'):return
    # Variants share the cross section. The curtain lighting and trim differ
    # from the neutral stainless treatment on the earlier EMUs.
    premium=m.profile.get('premium',False)
    modern=k.startswith(('cr4','cr3','cr2','emu3000'))
    if k in ('cr400bfc','cr400afz','cr400bfa','cr400bfb','cr400afa','cr400afb'):
        face='b79668' if premium else '4780a6' if 'bf' in k else '3a697b'
        guide='ffe8ad' if premium else '99dcff'
    elif k.startswith(('cr4','cr3','cr2')):
        face='a97d59' if premium else '627884' if k.startswith('cr4') else '6285a3'
        guide='fff4c7' if premium else 'c3e8f5' if 'af' in k else 'fff4d2'
    elif k.startswith(('tw','temu','emu')):
        face='c69562' if k=='tw700t' else '8e725e' if premium else '84888b'
        guide='fff2d1'
    else:
        face='b69a79' if premium else '9dabb0'
        guide='fff1c3' if premium else 'e3e8e7'
    # Wardrobe fascia, ventilation slot and edge light. The original
    # overhead brackets remain outboard of the lamp channel.
    profile=[(.842,2.965,'b5bbb9'),(.823,2.974,'989f9e'),(.809,2.987,'889194'),
             (.802,3.003,face),(.798,3.041,face),(.793,3.054,face),
             (.791,3.059,'454e56'),(.797,3.063,'27323c'),(.798,3.068,'3e4d54'),
             (.791,3.073,guide),(.788,3.084,guide),(.787,3.093,'bac1be'),
             (.785,3.099,'d4d6d2')]
    a+=.408
    b-=.014
    for (x,y,c),(X,Y,C) in zip(profile,profile[1:]):
        channel='light' if C==guide and modern else I
        m.face([(s*q,h,z) for q,h,z in ((x,y,a),(x,y,b),(X,Y,b),(X,Y,a))],
               C,channel,(-s*(Y-y),X-x,0))
    # Recessed joint cover and hinge plates with two return folds.
    for j in range(int((b-a-.294)/2.4)):
        z=a+.317+j*2.4
        for (x,y,c),(X,Y,C) in zip(profile[:5],profile[1:6]):
            m.face([(s*(q-.002),h,z+t) for q,h,t in
                    ((x,y,-.006),(x,y,.006),(X,Y,.006),(X,Y,-.006))],
                   'c9c9be',I,(-s*(Y-y),X-x,0))
    if modern:
        m.face([(s*x,3.114,z) for x,z in ((.473,a),(.473,b),(.486,b),(.486,a))],
               guide,'light',(0,-1,0))
