"""Fit the equipment that joins a driving position to the vehicle body.

Cab floors are deliberately narrower than the car's exterior. The trims are
only visual. None of them alter MTR collision, floor, door or gangway data.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from math import ceil, pi, sin, cos
import numpy as np
from PIL import Image, ImageDraw
from .parts import (arc, shade, relief, flat, side, end, tile, label, material,
                    rgb, screws, turned, uvpoint, I, L, SILVER)


@lru_cache(None)
def lining(old,express):
    """Moulding, padded lower rail, pillars and a light headlining. A
    continuous lookup across a crease avoids bands on curved stampings.
    """
    recipe=(
        ('402718','714927','5f3721','815632','ac7d4b','c8af87') if old else
        ('212a37','343c47','232b35','455362','697888','bec7d4') if express else
        ('202b38','354858','263546','3e5160','617687','c0cbd1'))
    z=np.linspace(3.9,.7,292)
    b=np.array([rgb(k) for k in recipe],float)
    colours=np.array([np.interp(z,[.89,1.42,1.76,1.87,2.99,3.24],a) for a in b.T]).T
    for y in (1.521,3.135):
        colours*=1.-.45*np.exp(-((z-y)*91.)**2)[:,None]
        colours+=6.*np.exp(-((z-y-.018)*135.)**2)[:,None]
    gain=np.linspace(.67,1.093,44)
    return Image.fromarray((colours[:,None,:]*gain[None,:,None]).clip(0,255).astype('uint8'))


class Clearance:
    """Ray tests against both the lofts and any original interior panels."""
    def __init__(self,m,start,finish):
        v=np.array(list(m.v),dtype='d')
        parts=[(k,np.asarray(m.groups[k],dtype='i')[:,:,0])
               for k in ('body',I,'glass',L) if m.groups.get(k)]
        tri=v[np.concatenate([f for k,f in parts])-1]
        pane=np.concatenate([np.full(len(f),k in ('glass',L)) for k,f in parts])
        selected=((tri[:,:,2].min(axis=1)<finish+.045)&
                  (tri[:,:,2].max(axis=1)>start-.045)&
                  (tri[:,:,1].max(axis=1)>.92))
        self.tri=tri[selected]
        self.protected=pane[selected]
        self.memo={}

    def sample(self,coords,s=1,roof=False,inner=True):
        # (axial position, height) -> half width or (axial, x) -> height
        key=s,roof,inner
        if key not in self.memo:
            tri=self.tri[:,:,[2,0,1] if roof else [2,1,0]].copy()
            tri[:,:,2]*=s
            n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
            keep=(abs(n[:,2])>np.maximum(.000001,.21*np.linalg.norm(n,axis=1)))
            keep&=tri[:,:,2].max(axis=1)>(2.788 if roof else .933)
            tri=tri[keep]
            self.memo[key]=(tri.min(axis=1),tri.max(axis=1),tri[:,0],
                            tri[:,1:]-tri[:,:1],1./n[keep,2],self.protected[keep])
        a,b,root,edges,inv,protected=self.memo[key]
        q=np.asarray(coords)
        low,high=q.min(axis=0),q.max(axis=0)
        keep=((b[:,:2]>=low-.00001)&(a[:,:2]<=high+.00001)).all(axis=1)
        if not keep.any():return
        root,edges,inv=root[keep],edges[keep],inv[keep]
        x=q[:,None,0]-root[:,0]
        y=q[:,None,1]-root[:,1]
        u=(x*edges[:,1,1]-y*edges[:,1,0])*inv
        v=(y*edges[:,0,0]-x*edges[:,0,1])*inv
        depth=root[:,2]+u*edges[:,0,2]+v*edges[:,1,2]
        hit=((u>=-.00001)&(v>=-.00001)&(u+v<=1.00001)&
             (depth>(2.788 if roof else .933))&(depth<(3.855 if roof else 1.497)))
        if not hit.any(axis=1).all():return
        if inner:
            depth=np.where(hit,depth,999)
            if protected[keep][depth.argmin(axis=1)].any():return
            return depth.min(axis=1)
        return np.where(hit,depth,-999).max(axis=1)


@lru_cache(None)
def mat(vintage):
    # Inset anti-slip ribs, a protected edge and a brushed heel strip.
    im=material('373833' if vintage else '273039','rubber',232,231,.7)
    d=ImageDraw.Draw(im,'RGBA')
    for j in range(9,224,5):
        d.line((11,j,221,j),(6,10,12,79))
        d.line((11,j+1,221,j+1),(227,230,234,14))
    for j in (9,12,15):
        d.rounded_rectangle((j,j,231-j,230-j),24,(34,38,41,11),outline=(4,13,22,96))
    for j in (66,127):
        d.rounded_rectangle((j,25,j+40,47),4,(30,35,42,215),outline=(125,136,147,181))
        for i in range(30,47,4):d.line((j+5,i,j+35,i),(162,164,155,101),2)
    return im


def tread(m,x,z,b,compact,colour,vintage):
    low=max(b+.052,z-1.406)
    high=z-.026
    width=min(.994 if compact else 1.401,(1.103-abs(x))*2)
    if high-low<.54 or width<.69:return
    mid=(high+low)/2
    depth=high-low
    ring=arc(width,depth,min(depth*.33,.345),6)
    def outline(shrink,y):
        return [(x+u*shrink,y,mid+v*shrink) for u,v in ring]
    last=outline(1.,1.001)
    for scale,y,c,g in ((1.001,1.005,'151a1c',I),(.989,1.007,'626e75',I),
                         (.972,1.008,colour,L if not vintage else I),
                         (.947,1.009,'161f25',I)):
        r=outline(scale,y)
        for j in range(len(r)):
            p,q=ring[j-1],ring[j]
            m.face([last[j-1],last[j],r[j],r[j-1]],c,g,(q[1]-p[1],1,p[0]-q[0]))
        last=r
    art=tile(m,'heel mat',mat,vintage)
    m.face(last,None,I,(0,1,0),[uvpoint(art,u/width+.5,.5-v/depth) for u,v in ring])


def toe_board(m,ray,z,base,width,colour):
    """Wrap the void between the front of the walking floor and the desk.
    Two stepped returns overlap the side lining inside the window sills.
    """
    front=z+.198
    for s in (-1,1):
        section=np.linspace(front-.086,front+.049,5)
        heights=(.986,1.148,1.318,base-.104,base-.054)
        depths=ray.sample([(w,y) for w in section for y in heights],s,inner=False)
        if depths is None:
            reach=width-.025
        else:reach=max(.846,min(1.385,float(min(depths))-.042))
        q=(.18,.22,.216,.203,.179)
        for j,(a,c) in enumerate(zip(heights,heights[1:])):
            m.face([(0,a,z+q[j]),(s*reach,a,z+q[j]),(s*reach,c,z+q[j+1]),
                    (0,c,z+q[j+1])],colour if j!=1 else '29333e',I,(0,0,-1))
        m.face([(0,.993,z+.11),(s*reach,.993,z+.11),(s*reach,.993,front+.045),
                (0,.993,front+.045)],'2a323b',I,(0,1,0))
        m.box(s*.065,base-.066,z+.141,s*reach,base-.044,z+.217,'232d39',I)
        if reach>1.102:
            m.box(s*(reach-.035),1.008,z+.044,s*reach,base-.083,z+.206,'303d47',I)


@lru_cache(None)
def grille(dark):
    im=material('3c4853' if dark else '596371','metal',185,102,.21)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,183,100),7,outline='#202934',width=2)
    for j in range(10,95,11):
        d.rounded_rectangle((12,j,172,j+7),3,'#141d26')
        d.line((15,j+6,170,j+6),'#697d8a',1)
        d.line((78,j+2,108,j+2),'#28303a',1)
    screws(d,[(7,7),(178,7),(7,94),(178,94)],2)
    return im


def locker(m,s,start,stop,wall,dark,tint):
    """Two-stage lower service locker with a recessed handle and shoe rail."""
    span=stop-start
    z=(start+stop)/2
    trim='343f49' if dark else '77848b'
    panel='495864' if dark else 'a6b1b4'
    inside=max(1.036,wall-.213)
    outer=wall-.024
    if outer-inside<.074:return
    def B(x1,y1,d1,x2,y2,d2,c,group=I):
        m.box(s*x1,y1,d1,s*x2,y2,d2,c,group)
    B(inside+.058,1.002,start+.013,outer,1.116,stop-.014,'222f38')
    B(inside+.003,1.064,start,outer,1.478,stop,'2b3744')
    B(inside-.001,1.072,start+.009,outer-.006,1.464,stop-.009,panel)
    B(inside-.007,1.476,start-.002,outer+.008,1.513,stop+.002,trim)
    B(inside-.008,1.481,start+.022,inside+.013,1.491,stop-.022,tint)
    B(inside-.012,1.508,start,outer+.006,1.547,stop,'26313a@leather')
    # Horizontal grab, and a relief catch set into a rebated back.
    pull=min(.173,span*.44)
    B(inside-.005,1.365,z-pull*.68,inside,1.434,z+pull*.68,'16232c')
    B(inside-.013,1.398,z-pull*.52,inside,1.419,z+pull*.52,SILVER)
    B(inside-.014,1.403,z-pull*.42,inside-.01,1.411,z+pull*.42,'d9e2e4')
    m.disc((s*(inside-.002),1.411,z+span*.384),(-s,0,0),.022,'35424b',I,10)
    m.disc((s*(inside-.004),1.411,z+span*.384),(-s,0,0),.017,'95a2aa',I,10)
    B(inside-.007,1.409,z+span*.384-.012,inside-.004,1.414,z+span*.384+.012,'303740')
    m.face(side(-s,z,1.215,min(span*.728,.315),.165,s*(inside-.003)),None,I,
           uv=tile(m,'crew heat register',grille,dark))
    for k in (-1,1):
        B(inside-.005,1.104,z+span*.458*k-.008,inside,1.183,z+span*.458*k+.008,trim)


def lockers(m,ray,start,stop,express,tint):
    if stop-start<.405:return
    num=max(1,round((stop-start)/.923))
    step=(stop-start)/num
    for s in (-1,1):
        for j in range(num):
            a=start+j*step+.006
            c=start+(j+1)*step-.006
            data=ray.sample([(t,h) for t in np.linspace(a,c,6)
                             for h in (1.093,1.237,1.393,1.548)],s)
            if data is None:continue
            width=min(1.376,float(min(data)))
            # A previously modelled side bench or access door takes precedence.
            if width<1.159 or np.ptp(data)>.226:continue
            locker(m,s,a,c,width,express,tint)


@lru_cache(None)
def info(title,identifier,c):
    im=material('1c252e','metal',244,66,.16)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,1,242,64),7,outline='#899197',width=2)
    d.rectangle((15,9,20,56),'#'+c)
    label(d,126,18,title,18,'#abbac2',189)
    label(d,126,43,identifier,25,'#f2f4ee',188)
    screws(d,[(7,8),(235,8),(7,58),(235,58)],2)
    return im


def identity(m,desk,tint):
    # Fixed vehicle identification, independent of the animated instruments.
    x,z=desk.mid,desk.z
    k=desk.k
    name=m.profile['key']
    code=str(m.profile.get('number') or name.upper())
    kind=m.profile['series']
    if kind in ('express','loco'):
        title=getattr(desk,'legend',name.upper())
        if title==code:title='司机室  /  CAB'
    else:
        title=m.profile.get('city','')+' '+m.profile.get('line','')
    art=tile(m,'console type plate',info,title,code,tint)
    h=desk.base-.119
    w=.308*k
    # The service label is on the front edge of the console, facing the crew.
    # The release adds a credit clamp .068 below the top surface. Keep
    # this plate below the entire clamp, and the three control targets clear.
    m.box(x-w*.5-.006,h-.047,z-.307,x+w*.5+.006,h+.047,z-.238,'242d37',I)
    m.face(end(-1,z-.308,h,w,.079,x),None,I,uv=art)
    for s in (-1,1):
        a=x+s*k*(desk.half-.183)
        m.box(a-.061*k,1.588,z-.218,a+.061*k,1.611,z-.199,'1a252f',I)
        m.box(a-.043*k,1.594,z-.22,a+.043*k,1.605,z-.218,tint,I)


def overhead(m,ray,z,b,fast,light,automatic):
    """Reading lamps, air nozzles and sun-blind cassette at the windshield."""
    span=.65 if fast else .495
    # A long streamlined nose can have glass directly above the control
    # desk. Slide the two attachment points aft until both reach opaque
    # unoccupied material. Do not mount to windshields or existing lamps.
    for t in np.arange(z-.265,b+.25,-.096):
        samples=ray.sample([(p,x) for p in np.linspace(t-.16,t+.16,5)
                            for x in np.linspace(-span,span,11)],roof=True)
        if samples is None or samples.min()<3.033 or np.ptp(samples)>.14:continue
        if samples.max()>3.711:continue
        fixation=ray.sample([(t+u,x*span) for x in (-.74,-.54,.54,.74)
                             for u in (-.078,.078)],roof=True)
        if fixation is not None:break
    else:return
    height=min(3.283,float(samples.min())-.03)
    width=span*2
    def seat(u,v,d):return (u,height-d,t+v)
    trim='657582' if fast else '525f68'
    relief(m,seat,width,.282,.071,.037,trim,'343f4a',segments=4,seal=True)
    # Attach the cassette to the headliner, even on the tall arched cabs.
    # Follow each local ceiling profile. Tall cabins have two suspended
    # brackets instead of a deep box running across the view.
    for s in (-1,1):
        xs=[span*a*s for a in (.54,.74)]
        zs=[t-.078,t+.078]
        corners=[(xs[i],zs[j]) for i,j in ((0,0),(0,1),(1,1),(1,0))]
        ys=ray.sample([(p,x) for x,p in corners],roof=True)
        foot=[(x,height-.006,p) for x,p in corners]
        cap=[(x,y-.001,p) for (x,p),y in zip(corners,ys)]
        for j,normal in enumerate(((0,0,-1),(-s,0,0),(0,0,1),(s,0,0))):
            m.face([foot[j-1],foot[j],cap[j],cap[j-1]],trim,I,normal)
        if min(ys)>height+.098:
            m.box(xs[0]-.006,height+.033,t-.084,xs[1]+.006,height+.061,t+.084,'2b3b45',I)
            m.disc((s*span*.64,height+.047,t-.0845),(0,0,-1),.009,SILVER,I,8)
    m.box(-span+.045,height-.048,t+.064,span-.045,height-.032,t+.107,'29343e',I)
    m.rod((-span+.069,height-.062,t+.078),(span-.069,height-.062,t+.078),.018,'1b2731',I,10)
    for s in (-1,1):
        x=s*(span-.104)
        m.box(x-.018,height-.087,t+.046,x+.018,height-.047,t+.112,'8997a0',I)
        y=height-.036
        for j in range(2):
            px=x-s*(.023+j*.152)
            turned(m,(px,y,t-.028),(0,-1,0),
                   [(0,.059,trim),(.011,.062,'333d47'),(.023,.052,'b3bfc7'),
                    (.025,.048,'4e5b64'),(.014,.044,'1d2429')],I,12,False)
            if j==0:
                m.disc((px,y-.014,t-.028),(0,-1,0),.047,'1c2935',I,12)
                for n in range(-2,3):
                    w=.042-abs(n)*.006
                    m.box(px-w,y-.019,t-.025+n*.014,px+w,y-.014,t-.021+n*.014,'697881',I)
            else:m.disc((px,y-.015,t-.028),(0,-1,0),.045,light,L,14)
    m.box(-.128,height-.043,t-.096,.128,height-.036,t+.044,'222f39',I)
    for i in range(7):
        m.face(flat(t-.076+i*.016,0,.205,.006,height-.044,-1),'738592',I)
    if automatic:
        m.box(-.062,height-.061,t+.049,.062,height-.044,t+.095,'232e35',I)
        m.disc((0,height-.053,t+.048),(0,0,-1),.007,'80e7c1',L,8)


def install(desk,x):
    m,z,key=desk.m,desk.z,desk.key
    series=m.profile.get('series','')
    vintage=getattr(desk,'vintage',False)
    fast=series=='express'
    mag=series in ('maglev','fast')
    depth=m.profile.get('cabDepth',1.49)
    b=z-depth
    base=getattr(desk,'panel',None) or '344451'
    # Keep a small route-coloured accent without crushing black or clipping
    # highlights on very pale and very dark liveries.
    c=m.profile.get('accent') or '5087a4'
    tint=shade(c,.68,53)
    if fast and key.startswith(('cr400','cr300')):tint='7fcbf2' if 'bf' in key else '81c3df'
    if vintage:tint='bdae89'
    identity(m,desk,tint)
    tread(m,x,z,b,desk.narrow,tint,vintage)
    if series=='loco' or not m.groups.get('body'):return
    ray=Clearance(m,b,z+.51)
    toe_board(m,ray,z,desk.base,1.21,base)
    lockers(m,ray,b+.126,z-.344,fast or mag,tint)
    overhead(m,ray,z,b,fast or mag,'ffeacb' if vintage or key.startswith('crh') else 'f3fbfb',
             getattr(desk,'auto',False))
