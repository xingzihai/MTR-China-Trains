# SPDX-License-Identifier: AGPL-3.0-only
"""Guangzhou Haizhu Line 1 cast badge and lower trim for the 1.3.0 mesh.

The operator's https://www.gzmtr.com/static/picture/logo.gif supplied the
30 x 34 px red fork. Mirror-average the two green channel coverage profiles,
take the two edges of each scanline by width and first moment, then fit a
cubic on the top 17 rows, tangent to the straight shafts. Numerical tracing
is stored below. The trade mark remains its owner's.
Reference placement: https://www.haizhu.gov.cn/img/0/998/998997/9173297.png
https://n.sinaimg.cn/sinakd20241010s/609/w848h561/20241010/7669-3570bbf7997f4727c1cd3a2d83658b16.png
"""
import numpy as np


def _reshape(raw):
    h, sep, tail = raw.partition(b'\nvt ')
    prefix, *lines = h.split(b'\nv ')
    p = np.array([s.split() for s in lines], dtype=float)
    x,y,z = p.T.copy()
    horn = (abs(x)>.0029)&(abs(x)<.035)&(y>=.8779)&(y<=.9601)&(z>4.966)
    # The old two symmetric forks use two edges and two relief layers per
    # side. Preserve their topology and dedicated UVs, including their rims.
    sections = np.flatnonzero(horn)
    if len(sections)!=136:
        raise ValueError('Unexpected Haizhu badge mesh')
    depth = ((.852,.91,.98,1.,1.058),(4.96802,4.982,4.99282,4.99544,5.0016))
    for sign in (-1,1):
        side = sections[np.sign(x[sections])==sign]
        ids = side[np.argsort(-y[side])].reshape((17,4))
        for j,row in enumerate(ids):
            t=min(1.,j/12)
            u=1-t
            yref=17*t if j<=12 else 17+16.5*(j-12)/4
            yy=1.046-.145*yref/33.5
            # Inner and outer edges from the web logo. Scale the whole
            # mark to the available white space between glass and hatch.
            pair=row[np.argsort(abs(x[row]))].reshape(2,2)
            for indices, (a,b,c) in zip(pair, ((7.23306,12.67293,13.67317),(.76262,6.81307,8.55627))):
                xx=sign*(15-(a*u**3+3*b*u*u*t+c*(3*u*t*t+t**3)))*.145/33.5
                zz=np.interp(yy,*depth)-.024*abs(xx)
                off,face=indices[np.argsort(z[indices])]
                p[off]=xx,yy,zz-.001
                p[face]=xx,yy,zz+.004
    # The red trim is a distinct 34-quad ribbon; drop the middle below
    # the badge, retain its headlamp joints and follow the nose curvature.
    radius=np.abs(x)/.92
    lower=.975+.21*radius**2
    stripe=np.flatnonzero((abs(radius*17-np.rint(radius*17))<.000002)&
                          (radius<=1.00001)&(y>lower-.000001)&
                          (y<lower+.04501)&(z>4.925)&((radius>0)|(z>5.005)))
    if len(stripe)!=70:
        raise ValueError('Unexpected Haizhu trim mesh')
    for idx in stripe:
        r=radius[idx]
        upper=y[idx]-lower[idx]>.005
        yy=.8755+.3095*r**4 + (.0185-.005*r if upper else 0.)
        # Avoid z-fighting near the hatch and keep the curved light
        # below the hood, flush at both ends.
        zz=z[idx]-(y[idx]-yy)*(.193-.050*r)
        p[idx]=x[idx],yy,zz
    for idx in np.r_[sections,stripe]:
        lines[idx]=b'%.7f %.7f %.7f'%tuple(p[idx])
    # Like the original vehicle, interrupt the red strip with a dark
    # sensor cover just below the stem. Reuse an existing black trim UV.
    middle=stripe[radius[stripe]<.065]
    center=stripe[radius[stripe]==0]
    p[center,1]+=.0025
    for idx in center:
        lines[idx]=b'%.7f %.7f %.7f'%tuple(p[idx])
    vt, after = tail.split(b'\nvn ',1)
    uv=np.array([s.split() for s in vt.split(b'\nvt ')],dtype=float)
    target=np.array([768.5/4096,1-2281.1/3040])
    dist=np.abs(uv-target).sum(axis=1)
    if dist.min()>.0005:
        raise ValueError('Missing dark trim UV')
    black=str(dist.argmin()+1).encode()
    triangles=after.splitlines(keepends=True)
    match={str(i+1).encode() for i in middle}
    count=0
    for j,face in enumerate(triangles):
        if not face.startswith(b'f ') or face[2:].split(b'/',1)[0] not in match:continue
        corners=[v.split(b'/') for v in face.split()[1:]]
        if not all(v in match for v,_,_ in corners):continue
        triangles[j]=b'f '+b' '.join(b'/'.join((v,black,n)) for v,_,n in corners)+b'\n'
        count+=1
    if count!=4:
        raise ValueError('Unexpected sensor mesh')
    return b'\nv '.join([prefix,*lines])+sep+vt+b'\nvn '+b''.join(triangles)


def apply(vs,read,write):
    path='assets/mtr/cnurban/gzh_head.obj'
    write(path,_reshape(read(path)))
    return 'gzh: redrawn relief, lamp ribbon below badge; both end cars'
