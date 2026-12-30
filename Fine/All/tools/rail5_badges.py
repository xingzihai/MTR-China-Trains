# SPDX-License-Identifier: AGPL-3.0-only
"""Legacy locomotive insignia on the v1.3.0 geometry.

The railway mark is shared with rail4_badges and derived from the operator's
12306 header. Use each model's existing, opaque enamel pigment. DF11G's
tapered lines are geometry, not a photograph. Dimensions in metres are
photo-guided fits to the game bodies. Only the listed OBJ parts are touched.
"""
from math import sin,pi
from hashlib import sha256
from rail4_badges import stamp

# Ordered triangle ranges, exterior-facing sign, pigment index, geometry pin.
# First four entries replace the mark; DF11G retains the original glyph UVs.
PARTS = {
    'ss9g': (((588,674,1),(2337,2423,-1)),2533,'a939c60f32806f8f'),
    'df4b': (((3526,3618,-1),(5529,5621,1)),5082,'96e52828066da134'),
    'df4d': (((3407,3499,-1),(5265,5357,1)),5068,'59c1987c6484a8b8'),
    'df11': (((120,166,-1),(442,488,1)),2203,'194254f8cf11fbba'),
    'df11g': (((4784,4786,-1),(5058,5060,1)),None,'ad72dba987d28796'),
}


def surface(key,s,x,y):
    if key=='ss9g':
        # The white mark follows the inclined red nose.
        return s*x*.137,2.312+y*.137,s*(10.4624-.301*y*.137)
    if key=='df4b':
        return s*x*.419,2.043+y*.419,s*10.259
    if key=='df4d':
        # Clear the V where both burgundy wings converge above the ID.
        return s*x*.323,2.087+y*.323,s*10.344
    if key=='df11':
        return s*1.436,2.076+y*.351,-.04-s*x*.351
    if key=='df11g':
        return s*1.429,y,-.80-s*x
    raise KeyError(key)


def ribbons():
    """Two rising tapered arcs beneath the DF11G '跨越' wordmark."""
    for x0,x1,y0,ym,y1,start,end in [
        (-.725,.340,1.797,2.046,1.901,.074,.004),
        (-.657,.765,1.712,2.001,1.789,.084,.004),
    ]:
        points=[]
        faces=[]
        for k in range(29):
            t=k/28; u=1-t
            x=x0*u+x1*t
            y=y0*u*u+2*ym*u*t+y1*t*t
            width=u*start+t*end
            points.extend(((x,y-width),(x,y)))
            if k:
                i=k*2-2
                faces.extend(((i,i+2,i+1),(i+1,i+2,i+3)))
        yield points,faces


def wings(key,rows,indices,vrows):
    # The old foot of each DF4 emblem included six more faces in the
    # repeated cab part. Remove those too and adjust the livery behind it.
    a,b,pin,base,foot={
       'df4b':(16630,16712,'7a6e6cf2c28039c4',17374,'e37fe1602a159a27'),
       'df4d':(16585,16650,'ccb3c9a6255a9b3f',17256,'f3b107a81393716f')
    }[key]
    strips=indices[a:a+48]+indices[b:b+48]
    remnants=indices[base:base+6]
    for part,h in ((strips,pin),(remnants,foot)):
        if sha256(b'\n'.join(rows[i] for i in part)).hexdigest()[:16]!=h:
            raise ValueError('Unexpected DF4 repeat geometry: '+key)
    for row in remnants:
        rows[row]=None
    for vid in {int(tok.split(b'/')[0]) for r in strips for tok in rows[r].split()[1:]}:
        line=vrows[vid-1]
        x,y,z=map(float,rows[line].split()[1:])
        if key=='df4b':
            # The white foot must stand free below the mint chevron.
            y+=.147*max(0.,1-abs(x)/1.165)**2
        elif y<2.29:
            t=max(0.,min(1.,(abs(x)-.265)/.84))
            y=1.825+.315*sin(t*pi/2)**2
        rows[line]=b'v %.7f %.7f %.7f'%(x,y,z)


def retouch(key,raw):
    cuts,uv,pin=PARTS[key]
    rows=raw.splitlines()
    indices=[i for i,row in enumerate(rows) if row.startswith(b'f ')]
    focus=b'\n'.join(rows[i] for a,b,s in cuts for i in indices[a:b])
    if sha256(focus).hexdigest()[:16]!=pin:
        raise ValueError('Unexpected locomotive geometry: '+key)
    vrows=[i for i,row in enumerate(rows) if row.startswith(b'v ')]
    if key in ("df4b","df4d"):
        wings(key,rows,indices,vrows)
    nv=len(vrows)
    verts=[]
    if key=='df11g':
        # Pigment from inside the existing opaque text stroke of this tile.
        uvrows=[i for i,row in enumerate(rows) if row.startswith(b'vt ')]
        uv=len(uvrows)+1
        rows[uvrows[-1]]+=b'\nvt %.10f %.10f' % (616.5/4096,1-2411.5/4096)
    for a,b,s in cuts:
        normal=int(rows[indices[a]].split()[1].split(b'/')[2])
        new=[]
        if key=='df11g':
            # Each label has four unshared vertices. Correct the overly wide
            # aspect and free the space under the words for the two arcs.
            for i in indices[a:b]:
                new.append(rows[i])
            corners={int(term.split(b'/')[0]) for face in new for term in face.split()[1:]}
            if len(corners)!=4:
                raise ValueError('Unexpected DF11G label')
            for corner in corners:
                line=vrows[corner-1]
                x,y,z=map(float,rows[line].split()[1:])
                rows[line]=b'v %.7f %.7f %.7f'%(x,1.957+(y-1.864)*1.04,-.8+(z+.8)*.55)
        for curve,faces in (ribbons() if key=='df11g' else stamp()):
            offset=nv+len(verts)+1
            verts.extend(b'v %.7f %.7f %.7f'%surface(key,s,x,y) for x,y in curve)
            for face in faces:
                new.append(b'f '+b' '.join(b'%d/%d/%d'%(offset+i,uv,normal) for i in face))
        rows[indices[a]]=b'\n'.join(new)
        for i in indices[a+1:b]:
            rows[i]=None
    rows[vrows[-1]]+=b'\n'+b'\n'.join(verts)
    return b'\n'.join(r for r in rows if r is not None)+b'\n'


def df8b(raw):
    """0154: copy the real front number relief onto four side plates.

    Side lettering is taken directly from this same model, preserving the
    subscript 8. The central symbol fits in the unoccupied bay between the
    speed text and vent; retain the current livery and working door parts.
    """
    rows=raw.splitlines()
    vi=[i for i,row in enumerate(rows) if row.startswith(b'v ')]
    fi=[i for i,row in enumerate(rows) if row.startswith(b'f ')]
    plates=[fi[a] for a in (3183,3241,5044,5101)]
    glyphs=[rows[i] for i in fi[16050:17035] if rows[i].count(b'/4496/')==3]
    old=[rows[j] for a in (3183,3241,5044,5101) for j in fi[a:a+2]]
    if (sha256(b'\n'.join(old)).hexdigest()[:16]!='5dd0fe41dffd0e1b' or
        sha256(b'\n'.join(glyphs)).hexdigest()[:16]!='a8584464904202a1'):
        raise ValueError('Unexpected DF8B number plate geometry')
    verts=[]
    for i in plates:
        origin=rows[i].split()[1]
        vx,_,normal=map(int,origin.split(b'/'))
        x,y,z=map(float,rows[vi[vx-1]].split()[1:])
        s=1 if x>0 else -1
        z0=9.378 if z>0 else -9.378
        new=[]
        for j in (i,i+1):
            new.append(b'f '+b' '.join(b'%s/4494/%d'%(term.split(b'/')[0],normal)
                                       for term in rows[j].split()[1:]))
        mapping={}
        for face in glyphs:
            tri=[]
            for term in face.split()[1:]:
                idx=int(term.split(b'/')[0])
                if idx not in mapping:
                    u,h,_=map(float,rows[vi[idx-1]].split()[1:])
                    verts.append(b'v %.7f %.7f %.7f'%(s*1.435,1.975+(h-2.11)*.91,z0+s*u))
                    mapping[idx]=len(vi)+len(verts)
                tri.append(b'%d/4496/%d'%(mapping[idx],normal))
            new.append(b'f '+b' '.join(tri))
        if z0>0:
            for curve,faces in stamp():
                off=len(vi)+len(verts)+1
                verts.extend(b'v %.7f %.7f %.7f'%(s*1.431,1.966+h*.323,.942-s*u*.323)
                             for u,h in curve)
                for tri in faces:
                    new.append(b'f '+b' '.join(b'%d/4496/%d'%(off+k,normal) for k in tri))
        rows[i]=b'\n'.join(new)
        rows[i+1]=None
    rows[vi[-1]]+=b'\n'+b'\n'.join(verts)
    return b'\n'.join(row for row in rows if row is not None)+b'\n'


def apply(vs,read,write):
    result={}
    for key in (*PARTS,'df8b'):
        name='assets/mtr/cnrail/'+key+'.obj'
        raw=read(name)
        updated=df8b(raw) if key=='df8b' else retouch(key,raw)
        write(name,updated)
        result[key]=updated.count(b'\nf ')-raw.count(b'\nf ')
    return result
