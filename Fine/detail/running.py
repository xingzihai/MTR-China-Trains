"""Rail bogies, wheel profiles, spring seats, electrical pickups and coupling equipment.

X is transverse, Z longitudinal. Wheelsets remain part of the pivoting bogie;
the visible railhead sits at y=.18 and x=±.75. Dimensions in blocks.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from math import acos,cos,sin,pi
from .geometry import Mesh
from .parts import bend,turned,side,end,relief,flat,tile


DARK='242932'
STEEL='596572'
EDGE='9da6ab'
BLACK='171c24'

# Share small material tiles with the collectors and couplers.
_FRAME='4c5963@metal'
_ALLOY='8f9899@metal'
_CAST='323943@metal'
_HOSE='1c2025@rubber'
_GEAR='6e7980@metal'

def _sleeve(m,a,b,col):
    """Join successive axis-wound profile rings. Ends seat in adjacent parts."""
    for i in range(len(a)):
        m.face((a[i-1],a[i],b[i],b[i-1]),col)

def _bolt(m,s,x,y,z,r=.017,paint='a4afb0'):
    m.disc((s*x,y,z),(s,0,0),r,paint,n=6)

def _hex(m,s,x,y,z,r=.015,paint='98a4a7',raised=.009):
    ring=m._ring((s*x,y,z),(s,0,0),r,6)
    front=[(s*(x+raised),h,t) for a,h,t in ring]
    _sleeve(m,ring,front,'465057')
    m.face(front,paint)


def _wheel(m,s,z,h,r,freight):
    """Turn the rim around the axle. Sample the true arc between the two
    crown intersections with the floor, including the exact rail contact."""
    def ring(x,radius,n=36):
        # Angle zero points down. Each ring starts and ends at the crown.
        limit=acos(max(-1.,(h-.969)/radius))
        if limit>=pi:
            return [(s*x,h-radius*cos(2*pi*j/n),z-s*radius*sin(2*pi*j/n)) for j in range(n)]
        return [(s*x,h-radius*cos(limit*(2*j/n-1)),z-s*radius*sin(limit*(2*j/n-1)))
                for j in range(n+1)]
    # On the few profiles whose roots cross the floor plane the number of
    # samples must agree. Treat the whole turned section as one open strip.
    clipped=h+r+.034>.969
    def section(x,R):
        pts=ring(x,R)
        if clipped and len(pts)==36:
            pts=pts[18:]+pts[:19]
        return pts
    prev=section(.642,r+.012)
    m.face(prev[::-1],_CAST)
    for x,R,col in ((.653,r+.034,'777e83'),(.672,r+.034,'6b7275'),(.69,r+.012,'9eabb3'),
                    (.705,r,'bdc5c8'),(.808,r,'9ba6ac'),(.825,r-.008,'adb6b9'),
                    (.831,r-.017,'7a8389'),(.831,r-.042,'4c545a'),(.822,r-.05,'31373e'),
                    (.819,r-.083,'49413b' if freight else '3f4853')):
        edge=section(x,R)
        _sleeve(m,prev,edge,col)
        prev=edge
    m.face(prev,_CAST)
    if r>.5:
        m.box(s*.639,.96,z-.535,s*.84,.969,z+.535,_CAST)
    # The web and bearing land are concentric and set below the rim.
    m.face(ring(.822,r*.685,28),'695345' if freight else '525e67')
    m.face(ring(.824,r*.648,28),'453e39' if freight else '3f4953')
    turned(m,(.822*s,h,z),(s,0,0),[(0,.142,_CAST),(.036,.112,'6c7476'),(.134,.103,_FRAME)],'body',16,False)
    m.box(.892*s,h-.120,z-.154,1.151*s,h+.145,z+.154,_FRAME)
    m.box(.953*s,h+.117,z-.168,1.182*s,h+.154,z+.168,'53606a')
    # Split bearing cover. Sensor cap with axial seals and witness paint.
    turned(m,(1.144*s,h,z),(s,0,0),[(0,.119,DARK),(.03,.119,'717c85'),
           (.051,.108,'64737c'),(.051,.095,'bac2c5'),(.06,.092,STEEL),
           (.063,.086,'44494b' if freight else DARK)],'body',24,True)
    for j in range(3):
        t=j*2*pi/3
        k,w=h+.062*sin(t),z+.062*cos(t)
        m.disc((1.208*s,k,w),(s,0,0),.024,'626b6e')
        _hex(m,s,1.209,k,w,.015,'b6b7b1')
    m.face(side(s,z+.075,h,.052,.012,s*1.219),'edb84a',normal=(s,0,0))
    if not freight:
        turned(m,(s*1.206,h,z),(s,0,0),[(0,.039,'686d70'),(.018,.034,'a3aeb0'),
               (.027,.024,'8d5a32'),(.033,.018,'3d4145')],'body',12)
        inn=1 if z<0 else -1
        # Speed probe lead returns in a loop to a strain relief on the beam.
        bend(m,[(x*s,h+v,z+o*inn) for x,v,o in
                ((1.238,0,0),(1.268,-.007,0),(1.272,-.036,.022),
                 (1.257,-.119,.074),(1.235,-.139,.134),(1.215,-.129,.204),
                 (1.207,-.085,.245),(1.164,.061,.303),(1.118,.097,.303))],
             .010,'211e21','body',6)
        m.box(1.108*s,h+.039,z+inn*.271,1.19*s,h+.107,z+inn*.336,'56646c')
        _hex(m,s,1.19,h+.074,z+inn*.294,.014,'bc8850')
    for d in (-1,1):
        # Primary resilient support and retaining collars.
        m.box(.985*s,h-.078,z+.159*d,1.134*s,h+.073,z+.275*d,_HOSE)
        m.box(.978*s,h-.091,z+.139*d,1.154*s,h-.061,z+.291*d,'75654f' if freight else '687884')
        for o in (-.03,.024):
            m.box(1.127*s,h+o,z+.151*d,1.147*s,h+o+.012,z+.278*d,'4e5457')
        _bolt(m,s,1.157,h-.076,z+d*.21,.012)


def coil(m,x,y,z,r=.097,height=.221,wire=.015):
    """Compression spring with a round wire and a continuous helical bore."""
    path=[]
    turns=3.25
    n=44
    for j in range(n+1):
        t=2*pi*turns*j/n
        path.append((x+r*cos(t),y+wire+(height-2*wire)*j/n,z+r*sin(t)))
    bend(m,path,wire,'7b898e','body',5)
    m.rod((x,y,z),(x,y+height,z),r*.55,DARK,n=7)
    for a in (y,y+height-.014):
        m.rod((x,a,z),(x,a+.014,z),r+.016,'515961',n=10)


def _coil(m,s,y,z):
    coil(m,1.081*s,y,z)


def _discbrake(m,s,z,h,r):
    # Axle-mounted friction disc. Two ventilation cheeks with a narrow air
    # space and a caliper mounted on the inboard side of the wheel.
    R=r*.717
    d=1 if z<0 else -1
    # The mounting block obscures the centre but leaves the lower arc clear.
    axis=(s,0,0)
    turned(m,(.479*s,h,z),axis,
           [(0,R*.88,STEEL),(.009,R,'8a9297'),(.022,R,'919b9e'),(.026,R*.882,'252a30'),
            (.038,R*.882,DARK),(.043,R,EDGE),(.054,R,'91a2a9'),(.059,R*.947,'92989b')],
           'body',24)
    m.disc((s*.54,h,z),axis,R*.662,'424b53',n=20)
    m.box(s*.433,h-.141,z+d*(R-.045),s*.608,h+.118,z+d*(R+.056),_FRAME)
    m.box(s*.459,h-.046,z+d*R,s*.598,h+.166,z+d*(R+.153),'373b40')
    m.rod((s*.414,h,z+d*(R+.08)),(s*.619,h,z+d*(R+.08)),.058,'657179')
    for yy in (h-.046,h+.046):
        _hex(m,s,.608,yy,z+d*(R-.012),.018)


def _bolster(m,s,h,z,steel,freight):
    m.box(.72*s,h-.099,z-.361,1.186*s,h-.027,z+.361,_CAST)
    for d in (-1,1):
        # Pedestal webs tie the suspension seat up to the main beam.
        m.box(.978*s,h-.043,z+.296*d,1.141*s,h+.148,z+.347*d,_FRAME)
    if steel:
        for d in (-1,1):
            _coil(m,s,h-.028,z+d*.139)
        m.box(.855*s,h+.182,z-.328,1.182*s,h+.239,z+.328,_FRAME)
        if freight:
            for d in (-1,1):
                # Cast diagonal sideframe and open triangular lightening pocket.
                m.rod((1.09*s,h-.153,z+d*.252),(1.032*s,h+.076,z+d*.766),.066,'524b45',n=5)
            m.box(.938*s,h-.18,z-.296,1.178*s,h-.089,z+.296,_FRAME)
            m.face([(s*1.164,h+u,z+v) for u,v in ((.016,-.021),(.016,.021),(.181,.021),(.181,-.021))],STEEL,normal=(s,0,0))
    else:
        # Stacked convolutions of the secondary air bellows, on a steel seat.
        prev=m._ring((s*1.007,h-.037,z),(0,1,0),.188,20)
        for y,r,c in ((.014,.229,_HOSE),(.069,.206,'323943'),(.123,.229,_HOSE),(.199,.191,'292e36')):
            rim=m._ring((s*1.007,h+y,z),(0,1,0),r,20)
            _sleeve(m,prev,rim,c)
            prev=rim
        m.box(.747*s,h+.185,z-.214,1.173*s,h+.252,z+.214,_FRAME)
    # Two-part yaw damper crossing the face of the secondary suspension.
    if not steel:
        a=(1.206*s,h-.063,z-.366)
        mid=(1.206*s,h+.092,z+.045)
        b=(1.206*s,h+.203,z+.341)
        m.rod(a,mid,.032,'6d7b85',n=5)
        m.rod(mid,b,.019,'b7bfc4',n=5)
        for point in (a,b):
            m.box(1.114*s,point[1]-.043,point[2]-.047,1.224*s,point[1]+.043,point[2]+.047,_FRAME)
            _bolt(m,s,1.226,point[1],point[2])

def _brake(m,s,z,h,r,d,freight):
    # Tread brake with a cast backplate following the wheel curvature.
    prev=None
    for i in range(4):
        a=(i-1.5)*.221
        edge=[(s*x,h+sin(a)*R,z+d*cos(a)*R) for x,R in (
                (.703,r+.016),(.813,r+.016),(.814,r+.083),(.703,r+.083))]
        if s*d>0:edge.reverse()
        if prev:_sleeve(m,prev,edge,_CAST)
        else:m.face(edge[::-1],STEEL)
        prev=edge
    m.face(prev,STEEL)
    m.box(.793*s,h-.054,z+d*(r+.043),.976*s,h+.123,z+d*(r+.114),_FRAME)
    if not freight:_bolt(m,s,.978,h,z+d*(r+.078),.024)

def _pickup(m,s):
    # Side-contact shoe on an insulated sprung hanger. The warning shield
    # stands clear of the graphite block with both end fasteners exposed.
    m.box(1.074*s,.344,-.448,1.241*s,.536,.448,_CAST)
    m.box(1.235*s,.396,-.356,1.354*s,.541,.356,'dfbe4b')
    m.box(1.237*s,.347,-.462,1.358*s,.397,.462,'383739')
    for d in (-1,1):
        _bolt(m,s,1.357,.453,d*.294,.022,'474745')
        m.box(1.127*s,.519,d*.262,1.201*s,.636,d*.378,'895041')

def bogie(atlas,kind):
    m=Mesh(atlas)
    m.profile={}
    loco=kind in ('co_co','bo_bo')
    freight=kind=='wagon'
    linear=kind=='linear'
    r=.545 if loco else .337 if linear else .385 if kind=='emu' else .395
    half={'emu':1.24,'intercity':1.32,'co_co':2.15,'bo_bo':1.4,'wagon':.915,'linear':.985}.get(kind,1.18)
    axles=(-half,0,half) if kind=='co_co' else (-half,half)
    h=.18+r
    a=half+.39
    # Separated traction gear leaves the inner faces of the wheels visible.
    m.box(-.62,h+.084,-a+.15,.62,h+.218,a-.15,_CAST)
    if linear:
        m.box(-.395,.222,-.71,.395,.422,.71,_FRAME)
        for x in (-.29,0,.29):
            m.box(x-.025,.205,-.624,x+.025,.223,.624,STEEL)
    for z in axles:
        m.rod((-1.013,h,z),(1.013,h,z),.097,_CAST,n=7)
        if not freight and not linear:
            m.box(-.471,h-.164,z-.197,.463,h+.137,z+.194,_FRAME)
        for s in (-1,1):
            _wheel(m,s,z,h,r,freight)
            if loco or freight:
                _brake(m,s,z,h,r,-1 if z>0 else 1,freight)
            else:
                _discbrake(m,s,z,h,r)
    for s in (-1,1):
        m.box(.89*s,h+.072,-a,1.148*s,min(.955,h+.252),a,_CAST)
        m.box(.915*s,min(.928,h+.234),-a,1.158*s,min(.969,h+.275),a,_FRAME)
        m.box(.927*s,h+.047,-a,1.156*s,h+.092,a,'3c4349')
        for z in ((-1.063,1.063) if kind=='co_co' else (0,)):
            _bolster(m,s,h,z,loco or freight or kind in ('third','linear'),freight)
        for d in (-1,1):
            m.box(.665*s,h-.112,d*(a-.049),.93*s,h+.133,d*(a+.16),_CAST)
            m.box(.726*s,h+.099,d*(a-.09),1.03*s,h+.201,d*(a+.055),_FRAME)
            _bolt(m,s,1.151,h+.193,d*(a-.074),.022)
        if kind in ('third','linear'):
            _pickup(m,s)
    return m

def _insulator(m,x,y,z):
    # Glazed porcelain with a rounded flange edge. The collar seats in the
    # current collector frame. Do not leave a gap at either end of the stack.
    sections=[(.035,.076,STEEL),(.046,.076,STEEL),(.047,.049,'4a3933')]
    for j in range(3):
        t=.047+.037*j
        sections.extend(((t+.004,.097,'512f2a'),(t+.012,.097,'af6b4b'),(t+.034,.047,'8e4b37')))
    sections.extend(((.161,.048,'804933'),(.164,.075,'6d777d'),(.18,.075,'657179')))
    turned(m,(x,y,z),(0,1,0),sections,'body',14,False)

def _horn(m,s,wire,z):
    # Swept collector tip with a flat run-in and a progressively tighter bend.
    # The bottom edge tapers away from the carbon strip.
    profile=((.713,.009,.042,.025),(.792,.015,.041,.024),
             (.873,.040,.037,.023),(.941,.086,.033,.021),(.964,.157,.026,.018))
    prev=None
    for x,h,d,w in profile:
        ring=[(x*s,wire-h-u*d,z+v*s*w) for u,v in ((0,-1),(0,1),(1,1),(1,-1))]
        if prev is not None:
            _sleeve(m,prev,ring,'5b646b')
        prev=ring
    m.face(prev,EDGE)

def panto(m,z,y,s,raised):
    """The working contact faces meet the overhead wire at 5.38 m."""
    wire=5.38 if raised else y+.50
    for a in (-1,1):
        m.box(.53*a,y-.046,z-1.23,.70*a,y+.042,z+1.23,_FRAME)
        for b in (-1,1):
            _insulator(m,.6*a,y,z+.85*b)
            m.disc((.615*a,y+.045,z+1.118*b),(0,1,0),.029,EDGE,n=6)
        m.box(.45*a,y+.16,z-.98,.70*a,y+.215,z+.98,_CAST)
    for d in (-1,1):
        m.box(-.6,y+.169,z+.754*d-.067,.6,y+.228,z+.754*d+.067,_FRAME)
    kn=(0, y+.63 if raised else y+.266, z+(.73 if raised else .97)*s)
    foot=(0,y+.232,z-.81*s)
    top=(0,wire-.155,z-(.38 if raised else .79)*s)
    # Pivot shafts seat on the mounting cross member and knee.
    m.rod((-.299,foot[1],foot[2]),(.299,foot[1],foot[2]),.053,_FRAME)
    m.rod((-.21,kn[1],kn[2]),(.21,kn[1],kn[2]),.071,_ALLOY,n=10)
    for a in (-1,1):
        m.rod((a*.24,foot[1],foot[2]),(a*.13,kn[1],kn[2]),.045,'30343a',n=6)
        m.rod((a*.13,kn[1],kn[2]),(a*.39,top[1],top[2]),.029,'3d454f',n=6)
        for b in (-1,1):
            m.rod((a*.39,top[1],top[2]),(a*.53,wire-.049,top[2]+b*.083),.025,STEEL,n=6)
        m.disc((a*.212,kn[1],kn[2]),(a,0,0),.051,DARK,n=8)
        m.disc((a*.215,kn[1],kn[2]),(a,0,0),.029,'d6ab66',n=6)
    m.rod((0,foot[1]-.013,foot[2]+.11*s),(0,kn[1]-.057,kn[2]),.019,EDGE,n=6)
    for b in (-1,1):
        zz=top[2]+b*.084
        m.box(-.72,wire-.057,zz-.031,.72,wire-.021,zz+.031,_ALLOY)
        m.box(-.721,wire-.021,zz-.028,.721,wire,zz+.028,'28292b')
        for a in (-1,1):
            _horn(m,a,wire,zz)

    # Return rod and a loop of braided copper around the live hinge. Height
    # and endpoints follow both the folded and the raised arm geometry.
    for d in (-1,1):
        a=(.208*d,foot[1]+.003,foot[2]-.041*s)
        b=(.098*d,kn[1]-.047,kn[2]-.066*s)
        if raised:
            m.rod(a,b,.012,'8a9291',n=6)
        bend(m,[(x*d,kn[1]+dy,kn[2]+dz*s) for x,dy,dz in
                ((.139,-.024,-.145),(.179,-.046,-.082),(.219,-.077,.007),
                 (.228,-.029,.111),(.197,.045,.116),(.181,.093,.042),
                 (.146,.072,-.088),(.137,.044,-.114))],
             .011,'ac6d45','body',6)
        m.rod((.22*d,foot[1],foot[2]),(.356*d,foot[1],foot[2]),.072,'333c42',n=10)
        _hex(m,d,.358,foot[1],foot[2],.033,'a1abb0')
        # Collector head support at the two ends of the suspension bar.
        m.rod((d*.37,top[1],top[2]),(d*.417,top[1],top[2]),.041,DARK,n=9)
        _hex(m,d,.419,top[1],top[2],.026,'929996')
        m.rod((.559*d,wire-.061,top[2]-.111),(.559*d,wire-.061,top[2]+.111),.018,'828a8d',n=6)
        for j in (-1,1):
            # Cable clip, ceramic baseplate and retaining nuts.
            m.box(.479*d,y+.033,z+.769*j,.717*d,y+.049,z+.933*j,'6a757f')
            m.disc((.511*d,y+.05,z+.802*j),(0,1,0),.017,EDGE,n=6)
            m.disc((.686*d,y+.05,z+.888*j),(0,1,0),.017,EDGE,n=6)
        m.box(.508*d,y+.184,z+.15*s,.641*d,y+.243,z+.48*s,'303942')
        m.rod((.569*d,y+.238,z+.443*s),(.548*d,y+.238,z+.669*s),.022,'a0a8ad',n=7)
    m.rod((-.394,top[1],top[2]),(.394,top[1],top[2]),.017,STEEL)
    bend(m,[(x,y+v,z+t*s) for x,v,t in
            ((.614,.204,-.397),(.651,.251,-.531),(.685,.27,-.727),
             (.704,.252,-.91),(.717,.212,-1.021),(.715,.143,-1.109),
             (.703,.11,-1.15),(.629,.083,-1.173),(.57,.039,-1.175))],
         .018,'272b2f','body')
    if raised:
        # Tension spring and hydraulic actuator clear of the folding lower arm.
        m.rod((-.358,y+.23,z-.711*s),(-.267,kn[1]-.097,z+.124*s),.036,'50575c')
        m.rod((-.267,kn[1]-.097,z+.124*s),(-.126,kn[1],kn[2]),.018,EDGE)
        # The spring rod terminates in clevises welded to the transoms.
        for t in (-1,1):
            m.box(.197,y+.186,z+t*.631,.294,y+.271,z+t*.762,'434d55')
            _hex(m,1,.294,y+.231,z+t*.681,.017,EDGE)
        m.rod((.248,y+.219,z-.69*s),(.248,y+.219,z+.68*s),.031,STEEL)
        for j in range(10):
            t=z+s*(.196+j*.041)
            m.rod((.248,y+.219,t),(.248,y+.219,t+s*.024),.051,'787f85',n=7)


def _knuckle(m,z,s):
    # Cast jaw and locking block on locomotive and freight drawbars. Opposite
    # hands face each other and stay behind the rolling stock coupling plane.
    def P(x,y,t):return (x*s,y,(z-t)*s)
    outline=[(-.151,.248),(-.198,.185),(-.195,.118),(-.159,.040),(-.098,.008),
             (-.014,.008),(.009,.045),(-.011,.082),(-.079,.088),(-.102,.128),
             (-.076,.159),(.035,.157),(.081,.132),(.123,.066),(.183,.066),(.196,.149),(.119,.242)]
    # Fan triangulation of each lobe separately keeps the slot open.
    sections=((0,1,2,9,10,11,16),(2,3,4,5,6,7,8,9),(11,12,13,14,15,16))
    for y,n in ((.62,-1),(.821,1)):
        for ids in sections:
            m.face([P(outline[i][0],y,outline[i][1]) for i in ids],_FRAME,'body',(0,n,0))
    for i,(x,t) in enumerate(outline):
        X,T=outline[i-1]
        m.face([P(X,.62,T),P(x,.62,t),P(x,.821,t),P(X,.821,T)],
               '7a7b74' if i in (5,8,11,14) else '514e4b','body',(s*(t-T),0,s*(x-X)))
    m.rod(P(-.134,.599,.132),P(-.134,.843,.132),.041,'2c2e31',n=10)
    m.rod(P(-.134,.84,.132),P(-.134,.855,.132),.046,'87807a',n=8)
    m.rod(P(.003,.75,.175),P(.003,.87,.175),.024,BLACK)
    bend(m,[P(*k) for k in ((.003,.855,.178),(.003,.898,.178),(.053,.93,.211),
                             (.209,.93,.277),(.24,.892,.285),(.24,.79,.285))],
         .011,'776a55','body',6)


def socket(m,x,y,z,s,width,height,depth=.049):
    """A sprung socket with a bevel, a dark well, pilot and receiver."""
    P=lambda u,v,h:(x+s*u,y+v,z+s*h)
    relief(m,P,width,height,.044,depth,'656d73','343b42','body',segments=3)
    def pad(a,b,h):return P(a,b,depth+h)
    relief(m,pad,width*.842,height*.783,.038,.003,'24292d','a2acaf','body')
    for t in (-1,1):
        center=pad(t*width*.203,0,.004)
        r=min(width*.158,height*.277)
        turned(m,center,(0,0,s),[(0,r,'272f35'),(.003,r*.924,'b0b9be'),
               (.004,r*.76,'747d82'),(.005,r*.639,'20252a' if t==1 else '878d8d')],'body',16)
        if t<0:m.disc(pad(t*width*.203,0,.0115),(0,0,s),r*.317,'42464a')
        for j in (-1,1):
            m.disc(pad(width*t*.411,height*j*.35,.005),(0,0,s),.012,EDGE,n=6)
    m.box(*P(-.017,-.065,depth-.012),*P(.017,.064,depth+.006),'596166')


def coupler(m,length,s):
    z=length/2
    # Draft gear, hose manifold, locking head and machined socket.
    m.box(-.133,.632,(z-.86)*s,.133,.779,(z-.222)*s,_CAST)
    m.box(-.45,.664,(z-.64)*s,.45,.76,(z-.54)*s,_CAST)
    standard=m.profile.get('series') in ('loco','freight','coach')
    m.box(-.205,.584,(z-.355)*s,.205,.855,(z-(.215 if standard else .08))*s,_FRAME)
    if standard:
        _knuckle(m,z,s)
    else:
        socket(m,0,.718,(z-.097)*s,s,.414,.264,.081)
        m.box(-.16,.552,s*(z-.271),.16,.585,s*(z-.075),'292f34')
    for t in (-1,1):
        # Continuous hanging brake and control lines, unions and shutoffs.
        a=(t*.39,.71,(z-.59)*s)
        b=(t*.304,.115,(z-.38)*s)
        c=(t*.157,.641,(z-.263)*s)
        path=[]
        for j in range(11):
            f=j*.1
            path.append(tuple(x*(1-f)**2+2*y*f*(1-f)+w*f*f for x,y,w in zip(a,b,c)))
        bend(m,path,.036,'242526','body',7)
        ferrule='ba7249' if t==1 else EDGE
        for j in (0,8):
            m.rod(path[j],path[j+1],.045,ferrule,n=6)
        m.box(t*.361,.664,(z-.55)*s,t*.421,.742,(z-.484)*s,'494d50')
        m.rod((t*.39,.714,(z-.509)*s),(t*.485,.746,(z-.509)*s),.014,'b34333' if t==1 else 'b38c54')


def hose(m,stations,r,colour):
    """Interpolated flexible pipe with both strain reliefs and crimp rings.

    Fit the authored endpoints and lowest point. The monotone centreline also
    prevents a pressure hose from sagging below its original clearance.
    """
    from math import ceil,dist
    from .loft import rounded
    from .geometry import sub,unit
    counts=[max(3,min(7,ceil(dist(a,b)/.061))) for a,b in zip(stations,stations[1:])]
    path=rounded(stations,counts)
    bend(m,path,r,colour,'body',9)
    for j in (0,1):
        p=path[::-1] if j else path
        start=p[0]
        tangent=unit(sub(p[1],start))
        scale=min(1.,dist(p[1],start)/(2.83*r))
        if scale<.108:continue
        rim='aa8863' if j else '949b9f'
        rings=[(0.,1.38,'434a4e'),(.32,1.51,rim),(.58,1.51,rim),(.705,1.37,'585b5a'),
               (1.48,1.37,'72797c'),(1.57,1.29,'555759'),(1.76,1.29,'797e7f'),
               (1.81,1.11,'404043'),(2.53,1.016,'323336')]
        turned(m,start,tangent,[(a*r*scale,b*r,c) for a,b,c in rings],'body',9,False)
