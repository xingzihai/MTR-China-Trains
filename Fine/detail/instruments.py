"""Mechanical rims, inlaid legends and instrument glass for the driving desk.

The illuminated door cells are MTR conditions. Gauges, calibration marks and
soft keys are physical dressings, not an extra set of Minecraft controls.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from math import sin,cos,pi,radians

from PIL import Image,ImageDraw

from .geometry import sub,unit,add,mul
from .parts import I,L,arc,tile,label,uvpoint

COVER='222d39'
RUBBER='10191f'
SILVER='b9c5ce'


@lru_cache(None)
def _bank(warm,layout):
    """Fixed key legends. Keep the bezel as a reusable small UV strip."""
    tags={'door':('◀','L','△','R','▶'),
          'drive':('F1','F2','F3','F4','F5','F6'),
          'nav':('−','+','MENU','OK')}[layout]
    step=50
    im=Image.new('RGB',(len(tags)*step,33),'#191f25')
    d=ImageDraw.Draw(im)
    for j,word in enumerate(tags):
        x=step*j
        d.rounded_rectangle((x+2,1,x+47,31),5,fill='#615d52' if warm else '#3a4a56',
                            outline='#888375' if warm else '#76868e',width=2)
        d.line((x+6,3,x+43,3),fill='#ada588' if warm else '#94a9bb',width=2)
        label(d,x+25,15,word,17,'#f4edca' if warm else '#dae6ed',36)
    return im


def buttons(m,pt,n,w,h,warm,layout):
    art=tile(m,'soft keys',_bank,warm,layout)
    count={'drive':6,'nav':4,'door':5}[layout]
    span=min(w-.086,.030*count)
    pad=span/count
    j=-h*.5+.0185
    for k in range(count):
        x=-span*.5+(k+.5)*pad
        def rim(scale,depth):
            return [pt(x+.46*pad*a*scale,j+.0071*b*scale,depth)
                    for a,b in [(-1,1),(-1,-1),(1,-1),(1,1)]]
        cap=rim(.914,.0084)
        base=rim(1.,.0042)
        uv=[uvpoint(art,(k+a)/count,b) for a,b in ((0,0),(0,1),(1,1),(1,0))]
        m.face(cap,None,I,n,uv)
        for i in range(4):
            m.face([base[i-1],base[i],cap[i],cap[i-1]],'707a7d' if i==0 else '151c23',I,n)
    # Two very small indicator lenses, inset below the touch glass.
    x=w*.5-.032
    if x-.005>span*.5:
        m.disc(pt(x,j,.0065),n,.004,'5edac7' if not warm else 'e89542',L,8)
        m.disc(pt(-x,j,.0065),n,.004,'26323e',I,8)


def dial(desk,pt,n,r,uv):
    """Lathed gauge bezel. Scale, printed pointers, hub and inspection line."""
    m=desk.m
    def point(a,b,t):return pt(a/desk.k,b,t)
    def ring(rad,depth):
        return [point(rad*cos(i*pi/16),rad*sin(i*pi/16),depth) for i in range(32)]
    edge=ring(r,.003)
    for rr,D,c in [(r,.009,'3e474c'),(r-.003,.014,'9fabaf'),(r-.006,.015,'ced3d1'),
                   (r-.010,.013,'202831'),(r-.012,.011,'131921')]:
        newer=ring(rr,D)
        for j in range(len(edge)):
            off=sub(edge[j],pt(0,0,.003))
            m.face([edge[j-1],edge[j],newer[j],newer[j-1]],c,I,add(n,mul(off,3)))
        edge=newer
    dots=[uvpoint(uv,.5+.5*cos(j*pi/16),.5-.5*sin(j*pi/16)) for j in range(32)]
    m.face(edge,None,I,n,dots)
    # Shallow parallax under the pivot without simulating air pressure.
    m.disc(point(0,0,.0125),n,.065*r,'242b32',I,12)
    m.disc(point(0,0,.0133),n,.041*r,'919ba0',I,9)
    m.face([point(x*r,y*r,.0142) for x,y in ((-.032,.009),(-.032,-.009),(.032,-.009),(.032,.009))],
           '283138',I,n)


def display(desk,name,u,w,h,center,rot,gauge=None):
    """One panel on the sloping console, yawed about its own centre."""
    m=desk.m
    y=desk.base+.146 if center is None else center
    angle=radians(47 if getattr(desk,'auto',False) and hasattr(desk,'mag') else 53)
    ca,sa=cos(angle),sin(angle)
    cr,sr=cos(rot),sin(rot)
    def pt(U,V,D):
        z=ca*V-sa*D
        return desk.P(u+cr*U+sr*z,y+sa*V+ca*D,.119-sr*U+cr*z)
    n=unit((sr*sa/desk.k,ca,-cr*sa))
    a=w/2
    b=h/2
    warm=getattr(desk,'vintage',False)
    trim=getattr(desk,'trim','908670' if warm else '788895')
    body='293532' if warm else '293540'
    # Smooth the outer mould into the pressed cuff. Keep the display
    # aperture rectangular so no pixel of the original artwork is cropped.
    prev=None
    for dr,depth,radius,colour in (
        (0.,-.036 if hasattr(desk,'screen') else -.048,.012,RUBBER),
        (.003,-.009,.010,body),(.007,0.,.008,trim),
        (.011,.005,.007,COVER),(.025,.005,.004,'1a2430'),
        (.029,.002,0.,RUBBER)):
        path=arc(w-2*dr,h-2*dr,radius,3)
        ring=[pt(i,j,depth) for i,j in path]
        if prev is None:m.face(ring,COVER,I,mul(n,-1))
        else:
            for j,corner in enumerate(ring):
                i=(j-1)%len(ring)
                mid=mul(add(prev[i],prev[j]),.5)
                facing=add(n,mul(sub(mid,pt(0,0,0)),2.8))
                m.face([prev[i],prev[j],corner,ring[i]],colour,I,facing)
        prev=ring
    plane=[pt((a-.029)*i,(b-.029)*j,.002) for i,j in ((-1,1),(-1,-1),(1,-1),(1,1))]
    desk.box(u,(y+desk.base-.014)*.5,.181,w*.52,y-desk.base+.014,.061,'212b35')
    if name=='pressure':
        m.face(plane,RUBBER,I,n)
        dial(desk,pt,n,min(a*desk.k,b)-.018,gauge)
    else:
        desk.plate(name,plane,L,n)
        layout='door' if name=='door' else 'drive' if abs(u)<.001 else 'nav'
        if name not in ('dials','dialsDF'):buttons(m,pt,n,w,h,warm,layout)
    for s in (-1,1):
        for t in (-1,1):
            x=s*(a-.017)
            v=t*(b-.016)
            m.disc(pt(x,v,.0062),n,.0043,'a9babd',I,8)
            m.face([pt(x+dx,v+dy,.007) for dx,dy in
                    ((-.003,.0006),(-.003,-.0006),(.003,-.0006),(.003,.0006))],'344352',I,n)
    if name=='door':
        for mode,color,px in [('cabopen','ffb02f',186),('cabclosed','64ffb5',66)]:
            X,Y=(px/252-.5)*(w-.058),(.5-69/174)*(h-.058)
            width=(w-.058)*.251
            m.face([pt(X+i*width/2,Y+j*.009,.0055) for i,j in
                    [(-1,1),(-1,-1),(1,-1),(1,1)]],color,mode,n)
    if name==getattr(desk,'screen',None):
        for y0,v in ((b-.008,(0,1,0)),(b-.010,(0,-1,0))):
            m.face([pt((a-.031)*i,y0,d) for i,d in [(-1,0),(-1,.019),(1,.019),(1,0)]],
                   COVER,I,v)
