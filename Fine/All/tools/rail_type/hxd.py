# SPDX-License-Identifier: AGPL-3.0-only
"""Restore the seven HXD families' 和谐 body lettering and raised ends.

The two filled glyph outlines in hxd_art/he_xie.json come from the legible
painted name on HXD1C 6217, not a substituted font. Source and reference:
https://commons.wikimedia.org/wiki/File:China_Railways_HXD1C_6217_20150606.jpg
The photo is not embedded. Mask at 1920 width: crop (1114,528,1298,616),
R-G chroma at 69 after 0.84 px Gaussian smoothing. Deskew each glyph before
mapping it to the width and height observed on each locomotive. JSON tuples
are character, points, loop ends including counters, and triangle indices.
"""
import hashlib
from io import BytesIO
import json
from math import sqrt
from pathlib import Path
from PIL import Image, ImageDraw

DIRECTORY = Path(__file__).resolve().parent / 'hxd_art'
PLAN = json.loads((DIRECTORY/'plan.json').read_text())
ART = json.loads((DIRECTORY/'he_xie.json').read_text())
# Center half-spacing, glyph width, height, elevation, Z, slope, enamel type.
# HXD3C and HXD3D flank their rail emblem. Others carry one central word.
DIMS = {
    'hxd1d': (.152,.231,.153,2.054,10.709,-.135,True),
    'hxd1':  (.146,.228,.151,2.055,8.341,0,False),
    'hxd1c': (.141,.225,.154,1.969,10.952,0,False),
    'hxd2':  (.115,.180,.099,2.188,8.847,0,False),
    'hxd3':  (.135,.224,.134,1.821,9.786,0,False),
    'hxd3c': (.392,.268,.166,2.141,9.784,0,False),
    'hxd3d': (.333,.256,.182,2.112,10.959,0,True),
}
# The four remaining tiles are the colours used over HXD2's
# ribbed panels. Leave all original ID numbers and the relief grid intact.
SIDE = [(1228+i*146,2394,132) for i in range(4)]
# Flat sides use unbacked vector contours to avoid rectangular colour shifts.
# Centre along train, local Z offset, elevation, width, height, X.
WALL = {
    'hxd1d': (0,1.278,2.5595,2.89,.967,1.429),
    'hxd1': (-1.6,1.278,2.5595,2.89,.967,1.429),
    'hxd1c': (0,1.529,2.916,2.965,.958,1.430),
    'hxd3': (0,1.58,2.514,2.245,.848,1.429),
    'hxd3c': (0,1.56,2.5325,2.58,.935,1.427),
    'hxd3d': (0,1.72,2.520,2.68,.96,1.424),
}


def side_labels(png):
    img=Image.open(BytesIO(png)).convert('RGBA')
    if img.size!=(4096,4096):
        raise ValueError('Unexpected mainline atlas')
    for x,y,w in SIDE:
        section=img.crop((x,y,x+w,y+66))
        colors=sorted(section.getcolors(20000),reverse=True)
        bg=colors[0][1]
        fg=colors[1][1]
        if abs(fg[1]-bg[1])<90:
            raise ValueError('HXD lettering tile has moved')
        tile=Image.new('RGBA',(w*5,66*5),bg)
        pen=ImageDraw.Draw(tile)
        for index,pts,ends,_ in ART:
            cx=w*(.27 if index==0 else .73)
            a=0
            for b in ends:
                pen.polygon([(round(5*(cx+.391*w*u)),round(5*(33-58*v))) for u,v in pts[a:b]],
                            fill=bg if a else fg)
                a=b
        img.paste(tile.resize((w,66),Image.Resampling.LANCZOS),(x,y))
    stream=BytesIO()
    img.save(stream,'PNG',compress_level=4)
    return stream.getvalue()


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
        groups[i]=b'\n'.join([gname,mat]+[f for f in rows if f])
    if digest.hexdigest()!=pin:
        raise ValueError('Changed HXD lettering rows: '+key)

    positions,rest=data.split(b'\nvt ',1)
    textures,normals=rest.split(b'\nvn ',1)
    nv=positions.count(b'\nv ')
    nt=len(textures.splitlines())
    nn=len(normals.splitlines())
    newpos,newnorm,faces={},{},[]
    offset,w,h,cy,cz,slope,white=DIMS[name]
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

    for d in ((1,) if name in ('hxd1','hxd2') else (1,-1)):
        for index,pts,ends,triangles in ART:
            cx=(2*index-1)*offset
            front=[(d*(cx+w*x),cy+h*y,d*(cz+slope*h*y)) for x,y in pts]
            back=[(x,y,z-d*.022)for x,y,z in front]
            for a,b,c in triangles:
                triangle(front[a],front[b],front[c],1)
            start=0
            for end in ends:
                for i in range(start,end):
                    j=i+1 if i+1<end else start
                    triangle(front[i],back[i],back[j],2)
                    triangle(front[i],back[j],front[j],2)
                start=end
    if name in WALL:
        center,zoff,elevation,span,height,xout=WALL[name]
        for d in (1,-1):
            for index,pts,ends,triangles in ART:
                origin=center+d*(zoff+(1-2*index)*span*.212)
                points=[(d*xout,elevation+height*.889*v,origin-d*span*.349*u)
                        for u,v in pts]
                for a,b,c in triangles:
                    triangle(points[a],points[b],points[c],1)
    gi=next(i for i,g in enumerate(groups) if g.startswith(b'body\n'))
    groups[gi]+=b'\n'+b'\n'.join(faces)
    return (positions+b'\n'+b'\n'.join(newpos)+b'\nvt '+textures+b'\nvn '+
            normals+b'\n'+b'\n'.join(newnorm)+b'\ng '+b'\ng '.join(groups))


def apply(vs,read,write):
    base='assets/mtr/cnrail/'
    for key in PLAN:
        path=base+key+'.obj'
        write(path,raised(key,read(path)))
    path=base+'mainline.png'
    write(path,side_labels(read(path)))
    return {'hxd_raised':list(PLAN),'side_name_tiles':len(SIDE)}
