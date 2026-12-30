# SPDX-License-Identifier: AGPL-3.0-only
"""Fit measured Beijing cab lettering, preserving the original fleet numbers."""
from PIL import Image, ImageColor
from io import BytesIO
from pathlib import Path
import math
REF=Path(__file__).resolve().parents[2]/'detail/nose_art/logos'
# UV coordinates of the original six unique faceplate images on Precision's
# 4096 x 2528 citymap1 page. No other part of the 20 OBJ files on this page
# references them. Retain a four-pixel guard band on each tile.
WORDS = {
    'bj1':  (446, 1560, 579, 1627),
    'bj2':  (593, 1560, 726, 1627),
    'bj14': (3448, 1559, 3597, 1626),
    'bj19': (283, 1560, 432, 1627),
}
FLEET = {'bj1': (2136,1718,2340,1771), 'bj2': (3008,1718,3212,1771)}
# Match the vertical irradiance ramp of the adjoining baked silver,
# blue, or charcoal sections instead of painting a flat rectangle.
SILVER = ('b9bec1','b1b5b7')
WHITE = 'f6f5ec'
RED = 'be1f2e'
BLUE = ('214e89','1e4a82')
TITLES = {'bj1':(RED,SILVER),'bj2':(WHITE,('182028','1c222a')),
          'bj14':(WHITE,('2e353e','2a3039')),'bj19':(WHITE,('272d37','242b34'))}


def _inset(im, box, ink, ground, digits=False):
    x,y,u,v=box
    w,h=u-x,v-y
    # Invert the exact baked serial number in the original faceplate.
    # Use the highest-contrast green channel so the fine antialias is retained.
    if digits:
        old=im.crop(box).getchannel('G')
        lo,hi=old.getextrema()
        if hi-lo<145:
            raise ValueError('Damaged number on Beijing front')
        positive=old.getpixel((0,0))==lo
        mask=old.point([round(255*((i-lo if positive else hi-i)/(hi-lo))) for i in range(256)])
        # Match the thinner lettering of the two original cars.
        mask=mask.resize((w-6,round(.78*h)),Image.Resampling.LANCZOS)
    else:
        k=next(k for k,b in WORDS.items() if b==box)
        art=REF/('bj14-text.png' if k=='bj14' else k+'.png')
        mask=Image.open(art).convert('RGBA').getchannel('A')
        mask=mask.crop(mask.getbbox()).resize((w-6,h-6),Image.Resampling.LANCZOS)
    start,end=[ImageColor.getrgb('#'+c) for c in ground]
    shades=Image.new('RGBA',(1,h+8))
    for row in range(h+8):
        t=min(1,max(0,(row-4)/(h-1)))
        shades.putpixel((0,row),tuple(round(a+(b-a)*t) for a,b in zip(start,end))+(255,))
    page=shades.resize((w+8,h+8),Image.Resampling.NEAREST)
    dx,dy=(page.width-mask.width)//2,(page.height-mask.height)//2
    page.paste('#'+ink,(dx,dy,dx+mask.width,dy+mask.height),mask)
    im.paste(page,(x-4,y-4))


# Sampled from beijing.Shell.point on the two nose surfaces. The title sits
# below the left screen and clear of the wiper pivot, the number on the blue
# lower panel. Do not move the existing centre exit, windows or their seals.
DKZ = (
    (-.828,.331,1.806,1.938,
     (9.8186567,9.8221844,9.8253598,9.8279758,9.8299348),
     (9.8159899,9.8195175,9.822693,9.8253089,9.8272679)),
    (-1.040,.440,1.041,1.176,
     (9.7195644,9.7285666,9.7341819,9.7387894,9.7425949),
     (9.7351584,9.7441607,9.7497760,9.7543835,9.7581889)),
)


def _dkz_point(j,uv):
    left,top,right,bottom=(WORDS['bj2'],FLEET['bj2'])[j]
    x,w,lo,hi,a,b=DKZ[j]
    n=round((uv[0]-left)*4/(right-left))
    if n not in range(5) or uv[1] not in (top,bottom):
        raise ValueError('Unknown DKZ16 plate coordinate')
    return (x+w*n/4,lo,a[n]) if uv[1]==bottom else (x+w*n/4,hi,b[n])


def _vec(prefix,xyz):
    return prefix+b' '+b' '.join(('%.9f'%i).rstrip('0').rstrip('.').encode() for i in xyz)


def _edit_body(raw,key):
    # Read the baked face boundaries, checking both world coordinates and UVs.
    # The side belt shares this pigment and must keep its original UV indices.
    lines=raw.splitlines()
    points=[None]
    vrows=[None]
    tex=[None]
    last_vt=last_normal=ncount=0
    for i,row in enumerate(lines):
        if row.startswith(b'v '):
            points.append(tuple(map(float,row.split()[1:])))
            vrows.append(i)
        elif row.startswith(b'vt '):
            u,v=map(float,row.split()[1:])
            tex.append((round(u*4096,2),round((1-v)*2528,2)))
            last_vt=i
        elif row.startswith(b'vn '):
            ncount+=1
            last_normal=i
    if last_normal<=last_vt or ncount==0:
        raise ValueError('Unexpected Beijing OBJ table order')
    first=key=='bj1'
    du,dv=(-172,0) if first else (-2044,120)
    map_uv={}
    normals={}
    moved={}
    count=0
    group=None
    for i,row in enumerate(lines):
        if row.startswith(b'g '):
            group=row[2:]
        if group!=b'body' or not row.startswith(b'f '): continue
        if points[int(row.split(b'/',1)[0][2:])][2]<8.90:continue
        f=[list(map(int,t.split(b'/'))) for t in row.split()[1:]]
        uv=[tex[t] for v,t,n in f]
        if first:
            band=all(2459<x<2490 and 1852<y<1876 for x,y in uv)
            band=band and all(1.339<=points[v][1]<=1.651 and points[v][2]>8.90 for v,t,n in f)
        else:
            band=all(2281<x<2319 and 1852<y<1876 for x,y in uv)
            band=band and all(1.024<=points[v][1]<=1.329 and points[v][2]>9.41 for v,t,n in f)
        if band:
            for r in f:
                x,y=tex[r[1]]
                r[1]=map_uv.setdefault((x+du,y+dv),len(tex)+len(map_uv))
            count+=1
        elif not first:
            for j,(l,t,r,b) in enumerate((WORDS['bj2'],FLEET['bj2'])):
                if all(l<=x<=r and t<=y<=b for x,y in uv):break
            else:continue
            for index,pt in zip(f,uv):
                moved[index[0]]=_dkz_point(j,pt)
            # Match the measured facet slope rather than keeping the
            # normal of the former centre hatch.
            pts=[moved[q[0]] for q in f]
            l,r=min(p[0] for p in pts),max(p[0] for p in pts)
            x0,w,lo,hi,lower,upper=DKZ[j]
            col=round((l-x0)*4/w)
            dx=(lower[col+1]-lower[col])/(r-l)
            dy=(upper[0]-lower[0])/(hi-lo)
            L=math.sqrt(1+dx*dx+dy*dy)
            normal=(-dx/L,-dy/L,1/L)
            for index in f:
                index[2]=normals.setdefault(normal,ncount+1+len(normals))
        else:continue
        lines[i]=b'f '+b' '.join(b'%d/%d/%d'%tuple(q) for q in f)
    if (count,len(moved))!=((206,0) if first else (198,20)):
        raise ValueError(('Unexpected Beijing face selection',key,count,len(moved)))
    for i,p in moved.items():
        lines[vrows[i]]=_vec(b'v',p)
    lines[last_normal+1:last_normal+1]=[_vec(b'vn',k) for k in normals]
    lines[last_vt+1:last_vt+1]=[_vec(b'vt',(x/4096,1-y/2528)) for x,y in map_uv]
    return b'\n'.join(lines)+b'\n'


def apply(vs,read,write):
    """Apply once to the canonical v1.3.0 stock, before adding new emblems."""
    model={v['id']:v['models'][0] for v in vs if v['id'].startswith('cmetro_bj')}
    main=model['cmetro_bj1_head']
    page='assets/'+main['textureResource'].replace(':','/',1)
    with Image.open(BytesIO(read(page))) as source:
        im=source.convert('RGBA')
    if im.size!=(4096,2528):
        raise ValueError('Unexpected citymap1 dimensions')
    # Check the two original tiles before reusing their serial masks.
    if (im.getpixel(FLEET['bj1'][:2])[:3],im.getpixel(FLEET['bj2'][:2])[:3])!=((191,38,50),(228,232,229)):
        raise ValueError('Beijing numbering already replaced or unexpected source pack')
    updates={}
    for key,box in WORDS.items():
        m=model['cmetro_'+key+'_head']
        if m['textureResource']!=main['textureResource']:
            raise ValueError('Unexpected Beijing atlas')
        _inset(im,box,*TITLES[key])
        if key in FLEET:
            _inset(im,FLEET[key],RED if key=='bj1' else WHITE,SILVER if key=='bj1' else BLUE,True)
            obj='assets/'+m['modelResource'].replace(':','/',1)
            updates[obj]=_edit_body(read(obj),key)
    buf=BytesIO()
    im.save(buf,format='PNG',compress_level=3)
    updates[page]=buf.getvalue()
    for name,content in updates.items():
        write(name,content)
    return dict(titles=4,numbers=2,nose_panels=404)
