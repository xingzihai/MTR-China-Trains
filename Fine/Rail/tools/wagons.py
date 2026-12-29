"""Detailed Chinese four-axle freight stock, in metres."""
import math
import random
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

from running import coupler
import cargo_fit

# Over couplers, pivot offset. CRRC prototype data. Lateral dimensions
# and heights compressed to fit the same loading gauge as the coaches.
MODELS = {
    'c70': (13.976, 4.605), 'c70_empty': (13.976, 4.605),
    'p70': (17.066, 6.05),
    'nx70': (16.366, 5.46), 'nx70_empty': (16.366, 5.46),
    'x70': (13.466, 4.50), 'gq70': (12.216, 4.25),
}

INK, IRON, STEEL, SHINE = '1b1e21', '34383c', '53585a', 'a4a5a0'
WHITE, YELLOW = 'f7f4de', 'ffbf27'
BOTH = (-1, 1)
CAST, BRIGHT, FRAME = STEEL+'@metal', SHINE+'@metal', IRON+'@metal'



@lru_cache(None)
def font(cjk):
    return ImageFont.truetype('/usr/share/fonts/' + (
        'opentype/noto/NotoSansCJK-Bold.ttc' if cjk else
        'truetype/dejavu/DejaVuSansCondensed-Bold.ttf'), 44, index=2 if cjk else 0)


def paint(im, text, rect, fg):
    f = font(not text.isascii())
    x0, y0, x1, y1 = f.getbbox(text)
    mask = Image.new('L', (x1-x0, y1-y0))
    ImageDraw.Draw(mask).text((-x0, -y0), text, font=f, fill=255)
    x, y, w, h = rect
    im.paste('#'+fg, (x, y, x+w, y+h), mask.resize((w, h), Image.Resampling.LANCZOS))


def stencil(m, text, bg, fg=WHITE, large=False):
    """Reusable compact atlas tiles. Multi-line inspection and weight tables."""
    key = ('freight', text, bg, fg, large)
    if key not in m.atlas.tiles:
        lines = text.split('|')
        h = 20 if len(lines) > 1 else (56 if large else 32)
        w = max(32, min(640 if large else 268, int(max(font(not t.isascii()).getlength(t) for t in lines)*h/34)))
        im = Image.new('RGB', (w+6, (h+5)*len(lines)+2), '#'+bg)
        for i, t in enumerate(lines):
            paint(im, t, (3, 3+i*(h+5), w, h), fg)
        m.atlas.tile(key, im)
    return m.atlas.tiles[key]


def mark(m, s, x, y, z, w, h, text, bg, fg=WHITE, end=False):
    # Side inscriptions read towards -Z at +X. End inscriptions towards +X at +Z.
    def p(a, b):
        return (z+s*a, y+b, x*s) if end else (x*s, y+b, z-s*a)
    m.face([p(-w/2,h/2), p(-w/2,-h/2), p(w/2,-h/2), p(w/2,h/2)],
           None, uv=stencil(m, text, bg, fg))


def handbrake(m, z, x, y):
    # Continuous cast rim, fluted hub, five radial spokes, geared spindle.
    m.box(x-.116,.98,z-.079,x+.116,y+.081,z,FRAME)
    m.box(x-.113,y-.108,z,x+.113,y+.102,z+.018,CAST)
    m.rod((x,y,z+.018),(x,y,z+.108),.047,IRON,n=12)
    m.rod((x,y,z+.105),(x,y,z+.134),.031,SHINE,n=5)
    rings=[]
    for i in range(30):
        a=math.tau*i/30
        def pt(r,h):
            return (x+r*math.sin(a), y+r*math.cos(a), z+.092+h)
        rings.append([pt(.18+.019*math.cos(k*math.tau/6),.019*math.sin(k*math.tau/6)) for k in range(6)])
        if i%6==0:
            m.rod(pt(.035,0),pt(.168,0),.013,STEEL,n=5)
    for i,row in enumerate(rings):
        for j in range(6):
            m.face([rings[i-1][j-1],rings[i-1][j],row[j],row[j-1]],'858278')
    for d in BOTH:
        for t in BOTH:
            m.disc((x+d*.088,y+t*.078,z+.021),(0,0,1),.014,SHINE,n=6)
    m.box(x-.06,y-.237,z-.022,x+.129,y-.147,z+.019,STEEL)
    m.rod((x+.056,y-.192,z+.031),(x+.189,y-.144,z+.031),.016,YELLOW,n=6)


def brake_lines(m,e,tank):
    # Air pipe, ball cocks, guarded flexible connections and brake rigging.
    for d in BOTH:
        for z in (e-.64,e-.202):
            m.box(-.687,.886,d*(z-.054),-.597,1.017,d*(z+.054),STEEL)
        path=[(-.647,.933,d*(e-.274)),(-.647,.788,d*(e-.10)),
              (-.647,.785,d*(e+.048)),(-.647,.702,d*(e+.115)),
              (-.59,.523,d*(e+.144)),(-.517,.47,d*(e+.157))]
        for i,(a,b) in enumerate(zip(path,path[1:])):
            m.rod(a,b,.034,STEEL if i<3 else INK,n=6)
        m.rod(path[-1],(-.469,.478,d*(e+.177)),.049,STEEL,n=8)
        m.box(-.697,.741,d*(e-.089),-.595,.831,d*(e+.019),CAST)
        m.rod((-.674,.786,d*(e-.002)),(-.829,.713,d*(e+.035)),.013,'b74732',n=6)
        # Notched anti-climber and triangular corner gussets.
        for x in BOTH:
            z=d*(e+.02)
            m.face([(x*.916,.835,z),(x*1.244,1.154,z),(x*.916,1.154,z)],STEEL,normal=(0,0,d))
            for h in (.98,1.104):
                m.disc((x*.97,h,z+d*.003),(0,0,d),.019,'bbb9ac',n=6)
    if tank:
        m.rod((-.647,.94,-e),(-.647,.94,e),.033,'7a6753',n=6)
        return
    for z in (-1.94,-.49):
        m.rod((-.793,.772,z-.008),(-.793,.772,z+.008),.195,CAST,n=12)
        m.rod((-.793,.772,z-.045),(-.793,.772,z+.045),.048,'8d7960',n=7)
    m.rod((-.791,.651,-1.239),(-.791,.468,-1.239),.032,STEEL,n=7)
    m.box(-.941,.491,-1.263,-.752,.515,-1.221,YELLOW)
    m.rod((-.687,.781,-.308),(.712,.781,-.308),.024,'79633f',n=6)
    for s in BOTH:
        m.rod((.755,.767,-1.604),(.25*s,.712,-1.916),.02,STEEL,n=6)
        m.rod((.25*s,.712,-1.916),(.25*s,.717,-2.7),.019,IRON,n=6)


def chassis(m, key):
    length, pivot = MODELS[key]
    e = length/2-.438
    tank = key == 'gq70'
    flat = key.startswith('nx70') or key == 'x70'
    frame = 'a63125' if key == 'x70' else IRON
    # Unoccupied vehicles still need a floor record to suppress the MTR default.
    m.box(-.06, 1, -.06, .06, 1, .06, INK, 'hit_floor_deck')
    if not tank:
        m.box(-.19,.73,-e,.19,1.165,e,INK)
        m.box(-.25,.716,-e,.25,.76,e,frame)
        for i in range(-4,5):
            z=(pivot-.1)*i/5
            m.box(-1.29,.94,z-.055,1.29,1.16,z+.055,frame)
    for s in BOTH:
        coupler(m,length,s)
        m.box(-1.32,.824,s*(e-.18),1.32,1.176,s*e,FRAME if frame==IRON else frame)
        m.box(-1.06,.975,s*(pivot-.245),1.06,1.16,s*(pivot+.245),IRON)
        if tank:
            m.box(-.55,.924,s*(pivot-.64),.55,1.21,s*e,IRON)
        elif not flat:
            m.box(s*1.20,1.01,-e,s*1.336,1.18,e,IRON)
            m.box(s*1.203,.994,-e,s*1.365,1.025,e,STEEL)
            for d in BOTH:
                for z in (2.18, e-.54):
                    m.box(s*1.335,1.05,z*d-.135,s*1.339,1.125,z*d+.135,WHITE)
        for d in BOTH:
            m.box(d*.464,.858,s*e,d*.914,.916,s*(e+.04),STEEL)
            m.box(d*.89,1.048,s*e,d*1.153,1.117,s*(e+.016),WHITE)
        # Corner stirrup, treads and mounting straps.
        z=s*(e-.324)
        for d in BOTH:
            m.box(s*1.324,.454,z+d*.196,s*1.365,1.047,z+d*.231,IRON)
        for y in (.446, .722):
            m.box(s*1.246,y,z-.237,s*1.407,y+.039,z+.237,STEEL)
    for t in BOTH:
        cargo_fit.plate(m,lambda u,v,h:(.684*t+t*u,1.059+v,t*(e+h)),'air' if t<0 else 'service')
    if not tank:
        m.rod((-.793,.772,-1.94),(-.793,.772,-.49),.202,'47494a',n=12)
        for z in (-1.72,-.71):
            m.rod((-.793,.772,z),(-.793,.772,z+.056),.213,IRON,n=12)
            m.box(-.829,.797,z,-.756,1.162,z+.05,IRON)
        m.rod((.785,.778,.41),(.785,.778,1.23),.166,STEEL)
        m.rod((.785,.778,.44),(.785,.778,-1.673),.044,'79746b')
        m.box(.635,.671,1.173,.922,1.135,1.456,IRON)
        m.rod((-.647,.94,-e),(-.647,.94,e),.033,'7a6753',n=5)
    brake_lines(m,e,tank)
    handbrake(m,e+.105,-.937,1.414 if flat else 1.65)
    cargo_fit.chassis(m,e,flat,tank)
    return e


def coal(m):
    # Slightly uneven load with separate mounds and an irregular, dark toe.
    rng = random.Random(721)
    rows = []
    shades=('16171a','1d1e23','23272c','2c2e32','35383c','41454a')
    for k in range(49):
        row = []
        for j in range(15):
            x = (j-7)*1.268/7
            z = (k-24)*6.43/24
            if 0 < j < 14:
                x += rng.uniform(-.062,.062)
            if 0 < k < 48:
                z += rng.uniform(-.088,.088)
            ridge = .46 + .103*math.cos(z*1.51) + .04*math.sin(z*2.484)
            y = 2.892 + ridge*(1-(abs(x)/1.269)**1.45)*min(1,(6.43-abs(z))/.82)
            row.append((x,y+rng.uniform(-.078,.078),z))
        if k:
            for a,b,c,d in zip(rows[-1],rows[-1][1:],row[1:],row):
                for t in ((a,b,d),(d,b,c)):
                    # Faceted anthracite pieces with a low-relief crown. Adjacent
                    # cells share their base edges, so looking down reveals no gaps.
                    shade=rng.randrange(4)
                    weights=[rng.uniform(.63,1.24) for _ in range(3)]
                    mid=[sum(v*w for v,w in zip(axis,weights))/sum(weights) for axis in zip(*t)]
                    mid[1]=min(3.546,mid[1]+rng.uniform(.022,.086))
                    for i,v in enumerate(t):
                        m.face((t[i-1],v,mid),shades[shade+rng.randrange(3)],normal=(0,1,0))
        rows.append(row)


def open_wagon(m, e, empty):
    wall, ribs, skin = '303336','414448','25292b'
    m.box(-1.335,1.16,-e,1.335,1.243,e,FRAME)
    for i in range(-5,6):
        m.box(-1.26,1.241,i*1.085-.011,1.26,1.249,i*1.085+.011,STEEL)
    for s in BOTH:
        m.box(-1.32,1.17,s*(e-.13),1.32,3.05,s*(e-.065),wall)
        m.box(s*1.266,1.174,-e+.072,s*1.324,3.06,e-.072,FRAME)
        m.box(s*1.232,3.032,-e,s*1.404,3.126,e,ribs)
        m.box(-1.232,3.032,s*(e-.174),1.232,3.126,s*e,ribs)
        for y in (1.29,1.68,2.13,2.603):
            m.box(-1.299,y,s*(e-.072),1.299,y+.092,s*(e+.018),ribs)
        mark(m,s,e-.059,2.86,0,1.18,.17,'C70   166 7285',wall,end=True)
        for d in BOTH:
            # End corner posts and external diagonal gussets.
            m.box(1.266*s,1.179,d*(e-.17),1.393*s,3.048,d*e,ribs)
            m.rod((1.357*s,1.277,d*(e-.21)),(1.357*s,2.996,d*(e-1.44)),.049,ribs,n=4)
            for j in range(4):
                z=d*(1.032+1.392*j)
                m.box(s*1.322,1.17,z-.079,s*1.389,3.049,z+.079,ribs)
                m.box(s*1.377,1.183,z-.102,s*1.404,1.39,z+.102,STEEL)
            for j in range(3):
                z=d*(1.728+1.392*j)
                # Three upper-hinged dump hatches on either side of the main door.
                m.box(s*1.322,1.198,z-.589,s*1.342,1.974,z+.589,INK)
                m.box(s*1.341,1.237,z-.554,s*1.364,1.939,z+.554,FRAME)
                for y in (1.355,1.681):
                    m.box(s*1.363,y,z-.487,s*1.396,y+.12,z+.487,wall)
                for u in BOTH:
                    for y, h in ((1.146,.174),(1.879,.157)):
                        m.box(s*1.349,y,z+.359*u-.047,s*1.406,y+h,z+.359*u+.047,STEEL)
                    zz=z+.359*u
                    m.rod((s*1.383,1.957,zz-.092),(s*1.383,1.957,zz+.092),.033,'878382',n=6)
                    m.disc((s*1.409,1.218,zz),(s,0,0),.026,'b6ad95',n=6)
                m.box(s*1.32,2.088,z-.618,s*1.36,2.14,z+.618,ribs)
                m.box(s*1.353,1.138,z-.196,s*1.389,1.171,z+.191,'76767a')
                cargo_fit.latches(m,s,z)
                # Hinge arms, locking pawl and vertical reinforcing flange.
                m.box(s*1.385,1.747,z-.024,s*1.405,1.895,z+.024,STEEL)
                m.box(s*1.389,1.878,z-.117,s*1.414,1.905,z+.038,SHINE)
            for i in range(4):
                zz=d*(1.032+1.392*i)
                m.box(s*1.382,1.392,zz-.032,s*1.398,3.037,zz+.032,STEEL)
                for y in (1.255,2.936):
                    m.disc((s*1.405,y,zz),(s,0,0),.019,'7d7e78',n=6)
            for y in (1.52,2.656):
                zz=.943*d
                m.box(s*1.355,y-.042,zz-.145,s*1.397,y+.042,zz+.122,STEEL)
                m.rod((s*1.387,y-.069,zz),(s*1.387,y+.069,zz),.027,'7a766f',n=6)
            m.box(s*1.32,1.193,.017*d,s*1.353,3.019,.963*d,skin)
            for y in (1.31,1.691,2.072,2.453,2.834):
                m.box(s*1.35,y,.096*d,s*1.389,y+.095,.882*d,ribs)
            m.box(s*1.355,1.205,.035*d,s*1.407,3.013,.114*d,STEEL)
        m.box(s*1.391,1.793,-.313,s*1.418,1.865,.265,'8c8a7a')
        m.rod((s*1.40,1.848,-.067),(s*1.40,2.217,-.067),.015,'af9d85',n=6)
        for zz in (-.26,.182):
            m.disc((s*1.418,1.827,zz),(s,0,0),.021,INK,n=6)
        for yy in (1.42,2.46):
            for d in BOTH:
                x=1.234*d
                m.rod((x,yy,s*(e-.049)),(x,yy+.263,s*(e-.049)),.017,STEEL,n=6)
        mark(m,s,1.329,2.665,s*4.512,1.04,.27,'166 7285',wall)
        mark(m,s,1.329,2.52,s*3.12,.861,.519,'载重 70t|自重 23.8t|容积 77m³|换长 1.3',wall)
        mark(m,s,1.329,2.633,s*1.728,.758,.328,'C70',wall)
        mark(m,s,1.329,2.586,-s*4.512,.926,.37,'定 检   26.10|厂 修   24.10|太 原   北 段',wall)
        mark(m,s,1.329,2.513,-s*1.728,.668,.176,'严禁攀登',wall)
        for j in range(5):
            y=1.29+.367*j
            m.box(s*1.316,y,s*(e-.55),s*1.418,y+.04,s*(e-.102),STEEL)
    if not empty:
        coal(m)


def covered_wagon(m,e):
    # Oxide-red steel box, arched roof, paired sliding doors and vent windows.
    wall, shadow, rib = '8b4131','562b27','a3523c'
    # Pressed steel panels break up the painted side in bays.
    m.box(-1.299,1.151,-e+.069,1.299,3.875,e-.069,wall)
    for d in BOTH:
        m.box(-1.301,1.172,d*(e-.096),1.301,3.836,d*(e-.015),wall+'@metal')
        for n in range(5):
            z=1.61+n*(e-1.68)/5
            m.box(-1.304,1.207,z*d,1.304,3.81,(z+(e-1.68)/5)*d,wall+'@metal')
    roof = [(1.356*math.sin(i*math.pi/40),3.827+.489*math.cos(i*math.pi/40))
            for i in range(-20,21)]
    for (x,y),(u,v) in zip(roof,roof[1:]):
        m.face([(x,y,-e),(x,y,e),(u,v,e),(u,v,-e)],'71544a',normal=(x+u,1,0))
        for j in range(-7,8):
            z=j*(e-.054)/7
            # Chamfered steel laps over the roof sheets.
            for a,b,h,l,ink in ((-.043,-.024,0,1,'624a3f'),(-.024,.024,1,1,'916859'),(.024,.043,1,0,'845d4d')):
                def arc(x,y,v,w):
                    return (x*(1+.013*v), y+.023*v,z+w)
                m.face([arc(x,y,h,a),arc(x,y,l,b),arc(u,v,l,b),arc(u,v,h,a)],
                       ink,normal=(x+u,1,0))
    for i in (-5,-2,2,5):
        z=i*1.31
        m.rod((0,4.294,z),(0,4.459,z),.135,STEEL)
        m.rod((0,4.432,z),(0,4.482,z),.206,'948074',n=18)
        m.rod((0,4.308,z),(0,4.325,z),.22,CAST,n=16)
        for i in range(8):
            a=math.tau*i/8
            x,u=.139*math.sin(a),z+.139*math.cos(a)
            m.rod((x,4.321,u),(x,4.434,u),.008,IRON,n=4)
    for s in BOTH:
        m.face([(x,y,s*e) for x,y in roof],wall+'@metal',normal=(0,0,s))
        m.box(-1.289,3.785,s*(e-.053),1.289,3.839,s*e,rib)
        for i in range(-4,5):
            x=i*.275
            m.disc((x,3.812,s*(e+.002)),(0,0,s),.018,'ca8a63',n=6)
        m.box(s*1.303,3.76,-e,s*1.379,3.86,e,rib)
        m.box(s*1.304,1.158,-e,s*1.355,1.257,e,rib)
        for y in (1.315,1.714,2.113,2.512,2.911,3.31,3.709):
            m.box(-1.25,y,s*(e-.07),1.25,y+.107,s*e,rib)
        mark(m,s,e-.012,3.565,0,1.383,.18,'P70   390 4617',wall,end=True)
        for d in BOTH:
            for i in range(6):
                z=d*(1.61+i*(e-1.68)/5)
                m.box(s*1.298,1.216,z-.065,s*1.368,3.796,z+.065,rib)
                m.box(s*1.354,1.195,z-.092,s*1.381,1.494,z+.092,'87412f')
            for z in (3.541*d,6.109*d):
                m.box(s*1.301,3.025,z-.49,s*1.337,3.634,z+.49,shadow)
                m.box(s*1.337,3.063,z-.453,s*1.345,3.596,z+.453,INK)
                for j in range(4):
                    y=3.088+j*.112
                    m.box(s*1.342,y,z-.422,s*1.363,y+.071,z+.422,'71382b')
                m.box(s*1.302,3.598,z-.514,s*1.403,3.674,z+.514,rib)
                # Thin rolled beads over the ventilator louvers.
                for k in range(4):
                    y=3.088+k*.112
                    m.face([(s*1.344,y+.073,z-.423),(s*1.344,y+.073,z+.423),
                            (s*1.375,y-.01,z+.423),(s*1.375,y-.01,z-.423)],'984632',normal=(s,.4,0))
                for t in BOTH:
                    m.box(s*1.352,3.031,z+t*.421,s*1.379,3.636,z+t*.456,shadow)
            # Recessed corrugated double doors, horizontal runners and latches.
            m.box(s*1.304,1.214,.006*d,s*1.336,3.671,1.547*d,shadow)
            m.box(s*1.334,1.247,.034*d,s*1.35,3.611,1.522*d,wall)
            for j in range(8):
                y=1.342+.279*j
                m.box(s*1.35,y,.182*d,s*1.387,y+.142,1.39*d,rib)
            for z in (.092*d,1.454*d):
                m.box(s*1.348,1.22,z-.042,s*1.388,3.67,z+.042,rib)
            for y in (1.33,3.52):
                m.box(s*1.375,y,1.124*d,s*1.41,y+.167,1.316*d,STEEL)
            m.rod((s*1.404,1.35,d*.102),(s*1.404,3.42,d*.102),.015,SHINE,n=5)
            for y in (1.428,2.036,2.624,3.412):
                m.box(s*1.379,y-.033,d*.053,s*1.417,y+.033,d*.15,CAST)
                m.disc((s*1.418,y,d*.071),(s,0,0),.014,SHINE,n=6)
                m.disc((s*1.418,y,d*1.207),(s,0,0),.013,'7b412f',n=6)
            m.rod((s*1.393,1.473,d*.264),(s*1.393,1.976,d*.264),.017,STEEL,n=5)
            for y in (1.468,1.969):
                m.rod((s*1.341,y,d*.264),(s*1.393,y,d*.264),.021,STEEL,n=5)
            for i in range(6):
                z=d*(1.61+i*(e-1.68)/5)
                for y in (1.266,1.429,3.698):
                    m.disc((s*1.382,y,z),(s,0,0),.018,'d28a67',n=6)
            for z in (.334,1.302):
                m.rod((s*1.349,3.664,z*d),(s*1.414,3.664,z*d),.06,IRON,n=10)
                m.disc((s*1.415,3.664,z*d),(s,0,0),.033,SHINE,n=7)
        for y in (1.215,3.646):
            m.box(s*1.34,y,-3.22,s*1.408,y+.065,3.22,shadow)
        m.box(s*1.387,2.123,-.325,s*1.42,2.199,.325,SHINE)
        mark(m,s,1.31,2.521,s*7.378,1.01,.216,'390 4617',wall)
        mark(m,s,1.31,2.483,s*6.109,.753,.354,'P70',wall)
        mark(m,s,1.31,2.409,s*4.826,.942,.72,'载重 70t|自重 24.6t|容积 145m³|换长 1.6',wall)
        mark(m,s,1.31,2.196,-s*6.109,.902,.396,'定 检   26.10|厂 修   24.10|太 原   北 段',wall)
        mark(m,s,1.31,1.797,-s*4.826,1.004,.188,'禁止溜放',wall)
        for i in range(7):
            y=1.312+i*.354
            m.box(s*1.302,y,-s*(e-.634),s*1.395,y+.036,-s*(e-.076),STEEL)


def container(m, z, d, long, color, trim, name, number):
    # d points towards the locking bars. 20 ft pair or one 40 ft container.
    h = 6.096 if long else 3.029
    y0,y1 = 1.286,3.775
    e = h-.104
    from finishes import texture
    coat = color+'@metal'
    texture(m.atlas,coat,((0,0,0),(1,1,0)))
    grain=m.atlas.tiles[('pbr',coat)]
    def grain_uv(t,y):
        f=1-abs((t/4)%2-1)
        v=1-abs((y-y0)%2-1)
        return grain[0][0]+f*(grain[2][0]-grain[0][0]),grain[0][1]+v*(grain[2][1]-grain[0][1])
    uv = stencil(m,name,color,large=True)
    u0,v1 = uv[0]
    u1,v0 = uv[2]
    count = 43 if long else 21
    for s in BOTH:
        # The graphic follows the corrugations across all four bends per pitch.
        for i in range(count):
            pitch = 2*e/count
            bends=[(i+f,x) for f,x in ((0,1.193),(.426,1.193),(.542,1.144),(.88,1.144),(1,1.193))]
            for (a,x),(b,X) in zip(bends,bends[1:]):
                za,zb = z+s*(e-pitch*a),z+s*(e-pitch*b)
                def uvx(t):
                    return u0+(u1-u0)*max(0,min(1,(t/count-.162)/.676))
                for lo,hi in ((y0+.069,2.403),(2.403,3.109),(3.109,y1-.072)):
                    tex = [(uvx(a),v1),(uvx(a),v0),(uvx(b),v0),(uvx(b),v1)] if lo==2.403 else [
                        grain_uv(a,hi),grain_uv(a,lo),grain_uv(b,lo),grain_uv(b,hi)]
                    m.face([(s*x,hi,za),(s*x,lo,za),(s*X,lo,zb),(s*X,hi,zb)],color,uv=tex)
        m.box(s*1.109,y0,z-h,s*1.211,y0+.079,z+h,trim)
        m.box(s*1.109,y1-.079,z-h,s*1.211,y1,z+h,trim)
        m.box(-1.147,y0+.008,z+s*e,1.147,y1-.006,z+s*(h-.075),color)
        for k in BOTH:
            zz=z+k*(h-.058)
            m.box(s*1.106,y0+.012,zz-.06,s*1.213,y1-.009,zz+.06,trim)
            for y in (y0,y1-.093):
                m.box(s*1.093,y-.002,zz-.065,s*1.218,y+.095,zz+.065,STEEL)
                cargo_fit.corner(m,s,k,zz,y)
                m.box(s*1.21,y+.015,zz-k*.169,s*1.216,y+.064,zz-k*.076,YELLOW)
        mark(m,s,1.198,3.455,z-s*(e-.59),.912,.129,number,color)
        mark(m,s,1.198,3.276,z-s*(e-.36),.39,.099,'42G1' if long else '22G1',color)
        # Corner castings, ISO stacking sockets and tie-down points.
        for d0 in BOTH:
            zz=z+d0*(h-.058)
            m.face([(s*xx,3.778,zz+dz) for xx,dz in
                    ((1.131,-.019),(1.149,-.034),(1.163,-.034),(1.18,-.016),
                     (1.18,.018),(1.166,.034),(1.149,.034),(1.131,.019))],
                   INK,normal=(0,1,0))

        # Door gaskets, recessed panels, hinges, cams and locking bars.
        p=z+d*(h-.066)
        m.box(s*.008,1.359,p-d*.017,s*1.09,3.708,p,INK)
        m.box(s*.035,1.392,p,s*1.059,3.673,p+d*.014,color)
        for y in (1.581,2.128,2.675,3.222):
            m.box(s*.086,y,p+d*.012,s*1.009,y+.207,p+d*.031,trim)
            m.box(s*.975,y,p+d*.011,s*1.173,y+.095,p+d*.059,BRIGHT)
            m.rod((s*1.088,y-.016,p+d*.063),(s*1.088,y+.106,p+d*.063),.019,STEEL,n=5)
            for xx in (1.002,1.142):
                m.disc((s*xx,y+.047,p+d*.06),(0,0,d),.015,IRON,n=6)
        m.box(s*.371,1.552,p+d*.031,s*.723,1.836,p+d*.042,BRIGHT)
        for j in range(5):
            y=1.594+j*.04
            m.box(s*.423,y,p+d*.042,s*.689,y+.012,p+d*.044,IRON)
        for x in (.222*s,.85*s):
            m.rod((x,1.364,p+.054*d),(x,3.7,p+.054*d),.019,SHINE,n=6)
            for y in (1.35,2.406,3.613):
                m.box(x-.04,y,p+d*.012,x+.041,y+.093,p+d*.087,CAST)
                for t in BOTH:
                    m.disc((x+.025*t,y+.046,p+d*.088),(0,0,d),.011,'c4c5be',n=5)
            m.box(x,1.934,p+.057*d,x+.204*s,1.973,p+.088*d,BRIGHT)
            m.box(x+.131*s,1.898,p+.075*d,x+.175*s,2.002,p+.096*d,STEEL)
            if abs(x)<.3:cargo_fit.container_lock(m,x+.151*s,1.862,p+.096*d,d)
            m.rod((x+.151*s,1.894,p+.096*d),(x+.145*s,1.84,p+.096*d),.009,YELLOW,n=5)
    mark(m,d,h-.03+d*z,3.314,.535*d,.515,.13,number,trim,end=True)
    mark(m,d,h-.03+d*z,2.786,-.535*d,.456,.194,'MAX GROSS|30 480 KG',trim,end=True)
    m.box(-1.142,y0,z-h+.01,1.142,y0+.055,z+h-.01,trim)
    m.box(-1.141,y1-.072,z-h+.008,1.141,y1-.009,z+h-.008,color)
    for i in range(count):
        zz=z-e+(i+.5)*2*e/count
        # Shallow die-formed transverse roof rib, including its sloped ends.
        top=[(x,y1+.009,zz+dz) for x,dz in [(-.994,-.047),(-1.025,0),
            (-.994,.047),(.994,.047),(1.025,0),(.994,-.047)]]
        base=[(x*1.028,y1-.009,zz+(u-zz)*1.57) for x,_,u in top]
        m.face(top,coat,normal=(0,1,0))
        for k in range(6):
            m.face([base[k-1],base[k],top[k],top[k-1]],trim,normal=(0,1,0))
    for i in range(-4,5):
        m.box(i*.241-.065,1.422,z-d*(h-.08),i*.241+.065,3.652,z-d*(h-.04),trim)


def flatcar(m,e,key):
    red = key=='x70'
    c, edge = ('a63125','c0482b') if red else (IRON,STEEL)
    if not red:
        m.box(-1.278,1.114,-e,1.278,1.176,e,IRON)
        for i in range(64):
            a=(2*i/64-1)*e
            # Real timber grain runs across the car. Stagger the cutting
            # window and direction so adjacent boards never reuse the same crop.
            b=a+e/32-.008
            m.box(-1.25,1.175,a,1.25,1.246,b,('896f54','9c8460','886b4e','907659','907256')[i%5])
            from finishes import texture
            wood='98744e@wood'
            plank=[(-1.25,1.247,a),(-1.25,1.247,b),(1.25,1.247,b),(1.25,1.247,a)]
            texture(m.atlas,wood,plank)
            corners=m.atlas.tiles[('pbr',wood)]
            def uv(u,v):
                return (corners[0][0]+(corners[2][0]-corners[0][0])*u,
                        corners[0][1]+(corners[2][1]-corners[0][1])*v)
            v=(i*19%73)*.012
            q=i%2
            m.face(plank,None,normal=(0,1,0),uv=[uv(q,v),uv(q,v+.105),uv(1-q,v+.105),uv(1-q,v)])
            if not i%2:
                for d in BOTH:m.disc((d*1.012,1.249,(a+b)/2),(0,1,0),.021,STEEL,n=6)
    for s in BOTH:
        m.box(s*1.239,.907,-e,s*1.339,1.242,e,c)
        for y in (.896,1.211):
            m.box(s*1.208,y,-e,s*1.373,y+.04,e,edge)
        for i in range(-4,5):
            z=i*(e-.496)/4
            if i:
                m.box(s*1.337,.947,z-.079,s*1.413,1.233,z+.079,edge)
                m.box(s*1.351,1.234,z-.05,s*1.392,1.238,z+.05,INK)
                for y in (.982,1.174):
                    m.disc((s*1.413,y,z),(s,0,0),.018,'bead96',n=6)
                m.rod((s*1.359,.967,z-.089),(s*1.359,.862,z-.10),.014,IRON,n=5)
                m.rod((s*1.359,.967,z+.089),(s*1.359,.862,z+.10),.014,IRON,n=5)
                m.rod((s*1.359,.862,z-.10),(s*1.359,.862,z+.10),.014,SHINE,n=5)
            if abs(i)>=2:
                m.box(s*1.339,1.014,z+.193,s*1.346,1.12,z+.474,WHITE)
        for z in (-5.983,-.179,.179,5.983):
            m.box(s*1.03,1.153,z-.119,s*1.275,1.279,z+.119,STEEL)
            m.box(s*1.085,1.276,z-.056,s*1.185,1.346,z+.056,YELLOW)
        if not red:
            m.box(-1.313,1.198,s*(e-.107),1.313,1.67,s*(e-.047),c)
            for i in range(-3,4):
                m.box(.36*i-.037,1.231,s*(e-.051),.36*i+.037,1.672,s*e,edge)
            m.box(-1.316,1.653,s*(e-.122),1.316,1.715,s*e,edge)
        mark(m,s,1.345,1.075,0,2.12,.193,'X70   523 1084' if red else 'NX70   503 1237',c)
        mark(m,s,1.346,1.081,s*(e-.496)*.377,1.093,.126,'载重 70t',c)
    if red:
        container(m,0,1,True,'184c86','1e62a0','中欧班列   CHINA RAILWAY Express','TBJU 682971 0')
    elif key=='nx70':
        container(m,3.06,1,False,'ac3526','c34833','中铁集装箱','TBJU 056174 5')
        container(m,-3.06,-1,False,'227163','308578','CHINA RAILWAY','TBJU 067921 4')


def tanker(m,e):
    silver, stripe = 'd1d6d3','c92b21'
    # The barrel is wider in the middle and tapers down towards dished heads.
    def point(z,r,a):
        return (r*math.cos(a),2.536+r*math.sin(a),z)
    for s in BOTH:
        m.box(-.921,1.039,4.023*s,.921,1.539,4.493*s,IRON)
        # Uniformly sampled cylindrical jacket with shallow ellipsoid heads.
        # Keep seam widths in metres and map a *continuous* brushed metal UV
        # across every band; mirroring each tile avoids texture discontinuities.
        from finishes import texture
        shell=silver+'@metal'
        texture(m.atlas,shell,((0,0,0),(1,1,0)))
        uv=m.atlas.tiles[('pbr',shell)]
        def point_uv(z,a):
            def wave(t): return abs((t+1)%2-1)
            return (uv[0][0]+wave(2*z/5.544)*(uv[2][0]-uv[0][0]),
                    uv[0][1]+wave(4*a/math.tau)*(uv[2][1]-uv[0][1]))
        def radius(z):
            return 1.322-max(0,abs(z)-1.5)*.034/3.474
        rings=[(z,radius(z)) for z in (0,1.5,2.772,3.336,4.974)]
        for j in range(1,21):
            t=math.pi*j/40
            rings.append((4.974+.57*math.sin(t),1.288*math.cos(t)))
        # Center the red belt on the horizontal great circle.
        for j in range(80):
            a,b=(j-1)*math.pi/40,j*math.pi/40
            col = stripe if j%40 in (0,1) else silver
            for (z,r),(zz,R) in zip(rings,rings[1:]):
                pts=[point(z*s,r,a),point(z*s,r,b),point(zz*s,R,b),point(zz*s,R,a)]
                if z>=4.974:tex=cargo_fit.dome(m,s,pts)
                elif col==stripe:tex=None
                else:tex=[point_uv(z,a),point_uv(z,b),point_uv(zz,b),point_uv(zz,a)]
                m.face(pts,col,normal=(math.cos(a),math.sin(a),s),uv=tex)
            # Raised weld collars follow the same taper and the red belt.
            for z in (1.49,3.335,4.924):
                r=radius(z)
                for offset,tone in [(-.017,'96a4a6'),(0,'e1e6e3')]:
                    h0,h1=(.004,.012) if offset else (.012,.004)
                    l=(z+offset)*s
                    u=(z+offset+.017)*s
                    m.face([point(l,r+h0,a),point(l,r+h0,b),point(u,r+h1,b),point(u,r+h1,a)],
                           tone if col==silver else 'a4221c',normal=(math.cos(a),math.sin(a),0))
        # Each inscription is wrapped over multiple tangent strips.
        for z,w,t,fg in ((2.391,1.527,'GQ70   661 3278',INK),(-2.27,1.26,'严禁烟火',stripe),(-4.076,1.035,'载重 70t',INK)):
            a,b=z+w/2,z-w/2
            tile=stencil(m,t,silver,fg)
            def side(u,j):
                r=radius(u)+.003
                return (s*r*math.cos(j),2.536+r*math.sin(j),u*s)
            def vt(side,j):
                return (tile[side][0],tile[0][1]+j*(tile[2][1]-tile[0][1])/4)
            for j in range(4):
                top,bottom=.244-j*.04,.204-j*.04
                m.face([side(a,top),side(a,bottom),side(b,bottom),side(b,top)],None,
                       uv=[vt(0,j),vt(0,j+1),vt(2,j+1),vt(2,j)])
        # Stepped saddle pads, lateral webs and exposed fasteners.
        for d in BOTH:
            m.box(d*.84,1.128,s*4.012,d*.955,1.681,s*4.504,FRAME)
            for z in (4.046,4.464):
                m.face([(d*.946,1.135,s*z),(d*.946,1.672,s*z),(d*1.167,1.128,s*z)],
                       CAST,normal=(0,0,s))
                m.disc((d*.958,1.418,s*z),(d,0,0),.032,SHINE,n=6)
        # Ladder follows the shoulder up to the service platform.
        def ladder(y):
            return s*min(1.396,1.396-1.12*max(0,y-3.247)**1.8)
        for d in BOTH:
            for i in range(13):
                y=.728+.251*i
                m.rod((ladder(y),y,.277*d),(ladder(y+.251),y+.251,.277*d),.023,STEEL,n=5)
                if d>0:
                    m.rod((ladder(y),y,-.277),(ladder(y),y,.277),.019,STEEL,n=5)
            for y in (1.749,2.981):
                m.box(s*.932,y,.277*d-.021,s*1.418,y+.049,.277*d+.021,STEEL)
            m.rod((s*.836,3.866,d*.319),(s*.836,4.352,d*.319),.026,STEEL)
            m.rod((s*.836,4.352,d*.319),(s*.836,4.352,d*1.248),.026,STEEL)
            m.rod((s*.836,3.866,d*1.248),(s*.836,4.352,d*1.248),.026,STEEL)
        m.rod((-.836,4.352,s*1.248),(.836,4.352,s*1.248),.026,STEEL)
        m.rod((0,3.865,.798*s),(0,4.114,.798*s),.103,STEEL)
        m.rod((0,4.112,.798*s),(0,4.18,.798*s),.147,SHINE)
        m.box(s*.28,3.707,-1.18,s*.366,3.869,1.18,CAST)
    m.box(-.884,3.839,-1.275,.884,3.892,1.275,CAST)
    for k in range(-6,7):
        m.box(-.832,3.889,k*.194-.048,.832,3.903,k*.194+.048,SHINE)
    m.rod((0,3.89,0),(0,4.152,0),.342,silver,n=28)
    m.rod((0,4.152,0),(0,4.208,0),.391,CAST,n=30)
    m.rod((0,4.208,0),(0,4.242,0),.309,BRIGHT,n=30)
    m.rod((0,4.242,0),(0,4.262,0),.256,CAST,n=24)
    for s in BOTH:
        m.rod((s*.136,4.24,0),(s*.136,4.314,0),.018,STEEL,n=7)
        m.rod((s*.118,4.237,.328),(s*.118,4.169,.422),.028,IRON,n=8)
        m.box(s*.301,3.897,-1.201,s*.354,3.935,1.197,STEEL)
        m.box(s*.735,3.891,-1.231,s*.792,3.929,1.228,YELLOW)
    cargo_fit.manhole(m)
    m.rod((-.14,4.311,0),(.14,4.311,0),.018,SHINE,n=7)
    m.rod((-.189,4.236,.328),(.189,4.236,.328),.037,STEEL,n=9)
    for i in range(8):
        x,z=.349*math.cos(i*math.pi/4),.349*math.sin(i*math.pi/4)
        m.rod((x,4.206,z),(x,4.249,z),.029,IRON,n=6)


def build(m,key):
    e=chassis(m,key)
    if key.startswith('c70'):
        open_wagon(m,e,key.endswith('_empty'))
    elif key=='p70':
        covered_wagon(m,e)
    elif key=='gq70':
        tanker(m,e)
    else:
        flatcar(m,e,key)
