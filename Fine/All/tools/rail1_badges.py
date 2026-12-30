"""V1.3.0 AF-Z / BF train insignia. Extract the original two-piece mark
from China Railway 12306 and project it onto each end's sloping bonnet.
The 400BF-C Olympic stock has a flatter, broader nose than the regular BF.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
import hashlib,io
import numpy as np
from PIL import Image
from rail_official import contours

# Selected body-group face offsets, lengths and SHA-256 of exactly the old
# geometry. Any upstream move invalidates the patch instead of cutting a lamp.
CAB = {
    'cr400bf_head': [(17993, 40, 'e2cb0aa0b37a7e502acd5a5cdafedde578f709e2611f1544c6f9d3e543a5cd3e'), (18570, 40, '0d653e1a12926a1f45725686c69b36ce247c15923eb1c631a301be4e3ca0c430')],
    'cr400bf_tail': [(17993, 40, '160a41f53599e2fe13955cf975c837fe6e9175c7c33df4bcea477ad20e45bf70'), (18570, 40, '77f2a5da6950b25139b368090cae6b5b39c25dfddd2f7ed5455ee0733dd1479c')],
    'cr400afz_head': [(9550, 34, '23f63f198b6164926ae1397cb778139325834b44c5fea90d26851cebd95e7840'), (15453, 34, 'c77fa592d4d8ae61453bdaefbeea427aeecd1e6b08c33c939e3da94621e7caec')],
    'cr400afz_tail': [(9550, 34, '3a65f709af09e12591a771e18a607785a899bb4fde4b56104e29fad40cef7a25'), (15453, 34, '59ceda5bcc6ce1b8d543d03768324c61e9abcfeeac233c751ad32c61346c17bd')],
    'cr400bfc_head': [(13393, 54, '328df2c79a899aaa6a6cde95a18661989f1e35f609064f1fb22da07a2984bcb9')],
    'cr400bfc_tail': [(13393, 54, '5fc42f028f708fb628b4818e0814ecca10402d0ade1cb279dad284715053eced')],
    'cr400bfa_head': [(17970, 40, '7c472912db31dbd77421c1607c76969c2000277d7a11b6a8328b0afc8342f361'), (18547, 40, '3b05a89ecf0904bd1b875bfa480173f018cdcdbcc9923ba843e6113d418bd68b')],
    'cr400bfa_tail': [(17993, 40, '287bf6bcaa153d26398445ef74e93f05f911c3e226f56143b7ab9b4377134c95'), (18570, 40, '8cff96731e02b3be8d003d4574690bb23f94ca9e03718a52cfda43c1b0cde1e8')],
    'cr400bfb_head': [(17970, 40, '7c472912db31dbd77421c1607c76969c2000277d7a11b6a8328b0afc8342f361'), (18547, 40, '3b05a89ecf0904bd1b875bfa480173f018cdcdbcc9923ba843e6113d418bd68b')],
    'cr400bfb_tail': [(17993, 40, '287bf6bcaa153d26398445ef74e93f05f911c3e226f56143b7ab9b4377134c95'), (18570, 40, '8cff96731e02b3be8d003d4574690bb23f94ca9e03718a52cfda43c1b0cde1e8')],
}
INK=('915020','c78539','e6ad58','ffe3a3')
def _skin(header, body, center):
    vertices=np.fromstring(header.split(b'\nv ',1)[1].split(b'\nvt ',1)[0].replace(b'\nv ',b' '),sep=' ').reshape(-1,3)
    indices=np.fromstring(body.split(b'\nf ',1)[1].replace(b'\nf ',b' ').replace(b'/',b' '),sep=' ',dtype=np.int32).reshape(-1,3,3)[:,:,0]-1
    good=(vertices[:,1]>1.25)&(abs(vertices[:,2]-center)<1.45)&(abs(vertices[:,0])<1.4)
    t=vertices[indices[good[indices].all(axis=1)]]
    a=t[:,0]
    p=t[:,1]-a
    q=t[:,2]-a
    d=p[:,0]*q[:,2]-p[:,2]*q[:,0]
    ok=d < -1e-7
    a,p,q,d=[r[ok] for r in (a,p,q,d)]
    @lru_cache(None)
    def y(x,z):
        dx,dz=x-a[:,0],z-a[:,2]
        u=(dx*q[:,2]-dz*q[:,0])/d
        w=(dz*p[:,0]-dx*p[:,2])/d
        hit=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6)
        if not hit.any():raise ValueError(('Missing upper body',x,z))
        return float((a[:,1]+u*p[:,1]+w*q[:,1])[hit].max())
    return y

def _insignia(key,header,body):
    # Horizontal dimensions in m. Compensate for the sloping skin when
    # mounting the die so the original top and foot are both legible.
    z0,w,l={'cr400afz':(10.685,.387,.578),'cr400bfc':(12.736,.421,.641)}.get(key,(12.435,.365,.509))
    y=_skin(header,body,z0)
    ring,rail=contours()
    def pt(a,b,lift):
        x=(a-42)*w/84
        z=z0+(b-50)*l/96
        return (x,y(x,z)+lift,z)
    def pane(a,b,inks):
        for j,ink in enumerate(inks):
            yield ink,(a[j],a[j+1],b[j])
            yield ink,(a[j+1],b[j+1],b[j])
    # Each section of the ring is a strip with its own polished bevels.
    for s in (1,-1):
        left=ring[:89]
        outer=left[:47]
        inner=list(reversed(left[47:]))
        def blend(p,q,f):return tuple(a+(b-a)*f for a,b in zip(p,q))
        prev=None
        for i,edge in enumerate(outer):
            k=(len(inner)-1)*i/(len(outer)-1)
            j=min(int(k),len(inner)-2)
            toe=blend(inner[j],inner[j+1],k-j)
            row=[]
            for f,b in ((0,.0035),(.105,.008),(.89,.008),(1,.0035)):
                h,v=blend(edge,toe,f)
                row.append(pt(42+(h-42)*s,v,b))
            if prev:yield from pane(prev,row,(3 if s==1 else 0,2 if s==1 else 1,0 if s==1 else 3))
            prev=row
        # Bridge the top centre with a shallow specular rim.
        for i,(x0,y0) in enumerate(rail[:28]):
            b=min(1.08,(42-x0)/3)
            row=[pt(42+(j-42)*s,y0,z) for j,z in ((x0,.0035),(x0+b,.008),(42,.008))]
            if i:yield from pane(prev,row,(3 if s==1 else 0,2 if s==1 else 1))
            prev=row
    a,b=ring[0],ring[88]
    prev=None
    for f,z in ((0,.0035),(.105,.008),(.89,.008),(1,.0035)):
        x,t=blend(a,b,f)
        row=[pt(k,t,z)for k in (x,42,84-x)]
        if prev:yield from pane(prev,row,(2,1))
        prev=row

def _add(name,raw,width,height):
    header,*groups=raw.split(b'\ng ')
    ng=next(j for j,g in enumerate(groups) if g.startswith(b'body\n'))
    block=groups[ng].splitlines()
    first=next(j for j,l in enumerate(block) if l.startswith(b'f '))
    for start,n,check in reversed(CAB[name]):
        begin=first+start
        if hashlib.sha256(b'\n'.join(block[begin:begin+n])).hexdigest()!=check:
            raise ValueError(f'Unrecognised or already replaced cab logo in {name}')
        del block[begin:begin+n]
    body=b'\n'.join(block)
    vertices={};normals={};new=[]
    v0,t0,n0=(header.count(x)+1 for x in (b'\nv ',b'\nvt ',b'\nvn '))
    for colour,tri in _insignia(name.split("_")[0],header,body):
        p=np.asarray(tri)
        normal=np.cross(p[1]-p[0],p[2]-p[0])
        if normal[1]<0:normal=-normal;p=p[::-1]
        if normal[1]<1.e-10:raise ValueError(('zero projected area',colour,tri))
        normal/=np.linalg.norm(normal)
        idx=normals.setdefault(tuple(normal.round(7)),n0+len(normals))
        lines=[]
        for vertex in p:
            iv=vertices.setdefault(tuple(vertex.round(7)),v0+len(vertices))
            lines.append(f'{iv}/{t0+colour}/{idx}')
        new.append(('f '+' '.join(lines)).encode())
    groups[ng]=b'\n'.join([body,*new])
    def rows(tag,items):
        return ''.join('\n'+tag+' '+' '.join(f'{v:.7f}' for v in a) for a in items).encode()
    tex=[((1096+16*i)/width,1-152/height) for i in range(len(INK))]
    header=header.replace(b'\nvt ',rows('v',vertices)+b'\nvt ',1)
    header=header.replace(b'\nvn ',rows('vt',tex)+b'\nvn ',1)+rows('vn',normals)
    return b'\ng '.join([header,*groups]),len(new)

def apply(vs,read,write):
    selected={v['id'][3:]:v['models'][0] for v in vs if v['id'].startswith('cn_') and v['id'][3:] in CAB}
    if selected.keys()!=CAB.keys():raise ValueError('Need all ten AF-Z/BF end cars')
    charts={};count=0
    for name,model in selected.items():
        sheet='assets/'+model['textureResource'].replace(':','/',1)
        if sheet not in charts:
            with Image.open(io.BytesIO(read(sheet))) as source:im=source.convert('RGBA')
            if im.size not in ((4096,3552),(4096,3104)):raise ValueError((sheet,im.size))
            for i,hexrgb in enumerate(INK):
                x=1088+16*i
                im.paste('#'+hexrgb,(x,144,x+16,160))
            buf=io.BytesIO()
            im.save(buf,'PNG',compress_level=3)
            write(sheet,buf.getvalue())
            charts[sheet]=im.size
        path='assets/mtr/cnrail/'+name+'.obj'
        assert model['modelResource']=='mtr:cnrail/'+name+'.obj'
        result,n=_add(name,read(path),*charts[sheet])
        write(path,result);count+=n
    return {'AF-Z and BF cabs':len(selected),'old triangles':sum(i[1] for t in CAB.values() for i in t),'official contour triangles':count}
