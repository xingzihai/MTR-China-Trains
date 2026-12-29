"""Long-distance day stock. Open washroom opposite the baggage shelves.

A standard service bay replaces two rows beyond the saloon screen. None of
its parts belong to moving doors or to the aisle/boarding floor definitions.
All fixtures are passive, including the call, flush and door buttons.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from math import sin, cos, tau

from PIL import Image, ImageDraw

from detail.parts import I, L, arc, bend, end, flat, label, relief, side, tile


def service_car(m):
    return (m.profile.get('series')=='express' and
            m.profile.get('role') in ('P','A') and
            m.profile.get('key') not in ('crh6a','emu800','emu900'))


def side_lights(m,s,panes):
    """The outer wall behind the sanitary module is blind on one side only."""
    return panes[1:] if s==1 and len(panes)>3 and service_car(m) else panes


def _sign(trad,kind):
    dark='#314656'
    im=Image.new('RGB',(214,120),'#f8f6ec')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,82,119),dark)
    if kind=='wc':
        for x in (23,59):
            d.ellipse((x-7,22,x+7,36),'#ffffff')
            d.rounded_rectangle((x-10,41,x+10,73),4,'white')
            for j in (-1,1):
                d.line((x+j*5,67,x+j*5,96),'white',6)
        d.polygon(((43,77),(59,44),(75,77)),'white')
        cn='洗手間' if trad else '卫生间'
        en='TOILET'
    else:
        d.rounded_rectangle((16,43,65,84),6,'white')
        d.rounded_rectangle((31,32,50,49),5,outline='white',width=4)
        for x in (25,56):
            d.line((x,46,x,81),dark,3)
            d.ellipse((x-4,86,x+4,94),'white')
        cn='大件行李'
        en='BAGGAGE'
    label(d,148,39,cn,29,dark,118)
    d.line((99,62,200,62),'#9c9e94',2)
    label(d,148,82,en,18,dark,105)
    return im


def _console(trad,alarm):
    im=Image.new('RGB',(124,203),'#eeeae2')
    d=ImageDraw.Draw(im)
    tint='#b53f31' if alarm else '#386a89'
    d.rounded_rectangle((1,1,122,201),13,outline='#8e9490',width=4)
    label(d,62,31,('緊急' if trad else '紧急') if alarm else '沖水' if trad else '冲水',27,tint,112)
    d.ellipse((23,57,101,135),'#626966')
    d.ellipse((28,62,96,130),'#f2f2ee')
    d.ellipse((31,65,93,127),tint)
    label(d,62,164,'SOS' if alarm else 'FLUSH',24,tint,104)
    return im


def _mirror():
    im=Image.new('RGB',(150,180),'#a7b6c0')
    dr=ImageDraw.Draw(im)
    for y in range(180):
        dr.line((0,y,149,y),(183-y//5,194-y//5,196-y//6))
    for x,w,c in ((81,21,'#d9e1e1'),(122,7,'#d3dddd')):
        dr.polygon(((x,0),(x+w,0),(x+w-84,180),(x-84,180)),c)
    return im


def _bowl(m,x,z,levels,segments=24):
    """Sweep nested elliptical sections. Reduce radius into the basin so
    the inside of the bowl shares its rim with the outside surface."""
    ring=None
    for y,rx,rz,paint in levels:
        row=[(x+rx*cos(i*tau/segments),y,z-rz*sin(i*tau/segments))
             for i in range(segments)]
        if ring is not None:
            for i,pt in enumerate(row):
                m.face([ring[i-1],ring[i],pt,row[i-1]],paint,I)
        ring=row
    m.face(row,'677779',I,(0,1,0))


def _wc(m,z,trad):
    white='eeeae0'
    enamel='faf8ef'
    aluminium='97a3a6'
    light='ebe8dd'
    rail='e6af36'
    trim='636e73'
    def pt(x,y,t):
        return (x,y,z+t)
    def box(x,y,t,X,Y,T,c,g=I):
        m.box(*pt(x,y,t),*pt(X,Y,T),c,g)
    # A pocket door in its fully retracted position. The floor is separate
    # from the door sill and the actual step-in area is kept clear.
    box(.448,1.007,.007,1.31,2.796,.056,'c6c5bb')
    box(.448,1.007,1.968,1.31,2.796,2.013,'bfbcb3')
    box(1.252,1.008,.053,1.331,2.792,1.971,white)
    box(.452,2.765,.05,1.259,2.791,1.97,'dedecf')
    box(.451,1.005,.054,1.251,1.015,1.969,'797f7a@rubber')
    box(.442,1.006,.004,.492,2.776,.561,light)
    box(.442,1.006,1.417,.492,2.776,2.017,'d4cfc4')
    box(.441,2.689,.488,.492,2.802,1.498,'d4cfc4')
    for a,b in ((.003,.558),(1.418,2.018)):
        box(.438,1.007,a,.497,1.098,b,aluminium)
        box(.438,2.68,a,.447,2.71,b,trim)
    for t in (.562,1.415):
        box(.433,1.006,t-.015,.496,2.692,t+.015,trim)
    box(.419,1.016,1.303,.445,2.666,1.946,'a9b3b2')
    box(.414,1.016,1.293,.448,2.666,1.319,trim)
    box(.462,2.756,.241,.689,2.767,1.763,'fff8dc',L)
    box(.957,2.756,.241,1.154,2.767,1.763,'fff8dc',L)
    box(.416,1.007,.582,.507,1.019,1.293,aluminium)
    for x in (.428,.454,.481):
        box(x,1.019,.592,x+.006,1.022,1.282,trim)
    for x in (.493,1.231):
        box(x,1.014,.054,x+.018,1.092,1.969,aluminium)
    m.face(side(-1,z+.272,2.297,.334,.187,.44),None,I,uv=tile(m,'service pictogram',_sign,trad,'wc'))
    # Green vacant lamp and tactile pull. Keep everything outside the 74 cm aisle.
    box(.436,2.514,.157,.444,2.551,.387,trim)
    box(.434,2.522,.166,.436,2.543,.378,'67c296',L)
    box(.413,1.698,1.343,.425,1.997,1.407,trim)
    box(.407,1.731,1.351,.416,1.966,1.399,'36434b')
    for i in range(6):
        h=1.148+i*.023
        box(.437,h,.098,.443,h+.012,.468,'6a7375')
    # Moulded china and seat with a real hollow. The open lid is a separate
    # curved plate. Its hinge pins sit in the service casing against the wall.
    box(.594,1.016,.055,1.134,1.496,.238,'d6d5cf')
    _bowl(m,.856,z+.389,[
        (1.015,.133,.164,white),(1.067,.139,.172,'b3b7b1'),
        (1.261,.137,.171,'cfd1cb'),(1.336,.177,.212,white),
        (1.386,.193,.238,white),(1.413,.196,.241,enamel),
        (1.437,.185,.23,light),(1.443,.151,.195,enamel),
        (1.43,.137,.17,white),(1.392,.124,.146,'d3d9d3'),
        (1.297,.065,.063,'a3b0af')])
    for x in (.731,.981):
        box(x-.021,1.43,.151,x+.021,1.47,.205,trim)
    m.rod(pt(.699,1.476,.172),pt(1.013,1.476,.172),.025,aluminium,I,10)
    relief(m,lambda a,b,h:pt(.856+a,1.673+b,.144+h+.067*(.19-b)),.369,.414,.166,
           .024,enamel,'c7cac8',segments=6,seal=True)
    for x in (.74,.971):
        m.disc(pt(x,1.772,.179),(0,.067,1),.013,'dcdad4',I,n=8)
    for alarm,h in ((True,1.31),(False,2.072)):
        t=.689 if alarm else .374
        box(1.224,h-.1,t-.061,1.253,h+.099,t+.061,aluminium)
        m.face(side(-1,z+t,h,.12,.196,1.222),None,I,uv=tile(m,'wc controls',_console,trad,alarm))
        m.rod(pt(1.223,h+.005,t),pt(1.205,h+.005,t),.028,'c43229' if alarm else '387491',I,10)
    bend(m,[pt(x,y,t) for x,y,t in ((1.258,1.69,.182),(1.202,1.69,.182),(1.18,1.69,.193),
          (1.17,1.69,.21),(1.17,1.69,.892),(1.17,1.702,.914),(1.17,1.727,.929),
          (1.17,2.31,.929),(1.185,2.336,.929),(1.252,2.336,.929))],.018,rail,n=9)
    # Vanity at the other end. Form a recessed basin by surrounding its lip
    # with a counter instead of drawing a dark oval on a flat top.
    box(.501,1.018,1.631,1.249,1.679,1.969,'a5b0af')
    box(.515,1.09,1.62,1.235,1.66,1.632,'d5d5ce')
    box(.738,1.55,1.613,1.005,1.579,1.621,trim)
    for a,b,t,T in ((.498,.656,1.532,1.969),(1.074,1.251,1.532,1.969),
                    (.656,1.074,1.532,1.569),(.656,1.074,1.865,1.969)):
        box(a,1.685,t,b,1.793,T,'e3ded1')
    # The outermost rectangular skirt joins the four countertop edges.
    rim=[]
    for i in range(24):
        dx,dz=cos(i*tau/24),-sin(i*tau/24)
        den=max(abs(dx),abs(dz))
        outer=pt(.865+.209*dx/den,1.793,1.717+.148*dz/den)
        inner=pt(.865+.202*dx,1.799,1.717+.142*dz)
        rim.append((outer,inner))
    for i,(a,b) in enumerate(rim):
        m.face([*rim[i-1],b,a],enamel,I,(0,1,0))
    _bowl(m,.865,z+1.717,[(1.799,.202,.142,enamel),(1.807,.195,.135,white),
          (1.793,.188,.128,white),(1.747,.161,.104,'e5e7e2'),
          (1.702,.043,.048,'c5cfca')])
    bend(m,[pt(.862,y,t) for y,t in ((1.787,1.907),(1.901,1.907),(1.922,1.9),(1.942,1.877),
          (1.942,1.815),(1.931,1.793),(1.911,1.784))],.014,'899599',n=10)
    relief(m,lambda a,b,h:pt(.865-a,2.315+b,1.965-h),.534,.593,.045,.019,
           aluminium,trim,art=tile(m,'washroom mirror',_mirror),segments=4)
    for x in (.567,1.163):
        box(x-.014,2.052,1.953,x+.014,2.581,1.968,'fff6dc',L)
    box(1.121,1.807,1.822,1.205,1.966,1.927,'8ba8ae')
    box(1.128,1.962,1.819,1.198,1.983,1.93,enamel)
    bend(m,[pt(.548,y,t) for y,t in ((1.785,1.75),(1.852,1.75),(1.87,1.726),
          (1.87,1.583),(1.855,1.561),(1.788,1.561))],.012,rail,n=8)


def _suitcase(m,z,floor,w,h,paint):
    # Standing shell, double bead, paired corner wheels and a carry handle.
    x=-.908
    seal='303b44'
    steel='959c9f'
    y=floor+h*.5+.056
    def plane(a,b,c):
        return (x+c,y+b,z-a)
    relief(m,plane,w,h,.043,.152,paint,paint,segments=3)
    relief(m,lambda a,b,c:plane(-a,b,-c),w,h,.043,.152,paint,paint,segments=3)
    relief(m,lambda a,b,c:plane(a,b,c-.009),w+.009,h+.009,.043,.018,seal,seal,segments=3)
    for i in range(6):
        a=-(w-.148)*.5+(w-.148)*i/5
        relief(m,lambda p,q,r:plane(p+a,q,.151+r),.018,h-.126,.009,.008,paint,paint,segments=2)
    top=floor+h+.056
    bend(m,[(x,top+a,z+b) for a,b in ((0.,-.07),(.033,-.066),(.04,-.059),(.04,.059),
           (.033,.066),(0.,.07))],.012,seal,n=6)
    for s in (-1,1):
        t=z+s*(w/2-.055)
        for dx in (-.112,.112):
            m.rod((x+dx-.018,floor+.031,t),(x+dx+.018,floor+.031,t),.031,seal,I,n=7)
            m.disc((x+dx+.019,floor+.031,t),(1,0,0),.014,steel,I,n=6)
        m.box(x+.069,top-.14,t-.024,x+.09,top-.114,t+.024,steel,I)


def _luggage(m,z,trad):
    """Brushed rails with a recessed opaque lower back and clear upper bay."""
    def box(x,h,t,X,H,T,c):
        m.box(x,h,z+t,X,H,z+T,c,I)
    shade='58666e'
    trim='afbcbd'
    for t in (.027,1.968):
        box(-1.263,1.007,t,-.489,2.781,t+.04,'c4c6be')
        box(-.506,1.015,t-.003,-.463,2.781,t+.043,trim)
        for d in (-1,1):
            m.face(end(d,z+t+.02+.022*d,2.365,.342,.192,-.837),None,I,
                   uv=tile(m,'service pictogram',_sign,trad,'bags'))
    box(-1.281,1.013,.066,-1.245,1.836,1.969,'727b7c')
    box(-1.248,1.017,.064,-.55,1.1,1.972,shade)
    for y in (1.097,1.956,2.521):
        box(-1.259,y,.062,-.523,y+.038,1.972,'a8aba5')
        box(-1.241,y+.038,.065,-.56,y+.045,1.971,'64696c@rubber')
        box(-.558,y-.008,.059,-.501,y+.054,1.968,trim)
        box(-.509,y+.054,.062,-.499,y+.066,1.972,shade)
        for k in range(4):
            x=-.631-k*.177
            box(x,y+.045,.077,x+.015,y+.049,1.957,'9a9d99')
    for x in (-.572,-1.193):
        m.rod((x,1.144,z+1.016),(x,2.758,z+1.016),.018,trim,I,n=8)
    for y in (1.279,2.133):
        m.rod((-.535,y,z+.055),(-.535,y,z+1.982),.015,trim,I,n=7)
    _suitcase(m,z+.556,1.146,.487,.693,'344c63')
    _suitcase(m,z+1.410,1.146,.416,.622,'936548')
    _suitcase(m,z+.554,2.005,.538,.353,'923c44')


def equip(m,start):
    """Returns the beginning of the first available seat bay."""
    if not service_car(m):
        return start
    traditional=m.profile['key'] in ('tw700t','emu3000','temu1000','temu2000')
    _wc(m,start+.024,traditional)
    _luggage(m,start+.024,traditional)
    return start+2.135
