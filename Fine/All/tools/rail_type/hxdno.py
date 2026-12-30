# SPDX-License-Identifier: AGPL-3.0-only
"""HXD end serial plates after the hxd.py calligraphy pass.

Hand-built narrow serif capitals and numerals, measured on HXD3D 0164,
HXD3C 0323 and HXD1C 6217. These are estimates, not manufacturer fonts.
The first D of HX_D is a subscript, the second one in 1D/3D is full height.
References:
https://commons.wikimedia.org/wiki/File:HXD3D_0164_at_Shoupakou_%2820180408165748%29.jpg
https://commons.wikimedia.org/wiki/File:HXD3C0323_20111017.jpg
https://commons.wikimedia.org/wiki/File:China_Railways_HXD1C_6217_20150606.jpg
"""
import hashlib
import json
from math import sqrt
from pathlib import Path
DIRECTORY = Path(__file__).resolve().parent / 'hxd_art'
PLAN = json.loads((DIRECTORY/'numberplan.json').read_text())
ART = json.loads((DIRECTORY/'digits.json').read_text())
# Number, complete line width, capital height, baseline, Z, slope, light paint.
DIMS = {
    'hxd1d': ('HXD1D0133',.825,.118,1.793,10.728,-.058,True),
    'hxd1':  ('HXD10151',.747,.125,1.785,8.341,0,False),
    'hxd1c': ('HXD1C6217',.795,.126,1.692,10.952,0,False),
    'hxd2':  ('HXD22045',.850,.115,1.555,8.847,0,False),
    'hxd3':  ('HXD30426',.794,.134,1.567,9.786,0,False),
    'hxd3c': ('HXD3C0204',.854,.128,1.560,9.784,0,False),
    'hxd3d': ('HXD3D0189',1.044,.158,1.724,10.959,0,True),
}


def raised(key,raw):
    name=key.split('_')[0]
    spans,pin=PLAN[key]
    data,groups=raw.split(b'\ng ',1)
    groups=groups.split(b'\ng ')
    digest=hashlib.sha256()
    for group,ranges in spans.items():
        i=next(j for j,g in enumerate(groups) if g.startswith(group.encode()+b'\n'))
        gname,mat,*rows=groups[i].splitlines()
        for a,b in ranges:
            digest.update(b'\n'.join(rows[a:b]))
            rows[a:b]=[None]*(b-a)
        if not any(rows):
            groups.pop(i)
            continue
        groups[i]=b'\n'.join([gname,mat]+[f for f in rows if f])
    if digest.hexdigest()!=pin:
        raise ValueError('Changed HXD lettering rows: '+key)

    positions,rest=data.split(b'\nvt ',1)
    textures,normals=rest.split(b'\nvn ',1)
    nv=positions.count(b'\nv ')
    nt=len(textures.splitlines())
    nn=len(normals.splitlines())
    newpos,newnorm,faces={},{},[]
    number,w,h,cy,cz,slope,white=DIMS[name]
    palette=((2022,1358),(2979,3270)) if white else ((2022,1201),(397,1299))
    for x,y in palette:
        textures+=b'\nvt %.9f %.9f'%((x+.5)/4096,1-(y+.5)/4096)

    def triangle(a,b,c,shade):
        ux,uy,uz=(b[i]-a[i] for i in range(3))
        vx,vy,vz=(c[i]-a[i] for i in range(3))
        n=(uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx)
        L=sqrt(sum(v*v for v in n))
        if L<1e-9:
            raise ValueError('Degenerate glyph: '+key)
        line=b'vn %.7f %.7f %.7f'%tuple(t/L for t in n)
        normal=newnorm.setdefault(line,nn+len(newnorm)+1)
        face=[]
        for pos in (a,b,c):
            line=b'v %.7f %.7f %.7f'%pos
            vert=newpos.setdefault(line,nv+len(newpos)+1)
            face.append(b'%d/%d/%d'%(vert,nt+shade,normal))
        faces.append(b'f '+b' '.join(face))

    # The cap-height and baseline of the subscript were measured at 36
    # and 74 pixels for 0164, and 14 and 30 for 0323. Keep the narrow 1.
    advances=[max(p[0] for p in ART[ch][0])*(.57 if i==2 else 1.)
              for i,ch in enumerate(number)]
    span=sum(advances)+13*(len(number)-1)
    for d in ((1,) if name in ('hxd1','hxd2') else (1,-1)):
        x0=-span/2
        for i,ch in enumerate(number):
            pts,ends,triangles=ART[ch]
            sx,sy=(.57,.48) if i==2 else (1.,1.)
            front=[(d*(x0+sx*x)*w/span,cy+sy*h*y/100,
                    d*(cz+slope*h*(sy*y/100-.5))) for x,y in pts]
            x0+=advances[i]+13
            back=[(x,y,z-d*.024)for x,y,z in front]
            for a,b,c in triangles:
                triangle(front[a],front[b],front[c],1)
            start=0
            for end in ends:
                for i in range(start,end):
                    j=i+1 if i+1<end else start
                    triangle(front[i],back[i],back[j],2)
                    triangle(front[i],back[j],front[j],2)
                start=end
    gi=next(i for i,g in enumerate(groups) if g.startswith(b'body\n'))
    groups[gi]+=b'\n'+b'\n'.join(faces)
    return (positions+b'\n'+b'\n'.join(newpos)+b'\nvt '+textures+b'\nvn '+
            normals+b'\n'+b'\n'.join(newnorm)+b'\ng '+b'\ng '.join(groups))


def apply(vs,read,write):
    base='assets/mtr/cnrail/'
    for key in PLAN:
        path=base+key+'.obj'
        write(path,raised(key,read(path)))
        # A few original front digits were instanced. Remove the obsolete
        # instance bindings together with their now-empty OBJ groups.
        extra=set(PLAN[key][0])-{'body','repeat_body_0'}
        if extra:
            prop=base+key+'.json'
            data=json.loads(read(prop))
            data['parts']=[p for p in data['parts'] if extra.isdisjoint(p['names'])]
            write(prop,json.dumps(data,ensure_ascii=False,separators=(',',':')).encode())
    return {'hxd_end_numbers':list(PLAN)}
