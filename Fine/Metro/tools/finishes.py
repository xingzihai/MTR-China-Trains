"""Surface sampling from the archived CC0 PBR texture sets.
The MTR OBJ renderer accepts base colour including alpha. Its baked layer
keeps the original livery. The WebGL gallery also consumes a linear XY/R atlas.
"""
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[2]/'assets'/'textures'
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

def smooth(m):
    """Crease-limited vertex normals. Preserve cavities and split trim edges."""
    from mesh import dot,unit
    from collections import defaultdict
    normals=[None]+list(m.vn)
    tex=[None]+list(m.vt)
    pos=[None]+list(m.v)
    atlas=m.atlas
    # Restrict to car/gear faces. A hard angular seam remains on every box.
    nchanged=0
    for name,faces in list(m.groups.items()):
        if name.startswith(('hit_','ref_','cab','pane_')):continue
        byindex=defaultdict(set)
        for face in faces:
            for v,t,n in face:byindex[v].add(n)
        lookup={}
        cache={}
        result=[]
        for face in faces:
            triangle=[]
            for v,t,n in face:
                tag=(v,n)
                if tag not in lookup:
                    base=normals[n]
                    if len(byindex[v])>1:
                        options=tuple(i for i in sorted(byindex[v]) if dot(base,normals[i])>.810)
                        if options not in cache:
                            avg=unit(tuple(sum(normals[i][j] for i in options) for j in range(3)))
                            cache[options]=m._id(m.vn,avg)
                            if cache[options]==len(normals):normals.append(avg)
                        nn=cache[options]
                    else:nn=n
                    lookup[tag]=nn
                nn=lookup[tag]
                if nn!=n:nchanged+=1
                # Pigment micro-ramp within each 16px paint swatch. Swatch
                # gradients are baked to UVs, independent from shader mods.
                if name=='body' and tex[t][1] > 1-96/atlas.height:
                    x,y,z=normals[nn]
                    wx,wy,wz=pos[v]
                    ramp=1.92*y+.46*abs(x)+.36*abs(z)-.70
                    if wy<.97:ramp-=.70
                    if 1.22<wy<3.16 and abs(wx)>1.27:ramp+=.39
                    u0,v0=tex[t]
                    t=m._id(m.vt,(u0+round(ramp*4)*.25/atlas.width,v0))
                triangle.append((v,t,nn))
            result.append(tuple(triangle))
        m.groups[name]=result
    return nchanged
