"""Pressed worktops, galley equipment, kitchenware and a small tea service."""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from math import sin,cos,pi
from PIL import Image, ImageDraw
from .parts import (I,L,SILVER,DARK,tile,label,flat,end,side,relief,material,shade,
                    turned,bend,screws,arc,uvpoint)

WOOD='86553a@wood'
SATIN='a7b3b8@metal'


@lru_cache(None)
def _menu(heritage,traditional):
    im=material('f2e3c5','wood',392,179,.13)
    d=ImageDraw.Draw(im)
    ink='#573723'
    for m,c in ((1,ink),(4,'#b79665'),(9,'#ac8059')):
        d.rounded_rectangle((m,m,391-m,178-m),7,outline=c,width=2)
    title='餐 車' if heritage else '列 車 餐 吧' if traditional else '列 车 餐 吧'
    label(d,240,42,title,37,ink,234)
    label(d,242,79,'D I N I N G    C A R',17,'#905d35',230)
    d.line((135,102,353,102),'#aa8955',2)
    items=['茶   ·   點心   ·   咖啡','茶   ·   点心   ·   咖啡']
    label(d,244,130,items[not traditional],21,ink,230)
    for box,color in [((24,42,118,136),'#bb9161'),((25,39,119,133),'#fffef4'),
                      ((32,45,112,125),'#e1cea9'),((40,53,104,117),'#fff9ef'),
                      ((44,57,100,113),'#744324')]:
        d.ellipse(box,color)
    d.arc((84,69,119,98),-79,80,'#fffffe',7)
    for j in (0,8,16):
        d.arc((53+j*.5,65+j,91-j*.5,82+j),152,395,'#f3d5a9',4)
    d.line((71,74,73,102),'#fff0d0',3)
    return im


@lru_cache(None)
def _oven():
    im=material('929fa5','metal',265,153,.57)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,264,152),8,outline='#323b43',width=6)
    d.rounded_rectangle((6,7,203,144),6,'#1f2833',outline='#4b5257',width=3)
    d.rounded_rectangle((23,19,180,134),9,'#0b141c',outline='#adb5bc',width=2)
    d.polygon([(28,58),(105,23),(174,24),(174,42),(31,112)],'#26333f')
    for x in range(30,179,5):
        for y in range(24,131,5):
            d.rectangle((x,y,x+1,y+1),'#3f484d')
    d.rectangle((208,7,257,143),'#25323a')
    d.rectangle((211,16,254,43),'#0b181b')
    label(d,232,28,'0:00',14,'#9ae2c4',40)
    for y in (51,68):
        for x in range(212,252,15):d.rectangle((x,y,x+10,y+8),'#b2c1c3')
    d.ellipse((220,85,246,111),'#c9d7d9')
    d.line((233,98,233,87),'#586163',3)
    d.rectangle((214,121,228,132),'#d9815d')
    d.rectangle((238,121,252,132),'#8cb487')
    return im


@lru_cache(None)
def _coffee():
    im=Image.new('RGB',(192,90),'#192831')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((25,4,165,58),8,'#386174',outline='#6fabb8',width=2)
    label(d,95,28,'COFFEE',26,'#edf9e1',123)
    for x in range(19,188,26):
        d.ellipse((x-6,65,x+6,77),'#95aeb6',outline='#d2e1dd',width=2)
    d.line((28,82,163,82),'#9eb3b1')
    return im


@lru_cache(None)
def _pantry(walnut):
    im=material('7e513a' if walnut else 'bdc4c2','wood' if walnut else 'metal',222,226,.54)
    d=ImageDraw.Draw(im)
    for j,col in ((0,'#262b2f'),(3,'#674e3c' if walnut else '#62737d'),(5,'#cea376' if walnut else '#e0e1e1')):
        d.rounded_rectangle((j,j,221-j,225-j),4,outline=col,width=2)
    d.rounded_rectangle((66,11,156,29),6,'#263342',outline='#777878',width=2)
    d.line((71,26,151,26),'#cad0ce',4)
    for y in range(171,209,6):
        d.line((44,y,179,y),'#282a29',3)
        d.line((44,y+2,179,y+2),'#ab8864' if walnut else '#d6d9d8')
    screws(d,[(13,15),(208,15),(13,210),(208,210)],3)
    return im


def cup(m,x,y,z,tea=True,cream='f4f0e7',handle=True,r=.042):
    h=r*2.04
    turned(m,(x,y,z),(0,1,0),[(0,r*.76,cream),(.013,r*.93,'d1ccc4'),(h-.012,r,cream),
            (h-.011,r*1.02,'b78b48'),(h-.006,r*1.02,'b78b48'),(h,r,cream),
            (h,r*.88,'fff8da'),(h-.01,r*.85,'b2a18d')],I,11)
    m.disc((x,y+h-.009,z),(0,1,0),r*.85,'a87235' if tea else '673821',I,11)
    m.disc((x,y+h-.008,z),(0,1,0),r*.72,'985623' if tea else '462817',I,11)
    if handle:
        bend(m,[(x,y+h*(.51+.32*sin(i*pi/5)),z+r*(.936+.579*cos(i*pi/5)))
                for i in (-2.5,-1.5,-.5,.5,1.5,2.5)],.0065,cream,n=6)


def tea_set(m,s,z,x,y,thermos=False):
    """A lidded enamel flask and porcelain cups on alternating tables."""
    pos=s*x
    m.disc((pos,y+.001,z),(0,1,0),.069,'c5bca3',I)
    m.disc((pos,y+.003,z),(0,1,0),.061,'f6f2e9',I)
    cup(m,pos,y+.004,z,cream='e7e5db',handle=False)
    if thermos:
        c='976847' if s<0 else '46776c'
        turned(m,(s*(x+.11),y,z+.124),(0,1,0),[
            (0,.059,DARK),(.018,.064,'41494a'),(.253,.064,c),(.267,.063,SILVER),
            (.279,.057,c),(.306,.038,c),(.309,.039,SILVER),(.34,.042,'efeada')],I,11)
        bend(m,[(s*(x+.11),y+h,z+.124-t) for h,t in
                 ((.258,.054),(.251,.089),(.235,.105),(.137,.105),(.119,.101),(.109,.057))],
             .009,'eeebd9',n=6)


def sprig(m,x,y,z,sign=1):
    """Vase with folded leaves and a cluster of five-petal blossoms."""
    turned(m,(x,y,z),(0,1,0),[(0,.039,'536767'),(.009,.045,'b6905b'),(.086,.054,'b6d5d0'),
           (.137,.038,'82b3ad'),(.15,.032,'8ebeb7'),(.164,.034,'e1c085'),(.164,.026,'243f41')],I,14)
    for j in range(6):
        t=2.4*j
        u=.066*cos(t)
        v=.08*sin(t)
        p=(x+u,y+.288+.043*sin(4.15*j),z+v)
        m.rod((x,y+.155,z),p,.0038,'53632d',I,5)
        for k in (-1,1):
            t0=t+k*.9
            st=(x+.28*u,y+.193,z+.28*v)
            tip=(x+.109*cos(t0),y+.217+.041*sin(3.76*j+k),z+.122*sin(t0))
            mid=tuple((a+b)*.5 for a,b in zip(st,tip))
            for w in (-1,1):
                q=mid[0]-.024*w*sin(t0),mid[1]+.024,mid[2]+w*.024*cos(t0)
                points=[st,q,tip]
                m.face(points,'5b8436' if w>0 else '2f6839',I,(0,1,0))
                m.face(points,'446733',I,(0,-1,0))
        for k in range(5):
            def petal(dt,r,h):
                a=t+2*pi*(k+dt)/5
                return (p[0]+r*cos(a),p[1]+h-r*cos(a)*.71*sign,p[2]+r*sin(a))
            poly=[p,petal(-.55,.021,.003),petal(-.29,.031,.015),
                  petal(.23,.034,.016),petal(.55,.023,.006)]
            m.face(poly,'ffdfb4' if j%2 else 'd95449',I,(sign,1,0))
            m.face(poly,'eed7ae' if j%2 else 'ae4038',I,(-sign,-1,0))
        m.disc((p[0]+.003*sign,p[1]+.005,p[2]),(sign*.71,1,0),.012,'ffc34e',I,7)


def _coffee_machine(m,z):
    m.box(-1.263,2.015,z-.265,-.939,2.568,z+.265,'38424a',I)
    m.box(-.949,2.317,z-.267,-.738,2.557,z+.267,'222c33',I)
    m.box(-.94,2.018,z-.268,-.681,2.064,z+.268,SATIN,I)
    for j in range(-7,8):
        m.face(flat(z+j*.031,-.808,.187,.012,2.066),'455058',I)
    m.face(side(1,z,2.438,.452,.207,-.736),None,L,uv=tile(m,'brew',_coffee))
    for k in (-1,1):
        t=z+k*.108
        m.box(-.971,2.072,z+k*.243,-.744,2.36,z+k*.261,SILVER,I)
        turned(m,(-.813,2.327,t),(0,-1,0),[(0,.057,DARK),(.045,.053,'737b7b'),
               (.055,.043,'323939'),(.062,.031,'8c9091'),(.092,.019,SILVER)],I,10)
        cup(m,-.815,2.066,t,False,r=.056)


def _tap(m,z):
    m.box(-1.223,2.018,z-.316,-.772,2.042,z+.316,SATIN,I)
    for r,col,y in ((0,'7b8c91',2.044),(.019,'4d606a',2.046),(.053,'91a4ac',2.048)):
        m.face(flat(z,-.959,.31-2*r,.54-2*r,y),col,I)
    m.disc((-.933,2.05,z+.119),(0,1,0),.036,'3c4850',I)
    m.disc((-.933,2.052,z+.119),(0,1,0),.027,SILVER,I)
    bend(m,[(-1.152,2.041,z),(-1.152,2.204,z),(-1.145,2.249,z),(-1.128,2.276,z),
            (-1.103,2.296,z),(-1.072,2.304,z),(-1.036,2.299,z),(-1.011,2.283,z),
            (-.99,2.25,z),(-.988,2.198,z)],.016,'bdc8ce',n=10)
    m.rod((-.988,2.194,z),(-.988,2.219,z),.021,'768993',I)
    m.rod((-1.152,2.12,z),(-1.152,2.12,z+.092),.019,'879398',I)
    m.rod((-1.152,2.11,z+.083),(-1.152,2.19,z+.094),.011,SILVER,I)


def cafe(m):
    conventional=m.profile['key'].startswith('crh')
    palette='764633' if conventional else '604237'
    red='92683c' if conventional else '6f3740'
    # A radius on the aisle corners of both the counter and the fascia.
    def top(u,v,d):return (-.903+u,1.947+d,-v)
    relief(m,top,.844,6.49,.126,.068,'eee6d7','cfbca1',segments=6,seal=True)
    relief(m,lambda u,v,d:(-.902+u,1.055+d,-v),.76,6.366,.12,.891,
           '876348',WOOD,segments=4)
    m.box(-1.304,1.008,-3.12,-.586,1.068,3.12,'454247',I)
    m.box(-1.315,1.948,-3.122,-.531,1.965,3.122,'ffe6a0',L)
    m.box(-.523,1.741,-3.066,-.51,1.756,3.066,'dfc684',I)
    m.box(-.523,1.779,-3.072,-.514,1.795,3.072,red,I)
    for i in range(7):
        z=(i-3)*.874
        m.face(side(1,z,1.401,.844,.606,-.509),None,I,uv=tile(m,'pantry',_pantry,True))
        m.box(-.508,1.603,z-.115,-.491,1.616,z+.115,SILVER,I)
    m.box(-1.317,1.983,-3.178,-1.287,2.817,3.178,palette+'@wood',I)
    m.box(-1.331,2.357,-2.019,-1.108,2.819,1.194,'574842',I)
    for i in range(5):
        z=.865-i*.643
        m.face(side(1,z,2.59,.634,.441,-1.105),None,I,uv=tile(m,'pantry',_pantry,False))
        m.box(-1.101,2.406,z-.104,-1.078,2.422,z+.104,'5b686e',I)
    m.box(-1.259,2.327,-2.002,-1.11,2.352,1.19,'fff2ce',L)
    m.box(-1.291,2.016,-2.976,-.812,2.817,-2.058,'424c53',I)
    for i in range(2):
        h=2.211+i*.398
        m.face(side(1,-2.516,h,.877,.389,-.811),None,I,uv=tile(m,'oven',_oven))
        bend(m,[(-.807,h-.132,-2.712),(-.767,h-.119,-2.712),
                (-.763,h+.119,-2.712),(-.805,h+.132,-2.712)],.014,'ced5d6',n=8)
    m.box(-1.234,2.812,-2.923,-.807,2.827,-2.068,SATIN,I)
    m.box(-1.287,2.538,1.225,-1.011,2.819,3.075,WOOD,I)
    m.label(side(1,2.141,2.686,1.67,.186,-1.005),'餐吧    ·    CAFÉ','ffecc5','543424',L)
    _coffee_machine(m,2.643)
    _tap(m,1.614)
    art=tile(m,'menu',_menu,False,False)
    m.face(side(1,-.349,2.598,1.104,.411,-1.071),None,L,uv=art)
    m.box(-1.119,2.384,-.923,-1.076,2.812,.227,palette,I)
    # Raised glass warming cabinet. Its shelves and utensils are opaque.
    for i in (-1,1):
        m.box(-.932,2.027,-.129+i*1.194,-.58,2.309,-.106+i*1.194,SATIN,I)
    for y in (2.027,2.168,2.301):
        m.box(-.932,y,-1.305,-.58,y+.014,1.066,SATIN,I)
        if y>2.3:continue
        for j in range(5):
            z=.813-j*.464
            m.box(-.907,y+.011,z-.174,-.61,y+.028,z+.174,'553e37',I)
            m.box(-.899,y+.027,z-.171,-.619,y+.099,z+.171,
                  ('cbb08c','9c5640','d9cfaf')[(j+int(y*18))%3],I)
            m.face(side(1,z,y+.071,.185,.038,-.616),'fff6e7',I)
            m.face(side(1,z,y+.071,.118,.012,-.614),red,I)
    for d in (-1,1):m.face(side(d,-.126,2.17,2.361,.254,-.577),'99c5d237','glass',(d,0,0))
    m.box(-.909,2.314,-1.28,-.605,2.323,1.053,'f5e9d2',I)
    for z in (-1.676,1.94):
        sprig(m,-.647,2.016,z)
    # Window-side serving ledge with inset stripe and shaped swivel stools.
    m.box(.971,1.734,-3.03,1.33,1.799,3.03,WOOD,I)
    m.box(.963,1.757,-3.026,.972,1.772,3.026,'cdaf75',I)
    for i,z in enumerate((-2.33,-.782,.782,2.33)):
        x=.852
        turned(m,(x,1.005,z),(0,1,0),[
            (0,.16,'2e3c44'),(.022,.156,'4a5056'),(.056,.077,'a6b0b4'),(.077,.055,'cfd5d9'),
            (.421,.055,'9ca9b1'),(.451,.135,'5d6771'),(.469,.208,'342f35'),(.481,.226,'b29b77'),
            (.504,.231,red),(.556,.224,red),(.578,.17,shade(red,1.08))],I,18)
        if i in (0,2):tea_set(m,1,z-.125,1.158,1.8)
