# SPDX-License-Identifier: AGPL-3.0-only
"""Photo checked tram markings. Source photos stay outside the build.
Reuses the original shader and visibility groups, including rear-facing replicas.
Designed for the Precision urban OBJ, not an arbitrary remesh.
"""
from io import BytesIO
import json, math, re
from pathlib import Path
import numpy as np
from PIL import Image

ROOT='assets/mtr/cnurban/'

class Cab:
    def __init__(self,data,height):
        self.h=height
        self.lines=data.splitlines(keepends=True)
        rows=data.split(b'\ng ',1)[0]
        def read(id,n):
            return np.vstack([np.zeros(n),np.fromstring(b' '.join(re.findall(b'^'+id+b' (.*)$',rows,re.M)),sep=' ').reshape(-1,n)])
        self.v=read(b'v',3)
        self.u=read(b'vt',2)*[4096,-height]+[0,height]
        self.n=len(read(b'vn',3))-1
        self.fi=np.array([i for i,l in enumerate(self.lines) if l.startswith(b'f ')])
        self.f=np.fromstring(b' '.join(re.findall(b'^f (.*)$',data,re.M)).replace(b'/',b' '),sep=' ',dtype=int).reshape(-1,3,3)
        self.t=self.v[self.f[:,:,0]]
        self.s=self.u[self.f[:,:,1]]
        self.add={x:[] for x in [b'v',b'vt',b'vn']}
        self.extra={}
        self.moved={}
    def regions(self,rect):
        ind=np.flatnonzero((np.linalg.norm(self.s.min(1)-rect[:2],axis=1)<.25)&(np.linalg.norm(self.s.max(1)-rect[2:],axis=1)<.25))
        if len(ind)!=2:raise ValueError(('unexpected decal',rect,ind))
        return ind
    def drop(self,idx):
        for i in self.fi[idx]:self.lines[i]=b''
    def attr(self,kind,vals):
        self.add[kind].append(kind+b' '+(' '.join(f'{x:.9f}' for x in vals)+'\n').encode())
        old={b'v':len(self.v)-1,b'vt':len(self.u)-1,b'vn':self.n}
        return old[kind]+len(self.add[kind])
    def uv(self,x,y):return self.attr(b'vt',(x/4096,1-(96+y)/self.h))
    def plate(self,group,rect,at,n=4):
        """at maps texture fractions (right/down) to a planar polygon."""
        x,y,X,Y=rect
        if n==4:st=[(0,0),(0,1),(1,1),(1,0)]
        else:st=[(.5+.5*math.cos(-i*math.tau/n),.5+.5*math.sin(-i*math.tau/n)) for i in range(n)]
        pts=[np.array(at(s,t)) for s,t in st]
        nn=np.cross(pts[1]-pts[0],pts[2]-pts[0]); nn/=np.linalg.norm(nn)
        ni=self.attr(b'vn',nn)
        tri=[f'{self.attr(b"v",p)}/{self.uv(x+s*(X-x),y+t*(Y-y))}/{ni}' for p,(s,t) in zip(pts,st)]
        for j in range(2,len(pts)):
            self.extra.setdefault(group,[]).append(f'f {tri[0]} {tri[j-1]} {tri[j]}\n'.encode())
    def export(self):
        for group,ls in self.extra.items():
            ix=self.lines.index(b'g '+group+b'\n')+1
            if not self.lines[ix].startswith(b'usemtl '):raise ValueError(group)
            self.lines[ix]+=b''.join(ls)
        for k,verts in self.add.items():
            ids=[i for i,l in enumerate(self.lines) if l.startswith(k+b' ')]
            if k==b'v':
                for j,pt in self.moved.items():self.lines[ids[j-1]]=('v '+' '.join(f'{x:.7f}' for x in pt)+'\n').encode()
            self.lines[ids[-1]]+=b''.join(verts)
        return b''.join(self.lines)

def cc54(a):
    a.drop(a.regions((2990,1439,3250,1506)))
    a.drop(a.regions((3133,2213,4052,2326)))
    group=b'repeat_body_0'
    # The round badge follows the rake of the existing windscreen.
    a.plate(group,(1796,8,1876,88),lambda u,v:(-.938+.158*u,3.061-.158*v,7.614+.0067*(u-.5)+.032*(v-.5)),40)
    for sign in (-1,1):
        a.plate(group,(1888,8,1962,88),lambda u,v:(sign*1.433,1.559-.46*v,5.652-sign*.452*(u-.5)))
    # Continuous ivory waist panels beneath the thin original trim.
    blank=(1887,5,1892,10)
    a.plate(group,blank,lambda u,v:(-1.432,1.561-.602*v,(u-.5)*7.886))
    for sign in (-1,1):
        a.plate(group,blank,lambda u,v:(sign*1.429,1.561-.602*v,5.652-sign*.688*(u-.5)))
    # A single large window bay in the base model. The two halves follow
    # the photograph's lettering order independently for each side.
    for j in [0,1]:
        a.plate(group,(2174,4+48*j,2298,44+48*j),lambda u,v:(-1.436,1.481-.438*v,(-1.97 if j==0 else 1.97)+(u-.5)*1.80))

def qd(a,head):
    a.drop(a.regions((8,2370,573,2483)))
    a.drop(a.regions((868,1604,992,1657)))
    if not head:return
    a.drop(a.regions((1006,1604,1130,1657)))
    a.drop(a.regions((1505,1440,1765,1507)))
    # Paint just the coupler door; don't edit the shared grey palette.
    ix=np.flatnonzero((a.f[:,:,0].min(axis=1)>=13404)&(a.t[:,:,2].min(axis=1)>5.88)&(a.t[:,:,1].min(axis=1)>.662)&(a.t[:,:,1].max(axis=1)<.879)&(np.abs(a.t[:,:,0]).max(axis=1)<.7)&(np.linalg.norm(a.s.mean(axis=1)-[199.,71.5],axis=1)<1.5))
    if len(ix)!=250:raise ValueError(('QD access panel',len(ix)))
    uv=a.uv(1978,12)
    for i in ix:
        a.lines[a.fi[i]]=('f '+' '.join(f'{j}/{uv}/{k}' for j,_,k in a.f[i])+'\n').encode()
    for j in range(4):
        x=-.198+.099*j
        a.plate(b'body',(1988+39.75*j,24,1988+39.75*(j+1),72),
                lambda u,v:(x+.099*u,.839-.105*v,5.987-.084*(x+.099*u)**2-.0026*(2*v-1)**2))

def ccold(a):
    # The actual vehicle has a single central searchlight, no 54 medallion.
    # Preserve the whole prism lens as well as the emissive groups at each end.
    v=a.t
    for s in (-1,1):
        for x in (-.574,.574):
            idx=np.flatnonzero((np.abs(v[:,:,0]-x).max(axis=1)<.14)&(np.abs(v[:,:,1]-1.315).max(axis=1)<.14)&((v[:,:,2]*s).min(axis=1)>7.699))
            if len(idx) not in (623,328,168,169):raise ValueError(('Vintage lens',len(idx)))
            if x*s>0:a.drop(idx)
            else:
                nodes=np.unique(a.f[idx,:,0])
                if np.isin(a.f[:,:,0],nodes).any(axis=1).sum()!=len(idx):raise ValueError('shared lens vertices')
                for j in nodes:a.moved[j]=a.v[j]+[-x,.034,0]
        dec=np.flatnonzero((np.abs(v[:,:,0]).max(axis=1)<.232)&(v[:,:,1].min(axis=1)>1.161)&(v[:,:,1].max(axis=1)<1.623)&((v[:,:,2]*s).min(axis=1)>7.747)&(a.f[:,:,0].min(axis=1)>=9661))
        if len(dec)<50:raise ValueError(('Vintage medallion',len(dec)))
        a.drop(dec)
    a.drop(a.regions((1625,1800,1990,1868)))
    a.plate(b'repeat_light_109',(1128,5,1323,91),lambda u,v:(-.267+.534*u,3.129-.224*v,7.818))
    group=b'repeat_body_0'
    a.plate(group,(1029,7,1111,89),lambda u,v:(-1.013+.184*u,3.05-.184*v,7.588+.0934*u),40)
    # Name on the near side of the centre light, following the folded sill.
    x0,x1=-.787,-.195
    for p,q in ((x0,-.675),(-.675,x1)):
        a.plate(group,(1342+308*(p-x0)/(x1-x0),5,1342+308*(q-x0)/(x1-x0),91),
                lambda u,v:(p+(q-p)*u,1.575-.242*v,7.756+.507*min(0,p+(q-p)*u+.675)))

def apply(vs,read,write):
    for n,x,h in [(5,1792,2496),(6,1024,3104)]:
        path=ROOT+f'fleet{n}.png'
        with Image.open(BytesIO(read(path))) as im:
            if im.size!=(4096,h):raise ValueError(im.size)
            im.load()
            with Image.open(Path(__file__).with_name('assets')/f'fleet{n}.png') as src:
                im.paste(src,(x,96))
            out=BytesIO();im.save(out,'PNG',compress_level=3)
            write(path,out.getvalue())
    for key in ['cc54_single','qd_head','qd_pan','ccold_single']:
        path=ROOT+key+'.obj'; a=Cab(read(path),3104 if key=='ccold_single' else 2496)
        if key=='cc54_single':cc54(a)
        elif key.startswith('qd'):qd(a,key=='qd_head')
        else:
            ccold(a)
            js=ROOT+key+'.json'; data=json.loads(read(js))
            part=next(p for p in data['parts'] if p['names']==['repeat_body_2'])
            part['positionDefinitions']=['set0']
            write(js,json.dumps(data,ensure_ascii=False,separators=(',',':')).encode())
        write(path,a.export());del a
    return 'Changchun: two front crests, side lettering, heritage lamp and route. Qingdao: QT003.'
