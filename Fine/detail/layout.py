"""Final texture layout. Move complete tiles, including their bleed padding.

During modelling, a texture often arrives before the size of the next one
is known. At publication time the complete list is available. A second
lossless pass can release empty rows without downscaling the artwork.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import numpy as np
from PIL import Image


def reserve(free,w,h):
    """Split maximal empty rectangles around a bottom-left allocation."""
    candidates=[(t,l) for l,t,r,b in free if r-l>=w and b-t>=h]
    if not candidates:raise ValueError(f'No room for tile {w}x{h}')
    y,x=min(candidates)
    right,bottom=x+w,y+h
    pool=[]
    for l,t,r,b in free:
        if x>=r or right<=l or y>=b or bottom<=t:
            pool.append((l,t,r,b))
            continue
        # Even the smallest image includes 12 pixels of padding.
        if x-l>=13:pool.append((l,t,x,b))
        if r-right>=13:pool.append((right,t,r,b))
        if y-t>=13:pool.append((l,t,r,y))
        if b-bottom>=13:pool.append((l,bottom,r,b))
    free.clear()
    for l,t,r,b in sorted(pool,key=lambda z:-(z[2]-z[0])*(z[3]-z[1])):
        if not any(L<=l and T<=t and R>=r and B>=b for L,T,R,B in free):
            free.append((l,t,r,b))
    return x,y


def arrange(width,rects):
    ranking=sorted(range(len(rects)),key=lambda i:(-rects[i][3],-rects[i][2]))
    free=[(0,192,width,8192)]
    layout=[None]*len(rects)
    used=192
    for i in ranking:
        _,_,w,h=rects[i]
        x,y=reserve(free,w,h)
        layout[i]=x,y
        used=max(used,y+h)
    return used,layout


def crop(page):
    """Freeze atlas dimensions and UVs after writing all vehicles on it."""
    if not page.stock:return
    width=page.width
    prior=(page.y+63)//64*64
    rects=page.rectangles
    assert len(rects)==len(page.tiles)
    used,packed=arrange(width,rects)
    height=max(1024,(used+63)//64*64)
    if prior<=height:
        packed=[(l,t) for l,t,w,h in rects]
        height=max(1024,prior)
    if height>4096:raise ValueError(f'Atlas too tall after lossless packing: {height}')
    # Slots above the artwork are reserved for swatches and author plates.
    # Each image has six pixels of bleed padding. A four-pixel cell can
    # unambiguously identify the owner of every UV including the borders.
    owner=np.zeros(((page.height+3)//4,(width+3)//4),dtype='uint16')
    shift=np.zeros((1+len(rects),2),'i4')
    seen=Image.new('1',(width,height))
    maps=(Image.new('RGBA',(width,height),'#e1e5e8'),
          Image.new('RGB',(width,height),(128,128,46)))
    old=(page.image,page.response)
    for src,dst in zip(old,maps):
        dst.paste(src.crop((0,0,width,192)),(0,0))
    for i,((l,t,w,h),(x,y)) in enumerate(zip(rects,packed),1):
        cell=owner[(t+3)//4:(t+h)//4,(l+3)//4:(l+w)//4]
        assert not cell.any() and x>=0 and y>=192 and x+w<=width and y+h<=height
        cell[:]=i
        shift[i]=(x-l,y-t)
        target=x,y,x+w,y+h
        if seen.crop(target).getbbox():raise ValueError(f'Overlapping atlas tiles at {x},{y}')
        seen.paste(255,target)
        for src,dst in zip(old,maps):
            tile=src.crop((l,t,l+w,t+h))
            dst.paste(tile,(x,y))
            if tile.tobytes()!=dst.crop(target).tobytes():
                raise ValueError('A colour or material tile was modified')
    for path in page.objects:
        prefix,rest=path.read_bytes().split(b'\nvt ',1)
        coords,suffix=rest.split(b'\nvn ',1)
        uv=np.fromstring(coords.replace(b'\nvt ',b' '),dtype='f8',sep=' ').reshape(-1,2)
        pos=(uv*([width,-page.height]))+[0,page.height]
        cells=(pos//4).astype(int)
        ids=owner[cells[:,1],cells[:,0]]
        if not np.all((pos[:,1]<192)==(ids==0)):
            raise ValueError(f'UV outside padded texture in {path.name}')
        converted=(pos+shift[ids]-[0,height])/[width,-height]
        if converted.min()<=0 or converted.max()>=1:raise ValueError('UV out of bounds')
        coords=b'\nvt '.join((f'{u:.8f} {v:.8f}').encode('ascii') for u,v in converted)
        # Check actual coordinates in units of the source texel, also for
        # cropped single-pixel paint samples and reused glass ramps.
        out=np.fromstring(coords.replace(b'\nvt ',b' '),dtype='f8',sep=' ').reshape(-1,2)
        error=out*[width,-height]+[0,height]-shift[ids]-pos
        if np.max(abs(error))>.0001:raise ValueError('Texture coordinate precision lost')
        path.write_bytes(prefix+b'\nvt '+coords+b'\nvn '+suffix)
    page.image,page.response=maps
    page.y=page.height=height
    page.objects.clear()
    print('Texture layout',width,'x',height,'rows saved',prior-height)
