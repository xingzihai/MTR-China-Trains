# SPDX-License-Identifier: AGPL-3.0-only
"""Two evidence-based cab number corrections for the packaged v1.3.0 meshes.

Tianjin DKZ9 number 123: https://commons.wikimedia.org/wiki/File:123_leaving_Benxilu_(20251003152551).jpg
Shijiazhuang first batch: https://www.crrcgc.cc/ts/2016-07/18/article_76FE2D277D78447298B72485F90304EB.html
Keep the model's own 01008 number and use the reference for placement only.
"""
from io import BytesIO
from math import hypot
from PIL import Image

# These two private number UVs each occur on exactly two triangles on their page.
TILES = {'tj1': (2719,1699,2883,1752), 'sjz1': (1804,1665,2008,1718)}

def _number(raw, key):
    with Image.open(BytesIO(raw)) as src:
        if src.size != (4096,2336):
            raise ValueError('Unexpected atlas size for '+key)
        page=src.convert('RGBA')
    x,y,X,Y=TILES[key]
    tile=page.crop((x,y,X,Y))
    if key=='tj1':
        low,high=52,233
        base,letters='#c62138','#f6f3ed'
    else:
        low,high=36,237
        base,letters='#9b9fa3','#131c21'
    ink=tile.getchannel('R')
    if abs(ink.getpixel((0,0))-low)>5 or ink.getextrema()[1]<high:
        raise ValueError('Unexpected fleet number or already patched: '+key)
    mask=ink.point([round(255*max(0,min(1,(r-low)/(high-low)))) for r in range(256)])
    # Both numbers have a six-pixel bleed. Stay inside their original border.
    page.paste(base,(x-4,y-4,X+4,Y+4))
    page.paste(letters,(x,y,X,Y),mask)
    out=BytesIO()
    page.save(out,format='PNG',compress_level=3)
    return out.getvalue()

def _mesh(raw,key):
    rows=raw.splitlines()
    tj=key=='tj1'
    first=17205 if tj else 13732
    tag=b'vt ' if tj else b'vn '
    insert=[i for i,r in enumerate(rows) if r.startswith(tag)]
    extra=len(insert)+1
    if tj:
        # Read a flat red point inside the *private* 123 tile for its supporting
        # beam. Do not change any shared steel swatch or any other car part.
        attr=b'vt %.9f %.9f'%(2722/4096,1-1702/2336)
    else:
        # Tangent to the silver skirt at 0.9905..1.071 m, 4 mm off the shell.
        slope=(11.778-11.7421064)/(1.071-.9905)
        unit=hypot(1,slope)
        attr=b'vn 0 %.9f %.9f'%(-slope/unit,1/unit)
    idx=moved=faces=beam=0
    for i,line in enumerate(rows):
        if line.startswith(b'v '):
            idx+=1
            if not first<=idx<first+4: continue
            x,y,z=map(float,line.split()[1:])
            if tj:
                if abs(z-9.372)>.0001 or abs(abs(x)-.20168)>.0001:
                    raise ValueError('Unexpected DKZ9 plate')
                x=.121 if x>0 else -.121
            else:
                if not (1.70<y<1.80 and 11.88<z<11.89 and abs(abs(x)-.21496)<.0001):
                    raise ValueError('Unexpected Shijiazhuang plate')
                y=1.071 if y>1.748 else .9905
                z=11.7461064+(y-.9905)*slope
                x=.183 if x>0 else -.183
            rows[i]=b'v %.7f %.7f %.7f'%(x,y,z)
            moved+=1
        elif line.startswith(b'f '):
            tri=[list(map(int,s.split(b'/'))) for s in line.split()[1:]]
            if any(first<=a<first+4 for a,b,c in tri):
                if not all(first<=a<first+4 and b==a-first+(1077 if tj else 1126) for a,b,c in tri):
                    raise ValueError('Shared number vertices in '+key)
                faces+=1
                if tj: continue
                for v in tri: v[2]=extra
            elif tj and all(17197<=a<=17204 for a,b,c in tri):
                beam+=1
                for v in tri: v[1]=extra
            else:
                continue
            rows[i]=b'f '+b' '.join(b'%d/%d/%d'%tuple(v) for v in tri)
    if (moved,faces,beam)!=(4,2,12 if tj else 0):
        raise ValueError(('Unexpected fleet number mesh',key,moved,faces,beam))
    rows.insert(insert[-1]+1,attr)
    return b'\n'.join(rows)+b'\n'

def apply(vs,read,write):
    """Apply after the operator logos, before the side decals."""
    models={v['id']:v['models'][0] for v in vs if v['id'] in ('cmetro_tj1_head','cmetro_sjz1_head')}
    updates={}
    for key in TILES:
        m=models['cmetro_'+key+'_head']
        tex='assets/'+m['textureResource'].replace(':','/',1)
        obj='assets/'+m['modelResource'].replace(':','/',1)
        updates[tex]=_number(read(tex),key)
        updates[obj]=_mesh(read(obj),key)
    for name,data in updates.items():
        write(name,data)
    return dict(numbers=2,lowered=1,red_beams=1)
