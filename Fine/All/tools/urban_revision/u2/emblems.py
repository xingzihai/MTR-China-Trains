"""Front markings for the 1.3.0 urban fleet (sources in assets/SOURCES.md).

Replace only the printed faces, using the same private atlas areas. Surfaces
are resampled from the final OBJ to keep the markings seated on curved noses.
All dimensions are in metres. Both cabs use the instanced head or set0.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from io import BytesIO
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = 'assets/mtr/cnurban/'
ASSETS = Path(__file__).parent / 'assets'
SIZE = (4096, 2976)
SLOTS = {
    'szlh': ((2999,2029,3208,2082,16,'body'),),
    'bs1': ((641,1767,901,1834,2,'body'),),
    'sjt': ((3266,1878,3493,1943,2,'body'),(281,1848,537,1914,2,'body')),
    'dlold': ((3885,2034,4049,2087,2,'repeat_body_0'),
              (1654,2050,1778,2103,2,'repeat_light_117')),
}


def fit(image,box,art):
    x,y,X,Y=box
    image.paste(art.resize((X-x,Y-y),Image.Resampling.LANCZOS),(x,y))


def lettering(label,fg,bg,slant=False):
    path = '/usr/share/fonts/opentype/noto/Noto'+('Serif' if slant else 'Sans')+'CJK-Bold.ttc'
    font=ImageFont.truetype(path,144,index=2)
    mask=Image.new('L',(1100,280))
    ImageDraw.Draw(mask).text((550,140),label,anchor='mm',font=font,fill=255)
    if slant:
        mask=mask.transform(mask.size,Image.Transform.AFFINE,(1,.195,-26,0,1,0),Image.Resampling.BICUBIC)
    x,y,X,Y=mask.getbbox()
    mask=mask.crop((x-5,y-6,X+5,Y+6))
    result=Image.new('RGBA',mask.size,bg)
    result.paste(fg,(0,0,*mask.size),mask)
    return result


def recolor(original,bg,fg,reverse=False,threshold=46):
    mask=original.convert('L').point(lambda p: max(0,min(255,(p-threshold)*1.48)))
    result=Image.new('RGBA',original.size,fg if reverse else bg)
    result.paste(bg if reverse else fg,(0,0,*original.size),mask)
    return result


class Front:
    def __init__(self,data,key):
        self.lines=data.decode('ascii').splitlines()
        self.add={'v':[], 'vt':[], 'vn':[]}
        self.ids={}
        self.faces={}
        vertices=[(0.,)*3]
        uv=[(0.,)*2]
        groups=[]
        tris=[]
        lines=[]
        self.offset={k:0 for k in self.add}
        for i,line in enumerate(self.lines):
            if line.startswith('g '):group=line[2:]
            elif line.startswith('v '):
                vertices.append(tuple(map(float,line.split()[1:4])))
                self.offset['v']+=1
            elif line.startswith('vt '):
                u,v=map(float,line.split()[1:3])
                uv.append((u*SIZE[0],(1-v)*SIZE[1]))
                self.offset['vt']+=1
            elif line.startswith('vn '):self.offset['vn']+=1
            elif line.startswith('f ') and group in ('body','repeat_body_0','repeat_light_117'):
                tris.append([[int(a) for a in t.split('/')[:2]] for t in line.split()[1:]])
                groups.append(group)
                lines.append(i)
        tri=np.asarray(tris)
        pts=np.asarray(vertices)[tri[:,:,0]]
        uv=np.asarray(uv)[tri[:,:,1]]
        active=pts[:,:,2].min(axis=1)>2.5
        self.starts={}
        self.cut=set()
        for x,y,X,Y,n,name in SLOTS[key]:
            hit=(uv[:,:,0]>=x-.1)&(uv[:,:,0]<=X+.1)&(uv[:,:,1]>=y-.1)&(uv[:,:,1]<=Y+.1)
            idx=np.flatnonzero(hit.all(axis=1)&active)
            if len(idx)!=n or any(groups[i]!=name for i in idx):
                raise ValueError(f'{key} unexpected UV layout near {x},{y}: {len(idx)}')
            self.starts.setdefault(name,lines[idx[0]])
            self.cut.update(lines[i] for i in idx)
            active[idx]=False
        active &= (pts[:,:,0].min(1)<1.06)&(pts[:,:,0].max(1)>-1.06)
        active &= (pts[:,:,1].min(1)<3.48)&(pts[:,:,1].max(1)>1.06)
        x,y,z=pts[active].transpose(2,1,0)
        a=x[1]-x[0];b=x[2]-x[0];c=y[1]-y[0];d=y[2]-y[0]
        det=a*d-b*c
        det[abs(det)<1e-12]=np.nan
        def project(X,Y,lift):
            u=((X-x[0])*d-(Y-y[0])*b)/det
            v=((Y-y[0])*a-(X-x[0])*c)/det
            t=1.-u-v
            h=np.where((u>=-1e-7)&(v>=-1e-7)&(t>=-1e-7),t*z[0]+u*z[1]+v*z[2],-np.inf).max()
            if not np.isfinite(h):raise ValueError((key,X,Y,'outside shell'))
            return (X,Y,float(h)+lift)
        self.point=project

    def index(self,kind,vals):
        code=kind+' '+' '.join(f'{f:.9f}' for f in vals)
        if code not in self.ids:
            self.add[kind].append(code)
            self.ids[code]=self.offset[kind]+len(self.add[kind])
        return self.ids[code]

    def triangle(self,group,items):
        xyz=np.asarray([p for p,t in items])
        normal=np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0])
        if normal[2]<=0:raise ValueError('non-positive winding')
        n=self.index('vn',normal/np.linalg.norm(normal))
        face=['f']
        for pt,(u,v) in items:
            p=self.index('v',pt)
            t=self.index('vt',(u/SIZE[0],1-v/SIZE[1]))
            face.append(f'{p}/{t}/{n}')
        self.faces.setdefault(group,[]).append(' '.join(face))

    def strip(self,box,rows,group='body'):
        x,y,X,Y=box
        last=None
        for u,lo,hi in rows:
            a=x+(X-x)*u
            here=[(lo,(a,Y)),(hi,(a,y))]
            if last:
                self.triangle(group,(last[0],here[0],here[1]))
                self.triangle(group,(last[0],here[1],last[1]))
            last=here

    def plate(self,box,x,y,w,h,n=6,lift=.006,group='body'):
        def row(i):
            u=i/n
            X=x+w*(u-.5)
            return u,self.point(X,y-h/2,lift),self.point(X,y+h/2,lift)
        self.strip(box,(row(i) for i in range(n+1)),group)

    def finish(self):
        out=[]
        gen={i:self.faces[g] for g,i in self.starts.items()}
        stage='v'
        for i,line in enumerate(self.lines):
            if stage=='v' and line.startswith('vt '):
                out.extend(self.add['v'])
                stage='vt'
            if stage=='vt' and line.startswith('vn '):
                out.extend(self.add['vt'])
                stage='vn'
            if stage=='vn' and line.startswith('g '):
                out.extend(self.add['vn'])
                stage='g'
            if i in gen:out.extend(gen[i])
            if i not in self.cut:out.append(line)
        return ('\n'.join(out)+'\n').encode('ascii')


def szlh(m,atlas):
    # Fairing with a raised circular boss under the paired wiper pivots.
    tile=(2999,2029,3208,2082)
    atlas.paste('#dec386',tile)
    art=Image.open(ASSETS/'szlh-prow.png').convert('RGBA')
    gold=Image.new('RGBA',art.size,'#dec386')
    gold.alpha_composite(art)
    fit(atlas,(3002,2029,3184,2082),gold)
    y0=1.318
    rows=[]
    for j in range(-20,21):
        t=j/20
        x=.923*t
        y=y0+.126*t*t+.135*t**6
        r=.066*(1.-.83*abs(t)**5)
        rows.append(((t+1)/2,m.point(x,y-r,.009),m.point(x,y+r,.009)))
    m.strip((3196,2046,3201,2066),rows)
    def ray(a,r):
        u=math.cos(a)*r;v=math.sin(a)*r
        return m.point(.119*u,y0+.119*v,.018),(3093+91*u,2055.5-26.5*v)
    for i in range(48):
        m.triangle('body',(ray(0,0),ray(math.tau*i/48,1),ray(math.tau*(i+1)/48,1)))


def bs1(m,atlas):
    # Keep the destination screen fully visible above the windshield.
    small=(641,1767,730,1834)
    title=(740,1767,901,1834)
    atlas.paste('#252d35',(641,1767,901,1834))
    fit(atlas,small,lettering('玲龙','#fffcf7','#252d35',True))
    fit(atlas,title,lettering('北京磁浮','#f4f6f3','#273039',True))
    m.plate(small,0,1.451,.243,.141,lift=.007)
    m.plate(title,0,3.381,.618,.099,lift=.007)


def dlold(m,atlas):
    lower=(3885,2034,4049,2087)
    top=(1654,2050,1778,2103)
    number=(3885,2034,3974,2087)
    sign=(3980,2034,4049,2087)
    original=atlas.crop(lower)
    atlas.paste('#205d40',lower)
    fit(atlas,number,recolor(original,'#205d40','#f7fcff',threshold=82))
    route=Image.new('RGBA',(496,208),'#f4d656')
    fit(route,(94,47,402,165),lettering('201 路','#a43719','#f4d656'))
    draw=ImageDraw.Draw(route)
    draw.rounded_rectangle((6,6,489,201),8,outline='#d6a93a',width=3)
    for x,dx in ((63,16),(433,-16)):
        draw.polygon([(x,104),(x+dx,81),(x+dx,127)],fill='#a45e1a')
        for y in (19,189):
            p=x-2*dx
            draw.ellipse((p-4,y-4,p+4,y+4),fill='#795a2e')
    fit(atlas,sign,route)
    fit(atlas,top,recolor(atlas.crop(top),'#ececf6','#b61e2f'))
    m.plate(number,.802,1.536,.529,.143,4,.005,'repeat_body_0')
    m.plate(sign,-.776,1.534,.494,.207,4,.007,'repeat_body_0')
    # Top placard is mounted to an existing luminaire.
    m.strip(top,[(0,(-.3,2.9505,6.722),(-.3,3.2045,6.722)),
                 (1,( .3,2.9505,6.722),( .3,3.2045,6.722))],'repeat_light_117')


def sjt(m,atlas):
    plate=(281,1848,537,1914)
    fleet=(3266,1878,3493,1943)
    number=(3266,1878,3402,1943)
    emblem=(3409,1878,3493,1943)
    original=atlas.crop(fleet)
    atlas.paste('#22282e',fleet)
    fit(atlas,number,recolor(original,'#22282e','#fcfcf5'))
    fit(atlas,plate,recolor(atlas.crop(plate),'#11529f','#fffef6',True))
    mark=Image.open(ASSETS/'sjt-prow.png').convert('RGBA')
    bg=Image.new('RGBA',mark.size,'#262b32')
    bg.alpha_composite(mark)
    fit(atlas,emblem,bg)
    m.plate(number,0,1.344,.455,.085,lift=.005)
    m.plate(emblem,0,1.449,.133,.094,lift=.005)
    m.strip(plate,[(0,(-.235,.83,3.7070913),(-.235,.952,3.7375732)),
                   (1,( .235,.83,3.7070913),( .235,.952,3.7375732))])


def apply(vs,read,write):
    atlaspath=BASE+'fleet2.png'
    atlas=Image.open(BytesIO(read(atlaspath))).convert('RGBA')
    if atlas.size!=SIZE:raise ValueError('unexpected urban fleet2 dimensions')
    for key,fn in [('szlh',szlh),('bs1',bs1),('dlold',dlold),('sjt',sjt)]:
        path=BASE+key+('_single.obj' if key=='dlold' else '_head.obj')
        m=Front(read(path),key)
        fn(m,atlas)
        write(path,m.finish())
    buf=BytesIO()
    atlas.save(buf,format='PNG',compress_level=3)
    write(atlaspath,buf.getvalue())
    return tuple(SLOTS)
