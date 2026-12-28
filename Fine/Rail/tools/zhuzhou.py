"""Zhuzhou electrics. HXD1 is one half of a permanently coupled freight pair."""
from math import sin, cos, pi
from running import panto, coupler
from hxd import clipped, wall_label, side_plate

MODELS = {'hxd1d': (22.446, 6.30), 'hxd1': (17.62, 4.50)}
RED, BLUE, WHITE = 'c8212d', '1b5d9a', 'eef0ed'
BLACK, SLATE, STEEL, BRIGHT = '161d26', '363f4c', '646f7b', 'bec8cb'
GLASS, SUN = '1e3444', '425e73'
SILL = '4b515e'

# Horizontal sections from bottom to crown. Distances measured back from coupler.
# Each row supplies the front, the two edges of the ribbon, and the side wall.
# The last three colours apply from this row to the next row above it.
PASSENGER = [
    (1.18,.69,1.01,.17,.38,.71, SILL,SILL,SILL),
    (1.49,.56,1.04,.15,.37,.69, '9c1d2a',RED,RED),
    (1.68,.51,1.06,.14,.36,.68, WHITE,WHITE,RED),
    (1.74,.51,1.06,.14,.36,.68, SLATE,WHITE,RED),
    (2.22,.56,1.06,.14,.36,.68, RED,WHITE,RED),
    (2.53,.69,1.06,.14,.36,.68, RED,WHITE,RED),
    (3.58,1.37,1.04,.15,.39,.74, RED,WHITE,WHITE),
    (3.78,1.54,1.00,.16,.41,.75, RED,WHITE,WHITE),
    (3.99,1.79,.92,.16,.37,.69, RED,WHITE,WHITE),
    (4.10,2.05,.82,.12,.32,.60, WHITE,WHITE,WHITE),
]
FREIGHT = [
    (1.18,.56,1.09,.10,.26,.47, SILL,SILL,SILL),
    (1.52,.49,1.09,.10,.26,.47, 'd8dede',BLUE,BLUE),
    (2.20,.49,1.09,.10,.26,.47, SILL,BLUE,BLUE),
    (2.60,.54,1.09,.10,.26,.47, SILL,BLUE,BLUE),
    (3.58,1.02,1.08,.10,.26,.47, SILL,'3e83b9','3e83b9'),
    (3.78,1.12,1.04,.10,.26,.47, SILL,'3e83b9','3e83b9'),
    (3.99,1.22,.98,.09,.21,.40, SILL,'3e83b9','3e83b9'),
    (4.10,1.28,.89,.06,.17,.34, STEEL,STEEL,STEEL),
]
WIDTH = {3.78:1.34, 3.99:1.16, 4.10:1.014}


# The same body builder lofts the three different Zhuzhou section tables.
# Coordinates on a cab are absolute, measured from the centre of its section.
from aperture import planes, split
METAL='a7acb0@metal'
PAD='282828@leather'
LINER='434f5b'
I='interior'

def desk(key):
    return {'hxd1d':(9.413,.48,7.863,RED),'hxd1':(7.13,.48,5.72,BLUE)}[key]


def _round(x,y,X,Y,r,n=4):
    pts=[]
    for k,(u,v) in enumerate([(X-r,Y-r),(x+r,Y-r),(x+r,y+r),(X-r,y+r)]):
        for j in range(n+1):
            a=(k+j/n)*pi/2
            pts.append((u+r*cos(a),v+r*sin(a)))
    return pts


def _sections(rows,c):
    # Interpolate ordinates in height, damping the tangents at inflections.
    # The canted windscreen plane has its own straight generator.
    data=[]
    for p in rows:
        if c:
            h,a,b,w,r=p[:5]
            data.append([h,a,b,w,.293*r,.674*r,r])
        else:
            data.append([*p[:3],WIDTH.get(p[0],1.42),*p[3:6]])
    def slope(i,j):
        a,b=data[i],data[i+1]
        return (b[j]-a[j])/(b[0]-a[0])
    def tangent(i,j):
        if i==0:return slope(0,j)
        if i==len(data)-1:return slope(i-1,j)
        a,b=slope(i-1,j),slope(i,j)
        return 0 if a*b<=0 else 2*a*b/(a+b)
    for i,(p,q) in enumerate(zip(data,data[1:])):
        h=q[0]-p[0]
        count=1 if h<.09 else 2
        if 2.51<p[0]<3.53 and q[0]>3.5:count=1
        for k in range(count):
            t=k/count
            xy=[p[0]+h*t]
            for j in range(1,7):
                damping=(1-t)*t*h
                m=tangent(i,j)*(1-t)-t*tangent(i+1,j)
                # Leave planar mounting lands for the roof intake louvres.
                if j==3 and p[0]>=3.54:xy.append(p[j]+(q[j]-p[j])*t)
                else:xy.append(p[j]+(q[j]-p[j])*t*t*(3-2*t)+damping*m)
            yield (xy,rows[i])
    yield (data[-1],rows[-1])


def _outline(key):
    # Keep all apertures in the flat portion of their respective formers.
    return {
        'hxd1d':((.061,2.426,.990,3.514),(8.555,2.516,9.142,3.344)),
        'hxd1': ((.060,2.413,.993,3.514),(6.399,2.501,7.070,3.365)),
        'hxd1c':((.063,2.427,1.018,3.483),(8.786,2.505,9.628,3.388))
    }[key]


def _panels(m,key,end,rows):
    c=key=='hxd1c'
    half=key=='hxd1'
    dense=list(_sections(rows,c))
    front,side_window=_outline(key)
    # Cut the structural skin just inside the rubber beading. Its mitred
    # corners are fully tucked under the subsequent rounded window reveal.
    def edges(bounds):
        x,y,X,Y=bounds
        return planes(clipped(x+.006,y+.006,X-.006,Y-.006,.020))
    corners=edges(front),edges(side_window)
    def ring(p,s,d):
        y,a,f,w,u,v,h=p
        if d<0 and half:return [(0,y,.38-end),(s*w,y,.38-end)]
        # Piecewise quarter-ellipses through the original four ribbon edges.
        xx=(0,.725,.96,1.) if c else (0,.61,.91,1.)
        z=(0,u,v,h)
        dx=(xx[1],xx[2]/2,(1-xx[1])/2,0.)
        dz=(0.,v/2,(h-u)/2,h-v)
        pts=[(0,y,d*(end-a))]
        def interp(q,v):
            return q[j]+(q[j+1]-q[j])*t*t*(3-2*t)+t*(1-t)*(v[j]*(1-t)-v[j+1]*t)
        for j in range(3):
            for t in (0,.33333333333,.66666666667):
                pts.append((s*(f+(w-f)*interp(xx,dx)),y,d*(end-a-interp(z,dz))))
        pts.append((s*w,y,d*(end-a-h)))
        return pts
    def skin(pts,col,s,d,zone):
        # x/y for the cab face and z/y for its side. Preserve the true slope
        # by clipping all three coordinates along each edge of a section.
        no=(0,0,d) if zone==0 else (s,0,0) if zone==1 else (s,0,d)
        pieces=[pts]
        if zone!=2 and (d>0 or not half) and pts[0][1]<3.55 and pts[-1][1]>2.385:
            tr=(lambda p:(s*p[0],p[1],d*p[2])) if not zone else (lambda p:(d*p[2],p[1],s*p[0]))
            local=[tr(p) for p in pts]
            out,_=split(local,corners[zone])
            pieces=[[tr(p) if not zone else (s*p[2],p[1],d*p[0]) for p in poly] for poly in out]
        for p in pieces:
            m.face(p,col,normal=no)
            if (d<0 and half) or (zone==0 and max(q[1] for q in p)<2.04):continue
            if lower[0]>=3.83:continue
            # Recessed side liner, broad swept A-pillar and neutral inner mask.
            # These panels are deliberately offset rather than sharing normals.
            if zone==0: inner=[(x,y,z-.062*d) for x,y,z in p]
            elif zone==1:inner=[(x-.062*s,y,z) for x,y,z in p]
            else:
                inner=[]
                for x,y,z in p:
                    row=upper if y>lower[0]+1e-6 else lower
                    t=(abs(x)-row[2])/(row[3]-row[2])
                    inner.append((x-.062*s*t,y,z-.062*d*(1-t)))
            wall='b3c0ca' if zone==1 and p[0][1]<3.56 else LINER
            m.face(inner,wall,I,tuple(-x for x in no))
    for s in (-1,1):
        for (lower,paint),(upper,_) in zip(dense,dense[1:]):
            for d in (1,-1):
                a,b=ring(lower,s,d),ring(upper,s,d)
                for i in range(len(a)-1):
                    segment=(i-1)//3+1 if i else 0
                    if d<0 and half:col=SILL if lower[0]<1.52 else BLUE
                    elif c:col=paint[5] if not i or paint[5]!=DARK_BLUE else '195397'
                    elif key=='hxd1d' and segment==1 and lower[0]>=2.22:col=RED
                    else:col=paint[6+min(2,max(0,segment-1))]
                    skin([a[i],a[i+1],b[i+1],b[i]],col,s,d,2 if i else 0)
                if c:
                    col='195397' if paint[5]==DARK_BLUE else paint[5]
                    skin([a[-1],(s*lower[3],lower[0],d*5.7),
                          (s*upper[3],upper[0],d*5.7),b[-1]],col,s,d,1)
                else:
                    mid=-end+3.2 if half else 0
                    skin([a[-1],(s*lower[3],lower[0],mid),
                          (s*upper[3],upper[0],mid),b[-1]],paint[8],s,d,1)
            if c:
                m.face([(s*r[3],r[0],z) for r,z in
                        [(lower,-5.7),(lower,5.7),(upper,5.7),(upper,-5.7)]],paint[6],normal=(s,0,0))
        crown=dense[-1][0]
        m.face(ring(crown,s,1)+ring(crown,s,-1)[::-1],'9fa7ac',normal=(0,1,0))
        sill=dense[0][0]
        arc=ring(sill,s,1)+ring(sill,s,-1)[::-1]
        deck=[(x,.951,z) for x,y,z in arc]
        m.face(deck,SLATE,normal=(0,-1,0))
        for a,b,g,h in zip(arc,arc[1:],deck,deck[1:]):
            m.face([a,b,h,g],SILL,normal=(s,0,1 if a[2]>0 else -1))
    return dense

DARK_BLUE='102e53'

def hull(m,passenger,end):
    return _panels(m,'hxd1d' if passenger else 'hxd1',end,PASSENGER if passenger else FREIGHT)


def _surface(dense,end,d):
    def v(x,y,r=0):
        for (a,_),(b,_) in zip(dense,dense[1:]):
            if y<=b[0]:
                return x,y,d*(end-a[1]-(b[1]-a[1])*(y-a[0])/(b[0]-a[0])+r)
        raise ValueError(y)
    return v


def _glazing(m,bounds,p,normal,front):
    # A soft neoprene exterior lip, stainless insert, ceramic edge mask,
    # recessed glazing, inner return and a separate window surround.
    x,y,X,Y=bounds
    def rect(dr):
        pts=_round(x-dr,y-dr,X+dr,Y+dr,.061+.46*dr,4 if front else 3)
        return pts
    def strip(a,b,g,ink,n):
        for i in range(len(a)):
            m.face([a[i-1],a[i],b[i],b[i-1]],ink,g,n)
    prev=None
    for dr,depth,col in [(.038,.006,BLACK),(.024,.017,'161e26'),
                         (.018,.018,STEEL),(.011,.017,BLACK),
                         (.0,.006,'192531'),(-.022,.005,'202d35')]:
        edge=[p(u,h,depth) for u,h in rect(dr)]
        if prev:strip(prev,edge,'body',col,normal)
        prev=edge
    reverse=tuple(-x for x in normal)
    for dr,depth,col in [(-.023,-.049,'21303c'),(-.011,-.069,'141d25'),
                         (.007,-.078,'353e4b'),(.036,-.066,LINER)]:
        edge=[p(u,h,depth) for u,h in rect(dr)]
        strip(prev,edge,I,col,reverse)
        prev=edge
    pane=rect(-.021)
    # The inner face is slightly less opaque so station signs remain legible.
    m.face([p(u,h,.004) for u,h in pane],'24435859','glass',normal)
    m.face([p(u,h,-.006) for u,h in pane],'799db528','glass',reverse)
    mask=[q for q in pane if q[1]>Y-.107]+[(x+.021,Y-.132),(X-.021,Y-.132)]
    m.face([p(u,h,.010) for u,h in mask],'152c4062','glass',normal)


def _side_pane(m,key,s,d):
    x,y,X,Y=_outline(key)[1]
    def p(u,h,r):return (s*(1.42+r),h,d*u)
    _glazing(m,(x,y,X,Y),p,(s,0,0),False)
    z=x+(X-x)*.425
    for a,b,w,c in [(-.066,.027,.017,BLACK),(.027,.030,.009,METAL)]:
        m.box((1.42+a)*s,y+.011,d*(z-w),(1.42+b)*s,Y-.019,d*(z+w),c)
    m.box(1.421*s,Y+.04,d*(x-.06),1.472*s,Y+.065,d*(X+.04),SLATE)
    m.box(1.366*s,y-.032,d*(x-.025),1.31*s,y-.010,d*(X+.022),METAL,I)
    # Sliding lock and interior release.
    m.box(1.352*s,y+.098,d*(z-.04),1.319*s,y+.17,d*(z+.018),STEEL,I)
    m.box(1.320*s,y+.126,d*(z-.093),1.304*s,y+.158,d*(z+.008),BLACK,I)


def _windshield(m,key,v,d,s):
    x,y,X,Y=_outline(key)[0]
    def at(u,h,r):return v(s*u,h,r)
    _glazing(m,(x,y,X,Y),at,(0,0,d),True)
    # Parked dual-link blade with independent pivot caps, spring and adapter.
    for shift in (0,.053):
        a=at(.876-shift,y-.039,.064)
        b=at(.744-shift,y+.409,.098)
        c=at(.716-shift,y+.508,.111)
        m.rod(a,b,.012,BLACK,n=6)
        m.rod(b,c,.010,SLATE,n=6)
        m.rod(at(.876-shift,y-.039,-.013),a,.027,SLATE,n=7)
        m.disc(at(.876-shift,y-.039,.069),(0,0,d),.016,METAL,n=7)
    m.rod(at(.693,y+.500,.082),at(.693,y+.500,.122),.025,BLACK,n=6)
    for dep,c,r in [(.073,BLACK,.011),(.094,'272e35',.014)]:
        m.rod(at(.656,y+.121,dep),at(.734,Y-.110,dep),r,c,n=6)
    m.rod(at(.693,y+.49,.118),at(.714,y+.704,.102),.008,STEEL,n=5)
    # Shade roller, lower heated glass channel and miniature defogging jets.
    m.box(*at(.080,Y+.019,-.083),*at(.952,Y+.099,-.024),SLATE,I)
    m.rod(at(.097,Y+.036,-.104),at(.932,Y+.036,-.104),.027,LINER,I,8)
    m.box(*at(.064,y-.024,-.102),*at(.987,y-.011,-.061),'202d37',I)
    for j in range(8):
        w=.216+.068*j
        m.box(*at(w,y-.012,-.094),*at(w+.047,y-.007,-.079),STEEL,I)


def _liner(m,key,v,d,end):
    pos,_,door,_=desk(key) if key!='hxd1c' else (9.585,.48,8.011,'')
    # Underneath the windshield is a receding anti-glare shroud. The lower
    # edge is beyond the operating desk; nothing intrudes on the crew aisle.
    stop=pos+.292
    y=_outline(key)[0][1]-.025
    for s in (-1,1):
        a=[(s*x,2.07,stop*d) for x in (0,.978)]
        b=[v(s*x,y,-.097) for x in (0,.978)]
        m.face(a+b[::-1],PAD,I,(0,1,0))
        m.face([a[0],a[1],(s*.978,1.0,d*stop),(0,1.,d*stop)],LINER,I,(0,0,-d))
        m.face([a[1],b[1],v(s*.978,1.01,-.13),(s*.978,1.0,d*stop)],LINER,I,(s,0,0))
        m.rod(v(s*1.009,y+.008,-.072),v(s*1.009,3.47,-.094),.036,LINER,I,8)
        # Deep sill kickplate meets the crew floor. The central door pass
        # removes its middle together with the cabin skin and inner lining.
        m.face([(s*1.358,h,t*d) for h,t in [(1,door-.64),(1,stop),
                (1.18,stop),(1.18,door-.64)]],SLATE,I,(-s,0,0))
        # A-pillar grab handle. Bent returns close the gap to the liner.
        Z=d*(stop-.076)
        m.rod((s*1.278,1.646,Z),(s*1.278,2.001,Z),.016,METAL,I,6)
        for H in (1.648,1.999):
            m.rod((s*1.273,H,Z),(s*1.361,H,Z),.016,STEEL,I,6)
    m.box(-1.29,3.621,d*(door-.64),1.29,3.696,d*(end-1.62),'b0bac5',I)
    m.rod(v(0,2.44,-.082),v(0,3.52,-.082),.044,LINER,I,9)


def _rim(m,x,y,d,z,r):
    # Stepped turned-aluminium reflector seat, inset dark lens gasket.
    def ring(scale,off):
        return [(x+scale*r*cos(i*pi/8),y+scale*r*sin(i*pi/8),z+d*off) for i in range(16)]
    prev=ring(1.,-.011)
    for scale,off,c in [(1.,.003,STEEL),(.95,.009,METAL),(.89,.009,METAL),(.855,.003,BLACK)]:
        edge=ring(scale,off)
        for i in range(len(edge)):
            m.face([prev[i-1],prev[i],edge[i],edge[i-1]],c,normal=(cos(i*pi/8),sin(i*pi/8),d))
        prev=edge

def access(m, passenger, end, s, d):
    # Coordinate u increases towards the cab, with the nose tip at zero.
    def z(u): return d*(end+u)
    def plate(x,points,col):
        side_plate(m,s,x,[(z(u),y) for u,y in points],col)
    paint,ink = (RED,WHITE) if passenger else (BLUE,'e34d58')
    number = 'HXD1D 0133' if passenger else 'HXD1 0151'
    depot = '沪局沪段' if passenger else '太局湖段'
    aft = -3.75 if passenger else -3.48
    # The pack adds a functional, separately animated crew door at this bay.
    for u in (aft+.083,aft+.662):
        m.box(s*1.30,.428,z(u),s*1.376,.975,z(u+.03),SLATE)
    for i in range(3):
        y=.447+i*.215
        m.box(s*1.292,y,z(aft+.054),s*1.462,y+.049,z(aft+.732),STEEL)
        plate(1.464,[(aft+.06,y+.01),(aft+.72,y+.01),(aft+.72,y+.031),(aft+.06,y+.031)],BRIGHT)
    u=aft+1.035
    _side_pane(m,'hxd1d' if passenger else 'hxd1',s,d)
    wall_label(m,s,z(u+.398),2.302,1.096,.151,number,ink,paint,'din',1.427)
    wall_label(m,s,z(u+.398),2.052,.752,.189,depot,ink,paint,'serif',1.427)
    if passenger:
        wall_label(m,s,z(u+.398),1.781,.516,.103,'定员 2 人',WHITE,paint,'regular',1.427)
        wall_label(m,s,z(u+1.087),1.634,.092,.161,'Ⅰ' if d>0 else 'Ⅱ',WHITE,paint,x=1.427)
    else:
        m.rod((s*1.47,1.795,z(-1.18)),(s*1.47,2.64,z(-1.18)),.023,BLACK,n=6)
        for y in (1.80,2.635):
            m.box(s*1.42,y-.026,z(-1.203),s*1.491,y+.026,z(-1.156),STEEL)


def side(m,passenger,end,s):
    if passenger:
        center,ink,bg = 0,WHITE,RED
        serial = '1D0133'
    else:
        center,ink,bg = -1.6,'c33243',WHITE
        serial = '10151'
        side_plate(m,s,1.424,[(-7.33,1.52),(4.10,1.52),(3.17,3.58),(-6.4,3.58)],WHITE)
        m.box(s*1.42,1.59,-7.3,s*1.458,2.26,-7.254,STEEL)
    # Separate capital and subscript marks to keep the small HX lettering.
    wall_label(m,s,center+1.278*s,2.076,2.89,.967,'和 谐',ink,bg,'serif',1.429)
    wall_label(m,s,center-.423*s,2.075,.412,.317,'HX',ink,bg,'serif',1.43)
    wall_label(m,s,center-.71*s,2.068,.134,.171,'D',ink,bg,'serif',1.43)
    wall_label(m,s,center-1.831*s,2.076,2.043,.536,serial,ink,bg,'serif',1.43)
    for d in (-1,1):
        for i in range(4):
            z=d*(.99+i*1.89)
            m.box(s*1.42,1.202,z-.047,s*1.447,1.336,z+.047,'434853')
            side_plate(m,s,1.45,[(z-.015,1.238),(z+.015,1.238),(z+.015,1.315),(z-.015,1.315)],BRIGHT)
        z=d*(3.09 if passenger else 2.27)
        m.box(s*1.42,1.599,z-.15,s*1.47,1.723,z+.15,SLATE)
        m.box(s*1.47,1.61,z-.123,s*1.477,1.656,z+.123,BLACK)
        m.box(s*1.42,1.115,z-.242,s*1.451,1.19,z+.242,STEEL)
    wall_label(m,s,3.95,1.283,1.13,.117,'7200 kW' if passenger else '9600 kW',WHITE,SILL,x=1.424)
    wall_label(m,s,-4.15,1.283,1.43,.105,'最高速度 160 km/h' if passenger else '最高速度 120 km/h',WHITE,SILL,x=1.424)
    # Each intake is split across the two different pitches of the roof.
    banks = [(-6.63,8),(2.23,8)] if passenger else [(-6.45,4),(-1.68,4),(4.18,3)]
    def vane(z,Z,y,Y,x,col):
        def point(t,h):
            w=1.42-(h-3.58)*.4 if h<=3.78 else 1.34-(h-3.78)*.18/.21
            return s*(w+x),h,t
        m.face([point(z,y),point(Z,y),point(Z,Y),point(z,Y)],col,normal=(s,1,0))
    for start,count in banks:
        for j in range(count):
            z=start+j*.55
            for y,Y in [(3.62,3.78),(3.78,3.951)]:
                vane(z,z+.519,y,Y,.004,'a8acad' if passenger else SLATE)
            for k in range(6):
                y=3.632+k*.055
                vane(z+.01,z+.509,y,y+.023,.009,'d4d7d5' if passenger else STEEL)


def cab(m,passenger,end,d):
    forward,back = ('headlight','taillight') if d==1 else ('taillight','headlight')
    key='hxd1d' if passenger else 'hxd1'
    rows=PASSENGER if passenger else FREIGHT
    normal=(0,0,d)
    v=_surface(list(_sections(rows,False)),end,d)
    _liner(m,key,v,d,end)
    def face(pts,r,c):
        m.face([v(x,y,r) for x,y in pts],c,normal=normal)
    def lamp(x,y,r,tail=False,offset=.068):
        z=v(x,y-r,offset)[2]
        m.rod(v(x,y,-.061),(x,y,z),r,'8b989d',n=12)
        _rim(m,x,y,d,z,r)
        for depth,scale,c,g in [
            (.002,.89,BLACK,'body'),(.005,.793,'922e3e' if tail else 'c4d3d5','body'),
            (.009,.519,'641b2f' if tail else '8697a7','body'),
            (.012,.747,'ff1927' if tail else 'fff6bb',back if tail else forward),
            (.015,.461,'ff8e6c' if tail else 'ffffff',back if tail else forward)]:
            m.disc((x,y,z+d*depth),normal,r*scale,c,g,n=10)

    for s in (-1,1):
        _windshield(m,key,v,d,s)
        # Swept lower lamp cases on the passenger machine, box lights on freight.
        if passenger:
            for inset,r,c in [(0,.012,WHITE),(.033,.018,STEEL),(.056,.024,'273340')]:
                pts=[(.678+inset,1.756+inset),(.995-inset,1.756+inset),
                     (1.057-inset,1.827+inset),(1.057-inset,2.337-inset),
                     (.908-inset,2.291-inset),(.678+inset,2.137-inset)]
                # Follow the change of slope at the edge of the number panel.
                face([(s*x,y) for x,y in pts[:3]+[(1.057-inset,2.22),
                      (.782,2.22),pts[-1]]],r,c)
                face([(s*x,y) for x,y in [(.782,2.22),(1.057-inset,2.22)]+pts[3:5]],r,c)
            lamp(.865*s,1.918,.116)
            lamp(.914*s,2.146,.079,True)
        else:
            for inset,r,c in [(0,.009,STEEL),(.018,.014,BRIGHT),(.04,.019,SLATE)]:
                face([(s*x,y) for x,y in clipped(.555+inset,1.625+inset,
                      1.063-inset,1.99-inset,.04)],r,c)
            lamp(.919*s,1.809,.109)
            lamp(.697*s,1.809,.094,True)
            m.rod(v(.77*s,2.282,.056),v(1.058*s,2.282,.056),.019,BLACK,n=5)
    # Recessed high beam over the panes.
    m.box(-.302,3.629,v(0,3.607,.011)[2],.302,3.974,v(0,3.974,-.04)[2],SLATE)
    for s in (-1,1):
        lamp(.132*s,3.785,.109,offset=.131 if passenger else .095)
    # Small relief railway badge. Draw a broken wheel above a rail section.
    for s in (-1,1):
        def arc(i,r):
            t=i*pi*.76/10
            return s*.8*r*sin(t),2.304+.79*r*cos(t)
        for i in range(10):
            face([arc(i,.119),arc(i+1,.119),arc(i+1,.095),arc(i,.095)],.015,BRIGHT)
    for y,Y,w in [(2.192,2.213,.090),(2.213,2.305,.020),(2.305,2.326,.048)]:
        face([(-w,y),(w,y),(w,Y),(-w,Y)],.014,BRIGHT)
    ink,bg=(WHITE,SLATE) if passenger else (RED,'d8dede')
    text='HXD1D 0133' if passenger else 'HXD1 0151'
    for t,y,Y,w,font in [('和 谐',1.961,2.146,.351,'serif'),(text,1.781,1.917,.483,'din')]:
        m.label([v(-d*w,Y,.014),v(-d*w,y,.014),v(d*w,y,.014),v(d*w,Y,.014)],t,ink,bg,font=font)


def skirt(m,passenger,end,d):
    def z(t): return d*(end-t)
    m.box(-1.234,.883,z(1.69),1.234,1.243,z(.718),SLATE)
    m.box(-1.284,1.031,z(.975),1.284,1.211,z(.631),SILL)
    m.box(-.602,.887,z(.777),.602,1.514,z(.489),BLACK)
    m.box(-.53,1.428,z(.557),.53,1.478,z(.429),STEEL)
    for s in (-1,1):
        # Sloping side apron ahead of the first axle.
        points=[(2.845,1.181),(1.375,.535),(.84,.535),(.84,1.181)]
        def profile(x):
            return [(s*x,y,z(t)) for t,y in points]
        m.face(profile(1.41),SILL,normal=(s,0,0))
        m.face(profile(1.238),SLATE,normal=(-s,0,0))
        for i in range(3):
            m.face([profile(x)[j] for x,j in [(1.238,i),(1.41,i),(1.41,i+1),(1.238,i+1)]],
                   SILL,normal=(0,-1,d))
        for t in (.918,1.158):
            side_plate(m,s,1.415,[(z(t),.607),(z(t+.201),.607),(z(t+.201),.759),(z(t),.759)],BLACK)
        m.box(s*.26,.294,z(.881),s*1.169,.934,z(.534),SLATE)
        m.box(s*.298,.292,z(.677),s*1.222,.346,z(.466),STEEL)
        m.box(s*.268,.354,z(.541),s*1.192,.638,z(.497),BLACK)
        for i in range(4):
            x=.286+i*.223
            m.face([(s*a,y,z(.49)) for a,y in [(x,.358),(x+.104,.358),(x+.209,.633),(x+.105,.633)]],
                   'e7b638' if passenger else '82868a',normal=(0,0,d))
        for x in (.649,1.036):
            m.rod((s*x,1.218,z(.774)),(s*x,1.218,z(.485)),.091,SLATE,n=8)
            m.disc((s*x,1.218,z(.475)),(0,0,d),.061,RED if x<1 else STEEL,n=8)
            path=[(x,1.211,.466),(x-.084,.92,.28),(x-.047,.617,.25),(x+.047,.561,.36)]
            for a,b in zip(path,path[1:]):
                m.rod((s*a[0],a[1],z(a[2])),(s*b[0],b[1],z(b[2])),.037,BLACK,n=6)
            m.box(s*x,.535,z(.28),s*(x+.075),.614,z(.509),STEEL)
        m.rod((s*.156,1.61,z(.482)),(s*1.064,1.61,z(.482)),.017,BRIGHT,n=6)


def rear(m,end):
    # Inner end of one freight section, including the inter-section bellows.
    z=-end
    m.box(-.667,1.282,z+.081,.667,3.641,z+.398,SLATE)
    for i in range(3):
        m.box(-.694,1.269,z+.086+i*.10,.694,3.662,z+.14+i*.10,BLACK)
    m.box(-.62,1.366,z+.022,.62,3.542,z+.082,BLACK)
    m.box(-.537,1.408,z,.537,1.474,z+.24,STEEL)
    for s in (-1,1):
        m.box(s*.87,1.683,z+.289,s*1.209,2.335,z+.392,STEEL)
        for x in (.926,1.06,1.19):
            for a,b in zip([(1.78,.284),(1.41,.137),(1.176,.101)],[(1.41,.137),(1.176,.101),(1.162,.007)]):
                m.rod((x*s,a[0],z+a[1]),(s*x,b[0],z+b[1]),.038,BLACK,n=6)


def underside(m,passenger,pivot):
    r=3.16 if passenger else 2.285
    m.box(-1.046,.471,-r,1.046,1.216,r,SLATE)
    m.box(-.945,.357,-r+.37,.945,.509,r-.37,BLACK)
    for s in (-1,1):
        m.box(-.87,.901,s*(pivot-1.567),.87,.959,s*(pivot+1.567),SLATE)
        m.rod((s*1.052,.674,-1.338),(s*1.052,.674,1.338),.221,'555c65',n=12)
        for z in (-1.044,.992):
            m.rod((s*1.052,.674,z),(s*1.052,.674,z+.072),.236,SLATE,n=10)
        for d in (-1,1):
            m.box(s*1.046,.526,d*1.442,s*1.227,1.141,d*(r-.04),STEEL)
            m.box(s*1.228,.565,d*1.493,s*1.239,1.11,d*(r-.085),SLATE)
            for i in range(11):
                z=d*(1.518+(r-1.703)*i/10)
                m.box(s*1.239,.598,z,s*1.265,1.066,z+.034*d,'58616c')
        m.rod((s*1.176,.952,-1.409),(s*1.176,.952,1.409),.039,STEEL,n=6)


def roof(m,passenger,end):
    for s in (-1,1):
        m.box(s*.94,4.097,2.745-end if passenger else .403-end,
              s*.993,4.138,end-2.745,BRIGHT)
    for i in range(-2,3):
        z=i*2.853
        m.box(-.943,4.1,z-.016,.943,4.121,z+.016,STEEL)
    # A pair of removable compressor ventilation cassettes with wire guards.
    for z in ((-3.435,3.435) if passenger else (3.181,4.77)):
        m.box(-.861,4.1,z-.62,.861,4.252,z+.62,'798491')
        for x in (-.415,.415):
            m.disc((x,4.256,z),(0,1,0),.375,SLATE,n=16)
            for i in range(-4,5):
                a=(.363**2-(.077*i)**2)**.5
                m.face([(x+t,4.26,z+.077*i+u) for t,u in
                        [(-a,-.016),(-a,.016),(a,.016),(a,-.016)]],STEEL,normal=(0,1,0))
    for d in ((-1,1) if passenger else (1,)):
        z=d*(end-2.951)
        m.box(-.478,4.1,z-.147,.478,4.167,z+.147,STEEL)
        for x in (-.226,.226):
            m.rod((x,4.181,z-.116*d),(x,4.181,z+.238*d),.041,SLATE,n=6)
            m.rod((x,4.181,z+.161*d),(x,4.181,z+.248*d),.079,STEEL,n=8)
            m.disc((x,4.181,z+.25*d),(0,0,d),.064,BLACK,n=8)
    panto(m,-6.41 if passenger else -5.614,4.10,-1,True)
    if passenger:
        panto(m,6.41,4.10,1,False)
    # Roof busbars, ceramic bushings and isolator arms.
    def post(x,z,count):
        m.box(x-.119,4.1,z-.118,x+.119,4.165,z+.118,SLATE)
        h=4.183+.071*count
        m.rod((x,4.165,z),(x,h,z),.056,'704235',n=6)
        for i in range(count):
            y=4.178+i*.071
            m.rod((x,y,z),(x,y+.033,z),.108,'a45340',n=6)
        m.rod((x,h-.036,z),(x,h+.068,z),.073,STEEL,n=6)
        return (x,h+.04,z)
    points=[(0,4.323,-5.6 if passenger else -4.8)]
    for z in ((-4.64,-2.106,.84,2.106,4.64) if passenger else (-4.052,-2.183,-.44,1.926)):
        points.append(post(.421,z,4))
    if passenger: points.append((0,4.323,5.60))
    for a,b in zip(points,points[1:]):
        m.rod(a,b,.028,'aa633c',n=6)
    for d in (-1,1):
        a=post(-.49,d*.862,5)
        m.rod(a,(.421,4.507,d*.862),.033,STEEL,n=6)
        m.rod(a,(-.49,4.708,d*.33),.043,BRIGHT,n=6)
    m.box(-.697,4.1,-.367,-.292,4.331,.367,STEEL)


def build(m,key):
    length,pivot = MODELS[key]
    end = length/2
    passenger = key=='hxd1d'
    hull(m,passenger,end)
    underside(m,passenger,pivot)
    roof(m,passenger,end)
    for s in (-1,1):
        side(m,passenger,end,s)
        coupler(m,length,s)
    if not passenger:
        rear(m,end)
    for d in ((1,-1) if passenger else (1,)):
        cab(m,passenger,end,d)
        skirt(m,passenger,end,d)
        for s in (-1,1):
            access(m,passenger,end,s,d)
