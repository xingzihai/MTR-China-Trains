# SPDX-License-Identifier: AGPL-3.0-only
"""Raised insignia for individual electric locomotives using the official
China Railway silhouette. See rail_official.py for attribution. Measurements
are in metres on the v1.3.0 cabs, not engineering drawings. No photo assets
are distributed. Only the OBJ entries below are changed, not shared atlases.
"""
from functools import lru_cache
import hashlib
from math import pi, cos, sin, copysign, sqrt
from rail_official import outlines

# 0-based triangle ranges [begin, end) for body and repeat_body_0, respectively.
# These two groups split the cab ends into unique and replicated geometry.
# CUT removes the old emblems, and the HXD3C-style louvers fitted to HXD3.
# MOVE preserves the extruded lettering when repositioning it. DARK corrects
# the HXD1C panel underneath the die. PIN checks exactly the affected faces.
CUT = {'hxd1d': ([(6080, 6098), (7990, 8008)], [(3548, 3576)]), 'hxd3c': ([(8449, 8491), (10467, 10509)], [(4589, 4611)]), 'hxd1': ([(7845, 7891)], []), 'hxd2': ([(11192, 11234)], []), 'hxd2_b': ([(11577, 11619)], []), 'hxd1c': ([(5557, 5563), (7792, 7798)], [(3104, 3124), (3741, 3761)]), 'hxd3': ([(7486, 7522), (7950, 7986), (9924, 9960), (10397, 10433)], [(4070, 4156)]), 'ss4g': ([(1028, 1114)], []), 'ss4g_b': ([(1028, 1114)], []), 'ss8': ([(307, 393), (2195, 2281)], []), 'hxd3d': ([], [])}
MOVE = {'hxd3': ([(7365, 7486), (7762, 7950), (9803, 9924), (10209, 10397)], [(2643, 2780), (2917, 3151)]), 'hxd3d': ([(4966, 5249), (7342, 7625)], [(1468, 1865)])}
DARK = {'hxd1c': ([], [(590, 592), (636, 638), (682, 684), (728, 730), (774, 778), (835, 839), (896, 898), (960, 962)])}
PIN = {
    'hxd1d': 'd8707d77e778f3e19ba31d5c4b890fd4ebac8811784bb25ea43cf4465d8e1695',
    'hxd3c': '8733e2e734e29069828a9c231199592ccb3e27d9576ecf125dfc142bc71b4559',
    'hxd1': '88bee4e420eb280bdcef70b3680ec1ef3cc6da7def6c0edf3c07847a988ba86f',
    'hxd2': 'eed2a198d5f2a78774038914f9c27a31f651da74f65cc58715546410857d42b7',
    'hxd2_b': '73a0f67283733f7d4e21434bb48dc04cef49b3a0bf904b0d552be1744cd5f8d5',
    'hxd1c': '26b8d236c405d9ac9936bfbf80ae64e5fab3d6c1176ca9d4fe34a990c6bae64a',
    'hxd3': 'a2171175af057828ebfcb5bcdfb06c12bf4bbb99329f3175d89aac3fe6880c18',
    'ss4g': '535b8b93ab59870f6b4bf67182de87d6c48d25366ad20260d056de892a5628f5',
    'ss4g_b': '535b8b93ab59870f6b4bf67182de87d6c48d25366ad20260d056de892a5628f5',
    'ss8': 'b458885f84382fdc95ce68b5ccb9be1337fb4d14cfce4396a475377d418f4624',
    'hxd3d': '24044181db6164a1bece19941e6c66b3a3729a0bf8272784b8094508688b7236',
}

# Flat pigment swatches on mainline.png at the centres of opaque pixels.
SWATCHES = {
    'ivory': (2022,1358), 'silver': (330,3290), 'rim': (2979,3270),
    'steel': (2079,3278), 'grey': (386,2613), 'slate': (1693,1420),
    'red': (2022,1201), 'maroon': (397,1299),
}
# vertical centre, width, front Z at centre, dZ/dY, front colour.
DIES = {
    'hxd1d': (2.281,.186,10.666,-.31,'ivory'),
    'hxd1':  (2.287,.176,8.332,-.069,'silver'),
    'hxd1c': (2.237,.223,10.949,-.14,'ivory'),
    'hxd3c': (1.987,.303,9.798,0.,'steel'),
    'hxd2':  (1.925,.268,8.862,0.,'ivory'),
    'hxd3':  (2.100,.222,9.795,0.,'silver'),
    'hxd3d': (2.080,.250,10.957,0.,'ivory'),
    'ss4g':  (2.171,.227,7.669,0.,'ivory'),
    'ss8':   (1.932,.285,8.171,0.,'red'),
}


def area(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def ears(points):
    # 12306's rail and broken wheel are separate simple anticlockwise loops.
    order = list(range(len(points)))
    while len(order)>2:
        for k,j in enumerate(order):
            i,h = order[k-1],order[(k+1)%len(order)]
            a,b,c = points[i],points[j],points[h]
            if area(a,b,c)<=1e-10:
                continue
            if any(area(a,b,points[l])>=-1e-11 and area(b,c,points[l])>=-1e-11
                   and area(c,a,points[l])>=-1e-11 for l in order if l not in (i,j,h)):
                continue
            yield i,j,h
            order.pop(k)
            break
        else:
            raise ValueError('Invalid insignia contour')


@lru_cache(None)
def stamp():
    return [(curve,list(ears(curve))) for curve in outlines()]


def retouch(key, raw):
    head,body = raw.split(b'\ng ',1)
    before,uvnorm = head.split(b'\nvt ',1)
    pre,positions = before.split(b'\nv ',1)
    positions = positions.splitlines()
    us,ns = uvnorm.split(b'\nvn ',1)
    colors = {}
    nu = len(us.splitlines())
    for name,(x,y) in SWATCHES.items():
        nu += 1
        colors[name] = str(nu).encode()
        us += b'\nvt %.9f %.9f'%((x+.5)/4096,1-(y+.5)/4096)
    n0 = len(ns.splitlines())
    norms,vertices,new = {},{},[]
    groups = body.split(b'\ng ')
    digest = hashlib.sha256()
    moved = {}

    def letter(idx):
        if idx in moved:
            return moved[idx]
        x,y,z = map(float,positions[idx-1].split()[-3:])
        if key=='hxd3':
            # HXD3 has both characters together BELOW the dark window band.
            x = (x-copysign(.458,x))*.86+copysign(.170,x)
            y = (y-2.1285)*.72+1.821
        else:
            # HXD3D silver characters surround the badge, above the ID.
            x = (x-copysign(.194,x))*.76+copysign(.345,x)
            y = (y-2.109)*.78+2.117
        positions.append(b'v %.7f %.7f %.7f'%(x,y,z))
        moved[idx] = str(len(positions)).encode()
        return moved[idx]

    for gi,gn in enumerate([b'body',b'repeat_body_0']):
        if not any(op.get(key,([],[]))[gi] for op in (CUT,MOVE,DARK)):
            continue
        i = next(i for i,g in enumerate(groups) if g.startswith(gn+b'\n'))
        gname,mat,*rows = groups[i].splitlines()
        for op in (CUT,MOVE,DARK):
            for a,b in op.get(key,([],[]))[gi]:
                digest.update(b'\n'.join(rows[a:b]))
                for j in range(a,b):
                    if op is CUT:
                        rows[j]=None
                        continue
                    face=[]
                    for item in rows[j].split()[1:]:
                        v,t,n=item.split(b'/')
                        if op is MOVE:
                            v=letter(int(v))
                        else:
                            t=colors['slate']
                        face.append(b'/'.join([v,t,n]))
                    rows[j]=b'f '+b' '.join(face)
        groups[i]=b'\n'.join([gname,mat]+[f for f in rows if f])
    if digest.hexdigest()!=PIN[key]:
        raise ValueError('Changed electric locomotive cab: '+key)
    model=key.split('_')[0]
    height,width,z,slope,color=DIES[model]

    def tri(a,b,c,paint):
        nonlocal ns
        ux,uy,uz=(b[i]-a[i] for i in range(3))
        vx,vy,vz=(c[i]-a[i] for i in range(3))
        normal=(uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx)
        size=sqrt(sum(t*t for t in normal))
        if size<1e-10:
            raise ValueError('Collapsed die at '+key)
        n=b'vn %.7f %.7f %.7f'%tuple(t/size for t in normal)
        if n not in norms:
            norms[n]=str(n0+len(norms)+1).encode()
            ns+=b'\n'+n
        face=[]
        for xyz in (a,b,c):
            v=b'v %.7f %.7f %.7f'%xyz
            if v not in vertices:
                positions.append(v)
                vertices[v]=str(len(positions)).encode()
            face.append(b'/'.join((vertices[v],colors[paint],norms[n])))
        new.append(b'f '+b' '.join(face))

    def prism(front,depth,paint,edge,faces):
        back=[(x,y,u-depth*side) for x,y,u in front]
        for a,b,c in faces:
            tri(front[a],front[b],front[c],paint)
        for i,q in enumerate(front):
            tri(front[i-1],back[i-1],back[i],edge)
            tri(front[i-1],back[i],q,edge)

    # Allow clearance above and below the badge by adjusting the paint
    # boundary on the Zhuzhou cabs. Adjacent faces share these vertices.
    if model in ('hxd1d','hxd1'):
        point,revised,count = ((b'2.22',b'10.663'),(2.169,10.674),4) if model=='hxd1d' else (
            (b'2.2',b'8.32'),(2.173,8.320),3)
        changed=0
        for i,v in enumerate(positions):
            x,y,zold = v.split()[-3:]
            if (y,zold.lstrip(b'-'))==point:
                positions[i]=(b'v %s %.7f %.7f'%(x,revised[0],copysign(revised[1],float(zold))))
                changed+=1
        if changed!=count:
            raise ValueError('Zhuzhou window paint line has moved: '+key)

    for side in ((1,) if model in ('hxd1','hxd2','ss4g') else (1,-1)):
        if model=='ss4g':
            # Raised red roundel under the silver rail, both A and B cabs.
            circle=[(.177*cos(t)*side,height+.177*sin(t),7.657*side)
                    for t in (2*pi*i/48 for i in range(48))]
            prism(circle,.064,'red','maroon',ears(circle if side>0 else [(-x,y,z) for x,y,z in circle]))
        if model=='hxd3':
            # Base panel under the windscreen, leaving the lamp parts free.
            plate=[(side*x,y,9.779*side) for x,y in
                   [(-1.16,1.946),(1.16,1.946),(1.16,2.290),(-1.16,2.290)]]
            prism(plate,.009,'grey','slate',[(0,1,2),(0,2,3)])
        for curve,faces in stamp():
            front=[(side*x*width,height+y*width,side*(z+slope*y*width)) for x,y in curve]
            depth = {'hxd1d':.023,'hxd1c':.027,'ss8':.017,'hxd3d':.010,
                     'hxd3':.018,'ss4g':.014}.get(model,.015)
            edge = {'red':'maroon','steel':'slate'}.get(color,'rim')
            prism(front,depth,color,edge,faces)
    i = next(i for i,g in enumerate(groups) if g.startswith(b'body\n'))
    groups[i]+=b'\n'+b'\n'.join(new)
    return (pre+b'\nv '+b'\n'.join(positions)+b'\nvt '+us+b'\nvn '+ns+
            b'\ng '+b'\ng '.join(groups))


def apply(vs,read,write):
    result={}
    for key in CUT:
        name='assets/mtr/cnrail/'+key+'.obj'
        source=read(name)
        updated=retouch(key,source)
        write(name,updated)
        result[key]=updated.count(b'\nf ')-source.count(b'\nf ')
    return result
