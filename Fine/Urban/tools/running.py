"""Underframe equipment, wheelsets and current collectors."""
from mesh import Mesh

DARK='242932'
STEEL='596572'
EDGE='9da6ab'
BLACK='171c24'

def bogie(atlas,kind):
    m=Mesh(atlas)
    loco=kind in ('co_co','bo_bo')
    express=kind=='emu'
    r=.545 if loco else (.385 if express else .395)
    axles=[-2.15,0,2.15] if loco else ([-1.24,1.24] if express else [-1.18,1.18])
    if kind=='bo_bo': axles=[-1.4,1.4]
    if kind=='wagon': axles=[-.915,.915]
    if kind=='intercity': axles=[-1.32,1.32]
    if kind=='linear':
        axles=[-.985,.985]
        r=.337
    h=.18+r
    a=axles[-1]+.39
    m.box(-.83,h-.03,-a+.15,.83,h+.24,a-.15,DARK)
    for z in axles:
        m.rod((-1.06,h,z),(1.06,h,z),.12,STEEL)
        for s in [-1,1]:
            m.rod((s*.64,h,z),(s*.82,h,z),r,'818991',n=16)
            m.disc((s*.825,h,z),(s,0,0),r-.04,DARK,n=16)
            m.rod((s*.83,h,z),(s*.86,h,z),r*.71,'444e59',n=12)
            m.rod((s*.62,h,z),(s*.66,h,z),r+.034,'525862',n=16)
            m.box(.94*s,h-.14,z-.195,1.18*s,h+.16,z+.195,'3c4550')
            m.rod((s*1.18,h,z),(s*1.22,h,z),.12,STEEL)
            m.disc((s*1.222,h,z),(s,0,0),.072,'323940',n=8)
            for d in [-1,1]:
                for k in range(3):
                    m.box(s*.965,h-.062+.086*k,z+d*.22,s*1.14,h-.012+.086*k,z+d*.36,'68727c')
    for s in [-1,1]:
        m.box(s*.9,h+.065,-a,s*1.155,h+.277,a,'303640')
        m.box(s*1.155,h+.16,-a,s*1.17,h+.215,a,STEEL)
        for z in ([-1.05,1.05] if kind=='co_co' else [0]):
            m.box(s*.78,h-.055,z-.475,s*1.15,h+.085,z+.475,DARK)
            for t in range(4):
                m.box(s*.84,h+.04+t*.073,z-.25,s*1.185,h+.093+t*.073,z+.25,BLACK)
            m.rod((s*1.196,h+.04,z-.36),(s*1.196,h+.27,z+.32),.042,'7d8891',n=6)
        for d in [-1,1]:
            m.box(s*.69,h-.12,d*(a-.04),s*.93,h+.13,d*(a+.16),DARK)
        if kind in ('third','linear'):
            m.box(1.125*s,.32,-.48,1.256*s,.591,.48,'50575d')
            m.box(1.225*s,.394,-.33,1.358*s,.545,.33,'ded158')
            m.box(1.242*s,.357,-.453,1.358*s,.397,.453,'3a3934')
    return m

# Reuse the same UV tiles as the bogie frames and wheel tread.
_FRAME='4c5963@metal'
_ALLOY='8f9899@metal'
_CAST='323943@metal'
_HOSE='1c2025@rubber'

def _sleeve(m,a,b,col):
    """Join rings wound with their axis. Ends seat in adjacent parts."""
    for i in range(len(a)):
        m.face((a[i-1],a[i],b[i],b[i-1]),col)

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
             (.873,.040,.037,.023),(.941,.086,.033,.021),(.983,.157,.026,.018))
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
        m.rod((a*.24,foot[1],foot[2]),(a*.13,kn[1],kn[2]),.045,_CAST,n=6)
        m.rod((a*.13,kn[1],kn[2]),(a*.39,top[1],top[2]),.029,_FRAME,n=6)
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
