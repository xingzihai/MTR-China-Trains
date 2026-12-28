"""HXD3D 0189 • double-ended passenger locomotive, in MTR track coordinates."""

RED = 'ce232e'
CHERRY = 'a41825'
DARK_RED = '6e1923'
GREY = '505157'
LIGHT = 'e3e5df'
RUBBER = '151922'
GLASS = '22364a'
STEEL = '747d85'
MACH = '31373e'
TRIM = 'b9c1c6'


def clipped(x0, y0, x1, y1, c):
    """Eight corners on a rectangular panel with small chamfers."""
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c),
            (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def wall_label(m, side, z, y, width, height, text, fg, bg, font='bold', x=1.4215):
    a, b = z + side * width/2, z - side * width/2
    x *= side
    m.label([(x, y + height, a), (x, y, a), (x, y, b), (x, y + height, b)],
            text, fg, bg, font=font)


def side_plate(m, side, x, points, color):
    m.face([(side*x, y, z) for z, y in points], color, normal=(side, 0, 0))


def equipment(m):
    # Suspension-mounted transformer, oil radiators and external cases.
    m.box(-1.13, .43, -2.7, 1.13, 1.38, 2.7, MACH)
    m.box(-1.02, .36, -1.94, 1.02, .46, 1.94, RUBBER)
    for s in (-1, 1):
        for z in (-2.56, -1.83, 0, 1.83, 2.56):
            m.box(s*1.13, .45, z-.054, s*1.225, 1.29, z+.054, STEEL)
        for z in (-.914, .914):
            m.box(s*1.13, .55, z-.79, s*1.16, 1.19, z+.79, '20252c@rubber')
            for i in range(17):
                a = z-.734 + i*.091
                side_plate(m, s, 1.18, [(a,.57), (a+.05,.57), (a+.05,1.17), (a,1.17)], STEEL)
        for d in (-1, 1):
            m.box(s*1.13, .6, d*1.93, s*1.19, 1.17, d*2.46, '474e55')
            m.box(s*1.19, .99, d*2.08, s*1.21, 1.02, d*2.31, TRIM)
            m.rod((s*.84,.84,d*2.6), (s*.84,.84,d*3.47), .247, '30343b', n=12)
            for z in (2.81, 3.26):
                m.rod((s*.84,.84,d*z), (s*.84,.84,d*(z+.055)), .26, '565b64')
        m.rod((s*1.21, .485, -2.53), (s*1.21, .485, 2.53), .042, GREY)


def insulator(m, x, z, n):
    h = 4.12 + n*.071
    m.box(x-.125, 4.04, z-.13, x+.125, 4.12, z+.13, STEEL)
    m.rod((x,4.12,z), (x,h+.034,z), .067, '55332d', n=6)
    for i in range(n):
        a = 4.135 + i*.071
        m.rod((x,a,z), (x,a+.028,z), .118, '9a5546', n=8)
    m.rod((x,h,z), (x,h+.065,z), .079, TRIM)
    return (x,h+.052,z)


def roof(m):
    # Split roof hatches, high-voltage bus, insulated disconnect and cable ends.
    for z in (-7.9, -4.95, -1.7, 1.7, 4.95, 7.9):
        m.box(-1.04, 4.04, z-.032, 1.04, 4.075, z+.032, '6f7378')
    for side in (-1, 1):
        m.box(.95*side, 4.04, -8.23, 1.03*side, 4.089, 8.23, TRIM)
        for d in (-1, 1):
            # low-profile cooling grille beside pantograph
            m.box(.745*side, 4.04, 5.2*d, .92*side, 4.055, 7.7*d, MACH)
            for i in range(16):
                z = d*(5.23+i*.155)
                m.box(.745*side,4.055,z,.92*side,4.067,z+d*.06,STEEL)
    for d in (-1, 1):
        # Air conditioning enclosure and roof antenna over the cab.
        m.box(-.73,4.04,d*8.12,.73,4.19,d*9.33,'777d82')
        m.box(-.66,4.19,d*8.17,.66,4.224,d*9.26,'979ea4')
        for x in (-.34, .34):
            m.disc((x,4.231,d*8.68), (0,1,0), .279, MACH, n=16)
            for i in range(-3,4):
                l = (.264**2-(i*.07)**2)**.5
                m.face([(x+a,4.236,d*8.68+i*.07+b) for a,b in
                        [(-l,-.014), (-l,.014), (l,.014), (l,-.014)]], STEEL, normal=(0,1,0))
        m.box(-.19,4.04,d*9.39,.19,4.12,d*9.59,STEEL)
        m.rod((0,4.115,d*9.5),(0,4.31,d*9.5),.039,RUBBER)
        m.box(-.67,4.04,d*2.27,.21,4.18,d*3.85,'787d83')
        for i in range(9):
            z = d*(2.42+i*.15)
            m.box(-.55,4.18,z,.10,4.205,z+.082*d,GREY)
    cable = [insulator(m, .42, z, 5) for z in (-4.69, -2.45, -.88, .88, 2.45, 4.69)]
    cable = [(0,4.28,-5.89)] + cable + [(0,4.28,5.89)]
    for a,b in zip(cable,cable[1:]):
        m.rod(a,b,.032, 'ad784e', n=6)
    for d in (-1, 1):
        p = insulator(m,-.52,.82*d,6)
        m.rod(p,(.42,4.53,.88*d),.044,STEEL,n=6)
        m.rod(p,(-.52,4.70,.32*d),.047,TRIM,n=6)
    m.box(-.74,4.04,-.38,-.24,4.27,.38,'9d9e9c')


def desk(key):
    """Centre of the left-hand control desk, driver's side, crew access and paint."""
    return 9.84, .475, 7.82, RED


# The front plane rotates about its foot at the handrail. Both the front
# lights and the trapezoidal quarter lights terminate on these exact sections.
FOOT, BROW = 2.330, 3.640
POST = 8.365
METAL = 'a7acb0@metal'
PAD = '282828@leather'
PROFILE = [
    (1.195, 1.355, 10.855, 1.08, .36, '36383e'),
    (1.264, 1.406, 10.897, 1.08, .37, '48494e'),
    (1.31,  1.416, 10.91,  1.08, .37, GREY),
    (1.53,  1.416, 10.91,  1.08, .37, '292d33'),
    (1.56,  1.42,  10.95,  1.09, .39, CHERRY),
    (1.63,  1.42,  10.95,  1.09, .39, RED),
    (FOOT,  1.42,  10.95,  1.09, .39, DARK_RED),
    (BROW,  1.42,  10.39,  1.02, .39, 'b9202a'),
    (3.667, 1.414, 10.38,  1.02, .39, CHERRY),
    (3.695, 1.395, 10.37,  1.02, .39, CHERRY),
    (3.96,  1.145, 10.235, .925, .36, 'b52832'),
    (3.990, 1.111, 10.21,  .898, .36, 'b42b34'),
    (4.016, 1.084, 10.180, .876, .357,'b12b33'),
    (4.033, 1.064, 10.149, .858, .354,'ad2932'),
    (4.04,  1.046, 10.12,  .845, .35, 'a6262f')]


def shell(m):
    from math import cos,sin,pi
    # Tangent arc from the flat frontal stamping to the vertical sides.
    curve=[(sin(pi*i/16),1-cos(pi*i/16)) for i in range(9)]
    def row(p,s,d):
        y,w,z,nose,corner,_=p
        pts=[(s*(nose+u*(w-nose)),y,d*(z-corner*v)) for u,v in curve]
        return [(0,y,d*z)]+pts+[(s*w,y,d*POST),(s*w,y,0)]
    for d in (-1,1):
        for s in (-1,1):
            for p,q in zip(PROFILE,PROFILE[1:]):
                a,b=row(p,s,d),row(q,s,d)
                for j in range(len(a)-1):
                    if p[0]==FOOT and j in (0,9):continue
                    exterior=[a[j],a[j+1],b[j+1],b[j]]
                    color=p[-1]
                    if FOOT<=p[0]<3.695:color=DARK_RED if j<10 else RED
                    if p[0]>=3.695 and j==10:color='8c2028'
                    m.face(exterior,color,normal=(s,0,d))
                    if p[0]==FOOT and 1<=j<=8:
                        # Insulated A-pillar back, following the same radius.
                        def reveal(xyz,i):
                            x,y,z=xyz
                            u,v=curve[i]
                            return (x-.12*s*u,y,z-.12*d*(1-v))
                        low,high=reveal(a[j],j-1),reveal(a[j+1],j)
                        m.face([low,high,reveal(b[j+1],j),reveal(b[j],j-1)],
                               '39444e','interior',(-s,0,-d))
                        m.face([(s*1.088,FOOT,d*10.393),low,high],
                               '36434d','interior',(0,1,0))
            p=PROFILE[-1]
            m.face(row(p,s,d)+[(0,p[0],0)],p[-1],normal=(0,1,0))
            # Keep the underside below the MTR cab floor. The old 1.195 m pan
            # cut straight across the driver's legs and across both doorways.
            m.face([(0,1.195,0),(s*1.355,1.195,0),
                    (s*1.355,1.195,d*7.12),(0,1.195,d*7.12)],MACH,normal=(0,-1,0))
            m.face([(s*1.355,1.195,d*7.12),(s*1.355,1.195,d*10.419),
                    (s*1.315,.926,d*10.419),(s*1.315,.926,d*7.12)],MACH,normal=(s,0,0))
        m.box(-1.315,.904,d*7.12,1.315,.929,d*10.465,MACH)
        m.box(-1.27,.932,d*10.418,1.27,1.196,d*10.644,MACH)


def _round(x,y,X,Y,r,n=4):
    from math import sin,cos,pi
    for i,(a,b) in enumerate(((X-r,y+r),(X-r,Y-r),(x+r,Y-r),(x+r,y+r))):
        for j in range(n+1):
            t=(i-1+j/n)*pi/2
            yield a+r*cos(t),b+r*sin(t)


def _strip(m,a,b,c,n,g='body'):
    for i in range(len(a)):
        m.face((a[i-1],a[i],b[i],b[i-1]),c,g,n)


def _window(m,point,width,normal,side=False):
    """Seal, stainless retaining ring, sloping reveal and two glass surfaces.
    The surrounding panels terminate at the opening, with no body behind."""
    reverse=tuple(-v for v in normal)
    def ring(t,offset,r):
        return [point(x,y,offset) for x,y in _round(t,FOOT+t,width-t,BROW-t,r)]
    far=ring(0,0,0)
    lip=ring(.031,0,.093)
    _strip(m,far,lip,DARK_RED,normal)
    for t,depth,r,col in ((.040,.012,.084,'47101b'),(.052,.021,.072,'1b2228'),
                          (.061,.024,.066,'83909b'),(.074,.025,.057,RUBBER),
                          (.091,.017,.041,'111b23')):
        inner=ring(t,depth,r)
        _strip(m,lip,inner,col,normal)
        lip=inner
    m.face(lip,'1c384a68' if side else '19344767','glass',normal)
    clear=ring(.091,.010,.041)
    m.face(clear,'6e96af29','glass',reverse)
    _strip(m,lip,clear,'23303a',reverse,'interior')
    for t,depth,r,col in ((.079,-.031,.048,'171f26'),(.063,-.087,.058,'313b46'),
                          (.054,-.105,.071,'58646e'),(.035,-.120,.089,'364047'),
                          (.0,-.120,.0,'414d56')):
        inner=ring(t,depth,r)
        _strip(m,clear,inner,col,reverse,'interior')
        clear=inner
    # Frit and upper tinted gradient are translucent, including from the cab.
    for a,b,tint in [(3.367,3.465,'27354330'),(3.465,3.504,'0d22336a')]:
        pts=[point(x,y,.021) for x,y in ((.093,a),(width-.093,a),(width-.093,b),(.093,b))]
        m.face(pts,tint,'glass',normal)


def walls(m):
    for s in (-1, 1):
        # The high-mounted intake louvres follow the inclined shoulder.
        def slat(z, Z, y, Y, color, offset):
            def v(a,b):
                return (s*(1.395-(b-3.695)*.25/.265+offset),b,a)
            m.face([v(z,y),v(z,Y),v(Z,Y),v(Z,y)], color, normal=(s,1,0))
        for i in range(12):
            z = (i-6)*1.34
            slat(z+.026,z+1.314,3.705,3.951,MACH,.006)
            for j in range(4):
                y = 3.717+.061*j
                slat(z+.037,z+1.303,y,y+.019,'7a7373',.012)
            slat(z+.642,z+.681,3.711,3.947,'535157',.017)
        # Side welds, recessed jack pockets and chassis marker plates.
        m.box(s*1.42,3.60,-8.24,s*1.436,3.645,8.24,'ab1722')
        for i in (-7.14, -3.17, 3.17, 7.14):
            m.box(s*1.416,1.215,i-.19,s*1.448,1.36,i+.19,'60656c')
            m.box(s*1.448,1.241,i-.15,s*1.454,1.316,i+.15,'222933')
        for d in (-1,1):
            for z in (7.19,7.26,3.67):
                side_plate(m,s,1.423,[(z*d,1.64),((z+.018)*d,1.64),
                                       ((z+.018)*d,3.6),(z*d,3.6)],'ba1b23')
            for j in range(2):
                z=d*(5.72+j*.66)
                side_plate(m,s,1.425,[(z,2.97),(z+.61*d,2.97),
                                      (z+.61*d,3.48),(z,3.48)],'6d1d27')
                for k in range(8):
                    y=3.002+.059*k
                    side_plate(m,s,1.430,[(z+.02*d,y),(z+.59*d,y),
                                          (z+.59*d,y+.033),(z+.02*d,y+.033)],'b82933')
            wall_label(m,s,d*6.31,1.374,1.44,.099,'最高速度 160 km/h',LIGHT,GREY)
            wall_label(m,s,d*4.88,1.374,1.10,.099,'功率 7200 kW',LIGHT,GREY)
        wall_label(m,s,1.72*s,2.04,2.68,.96,'和谐','fff4e3',RED,'serif')
        wall_label(m,s,-1.72*s,2.212,3.54,.511,'HXD3D 0189','fff4e3',RED,'din')
        wall_label(m,s,0,1.348,1.14,.154,'京局京段',LIGHT,GREY,'serif')


def _rise(y):
    return (y-FOOT)/(BROW-FOOT)


def cab_side(m,d,s):
    # The centre divider is vertical. Only the forward quarter window tapers.
    for left,right in ((POST,9.079),(9.079,10.56)):
        width=right-left
        def point(x,y,depth):
            rake=.56*_rise(y) if right>10 else 0
            return s*(1.42+depth),y,d*(left+x*(width-rake)/width)
        _window(m,point,width,(s,0,0),True)
    m.box(s*1.43,2.38,d*9.052,s*1.447,3.588,d*9.106,'11171e')
    m.box(s*1.433,3.598,d*8.34,s*1.469,3.641,d*9.954,CHERRY)
    wall_label(m,s,d*9.29,1.968,1.37,.225,'HXD3D 0189',LIGHT,RED,'din')
    wall_label(m,s,d*9.29,1.737,.635,.166,'京局京段',LIGHT,RED,'serif')
    wall_label(m,s,d*10.217,1.725,.129,.24,'Ⅰ' if d>0 else 'Ⅱ',LIGHT,RED)
    # Tapered mirror pod with a satin frame, deep recess and silver glass.
    m.rod((s*1.43,3.362,d*9.824),(s*1.499,3.366,d*10.018),.024,MACH,n=6)
    def case(w,h,r,z):
        return [(s*(1.479+x),y+3.176,d*z) for x,y in _round(-w,-h,w,h,r,2)]
    a=case(.060,.173,.021,10.049)
    b=case(.069,.180,.026,10.028)
    c=case(.067,.176,.021,9.994)
    m.face(a,MACH,normal=(0,0,d))
    _strip(m,a,b,'343c40',(0,0,d))
    for j in range(len(c)):
        X,Y,Z=c[j-1]
        m.face([b[j-1],b[j],c[j],c[j-1]],MACH,normal=(X-1.479*s,Y-3.176,0))
    f=case(.057,.163,.016,9.986)
    _strip(m,c,f,RUBBER,(0,0,-d))
    m.face(f,METAL,normal=(0,0,-d))
    # Insulated lining, sill, recessed latch, and cable chase.
    m.box(s*1.294,1.008,d*8.345,s*1.352,2.328,d*10.373,'b8c3c6','interior')
    m.box(s*1.231,2.273,d*8.351,s*1.334,2.328,d*10.411,'404c58','interior')
    m.box(s*1.277,2.326,d*9.044,s*1.31,3.57,d*9.107,'27303a','interior')
    m.box(s*1.258,2.481,d*9.046,s*1.284,2.632,d*9.099,METAL,'interior')
    m.box(s*1.262,1.049,d*8.359,s*1.30,1.19,d*10.319,'465461','interior')
    m.box(s*1.283,1.655,d*8.543,s*1.296,1.893,d*9.089,'47535f','interior')
    for j in range(5):
        m.box(s*1.276,1.683+j*.038,d*8.595,s*1.284,1.695+j*.038,d*9.037,'222c36','interior')


def lining(m,d):
    # The ceiling is kept high above the aisle so the player can enter upright.
    m.box(-1.304,3.576,d*7.162,1.304,3.618,d*10.198,'bec7ca','interior')
    for s in (-1,1):
        m.box(s*.62,3.504,d*7.61,s*.878,3.576,d*9.695,'49525b','interior')
        m.box(s*.643,3.499,d*7.663,s*.855,3.511,d*9.642,'ffefd3','light')
        m.rod((s*.076,3.556,d*10.273),(s*.979,3.556,d*10.273),.041,
              '242e38','interior',n=8)
        for x in (.10,.953):
            m.box(s*(x-.02),3.508,d*10.215,s*(x+.02),3.604,d*10.298,'27333e','interior')
    m.box(-1.171,1.02,d*10.276,1.171,2.215,d*10.607,'56626d','interior')
    m.box(-1.245,2.201,d*10.235,1.245,2.307,d*10.67,PAD,'interior')
    m.box(-1.097,2.306,d*10.617,1.097,2.331,d*10.833,'293542','interior')
    # Recessed demister outlets, bay number and engine ID in the dash rail.
    m.box(-1.166,1.986,10.217*d,1.166,2.19,10.282*d,'35424c','interior')
    m.box(-1.163,2.169,10.211*d,1.163,2.176,10.217*d,METAL,'interior')
    for x,w,t,face in ((.475,.181,'HXD3D 0189','din'),(.174,.064,'Ⅰ端' if d>0 else 'Ⅱ端','bold')):
        m.label([(d*(x+dx),y,10.211*d) for dx,y in ((w,2.141),(w,2.067),(-w,2.067),(-w,2.141))],
                t,'aebec6','1b2731','interior',face)
    for x in (-.921,-.589,-.258,.902):
        m.box(d*(x-.134),2.036,10.209*d,d*(x+.134),2.147,10.217*d,'18232d','interior')
        for j in range(4):
            y=2.050+.025*j
            m.box(d*(x-.126),y,d*10.2,d*(x+.126),y+.007,d*10.21,'61707c','interior')
    # Stowed co-driver writing leaf and inset finger recess.
    m.box(-1.098*d,1.105,10.25*d,-.064*d,1.894,10.276*d,'3c4650','interior')
    m.box(-1.075*d,1.128,10.233*d,-.087*d,1.879,10.251*d,'737e88','interior')
    m.box(-.736*d,1.74,10.224*d,-.426*d,1.816,10.233*d,'303c47','interior')
    m.box(-.726*d,1.791,10.204*d,-.436*d,1.812,10.224*d,METAL,'interior')
    for s in (-1,1):
        m.face([(s*1.088,FOOT,d*10.393),(s*1.30,FOOT,d*10.393),
                (s*1.30,FOOT,d*10.56)],
               '36434d','interior',(0,1,0))
        # Demister slots below the screen and lower side returns.
        m.box(s*.18,2.307,d*10.502,s*.947,2.312,d*10.569,'111a23','interior')
        for j in range(2):
            m.box(s*.197,2.312,d*(10.52+.025*j),s*.93,2.316,d*(10.529+.025*j),'5b6671','interior')
        m.face([(s*1.267,1.04,d*10.327),(s*1.109,1.04,d*10.575),
                (s*1.109,2.307,d*10.575),(s*1.267,2.307,d*10.327)],
               '69757c','interior',(-s,0,-d))


def windshield(m,d,s):
    def win(x,y,r=0):
        rise=_rise(y)
        return s*x*(1.09-.07*rise),y,d*(10.95-.56*rise+r)
    _window(m,win,1,(0,.427,d))
    # Twin-arm pantograph wiper at rest, to the inside of the driver's sightline.
    n=(0,.427,d)
    for x,X,h,r in [(.878,.286,3.12,.014),(.809,.247,3.102,.011)]:
        m.rod(win(x,2.373,.01),win(x,2.373,.074),.032,RUBBER,n=7)
        m.disc(win(x,2.373,.078),n,.023,METAL,n=7)
        m.rod(win(x,2.373,.061),win(X,h,.071),r,'101a21',n=6)
        m.rod(win(x,2.373,.061),win(x+(X-x)*.21,2.373+(h-2.373)*.21,.062),
              r*1.55,'303943',n=6)
    m.rod(win(.235,3.082,.071),win(.293,3.117,.071),.018,'24313d',n=6)
    m.rod(win(.319,2.633,.048),win(.232,3.43,.048),.014,RUBBER,n=6)
    m.rod(win(.294,2.874,.058),win(.25,3.283,.058),.012,'3c4852',n=5)
    m.disc(win(.272,3.103,.091),n,.014,METAL,n=6)
    m.rod((s*.219,2.277,d*11.004),(s*.975,2.277,d*11.004),.015,METAL,n=6)
    for x in (.226,.969):
        m.box(s*x,2.263,d*10.947,s*(x+.02),2.289,d*11.012,STEEL)


def headlights(m,d):
    # The running and tail signals retain their MTR direction conditions.
    from math import sin,cos,tau
    normal=(0,0,d)
    forward,back=('headlight','taillight') if d==1 else ('taillight','headlight')
    circle=[(cos(tau*i/16),sin(tau*i/16)) for i in range(16)]
    def lamp(x,y,z,r,g,red):
        # Lathed trim, gasketing, recessed reflector and optical centre.
        def loop(radius,off):
            return [(x+r*radius*u,y+r*radius*v,d*(z+off)) for u,v in circle]
        a=loop(1,-.030)
        for width,off,color in [(1,-.002,'434b54'),(.93,.005,METAL),
                (.79,.006,'151d26'),(.686,-.002,'782330' if red else 'b4c4cc')]:
            b=loop(width,off)
            for j,(u,v) in enumerate(circle):
                m.face([a[j-1],a[j],b[j],b[j-1]],color,normal=(u,v,d))
            a=b
        m.face(a,'521c26' if red else '566372',normal=normal)
        m.disc((x,y,d*(z+.001)),normal,r*.692,'ff1726' if red else 'fff3bc',g,n=11)
        m.disc((x,y,d*(z+.003)),normal,r*.459,'ff725e' if red else 'ffffff',g,n=9)
        # Off-state lenses have a muted sky reflection.
        m.disc((x,y,d*(z+.007)),normal,r*.747,'f1959315' if red else 'b5d5e721','glass',n=11)
    def panel(pts,z,c):
        m.face([(x,y,d*z) for x,y in pts],c,normal=normal)
    # Two projectors above the central pillar and two clusters at waist level.
    m.box(-.307,3.642,d*10.205,.307,3.923,d*10.401,'42131c')
    panel(_round(-.326,3.637,.326,3.93,.069),10.414,'64141e')
    panel(_round(-.311,3.649,.311,3.916,.064),10.418,RUBBER)
    for s in (-1,1):
        lamp(s*.141,3.781,10.445,.116,forward,False)
        panel([(s*x,y) for x,y in _round(.619,1.666,1.082,1.959,.077)],10.961,'741d24')
        panel([(s*x,y) for x,y in _round(.636,1.682,1.073,1.945,.062)],10.965,'22212b')
        lamp(s*.769,1.815,10.990,.111,forward,False)
        lamp(s*.971,1.815,10.990,.079,back,True)
        for x,y in [(.673,1.913),(.673,1.716),(1.029,1.913),(1.029,1.716)]:
            m.disc((s*x,y,d*10.968),normal,.008,TRIM,n=6)
    for y,Y,w,t,f in [(1.975,2.243,.396,'和谐','serif'),(1.703,1.91,.597,'HXD3D 0189','din')]:
        z=d*10.9515
        m.label([(-w*d,Y,z),(-w*d,y,z),(w*d,y,z),(w*d,Y,z)],t,'fff4e3',RED,font=f)


def pilot(m,d):
    # Pilot with a central cutout for drawgear and high-visibility warning bars.
    m.box(-1.22,.883,d*9.53,1.22,.921,d*10.823,MACH)
    m.box(-1.302,1.037,d*10.526,1.302,1.307,d*10.88,'42464c')
    m.box(-1.32,1.211,d*10.768,1.32,1.285,d*10.92,'676a6d')
    for s in (-1,1):
        m.box(s*.315,.297,d*10.52,s*1.182,1.087,d*10.896,GREY)
        m.box(s*.34,.294,d*10.898,s*1.20,.351,d*10.936,MACH)
        m.box(s*.31,.466,d*10.896,s*1.192,.727,d*10.917,RUBBER)
        for i in range(4):
            x=.316+.214*i
            m.face([(s*a,y,d*10.923) for a,y in [(x,.466),(x+.101,.466),(x+.211,.727),(x+.11,.727)]],
                   'f8bd39',normal=(0,0,d))
        m.box(s*.58,.86,d*10.896,s*.999,1.159,d*10.914,'353944')
        for i in range(3):
            m.box(s*.642,.893+i*.085,d*10.914,s*.951,.94+i*.085,d*10.931,RUBBER)
        for x in (.38,1.121):
            m.rod((s*x,1.087,d*10.874),(s*x,1.087,d*10.983),.096,MACH,n=10)
            m.disc((s*x,1.087,d*10.987),(0,0,d),.069,CHERRY if x<1 else STEEL,n=8)
        m.rod((s*1.12,1.087,d*10.982),(s*.987,.788,d*11.039),.038,RUBBER,n=6)
        m.rod((s*.987,.788,d*11.039),(s*.91,.448,d*11.039),.038,RUBBER,n=6)
        m.rod((s*.91,.448,d*11.039),(s*.777,.41,d*10.974),.039,RUBBER,n=6)
        m.box(s*.731,.422,d*10.936,s*.806,.507,d*10.99,STEEL)
        m.box(s*.217,1.374,d*10.91,s*.988,1.403,d*10.977,'a8b1b7')
        m.box(s*.975,1.265,d*10.922,s*1.013,1.403,d*10.974,STEEL)
        m.box(s*1.198,.529,d*10.51,s*1.322,1.055,d*10.728,'45474d')


def build(m):
    shell(m)
    walls(m)
    equipment(m)
    roof(m)
    for d in (-1,1):
        headlights(m,d)
        pilot(m,d)
        lining(m,d)
        for s in (-1,1):
            windshield(m,d,s)
            cab_side(m,d,s)
