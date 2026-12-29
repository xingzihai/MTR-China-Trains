"""Mount a small, driver-facing credit plate on the padded edge of each desk.

The generated objects use metres and +Y up. The two triangles of the original
keyboard legend locate the desk, including narrow desks, both ends of a
locomotive, the low profile on monorails and the heritage tram plinth. Reused
head/tail models are decorated once; MTR applies their native part transforms.
"""
from io import BytesIO
from pathlib import Path
import json
import interior_credit
import mark_metro, mark_rail, mark_urban
from math import sqrt
from PIL import Image, ImageDraw, ImageFont

CREDIT = 'powered by xingzihai'
REPO = 'https://github.com/xingzihai/MTR-China-Trains'
WIDTH, HEIGHT = 608, 80


def artwork(credit, repo, antique=False):
    """A ceramic maker's mark with a brushed rim and two captive screws."""
    fill, rim, ink, accent = ('#302720','#cba871','#ffebbe','#f0c380') if antique else (
        '#182c40','#92a9b8','#f3fbff','#7fe3d4')
    img = Image.new('RGBA', (WIDTH, HEIGHT), '#273640')
    brush = ImageDraw.Draw(img)
    brush.rounded_rectangle((1,1,WIDTH-2,HEIGHT-2), 5, fill, rim, width=3)
    for x in (17,WIDTH-18):
        brush.ellipse((x-6,34,x+6,46), fill=rim, outline='#080e17')
        brush.line((x-3,43,x+3,37),fill=fill,width=2)
    for txt, y, size, color in ((credit, 24, 34, ink), (repo.removeprefix('https://'), 58, 24, accent)):
        while size:
            face = ImageFont.truetype('DejaVuSansCondensed-Bold.ttf',size)
            if face.getlength(txt) < WIDTH-64:
                break
            size -= 1
        if size < 12:
            raise ValueError('Plate inscription too long')
        brush.text((WIDTH//2,y), txt, font=face, anchor='mm',fill=color)
    return img


def _atlas(raw, credit, repo):
    with Image.open(BytesIO(raw)) as src:
        atlas = src.convert('RGBA')
    w,h = atlas.size
    # These strips are outside the populated shelves in this release. Do not
    # cover an existing tile if atlas packing changes in a future build.
    for y in (h-HEIGHT-8,72):
        slot = atlas.crop((w-2*WIDTH-48,y-7,w,y+HEIGHT+7))
        if slot.getcolors(maxcolors=1) == [(slot.width*slot.height,(225,229,232,255))]:
            break
    else:
        raise ValueError('No unoccupied strip in the atlas for cab plates')
    coords = {}
    for old,x in ((False,w-WIDTH-10),(True,w-2*WIDTH-34)):
        tile = artwork(credit, repo, old)
        ImageDraw.Draw(atlas).rectangle((x-6,y-6,x+WIDTH+5,y+HEIGHT+5),tile.getpixel((0,0)))
        atlas.paste(tile,(x,y))
        coords[old] = [((x+u)/w,1-(y+v)/h) for u,v in (
            (1,1),(1,HEIGHT-1),(WIDTH-1,HEIGHT-1),(WIDTH-1,1),(-3,4))]
    coords["saloon"] = interior_credit.insert(atlas,credit,repo)
    out = BytesIO()
    atlas.save(out, format='PNG', compress_level=3)
    return out.getvalue(), (w,h), coords


def _desks(vertices, uv, faces, w, h):
    # The writer stores label UVs one pixel inside their image bounds.
    coords = [None]
    for line in uv:
        x,y = map(float,line.split())
        coords.append((round(x*w), round((1-y)*h)))
    marks = []
    for face in faces.splitlines():
        if not face.startswith(b'f '):
            continue
        a,b,c = face[2:].split()
        t1,t2,t3 = (f.split(b'/') for f in (a,b,c))
        if t1[1]==t2[1]:
            continue
        tl,bl,br = (coords[int(t[1])] for t in (t1,t2,t3))
        if tl[0]!=bl[0] or bl[1]!=br[1]:
            continue
        size = br[0]-tl[0],br[1]-tl[1]
        if size not in ((424,57),(462,64)):
            continue
        old = size==(462,64)
        left, lower, right = [tuple(map(float,vertices[int(t[0])-1].split())) for t in (t1,t2,t3)]
        if abs(abs(left[2]-lower[2])-(.095 if old else .061))>1e-5:
            continue
        mid = (left[0]+right[0])/2
        direct = 1 if left[2]>lower[2] else -1
        desk = (left[2]+right[2])/2 + direct*(.152 if old else .205)
        top = 1.702 if old else left[1]-.002
        marks.append((mid,top,desk,direct,old))
    if len(marks) not in (1,2) or len({m[3] for m in marks})!=len(marks):
        raise ValueError('Missing or ambiguous keyboard legend')
    return marks


def _mount(raw, size, coords):
    verts, tail = raw.split(b'\nvt ',1)
    uv, tail = tail.split(b'\nvn ',1)
    normals, groups = tail.split(b'\ng ',1)
    start = 0 if groups.startswith(b'interior\n') else groups.index(b'\ng interior\n')
    end = groups.find(b'\ng ',start+1)
    end = len(groups.rstrip()) if end<0 else end
    v = verts.split(b'\nv ')[1:]
    vt = uv.split(b'\nvt ')
    marks = _desks(v,vt,groups[start:end],*size)
    vi,ti,ni = len(v)+1,len(vt)+1,normals.count(b'\nvn ')+2
    new_v,new_t,new_n,new_f = [],[],[],[]

    def record(target,kind,values):
        target.append(('\n'+kind+' '+' '.join(f'{a:.8f}' for a in values)).encode('ascii'))

    for x,y,z,d,old in marks:
        # A shallow wedge clamps to the driver's edge below the top surface.
        # Neither the controls nor the key legend are obscured.
        edge = .269 if old else .301
        half = .246
        rear = edge-.035
        outline = [(-edge,-.006),(-edge-.051,-.042),(-rear,-.068),(-rear,-.018)]
        points = [(x+side*d*half,y+dy,z+d*dz) for side in (1,-1) for dz,dy in outline]
        for p in points:
            record(new_v,'v',p)
        for pair in coords[old]:
            record(new_t,'vt',pair)
        for side, order in enumerate(((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,3,2,1),(4,5,6,7))):
            a,b,c = [points[i] for i in order[:3]]
            u,r,s = [b[i]-a[i] for i in range(3)]
            U,R,S = [c[i]-a[i] for i in range(3)]
            n = r*S-s*R, s*U-u*S, u*R-r*U
            norm = sqrt(sum(k*k for k in n))
            record(new_n,'vn',[k/norm for k in n])
            for triangle in ((0,1,2),(0,2,3)):
                row = ['%d/%d/%d'%(vi+order[i],ti+(4 if side else i),ni+side) for i in triangle]
                new_f.append(('\nf '+' '.join(row)).encode('ascii'))
        vi+=8
        ti+=5
        ni+=6
    return (verts+b''.join(new_v)+b'\nvt '+uv+b''.join(new_t)+b'\nvn '+normals+b''.join(new_n)+
            b'\ng '+groups[:end]+b''.join(new_f)+groups[end:]),len(marks)


def overlays(index, read, directory, credit=CREDIT, repo=REPO):
    """Return replacement OBJ/PNG data keyed by ZIP path, leaving inputs intact."""
    output, atlases, seen = {}, {}, set()
    protected = {}
    desks, cabs, plaques, cabins = 0, 0, 0, 0
    source = Path(__file__).resolve().parents[2]
    catalog = {}
    for group,module in (('Rail',mark_rail), ('Metro',mark_metro), ('Urban',mark_urban)):
        text = (source/group/'gallery/catalog.js').read_text(encoding='utf8')
        for card in json.loads(text.split('=',1)[1].strip().rstrip(';')):
            for car in card['cars']:
                catalog[car['id']] = module,card
    for vehicle in index['vehicles']:
        model = vehicle['models'][0]
        obj = 'assets/'+model['modelResource'].replace(':','/',1)
        tex = 'assets/'+model['textureResource'].replace(':','/',1)
        if obj in seen:
            continue
        seen.add(obj)
        raw = read(obj)
        module, card = catalog[vehicle['id']]
        surfaces = module.placements(vehicle,raw,card)
        if not surfaces:
            if 'kind:freight' in vehicle['tags']:
                continue
            raise ValueError(f'No interior marks on {obj}')
        if tex not in atlases:
            try:
                page,size,coords = _atlas(read(tex), credit, repo)
                output[tex]=directory/tex.replace("/","_")
                output[tex].write_bytes(page)
            except ValueError as e:
                raise ValueError(f'{tex}: {e}') from e
            atlases[tex] = size,coords
        try:
            count=0
            if b'\ng cabopen\n' in raw:
                raw, count = _mount(raw,*atlases[tex])
                desks += count
                cabs += 1
            output[obj]=directory/obj.replace("/","_")
            output[obj].write_bytes(interior_credit.mount(raw,atlases[tex][1]['saloon'],surfaces))
            protected[obj]=8*(len(surfaces)+count)
        except ValueError as e:
            raise ValueError(f'{obj}: {e}') from e
        plaques += len(surfaces)
        cabins += 1
    print(f'Cab plates: {desks} desk locations, {cabs} cab meshes, {len(atlases)} texture atlases.')
    print(f'Additional interior plates: {plaques} locations in {cabins} different vehicle meshes.')
    return output, protected
