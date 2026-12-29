"""Conformal exterior tools for independent body lofts and car widths.

Sample the actual triangulated shell in the plane of a detail. Require a
continuous support under all of it; in particular never bridge a cab door, a
wheel cutout, glass, a plough opening or an existing relief on the face.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from math import cos,sin,pi
import numpy as np
from PIL import Image,ImageDraw
from .parts import (tile,material,B,uvpoint,side,end,screws,label,arc,turned,
                    bend,shade,rgb)
from .service import _release


class Projection:
    """Rays along the outward local axis. Local U goes from left to right."""
    def __init__(self,tri,axis,sign,cut):
        self.axis=axis
        self.sign=sign
        if axis==0:
            points=np.stack((-sign*tri[:,:,2],tri[:,:,1],sign*tri[:,:,0]),axis=2)
            self.normal=(sign,0,0)
        else:
            points=np.stack((sign*tri[:,:,0],tri[:,:,1],sign*tri[:,:,2]),axis=2)
            self.normal=(0,0,sign)
        tri=points[points[:,:,2].max(axis=1)>cut]
        n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        ok=(n[:,2]>np.maximum(np.linalg.norm(n,axis=1)*.47,.000002))
        tri=tri[ok]
        self.lo=tri.min(axis=1)
        self.hi=tri.max(axis=1)
        self.tri=tri
        self.diff=tri[:,1:]-tri[:,:1]
        self.inverse=1./n[ok,2]

    def sample(self,coords):
        q=np.asarray(coords,dtype='d')
        l=q.min(axis=0)[:2]
        r=q.max(axis=0)[:2]
        keep=((self.hi[:,:2]>=l-1e-6)&(self.lo[:,:2]<=r+1e-6)).all(axis=1)
        if not keep.any():return
        root=self.tri[keep,0]
        diff=self.diff[keep]
        inv=self.inverse[keep]
        a=q[:,None,0]-root[:,0]
        b=q[:,None,1]-root[:,1]
        u=(a*diff[:,1,1]-b*diff[:,1,0])*inv
        v=(b*diff[:,0,0]-a*diff[:,0,1])*inv
        ok=(u>=-.00001)&(v>=-.00001)&(u+v<=1.00001)
        if not ok.any(axis=1).all():return
        z=np.where(ok,root[:,2]+u*diff[:,0,2]+v*diff[:,1,2],-999.)
        return z.max(axis=1)

    def P(self,u,y,w):
        s=self.sign
        return (s*w,y,-s*u) if self.axis==0 else (s*u,y,s*w)

    def panel(self,u,v,w,h,tolerance=.006):
        # Test a 9 x 5 lattice including the corners and the future hardware.
        us=np.linspace(u-w*.5,u+w*.5,9)
        vs=np.linspace(v-h*.5,v+h*.5,5)
        q=[(x,y) for x in us for y in vs]
        z=self.sample(q)
        if z is None:return
        z=z.reshape(9,5)
        if np.max(np.abs(np.diff(z,axis=0)))>w*.118:return
        if np.max(np.abs(np.diff(z,axis=1)))>h*.176:return
        if max(np.max(abs(np.diff(z,2,axis=ax))) for ax in (0,1))>tolerance:return
        # The normal must be reliable also between the low-order samples.
        def place(a,b,out):
            k=(a/w+.5)*8
            l=(b/h+.5)*4
            i=max(0,min(int(k),7))
            j=max(0,min(int(l),3))
            s,t=k-i,l-j
            p=(z[i,j]*(1-s)+z[i+1,j]*s)*(1-t)+(z[i,j+1]*(1-s)+z[i+1,j+1]*s)*t
            return self.P(u+a,v+b,p+out)
        return place,float(z.min()),float(z.max())


def _tile(m,P,u,v,w,h,depth,normal,art,steps=2):
    for i in range(steps):
        lo,hi=i/steps,(i+1)/steps
        coords=((lo,0),(lo,1),(hi,1),(hi,0))
        m.face([P(u+(x-.5)*w,v+(.5-y)*h,depth) for x,y in coords],None,B,normal,
               [uvpoint(art,x,y) for x,y in coords])


def _edge(m,P,normal,w,h,r,c,d,width):
    # Parametric rounded rectangle with extra stations on the long edges.
    def outline(inset):
        a=arc(w-inset*2,h-inset*2,r-inset,4)
        out=[]
        for j,(x,y) in enumerate(a):
            u,v=a[j-1]
            n=9 if abs(u-x)>w*.45 else 5 if abs(v-y)>h*.36 else 1
            for i in range(n):out.append((u+(x-u)*i/n,v+(y-v)*i/n))
        return [P(u,v,d) for u,v in out]
    a=outline(0)
    b=outline(width)
    if len(a)!=len(b):return
    for i in range(len(a)):
        m.face([a[i-1],a[i],b[i],b[i-1]],c,B,normal)


@lru_cache(None)
def _spot(orange):
    im=material('d99b42' if orange else 'ad383d','metal',122,36,.21)
    brush=ImageDraw.Draw(im)
    for u in range(4,120,5):
        for v in range(4,35,5):
            brush.line((u-1,v+1,u,v-1,u+1,v+1),'#ffef99' if orange else '#f98271',1)
    brush.rounded_rectangle((1,1,120,34),4,outline='#303840',width=3)
    return im


def _hatch(m,shell,u,v,w,h,kind):
    hit=shell.panel(u,v,w,h,.0084)
    if not hit:return False
    P,a,b=hit
    if shell.axis==0 and (a<.9 or b>1.481):return False
    normal=shell.normal
    light=kind in ('fast','power')
    _edge(m,P,normal,w,h,.036,'5c6873' if light else '485663',.006,.007)
    _edge(m,P,normal,w,h,.036,'b5c5ca' if light else '9ca6af',.007,.0021)
    for t in (-1,1):
        x=(w*.5-.069)*t
        _tile(m,P,x,h*.5-.052,.062,.035,.009,normal,tile(m,'hatch',_release))
        _tile(m,P,x,.036-h*.5,.043,.014,.008,normal,tile(m,'trim bolt',_hinge))
    if kind=='fast':
        _tile(m,P,w*.07,h*.5-.046,.123,.028,.008,normal,tile(m,'retro',_spot,False))
    elif kind=='power':
        _tile(m,P,0,0,.14,.052,.008,normal,tile(m,'label',_check))
    return True


@lru_cache(None)
def _hinge():
    im=material('929c9d','metal',67,28,.45)
    brush=ImageDraw.Draw(im)
    brush.rounded_rectangle((0,0,66,27),4,outline='#333e45',width=3)
    brush.line((17,13,50,13),'#262c2e',3)
    screws(brush,[(10,14),(55,14)],3)
    return im


@lru_cache(None)
def _check():
    im=Image.new('RGB',(127,52),'#36434c')
    d=ImageDraw.Draw(im)
    d.polygon(((8,43),(26,9),(44,43)),fill='#ffca56')
    d.line((26,21,26,30),'#292a2c',3)
    d.ellipse((24,34,28,38),'#292a2c')
    label(d,83,24,'检修',24,'#ebece6',68)
    return im


def _train(m,tri,d,endpos):
    # Two different fairing treatments. The Phoenix and Winter liveries
    # have inseparable UV-drawn doors; keep their large graphics intact.
    k=m.profile['key']
    high=k.startswith(('cr400','cr300','crh380','tw700'))
    old=k in ('crh1a','crh5a','crh6a','emu800','emu900','temu1000','temu2000')
    if k in ('cr400bf','cr400bfa','cr400bfb','cr400bfc'):return
    for s in (-1,1):
        r=Projection(tri,0,s,.76)
        if not len(r.tri):continue
        if high:
            candidates=((2.54,1.012,.777,.226),(2.266,.926,.66,.189),
                        (3.271,1.014,.601,.218),(3.633,1.1,.672,.23))
        elif old:candidates=((1.26,1.077,.463,.178),(1.64,1.208,.487,.201))
        else:candidates=((2.256,1.014,.705,.224),(1.988,.936,.626,.198),
                         (2.734,.96,.532,.202),(1.65,.915,.441,.187))
        for depth,v,w,h in candidates:
            u=-s*d*(endpos-depth)
            if _hatch(m,r,u,v,w,h,'fast'):break


def _street(m,tri,d,endpos):
    # Look for the removable lower apron near the cab. Stay below the
    # window band, above the anti-climber, and away from the front emblem.
    if m.profile.get('series')=='heritage':return
    _socket(m,tri,d,endpos)
    if m.profile.get('series')=='fast':
        _train(m,tri,d,endpos)
        return
    for s in (-1,1):
        r=Projection(tri,0,s,1.11)
        for depth,y,w,h in ((1.29,1.055,.409,.165),(.942,1.083,.364,.174),(1.021,.847,.331,.152)):
            u=-s*d*(endpos-depth)
            if _hatch(m,r,u,y,w,h,'urban'):break


def install(m):
    if not m.terminals or 'endpos' not in m.profile:return
    series=m.profile.get('series')
    points=np.asarray(list(m.v))
    idx=np.asarray(m.groups['body'],dtype=np.int32)[:,:,0]-1
    tri=points[idx]
    y=tri[:,:,1]
    tri=tri[(y.min(axis=1)<1.5)&(y.max(axis=1)>.35)]
    endpos=m.profile['endpos']
    for x,y,z,s in m.terminals:
        d=-s
        start=endpos-(4.16 if series in ('fast','express') else 1.755)
        work=tri[(tri[:,:,2]*d).max(axis=1)>start]
        if not len(work):continue
        if series=='express' and m.profile.get('role')!='L':_train(m,work,d,endpos)
        elif series!='loco':_street(m,work,d,endpos)


def wells(tri,d,endpos):
    """Find actual axial pilot sockets, including pre-existing inset liners.

    The range filter is the front mounting space. The candidates have to be
    coplanar regular polygon fans with centred radii. A seam, box corner or
    car number on a skirt must not acquire a second layer of hardware.
    """
    z=tri[:,:,2]*d
    y=tri[:,:,1]
    ok=((np.ptp(z,axis=1)<.000005)&(z[:,0]>endpos-.29)&(z[:,0]<endpos-.002)
        &(np.abs(tri[:,:,0]).max(axis=1)<.331)&(y.min(axis=1)>.303)&(y.max(axis=1)<.908))
    triangles=tri[ok]
    if not len(triangles):return []
    n=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
    triangles=triangles[n[:,2]*d>0]
    index={}
    for f in triangles:index.setdefault(tuple(f[0]),[]).extend(f[1:])
    rings=[]
    for start,vertices in index.items():
        if len(vertices)<10:continue
        coords=np.unique([start]+vertices,axis=0)
        x,y,z=coords.mean(0)
        if not (.029<abs(x)<.185 and .417<y<.812):continue
        dx,dy=coords[:,0]-x,coords[:,1]-y
        r=np.hypot(dx,dy)
        if r.max()>.159 or r.min()<.029 or r.max()>1.094*r.min():continue
        rings.append(tuple(float(f) for f in (x*d,y,z*d,r.mean())))
    priority=[]
    for x,y,z,r in sorted(rings,key=lambda t:-t[3]):
        # Pick the actual exposed face; ignore the cap of a rear cylinder.
        if any(abs(x-a)<.023 and abs(y-b)<.026 for a,b,_,_ in priority):continue
        t=max(i for a,b,i,_ in rings if abs(x-a)<.023 and abs(y-b)<.026)
        priority.append((x,y,t,r))
    return sorted(priority)


@lru_cache(None)
def _liner(pilot):
    # Turned, oxidised steel. The bore is darker than the contact cone.
    n=192
    v,u=np.mgrid[-1:1:complex(n),-1:1:complex(n)]
    r=np.hypot(u,v)
    a=np.arctan2(v,u)
    grain=np.asarray(material('707470','metal',n,n,.65)).astype('f')
    fac=.82+np.cos(a+2.1)*.175+.087*np.sin(6*a+1.41)+.046*np.sin(r*198)
    if pilot:
        fac+=.141*np.cos(a*2)-.163*r+.53*np.exp(-((r-.73)*39)**2)
        fac=np.where(r<.39,.38-.09*np.cos(a),fac)
        fac=np.where(r<.286,.18,fac)
    else:
        fac=fac*(.23+np.maximum(.0,r-.64)*.94)
        fac+=np.exp(-((r-.674)*25)**2)*(.27+.16*np.sin(a))
        fac=np.where(r<.49,.112-.058*np.sin(a),fac)
    im=Image.fromarray(np.clip(grain*fac[:,:,None]+np.array([0.,2.,5.]),0,255).astype('uint8'))
    dr=ImageDraw.Draw(im)
    if pilot:
        for i in range(3):
            t=pi*(i*2/3-.5)
            x,y=round(96+48*cos(t)),round(96+48*sin(t))
            dr.ellipse((x-5,y-5,x+5,y+5),'#2b3232',outline='#acb6b8',width=1)
    else:
        dr.arc((22,22,170,170),238,271,'#697377',2)
    return im


def _socket(m,tri,d,boundary):
    seats=[s for s in wells(tri,d,boundary) if s[3]>.032]
    if not seats or len(seats)>2:return
    shell=Projection(tri,2,d,boundary-.31)
    for x,y,z,r in seats:
        n=(0,0,d)
        # A few tightly set versions have less than 3 mm over the casting.
        # Avoid burying labels in the apron or crossing the coupling plane.
        t=shell.sample([(x,y)])
        if t is None or abs(t[0]-z)>.007 or boundary-z<.0019:continue
        h=min(r*.226,(boundary-z)*.78)
        if len(seats)==2 and abs(seats[0][2]-seats[1][2])>.015:
            pilot=z==max(s[2] for s in seats)
        else:
            pilot=x<0 and len(seats)==2
        r=min(r*.978,abs(x)*.97 if len(seats)==2 else r)
        def P(u,v,out):
            return shell.P(x+u*r,y+v*r,z+out*h)
        inner=.665 if pilot else .783
        ring=[(-.29,1.,'24292f'),(.39,.983,'464d52'),(.65,.932,'a4aab1'),
              (.65,.84,'666e74'),(.18,inner,'22292e')]
        if pilot:ring.extend([(.57,.64,'444b50'),(.937,.532,'939aa0')])
        turned(m,P(0,0,0),n,[(a*h,b*r,c) for a,b,c in ring],B,24,False)
        radius=ring[-1][1]
        depth=ring[-1][0]
        # Reuse the lathe's winding so the annular lip has no light leaks.
        disk=m._ring(P(0,0,depth),n,radius*r,24)
        art=tile(m,'bore',_liner,pilot)
        uv=[uvpoint(art,.5+.494*(u*d-x)/(radius*r),.5-.494*(v-y)/(radius*r)) for u,v,_ in disk]
        m.face(disk,None,B,n,uv)
        if r>.054:
            for j in range(6):
                theta=j*pi/3+.29
                u,v=.885*cos(theta),.885*sin(theta)
                m.disc(P(u,v,.77),n,.044*r,'343b41',B,n=6)
                if j==4:
                    m.disc(P(u,v,.831),n,.026*r,'e4b251',B,n=6)
