# SPDX-License-Identifier: AGPL-3.0-only
"""Railway crest for CR300 + CR200J, single forward-facing CRH waves on CRH1/2.
Source for the two-component outline: https://www.12306.cn/index/images/logo@2x.png
Photos are for comparison only. All CRH pixels come from the original atlas.
Face checksums guard the exact patches on the v1.3.0 OBJ base.
"""
import hashlib, io
import numpy as np
from PIL import Image
import rail_official

RANGES={
    'cr300af_head': (('body', 12751, 26, '5a04df22eabe04ff9619'), ('body', 24131, 26, 'f008a4edf7d45d4a0144')),
    'cr300af_tail': (('body', 12751, 26, '1c1b00616aefbb93f619'), ('body', 24131, 26, 'e7910dc4f0d4d5dcd6a2')),
    'cr300bf_head': (('body', 11181, 94, '10fc1f7f505d57f1cea4'), ('body', 21918, 94, '1d3979433426841846ad')),
    'cr300bf_tail': (('body', 11181, 94, '740ebfb037c3a85a35b2'), ('body', 21918, 94, '05b800ee9f67c4d93e00')),
    'cr200j_power': (('body', 5729, 28, 'd585a8f9bcf2a4b4aa09'), ('body', 11577, 28, '5f96708f4a0415d71c54')),
    'cr200j_tail': (('body', 7973, 28, '197d7c22eccd8db2d9cf'), ('body', 14206, 28, 'd476c1d0f47547463c27')),
    'crh1a_head': (('body', 7391, 20, 'b21f9bf0ce8e8c693a0d'), ('body', 12987, 20, 'a67d6e21dda2c2252a27')),
    'crh1a_tail': (('body', 7391, 20, 'd1b555b4d09fb6c6b884'), ('body', 12987, 20, '1dd036d05039a279c5ec')),
    'crh2a_head': (('repeat_body_11', 0, 74, 'e2c299cd99539e0a8943'),),
    'crh2a_tail': (('repeat_body_12', 0, 74, 'eb4ae125268506c0556c'),),
    'crh2e_head': (('repeat_body_12', 0, 74, 'c5d579c14188ab3323bb'),),
    'crh2e_tail': (('repeat_body_12', 0, 74, 'eb4ae125268506c0556c'),),
    'crh2g_head': (('repeat_body_15', 0, 46, 'fa2a6b6d19ad8cca6a07'), ('body', 16913, 48, 'd08029d8d39c0208f39f'), ('body', 18321, 48, '9877344442b84727b41e')),
    'crh2g_tail': (('repeat_body_14', 0, 46, '43a4f51486dbdefe8111'), ('body', 16864, 48, 'ccdec22bc12122b29b92'), ('body', 18272, 48, '01e23e3ed8b79744db82')),
    'crh2eng_head': (('repeat_body_10', 0, 46, '97645e5f4dcd93dfb0a6'), ('body', 16010, 48, 'f4ff74146d96d0c8141a'), ('body', 17182, 48, '961fe55cb389f477cc15')),
    'crh2eng_tail': (('repeat_body_10', 0, 46, '97645e5f4dcd93dfb0a6'), ('body', 16010, 48, 'f4ff74146d96d0c8141a'), ('body', 17182, 48, '961fe55cb389f477cc15')),
}

# 16-pixel colour cells in the spare band of speed2 and speed3.
INK=('bc743e','d68c49','e69754','f8b878',
     'ba803d','d79c52','e5ac60','ffd090',
     'b4814e','dca975','edbf8b','ffdeae')

def _array(rows):
    return np.fromstring(b' '.join(x[2:] for x in rows).replace(b'/',b' '),
                         sep=' ',dtype=np.int32).reshape(-1,3,3)-1

def _projection(V,faces,z0):
    # Fit the metal relief to the local bonnet surface at the former mounting points.
    pts=np.unique(V[_array(faces)[:,:,0]].reshape(-1,3),axis=0)
    x,y,z=pts.T
    t=z-z0
    mat=np.c_[t*0+1,t,t*t,x*x,t*x*x,t**3]
    coeff=np.linalg.lstsq(mat,y,rcond=None)[0]
    if np.abs(mat@coeff-y).max()>.003: raise ValueError('Unrecognised bonnet contour')
    def project(x,z):
        t=z-z0
        return (x,float(coeff@[1,t,t*t,x*x,t*x*x,t**3]),z)
    return project

def _crest(key,V,faces,put):
    # Width, longitudinal footprint, alloy palette. Perspective differs by nose pitch.
    width,length,start={'cr300af':(.374,.597,0),'cr300bf':(.399,.641,4),'cr200j':(.347,.354,8)}[key]
    old=V[_array(faces)[:,:,0]]
    z0=(old[:,:,2].min()+old[:,:,2].max())*.5
    surface=_projection(V,faces,z0)
    def at(x,y):
        return surface(width*(x-42)/84,z0+length*(y-50)/96)
    # Split each official contour at its own critical ordinates. This produces a
    # single continuous surface even where the outline has a narrow rail foot.
    for ring in rail_official.contours():
        levels=sorted({y for x,y in ring})
        segments=list(zip(ring,ring[1:]+ring[:1]))
        for top,bottom in zip(levels,levels[1:]):
            if bottom-top<1.e-6:continue
            mid=(top+bottom)/2
            spans=[]
            for (x,y),(u,v) in segments:
                if min(v,y)<mid<max(v,y):
                    spans.append((x+(mid-y)*(u-x)/(v-y),x+(top-y)*(u-x)/(v-y),x+(bottom-y)*(u-x)/(v-y)))
            spans.sort()
            if len(spans)%2:raise ValueError('Unpaired crest outline')
            for a,b in zip(spans[::2],spans[1::2]):
                n=4
                for j in range(n):
                    def edge(t):
                        return at(a[1]+(b[1]-a[1])*t,top),at(a[2]+(b[2]-a[2])*t,bottom)
                    p,q=edge(j/n);r,s=edge((j+1)/n)
                    shade=3 if mid<6 else 2 if mid<95 else 1
                    uv=(688+16*(start+shade),152)
                    for tri in [(p,q,r),(r,q,s)]:
                        if abs(np.cross(np.subtract(tri[1],tri[0]),np.subtract(tri[2],tri[0]))[1])>1.e-12:
                            put('body',tri,[uv]*3,(0,1,0))

def _flanks(key,group,rows,U,put):
    # Reuse the original blade and CRH UV islands separately. The wave points
    # to the cab at either end, while the letters always read left-to-right.
    face=_array(rows[:2])
    uv=U[face[:,:,1]]
    a,b=uv.min((0,1)).round(); c,d=uv.max((0,1)).round()
    split={271:118,244:108,266:116}[int(c-a)]+a
    # Skin X, vertical centre, longitudinal centre, width and height.
    skin,y,z,w,h={
        'crh1a':(1.436,1.943,10.374,.907,.287),
        'crh2a':(1.424,2.147,5.893,.990,.396),
        'crh2e':(1.424,2.147,5.893,.990,.396),
        'crh2g':(1.440,2.276,5.225,.807,.329),
        'crh2eng':(1.440,2.261,5.7875,.728,.304),
    }[key]
    for side in (-1,1):
        # The crescent is 37% of the width, the other 63% is the wordmark.
        # Keep the symmetric wordmark in MTR's repeated group but anchor the
        # two forward-facing waves separately in the rigid body group.
        t=z if group=='body' else z+.185*w
        for j,(z1,z2,u,v) in enumerate([(t+.13*w,t+.50*w,split,a),
                                       (t-.50*w,t+.13*w,split if side<0 else c,c if side<0 else split)]):
            if j and side>0 and group!='body':continue
            p=[(side*skin,y+.5*h,z1),(side*skin,y-.5*h,z1),
               (side*skin,y-.5*h,z2),(side*skin,y+.5*h,z2)]
            uv=[(u,b),(u,d),(v,d),(v,b)]
            for pick in [(0,1,2),(0,2,3)]:
                put(group if j else "body",[p[i] for i in pick],[uv[i] for i in pick],(side,0,0))

def _title(V,U,old,put):
    # The production G and longitudinal-berth E share this curved black mask.
    # Move the title from below the projector centres up towards the wiper.
    arr=_array(old)
    p=V[arr[:,:,0]]
    z0=(p[:,:,2].min()+p[:,:,2].max())*.5
    surface=_projection(V,old,z0)
    for tri,uv in zip(p,U[arr[:,:,1]]):
        new=[surface(x*.808,z0-.196+(z-z0)*.526) for x,y,z in tri]
        put('body',[(x,y+.003,z) for x,y,z in new],uv,(0,1,0))

def _replace(name,raw,extent):
    key=name.split('_')[0]
    header,*sections=raw.split(b'\ng ')
    V=np.fromstring(header.split(b'\nv ',1)[1].split(b'\nvt ',1)[0].replace(b'\nv ',b' '),sep=' ').reshape(-1,3)
    U=np.fromstring(header.split(b'\nvt ',1)[1].split(b'\nvn ',1)[0].replace(b'\nvt ',b' '),sep=' ').reshape(-1,2)
    U[:,1]=1-U[:,1];U*=extent
    v0,t0,n0=(header.count(x)+1 for x in (b'\nv ',b'\nvt ',b'\nvn '))
    def group(g):return next(j for j,s in enumerate(sections) if s.startswith(g.encode()+b'\n'))
    olds=[]; removed=0
    for g,start,n,sha in reversed(RANGES[name]):
        j=group(g);rows=sections[j].splitlines()
        start+=next(k for k,r in enumerate(rows) if r.startswith(b'f '))
        old=rows[start:start+n]
        if hashlib.sha256(b'\n'.join(old)).hexdigest()[:20]!=sha:
            raise ValueError('Mismatched Precision geometry '+name+' '+g)
        del rows[start:start+n]
        sections[j]=b'\n'.join(rows)
        olds.append((g,old));removed+=n
    verts={}; tex={}; norms={}; extra={}
    def put(g,tri,uv,target):
        n=np.cross(np.subtract(tri[1],tri[0]),np.subtract(tri[2],tri[0]))
        if np.dot(n,target)<0:n=-n;tri=tri[::-1];uv=uv[::-1]
        n=n/np.linalg.norm(n)
        a=norms.setdefault(tuple(n.round(7)),n0+len(norms))
        row=[]
        for point,(u,v) in zip(tri,uv):
            b=verts.setdefault(tuple(np.round(point,8)),v0+len(verts))
            c=tex.setdefault((u/extent[0],1-v/extent[1]),t0+len(tex))
            row.append(f'{b}/{c}/{a}')
        extra.setdefault(g,[]).append(('f '+' '.join(row)).encode())
    if not key.startswith('crh'):
        _crest(key,V,[r for g,rs in olds for r in rs],put)
    else:
        groupname,block=olds[-1];_flanks(key,groupname,block,U,put)
        if key in ('crh2g','crh2eng'):
            _title(V,U,[r for g,rs in olds if g=='body' for r in rs],put)
    for g,new in extra.items():
        j=group(g)
        sections[j]=b'\n'.join([sections[j],*new])
    def add(tag,rows):
        return ''.join('\n'+tag+' '+' '.join(f'{x:.9f}' for x in r) for r in rows).encode()
    header=header.replace(b'\nvt ',add('v',verts)+b'\nvt ',1)
    header=header.replace(b'\nvn ',add('vt',tex)+b'\nvn ',1)+add('vn',norms)
    return b'\ng '.join([header,*sections]),removed,sum(map(len,extra.values()))

def apply(vs,read,write):
    selected={v['id'][3:]:v['models'][0] for v in vs if v['id'][3:] in RANGES}
    if selected.keys()!=RANGES.keys():raise ValueError('Missing CR300/200 or CRH1/2 cabs')
    sizes={};removed=added=0
    for name,m in selected.items():
        sheet='assets/'+m['textureResource'].replace(':','/',1)
        if sheet not in sizes:
            with Image.open(io.BytesIO(read(sheet))) as original:
                sizes[sheet]=original.size
                if sheet.endswith(('speed2.png','speed3.png')):
                    im=original.convert('RGBA')
                    if im.size not in [(4096,3104),(4096,3296)]:raise ValueError(sheet)
                    for j,col in enumerate(INK):
                        x=680+16*j;im.paste('#'+col,(x,144,x+16,160))
                    b=io.BytesIO();im.save(b,'PNG',compress_level=3);write(sheet,b.getvalue())
        stem='assets/mtr/cnrail/'+name
        raw,old,new=_replace(name,read(stem+'.obj'),sizes[sheet])
        removed+=old;added+=new;write(stem+'.obj',raw)
    return {'railway crests':6,'CRH side pairs':10,'CRH2 cab titles':4,'removed':removed,'added':added}
