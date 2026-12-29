"""In-world passenger information plates, attached to an existing rigid interior.
The four texture corners and faces have the same ordering as the OBJ exporter.
Coordinates are local to the car. The game turns the whole model for reversed cars.
"""
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 504,90
NORMALS = {'x+':(1,0,0),'x-':(-1,0,0),'z+':(0,0,1),'z-':(0,0,-1),'y+':(0,1,0)}

def artwork(credit, repo):
    # Cream enamel, brushed metal rim and a small double-track mark.
    result=Image.new('RGBA',(WIDTH,HEIGHT),'#344f5a')
    d=ImageDraw.Draw(result)
    d.rounded_rectangle((1,1,502,88),5,fill='#b1bfc0',outline='#637578',width=2)
    d.rounded_rectangle((5,5,498,84),3,fill='#fcfbef',outline='#fffef8')
    for x in (17,486):
        d.ellipse((x-5,40,x+5,50),fill='#afbbbf',outline='#606e76')
        d.line((x-2,47,x+2,43),fill='#405061',width=2)
    for i,color in enumerate(('#bb392f','#0c3246','#0a807f')):
        y=17+10*i
        d.polygon([(54,y),(95,y),(91,y+6),(50,y+6)],fill=color)
    for text,x,y,w,size,ink in [(credit,280,31,348,34,'#112c3f'),
                               (repo.removeprefix('https://'),252,65,446,24,'#055952')]:
        while size>=12:
            f=ImageFont.truetype('DejaVuSansCondensed-Bold.ttf',size)
            if f.getlength(text)<w:break
            size-=1
        else:raise ValueError('Text too long for passenger plaque')
        d.text((x,y),text,font=f,fill=ink,anchor='mm')
    return result

def insert(atlas, credit, repo):
    w,h=atlas.size
    image=artwork(credit,repo)
    for y0 in (h-108, h-218, 61):
        for x0 in range(w-590,0,-48):
            cell=atlas.crop((x0,y0,x0+520,y0+106))
            if cell.getcolors(1) != [(520*106,(225,229,232,255))]: continue
            x,y=x0+8,y0+8
            ImageDraw.Draw(atlas).rectangle((x-6,y-6,x+WIDTH+5,y+HEIGHT+5),image.getpixel((0,0)))
            atlas.paste(image,(x,y))
            return [((x+u)/w,1-(y+v)/h) for u,v in
                    ((1,1),(1,HEIGHT-1),(WIDTH-1,HEIGHT-1),(WIDTH-1,1),(-3,8))]
    raise ValueError('No free atlas slot for interior credit')

def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])

def row(kind,values):
    return ('\n'+kind+' '+' '.join(f'{a:.8f}' for a in values)).encode('ascii')

def mount(raw, uv, surfaces):
    """A 4 mm enamel plate. Its back lies behind the attachment plane."""
    if not surfaces:return raw
    verts, tail=raw.split(b'\nvt ',1)
    coords, tail=tail.split(b'\nvn ',1)
    normals, groups=tail.split(b'\ng ',1)
    start=0 if groups.startswith(b'interior\n') else groups.index(b'\ng interior\n')
    end=groups.find(b'\ng ',start+1)
    if end<0:end=len(groups.rstrip())
    vi=verts.count(b'\nv ')+1
    ti=coords.count(b'\nvt ')+2
    ni=normals.count(b'\nvn ')+2
    vs,ns,fs=[],[],[]
    for x,y,z,face,width in surfaces:
        if not (.20<=width<=1.20 and 0.8<y<6.2 and abs(x)<1.65 and abs(z)<15):
            raise ValueError((x,y,z,face,width))
        n=NORMALS[face]
        up=(0,0,1) if face=='y+' else (0,1,0)
        right=cross(up,n)
        origin=(x,y,z)
        height=width*HEIGHT/WIDTH
        for inset in (0,-.004):
            for u,v in ((-1,1),(-1,-1),(1,-1),(1,1)):
                vs.append(row('v',[origin[i]+right[i]*u*width*.5+up[i]*v*height*.5+inset*n[i] for i in range(3)]))
        dirs=(n,tuple(-i for i in n),tuple(-i for i in right),right,up,tuple(-i for i in up))
        for side,order in enumerate(((0,1,2,3),(7,6,5,4),(4,5,1,0),(3,2,6,7),(4,0,3,7),(1,5,6,2))):
            ns.append(row('vn',dirs[side]))
            for tri in ((0,1,2),(0,2,3)):
                fs.append(('\nf '+' '.join(f'{vi+order[i]}/{ti+(4 if side else i)}/{ni+side}' for i in tri)).encode('ascii'))
        vi+=8
        ni+=6
    return (verts+b''.join(vs)+b'\nvt '+coords+b''.join(row('vt',p) for p in uv)+
            b'\nvn '+normals+b''.join(ns)+b'\ng '+groups[:end]+b''.join(fs)+groups[end:])
