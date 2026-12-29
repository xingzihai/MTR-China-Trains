"""Ventilated 25B coaches and sealed, oxygen-equipped plateau 25T coaches.

Model dimensions use the same MTR scale, vestibule and coupling clearances as
the pack's YZ25G. Four usable door leaves and a floor network per coach.
"""
from math import cos, sin, tau
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, features
from coaches import (W, GREEN, YELLOW, CREAM, side, stripe, floor, passenger_door,
                     end_wall, wall, window, softcorners)
from running import coupler
from classic import (WOOD, LINEN, METAL, MATTING, JADE, CHERRY, BLUE_SEAT,
                     RUSSET, RUG, RUNNER, TWEED, DARK_OAK, TEAL,
                     profiled, pillow, _cotton, _carpet)


LENGTH = 25.5
END = LENGTH / 2 - .375
DOOR = END - 1.208
CABIN = 9.88
I = 'interior'

MODELS = {
    '25b_front': (LENGTH, 9., False, True, '25B 绿皮慢车 · 硬座机后车'),
    '25b_mid': (LENGTH, 9., True, True, '25B 绿皮慢车 · 硬座中间车'),
    '25b_yw': (LENGTH, 9., True, True, '25B 绿皮慢车 · 硬卧车'),
    '25b_tail': (LENGTH, 9., True, False, '25B 绿皮慢车 · 硬座尾车'),
    'qz25t_front': (LENGTH, 9., False, True, '青藏25T 高原型 · 硬座机后车'),
    'qz25t_mid': (LENGTH, 9., True, True, '青藏25T 高原型 · 硬座中间车'),
    'qz25t_rw': (LENGTH, 9., True, True, '青藏25T 高原型 · 软卧车'),
    'qz25t_tail': (LENGTH, 9., True, False, '青藏25T 高原型 · 硬座尾车')
}


from detail import service

def _roof(m, plateau):
    """Extrude the complete carlines, from eaves over the raised centre."""
    if plateau:
        profile = [(W,3.09),(1.414,3.202),(1.38,3.39),(1.288,3.578),
                   (1.127,3.756),(.944,3.854),(.74,3.882),(0,3.882)]
        colors = [GREEN,'687672','838f8b','96a39e','a7b2ad','b7c1bb','a5afac']
    else:
        profile = [(W,3.09),(1.42,3.196),(1.38,3.331),(1.269,3.482),
                   (.98,3.602),(.67,3.678),(.339,3.729),(0,3.747)]
        colors = [GREEN,'69716c','838a82','96998e','a4a59a','abaa9d','b9b7aa']
    for s in (-1,1):
        for (x,y),(u,v),color in zip(profile,profile[1:],colors):
            m.face([(s*x,y,-END),(s*x,y,END),(s*u,v,END),(s*u,v,-END)],
                   color,normal=(s,1,0))
        for d in (-1,1):
            m.face([(s*x,y,d*END) for x,y in profile]+[(0,3.09,d*END)],
                   colors[2],normal=(0,0,d))
        m.box(s*1.403,3.164,-END,s*1.462,3.212,END,'43524d')
        if plateau:
            # Integral shrouds with a lowered recess and two flush top grilles.
            for x,y in ((.94,3.847),(1.16,3.68),(1.31,3.45)):
                m.box(s*x,y,-END+.06,s*(x+.033),y+.048,END-.06,'879693')
            for x in (.18,.346,.512,.678):
                m.box(s*x,3.88,-6.61,s*(x+.04),3.912,6.61,'c2cac7')
            z=s*8.99
            m.box(-.73,3.881,z-2.19,.73,3.909,z+2.19,'76827f')
            m.box(-.682,3.909,z-2.12,.682,3.938,z+2.12,'b9c2be')
            for d in (-1,1):
                m.box(-.56,3.938,z+d-.747,.56,3.956,z+d+.747,'354241')
                for k in range(-7,8):
                    y=z+d+k*.1
                    m.face([(-.57,3.958,y-.024),(-.57,3.979,y+.032),
                            (.57,3.979,y+.032),(.57,3.958,y-.024)],
                            '909d99',normal=(0,1,0))
                m.box(.714*d,3.82,z-1.962,.831*d,3.887,z+1.962,'687475')
        else:
            # Transverse seams bent around the radius, two pressed drip edges.
            m.box(s*.813,3.615,-END,s*.846,3.674,END,'8b9188')
            for k in range(-6,7):
                z=k*1.9
                for (x,y),(u,v) in zip(profile[1:],profile[2:]):
                    m.face([(s*x*1.003,y+.004,z-.012),(s*x*1.003,y+.004,z+.012),
                            (s*u*1.003,v+.004,z+.012),(s*u*1.003,v+.004,z-.012)],
                           '858e84',normal=(s,1,0))
    if not plateau:
        # Individual natural-draught roof ventilators. No air-conditioning cases.
        for k in range(-5,6):
            z=k*1.86
            m.box(-.208,3.721,z-.196,.208,3.78,z+.196,'868981')
            m.box(-.144,3.78,z-.13,.144,3.867,z+.13,'434c49')
            m.box(-.224,3.854,z-.175,.224,3.907,z+.175,'adafa7')
            m.box(-.201,3.907,z-.12,.201,3.925,z+.12,'c2c2b9')
        m.rod((-.51,3.64,-10.376),(-.51,4.033,-10.376),.083,'484f4a',n=10)
        m.rod((-.51,3.668,-10.376),(-.51,3.765,-10.376),.165,'737a74',n=10)
        m.rod((-.51,4.016,-10.376),(-.51,4.059,-10.376),.138,'444c4a',n=10)
        m.box(-.36,3.722,10.57,.36,3.845,11.46,'8c9287')
        m.box(-.41,3.842,10.52,.41,3.873,11.51,'a4aaa2')


def _equipment(m, plateau):
    m.box(-1.274,.765,-END,1.274,.881,END,'303d3d')
    for s in (-1,1):
        m.box(s*1.227,.779,-END,s*1.393,.922,END,'23332f')
        m.box(s*1.37,.825,-END,s*1.41,.883,END,'46534e')
        if plateau:
            m.box(s*.16,.367,-7.06,s*1.29,.789,7.06,'353e41')
            for i in range(10):
                z=1.41*(i-4.5)
                m.box(s*1.281,.398,z-.695,s*1.384,.823,z+.695,'606e6b')
                stripe(m,s,z-.59,z+.59,.431,.453,'424d50',1.387)
                service.bay(m,s,1.386,z,.629,1.388,.332,i,i in (0,3,4,8),True,i==5)
            for d in (-1,1):
                m.box(s*.57,.437,d*10.862,s*1.222,.792,d*11.78,'525e60')
        else:
            # Separate battery chests, air receivers, suspended straps and pipes.
            for z,w in ((-5.83,1.65),(-.54,2.23),(4.37,1.78)):
                m.box(s*.271,.367,z-w/2,s*1.184,.776,z+w/2,'414947')
                m.box(s*1.173,.407,z-w*.465,s*1.21,.731,z+w*.465,'555d59')
                for d in (-1,1):
                    m.box(s*1.204,.374,z+d*w*.332,s*1.24,.778,z+d*w*.332+.049,'2b3332')
                service.bay(m,s,1.212,z,.568,w*.593,.309,2,False,True,z==-.54)
            for a,b in ((-4.48,-2.12),(1.1,3.1)):
                m.rod((s*.761,.565,a),(s*.761,.565,b),.186,'404a49',n=10)
                for k in (a+.21,b-.21):
                    m.rod((s*.761,.565,k),(s*.761,.565,k+.054),.201,'222d2e',n=10)
                    m.box(s*.811,.583,k,s*.88,.793,k+.054,'323f42')
            for h in (.625,.705):
                m.rod((s*1.266,h,-6.911),(s*1.266,h,6.911),.02,'69716c',n=5)
            for k in range(-3,4):
                m.box(s*1.239,.59,k*2.2,s*1.293,.789,k*2.2+.046,'3f4b4b')


def _sealed_window(m,s,z,w):
    """Fixed low-emissivity glass and paired dark sealing lips on the 25T."""
    def ring(width,height,r,x):
        return [(x*s,y,u) for u,y in softcorners(z,2.293,width,height,r)]
    square=ring(w,.958,0,W)
    flange=ring(w,.958,.112,W)
    rubber=ring(w-.057,.901,.09,W+.009)
    face=ring(w-.118,.84,.076,W-.016)
    inside=ring(w-.118,.84,.076,W-.094)
    back=ring(w,.958,0,W-.094)
    for a,b,c,normal,g in ((square,flange,GREEN,s,'body'),(flange,rubber,'365f4b',s,'body'),
                           (rubber,face,'0d2523',s,'body'),(back,inside,'c7b9a6',-s,I)):
        for j in range(len(face)):
            m.face([a[j-1],a[j],b[j],b[j-1]],c,g,(normal,0,0))
    for j in range(len(face)):
        p,q=face[j-1],face[j]
        m.face([p,q,inside[j],inside[j-1]],'435650',I,(0,2.293-p[1],z-p[2]))
    m.face(face,'1f645ca6','glass',(s,0,0))
    m.face(inside,'73c6b54a','glass',(-s,0,0))
    stripe(m,s,z-w/2+.18,z+w/2-.18,2.625,2.667,'acdcd02e',1.406,'glass')
    m.box(s*1.265,1.786,z-w/2,s*1.338,1.831,z+w/2,'c6bca9',I)


def _panel(m, s, a, b, windows, plateau):
    lo,hi=(1.814,2.772) if plateau else (1.759,2.805)
    lining='e5d8c0' if plateau else 'e4e2d2'
    for y,Y,c in ((.909,1.452,GREEN),(1.452,1.505,YELLOW),(1.505,lo,GREEN),
                  (hi,2.996,GREEN),(2.996,3.046,YELLOW),(3.046,3.09,GREEN)):
        wall(m,s,a,b,y,Y,c,lining)
    last=a
    for z,w in windows:
        wall(m,s,last,z-w/2,lo,hi,GREEN,lining)
        if plateau:
            _sealed_window(m,s,z,w)
        else:
            window(m,s,z,(lo+hi)/2,w,hi-lo,False)
            for d in (-1,1):
                t=z+d*w*.329
                m.box(s*1.276,2.406,t-.067,s*1.34,2.451,t+.067,'a0a6a0',I)
        last=z+w/2
    wall(m,s,last,b,lo,hi,GREEN,lining)
    stripe(m,s,a,b,.914,.972,'133728')
    if not plateau:
        stripe(m,s,a,b,1.673,1.705,'305c48')
        stripe(m,s,a,b,1.651,1.673,'1b3c30')


def _signage(m,s,plateau,sleeper):
    cls=('软卧' if plateau else '硬卧') if sleeper else '硬座'
    code=('RW' if plateau else 'YW') if sleeper else 'YZ'
    model='25T' if plateau else '25B'
    fleet=('555812' if sleeper else '352617') if plateau else ('675133' if sleeper else '338052')
    fg='fff2cd'
    for d in (-1,1):
        z=d*10.193
        m.label(side(s,z,2.376,.464,.213),cls,fg,GREEN)
        m.label(side(s,z,2.101,.46,.116),'160' if plateau else '120',fg,GREEN,font='din')
        m.disc((s*1.427,1.746,d*(DOOR-.693)),(s,0,0),.064,'132c26')
        m.disc((s*1.43,1.746,d*(DOOR-.693)),(s,0,0),.037,'a9d78c' if plateau else 'd7b870')
        m.box(s*1.413,3.126,d*DOOR-.566,s*1.508,3.17,d*DOOR+.566,'697773')
        if plateau:
            m.box(s*1.462,3.167,d*DOOR-.125,s*1.52,3.229,d*DOOR+.125,'36443f')
            stripe(m,s,d*DOOR-.087,d*DOOR+.087,3.18,3.208,'f6b94d',1.523,'light')
        else:
            for t in (-1,1):
                m.box(s*1.156,.482,d*DOOR+t*.416,s*1.447,.981,d*DOOR+t*.44,'3d4c48')
    m.label(side(s,-s*5.064,1.199,1.742,.192),code+' '+model+'  '+fleet,fg,GREEN,font='din')
    m.label(side(s,s*5.064,1.199,1.48,.181),'青藏铁路' if plateau else '中国铁路',fg,GREEN)
    m.label(side(s,-s*9.06,1.171,1.08,.129),'160 km/h' if plateau else '120 km/h',fg,GREEN,font='din')
    if plateau:
        stripe(m,s,-1.228,1.228,1.02,1.385,'a6aba5',W+.005)
        stripe(m,s,-1.197,1.197,1.047,1.358,'172924',W+.008)
        m.label(side(s,0,1.212,2.11,.214,W+.013),'西 宁  →  拉 萨','ffbd5d','172924','light')
    else:
        stripe(m,s,-1.263,1.263,1.009,1.377,'abad9f',W+.005)
        stripe(m,s,-1.233,1.233,1.033,1.353,'f7f5db',W+.008)
        m.label(side(s,0,1.195,2.032,.231,W+.013),'宝 鸡  —  广 元','243e65','f7f5db')
        for d in (-1,1):
            m.disc((s*1.435,1.19,d*1.156),(s,0,0),.018,'5d6662',n=6)


def _fan(m,z):
    # Fixed three-blade fan with a concentric cage under a short spindle.
    m.rod((0,3.039,z),(0,3.196,z),.066,'457362',I,n=8)
    for k in range(3):
        a=tau*k/3
        shape=[(.025,-.013),(.209,-.072),(.224,.016),(.073,.04)]
        m.face([(u*cos(a)-v*sin(a),3.066,z+u*sin(a)+v*cos(a)) for u,v in shape],
               '658779',I,(0,-1,0))
    for r,h in ((.247,3.046),(.164,3.012)):
        pt=[(r*cos(k*tau/12),h,z+r*sin(k*tau/12)) for k in range(12)]
        for j,(x,y,t) in enumerate(pt):
            a,b,c=pt[j-1]
            m.face([(x,y,t),(a,b,c),(a*.915,b,c*.915+z*.085),
                    (x*.915,y,t*.915+z*.085)],'52655a',I,(0,-1,0))
            if j%3==0 and r>.2:
                m.rod((x,y,t),(0,2.993,z),.009,'53675b',I,n=4)
    m.rod((0,2.982,z),(0,3.035,z),.056,'d0c8a7',I,n=8)


def _screen(m,d,z,sleeper=False):
    # Information panel viewed along the aisle, with a Tibetan destination
    # when the optional Noto Tibetan font and shaping support are installed.
    centre=.852 if sleeper else 0
    scale=.683 if sleeper else 1
    def quad(x,w):
        return [(centre+scale*(x-d*u*w/2),2.928+v*.078*scale,d*(z-.039))
                for u,v in ((-1,1),(-1,-1),(1,-1),(1,1))]
    m.box(centre-.627*scale,2.805,d*z,centre+.627*scale,3.058,d*(z-.035),'172329',I)
    path=Path('/usr/share/fonts/truetype/noto/NotoSerifTibetan-Bold.ttf')
    if path.exists() and features.check('raqm'):
        key=('plateau','lhasa')
        if key not in m.atlas.tiles:
            f=ImageFont.truetype(str(path),62)
            text='ལྷ་ས།'
            x,y,u,v=f.getbbox(text)
            im=Image.new('RGBA',(u-x+8,v-y+8),'#172329')
            ImageDraw.Draw(im).text((4-x,4-y),text,font=f,fill='#ffc470')
            m.atlas.tile(key,im)
        m.face(quad(d*.392,.302),None,'light',uv=m.atlas.tiles[key])
        m.label(quad(-d*.178,.699),'拉萨  LHASA','ffc470','172329','light')
    else:
        m.label(quad(0,1.021),'拉萨  LHASA','ffc470','172329','light')


def _cabin(m,centres,p,sleeper):
    trim='80533a' if p else '65796d'
    light='fff4db' if p else 'fff1cd'
    m.box(-1.406,.874,-END,1.406,.991,END,'4b5750')
    m.box(-1.332,.991,-END,1.332,1,END,MATTING,I)
    m.box(-1.34,3.175,-END,1.34,3.223,END,'f4eedc',I)
    m.box(-1.34,3.078,-END,-1.211,3.179,END,CREAM,I)
    m.box(1.211,3.078,-END,1.34,3.179,END,CREAM,I)
    x=.843 if sleeper else 0
    _carpet(m,x-.358,x+.358,CABIN,(CHERRY if sleeper else RUG) if p else RUNNER)
    for s in (-1,1):
        m.box(x+s*.321,1.005,-CABIN,x+s*.342,1.008,CABIN,
              'd8b583' if p else 'a7aa93',I)
        m.box(s*.544,3.131,-END,s*.727,3.174,END,light,'light')
        m.box(s*.491,3.122,-END,s*.536,3.176,END,trim,I)
        if p:
            m.box(s*.269,3.165,-END,s*.286,3.177,END,'c28f50',I)
            for z in centres:
                for j in range(4):
                    m.box(s*.72,3.157,z+j*.059,s*1.117,3.175,z+j*.059+.026,'7c8684',I)
        if not sleeper:
            # Open-tube luggage shelves on the 25B, lined bins on the 25T.
            if p:
                m.box(s*.812,2.861,-CABIN,s*1.329,2.918,CABIN,'c8b190',I)
                m.box(s*.838,2.83,-CABIN,s*1.03,2.862,CABIN,light,'light')
            else:
                for k in range(5):
                    t=.94+k*.084
                    m.box(s*t,2.863,-CABIN,s*(t+.035),2.894,CABIN,'a0a89a',I)
            m.box(s*.824,2.847,-CABIN,s*.898,2.981,CABIN,WOOD if p else METAL,I)
            for z in centres:
                m.box(s*.862,2.922,z-.025,s*1.293,3.174,z+.025,'acafa3',I)
                m.box(s*.541,3.121,z-.018,s*.729,3.147,z+.018,'bfb5a1',I)
            # A few tagged bags leave the remaining shelves visibly open.
            for k in range(1,len(centres),4):
                z=centres[k]+.441
                m.box(s*.93,2.913,z-.271,s*1.27,3.113,z+.271,
                      RUSSET if s>0 else BLUE_SEAT,I)
                for t in (-1,1):
                    m.box(s*.92,2.924,z+t*.173,s*1.273,3.118,z+t*.173+.032,'dfbc86',I)
        # The passenger section is set back from each vestibule, leaving
        # space to move from the door dismount to the gangway.
        if not sleeper:
            m.box(s*.608,1,-CABIN,s*1.324,3.142,-CABIN-.056,'ded4c1',I)
            m.box(s*.608,1,CABIN,s*1.324,3.142,CABIN+.056,'ded4c1',I)
            for d in (-1,1):
                m.box(s*.57,1, d*CABIN,s*.625,3.121,d*(CABIN+.064),trim,I)
                m.box(s*.668,1.846,d*(CABIN-.006),s*1.234,2.742,d*CABIN,'a1bbb6',I)
        if not sleeper and p:
            m.box(-.618,2.788,s*CABIN,.618,3.17,s*(CABIN+.052),trim,I)
            _screen(m,s,CABIN)
    if not p:
        for z in centres[1::2]:
            _fan(m,z)
    # Water urn and tap in the vestibule.
    m.box(-1.316,1,-10.542,-.777,1.661,-9.977,trim,I)
    m.box(-1.32,1.661,-10.56,-.75,1.704,-9.957,'c8c8b9',I)
    m.rod((-1.103,1.706,-10.223),(-1.103,2.419,-10.223),.186,METAL,I,n=14)
    m.rod((-1.103,2.419,-10.223),(-1.103,2.484,-10.223),.20,'626f6d',I,n=12)
    m.box(-.942,1.849,-10.252,-.824,1.909,-10.201,'536160',I)
    m.box(-.846,1.894,-10.252,-.814,1.977,-10.201,'bd4634',I)
    # Polished cap and a narrow sight glass behind the tap.
    m.rod((-1.103,2.484,-10.223),(-1.103,2.531,-10.223),.047,DARK_OAK,I,n=7)
    m.box(-.966,1.818,-10.141,-.932,2.362,-10.11,'48575b',I)
    m.box(-.931,1.841,-10.137,-.925,2.197,-10.116,'83bccc',I)
    for n in range(5):
        m.box(-.933,1.859+.11*n,-10.148,-.921,1.868+.11*n,-10.125,METAL,I)
    from detail.galley import cup
    cup(m,-.837,1.705,-10.223,True,handle=False)
    m.label(side(1,-10.25,1.427,.293,.149,-.77),'开水','fff7df',trim,I)


def _oxygen(m,x,y,z):
    m.box(x-.016,y-.072,z-.111,x,y+.072,z+.111,'d5d7c7',I)
    m.disc((x+.003,y,z),(1,0,0),.05,'247b75',I,n=8)
    m.disc((x+.005,y,z),(1,0,0),.025,'1e3f42',I,n=8)


def _benches(m,centres,pitch,p):
    import seatbase
    from detail import galley
    for j,z in enumerate(centres):
        for s in (-1,1):
            if (j+s)%3==0:galley.tea_set(m,s,z-.05,.959,1.753,j%2==0)
            shade=BLUE_SEAT if p else JADE
            seatbase.brace(m,s,z,.686,1.692,1.225)
            m.box(s*.686,1.692,z-.246,s*1.323,1.742,z+.246,WOOD,I)
            m.box(s*.7,1.742,z-.235,s*1.322,1.752,z+.235,TWEED if p else LINEN,I)
            m.box(s*1.225,1,z-.052,s*1.318,1.692,z+.052,'7a827a',I)
            for d in (-1,1):
                # A two-place seat instead of three at each outer end.
                pair=s<0 or (s>0 and d*z>centres[-1]-.001)
                edge=.423 if s<0 else (.606 if pair else .304)
                rear=z+d*(pitch/2-.014)
                def box(l,y,u,r,Y,v,col):
                    m.box(s*l,y,rear-d*u,s*r,Y,rear-d*v,col,I)
                seatbase.fixed(m,s,rear-.26*d,edge,1.35,oxygen=bool(p))
                # The vinyl bench returns underneath with a rounded front lip.
                top=2.116 if p else 1.928
                profiled(m,s*edge,s*1.308,rear,-d,[(.016,1.35,shade),(.436,1.35,shade),
                    (.496,1.382,shade),(.509,1.426,shade),(.494,1.463,shade),
                    (.451,1.485,shade),(.03,1.478,shade)])
                profiled(m,s*edge,s*1.308,rear,-d,[(.008,1.478,shade),(.162,1.478,shade),
                    (.169,1.616,shade),(.135,top-.02,shade),(.102,top,shade),(.008,top,shade)])
                m.face([(s*q,h,rear-d*t) for q,h,t in [(edge,1.425,.512),(edge,1.436,.508),
                    (1.306,1.436,.508),(1.306,1.425,.512)]],'dbcda1',I,(0,0,-d))
                box(edge-.015,1.481,.014,edge+.019,1.711,.124,'b6b8a8')
                box(edge-.027,1.676,.013,edge+.036,1.73,.431,
                    WOOD if p else DARK_OAK)
                if p:
                    for i in range(2 if pair else 3):
                        w=(1.308-edge)/(2 if pair else 3)
                        profiled(m,s*(edge+w*i+.018),s*(edge+w*(i+1)-.018),rear,-d,[
                                (.007,1.994,LINEN),(.174,1.994,LINEN),(.17,2.12,LINEN),
                                (.147,2.169,LINEN),(.112,2.183,LINEN),(.007,2.178,LINEN)])
                    # Manifold in the seat pedestal, directly accessible from aisle.
                    if s<0:
                        _oxygen(m,-edge-.054,1.185,rear-.26*d)
                    else:
                        box(edge+.05,1.11,.146,edge+.064,1.26,.358,'d5d7c7')
                        m.disc((edge+.046,1.185,rear-.25*d),(-1,0,0),.05,'247b75',I,n=8)
                else:
                    box(edge-.004,1.914,.005,1.312,1.973,.157,TWEED)
    floor(m,-.372,-CABIN,.372,CABIN,'aisle')


def _sleepers(m,centres,pitch,p):
    """Offset corridor, opening into eleven open bays or eight soft compartments."""
    wood=WOOD if p else METAL
    cloth=CHERRY if p else TEAL
    floor(m,.488,-CABIN,1.152,CABIN,'aisle')
    for j in range(len(centres)+1):
        z=(j-len(centres)/2)*pitch
        m.box(-1.301,1,z-.028,.445,3.174,z+.028,'ead9c1' if p else 'c9c8b0',I)
        m.box(.419,1,z-.042,.48,3.175,z+.042,wood,I)
    for j,z in enumerate(centres):
        m.box(.445,2.654,z-pitch*.5-.012,.488,2.79,z-pitch*.5+.18,'465259',I)
        m.label(side(1,z-pitch*.5+.094,2.722,.11,.103,.49),str(j+1).zfill(2),
                'ffe09a','6a4734' if p else '435955',I,'din')
        floor(m,-.842,z-.328,.531,z+.328,'berth_'+str(j))
        # Narrow folding tables along the running side.
        m.box(1.132,1.674,z-.294,1.324,1.721,z+.294,wood,I)
        m.box(-1.321,1.654,z-.238,-.979,1.719,z+.238,wood,I)
        for d in (-1,1):
            depth=pitch/2-.04
            sidewall=z+d*depth
            if p:
                m.box(.366,1,z+d*.445,.453,3.169,sidewall,DARK_OAK,I)
                m.box(.453,1.889,z+d*.536,.464,2.652,z+d*.998,'813636',I)
                m.box(.464,2.546,z+d*.536,.47,2.572,z+d*.998,'d5a76c',I)
                m.box(.465,2.703,z+d*.583,.488,2.789,z+d*.742,'fff4cf','light')
            # Frame, mattress, blanket, head pillow and a low fall guard.
            for n,y in enumerate((1.362,2.263) if p else (1.304,1.947,2.569)):
                def bunk(x,h,a,X,H,b,c):
                    m.box(x,y+h,sidewall-d*a,X,y+H,sidewall-d*b,c,I)
                w=.629 if p else .493
                bunk(-1.295,-.076,0,.364,0,w,'77746b')
                bunk(-1.289,0,.002,.36,.095,w-.007,LINEN)
                u=sidewall-d*w*.5
                _cotton(m,-.742,.332,y+.095,u,w*.5-.018,cloth)
                from detail import linen
                linen.module(m,-.755,y+.315,sidewall+.009*d,d,True)
                pillow(m,-1.102,u,y+.094,.355,w-.094)
                # Reading light and two-tone surround, one per upper/lower berth.
                if p:
                    m.box(-1.269,y+.524,sidewall-d*.014,-1.046,y+.599,sidewall-d*.043,'69583f',I)
                    m.face([(-1.254,y+.549,sidewall-d*.045),(-1.254,y+.581,sidewall-d*.045),
                            (-1.096,y+.581,sidewall-d*.045),(-1.096,y+.549,sidewall-d*.045)],
                           'fff0cb','light',(0,0,-d))
                if n:
                    bunk(-.581,.155,w-.045,.267,.306,w-.015,wood)
                if p:
                    bunk(.235,.16,.028,.297,.18,w-.031,'c9af78')
                    _oxygen(m,.361,y+.008,sidewall-d*.293)
            if d>0:
                for t in (.048,.348):
                    m.box(.364,1.061,sidewall-d*t,.398,2.737,sidewall-d*(t+.03),'707e78',I)
                for k in range(6):
                    m.box(.36,1.21+k*.259,sidewall-.384,.412,1.244+k*.259,sidewall-.04,'9da799',I)
        if p:
            m.box(.36,2.891,z-.451,.451,3.155,z+.451,wood,I)
            m.box(-1.24,2.991,z-.177,.13,3.156,z+.177,'ffebca','light')
    if p:
        for d in (-1,1):
            m.box(.402,2.783,d*CABIN,1.303,3.173,d*(CABIN+.04),wood,I)
            _screen(m,d,CABIN,True)


def build(m,key):
    _,_,gang1,gang2,_=MODELS[key]
    p=key.startswith('qz25t_')
    sleeper=key.endswith(('_rw','_yw'))
    count=(8 if p else 11) if sleeper else (10 if p else 13)
    pitch=(CABIN-.055)*2/count
    centres=[(j-(count-1)/2)*pitch for j in range(count)]
    width=(1.584 if sleeper else 1.462) if p else (1.235 if sleeper else 1.166)
    windows=[(z,width) for z in centres]
    _roof(m,p)
    _equipment(m,p)
    for s in (-1,1):
        _panel(m,s,-END,-DOOR-.493,[],p)
        _panel(m,s,-DOOR+.493,DOOR-.493,windows,p)
        _panel(m,s,DOOR+.493,END,[],p)
        _signage(m,s,p,sleeper)
        for j,z in enumerate((-DOOR,DOOR)):
            index=('left_' if s<0 else 'right_')+str(j)
            passenger_door(m,s,z,False,index,1 if j==0 else -1)
            # The warning and door tread follow the moving leaf.
            if p:
                m.box(s*1.424,1.024,z-.452,s*1.437,1.098,z+.452,'a8ada6','door_'+index)
                m.box(s*1.422,1.546,z-.452,s*1.437,1.618,z-.416,'9baaa0','door_'+index)
        open_end=gang1 if s>0 else gang2
        end_wall(m,s*END,s,False,open_end)
        coupler(m,LENGTH,s)
        floor(m,-1.053,s*(CABIN-.08),1.053,s*(END-.064),'vestibule_'+str(s+1))
        if open_end:
            floor(m,-.554,s*(END-.079),.554,s*LENGTH/2,'gangway_'+str(s+1))
    _cabin(m,centres,p,sleeper)
    if sleeper:
        _sleepers(m,centres,pitch,p)
    else:
        _benches(m,centres,pitch,p)
