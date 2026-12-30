# SPDX-License-Identifier: AGPL-3.0-only
"""Correct fixed front decals without changing the fleet's shared atlases.

CAF: direct outline of the white SVG supplied by CAF.
DORTS: alpha trace from Taipei's engineering department, not the newer
operator wordmark. https://www.dorts.gov.taipei/cp.aspx?n=B4C4A02DC0F1271D
Kaohsiung K and Danhai's ring are manually rectified from car photographs.
The reference URLs accompany the geometry. No photo pixels are included.
"""
from hashlib import sha256
from pathlib import Path
from math import cos, sin, pi, sqrt
from io import BytesIO
import json
from PIL import Image

SLOTS = {
 'red': (8385, 'c3ac50adf2dae47fce035c77b129bae4d19469204add6f19b524e782ca4b860b'),
 'khlrt': (15209, 'e23929ddda0d664d71c4afc0063463f2f56216e7d652adb72100b11055e2d4b0'),
 'dhlrt': (16776, '0bdff31aa943d864b3b1c92c6fba8b3bc2efe40e26428319a401789b95805932'),
 'tpbr': (13084, '887335e8f1a89f062aeff2214bef30c173cedee5a8f4983ec52a9d6774f40d8f'),
 'tpyel': (12876, 'c2735d96c2190b98a6a7cdd6cb7d54d17ea5c6a61937b261e3839c32c3dedc9a'),
}
# Side plates in original OBJ order. The repeat_body templates on the VAL
# are mirrored by the original vehicle's position-definitions resource.
SIDE = {
 'red':[(90,4,'9786d0795656be720cbf7affc79cc926b0f90a012297945b0f60555a4b37a26e'),
        (372,4,'32a9193956a508fdfd71896974dfbac0d77f0b3c9e1470234df5e12bf9153e12')],
 'tpbr':[(27374,2,'e99c7d8870c309a1e7decb50cc0fe825422db9a756d2805e5db249588ffc89fd')],
 'tpbr_mid':[(5032,2,'3e1bb02eb1b18d603124344146f20d7c9b1b636b8bc5d51cc03bcd87abf9909c')],
}
# x, y, expected colour in fleet8. Existing opaque swatches only.
SAMPLES = {
 'white':(1676,1356,(243,248,247)), 'grey':(72,1364,(136,148,154)),
 'navy':(3428,1484,(40,84,130)), 'teal':(1048,1124,(16,45,55)),
 'lime':(3764,1316,(153,197,82)), 'cyan':(240,1488,(85,173,197)),
 'yellow':(3772,1520,(254,209,55)), 'green':(2812,1364,(114,197,104)),
}

def _art(key,marks):
    def label(k,col,cx,cy,w,h,z):
        for tri in marks[k]['triangles']:
            xy=[(cx+x*w,cy-y*h) for x,y in tri]
            yield col,[(x,y,z(x,y)) for x,y in xy]
    if key=='khlrt':
        # Green apron wraps round the lower nose, clear of the lamp housings.
        def apron(x,y):
            return 3.924-.058*x*x+.06*(y-.97)-1.49*(y-.97)**2
        def edge(i,y):
            x=i*.046
            return (x,y,apron(x,y))
        for i in range(-16,16):
            for y,Y in ((.833,.9),(.9,.971)):
                yield 'teal',[edge(i,y),edge(i+1,y),edge(i+1,Y),edge(i,Y)]
        yield from label('caf','white',0,.903,.255,.088,lambda x,y:apron(x,y)+.003)
        yield from label('kmrt','grey',0,1.067,.193,.155,lambda x,y:3.925-.059*x*x)
    elif key=='dhlrt':
        # Interrupted lime ring, then three separate tapered rays on black.
        def point(u,v):
            x,y=.109*u,1.288+.107*v
            t=y-1.29
            return (x,y,3.950-.282*t-.417*t*t-.16*x*x)
        def arc(i,r):
            a=(23+314*i/52)*pi/180
            return point(-.088+r*cos(a),r*sin(a))
        for i in range(52):
            yield 'lime',[arc(i,.665),arc(i,.932),arc(i+1,.932),arc(i+1,.665)]
        for col,r,s in [('cyan',.33,.19),('yellow',.148,-.027),('green',-.071,-.247)]:
            yield col,[point(-.545,-.115),point(1.022,r),point(1.022,s)]
    elif key=='tpbr':
        yield from label('dorts','navy',-.448,1.219,.426,.215,
                         lambda x,y:6.541-.033*x*x-.25*(y-1.21)**2)
        yield from label('no47','white',.793,2.727,.315,.187,
                         lambda x,y:6.335-.034*x*x-.146*(y-2.72))
    elif key=='tpyel':
        yield from label('no114','white',.774,2.732,.332,.143,
                         lambda x,y:7.862-.068*x*x-.357*(y-2.72))
    # Xingguo has a plain front. Keep the red-on-white title on its sides.

def _replace(key,raw,marks):
    rows=raw.splitlines()
    ff=[i for i,row in enumerate(rows) if row.startswith(b'f ')]
    def reserve(start,count,digest):
        old=ff[start:start+count]
        if len(old)!=count or sha256(b'\n'.join(rows[j] for j in old)).hexdigest()!=digest:
            raise ValueError('Unrecognised decal faces in '+key)
        for j in old:rows[j]=b''
        return old[0]
    if key in SLOTS:
        start,digest=SLOTS[key]
        front=reserve(start,4,digest)
    sides=[reserve(*cut) for cut in SIDE.get(key,[])]
    prefixes=[b'v ',b'vt ',b'vn ']
    offsets=[sum(r.startswith(p) for r in rows) for p in prefixes]
    tables=[{} for p in prefixes]
    def vertex(i,xyz):
        coords=tuple(round(v,7) for v in xyz)
        return tables[i].setdefault(coords,offsets[i]+len(tables[i])+1)
    def faces(artwork,axis=2,side=1):
        fresh=[]
        for col,polygon in artwork:
            u,v,_=SAMPLES[col]
            uv=vertex(1,(u/4096,1-v/1952))
            for j in range(2,len(polygon)):
                a,b,c=polygon[0],polygon[j-1],polygon[j]
                l,m=([s-t for s,t in zip(p,a)] for p in (b,c))
                n=[l[i]*m[k]-l[k]*m[i] for i,k in ((1,2),(2,0),(0,1))]
                if n[axis]*side<0:
                    b,c=c,b
                    n=[-x for x in n]
                d=sqrt(sum(x*x for x in n))
                if d<1e-11:raise ValueError('degenerate decal in '+key)
                normal=vertex(2,[x/d for x in n])
                fresh.append(('f '+' '.join(f'{vertex(0,p)}/{uv}/{normal}' for p in (a,b,c))).encode('ascii'))
        return b'\n'.join(fresh)
    if key in SLOTS:
        rows[front]=faces(_art(key,marks))
    def dors(x,y,z,w):
        for tri in marks['dorts']['triangles']:
            yield 'navy',[(x,y-v*w*.505,z-u*w*(1 if x>0 else -1)) for u,v in tri]
    if key in ('tpbr','tpbr_mid'):
        # Keep the emblem within the existing white panel between the doors.
        rows[sides[0]]=faces(dors(-1.43,1.242,-1.059 if key=='tpbr' else 0,.396),0,-1)
    elif key=='tpyel':
        # First-batch New Taipei City factory photo: emblem on both black
        # quarter panels between saloon door and front windscreen.
        for side in (-1,1):
            rows[front]+=b'\n'+faces(dors(1.434*side,2.233,5.510,.423),0,side)
    elif key=='red':
        # Reuse the original red-on-white art, now high on the leading
        # bodyside as on the CRECG photo. Remove the unverified XG01 plate.
        for slot,side in zip(sides,(-1,1)):
            xyz=[(1.438*side,2.969+dy,2.13+dz*side) for dy,dz in
                 ((.074,.393),(-.074,.393),(-.074,-.393),(.074,-.393))]
            refs=[f'{vertex(0,p)}/{34+i}/{1 if side==-1 else 2}' for i,p in enumerate(xyz)]
            rows[slot]=('f '+' '.join(refs[:3])+'\nf '+refs[0]+' '+' '.join(refs[2:])).encode()
    for p,table in reversed(list(zip(prefixes,tables))):
        i=next(j for j in reversed(range(len(rows))) if rows[j].startswith(p))+1
        rows[i:i]=[p+b' '.join(f'{v:.7f}'.rstrip('0').rstrip('.').encode() for v in coords) for coords in table]
    return b'\n'.join(r for r in rows if r)+b'\n'

def apply(vs,read,write):
    ids={v['id']:v for v in vs}
    marks=json.loads((Path(__file__).parent/'assets/marks.json').read_text(encoding='utf-8'))
    atlas='assets/mtr/cnurban/fleet8.png'
    with Image.open(BytesIO(read(atlas))) as page:
        if page.size!=(4096,1952):raise ValueError('Unexpected fleet8 dimensions')
        for col,(x,y,rgb) in SAMPLES.items():
            sample=page.getpixel((x,y))
            if sample[:3]!=rgb or sample[3]!=255:raise ValueError(('Unexpected swatch',col,sample))
    counts={}
    for key in (*SLOTS,'tpbr_mid'):
        name=key if key=='tpbr_mid' else key+'_head'
        path=f'assets/mtr/cnurban/{name}.obj'
        for car in ([name] if key=='tpbr_mid' else [name,key+'_tail']):
            v=ids['curban_'+car]['models'][0]
            if 'assets/'+v['modelResource'].replace(':','/')!=path:raise ValueError(path)
        raw=read(path)
        revised=_replace(key,raw,marks)
        write(path,revised)
        counts[key]=revised.count(b'\nf ')-raw.count(b'\nf ')
    return counts
