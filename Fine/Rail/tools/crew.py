"""Functional crew entrances and engine-room lining for China Rail locomotives.

Positive Z faces the front cab. The locomotive desk, windshield and main shell
are built separately. A dual-section locomotive exposes one working cab per
section. A single locomotive has two independent boarding areas.
"""
from math import pi,cos,sin
from aperture import split
from coaches import side

STEEL='a7acb0@metal'
MAT='4a5661@rubber'
LINER='d1d8d7'
DARK='202831'
TRIM='68737a'

# Rail-height breaks in exterior paint, matched to each engine shell.
LIVERY={
 'hxd3d':[(1.31,'48494e'),(1.53,'505157'),(1.56,'292d33'),(1.63,'a41825')],
 'ss8':[(1.615,'1e4181'),(1.88,None),(2.016,'1e4181'),(2.17,None),(2.64,'fcf4df')],
 'ss9g':[(1.30,'8e1e31'),(1.825,'dc303c')],
 'ss4g':[(1.315,'163e75'),(1.722,'2667a9'),(1.813,None),(2.0,'2667a9')],
 'hxd1c':[(1.56,None),(2.08,'eef0ed')],
 'df4b':[(1.205,'333942'),(1.408,'52d7ae'),(2.14,None),(2.29,'52d7ae')],
 'df4d':[(1.205,'333942'),(1.408,'8f1827'),(2.29,None),(3.6,'fceaba')],
 'df8b':[(1.34,'333942'),(1.495,None),(1.566,'f4eac9'),(2.26,None),
         (2.33,'f4eac9'),(2.37,None),(3.6,'f4eac9')],
 'df11':[(1.52,None),(1.59,'f4e6be'),(2.33,None),(2.42,'f4e6be'),
         (2.49,None),(3.53,'f4e6be')],
 'df11g':[(1.48,'343940')],
}
CEILING={'hxd3d':3.576,'hxd2':3.575,'hxd3c':3.575,'hxd3':3.575,
         'ss8':3.57,'ss9g':3.57,'ss4g':3.57,
         'df4b':3.626,'df4d':3.626,'df8b':3.626,'df11':3.49,'df11g':3.49}

def _pierce(m,centres):
    """Slice both skins, wall strips and UV-decorated faces at each threshold."""
    v=[None]+list(m.v)
    uv=[None]+list(m.vt)
    cutters=[(z-.455,z+.455,[(1,0,-z+.455),(-1,0,z+.455),(0,1,-.998),(0,-1,3.025)]) for z in centres]
    for g,triangles in list(m.groups.items()):
        if g.startswith(('hit_floor_cab','hit_floor_crew')):
            del m.groups[g]
            continue
        if g.startswith(('hit_','ref_')):continue
        new=m.groups[g]=[]
        for tri in triangles:
            (a,i,_),(b,j,_),(c,k,_)=tri
            pa,pb,pc=v[a],v[b],v[c]
            if (max(pa[1],pb[1],pc[1])<.998 or min(pa[1],pb[1],pc[1])>3.025
                 or max(abs(pa[0]),abs(pb[0]),abs(pc[0]))<1.04):
                new.append(tri)
                continue
            low=min(pa[2],pb[2],pc[2])
            high=max(pa[2],pb[2],pc[2])
            clip=None
            for l,r,edges in cutters:
                if high<l or low>r:continue
                if clip is None:
                    clip=[[(p[2],p[1],p[0],*uv[t]) for p,t in ((pa,i),(pb,j),(pc,k))]]
                clip=[out for poly in clip for out in split(poly,edges)[0] if len(out)>=3]
            if clip is None:
                new.append(tri)
            else:
                for poly in clip:
                    m.face([(x,y,z) for z,y,x,u,w in poly],None,g,uv=[p[3:] for p in poly])
        if not new:del m.groups[g]

def _entrance(m,key,z,s,d,paint):
    """Fully glazed leaf with a recessed metal bezel and a cab-side latch."""
    zz=z*d
    idx=('left_' if s<0 else 'right_')+str(int(d<0))
    g='door_'+idx
    glass='pane_'+idx
    from detail import information
    information.crew(m,g,s,zz,d)
    # Plug away from the body, then retract toward the engine room.
    m.doors[g]=(s*1.68,d*16.5)
    def box(x,a,h,X,b,H,c,group=g):
        m.box(s*x,h,zz+d*a,s*X,H,zz+d*b,c,group)
    def rod(x,z,h,X,Z,H,r,c,group=g,n=7):
        m.rod((x*s,h,zz+d*z),(X*s,H,zz+d*Z),r,c,group,n)
    # Fixed jambs. Handles and folded steps remain inside the vehicle envelope.
    for t in (-1,1):
        box(1.304,t*.44,.998,1.438,t*.465,3.026,DARK,'body')
        box(1.305,t*.465,1.005,1.328,t*.482,3.037,TRIM,'interior')
        box(1.433,t*.455,1.022,1.441,t*.465,3.014,STEEL,'body')
    box(1.302,-.464,3.012,1.436,.464,3.04,DARK,'body')
    box(1.292,-.478,.966,1.47,.478,1.003,STEEL,'body')
    for j in range(5):
        box(1.36+.021*j,-.411,1.003,1.368+.021*j,.411,1.007,DARK,'body')
    if key not in ('ss8','ss4g','ss9g','hxd1c','df4b','df4d','df8b'):
        for t in (-1,1):
            box(1.33,t*.334,.416,1.39,t*.363,.973,DARK,'body')
        for j in range(3):
            y=.404+.19*j
            box(1.355,-.373,y,1.462,.373,y+.036,TRIM,'body')
            box(1.449,-.357,y+.021,1.465,.357,y+.038,STEEL,'body')
    rod(1.481,.507,1.20,1.481,.507,2.20,.0165,STEEL,'body')
    for y in (1.20,2.20):rod(1.418,.507,y,1.481,.507,y,.017,STEEL,'body')
    # Visible slab, leaving a real rectangular recess for the drop-light.
    low,high=2.018,2.924
    for a,b,h,H in [(-.44,.44,1.01,low),(-.44,.44,high,3.01),(-.44,-.294,low,high),(.294,.44,low,high)]:
        box(1.365,a,h,1.427,b,H,paint)
        box(1.359,a,h,1.364,b,H,LINER)
    # Follow the real stripes instead of blanking them at a moving seam.
    lo=1.01
    for stop,col in LIVERY.get(key,[]):
        hi=min(stop,3.01)
        if col:
            for a,b,h,H in [(-.44,.44,lo,min(low,hi)),(-.44,.44,max(high,lo),hi),
                            (-.44,-.294,max(lo,low),min(hi,high)),(.294,.44,max(lo,low),min(hi,high))]:
                if H>h:m.face(side(s,zz+d*(a+b)/2,(h+H)/2,b-a,H-h,1.428),col,g)
        lo=hi
    def ring(x,w,h,r):
        pts=[]
        for j,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for q in range(5):
                t=(j+q/4)*pi*.5
                pts.append((s*x,(low+high)*.5+(h-r)*b+r*sin(t),zz+(w-r)*a+r*cos(t)))
        return pts
    outer=ring(1.429,.310,.469,.006)
    for x,w,h,r,col,face in [
        (1.439,.298,.457,.072,TRIM,s),(1.434,.286,.442,.082,'a9b6b8',s),
        (1.419,.266,.419,.066,DARK,s),(1.372,.266,.419,.066,'253842',0),
        (1.354,.286,.441,.08,TRIM,-s),(1.356,.306,.467,.005,LINER,-s)]:
        inner=ring(x,w,h,r)
        for j,p in enumerate(inner):
            normal=(face,0,0) if face else (0,2.47-p[1],zz-p[2])
            m.face([outer[j-1],outer[j],inner[j],inner[j-1]],col,g,normal)
        outer=inner
    for x,col,face in [(1.414,'24506b7d',s),(1.376,'729aaa36',-s)]:
        m.face(ring(x,.266,.419,.066),col,glass,(face,0,0))
    box(1.367,-.266,2.637,1.419,.266,2.659,TRIM)
    # Interior pull bar, striker, key cylinder and reflective bottom sill.
    box(1.428,.151,1.742,1.438,.36,1.872,DARK)
    rod(1.442,.30,1.82,1.467,.30,1.82,.038,STEEL)
    rod(1.465,.30,1.82,1.465,.155,1.82,.019,STEEL)
    rod(1.439,.299,1.768,1.443,.299,1.768,.014,'858b88')
    box(1.428,-.376,1.055,1.431,.376,1.074,'efce79')
    for a in (-.253,.253):
        rod(1.319,a,1.87,1.359,a,1.87,.018,STEEL)
    rod(1.319,-.254,1.87,1.319,.254,1.87,.019,STEEL)
    box(1.35,-.397,1.037,1.358,.397,1.25,'72818b')
    for j in range(4):
        box(1.347,-.342,1.06+.047*j,1.35,.342,1.071+.047*j,STEEL)
    # MTR's raw X doorway bounds and rendered X are opposite at zero yaw.
    box(1.04,-.444,1,1.51,.444,1,'ffffff','hit_door_'+idx)
    m.face([(-s*1.04,.998,zz-.444),(-s*1.041,.998,zz-.444),
            (-s*1.04,.999,zz-.443)],'454a54','ref_'+idx)

def _room(m,key,z,x,door,d):
    rear=door-.66
    forward=z+.28
    ceiling=CEILING.get(key,3.54)
    def box(x,y,a,X,Y,b,c,g='interior'):
        m.box(d*x,y,d*a,d*X,Y,d*b,c,g)
    box(-1.238,1,door-.64,1.238,1,z-.27,'ffffff','hit_floor_cab'+str(1 if d==1 else 2))
    box(-1.365,.95,rear-.01,1.365,1,forward,MAT)
    for side in (-1,1):
        box(side*1.31,1.001,door-.432,side*1.333,1.004,door+.432,'ffc84d')
        for j in range(3):
            box(side*(1.154+j*.046),1.001,door-.412,side*(1.171+j*.046),1.005,door+.412,TRIM)
    if key not in CEILING:
        box(-1.361,ceiling,rear,1.361,ceiling+.03,z+.22,'d4dbd9')
        for s in (-1,1):
            box(s*.556,ceiling-.027,rear+.133,s*.718,ceiling,z-.15,TRIM)
            box(s*.567,ceiling-.03,rear+.151,s*.707,ceiling-.026,z-.17,'fff2cc','light')
    # Engine-side acoustic bulkhead. A sealed service hatch is not a gangway.
    box(-1.37,1,rear-.035,1.37,ceiling,rear,LINER)
    box(-.393,1,rear,.393,3.106,rear+.017,'48595d')
    box(-.371,1.018,rear+.017,.371,3.084,rear+.036,'a9b9b8')
    box(-.319,2.182,rear+.036,.319,2.977,rear+.049,DARK)
    box(-.287,2.211,rear+.049,.287,2.947,rear+.053,'354957')
    for h in (1.12,1.157,1.194,1.231):box(-.306,h,rear+.036,.306,h+.014,rear+.044,TRIM)
    box(.105,1.89,rear+.036,.291,1.928,rear+.092,STEEL)
    for s in (-1,1):
        box(s*.536,1.45,rear,s*1.179,2.986,rear+.032,'798689')
        box(s*.567,1.477,rear+.032,s*1.145,2.952,rear+.048,'acb9b9')
        for h in (1.629,2.795):
            for j in range(3):box(s*.629,h+j*.037,rear+.048,s*1.077,h+j*.037+.024,rear+.058,TRIM)
        box(s*.632,2.031,rear+.048,s*1.092,2.55,rear+.06,'39444c')
        for i in range(6):
            for j in range(2):
                a=.651+.072*i
                b=2.078+.217*j
                box(s*a,b,rear+.06,s*(a+.054),b+.178,rear+.077,'bac3bf')
                box(s*(a+.008),b+.038,rear+.077,s*(a+.046),b+.102,rear+.092,'aa402e' if i==0 else DARK)
    from bulkhead import fittings
    fittings(m,key,rear,d)

def mount(m,key,z,x,doorZ,paint,double):
    """Cut the complete existing shell, then add the independent crew rooms."""
    assert z-doorZ>=1.24,(key,z,doorZ)
    ends=(1,) if double else (1,-1)
    _pierce(m,[doorZ*d for d in ends])
    for d in ends:
        _room(m,key,z,x,doorZ,d)
        for s in (-1,1):_entrance(m,key,doorZ,s,d,paint)
