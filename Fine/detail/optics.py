"""Low-reflectance inner glazing, exterior laminate, LED and projector optics.

The tint is expressed through a UV map, not painted onto the driver's view.
The installed MTR shader sees ordinary RGBA. Dynamic reflections in the
companion viewer are evaluated separately from these surface colours.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from PIL import Image, ImageDraw
import numpy as np
from .parts import tile,uvpoint,rgb


@lru_cache(None)
def _glass(kind):
    w,h=(392,248) if kind in ('screen','coach') else (178,258) if kind=='leaf' else (304,226)
    v,u=np.mgrid[0:h,0:w]
    x=(u+.5)/w
    y=(v+.5)/h
    # Angular sky tint, gentle horizontal falloff, weak double reflection
    # of the top edge of the laminate. No baked scene or bright artwork.
    if kind=='screen':
        sky=np.clip(.141+.817*(1-y)+.069*np.cos(8*x),0.,1.)
        f=(y-.276+.063*x-.086*np.cos(4*x-2.4))
        sheen=.287*np.exp(-f*f*31)+.052*np.exp(-f*f*620)
        band=.045*np.exp(-((y-.176-.05*x)*45)**2)
        ripple=.011*np.exp(-((y-.72+.12*x)*26)**2)
        luminous=.032+.366*sky**3+sheen+band+ripple
        rim=abs(x-.5)*2
        data=np.array([9.,22.,33.])+luminous[:,:,None]*np.array([110.,144.,172.])
        alpha=184.+30*rim**2+18.*sky+9*np.cos(y*6)
    else:
        f=y+.049*x
        sky=.065+.42*np.exp(-f*4.2)+.076*np.exp(-((f-.211)*13)**2)
        data=np.array([10.,25.,34.])+sky[:,:,None]*np.array([107.,142.,162.])
        alpha=(153. if kind=='coach' else 122.)+24*(abs(y-.5)*2)**3
        if kind=='period':
            alpha-=21
            data+=np.array([9.,16.,10.])
    rgba=np.concatenate((data,alpha[:,:,None]),axis=-1)
    im=Image.fromarray(rgba.round().clip(0,255).astype('uint8'))
    if kind!='screen':
        d=ImageDraw.Draw(im)
        # Black ceramic perimeter and screen-printed frit. Patterns are
        # attached to the glazing of each individual moving leaf.
        for i,c in ((1,'#192126ef'),(4,'#151b23cd'),(6,'#687784af')):
            d.rounded_rectangle((i,i,w-1-i,h-1-i),17-i,outline=c,width=2)
        for j in range(3):
            for x in range(12,w-12,5):
                yy=8+4*j
                xx=x+2*(j%2)
                d.ellipse((xx,yy,xx+2,yy+1),'#12191eac')
                d.ellipse((xx,h-yy-2,xx+2,h-yy-1),'#11191ea0')
        for i in range(18,h-21,6):
            for x in [9,w-10]:d.ellipse((x-1,i,x+1,i+2),'#0b1519a0')
        if kind!='leaf':
            # Small etched safety glass mark, deliberately not a certification.
            d.rounded_rectangle((w-43,h-39,w-19,h-20),4,outline='#c3cfd4a9')
            for i in range(4):
                d.line((w-38,h-34+i*3,w-24-(i%2)*4,h-34+i*3),'#bbc9c9b2')
    return im


def glass_uv(m,pts,g,c,normal):
    if g!='glass' and not g.startswith('pane_'):return
    if not c or len(c)!=8 or not (77<=int(c[6:],16)<=217):return
    n=len(pts)
    if n<3:return
    x,y,z=(sum(p[i] for p in pts)/n for i in range(3))
    if y<1.45 or y>3.58:return
    if normal is None:
        from .geometry import sub,cross,norm,unit
        normal=cross(sub(pts[1],pts[0]),sub(pts[2],pts[0]))
        if norm(normal)<1e-9:return
        normal=unit(normal)
    width=max(p[2] for p in pts)-min(p[2] for p in pts)
    high=max(p[1] for p in pts)-min(p[1] for p in pts)
    # An entire plane can use a complete glazing pattern. Scaled window
    # sections on a nose are instead unwrapped continuously by world position.
    if abs(x)>1.326 and x*normal[0]>1 and width>.21 and high>.278:
        style=('leaf' if g!='glass' else 'coach' if m.profile.get('series')=='express' else
               'period' if m.profile.get('series') in ('heritage','coach') else 'city')
        art=tile(m,'frit',_glass,style)
        top=max(p[1] for p in pts)
        base=min(p[2] for p in pts)
        return [uvpoint(art,(p[2]-base)/width if x<0 else 1-(p[2]-base)/width,
                        (top-p[1])/high) for p in pts]
    # Distinguish cab dividers from flat outward-facing windscreens.
    # Looking through the glass should never pick up the broad exterior tint.
    if g!='glass' or c in ('93b4c461','3349636b') or abs(z)<1.1:return
    if max(normal[2]*(1 if z>0 else -1),x*normal[0])<.08:return
    # The flat reverses belong to the interior and keep their low opacity.
    art=tile(m,'windshield',_glass,'screen')
    bound=lambda q:max(.001,min(.999,q))
    return [uvpoint(art,bound(.5+p[0]/3.13),
                    bound((3.51-p[1])*.596+.039*p[0]*p[0])) for p in pts]


@lru_cache(None)
def _lens(kind,tone):
    warm=tone=='warm'
    red=tone=='red'
    target=np.array((255,54,41) if red else (255,235,178) if warm else (206,236,255))
    pale=np.array((255,156,87) if red else (255,254,232) if warm else (244,254,255))
    if kind=='round':
        n=158
        v,u=np.mgrid[0:n,0:n]/(n-1)*2.-1.
        r=np.hypot(u,v)
        a=np.arctan2(v,u)
        q=.98-.38*r**2+.24*np.exp(-((r-.694)/.054)**2)
        q+=.08*np.cos(90*r)+.059*np.cos(32*a)*np.exp(-((r-.64)/.28)**2)
        q+=.18*np.exp(-((r-.924)/.032)**2)
        q-=.238*np.exp(-((r-.833)/.023)**2)
        q+=.129*np.exp(-((r-.45)/.074)**2)
        data=q[:,:,None]*target
        mask=(.971*np.exp(-r**2/.227)+.62*np.exp(-((r-.637)/.061)**2)).clip(0,1)[:,:,None]
        data=data*(1-mask)+pale*mask
        spot=np.exp(-((u+.175)**2+(v+.176)**2)*66)
        data+=spot[:,:,None]*35
        data[r>.945]=target*.54
    else:
        w,h=(368,54) if kind=='ribbon' else (174,95)
        v,u=np.mgrid[0:h,0:w]
        n=17 if kind=='ribbon' else 3
        x,y=abs(u/w-.5)*2,abs(v/h-.5)*2
        cells=np.mod(u*n/w,1)-.5
        r=np.sqrt(cells**2*4.0+y**2)
        halo=np.exp(-r*r*.897)[:,:,None]
        base=.812+.112*np.cos(cells*6.283)-.174*y**4+.106*np.cos(y*16)
        if kind=='ribbon':
            base+=.12*np.exp(-((y-.637)/.128)**2)
        else:
            base+=.13*np.cos(29*r)
        data=base[:,:,None]*target*(1.-halo)+halo*pale
        data*=1.-.19*x[:,:,None]**12
    return Image.fromarray(data.round().clip(0,255).astype('uint8'))


def lamps(m):
    """Find connected emitting elements, leaving their independent rear light
    and depot state intact. Each optic gets one coherent UV chart, including
    narrow curved LED strips assembled out of dozens of triangles.
    """
    if not any(g in m.groups for g in ('headlight','taillight')):return
    pts=np.asarray(list(m.v))
    samples={tuple(round(t,7) for t in a):rgb(c) for c,a in m.atlas.colors.items()}
    palette=[samples.get(t) for t in m.vt]
    for name in ('headlight','taillight'):
        faces=m.groups.get(name,())
        star={}
        active=set()
        for i,f in enumerate(faces):
            if any(v[1]>len(palette) or palette[v[1]-1] is None for v in f):continue
            active.add(i)
            for v,j,n in f:star.setdefault((v,j),[]).append(i)
        while active:
            seed=min(active)
            active.remove(seed)
            comp=[seed]
            for k in comp:
                for v,j,n in faces[k]:
                    for adj in star[(v,j)]:
                        if adj in active:
                            active.remove(adj)
                            comp.append(adj)
            idx=sorted({v for i in comp for v,t,n in faces[i]})
            if len(idx)<4:continue
            c=palette[faces[seed][0][1]-1]
            if max(c)<154:continue
            tone='red' if c[0]>c[1]*1.42 else 'warm' if c[0]>c[2]*1.07 else 'cool'
            q=pts[np.array(idx)-1]
            q=q-q.mean(axis=0)
            _,axes=np.linalg.eigh(q.T@q)
            st=q@axes[:,[2,1]]
            w,h=np.ptp(st,axis=0)
            if w<.019 or h<.008:continue
            if h>w:
                st=st[:,::-1]
                w,h=h,w
            shape='round' if w/h<1.47 else 'cluster' if w/h<4.2 else 'ribbon'
            if shape!='round' and len(idx)>7:
                # Follow a curved strip's centreline, keeping the bright
                # middle of the diffuser along its full length.
                x=st[:,0]/w
                a=np.column_stack((x*x,x,np.ones_like(x)))
                fit=np.linalg.lstsq(a,st[:,1],rcond=1e-6)[0]
                corrected=st[:,1]-a@fit
                if h*.041<np.ptp(corrected)<h*.936:
                    st[:,1]=corrected
                    h=np.ptp(corrected)
                    if w/h>4.2:shape='ribbon'
            st=(st-st.min(axis=0))/np.array([w,h])
            art=tile(m,'headlamp',_lens,shape,tone)
            lookup={p:m._id(m.vt,uvpoint(art,*uv)) for p,uv in zip(idx,st)}
            for j in comp:faces[j]=tuple((i,lookup[i],n) for i,t,n in faces[j])
