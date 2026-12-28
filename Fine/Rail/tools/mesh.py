"""Small indexed OBJ writer. Coordinates in blocks, +Y up, +Z towards cab 1."""
import math
import finishes
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def add(a,b): return tuple(x+y for x,y in zip(a,b))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def mul(a,k): return tuple(x*k for x in a)
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a): return math.sqrt(dot(a,a))
def unit(a): return mul(a,1/norm(a))

class Atlas:
    """Pack flat color samples and reusable UV artwork into a shared atlas."""
    def __init__(self,width=2048,height=1024):
        self.width,self.height=width,height
        self.image=Image.new('RGBA',(width,height),'#e1e5e8')
        self.response=Image.new('RGB',(width,height),(128,128,46))
        self.tiles={}
        self.colors={}
        self.x,self.y,self.row=0,160,0
        self.shelves=[]

    def sample(self,c):
        c=c.lstrip('#')
        if c not in self.colors:
            i=len(self.colors)
            x=i%(self.width//16)*16
            y=i//(self.width//16)*16
            assert y<160
            base=bytes.fromhex(c)
            if len(base)==3:
                d=ImageDraw.Draw(self.image)
                for dx in range(16):
                    gain=max(.829,min(1.084,1+(dx-7.5)*.042))
                    d.line((x+dx,y,x+dx,y+15),fill=tuple(min(255,round(b*gain)) for b in base))
            else:ImageDraw.Draw(self.image).rectangle((x,y,x+15,y+15),'#'+c)
            if len(base)>3:ImageDraw.Draw(self.response).rectangle((x,y,x+15,y+15),(128,128,10))
            self.colors[c]=((x+8)/self.width,1-(y+8)/self.height)
        return self.colors[c]

    def tile(self,key,im):
        if key not in self.tiles:
            w,h=im.size
            W,H=w+12,h+12
            choices=[r for r in self.shelves if r[0]+W<=self.width and H<=r[2]<=H*1.35+8]
            if choices:
                shelf=min(choices,key=lambda r:(r[2],-r[0]))
            else:
                shelf=[0,self.y,H]
                self.shelves.append(shelf)
                self.y+=H
            x,y=shelf[0]+6,shelf[1]+6
            shelf[0]+=W
            assert x+w+6<=self.width and y+h+6<=self.height, (key,y+h+6,self.height)
            finishes.pad(self.image,im,x,y)
            self.tiles[key]=[((x+u)/self.width,1-(y+v)/self.height) for u,v in [(1,1),(1,h-1),(w-1,h-1),(w-1,1)]]
        return self.tiles[key]

    def lettering(self,text,fg,bg,font):
        key=(text,fg,bg,font)
        if key not in self.tiles:
            fonts={'bold':'opentype/noto/NotoSansCJK-Bold.ttc',
                   'regular':'opentype/noto/NotoSansCJK-Regular.ttc',
                   'serif':'opentype/noto/NotoSerifCJK-Bold.ttc',
                   'din':'truetype/dejavu/DejaVuSansCondensed-Bold.ttf'}
            path=Path('/usr/share/fonts')/fonts[font]
            f=ImageFont.truetype(str(path),64,index=2 if path.suffix=='.ttc' else 0)
            x,y,u,v=f.getbbox(text)
            im=Image.new('RGBA',(u-x+6,v-y+6),'#'+bg.lstrip('#'))
            ImageDraw.Draw(im).text((3-x,3-y),text,font=f,fill='#'+fg.lstrip('#'))
            self.tile(key,im)
        return self.tiles[key]

class Mesh:
    def __init__(self,atlas):
        self.atlas=atlas
        self.groups=defaultdict(list)
        self.v,self.vt,self.vn={},{},{}
        self.doors={}

    @staticmethod
    def _id(db,a):
        key=tuple(round(float(k),7) or 0 for k in a)
        return db.setdefault(key,len(db)+1)

    def face(self,points,c,g='body',normal=None,uv=None):
        pts=list(points)
        if uv is None:
            if '@' in c:
                uv=finishes.texture(self.atlas,c,pts)
            else:uv=[self.atlas.sample(c)]*len(pts)
        for i in range(1,len(pts)-1):
            inds=[0,i,i+1]
            n=cross(sub(pts[i],pts[0]),sub(pts[i+1],pts[0]))
            if norm(n)<1e-9: continue
            if normal is not None and dot(n,normal)<0:
                inds.reverse()
                n=mul(n,-1)
            ni=self._id(self.vn,unit(n))
            self.groups[g].append(tuple((self._id(self.v,pts[j]),self._id(self.vt,uv[j]),ni) for j in inds))

    def box(self,x0,y0,z0,x1,y1,z1,c,g='body'):
        x,X=sorted((x0,x1))
        y,Y=sorted((y0,y1))
        z,Z=sorted((z0,z1))
        for s in [-1,1]:
            a,b,d=(x,y,z) if s<0 else (X,Y,Z)
            if x!=X or s>0:
                self.face([(a,y,z),(a,Y,z),(a,Y,Z),(a,y,Z)],c,g,(s,0,0))
            if y!=Y or s>0:
                self.face([(x,b,z),(x,b,Z),(X,b,Z),(X,b,z)],c,g,(0,s,0))
            if z!=Z or s>0:
                self.face([(x,y,d),(X,y,d),(X,Y,d),(x,Y,d)],c,g,(0,0,s))

    @staticmethod
    def _ring(p,a,r,n):
        a=unit(a)
        u=unit(cross(a,(0,1,0) if abs(a[1])<.95 else (0,0,1)))
        v=cross(a,u)
        return [add(p,add(mul(u,r*math.cos(math.tau*i/n)),mul(v,r*math.sin(math.tau*i/n)))) for i in range(n)]

    def disc(self,p,normal,radius,c,g='body',n=12):
        n=round(n*1.4) if radius>.048 else n
        self.face(self._ring(p,normal,radius,n),c,g,normal)

    def rod(self,p1,p2,radius,c,g='body',n=8):
        n=round(n*1.2) if radius>=.015 else n
        a=sub(p2,p1)
        if norm(a)<1e-8: return
        r1=self._ring(p1,a,radius,n)
        r2=[add(v,a) for v in r1]
        self.face(r1[::-1],c,g)
        self.face(r2,c,g)
        for i in range(n): self.face([r1[i-1],r1[i],r2[i],r2[i-1]],c,g)

    def label(self,points,text,fg,bg,g='body',font='bold'):
        self.face(points,None,g,uv=self.atlas.lettering(text,fg,bg,font))

    def write(self,path):
        if not path.stem.startswith('rail_'):
            self.blended=finishes.smooth(self)
        with path.open('w',encoding='ascii',newline='\n') as f:
            f.write('# China Rail | MTR 4 | metres, +Y up, cab 1 faces +Z\n')
            for prefix,db in [('v',self.v),('vt',self.vt),('vn',self.vn)]:
                for key in db:
                    f.write(prefix+' '+' '.join(f'{k:.7f}'.rstrip('0').rstrip('.') for k in key)+'\n')
            for name,faces in self.groups.items():
                suffix='#interior_translucent' if name.startswith('pane_') else ''
                f.write(f'g {name}\nusemtl default.png{suffix}\n')
                for face in faces:
                    f.write('f '+' '.join('%d/%d/%d'%v for v in face)+'\n')
        print(f'{path.stem:20} {len(self.groups):3} groups {sum(map(len,self.groups.values())):6} triangles')
