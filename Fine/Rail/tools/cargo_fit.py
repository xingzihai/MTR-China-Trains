"""Service hardware and wrap artwork for the unpowered wagons."""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from math import pi, cos, sin
import numpy as np
from PIL import Image, ImageDraw
from detail.parts import (tile, material, uvpoint, relief, label, screws, bend, B, turned, flat)

CAST='525558'
BOLT='acada4'
DARK='282a2b'
ZINC='808283'
PAIR=(-1,1)


@lru_cache(None)
def _dome():
    # End projection keeps a consistent grain scale at the pole. Horizontal
    # paint is measured in metres, rather than as a pair of angular sectors.
    s=448
    v,u=np.mgrid[-1:1:complex(s),-1:1:complex(s)]
    r=np.hypot(u,v)
    im=material('d1d6d3','metal',s,s,.346)
    pix=np.array(im,dtype=float)
    belt=np.abs(v)<=sin(pi/40)
    pix[belt]*=np.array([.96,.201,.162])
    wrap=.986-.071*v-.074*np.maximum(0,r-.62)-.081*np.exp(-((r-.976)*244)**2)
    pix*=wrap[:,:,None]
    im=Image.fromarray(np.clip(pix,0,255).astype('uint8'))
    d=ImageDraw.Draw(im)
    d.ellipse((7,7,s-8,s-8),outline='#918c7a',width=1)
    d.arc((6,6,s-7,s-7),207,315,'#f3f4ed',width=1)
    y=s//2
    d.rectangle((6,y-16,s-7,y+16),fill='#c92b21')
    d.line((7,y-17,s-8,y-17),fill='#e05a4d')
    d.line((7,y+17,s-8,y+17),fill='#a12a26')
    return im


def dome(m,s,points):
    uv=tile(m,'dished head',_dome)
    return [uvpoint(uv,.5+x*s/2.576,.5-(y-2.536)/2.576) for x,y,z in points]


@lru_cache(None)
def _sill():
    im=material('3d4245','metal',244,106,.8)
    d=ImageDraw.Draw(im)
    for y in range(7,103,11):
        for x in range(5+(y//11%2)*8,238,16):
            d.polygon(((x-4,y),(x,y-4),(x+6,y),(x,y+4)),'#21242a')
            d.line((x-4,y,x,y+4,x+6,y),'#9b9b92',2)
    d.rectangle((0,0,243,105),outline='#858279',width=4)
    return im


def chassis(m,e,flatcar,tanker):
    # Anti-slip plates on the two ladders and on the brake stand.
    grid=tile(m,'tread',_sill)
    for s in PAIR:
        z=s*(e-.324)
        for y in (.446,.722):
            p=flat(z,s*1.335,.141,.455,y+.041)
            m.face(p,None,B,uv=[grid[j] for j in (3,0,1,2)])
            for d in PAIR:
                m.disc((s*1.41,y+.019,z+d*.21),(s,0,0),.012,BOLT,B,6)
        for t in PAIR:
            for k in (-.136,0,.136):
                m.disc((t*(.688+k),.887,s*(e+.044)),(0,0,s),.014,BOLT,B,6)
    # Pawl and winding drum, with a short run of alternating chain links.
    x=-.937
    y=1.414 if flatcar else 1.65
    z=e+.105
    turned(m,(x,y,z+.131),(0,0,1),[(0,.028,CAST),(.006,.032,ZINC),
           (.012,.028,CAST),(.016,.022,BOLT)],B,6)
    m.disc((x,y,z+.149),(0,0,1),.012,DARK,B,6)
    for j in range(5):
        t=j*2*pi/5
        m.disc((x+.146*sin(t),y+.146*cos(t),z+.105),(0,0,1),.009,BOLT,B,6)
    m.rod((x-.061,y-.197,z+.028),(x+.076,y-.197,z+.028),.038,'534d46',B,10)
    top=y-.222
    count=round((top-.84)/.055)
    for j in range(count):
        t=top-.055*j
        ring=[]
        for k in range(11):
            a=k*2*pi/10
            r=.017*sin(a)
            ring.append((x+.015+(0 if j%2 else r),t+.037*cos(a),z+.031+(r if j%2 else 0)))
        bend(m,ring,.0058,'8d8477' if j%2 else '696968',B,5)
    m.box(x-.044,.787,e-.105,x+.067,.852,z+.063,CAST)
    m.disc((x+.015,.819,z+.065),(0,0,1),.022,BOLT,B,6)
    m.rod((x+.016,.795,z+.041),(x+.026,.782,e-.282),.013,'686259',B,7)
    # Five tread stops and an end grab rail on vertical-sided vehicles.
    if not (flatcar or tanker):
        for t in PAIR:
            for h in (1.32,1.624,1.928,2.232,2.536):
                bend(m,[(.785*t,h,t*(e-.021)),(.785*t,h,t*(e+.081)),
                        (.814*t,h,t*(e+.103)),(1.174*t,h,t*(e+.103)),
                        (1.194*t,h,t*(e+.076)),(1.194*t,h,t*(e-.021))],
                     .015,'898577',B,7)
            bend(m,[(1.165*t,2.578,t*(e-.022)),(1.165*t,2.578,t*(e+.076)),
                    (1.165*t,2.598,t*(e+.102)),(1.165*t,2.956,t*(e+.102)),
                    (1.165*t,2.994,t*(e+.064)),(1.165*t,2.994,t*(e-.022))],
                 .019,'949689',B,7)


@lru_cache(None)
def _cast():
    im=material('666966','metal',136,108,.92)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((2,2,133,105),10,outline='#353637',width=5)
    d.rounded_rectangle((6,6,129,101),8,outline='#87877b',width=2)
    d.rounded_rectangle((26,25,111,87),24,fill='#878985',outline='#23282a',width=3)
    d.rounded_rectangle((30,27,109,82),21,fill='#181c1e',outline='#493d32',width=3)
    d.arc((35,41,100,76),24,168,'#504e44',3)
    return im


def corner(m,s,d,z,y):
    def socket(a,b,h):return (s*(1.217+h),y+.046+b,z-s*a)
    relief(m,socket,.121,.093,.011,.006,None,'434748',B,tile(m,'casting',_cast))
    def front(a,b,h):return (s*1.155+d*a,y+.046+b,z+d*(.064+h))
    relief(m,front,.11,.094,.012,.005,None,'393a39',B,tile(m,'casting',_cast))


@lru_cache(None)
def _check(kind):
    im=material('bcb9ab','metal',248,126,.53)
    d=ImageDraw.Draw(im)
    d.rectangle((4,4,243,121),outline='#292f2c',width=2)
    label(d,124,27,'制 动 装 置' if kind=='air' else '检 修 记 录',29,'#2c3232',191)
    for y in (48,83):d.line((5,y,243,y),'#47463c',2)
    for x in (64,141):d.line((x,48,x,121),'#47463c',2)
    for j,cols in enumerate([('风缸','活塞','塞门'),('副','125','开放')] if kind=='air'
                            else [('修程','检修','验收'),('段修','检','合格')]):
        for x,t in zip([34,102,192],cols):label(d,x,62+j*36,t,22,'#36362d',62)
    screws(d,[(x,y) for x in (14,233) for y in (14,111)],5)
    return im


def plate(m,place,kind='service'):
    relief(m,place,.216,.111,.009,.009,None,'52524c',B,tile(m,'service card',_check,kind))


def container_lock(m,x,y,z,d):
    # Tamper seal through the keeper on the outer hand lever.
    def P(a,b,h):return (x+a*d,y+b,z+h*d)
    bend(m,[P(0,.026,0),P(0,.01,.016),P(.022,-.012,.021),P(.016,-.039,.022),
            P(-.007,-.031,.014),P(-.006,.018,.004)],.0047,'ba9c6a',B,5)
    m.box(*P(.004,-.089,.014),*P(.035,-.033,.027),'d8a23b')
    m.disc(P(.02,-.048,.029),(0,0,d),.005,'554733',B,6)


@lru_cache(None)
def _dial():
    im=material('e7e1cc','metal',164,164,.28)
    d=ImageDraw.Draw(im)
    for i in range(51):
        a=pi*(.772+i*.029)
        def p(r):return (round(82+r*cos(a)),round(82+r*sin(a)))
        d.line((p(55 if i%5==0 else 63),p(68)),fill='#3b3730' if i<41 else '#b92f29',width=3 if i%5==0 else 1)
    label(d,82,116,'MPa',18,'#394145')
    d.polygon(((77,88),(87,83),(58,33)),'#b32921')
    d.ellipse((77,77,87,87),'#363938')
    return im


def manhole(m):
    # Protective loop, a flange-mounted dial and a ribbed shutoff stem
    # within the railings. Keep the boarding gaps alongside both ladders.
    x,y,z=.414,4.111,-.72
    bend(m,[(.061,4.03,-.798),(.274,4.03,-.798),(.325,4.03,-.782),
            (.387,4.03,-.746),(.414,4.043,z),(.414,4.092,z)],.016,'7b7973',B,8)
    turned(m,(x,y,z),(1,0,0),[(-.036,.067,CAST),(.013,.067,'595958'),
            (.026,.06,BOLT),(.026,.054,CAST),(.019,.053,DARK)],B,20,False)
    disk=m._ring((x+.021,y,z),(1,0,0),.053,20)
    im=tile(m,'manometer',_dial)
    m.face(disk,None,B,(1,0,0),[uvpoint(im,.5-.496*(w-z)/.053,.5-.496*(v-y)/.053) for u,v,w in disk])
    for s in PAIR:
        X=.514*s
        m.rod((X,3.89,.73),(X,4.061,.73),.032,'6d6c5f',B,10)
        turned(m,(X,4.018,.73),(0,1,0),[(0,.045,CAST),(.014,.041,ZINC),
               (.021,.028,CAST),(.051,.029,BOLT),(.063,.021,CAST)],B,8)
        m.rod((X-.099,4.082,.73),(X+.099,4.082,.73),.015,'9c3731',B,8)
        m.rod((X,3.969,.73),(.068*s,3.969,.798),.017,ZINC,B,8)
        m.disc((X,4.101,.73),(0,1,0),.013,BOLT,B,6)
        for t in PAIR:
            bend(m,[(s*.801,3.888,t*.619),(s*.804,3.986,t*.691),
                    (s*.813,4.166,t*.702),(s*.836,4.352,t*.703)],.014,ZINC,B,7)
    for j in range(9):
        m.face(flat(.242*(j-4),.612,.322,.104,3.905),None,B,uv=tile(m,'tread',_sill))


def latches(m,s,z):
    # Spring catch and pin on the lower edge of each C70 discharge flap.
    m.rod((s*1.364,1.28,z-.071),(s*1.401,1.28,z-.071),.031,CAST,B,7)
    bend(m,[(s*1.401,1.28,z-.071),(s*1.411,1.263,z-.071),
            (s*1.412,1.191,z-.022),(s*1.41,1.168,z+.087)],.013,'938c78',B,6)
    m.disc((s*1.418,1.277,z-.071),(s,0,0),.019,'b3aa8b',B,6)
    m.rod((s*1.409,1.169,z+.043),(s*1.409,1.169,z+.106),.015,'d0ae51',B,7)
