"""SS4 improved series, one Bo-Bo power section. Cab faces positive Z."""
from running import panto, coupler
from shaoshan import (rect, badge, METAL, BLACK, IRON, SILVER, PANE, SKY,
                      power_shell, _pane, DETAIL, optic, desk as shaft_position, SS4 as PROFILE)

MODELS={'ss4g':(16.416,4.10)}
BLUE, NAVY, MILK, RED = '2667a9','163e75','f8efcf','c93232'
Z=7.60
def desk(key):
    return shaft_position(key)

def shell(m):
    power_shell(m,'ss4g',1)

def nose(m,serial):
    def face(pts,c,d=.006):
        m.face([(x,y,Z+d) for x,y in pts],c,normal=(0,0,1))
    def lamp(x,y,z,r,tail=False):
        optic(m,x,y,1,z,r,tail,'taillight' if tail else 'headlight')
    # Broad wing, railway crest, high and low lamps.
    face([(-1.253,2.002),(-.324,1.757),(.324,1.757),(1.253,2.002)],MILK)
    badge(m,1,2.188,Z+.014,RED,.909)
    face(rect(-.641,1.363,.641,1.671,.015),NAVY)
    m.label([(-.612,1.651,Z+.011),(-.612,1.391,Z+.011),(.612,1.391,Z+.011),
             (.612,1.651,Z+.011)],serial,'fff8e9',BLUE,font='din')
    m.rod((0,3.83,7.008),(0,3.83,7.436),.233,BLUE,n=16)
    lamp(0,3.83,7.466,.193)
    for s in [-1,1]:
        for k,c in enumerate((METAL,BLACK)):
            a=.669+k*.025
            face([(x*s,y) for x,y in rect(a,1.909+k*.021,1.191-k*.025,2.164-k*.021,.053)],c,.012+.006*k)
        lamp(1.04*s,2.035,7.647,.109)
        lamp(.807*s,2.035,7.642,.081,True)
        _pane(m,'ss4g',1,s,False)
        m.box(.075*s,3.537,7.326,1.211*s,3.581,7.469,BLUE)
        # Grabs ahead of the windscreen.
        m.rod((.295*s,2.298,7.665),(1.137*s,2.298,7.665),.016,IRON,n=6)
        for x in (.294,1.137):
            m.rod((x*s,2.298,7.595),(x*s,2.298,7.667),.02,METAL,n=6)

def flank(m,s,serial):
    def face(pts,c,t=1.425):
        m.face([(s*t,y,z) for z,y in pts],c,normal=(s,0,0))
    def box(a,b,y,h,z,Z,c):
        m.box(s*a,y,z,s*b,h,Z,c)
    def label(z,y,w,h,text,fg,bg,font='bold'):
        a,b=z+s*w/2,z-s*w/2
        m.label([(s*1.441,y+h,a),(s*1.441,y,a),(s*1.441,y,b),(s*1.441,y+h,b)],
                text,fg,bg,font=font)
    # Equipment compartment. The lower intake shutters sit beneath the
    # inspection windows. Two bays carry resistance brake grilles.
    for j in range(8):
        z=-6.627+j*1.451
        face(rect(z-.705,2.024,z+.705,3.59),BLUE)
        if j in (1,3,5,7):
            for i,col in enumerate((SILVER,BLACK,PANE)):
                a=.026*i
                face(rect(z-.43+a,3.029+a,z+.43-a,3.506-a,.078),col,1.43+i*.005)
            face(rect(z-.365,3.241,z+.365,3.415,.031),SKY,1.447)
        else:
            for t in range(3):
                y=3.107+t*.14
                box(1.426,1.451,y,y+.032,z-.663,z+.663,'437bb8')
        face(rect(z-.631,2.117,z+.631,2.935),NAVY,1.431)
        face(rect(z-.605,2.148,z+.605,2.907),BLACK,1.436)
        for i in range(13):
            y=2.163+i*.056
            m.face([(s*x,v,u) for x,v,u in [(1.448,y,z-.59),(1.448,y,z+.59),
                    (1.438,y+.033,z+.59),(1.438,y+.033,z-.59)]],'526884',normal=(s,0,0))
        for a in (-.623,-.209,.209,.623):
            box(1.432,1.45,2.146,2.926,z+a-.013,z+a+.013,NAVY)
    for z in (-7.431,4.371):
        box(1.416,1.451,2.012,3.586,z,z+.069,BLUE)
    label(-1.036,1.419,1.054,.192,'太局湖段',MILK,BLUE)
    label(-2.487,1.407,1.039,.21,'株洲电力机车厂',MILK,'8c292f')
    label(2.177,1.387,1.292,.138,'最高速度 100 km/h',MILK,BLUE)
    # Gasket, side panes, diagonal mirror bracket and boarding steps.
    door=desk('ss4g')[2]
    _pane(m,'ss4g',1,s,True)
    m.rod((s*1.427,3.516,6.883),(s*1.501,3.332,6.913),.019,IRON,n=8)
    box(1.462,1.545,3.001,3.373,6.862,6.944,BLACK)
    box(1.469,1.539,3.021,3.343,6.858,6.86,DETAIL)
    label(6.35,2.209,1.262,.226,serial,RED,MILK,'din')
    label(6.35,2.052,.691,.122,'太局湖段',RED,MILK)
    for z in (door-.286,door+.286):
        box(1.334,1.38,.388,.983,z,z+.043,IRON)
    for j in range(3):
        y=.394+j*.25
        box(1.338,1.472,y,y+.044,door-.322,door+.357,DETAIL)
        face(rect(door-.298,y+.019,door+.34,y+.039),SILVER,1.475)

def chassis(m):
    m.box(-1.148,.49,-1.261,1.148,1.152,1.261,IRON)
    m.box(-1.259,.875,6.512,1.259,.979,Z,NAVY)
    m.box(-1.259,.979,7.056,1.259,1.194,Z,NAVY)
    m.box(-1.254,.887,-Z,1.254,1.176,-6.37,NAVY)
    # Rear gangway, six flexible rubber folds, trainlines and HV jumpers.
    m.box(-.605,1.26,-8.102,.605,3.572,-Z,BLACK)
    for i in range(6):
        z=-7.644-i*.093
        m.box(-.662,1.221,z-.041,.662,3.629,z,IRON)
    m.box(-.587,1.279,-8.194,.587,3.51,-8.093,BLACK)
    for s in (-1,1):
        def box(a,b,y,h,z,Z,c):
            m.box(s*a,y,z,s*b,h,Z,c)
        for j in (-1,1):
            m.rod((s*.926,.803,j*1.07),(s*.926,.803,j*2.143),.279,IRON,n=12)
            for z in (1.29,1.956):
                m.rod((s*.926,.803,j*z),(s*.926,.803,j*(z+.071)),.291,METAL,n=12)
        for i in range(4):
            z=-1.036+i*.524
            box(1.137,1.192,.572,1.033,z,z+.488,METAL)
            box(1.192,1.205,.612,.997,z+.025,z+.463,'536074')
            box(1.204,1.238,.883,.911,z+.179,z+.301,SILVER)
        box(.015,1.212,.305,.521,7.033,7.579,BLUE)
        box(.331,1.212,.496,.876,7.036,7.579,BLUE)
        box(.024,1.236,.309,.351,7.461,7.605,IRON)
        for i in range(4):
            x=.361+i*.208
            m.face([(s*a,b,7.584) for a,b in [(x,.366),(x+.135,.366),(x+.205,.815),(x+.07,.815)]],
                   MILK,normal=(0,0,1))
        for z in (-1,1):
            for x in (.65,.982):
                m.rod((s*x,.986,z*7.51),(s*x,.986,z*7.709),.092,IRON,n=10)
                m.disc((s*x,.986,z*7.714),(0,0,z),.066,RED if x>.7 else 'e4bd49',n=8)
            line=[(.984,.953,7.728),(.876,.644,7.82),(.696,.497,7.746),(.633,.578,7.653)]
            for p,q in zip(line,line[1:]):
                m.rod((s*p[0],p[1],z*p[2]),(s*q[0],q[1],z*q[2]),.034,BLACK,n=6)
        for x in (.873,1.087):
            box(x-.084,x+.084,2.849,3.262,-7.731,-7.595,IRON)
            m.rod((s*x,3.045,-7.72),(s*x,2.38,-8.136),.054,BLACK)
            m.rod((s*x,2.38,-8.136),(s*x,2.38,-8.207),.054,BLACK)
        coupler(m,MODELS['ss4g'][0],s)

def roof(m,raised):
    y=4.036
    panto(m,3.53,y,1,raised)
    m.box(-.647,y,5.444,.647,4.263,6.798,'888e94')
    m.box(-.612,4.263,5.497,.612,4.294,6.744,SILVER)
    m.disc((0,4.298,6.123),(0,1,0),.437,IRON,n=16)
    for i in range(-4,5):
        w=(.424**2-(i*.09)**2)**.5
        m.face([(x,4.305,6.123+i*.09+d) for x,d in rect(-w,-.014,w,.014)],METAL,normal=(0,1,0))
    for s in (-1,1):
        x=.855*s
        m.rod((x,4.122,6.154),(x,4.122,6.839),.054,IRON,n=6)
        m.rod((x,4.122,6.741),(x,4.122,6.983),.098,METAL)
        m.disc((x,4.122,6.987),(0,0,1),.078,BLACK,n=8)
        m.box(.868*s,y,-7.398,1.024*s,y+.047,5.246,METAL)
        for i in range(34):
            z=-7.364+i*.37
            m.box(.874*s,y+.047,z,1.022*s,y+.068,z+.227,IRON)
    m.box(-.686,y,-3.53,.733,4.197,-1.039,METAL)
    for z in (-2.86,-1.696):
        m.disc((0,4.204,z),(0,1,0),.518,BLACK,n=16)
        for i in range(-5,6):
            w=(.518**2-(i*.09)**2)**.5
            m.face([(x,4.21,z+i*.09+d) for x,d in rect(-w,-.025,w,.025)],IRON,normal=(0,1,0))
    # Copper busbar over a row of brown ceramic insulators.
    prev=(.383,4.254,2.685)
    for x,z in [(.383,1.827),(.379,.093),(.38,-4.223),(.376,-6.845)]:
        m.box(x-.133,y,z-.133,x+.133,y+.057,z+.133,IRON)
        m.rod((x,y+.044,z),(x,y+.496,z),.069,'69392e',n=6)
        for j in range(6):
            h=y+.073+j*.064
            m.rod((x,h,z),(x,h+.032,z),.115,'914a3b',n=6)
        m.rod(prev,(x,y+.47,z),.032,'b08051',n=6)
        prev=(x,y+.47,z)
    m.rod(prev,(0,4.418,-8.184),.034,'b08051',n=6)
    m.box(-.602,y,-.444,-.06,4.286,.444,'888e94')
    m.rod((-.336,4.251,.124),(.376,y+.469,.095),.043,IRON,n=6)

def build(m,key,raised=True):
    length,_=MODELS[key]
    serial='SS₄ 0968'+('B' if raised else 'A')
    shell(m)
    nose(m,serial)
    for s in (-1,1): flank(m,s,serial)
    chassis(m)
    roof(m,raised)
