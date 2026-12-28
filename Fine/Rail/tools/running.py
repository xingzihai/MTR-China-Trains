"""Rail bogies, wheel profiles, spring seats, electrical pickups and coupling equipment.

X is transverse, Z longitudinal. Wheelsets remain part of the pivoting bogie;
the visible railhead sits at y=.18 and x=±.75. Dimensions in blocks.
"""
from math import cos, sin, pi
from mesh import Mesh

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

def _wheel(m,s,z,h,r,freight):
    # Inboard flange, tapered root and polished running band. Sampling a
    # multiple of four prevents the bottom point from floating off the rail.
    # Clip the hidden crown at the underside of the car. A full-size driver
    # otherwise protrudes through the lowered floor at the crew entrance.
    def ring(x,radius,n=20):
        pts=m._ring((s*x,h,z),(s,0,0),radius,n)
        if h+radius<.969:return pts
        return [(x,min(y,.969),z+(w-z)*(.969-h)/(y-h) if y>.969 else w)
                for x,y,w in pts]
    prev=ring(.646,r+.034)
    m.face(prev[::-1],_CAST)
    for x,radius,shade in [(.678,r+.034,_FRAME),(.700,r,_GEAR),(.826,r,_ALLOY),
                           (.826,r-.045,'777f85')]:
        edge=ring(x,radius)
        _sleeve(m,prev,edge,shade)
        prev=edge
    m.face(prev,_CAST)
    # Recessed wheel centre, visible between the axlebox and the tire.
    m.face(ring(.828,r*.68,16),'51483f' if freight else '505b64')
    if r>.5:m.box(s*.639,.961,z-.539,s*.841,.969,z+.539,_CAST)
    m.box(.892*s,h-.120,z-.154,1.151*s,h+.145,z+.154,_FRAME)
    m.box(.953*s,h+.117,z-.168,1.182*s,h+.154,z+.168,'53606a')
    # Octagonal axlebox with a recessed circular cover and torque witness.
    a=m._ring((s*1.15,h,z),(s,0,0),.116,12)
    b=m._ring((s*1.211,h,z),(s,0,0),.104,12)
    _sleeve(m,a,b,_GEAR)
    m.face(b,'44494b' if freight else DARK)
    for j in range(3):
        t=j*2*pi/3
        _bolt(m,s,1.213,h+.066*sin(t),z+.066*cos(t))
    m.face([(s*1.215,h+u,z+v) for u,v in ((.007,.05),(.007,.103),(-.007,.103),(-.007,.05))],
           'edb84a',normal=(s,0,0))
    for d in (-1,1):
        # Primary resilient support and retaining collar.
        m.box(.985*s,h-.078,z+.159*d,1.134*s,h+.073,z+.275*d,_HOSE)
        m.box(.978*s,h-.091,z+.139*d,1.154*s,h-.061,z+.291*d,'75654f' if freight else '687884')

def _coil(m,s,y,z):
    """Visible half of the coil, kept in front of a recessed damper."""
    m.box(.985*s,y,z-.078,1.146*s,y+.219,z+.078,DARK)
    for k in range(3):
        prev=None
        for j in range(6):
            t=(j/5-.5)*pi
            height=y+.022+.070*k+.043*(j/5-.5)
            strip=[(s*(1.129+.095*cos(t)),height+u,z+.109*sin(t)) for u in (-.015,.015)]
            if prev:
                m.face((prev[0],strip[0],strip[1],prev[1]),'90979a',
                       normal=(s*cos(t-.31),0,sin(t-.31)))
            prev=strip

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
        prev=m._ring((s*1.007,h-.037,z),(0,1,0),.188,10)
        for y,r,c in ((.014,.229,_HOSE),(.069,.206,'323943'),(.123,.229,_HOSE),(.199,.191,'292e36')):
            rim=m._ring((s*1.007,h+y,z),(0,1,0),r,10)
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
    # A continuous ceramic core under three tapered porcelain skirts.
    prev=m._ring((x,y+.039,z),(0,1,0),.052,8)
    for j in range(3):
        h=y+.049+j*.042
        rim=m._ring((x,h,z),(0,1,0),.101,8)
        neck=m._ring((x,h+.027,z),(0,1,0),.052,8)
        _sleeve(m,prev,rim,'633d39')
        _sleeve(m,rim,neck,'a25c43')
        prev=neck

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
        m.box(.53*a,y-.025,z-1.23,.70*a,y+.042,z+1.23,_FRAME)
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

def coupler(m,length,s):
    z=length/2
    # Draft gear, hose manifold, locking head and machined socket.
    m.box(-.145,.626,(z-.86)*s,.145,.78,(z-.08)*s,_CAST)
    m.box(-.45,.664,(z-.64)*s,.45,.76,(z-.54)*s,_CAST)
    m.box(-.205,.584,(z-.3)*s,.205,.855,(z-.01)*s,_FRAME)
    m.box(-.095,.62,(z-.31)*s,.16,.812,(z-.007)*s,'302d2d')
    m.disc((.045,.714,(z-.004)*s),(0,0,s),.083,EDGE,n=10)
    m.disc((.045,.714,(z-.002)*s),(0,0,s),.061,BLACK,n=10)
    for t in (-1,1):
        for lift in (.628,.807):
            m.disc((.169*t,lift,(z-.006)*s),(0,0,s),.018,EDGE,n=6)
        # Continuous hanging line with embedded ends and an ID ferrule.
        a=(t*.39,.71,(z-.59)*s)
        b=(t*.304,.115,(z-.38)*s)
        c=(t*.157,.641,(z-.195)*s)
        prev=None
        ferrule='bf7247' if t==1 else EDGE
        for f in (0,.15,.39,.66,1):
            center=tuple(x*(1-f)**2+2*y*f*(1-f)+w*f*f for x,y,w in zip(a,b,c))
            axis=tuple((y-x)*(1-f)+(w-y)*f for x,y,w in zip(a,b,c))
            ring=m._ring(center,axis,.049 if f<=.15 else .044,6)
            if prev is not None:
                _sleeve(m,prev,ring,ferrule if f==.15 else _HOSE)
            prev=ring
