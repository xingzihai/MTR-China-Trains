"""Fixtures shared by metro saloons and the low-floor carriages."""
# SPDX-License-Identifier: AGPL-3.0-only
from math import cos,sin,tau
from .parts import I, SILVER, turned, bend, relief


def partition(m,s,z,bar,paint,high,tube):
    """Fritted safety glass above the seat plinth. Put the retaining saddles
    inside the end clearance, leaving the door recess and seat fabric clear.
    """
    h=2.555 if high else 2.244
    outline=[(.695,1.414),(1.312,1.414),(1.312,h),(.85,h),(.695,h-.157)]
    for d in (-1,1):
        m.face([(s*x,y,z+d*.004) for x,y in outline],'93b4c461','glass',(0,0,d))
        for y,t,color in ((1.463,.104,'c6cdd0'),(1.577,.038,paint),(1.996,.019,'e4e7e5')):
            m.face([(s*x,k,z+d*.008) for x,k in
                    ((.697,y),(1.31,y),(1.31,y+t),(.697,y+t))],color,I,(0,0,d))
        for j in range(8):
            x=.756+.071*j
            r=.008+.008*min(3,j,7-j)/3
            m.face([(s*u,y,z+d*.008) for u,y in
                    ((x-r,1.968),(x-.43*r,1.957),(x+r,1.957),(x+.43*r,1.968))],
                   'e4e7e5',I,(0,0,d))
    bend(m,[(s*a,b,z) for a,b in outline[2:]],.014,'d1dade',n=6)
    x=s*.673
    tube(m,(x,1.029,z),(x,2.622,z),.025,bar,10)
    tube(m,(x,2.61,z),(.595*s,2.79,z),.025,bar,10)
    turned(m,(x,1.,z),(0,1,0),[(0,.069,'43525a'),(.012,.069,'63727a'),
            (.025,.061,'c3cdd1'),(.026,.039,'919da5'),(.052,.031,SILVER)],
            segments=10)
    for u in (-.049,.049):
        m.disc((x+u,1.027,z),(0,1,0),.007,'475660',I,6)
    for y in (1.477,h-.224):
        tube(m,(x,y-.026,z),(x,y+.026,z),.031,'879398',8)
        m.box(s*.685,y-.021,z-.016,s*.752,y+.021,z+.016,'9aa9b2',I)
        for d in (-1,1):
            m.disc((s*.73,y,z+.017*d),(0,0,d),.011,'536672',I,8)
            m.disc((s*.73,y,z+.018*d),(0,0,d),.007,'dce2e5',I,6)


def lookout(m,s,z,seat):
    """Counter stool with piped upholstery, foot rail and cast base."""
    x=s*.805
    fabric=seat.split('@')[0]+'@fabric'
    turned(m,(x,1.,z),(0,1,0),[(.002,.141,'536777'),(.018,.141,'5f7487'),
           (.041,.096,SILVER),(.057,.054,'889aa6'),(.436,.046,'afbbc3@metal'),
           (.47,.125,'627785'),(.489,.187,'84939c'),(.508,.19,'c0cdd3'),
           (.513,.191,'475963'),(.527,.196,fabric),(.57,.189,fabric),
           (.581,.168,fabric),(.586,.125,fabric)],segments=20)
    bend(m,[(x+s*.17*cos(tau*i/24),1.202,z+.17*sin(tau*i/24)) for i in range(-6,7)],
         .011,SILVER,n=6)
    for j in (-1,1):
        m.rod((x,1.202,z),(x,1.202,z+.169*j),.01,'6d7e89',I,6)
        bend(m,[(s*.712,1.481,z+j*.099),(s*.64,1.5,z+j*.099),
                (s*.619,1.642,z+j*.099)],.015,'a6b5c1',n=8)
    relief(m,lambda u,v,p:(s*(.599+p),1.695+v,z-u*s),.323,.144,.042,.069,
           fabric,fabric,segments=4,seal=True)
