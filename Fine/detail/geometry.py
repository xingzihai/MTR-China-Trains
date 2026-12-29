"""Small indexed OBJ writer. Coordinates in blocks, +Y up, +Z towards cab 1."""
import math
from . import finishes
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

def font_path(font):
    fonts={'bold':'opentype/noto/NotoSansCJK-Bold.ttc',
           'regular':'opentype/noto/NotoSansCJK-Regular.ttc',
           'serif':'opentype/noto/NotoSerifCJK-Bold.ttc',
           'din':'truetype/dejavu/DejaVuSansCondensed-Bold.ttf'}
    return Path('/usr/share/fonts')/fonts[font]

class Atlas:
    """Pack flat color samples and reusable UV artwork into a shared atlas."""
    def __init__(self,width=2048,height=1024):
        self.width,self.height=width,height
        self.image=Image.new('RGBA',(width,height),'#e1e5e8')
        self.response=Image.new('RGB',(width,height),(128,128,46))
        self.tiles={}
        self.colors={}
        self.stock = width >= 2048
        self.x,self.y,self.row=0,192 if self.stock else 96,0
        self.profile={}
        self.objects=[]
        self.usage=0
        self.shelves=[]
        self.rectangles=[]

    def sample(self,c):
        c=c.lstrip('#')
        if c not in self.colors:
            i=len(self.colors)
            # Retain an unused block in the swatch strip for both sizes
            # of driver and saloon credit artwork in the distribution.
            step = (self.width-1824)//16 if self.stock and self.width>=4096 else self.width//16
            x=i%step*16
            y=i//step*16
            assert y<(192 if self.stock else 96), ('palette', i)
            base=bytes.fromhex(c)
            if self.stock:
                self.image.paste(finishes.pigment(base),(x,y))
                rough = 12 if len(base)>3 else 56
                ImageDraw.Draw(self.response).rectangle((x,y,x+15,y+15),(128,128,rough))
            elif len(base)==3:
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
            if self.stock:
                from .layout import reserve
                if not self.shelves:
                    self.shelves=[(0,192,self.width,self.height)]
                left,top=reserve(self.shelves,W,H)
                x,y=left+6,top+6
                self.y=max(self.y,top+H)
                self.usage+=W*H
                self.rectangles.append((left,top,W,H))
            else:
                if self.x+W>self.width:
                    self.x=0
                    self.y+=self.row
                    self.row=0
                x,y=self.x+6,self.y+6
                self.x+=W
                self.row=max(self.row,H)
            assert x+w+6<=self.width and y+h+6<=self.height, (key,y+h+6,self.height)
            finishes.pad(self.image,im,x,y)
            self.tiles[key]=[((x+u)/self.width,1-(y+v)/self.height) for u,v in [(1,1),(1,h-1),(w-1,h-1),(w-1,1)]]
        return self.tiles[key]

    def compact(self):
        from .layout import crop
        crop(self)

    def lettering(self,text,fg,bg,font):
        key=(text,fg,bg,font)
        if key not in self.tiles:
            path=font_path(font)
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
        self.terminals=[]
        self.profile=atlas.profile.copy()

    @staticmethod
    def _id(db,a):
        key=tuple(round(float(k),7) or 0 for k in a)
        return db.setdefault(key,len(db)+1)

    def face(self,points,c,g='body',normal=None,uv=None):
        pts=list(points)
        if uv is None and self.atlas.stock and (g=='glass' or g.startswith('pane_')):
            from .optics import glass_uv
            uv=glass_uv(self,pts,g,c,normal)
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
        n=max(n,24 if radius>.095 else 18 if radius>.045 else 12 if radius>.025 else 6) if self.atlas.stock else (round(n*1.4) if radius>.048 else n)
        self.face(self._ring(p,normal,radius,n),c,g,normal)

    def rod(self,p1,p2,radius,c,g='body',n=8):
        n=round(n*1.2) if radius>=.015 else n
        if self.atlas.stock:
            n=max(n,32 if radius>.24 else 20 if radius>.115 else 12 if radius>.055 else 8 if radius>.018 else 6)
        a=sub(p2,p1)
        if norm(a)<1e-8: return
        r1=self._ring(p1,a,radius,n)
        r2=[add(v,a) for v in r1]
        self.face(r1[::-1],c,g)
        self.face(r2,c,g)
        if not self.atlas.stock or '@' in c:
            for i in range(n): self.face([r1[i-1],r1[i],r2[i],r2[i-1]],c,g)
        else:
            # Round across the barrel, keep its end caps planar. In
            # particular this works on narrow handrails with few segments.
            ti=self._id(self.vt,self.atlas.sample(c))
            normals=[self._id(self.vn,unit(sub(x,p1))) for x in r1]
            v=[(self._id(self.v,p),ti,k) for p,k in zip(r1,normals)]
            w=[(self._id(self.v,p),ti,k) for p,k in zip(r2,normals)]
            for i in range(n):
                self.groups[g].extend(((v[i-1],v[i],w[i]),(v[i-1],w[i],w[i-1])))

    def label(self,points,text,fg,bg,g='body',font='bold'):
        self.face(points,None,g,uv=self.atlas.lettering(text,fg,bg,font))

    def raised(self,points,text,fg,font='bold'):
        from .badge import cast
        cast(self,points,text,fg,font)

    def write(self,path):
        if not path.stem.startswith('rail_'):
            from . import surface,deck,optics,platform,exterior,frontled
            frontled.install(self)
            exterior.install(self)
            platform.install(self)
            optics.lamps(self)
            deck.transfer(self)
            self.atlas.objects.append(path)
            return surface.write(self,path)
        with path.open('w',encoding='ascii',newline='\n') as f:
            f.write('# China Urban Rail | MTR 4 | metres, +Y up, cab 1 faces +Z\n')
            for prefix,db in [('v',self.v),('vt',self.vt),('vn',self.vn)]:
                for key in db:
                    f.write(prefix+' '+' '.join(f'{k:.7f}'.rstrip('0').rstrip('.') for k in key)+'\n')
            for name,faces in self.groups.items():
                suffix='#interior_translucent' if name.startswith('pane_') else ''
                f.write(f'g {name}\nusemtl default.png{suffix}\n')
                for face in faces:
                    f.write('f '+' '.join('%d/%d/%d'%v for v in face)+'\n')
        print(f'{path.stem:20} {len(self.groups):3} groups {sum(map(len,self.groups.values())):6} triangles')
