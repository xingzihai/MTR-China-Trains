"""Six tram fronts in the Precision urban fleet. Read the staged OBJ and atlas.

The label islands are unique by UV per car. Keep the side numbers, running
lights, glass and other marks untouched. All pairs use the same OBJ at both
ends. Artwork reference and source credits follow. Trademarks belong to their
respective owners. No photographs are embedded.

sytr.png — https://en.ccccltd.cn/images/ZJJTlogo.svg
    Official symbol and Chinese wordmark cropped separately, stacked and
    recoloured blue on dark glass per the Sanya 007 cab photograph.
bjyside.png — https://www.bjbus.com/home/images/logo.jpg?20170713102916
    Official Beijing Public Transport bilingual lockup on the body colour.
lj.png, ljbottom.png — https://geohub.ynsmhy.com/articles/3283
    Manually retraced LSRC mountain emblem and re-typeset 105.
nh.png — https://commons.wikimedia.org/wiki/File:TNH1_108_at_Kangyigongyuan_Station.jpg
    Manually retraced Nanhai emblem and re-typeset wordmark.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
from io import BytesIO
from PIL import Image
ASSETS = Path(__file__).resolve().parent / 'assets'
BASE = 'assets/mtr/cnurban/'
# Old atlas island, expected triangles, new image and its x, new width,
# height, vertical centre in metres. None removes the old ID quad entirely.
LABELS = {
    'sytr': [((2270,1512,2433,1565), 2, ('sytr',520,.159,.224,1.309))],
    'lj': [((3947,1501,4071,1554), 8, ('lj',600,.326,.204,1.357)),
           ((7,1439,236,1492), 2, ('ljbottom',750,.365,.095,.975))],
    'nh': [((2520,1510,2741,1563), 2, ('nh',968,.201,.191,1.179))],
    'bjy': [((884,1512,1093,1565),2,None),
            ((2021,2149,2692,2262), 4, ('bjyside',1076,None,None,None))],
    'njhx': [((1543,1507,1856,1560),2,None)],
    'njql': [((334,1509,647,1562),2,None)],
}


def _paint(atlas,name,x):
    art=Image.open(ASSETS/(name+'.png')).convert('RGBA')
    w,h=art.size
    y=102
    assert x>=518 and x+w<=1786 and y+h<=186
    atlas.paste(art,(x,y))
    # Extend edge texels into unused space so mipmaps cannot pick up neighbours.
    for i in range(1,6):
        atlas.paste(art.crop((0,0,1,h)),(x-i,y))
        atlas.paste(art.crop((w-1,0,w,h)),(x+w-1+i,y))
    for i in range(1,6):
        atlas.paste(atlas.crop((x-5,y,x+w+5,y+1)),(x-5,y-i))
        atlas.paste(atlas.crop((x-5,y+h-1,x+w+5,y+h)),(x-5,y+h-1+i))
    return x,y,w,h


def _patch(raw,labels,atlas):
    aw,ah=atlas.size
    rows=raw.splitlines(keepends=True)
    pos=[None]+[i for i,r in enumerate(rows) if r.startswith(b'v ')]
    tex=[None]+[i for i,r in enumerate(rows) if r.startswith(b'vt ')]
    uv={i:(float(rows[t].split()[1])*aw, (1-float(rows[t].split()[2]))*ah)
        for i,t in enumerate(tex) if i}
    faces={i:[tuple(map(int,s.split(b'/')[:2])) for s in row.split()[1:]]
           for i,row in enumerate(rows) if row.startswith(b'f ')}
    if labels is LABELS['nh']:
        # The trimmed lower edge of the ceramic band exposes the continuous
        # silver body shell. Remove only that overlaid enamel, never the shell.
        trim=[]
        for idx,f in faces.items():
            if not all(2289<uv[j][0]<2303 and 1587<uv[j][1]<1595 for _,j in f):
                continue
            points=[tuple(map(float,rows[pos[v]].split()[1:])) for v,_ in f]
            if all(abs(x)<1.02 and 1.129<=y<1.291 and z>=5.84 for x,y,z in points):
                trim.append(idx)
        if len(trim)!=139:
            raise ValueError(('Unexpected Nanhai band geometry',len(trim)))
        for idx in trim:
            rows[idx]=b''
    for (l,t,r,b),expected,dst in labels:
        island={i:((u-l)/(r-l),(v-t)/(b-t)) for i,(u,v) in uv.items()
                if l-.01<=u<=r+.01 and t-.01<=v<=b+.01}
        picked={i:f for i,f in faces.items() if any(j in island for _,j in f)}
        if len(picked)!=expected or any(j not in island for f in picked.values() for _,j in f):
            raise ValueError(('label UV island changed',l,t,len(picked),expected))
        if dst is None:
            for i in picked:
                rows[i]=b''
            continue
        name,x,width,height,mid=dst
        x,y,w,h=_paint(atlas,name,x)
        for i,(u,v) in island.items():
            rows[tex[i]]=f'vt {(x+u*w)/aw:.10f} {1-(y+v*h)/ah:.10f}\n'.encode()
        if width is None:
            continue
        vertices={v for f in picked.values() for v,_ in f}
        if any(v in vertices for i,f in faces.items() if i not in picked for v,_ in f):
            raise ValueError('Label shares a physical vertex with the body: '+name)
        points={v:tuple(map(float,rows[pos[v]].split()[1:])) for v in vertices}
        a=min(p[1] for p in points.values())
        b=max(p[1] for p in points.values())
        for v,(px,py,pz) in points.items():
            new_x=px*width/(2*max(abs(p[0]) for p in points.values()))
            new_y=mid+height*((py-a)/(b-a)-.5)
            # Continue the old label's surface slope when increasing its height.
            pz+=(new_y-py)*{'sytr':-.359,'nh':-.130,'lj':-.051,'ljbottom':.359}[name]
            rows[pos[v]]=f'v {new_x:.7f} {new_y:.7f} {pz:.7f}\n'.encode()
    return b''.join(rows)


def apply(vs,read,write):
    atlas_key=BASE+'fleet3.png'
    atlas=Image.open(BytesIO(read(atlas_key))).convert('RGBA')
    assert atlas.size==(4096,2432)
    for key,labels in LABELS.items():
        mesh=BASE+key+'_head.obj'
        write(mesh,_patch(read(mesh),labels,atlas))
    out=BytesIO()
    atlas.save(out,format='PNG',compress_level=3)
    write(atlas_key,out.getvalue())
    return '6 tram types: 3 corrected noses, 3 unsupported front IDs removed, 1 side wordmark'
