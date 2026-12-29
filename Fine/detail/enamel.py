"""A continuous colour response for the large painted areas of each body.

The base-colour texture depends on surface slope and local exposure, an
approximation usable by the stock MTR renderer. There is no camera-dependent
environment or baked-in scenery. The interactive viewer has its own highlights.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
import numpy as np
from PIL import Image
from .finishes import pad


@lru_cache(512)
def patch(rgb):
    # U crosses the shoulder and crown, V runs from shaded sill to roof.
    # Reserve headroom at the paper-white end of the livery. Tint the
    # illuminant rather than multiplying saturated dark paint by pure white.
    slope=np.linspace(-1,1,160)[None,:,None]
    exposure=np.linspace(-1.,1.,28)[:,None,None]
    base=np.asarray(list(bytes.fromhex(rgb)),dtype=np.float64)/255
    return response(base,slope,exposure)


def response(base,slope,exposure):
    body=np.where(base<.04045,base/12.92,((base+.055)/1.055)**2.4)
    value=np.sum(body*[.2126,.7152,.0722],axis=-1,keepdims=True)
    def lobe(c,width):return np.exp(-np.square((slope-c)/width))
    sky=.5+.5*np.tanh(4.8*(slope+.059))
    # Broad luminous sky, a soft horizon split, a thin light line over a
    # broader shoulder, and a second subdued bounce across the lower roll.
    cool=np.array([.66,.816,1.])
    sun=np.array([1.,.939,.848])
    wash=sky*cool+(1-sky)*sun
    ambient=.828+.103*slope+.119*sky-.054*lobe(-.183,.11)
    ambient=ambient*(1.+np.minimum(0.,exposure)*.602+np.maximum(0.,exposure)*.158)
    ambient=ambient*(1.-value*.14)
    colour=ambient*body*(.83+.17*wash)
    gloss=(.011*sky+.024*lobe(.293,.204)+.029*lobe(.358,.042)+.013*lobe(-.336,.051))
    gloss+=.009*lobe(.705,.027)+.009*lobe(.764,.21)
    colour+=(gloss*wash*(1.+.51*exposure))*(.74+value*2.06)
    # Preserve livery contrast at the ends of both ramps.
    srgb=np.where(colour<.0031308,colour*12.92,1.055*colour**(1/2.4)-.055)
    return Image.fromarray(np.clip(np.rint(srgb*255),0,255).astype('uint8')).convert('RGBA')


def prepare(m):
    atlas=m.atlas
    if not m.doors and not m.terminals and not m.profile.get('role'):return []
    triangles=[t for group,faces in m.groups.items()
               if group=='body' or group.startswith('door_') for t in faces]
    if not triangles:return []
    f=np.asarray(triangles,dtype='i4')
    constant=(f[:,0,1]==f[:,1,1])&(f[:,0,1]==f[:,2,1])
    f=f[constant]
    points=np.asarray(list(m.v))
    p=points[f[:,:,0]-1]
    area=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    area=np.linalg.norm(area,axis=1)*.5
    area[p[:,:,1].max(1)<.89]=0.
    area=np.bincount(f[:,0,1],weights=area,minlength=len(m.vt)+1)
    records=[]
    for rgb,uv in atlas.colors.items():
        if len(rgb)!=6:continue
        index=m.vt.get(tuple(round(v,7) for v in uv))
        if not index or area[index]<.345:continue
        key=('enamel',rgb)
        if key not in atlas.tiles:
            tex=patch(rgb)
            corner=atlas.tile(key,tex)[0]
            x,y=round(atlas.width*corner[0])-1,round(atlas.height*(1.-corner[1]))-1
            pad(atlas.response,Image.new('RGB',tex.size,(128,128,32)),x,y)
        a,_,b,_=atlas.tiles[key]
        records.append((index,*a,*b))
    return records


def wrapped(rgb,length,vmin,vmax,section):
    """Evaluate the same response on an unwrapped fairing, with its graphics.

    Sample the derivative field at higher density near the coupling cover.
    Interpolate over the unwrap, without smearing the rail emblem or pinstripe.
    """
    h,w,_=rgb.shape
    size=(w,h)
    nz,ny=193,97
    z=np.linspace(0,length,nz)
    t=np.linspace(vmax,vmin,ny)
    points=np.array([[(*section(d,v),d) for d in z] for v in t])
    dy,dx=np.gradient(points,axis=(0,1))
    n=np.cross(dx,dy)
    n/=np.maximum(1.e-9,np.linalg.norm(n,axis=2,keepdims=True))
    n[:,-1]=n[:,-2]
    def smooth(a):
        im=Image.fromarray(a.astype('f4'))
        return np.asarray(im.resize(size,Image.Resampling.BICUBIC))[:,:,None]
    level=np.clip(.66*(points[:,:,1]-1.96),-1.,1.)
    slope=smooth(.868*n[:,:,1]+.096*level+.073*abs(n[:,:,2])-.012)
    # Local exposure of an open painted shell. At the underside leave a
    # restrained extra ground shadow between the lip and the hatch.
    exposure=smooth(.44*level+.12+.12*n[:,:,1]-.09*np.maximum(-n[:,:,1],0.))
    return response(rgb/255.,np.clip(slope,-1.,1.),np.clip(exposure,-1.,1.))
