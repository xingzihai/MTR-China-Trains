"""HXD1C. Dual-cab six-axle Zhuzhou freight electric."""
from math import sin,cos,pi
from hxd import wall_label, side_plate, clipped
from zhuzhou import roof, underside, skirt, BLACK, SLATE, STEEL, BRIGHT, GLASS, SUN, SILL
from zhuzhou import _panels, _sections, _surface, _side_pane, _windshield, _liner, _rim
from running import coupler
MODELS={'hxd1c':(22.67,6.005)}
END=MODELS['hxd1c'][0]/2
WHITE='f1f2ec'
RED='ce2939'
BLUE='195397'
DARK='102e53'

def desk(key):
    return (9.585,.48,8.011,BLUE)

def build(m,key):
    length,bg=MODELS[key]
    hull(m)
    roof(m,True,END)
    underside(m,True,bg)
    for d in (-1,1):
        sides(m,d)
        cab(m,d)
        skirt(m,True,END,d)
        coupler(m,length,d)

# Each section follows the creases wrapping around the canted windscreen.
# Heights, front depth, width of front, width at side, radius, paints.
ROWS=[
 (1.18,.61,1.09,1.42,.50,SILL,SILL),
 (1.47,.43,1.09,1.42,.49,BLUE,BLUE),
 (1.56,.404,1.09,1.42,.49,WHITE,WHITE),
 (2.08,.404,1.09,1.42,.49,BLUE,WHITE),
 (2.18,.404,1.09,1.42,.49,BLUE,WHITE),
 (2.46,.455,1.09,1.42,.49,BLUE,WHITE),
 (2.57,.517,1.09,1.42,.49,DARK,WHITE),
 (3.54,1.085,1.075,1.42,.49,BLUE,BLUE),
 (3.71,1.19,1.045,1.355,.46,BLUE,BLUE),
 (3.98,1.385,.953,1.157,.37,BLUE,BLUE),
 (4.10,1.558,.87,1.014,.27,STEEL,STEEL)
]
def hull(m):
    _panels(m,'hxd1c',END,ROWS)

def sides(m,s):
    def panel(x,z,y,Z,Y,c):
        side_plate(m,s,x,[(z,y),(Z,y),(Z,Y),(z,Y)],c)
    for d in (-1,1):
        def plate(x,pts,c):
            side_plate(m,s,x,[(d*z,y) for z,y in pts],c)
        plate(1.423,[(5.696,1.56),(6.617,1.56),(6.617,2.08),
                     (5.696,3.54)],WHITE)
        plate(1.427,[(5.696,1.56),(9.87,1.56),(9.87,2.08),(5.696,2.08)],WHITE)
        for z in (7.766,8.283):
            m.box(s*1.309,.432,d*z,s*1.382,.974,d*(z+.04),SLATE)
        for i in range(3):
            y=.447+i*.215
            m.box(s*1.303,y,d*7.704,s*1.468,y+.04,d*8.324,STEEL)
            panel(1.47,d*7.72,y+.012,d*8.29,y+.033,BRIGHT)
        _side_pane(m,'hxd1c',s,d)
        wall_label(m,s,d*9.157,2.288,1.133,.175,'HXD1C 6217',WHITE,BLUE,'din',1.429)
        wall_label(m,s,d*9.157,1.866,.731,.193,'宁局邕段',BLUE,WHITE,'serif',1.431)
        wall_label(m,s,d*9.898,1.681,.117,.157,'Ⅰ' if d>0 else 'Ⅱ',BLUE,WHITE,'bold',1.44)
        for j in range(5):
            z=d*(.55+j*1.401)
            m.box(s*1.42,1.209,z-.028,s*1.451,1.343,z+.028,SLATE)
            panel(1.453,z-.009,1.23,z+.009,1.321,BRIGHT)
        z=d*3.58
        m.box(s*1.42,1.593,z-.16,s*1.467,1.721,z+.16,SLATE)
        panel(1.469,z-.127,1.607,z+.127,1.658,BLACK)
        # Removable filter panels on steeply raked roof shoulders.
        for j in range(10):
            z=d*(1.702+j*.517)
            def vane(y,Y,off,c):
                def point(h,t):
                    w=1.355-(h-3.71)*.198/.27
                    return s*(w+off),h,z+d*t
                m.face([point(y,0),point(y,.492),point(Y,.492),point(Y,0)],c,normal=(s,1,0))
            vane(3.723,3.963,.007,SLATE)
            for i in range(5):
                y=3.735+i*.045
                vane(y,y+.018,.013,'8c969f')
    wall_label(m,s,1.529*s,2.437,2.965,.958,'和 谐',RED,WHITE,'serif',1.43)
    wall_label(m,s,-.309*s,2.305,.488,.366,'HX',RED,WHITE,'serif',1.43)
    wall_label(m,s,-.676*s,2.245,.163,.186,'D',RED,WHITE,'serif',1.43)
    wall_label(m,s,-2.04*s,2.391,2.446,.578,'1C6217',RED,WHITE,'serif',1.43)
    wall_label(m,s,4.35,1.276,1.22,.113,'最高速度 120 km/h',WHITE,SILL,x=1.427)
    wall_label(m,s,-4.22,1.276,.962,.124,'7200 kW',WHITE,SILL,x=1.427)

def cab(m,d):
    forward,back=('headlight','taillight') if d==1 else ('taillight','headlight')
    normal=(0,0,d)
    v=_surface(list(_sections(ROWS,True)),END,d)
    _liner(m,'hxd1c',v,d,END)
    def face(pts,r,c):
        m.face([v(x,y,r) for x,y in pts],c,normal=normal)
    def lamp(x,y,r,z,tail=False):
        m.rod(v(x,y,-.062),(x,y,d*z),r,BRIGHT,n=12)
        _rim(m,x,y,d,d*z,r)
        for k,(a,c,g) in enumerate([(.894,BLACK,'body'),(.798,'92253a' if tail else 'cedadd','body'),
                       (.569,'581027' if tail else SLATE,'body'),(.774,'ff3037' if tail else 'fff5b3',back if tail else forward),
                       (.419,'ff8c70' if tail else 'fffde7',back if tail else forward)]):
            m.disc((x,y,d*(z+.004*(k+1))),normal,r*a,c,g,n=12)
    for s in (-1,1):
        _windshield(m,'hxd1c',v,d,s)
        m.rod(v(.371*s,2.283,.054),v(1.046*s,2.283,.054),.017,BRIGHT,n=6)
        for x in (.374,1.034):
            m.rod(v(x*s,2.283,.059),v(x*s,2.283,-.01),.022,STEEL,n=5)
        for a,r,c in [(0,.008,STEEL),(.021,.013,BRIGHT),(.047,.019,SLATE)]:
            face([(s*x,y) for x,y in clipped(.534+a,1.654+a,1.074-a,2.026-a,.053)],r,c)
        lamp(.91*s,1.84,.121,END-.329)
        lamp(.681*s,1.84,.088,END-.338,True)
        # Two recessed main beams in a raised high-level enclosure.
        lamp(.137*s,3.779,.114,END-1.039)
        def arc(i,r):
            t=i*pi*.77/10
            return s*.82*r*sin(t),2.286+.78*r*cos(t)
        for i in range(10):
            face([arc(i,.138),arc(i+1,.138),arc(i+1,.105),arc(i,.105)],.021,BRIGHT)
    m.box(-.307,3.598,d*(END-1.562),.307,3.97,d*(END-1.109),DARK)
    for y,Y,w in [(2.158,2.18,.094),(2.18,2.286,.026),(2.286,2.313,.055)]:
        face([(-w,y),(w,y),(w,Y),(-w,Y)],.024,BRIGHT)
    for t,y,Y,w,font in [('和 谐',1.878,2.055,.35,'serif'),('HXD1C 6217',1.681,1.828,.491,'din')]:
        m.label([v(-d*w,Y,.014),v(-d*w,y,.014),v(d*w,y,.014),v(d*w,Y,.014)],t,RED,WHITE,font=font)
