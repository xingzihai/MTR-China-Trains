"""Surface sampling from the archived CC0 PBR texture sets.
The MTR OBJ renderer accepts base colour including alpha. Its baked layer
keeps the original livery. The WebGL gallery also consumes a linear XY/R atlas.
"""
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[1]/'assets'/'textures'
@lru_cache(None)
def sample(kind):
    def read(channel,mode):
        with Image.open(ROOT/(kind+'_'+channel+'.jpg')) as im:
            return im.convert(mode)
    w={'fabric':144,'wood':184,'leather':144,'rubber':160,'metal':144}[kind]
    # Preserve visible fibre and metal grain by taking a close-up for seating.
    def pixels(chan,mode='RGB'):
        im=read(chan,mode)
        area={'fabric':418,'leather':460,'metal':530,'rubber':430,'wood':856}[kind]
        left=(im.width-area)//2
        im=im.crop((left,60,left+area,60+area))
        return np.asarray(im.resize((w,w),Image.Resampling.LANCZOS),dtype='f')
    color=pixels('diff')
    normal=pixels('nor_gl')
    rough=pixels('rough','L')/255.
    # Angular micro-shading is gentle, avoiding a fixed highlight on the whole shell.
    d=(color/(color.mean(axis=(0,1))+.001)-1)
    n=(normal-127.5)/127.5
    light=-.17*n[:,:,0]+.22*n[:,:,1]+.235*(n[:,:,2]-n[:,:,2].mean())
    g={'rubber':.48,'fabric':1.40,'wood':.92,'leather':.8,'metal':1.35}[kind]
    v=np.clip(1+d*g+light[:,:,None]*1.45,.50,1.57)
    if kind=='metal':
        rough=np.clip(rough*.77,.18,.88)
        v+=.05*np.sin(np.linspace(0,6.283,w)[:,None,None])
    response=normal.copy()
    response[:,:,2]=(153 if kind=='metal' else 6)+rough*94
    return v,Image.fromarray(response.clip(0,255).astype('uint8'))

def pad(dest,im,x,y):
    w,h=im.size
    dest.paste(im,(x,y))
    for t in range(1,6):
        dest.paste(im.crop((0,0,w,1)),(x,y-t))
        dest.paste(im.crop((0,h-1,w,h)),(x,y+h+t-1))
        dest.paste(im.crop((0,0,1,h)),(x-t,y))
        dest.paste(im.crop((w-1,0,w,h)),(x+w+t-1,y))
    for dx,i in ((-5,0),(w,w-1)):
        for dy,j in ((-5,0),(h,h-1)):
            dest.paste(im.getpixel((i,j)),(x+dx,y+dy,x+dx+5,y+dy+5))

def texture(atlas,c,pts):
    key=('pbr',c)
    if key not in atlas.tiles:
        ink,kind=c.split('@')
        values,resp=sample(kind)
        base=np.array(list(bytes.fromhex(ink)),dtype='f')
        assert base.size==3,(c,pts)
        rgb=np.clip(base*values,0,255).astype('uint8')
        im=Image.fromarray(rgb).convert('RGBA')
        corners=atlas.tile(key,im)
        x=round(corners[0][0]*atlas.width)-1
        y=round((1-corners[0][1])*atlas.height)-1
        pad(atlas.response,resp,x,y)
    tl,_,br,_=atlas.tiles[key]
    # Two longest projected axes preserve the grain on horizontal pads, vertical
    # panels and wood slats. Uniform texture scale until a panel spans a full tile.
    ext=[]
    for axis in (2,0,1):
        vals=[p[axis] for p in pts]
        ext.append((max(vals)-min(vals),axis,min(vals)))
    ext.sort(reverse=True)
    output=[]
    for p in pts:
        q=[]
        for j,(length,axis,minimum) in enumerate(ext[:2]):
            scale=max(.47 if '@wood' in c else .815,length)
            f=(p[axis]-minimum)/scale+.5*(1-length/scale)
            if axis==1:f=1-f
            q.append(tl[j]+f*(br[j]-tl[j]))
        output.append(tuple(q))
    return output

@lru_cache(maxsize=4096)
def pigment(base):
    """16 by 16 protected patch. X controls contact light. Y gives a
    restrained cool-sky / warm-ground tint. This is a base colour, not a
    specular highlight tied to one particular camera position.
    """
    x=(np.arange(16,dtype='f')-7.5)[None,:,None]
    y=(np.arange(16,dtype='f')-7.5)[:,None,None]
    color=np.array(tuple(base[:3]),dtype='f')
    if len(base)==4:
        # Absorbing laminated glass, brighter and cooler at the top.
        c=color*(1.+x*.053)+np.maximum(x,0)*np.array([1.4,2.7,3.2]) + y*np.array([-.62,-.18,.32])
        alpha=base[3]+np.clip(-y*2.6+x*1.3,-12,14)
        c=np.concatenate((c,alpha),axis=2)
    else:
        light=1.+np.minimum(x,0)*.061+np.maximum(x,0)*.032
        c=color*light + y*np.array([-.94,.14,1.48]) + np.maximum(x,0)**1.25*1.16
    return Image.fromarray(np.rint(c).clip(0,255).astype('uint8')).convert('RGBA')
