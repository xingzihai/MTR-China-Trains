"""Bake contact light into each car's actual floor plan.

This is a small orthographic texture, not a transparent shadow plane. Rays
to the closest low fixtures are weighted more strongly than the penumbrae
of seating. Only existing upward-facing polygons receive the UVs. Holes
in a sightseeing car, access covers and MTR collision surfaces are untouched.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from hashlib import sha256
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from .parts import rgb,uvpoint
from .finishes import sample,pad


def transfer(m):
    faces=m.groups.get('interior',())
    key=m.profile.get('series')
    if not key or not faces or key=='freight':return
    v=np.asarray(list(m.v),dtype='f')
    tri=np.asarray(faces,dtype='i')-1
    p=v[tri[:,:,0]]
    bottom=p[:,:,1].min(axis=1)
    top=p[:,:,1].max(axis=1)
    ids=np.flatnonzero((abs(bottom-1)<.0055)&(top-bottom<.0001)&
            (np.ptp(p[:,:,0],axis=1)>.285)&(np.ptp(p[:,:,2],axis=1)>.246)&
            (np.asarray(list(m.vn))[tri[:,0,2],1]>.99))
    if not len(ids):return
    start,stop=float(p[ids,:,2].min()),float(p[ids,:,2].max())
    if stop-start<.32:return
    radius=max(1.51,float(abs(p[ids,:,0]).max()))
    ppm=39 if key=='express' else 32
    w=int(radius*2*ppm+.5)
    h=int((stop-start)*ppm+.5)
    # All base colours come from the material that the generator assigned
    # to that surface. The deterministic pattern is independent of car order.
    atlas=m.atlas
    plain={tuple(round(x,7) for x in p):rgb(col) for col,p in atlas.colors.items()}
    materials=[]
    for k,uv in atlas.tiles.items():
        if isinstance(k,tuple) and k[0]=='pbr':
            c=k[1].split('@')[0]
            materials.append((uv[0][0],uv[2][0],uv[2][1],uv[0][1],rgb(c)))
    uv=np.asarray(list(m.vt))[tri[ids,:,1]].mean(axis=1)
    ground=Image.new('RGB',(w,h),(83,93,104))
    d=ImageDraw.Draw(ground)
    active=[]
    def coords(i):
        return [((x/radius*.5+.5)*(w-1),(z-start)/(stop-start)*(h-1))
                for x,y,z in p[i].tolist()]
    for j in sorted(range(len(ids)),key=lambda j:bottom[ids[j]]):
        i=ids[j]
        u,t=uv[j]
        col=next((c for a,b,g,f,c in materials if a<=u<=b and g<=t<=f),None)
        if col is None:
            col=plain.get(tuple(round(float(z),7) for z in uv[j]))
        if col is None:
            col=atlas.image.getpixel((int(u*atlas.width),int((1-t)*atlas.height)))[:3]
        d.polygon(coords(i),fill=col,outline=col)
        active.append(i)
    # Multi-scale footprints. Draw farther obstructions first. Keep moving
    # parts and any overhead details out of the occupancy buffers.
    occ=np.flatnonzero((bottom<1.76)&(top>1.026)&(bottom>.942))
    shade=np.zeros((h,w),dtype='f')
    for y,blur,strength in ((1.061,.049,.33),(1.339,.105,.236),(1.71,.202,.174)):
        layer=Image.new('L',(w,h))
        brush=ImageDraw.Draw(layer)
        for i in occ[bottom[occ]<y]:
            brush.polygon(coords(i),fill=255)
        shade+=np.asarray(layer.filter(ImageFilter.GaussianBlur(blur*ppm)))*float(strength/255)
    x=np.abs(np.linspace(-1,1,w,dtype='f'))[None,:]
    gain=1.043-.178*x**3-shade.clip(0,.55)
    cols=np.array(ground,dtype='f')
    f='wood' if key=='heritage' else 'fabric' if key in ('express','coach','fast') else 'rubber'
    grain,response=sample(f)
    rep=(1+h//grain.shape[0],1+w//grain.shape[1],1)
    roughness=np.tile(grain,rep)[:h,:w,:]
    relief=np.tile(np.asarray(response),rep)[:h,:w,:]
    if f=='fabric':
        gain+=.036*((np.arange(h)[:,None]+np.arange(w)[None,:])%3==0)
    surface=cols*gain[:,:,None]*(1+np.clip((roughness-1)*.58,-.126,.126))
    im=Image.fromarray(surface.round().clip(0,255).astype('uint8'))
    # Cars of a series frequently reuse the complete floor plan, e.g. two
    # pantograph states and otherwise identical middle coaches.
    token=('floor',f,w,h,sha256(im.tobytes()).digest())
    art=atlas.tile(token,im.convert('RGBA'))
    pad(atlas.response,Image.fromarray(relief),round(art[0][0]*atlas.width)-1,
        round((1-art[0][1])*atlas.height)-1)
    def corner(i,j,k):
        x,y,z=v[i-1].tolist()
        u,t=uvpoint(art,x/radius*.5+.5,(z-start)/(stop-start))
        return (i,m._id(m.vt,(u,t)),k)
    for i in active:faces[i]=tuple(corner(*c) for c in faces[i])
