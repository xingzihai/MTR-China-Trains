"""Replace the physical 0101 and Hong Kong light-rail emblems.

Inputs are the Precision body meshes after instancing, not catalogue art.
All positions are metres. The 5th-series side emblems are two instances of
one plate. Their old rods were split between body and repeat_body_6.

Photos used only as visual references:
https://www.crrcgc.cc/Portals/36/BatchImagesThumb/2022/1213/638065240175730119.JPG
https://www.mtr.com.hk/archive/corporate/en/press_release/PR-23-057-C.pdf#page=4
https://www.mtr.com.hk/archive/corporate/en/press_release/PR-20-075-C.pdf#page=4
"""
# SPDX-License-Identifier: AGPL-3.0-only
from hashlib import sha256
from math import acos, asin, cos, sin, tau, sqrt
from io import BytesIO
from PIL import Image

# Half-open face ordinals in the published OBJ. Selection was obtained by
# replaying light.py 302,332,400 and sky.py 323–324, recording triangles and
# checking all three corner coordinates. Abort on changes to the input faces.
CUTS = {
    'whsky_head': (
        (10187,10203,'83a30cbd1f1b4bf7b13b9509d049915ffb3dd97b983c58f070758d9ccd23aba1'),
        (10203,10219,'0d35c5f9194916155e13551b05eb2d17f97267c5a1c1b55df2a75c9e588b7969'),
        (10875,10891,'cac233fca3ffba31a64d3a9961525ea3fb1f8eca859459d4f2048b6df3f18e4f'),
        (10891,10907,'ec407b4a137e197cf34ebfc94a1e96fb20bbfa3e9b1d0e38e2aacbc2da130395')),
    'lr1_single': ((8061,8351,'d6061787e8ccf351b72d46b82c02a417f86b36b32994766ae5ad5a1c9a3f8c0c'),),
    'lr5_single': (
        (10,83,'ecfbd195328b682860aa5f0830184bff9a3fc885f6adcda3ef0ad3a7056c8d33'),
        (154,227,'3c1cc3a6e4c4438faa5b3c097b8c5fb2581202a0a1b13c7d882eba31b0e263f0'),
        (11791,12081,'6d790be9dffb9b817302c75b760517159521d877ca9112b754ad5d4a18c67e3b'),
        (36011,36228,'4e1e61f98707fc6220887194082bb2bfff97b4e5f0e7848622dec65df0cc304d')),
}
# Reuse existing enamel swatches, never overwrite space shared with other stock.
SAMPLES = {
    'whsky_head': ('fleet1',3040,{'blue':(1320,56), 'green':(1576,24)}),
    'lr1_single': ('fleet5',2496,{'red':(1192,72), 'white':(520,8)}),
    'lr5_single': ('fleet6',3104,{'red':(1272,24), 'white':(504,8)}),
}


def cubic(a,b,c,d,steps=12):
    for i in range(steps+1):
        t=i/steps
        s=1-t
        yield tuple(x*s**3+3*y*t*s*s+3*z*t*t*s+w*t**3 for x,y,z,w in zip(a,b,c,d))


def mtr(surface,width):
    """Roundel measured from https://www.mtr.com.hk/ch/corporate/images/logo_1.png .

    Fitted to the mark only (x=12..66, y=7..52 at the header's native scale).
    Alpha gives the oval. White coverage within the opaque field is
    (green-41)/214. Fitting the two arcs independently separates the flares
    from the straight post. Use the nearest enamel (#a72e3b) present on
    both car textures for the site's #af2948, without new atlas allocations.
    """
    rx,ry=27.229,23.050
    stem,tip,edge=2.517,15.251,14.247
    inner=(8.597,14.857)
    outer=(13.812,15.295)
    def pt(x,y,d=0):
        return surface(x*width/(2*rx),y*width/(2*rx),d)
    ring=[pt(rx*cos(j*tau/64),ry*sin(j*tau/64)) for j in range(64)]
    for i,p in enumerate(ring):
        yield 'red',[pt(0,0),ring[i-1],p]

    def root(radius,centre):
        return centre-sqrt(radius**2-stem**2)
    a,b=root(*inner),root(*outer)
    cuts=(-tip,-a,-b,b,a,tip)
    for y,Y in zip(cuts,cuts[1:]):
        yield 'white',[pt(-stem,y,.0018),pt(stem,y,.0018),
                       pt(stem,Y,.0018),pt(-stem,Y,.0018)]
    def arc(radius,centre,sx,sy):
        start=asin(stem/radius)
        stop=acos((centre-edge)/radius)
        yield pt(sx*stem,sy*root(radius,centre),.0018)
        for j in range(1,13):
            t=start+(stop-start)*j/12
            yield pt(sx*radius*sin(t),sy*(centre-radius*cos(t)),.0018)
    for sx in (-1,1):
        for sy in (-1,1):
            strip=list(zip(arc(*inner,sx,sy),arc(*outer,sx,sy)))
            for (a,b),(c,d) in zip(strip,strip[1:]):
                yield 'white',[a,b,d,c]


def valley():
    """Four opposed ribbons aligned to the 0101 nose fairing below the wiper."""
    # As in detail.urban_marks, but as physical strips with no transparent
    # rectangular patch. Each blade uses its own front and return curve.
    blades=(
        ('green',((26,438),(67,52),(574,-148),(873,163)),
                  ((26,438),(191,223),(457,151),(687,291))),
        ('blue', ((19,506),(17,840),(327,1071),(648,965)),
                  ((353,284),(144,523),(253,959),(648,965))),
        ('blue', ((890,278),(990,427),(999,641),(880,776)),
                  ((716,401),(864,520),(886,648),(880,776))),
        ('green',((435,839),(556,944),(743,933),(837,825)),
                  ((435,839),(601,813),(718,714),(800,567))))
    def point(p):
        x=(p[0]-500)*.000168
        y=1.389+(500-p[1])*.000159
        # Linear interpolation of the centre chords on the baked fairing.
        return (x,y,5.8626-.075*(y-1.394)-abs(x)*.005)
    for color,left,right in blades:
        strip=[(point(a),point(b)) for a,b in zip(cubic(*left,steps=21),cubic(*right,steps=21))]
        for (a,b),(c,d) in zip(strip,strip[1:]):
            yield color,[a,b,d,c]


def _line(prefix,coords):
    return prefix+b' '+b' '.join(f'{x:.7f}'.rstrip('0').rstrip('.').encode('ascii') for x in coords)


def _replace(key,raw):
    rows=raw.splitlines()
    ff=[i for i,row in enumerate(rows) if row.startswith(b'f ')]
    positions={}
    for a,b,stamp in CUTS[key]:
        assert b-a==ff[b-1]-ff[a]+1
        if sha256(b'\n'.join(rows[ff[a]:ff[b-1]+1])).hexdigest()!=stamp:
            raise ValueError('Unrecognised source emblem '+key)
        positions[a]=ff[a]
        for j in ff[a:b]:rows[j]=b''
    base=[sum(row.startswith(p+b' ') for row in rows) for p in (b'v',b'vt',b'vn')]
    tables=[{} for _ in base]
    def emit(i,coords):
        return tables[i].setdefault(tuple(coords),base[i]+len(tables[i])+1)
    _,height,colors=SAMPLES[key]
    def add(slot,art,axis=2,sign=1):
        faces=[]
        for color,polygon in art:
            x,y=colors[color]
            uv=emit(1,(x/4096,1-y/height))
            for j in range(2,len(polygon)):
                a,b,c=polygon[0],polygon[j-1],polygon[j]
                if len({a,b,c})<3:continue
                u,v=([r-s for r,s in zip(t,a)] for t in (b,c))
                n=[u[i]*v[k]-u[k]*v[i] for i,k in ((1,2),(2,0),(0,1))]
                length=sqrt(sum(x*x for x in n))
                if length<1e-10:continue
                if n[axis]*sign<0:
                    b,c=c,b
                    n=[-x for x in n]
                normal=emit(2,[x/length for x in n])
                faces.append(('f '+' '.join(f'{emit(0,p)}/{uv}/{normal}' for p in (a,b,c))).encode('ascii'))
        rows[positions[slot]]=b'\n'.join(faces)
    if key=='whsky_head':
        add(10187,valley())
    elif key=='lr1_single':
        add(8061,mtr(lambda x,y,z:(x,1.392+y,9.760-.011*y-.008*abs(x)+z),.355))
    elif key=='lr5_single':
        # The centre of the rolled LRV panel projects farther forward than
        # its corners. Keep the oval below the windscreen's raised black lip.
        add(11791,mtr(lambda x,y,z:(x,1.298+y,9.787+.064*y-.023*abs(x)+z),.319))
        # set6 performs the 180-degree flip onto the opposite flank, with
        # its own 6.183 m offset. Retain this group and its original pivot.
        add(36011,mtr(lambda x,y,z:(-1.438-z,1.186+y,3.0915+x),.225),0,-1)
    for prefix,table in reversed(list(zip((b'v',b'vt',b'vn'),tables))):
        i=next(j for j in reversed(range(len(rows))) if rows[j].startswith(prefix+b' '))+1
        rows[i:i]=[_line(prefix,coords) for coords in table]
    return b'\n'.join(row for row in rows if row)+b'\n'


def apply(vs,read,write):
    by_id={v['id']:v for v in vs}
    counts={}
    for key,(atlas,height,colors) in SAMPLES.items():
        primary=by_id['curban_'+key]['models'][0]
        assert primary['modelResource']==f'mtr:cnurban/{key}.obj'
        assert primary['textureResource']==f'mtr:cnurban/{atlas}.png'
        with Image.open(BytesIO(read(f'assets/mtr/cnurban/{atlas}.png'))) as page:
            assert page.size==(4096,height)
            for color,xy in colors.items():
                r,g,b,a=page.convert('RGBA').getpixel(xy) if page.mode!='RGBA' else page.getpixel(xy)
                valid={'blue':b>g>r,'green':g>b>r,'white':min(r,g,b)>225,'red':r>g+55 and r>b+55}
                if a!=255 or not valid[color]:raise ValueError((atlas,xy,color,(r,g,b,a)))
        path=f'assets/mtr/cnurban/{key}.obj'
        source=read(path)
        revised=_replace(key,source)
        write(path,revised)
        counts[key]=(source.count(b'\nf '),revised.count(b'\nf '))
    return counts
