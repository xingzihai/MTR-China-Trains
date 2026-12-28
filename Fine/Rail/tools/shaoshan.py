"""SS8 and late-series SS9 with cab fairings. Distances refer to the coupler plane."""
from math import cos, sin, pi
from running import panto, coupler

MODELS = {'ss8': (17.516, 4.5), 'ss9g': (22.216, 5.785)}
ICE, BLUE, CREAM = '83c6ec', '1e4181', 'fcf4df'
RED, WINE, WHITE = 'dc303c', '8e1e31', 'eeeee7'
BLACK, IRON, METAL, SILVER = '161c27', '303743', '697481', 'c6ced1'
PANE, SKY = '263443', '43596b'

# Height, longitudinal section at the front, half-width, paint up to next row.
SS8 = [(1.05,8.10,1.34,BLUE), (1.26,8.15,1.42,BLUE),
       (1.615,8.15,1.42,ICE), (1.88,8.15,1.42,BLUE),
       (2.016,8.15,1.42,ICE), (2.17,8.15,1.42,CREAM),
       (2.31,8.15,1.42,CREAM), (2.64,8.016,1.42,ICE),
       (3.705,7.584,1.42,ICE), (4.02,7.45,1.13,METAL)]
SS9 = [(1.195,10.44,1.35,WINE), (1.3,10.5,1.42,RED),
       (1.825,10.5,1.42,WHITE), (2.26,10.463,1.42,WHITE),
       (2.354,10.436,1.42,WHITE), (3.566,10.032,1.42,RED),
       (3.73,9.973,1.408,RED), (3.92,9.85,1.32,RED),
       (4.07,9.667,1.147,METAL)]


def rect(a,b,c,d,k=0):
    if not k:
        return [(a,b),(c,b),(c,d),(a,d)]
    return [(a+k,b),(c-k,b),(c,b+k),(c,d-k),(c-k,d),(a+k,d),(a,d-k),(a,b+k)]


# The 4G uses a straight bonnet with a shallow, raked upper shell.
MILK4, BLUE4 = 'f8efcf','2667a9'
SS4 = [(1.07,7.60,1.365,'163e75'),(1.315,7.60,1.42,BLUE4),
       (1.722,7.60,1.42,MILK4),(1.813,7.60,1.42,BLUE4),
       (2.00,7.60,1.42,MILK4),(2.341,7.60,1.42,MILK4),
       (3.612,7.334,1.42,BLUE4),(3.744,7.301,1.42,BLUE4),
       (4.036,7.176,1.096,METAL)]
DETAIL='98a4aa@metal'
I='interior'

def desk(key):
    # Coordinates are measured from the body centre, for the forward cab.
    return {'ss8':(7.17,.472,5.644,ICE),'ss9g':(9.465,.472,7.963,WHITE),
            'ss4g':(6.655,.472,4.965,MILK4)}[key]

def _outline(key,side=False):
    # x0, bottom, x1, top, upper right setback
    if side:
        return {'ss8':(6.205,2.477,7.653,3.505,.355),
                'ss9g':(8.536,2.471,9.936,3.485,.352),
                'ss4g':(5.53,2.486,7.104,3.485,.188)}[key]
    return {'ss8':(.129,2.353,1.158,3.551,0),
            'ss9g':(.038,2.372,1.094,3.51,0),
            'ss4g':(.1,2.368,1.208,3.518,0)}[key]

def _cut_panel(m,pts,col,n,key,side=False):
    """Clip each sheet of the shell at the developed edge of the gasket."""
    from aperture import planes,split
    a,b,c,h,lean=_outline(key,side)
    opening=planes([(a+.025,b+.025),(c-.025,b+.025),
                    (c-lean-.025,h-.025),(a+.025,h-.025)])
    axis=2 if side else 0
    polys=[pts]
    if max(t[1] for t in pts)>b+.025 and min(t[1] for t in pts)<h-.025:
        sign=1 if (pts[0][axis] or pts[1][axis])>=0 else -1
        cells=[[sign*p[axis],p[1],*p] for p in pts]
        gone,_=split(cells,opening)
        polys=[[v[2:] for v in poly] for poly in gone if len(poly)>2]
    for cell in polys:m.face(cell,col,normal=n)
    return polys

def _section(key):
    source={'ss8':SS8,'ss9g':SS9,'ss4g':SS4}[key]
    # Ease the shoulder seam into the roof. Preserve the uppermost flat
    # width to retain the body-specific busbar, condenser and horn positions.
    y0,z0,w0,c=source[-2]
    y1,z1,w1,_=source[-1]
    rows=source[:-1]
    for k in range(1,7):
        t=k*pi/12
        rows.append((y0+(y1-y0)*sin(t),z0+(z1-z0)*(1-cos(t)),
                     w1+(w0-w1)*cos(t),c))
    return rows

def _section_row(key,r,s,d):
    y,z,w,_=r
    arcx,arcz=(.30,.356) if key=='ss9g' else (.17,.183)
    # The older 4G/8 keep their chamfered corners with rolled edges.
    angles=[j*pi/16 for j in range(9)] if key=='ss9g' else [0,.109,.26,1.289,1.467,pi/2]
    corner=[(w-arcx+arcx*sin(a),z-arcz+arcz*cos(a)) for a in angles]
    return [(s*x,y,d*a) for x,a in [(0,z)]+corner+[(w,-7.6 if key=='ss4g' else 0)]]

def hull(m,d,eight):
    power_shell(m,'ss8' if eight else 'ss9g',d)

def power_shell(m,key,d):
    rows=_section(key)
    dz,_,door,_=desk(key)
    for s in [-1,1]:
        def row(p):return _section_row(key,p,s,d)
        for a,b in zip(rows,rows[1:]):
            lo,hi=row(a),row(b)
            for j in range(len(lo)-1):
                side=j==len(lo)-2
                col=a[3]
                if key=='ss9g' and not side and a[0]>=1.3:col=RED
                if key=='ss8' and a[0]==2.31 and j==0:col=ICE
                n=(s if j else 0,0 if a[0]<3.706 else 1,0 if side else d)
                quad=[lo[j],lo[j+1],hi[j+1],hi[j]]
                cells=_cut_panel(m,quad,col,n,key,side) if side or j==0 else [quad]
                if j and not side:m.face(quad,col,normal=n)
                for cell in cells:
                    # End the side lining at the rear of the driving cab.
                    inside=[]
                    for x,y,z in cell:
                        if side:
                            inside.append((x-s*.037,y,d*max(door-.685,d*z)))
                        elif j==0:
                            inside.append((x,y,z-d*.037))
                        else:
                            t=(j-1+(len(inside) in (1,2)))/(len(lo)-3)
                            inside.append((x-s*.037*t,y,z-d*.037*(1-t)))
                    m.face(inside,'37454d' if a[0]<2.34 else '757f82',I,tuple(-x for x in n))
        top=row(rows[-1])
        top.append((0,top[-1][1],top[-1][2]))
        m.face(top,METAL,normal=(0,1,0))
        # The engine compartment bottom stops short of the accessible cab.
        bottom=row(rows[0])
        low=rows[0][0]
        rear=bottom[-1][2]
        m.face([(0,low,rear),(s*rows[0][2],low,rear),(s*rows[0][2],low,d*(door-.7)),
                (0,low,d*(door-.7))],IRON,normal=(0,-1,0))
        m.face([(x,.987,z if k<len(bottom)-1 else d*(door-.7)) for k,(x,y,z) in enumerate(bottom)]
               +[(0,.987,d*(door-.7))],IRON,normal=(0,-1,0))
        # Fold down the lower sill where the game floor is lower than the original.
        m.face([(s*rows[0][2],y,d*z) for z,y in rect(door-.7,.985,rows[0][1]-.183,low)],
               rows[0][3],normal=(s,0,0))
        for i in range(len(bottom)-2):
            a,b=bottom[i:i+2]
            m.face([a,b,(b[0],.986,b[2]),(a[0],.986,a[2])],rows[0][3],normal=(s,0,d))
        if key=='ss4g':
            for a,b in zip(rows,rows[1:]):
                m.face([(0,a[0],-7.6),(s*a[2],a[0],-7.6),(s*b[2],b[0],-7.6),
                        (0,b[0],-7.6)],a[3],normal=(0,0,-1))
        elif key=='ss8':
            # End the characteristic flying V at the rubber bead.
            _cut_panel(m,[(s*.35,2.31,d*8.154),(s*1.25,2.31,d*8.154),
                          (s*1.25,2.64,d*8.02)],CREAM,(0,0,d),key)
    _mate_stand(m,key,d)
    # Continuation of the cab floor under the controls and behind glazing.
    m.box(-1.29,.962,d*(dz-.28),1.29,.997,d*(rows[1][1]-.09),'4a5661@rubber',I)
    m.box(-1.28,3.573,d*(door-.614),1.28,3.613,d*(dz+.377),'c2c8c7',I)
    for s in [-1,1]:
        m.box(s*.622,3.559,d*(door-.181),s*.756,3.575,d*(dz+.12),'667078',I)
        m.box(s*.635,3.553,d*door,s*.742,3.558,d*(dz+.103),'fff1ce','light')
        for j in range(5):
            u=.153+j*.028
            m.box(s*u,3.563,d*(dz-.48),s*(u+.013),3.582,d*(dz+.069),IRON,I)

def _mate_stand(m,key,s):
    """Folded timetable, pencil stop, radio handset and earthed cabinet."""
    z=desk(key)[0]
    def p(x,y,t):return (s*x,y,s*(z+t))
    def block(a,y,t,b,v,u,c):m.box(*p(a,y,t),*p(b,v,u),c,I)
    def pipe(a,b,r,c,n=6):m.rod(p(*a),p(*b),r,c,I,n)
    block(-1.218,1.007,-.163,-.668,1.68,.219,'4b595e')
    block(-1.184,1.096,-.173,-.704,1.62,-.163,'2e3a45')
    block(-1.178,1.101,-.175,-.71,1.615,-.172,'677980')
    for j in range(4):
        y=1.178+j*.043
        block(-1.126,y,-.179,-.772,y+.019,-.173,'303947')
    pipe((-.786,1.458,-.187),(-.786,1.559,-.187),.009,DETAIL)
    block(-1.246,1.636,-.228,-.097,1.703,.262,'42525a')
    block(-1.233,1.702,-.215,-.108,1.724,.253,'35404c')
    pipe((-1.245,1.702,-.223),(-.094,1.702,-.223),.02,'865738@wood')
    # The yellow and white leaves sit askew under a metal clamp.
    block(-.645,1.725,-.147,-.247,1.73,.15,'c9be97')
    block(-.638,1.73,-.142,-.252,1.734,.146,'eee8cd')
    block(-.576,1.735,.126,-.328,1.745,.153,DETAIL)
    for j in range(9):
        t=-.119+j*.027
        m.face([p(x,1.736,u) for x,u in rect(-.611,t,-.278,t+.0022)],'6c7c8c',I,(0,1,0))
    for x in (-.610,-.492,-.434,-.351,-.279):
        m.face([p(u,1.7362,t) for u,t in rect(x,-.119,x+.002,.097)],'758593',I,(0,1,0))
    pipe((-.218,1.732,-.118),(-.194,1.732,.098),.007,'d29b38')
    # Cab radio cradle, old-style two-piece handset and coiled lead.
    block(-1.117,1.725,-.103,-.712,1.781,.119,'202e37')
    for t in (-.084,.07):
        block(-1.074,1.782,t,-.76,1.795,t+.029,'475961')
    for x in (-1.053,-.776):
        pipe((x,1.79,0),(x,1.858,0),.049,BLACK,9)
        pipe((x,1.789,0),(x,1.797,0),.053,'404b51',9)
    pipe((-1.055,1.852,0),(-.776,1.852,0),.025,IRON)
    line=[(-1.063,1.818,.029),(-1.122,1.816,.092),(-1.164,1.787,.079),
          (-1.174,1.747,-.035),(-1.144,1.74,-.064),(-1.11,1.751,-.034)]
    for a,b in zip(line,line[1:]):pipe(a,b,.007,BLACK,5)
    # Side stanchions support the narrow folding leaf.
    pipe((-.618,1.287,.18),(-.219,1.631,.134),.021,DETAIL)

def _wind_z(key,y):
    p={'ss8':SS8,'ss9g':SS9,'ss4g':SS4}[key]
    for (a,l,_,_),(b,r,_,_) in zip(p,p[1:]):
        if a<=y<=b:return l+(r-l)*(y-a)/(b-a)
    return p[-1][1]

def _rounded(a,b,c,h,lean,k,r):
    pts=[]
    for i,(x,y) in enumerate(((a+r+k,b+r+k),(c-r-k,b+r+k),
                              (c-r-k,h-r-k),(a+r+k,h-r-k))):
        for j in range(4):
            theta=(i-2+j/3)*pi/2
            u=x+r*cos(theta)
            v=y+r*sin(theta)
            pts.append((u-lean*(v-b)/(h-b)*(u-a)/(c-a),v))
    return pts

def _pane(m,key,d,s,side):
    a,b,c,h,lean=_outline(key,side)
    def point(x,y,v=0):
        return (s*(1.42+v),y,d*x) if side else (s*x,y,d*(_wind_z(key,y)+v))
    axis=(s,0,0) if side else (0,.33,d)
    back=tuple(-j for j in axis)
    # Deep-spun rebate behind the polished perimeter and weather strip.
    trim=ICE if key=='ss8' else WINE if key=='ss9g' else BLUE4
    previous=None
    for k,r,v,col in ((-.014,.075,.008,trim),(.005,.073,.015,trim),
                      (.023,.063,.024,DETAIL),(.039,.058,.025,IRON),
                      (.059,.047,.014,BLACK),(.063,.043,-.044,'242d31'),
                      (.047,.063,-.052,BLACK),(-.022,.084,-.06,'454d51')):
        ring=[point(u,y,v) for u,y in _rounded(a,b,c,h,lean,k,r)]
        if previous:
            for j in range(len(ring)):
                quad=[previous[j-1],previous[j],ring[j],ring[j-1]]
                if k==.063:
                    center=point((a+c)/2,(b+h)/2)
                    normal=tuple(center[i]-quad[0][i] for i in range(3))
                else:normal=back if v<0 else axis
                m.face(quad,col,'body' if v>0 else I,normal)
        previous=ring
    pane=_rounded(a,b,c,h,lean,.055,.05)
    m.face([point(u,y,.004) for u,y in pane],'24435859','glass',axis)
    m.face([point(u,y,-.002) for u,y in pane],'799db528','glass',back)
    m.face([point(u,y,.007) for u,y in rect(a+.072,h-.175,c-lean-.078,h-.07,.022)],
           '1b3a4e52','glass',axis)
    if side:
        # Sliding sash divider, inner sill, latch and rain gutter.
        u=a+.526
        m.box(s*1.368,b+.046,d*u,s*1.443,h-.037,d*(u+.037),IRON)
        m.box(s*1.366,b+.064,d*u,s*1.378,h-.087,d*(u+.013),SILVER,I)
        m.box(s*1.288,b-.067,d*a,s*1.403,b-.025,d*c,'455961',I)
        m.box(s*1.251,b-.026,d*(a+.182),s*1.382,b-.009,d*(c-.165),DETAIL,I)
        m.box(s*1.327,b+.478,d*(u-.09),s*1.369,b+.516,d*(u+.05),METAL,I)
        m.box(s*1.412,h+.015,d*(a-.114),s*1.473,h+.05,d*(c-lean+.055),trim)
        return
    # Wiper geometry follows the exact rake of the front windscreen.
    low=key=='ss9g'
    q=h+.021 if not low else b-.023
    anchor=.413 if key=='ss8' else .566 if key=='ss4g' else .715
    t=1 if low else -1
    A=point(anchor,q,.046)
    B=point(.819,q+t*.53,.057)
    C=point(.633,q+t*.227,.078)
    D=point(.994,q+t*.886,.079)
    m.rod(point(anchor,q,.007),A,.047,IRON,n=9)
    m.rod(A,point(anchor,q,.081),.029,DETAIL,n=8)
    m.rod(A,B,.014,IRON,n=7)
    m.rod(point(anchor-.03,q+t*.073,.05),point(.782,q+t*.509,.062),.009,BLACK,n=6)
    m.rod(C,D,.012,BLACK,n=6)
    m.rod(point(.633,q+t*.227,.05),point(.994,q+t*.886,.05),.01,'24282d',n=5)
    m.rod(B,point(.819,q+t*.53,.09),.024,METAL,n=7)
    for j in (.28,.73):
        u=.633+.361*j
        v=q+t*(.227+.659*j)
        m.rod(point(u,v,.046),point(u,v,.083),.011,BLACK,n=5)
    # Sunshade assembly and an anti-glare brow inside the cab.
    m.rod(point(a+.025,h-.006,-.106),point(c-.025,h-.006,-.106),.031,'45505a',I,9)
    m.face([point(x,y,-.107) for x,y in rect(a+.057,h-.132,c-.047,h-.012,.022)],
           '39464b',I,back)
    z0=desk(key)[0]+.278
    z1=_wind_z(key,b-.046)-.041
    m.box(s*.015,2.058,d*z0,s*1.203,2.116,d*z1,'282828@leather',I)
    for i in range(9):
        x=s*(.17+i*.105)
        m.box(x,2.117,d*(z1-.18),x+s*.063,2.12,d*(z1-.141),BLACK,I)
    # Two stepped panels hide the valance beneath the driver's field of view.
    m.box(0,2.056,d*(z1-.064),s*1.237,b-.041,d*(z1-.038),'444e55',I)
    m.box(0,b-.053,d*(z1-.094),s*1.236,b-.03,d*z1,'252e37',I)

def optic(m,x,y,d,z,r,tail,group):
    """Spun housing, shadow lip, reflector, lens and rim."""
    n=20 if r>.12 else 12
    m.rod((x,y,d*(z-.091)),(x,y,d*z),r,DETAIL,n=n)
    def ring(size,v):
        return [(x+r*size*cos(i*pi*2/n),y+r*size*sin(i*pi*2/n),d*(z+v)) for i in range(n)]
    prev=ring(1,0)
    for size,v,color,stage in [(.936,.008,'c8d7d7','body'),(.816,.009,BLACK,'body'),
                         (.729,.003,'732c31' if tail else 'aeb9c1','body'),
                         (.555,.015,'fa4b44' if tail else 'ffe8b7',group)]:
        cur=ring(size,v)
        for j in range(n):
            m.face([prev[j-1],prev[j],cur[j],cur[j-1]],color,stage,(0,0,d))
        prev=cur
    m.face(prev,'ff867d' if tail else 'fffef0',group,(0,0,d))
    m.disc((x,y,d*(z+.002)),(0,0,d),r*.745,'8f2739' if tail else '71828e',n=n)
    for j in (-1,1):
        m.disc((x+j*.876*r,y,d*(z+.011)),(0,0,d),.048*r,IRON,n=6)


def badge(m,d,y,z,c,k=1.):
    # Rail cross-section under a broken circular arch, raised off the enamel.
    def point(x,h):
        return x*k,y+h*k,d*(z-(.301*h*k if c==CREAM else 0))
    arc=[(cos(i*pi/24),sin(i*pi/24)) for i in range(-8,33)]
    for (x,h),(u,v) in zip(arc,arc[1:]):
        m.face([point(a*r,b*r+.035) for a,b,r in [(x,h,.146),(u,v,.146),
                 (u,v,.108),(x,h,.108)]],c,normal=(0,0,d))
    for a,b,w,t in [(-.15,-.12,.113,.09),(-.12,-.012,.031,.025),(-.012,.026,.065,.065)]:
        m.face([point(-w,a),point(w,a),point(t,b),point(-t,b)],c,normal=(0,0,d))


def front(m,d,eight):
    normal=(0,0,d)
    fg,rg=('headlight','taillight') if d>0 else ('taillight','headlight')
    z=8.15 if eight else 10.5
    def panel(points,r,c):
        m.face([(x,y,d*(z+r)) for x,y in points],c,normal=normal)
    def lamp(x,y,t,r,tail=False):
        optic(m,x,y,d,t,r,tail,rg if tail else fg)
    if eight:
        panel([(-1.25,2.17),(1.25,2.17),(1.25,2.123),(.35,1.839),
               (-.35,1.839),(-1.25,2.123)],.006,CREAM)
        panel([(-.35,1.839),(.35,1.839),(.257,1.62),(-.257,1.62)],.006,CREAM)
        badge(m,d,1.924,z+.012,'b5272c')
        m.rod((0,3.823,d*7.357),(0,3.823,d*7.65),.213,ICE,n=16)
        lamp(0,3.823,7.688,.177)
        w,y,t=.473,1.353,'SS₈ 0001'
    else:
        panel(rect(-1.108,1.849,1.108,2.22,.036),.003,CREAM)
        panel(rect(-.454,1.923,.454,2.144,.015),.009,BLACK)
        for j in range(14):
            x=j*.065-.432
            panel(rect(x,1.933,x+.021,2.134),.013,METAL)
        # Low-profile searchlight behind the upper fairing.
        m.box(-.165,3.611,d*9.71,.165,3.914,d*10.039,WINE)
        lamp(0,3.766,10.06,.132)
        badge(m,d,2.29,10.487,CREAM,.432)
        w,y,t=.426,1.47,'SS₉ 0119'
    m.label([(-w*d,y+.182,d*(z+.006)),(-w*d,y,d*(z+.006)),
             (w*d,y,d*(z+.006)),(w*d,y+.182,d*(z+.006))],t,WHITE,BLUE if eight else RED,font='din')
    for s in (-1,1):
        yc=1.946 if eight else 2.036
        for width,h,r,c in [(.246,.127,.012,METAL),(.226,.108,.017,BLACK)]:
            panel([(s*x,a) for x,a in rect(.842-width,yc-h,.842+width,yc+h,.027)],r,c)
        lamp(.947*s,yc,z+.042,.10)
        lamp(.739*s,yc,z+.042,.077,True)
        _pane(m,'ss8' if eight else 'ss9g',d,s,False)


def walls(m,s,eight):
    def plate(pts,color,x):
        m.face([(s*x,y,z) for z,y in pts],color,normal=(s,0,0))
    def label(z,y,w,h,text,fg,bg,x=1.43):
        a,b=z+s*w/2,z-s*w/2
        m.label([(x*s,y+h,a),(x*s,y,a),(x*s,y,b),(x*s,y+h,b)],text,fg,bg,
                font='din' if text.startswith('SS') else 'bold')
    if eight:
        # One continuous projecting radiator bank and six high oval sidelights.
        m.box(s*1.42,2.198,-5.047,s*1.483,3.217,5.047,BLUE)
        plate(rect(-4.974,2.236,4.974,3.172),BLACK,1.486)
        for i in range(110):
            z=-4.936+i*.09
            plate(rect(z,2.241,z+.046,3.167),'29384c',1.491)
            m.face([(s*x,y,u) for x,y,u in [(1.491,2.241,z),(1.497,2.241,z+.012),
                    (1.497,3.167,z+.012),(1.491,3.167,z)]],'445865',normal=(s,0,0))
        for y in (2.234,3.161):
            m.box(s*1.478,y,-4.99,s*1.495,y+.025,4.99,'778fa0')
        for z in (-4.42,-2.66,-.9,.9,2.66,4.42):
            for i,col in enumerate([BLACK,METAL,PANE]):
                w=.289-i*.023
                plate(rect(z-w,3.288+i*.023,z+w,3.552-i*.023,.087-i*.014),col,1.424+i*.004)
            plate(rect(z-.222,3.446,z+.222,3.495,.02),SKY,1.438)
        label(0,1.671,1,.145,'广铁广段',BLUE,ICE)
        label(0,1.269,.817,.182,'株洲电力机车厂',CREAM,'ab422b')
    else:
        # Four rectangular air filters separated by a broad equipment aisle.
        for z in [-6.44*s,-5.13*s,-.67,.67]:
            plate(rect(z-.643,2.244,z+.643,3.338),'bab8b5',1.426)
            plate(rect(z-.608,2.285,z+.608,3.301),'636568',1.431)
            for i in range(15):
                y=2.293+i*.067
                m.face([(s*x,v,u) for x,v,u in [(1.448,y,z-.601),(1.448,y,z+.601),
                        (1.435,y+.042,z+.601),(1.435,y+.042,z-.601)]],'b2b3b2',normal=(s,0,0))
            for u in (-.308,0,.308):
                plate(rect(z+u-.011,2.29,z+u+.011,3.293),'c1bfbf',1.449)
        for z in (-7.44,-4.27,-1.57,1.59,4.65,7.19):
            plate(rect(z,1.861,z+.019,3.549),'d0d2cf',1.424)
        label(0,1.446,1.05,.163,'京局京段',WHITE,RED)
        label(-1.34*s,1.404,.994,.21,'株洲电力机车厂',CREAM,'9b3529')
    for d in (-1,1):
        key='ss8' if eight else 'ss9g'
        door=desk(key)[2]
        def end(pts,color,x):
            plate([(z*d,y) for z,y in pts],color,x)
        def box(a,b,y,h,z,Z,col):
            m.box(s*a,y,d*z,s*b,h,d*Z,col)
        if eight:
            _cut_panel(m,[(s*1.423,y,d*z) for z,y in ((5.18,3.702),(5.18,2.193),(7.75,2.193),(7.56,3.695))],
                       ICE,(s,0,0),key,True)
            _cut_panel(m,[(s*1.425,y,d*z) for z,y in ((5.18,2.17),(7.78,2.17),(7.78,2.64),(5.905,2.64),(5.18,3.684))],
                       CREAM,(s,0,0),key,True)
            label(6.911*d,2.294,1.194,.228,'SS₈ 0001','b32824',CREAM)
        else:
            _cut_panel(m,[(s*1.424,y,d*z) for z,y in ((9.838,1.825),(10.144,1.825),(10.107,2.26),(10.051,2.45),
                          (9.676,3.566),(9.45,3.566))],RED,(s,0,0),key,True)
            label(9.04*d,2.221,1.055,.211,'SS₉ 0119',RED,WHITE)
            label(8.982*d,2.052,.622,.115,'京局京段',RED,WHITE)
        # Boarding steps stop below the animated crew leaf.
        for z in (door-.293,door+.293):
            box(1.317,1.37,.348,.98,z,z+.046,IRON)
        for i in range(3):
            y=.373+i*.253
            box(1.301,1.469,y,y+.041,door-.312,door+.351,DETAIL)
            end(rect(door-.303,y+.021,door+.352,y+.038),SILVER,1.473)
        _pane(m,key,d,s,True)
        u=_outline(key,True)[2]-_outline(key,True)[4]
        m.rod((s*1.422,3.515,d*(u-.036)),(s*1.496,3.33,d*(u-.098)),.018,IRON,n=7)
        box(1.462,1.537,3.051,3.382,u-.148,u-.084,BLACK)
        box(1.469,1.53,3.069,3.363,u-.152,u-.149,DETAIL)
        label(d*(door+.65),1.345,.085,.16,'Ⅰ' if d>0 else 'Ⅱ',WHITE,BLUE if eight else RED)
        label(d*(door-1.074),1.316,1.032,.114,'最高速度 170 km/h',WHITE,BLUE if eight else RED)


def underframe(m,d,eight):
    z=8.15 if eight else 10.5
    c=BLUE if eight else WINE
    m.box(-1.318,.871,d*(z-1.28),1.318,.98,d*(z-.042),c)
    m.box(-1.318,.98,d*(z-.496),1.318,1.244,d*(z-.052),c)
    m.box(-1.32,.922,d*(z-.245),1.32,1.207,d*z,c)
    m.box(-1.12,.48,d*.02,1.12,1.24,d*1.05,IRON)
    for s in (-1,1):
        def box(x,X,y,h,a,b,col):
            m.box(s*x,y,d*a,s*X,h,d*b,col)
        def panel(pts,offset,col):
            m.face([(s*x,y,d*(z+offset)) for x,y in pts],col,normal=(0,0,d))
        for i in range(2):
            a=.031+i*.512
            box(.977,1.177,.529,1.113,a,a+.495,METAL)
            box(1.177,1.191,.571,.987,a+.029,a+.475,'565f68')
            box(1.19,1.216,.864,.895,a+.191,a+.306,SILVER)
        tip=2.272 if eight else 2.966
        m.rod((s*.885,.818,d*1.098),(s*.885,.818,d*tip),.307,IRON,n=12)
        for j in (1.221,tip-.146):
            m.rod((s*.885,.818,d*j),(s*.885,.818,d*(j+.081)),.323,METAL)
        # Pilot, drawgear recess, air hoses and train heating sockets.
        nose='30558e' if eight else '555865'
        box(.012,1.18,.294,.523,z-.497,z-.014,nose)
        box(.357,1.18,.515,.927,z-.543,z-.015,nose)
        box(.015,1.198,.298,.338,z-.233,z+.019,IRON)
        if eight:
            panel([(0,.344),(1.103,.344),(.188,.716),(0,.716)],-.007,WHITE)
            for i in range(4):
                x=.034+.249*i
                y=.717-i*.093
                panel([(x,.344),(x+.126,.344),(x*.63+.069,y-.03),(x*.626,y)],.003,'c82b2e')
        for x in (.413,.885):
            m.rod((s*x,.964,d*(z-.099)),(s*x,.964,d*(z+.093)),.102,IRON,n=10)
            m.disc((s*x,.964,d*(z+.096)),(0,0,d),.071,'bb312b' if x>.6 else 'd4a935',n=8)
        hose=[(.887,.943,.107),(.797,.708,.127),(.656,.487,.115),(.581,.574,.042)]
        for a,b in zip(hose,hose[1:]):
            m.rod((s*a[0],a[1],d*(z+a[2])),(s*b[0],b[1],d*(z+b[2])),.032,BLACK,n=6)
        m.rod((s*.741,1.314,d*(z-.018)),(s*.741,1.314,d*(z+.079)),.071,IRON)
        m.disc((s*.741,1.314,d*(z+.081)),(0,0,d),.044,METAL,n=8)


def roof(m,eight):
    y=4.02 if eight else 4.07
    base=4.31 if eight else 6.11
    def post(x,z):
        m.box(x-.132,y,z-.131,x+.132,y+.065,z+.131,IRON)
        m.rod((x,y+.065,z),(x,y+.419,z),.064,'69392e',n=6)
        for j in range(5):
            h=y+.076+j*.068
            m.rod((x,h,z),(x,h+.034,z),.122,'914a3b',n=6)
        m.rod((x,y+.404,z),(x,y+.476,z),.076,SILVER,n=6)
        return (x,y+.45,z)
    m.box(-.56,y,-.425,-.03,y+.231,.425,'8f9699')
    for d in (-1,1):
        panto(m,d*base,y,d,d<0)
        pts=[(0,y+.226,d*(base-.817)),post(.41,d*(base-1.411)),post(.41,d*1.116),(.41,y+.45,0)]
        for a,b in zip(pts,pts[1:]):
            m.rod(a,b,.028,'b08051',n=6)
        p=post(-.431,.735*d)
        m.rod(p,(-.36,y+.6,.368*d),.047,IRON,n=6)
        m.rod(p,pts[2],.032,SILVER,n=6)
        # Air conditioning units, horns and the faired ends of the late SS9 roof.
        z=6.42 if eight else 8.597
        m.box(-.71,y,d*(z-.684),.71,y+.23,d*(z+.637),'777d81' if eight else RED)
        m.box(-.66,y+.23,d*(z-.629),.66,y+.266,d*(z+.589),SILVER if eight else 'be2c3b')
        m.disc((0,y+.274,d*z),(0,1,0),.44,IRON,n=16)
        for i in range(-4,5):
            w=(.436**2-(i*.091)**2)**.5
            m.face([(x,y+.283,d*(z+i*.091+t)) for x,t in rect(-w,-.018,w,.018)],
                   METAL,normal=(0,1,0))
        for s in (-1,1):
            m.rod((s*.865,y+.071,d*(z+.09)),(s*.865,y+.071,d*(z+.624)),.056,IRON,n=6)
            m.rod((s*.865,y+.071,d*(z+.504)),(s*.865,y+.071,d*(z+.693)),.098,METAL,n=8)
            m.disc((s*.865,y+.071,d*(z+.696)),(0,0,d),.077,BLACK,n=8)
            m.box(s*.888,y,d*.01,s*1.09,y+.045,d*(z-.734),METAL)
            for i in range(13 if eight else 19):
                a=.042+.37*i
                m.box(s*.89,y+.045,d*a,s*1.084,y+.068,d*(a+.23),IRON)
            if eight:
                m.box(s*.932,y,d*5.733,s*1.038,y+.054,d*7.244,SILVER)
            else:
                # Raised side rails taper inwards around each pantograph recess.
                edge=[(0,4.19),(3.227,4.19),(3.385,4.432),(3.909,4.432),
                      (4.163,4.218),(7.438,4.218),(7.77,4.419),(8.616,4.419),
                      (9.588,4.067)]
                for (a,h),(b,H) in zip(edge,edge[1:]):
                    for x,col,sign in [(1.168,'d73647',s),(1.079,WINE,-s)]:
                        m.face([(s*x,t,d*r) for r,t in
                               [(a,4.019),(b,4.019),(b,H),(a,h)]],col,normal=(sign,0,0))
                    m.face([(s*x,t,d*r) for x,r,t in [(1.168,a,h),(1.168,b,H),
                           (1.079,b,H),(1.079,a,h)]],'f05a5d',normal=(0,1,0))
                for j in range(3):
                    h=4.236+j*.052
                    m.face([(s*1.173,t,d*r) for r,t in rect(7.828,h,8.413,h+.028)],WINE,
                           normal=(s,0,0))
        for a in (1.582,base-1.167,base+1.19):
            m.box(-.869,y,d*a,.869,y+.031,d*(a+.03),SILVER)


def build(m,key):
    length,_=MODELS[key]
    eight=key=='ss8'
    for d in (1,-1):
        hull(m,d,eight)
        walls(m,d,eight)
        front(m,d,eight)
        underframe(m,d,eight)
        coupler(m,length,d)
    roof(m,eight)
