"""Conforming SMT nose emblem and Wuhu driver-window roundels.

The profiles in contours.json are traced from operator artwork (see trace.py).
The tiny atlas squares are plain pigment. Silhouettes and counters are mesh
geometry, so mipmapping doesn't substitute neighbouring details at a distance.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from PIL import Image


def _crown(lines):
    # Locate the top skin of the maglev after excluding old stand-off lettering.
    coords = np.asarray([[0.]*3]+[list(map(float,line.split()[1:])) for line in lines if line.startswith(b'v ')])
    triangles = []
    for line in lines[54480:69720]:
        if line.startswith(b'f '):
            triangles.append([int(w.split(b'/')[0]) for w in line.split()[1:]])
    xyz = coords[triangles]
    x, y, z = xyz.transpose(2, 0, 1)
    xyz = xyz[(abs(x).min(1)<.36) & (y.min(1)>1.48) & (z.min(1)<13.23) & (z.max(1)>12.43)]
    m = xyz.transpose(0,2,1).copy()
    m[:,1] = 1
    keep = abs(np.linalg.det(m))>1e-10
    inv = np.linalg.inv(m[keep])
    heights = xyz[keep,:,1]

    def project(u, v):
        x = (u-.5)*.62
        z = 12.50 + v*.67
        weights = inv @ [x,1.,z]
        hit = weights.min(1) >= -1e-6
        if not np.any(hit):
            raise ValueError(('uncovered SMT nose', x,z))
        y = np.max(np.sum(heights[hit]*weights[hit],axis=1))
        return x, y+.0035, z
    return project


def _split(t):
    # Limit chord length to 12 cm on this curved surface.
    v = [np.asarray(p) for p in t]
    while max(np.linalg.norm(v[j]-v[j-1]) for j in range(3))>.18:
        i = max(range(3),key=lambda j:np.linalg.norm(v[j]-v[j-1]))
        a,b,c = v[i-1],v[i],v[(i+1)%3]
        h = (a+b)*.5
        yield from _split((a,h,c))
        yield from _split((h,b,c))
        return
    yield v


def _mesh(raw, key, uv, outlines):
    lines = raw.splitlines()
    forms = []
    if key=='smt':
        # Pinned group containing the two old arcs and the SMT block type.
        if sha256(b'\n'.join(lines[69720:69888])).hexdigest()!='32b2559933b3d14655823d8fce32622eed0a3fc5817ee019883b826105267a41':
            raise ValueError('SMT mesh has changed')
        project = _crown(lines)
        del lines[69720:69888]
        forms.append((project, (0,1,0), [s for t in outlines['smt'] for s in _split(t)]))
    else:
        for side in (-1,1):
            def side_window(u,v,side=side):
                return 1.410*side, 2.41+(.5-v)*.248, 4.842+side*(.5-u)*.248
            forms.append((side_window, (side,0,0), outlines['wuhu']))

    v,vt,vn = (sum(line.startswith(prefix) for line in lines) for prefix in (b'v ', b'vt ', b'vn '))
    vs,ns,fs = {},{},[]
    for project, out, triangles in forms:
        for tri in triangles:
            p,q,r = pts = np.asarray([project(*xy) for xy in tri])
            normal = np.cross(q-p,r-p)
            sign = np.dot(normal,out)
            if abs(sign)<1e-10:
                continue
            if sign<0:
                pts=pts[::-1]
                normal=-normal
            normal/=np.linalg.norm(normal)
            n=ns.setdefault(b'vn %.7f %.7f %.7f'%tuple(normal),vn+len(ns)+1)
            ids=[vs.setdefault(b'v %.8f %.8f %.8f'%tuple(x),v+len(vs)+1) for x in pts]
            fs.append(b'f '+b' '.join(b'%d/%d/%d'%(idx,vt+1,n) for idx in ids))
    start = lines.index(b'g body')
    if lines[start+1]!=b'usemtl default.png' or not fs:
        raise ValueError('unexpected mesh structure '+key)
    lines[start+2:start+2] = fs
    lines[start:start]=list(ns)
    at = next(i for i,line in enumerate(lines) if line.startswith(b'vn '))
    lines.insert(at,b'vt %.8f %.8f'%uv)
    at = next(i for i,line in enumerate(lines) if line.startswith(b'vt '))
    lines[at:at]=list(vs)
    return b'\n'.join(lines)+b'\n'


def apply(vs,read,write):
    outlines=json.loads(Path(__file__).with_name('contours.json').read_bytes())
    p='assets/mtr/cnurban/'
    for key, fleet, x, color in (('smt',1,332,'#007ca2'),('wu1',2,304,'#be1c33'),('wu2',6,304,'#159ad3')):
        file = p+f'fleet{fleet}.png'
        with Image.open(BytesIO(read(file))) as im:
            assert im.mode=='RGBA' and im.width==4096
            im.paste(color,(x-8,142,x+8,158))
            uv=x/im.width,1-150/im.height
            out=BytesIO()
            im.save(out,'PNG',compress_level=4)
        write(file,out.getvalue())
        obj=p+key+'_head.obj'
        raw=read(obj)
        if key.startswith('wu'):
            raw=_wuhu(raw,key+'_head')
            middle=p+key+'_mid.obj'
            write(middle,_wuhu(read(middle),key+'_mid'))
        write(obj,_mesh(raw, key, uv, outlines))
    return 'smt, wu1, wu2'


def _wuhu(raw,key):
    # Only touch the published Wuhu meshes. Head and intermediate cars
    # instantiate the same waist lettering on both sides, from different groups.
    layouts = {
        'wu1_head':(73699,'a316c67a238ef373af4537a09eb99a6185f16adbe3faabcae3d1746b9467a1a2'),
        'wu2_head':(73719,'78098496bd930acddb166b2cbb6fe2dbc6d4f40fcc104e28c9f04c73ee671ee6'),
        'wu1_mid':(18057,'546b18fd42237f2715810b08ce4102ee1efa6a5028f3533bfe5adf60660ddf46'),
        'wu2_mid':(18055,'63e9819c88bcfc4121d7bdbb6fc1bc1ca07a015d3665e4141c240bcdfe722776'),
    }
    start, expected = layouts[key]
    if sha256(raw).hexdigest()!=expected:
        raise ValueError('Wuhu input geometry changed: '+key)
    lines=raw.splitlines()
    del lines[start:start+6]  # generic line tab plus two unrelated nameplates
    if key.endswith('head'):
        offset=start-73699
        low, high = 54461+offset, 71316+offset
        # Use the existing white number map with body lighting, below the
        # windscreen. Wuhu 1 and 2 have different height/packing of the UVs.
        for i in (0,1):
            slots=[w.split(b'/')[1] for w in lines[high+i].split()[1:]]
            base=[w.split(b'/') for w in lines[low+i].split()[1:]]
            lines[low+i]=b'f '+b' '.join(b'/'.join((v,s,n)) for (v,_,n),s in zip(base,slots))
        del lines[high:high+2]
        for i, (x,y,z) in enumerate([(-.17,1.529,6.424),(-.17,1.419,6.448),
                                      (.17,1.419,6.448),(.17,1.529,6.424)]):
            lines[4+13877+i]=b'v %.5f %.5f %.5f'%(x,y,z)
        # Extend dark anti-glare finish through the three lower swept strips.
        pane=lines[51494+offset].split()[1].split(b'/')[1]
        # Raise the two sweep pivots together to keep the number readable.
        for begin,end in [(15090,15096),(15126,15184),(15214,15266),(21469,21475)]:
            for j in range(begin,end):
                x,y,z=map(float,lines[4+j].split()[1:])
                lines[4+j]=b'v %.7f %.7f %.7f'%(x,y+.089,z-.022)
        for first in [47574,47646,47720,51276,51348,51422]:
            count=30
            for i in range(first+offset,first+offset+count):
                verts=[w.split(b'/') for w in lines[i].split()[1:]]
                lines[i]=b'f '+b' '.join(b'/'.join((v,pane,n)) for v,_,n in verts)
    return b'\n'.join(lines)+b'\n'
