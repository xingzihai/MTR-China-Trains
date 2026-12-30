"""Fit the metro roof plant in the original OBJ frame, shared by both MTRs.

Source anchors, not factory drawings:
* The audited vehicle and electrical families come from Metro/gallery/catalog.js,
  Metro/tools/metro.py and docs/identity.tsv. Keep existing pan positions and
  never infer an overhead pickup from the supplier.
* Guangzhou Metro, doi:10.13890/j.issn.1000-128x.2017.03.026 section 1.1.
  A1 HVAC overall envelope 2950 x 1850 x 455 mm, including flexible ducts,
  four resilient mounts. The rotor sizes are illustrative.
* https://hlj.cnr.cn/jdxw/201103/t20110328_507835919.html (cold-weather
  twin units); https://www.motc.gov.tw/uploaddowndoc?file=divpubreg%2F431%2F202106071005320.pdf&filedisplay=202106071005320.pdf
  (end-mounted independent units, p.55); CN215553168U (end fairing principle).
* Except for the A1 envelope these are modelling approximations fitted to the
  existing roof. Panel splits, wiring and vent pitches are NOT measured data.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from io import BytesIO
import json
from collections import defaultdict
import numpy as np
from PIL import Image
import instances
from detail.geometry import Mesh
from detail.parts import bend, turned

# Variants of the existing double-fan cartridge. Group by actual stock
# family, climate, electrical equipment and loading gauge, not line colour.
#                   access panels, slats, intake width, depth, lip height
GRILLES = {
    'A1':       (2, 6, 1.22, .465, .012),
    'legacy':   (3, 5, 1.25, .57, .015),
    'compact':  (2, 5, 1.05, .50, .012),
    'A':        (2, 9, 1.32, .69, .014),
    'B':        (2, 7, 1.16, .61, .014),
    'As':       (2, 8, 1.25, .65, .016),
    'ducted':   (1, 9, 1.18, .70, .018),
    'city':     (3, 9, 1.36, .71, .02),
    'express':  (2, 10, 1.30, .72, .017),
    'winter':   (2, 6, 1.27, .72, .042),
    'Q':        (3, 8, 1.23, .65, .016),
    'M':        (1, 6, 1.28, .63, .016),
    'airport':  (2, 6, 1.18, .59, .014),
    'heavy':    (3, 7, 1.29, .65, .015),
    'light':    (2, 8, 1.11, .64, .013),
}
FAMILIES = {
    'A1': 'gz1',
    'legacy': 'bj1 bj2 tj1 sh1 tp301',
    'compact': 'gz5',
    'A': 'bj14 sh2 sh11 sz1 wh6 sjz1 ty2 lz1',
    'B': 'gz3 cd1 cd3 cq1 xa2 zz1 cs2 nb1 sx1 jn1 fz1 xm1 nc1 fs2 nn1 ly1 dl2',
    'As': 'cq10',
    'ducted': 'hz1 su1 cz1 xz1 nt1 hf1 gy1',
    'city': 'gz18 wzs1',
    'express': 'cd18 hz19 sz11 bj19 dg2 jh1',
    'winter': 'sy1 hh1 heb1 cc1 wl1',
    'M': 'hkm',
    'Q': 'hkq',
    'airport': 'tyexp tyloc',
    'heavy': 'tp381 khred sh14 nj1',
    'light': 'tcgreen wh2 qd3 wx1 km1',
}
TYPES = {key: family for family, keys in FAMILIES.items() for key in keys.split()}

DARK, RUBBER, CAST, MID, CAP, RIM = ('354149','202932','656f78','89959c','aab5bc','cbd3d9')


class Palette:
    """Reuse only centres of opaque 16 px paint chips of the correct atlas."""
    stock = False
    profile = {}

    def __init__(self, raw):
        with Image.open(BytesIO(raw)) as page:
            w, h = page.size
            chips = np.array(page.crop((0, 0, 16*((w-1824)//16), 192)).convert('RGBA'))[8::16,8::16]
        y,x = np.where(chips[:,:,3] == 255)
        self.rgb = chips[y,x,:3].astype('i4')
        self.uv = np.column_stack(((x*16+8)/w, 1-(y*16+8)/h))
        self.samples = {}

    def sample(self, colour):
        if colour not in self.samples:
            d = self.rgb - list(bytes.fromhex(colour))
            self.samples[colour] = self.uv[(d*d).sum(axis=1).argmin()]
        return self.samples[colour]


def _slot(m, x, y, z, width, depth, colour):
    a,b = width/2,depth/2
    m.face([(x-a,y,z-b),(x-a,y,z+b),(x+a,y,z+b),(x+a,y,z-b)], colour)


def _intake(m, z, family, scale, width, length):
    panels, slots, w, d, lip = GRILLES[family]
    w *= scale
    y = 3.81
    # Backing seals and folded metal louvres fitted in the clear space
    # between the rotor guards. Retain the asset's labels and latch UVs.
    _slot(m,0,y+.003,z,w+.052,d+.052,CAST)
    _slot(m,0,y+.005,z,w+.018,d+.018,RUBBER)
    pitch = d/slots
    for i in range(slots):
        a = z-d*.5+(i+.055)*pitch
        b = a+.69*pitch
        m.face([(-w*.5,y+.006,a),(-w*.5,y+.023,b),
                (w*.5,y+.023,b),(w*.5,y+.006,a)],MID)
        _slot(m,0,y+.024,b,w,.011,RIM)
    for i in range(panels+1):
        x = w*(i/panels-.5)
        m.box(x-.012,y+.004,z-d*.5-.014,x+.012,y+.028,z+d*.5+.014,CAP)
    for s in (-1,1):
        offset = s*(d/2+.025)
        m.box(-w*.5-.017,y+.003,z+offset-.011,w*.5+.017,y+.015+lip,z+offset+.011, MID)
        # Rollover at joint between lid and stainless-steel tub.
        x = (width-.008)*s
        m.box(x-s*.015,3.731,z-length+.021,x+s*.006,3.745,z+length-.021,CAST)
        for t in (-1,1):
            p = z+t*(length-.139)
            m.box(x-.035,3.557,p-.067,x+.035,3.64,p+.067,RUBBER)
            m.box(x-.04,3.64,p-.071,x+.04,3.657,p+.071,MID)
            _slot(m,x+s*.023,3.658,p,.024,.046,RIM)
        # Low resilient wiring glands into the shoulder trunking. The
        # centre is clear of both louvre banks, including on the short A1.
        x = width*s
        m.box(x,3.619,z-.033,x+s*.038,3.696,z+.033,CAST)
        bend(m,[(x,3.658,z), (x+s*.051,3.658,z),
                (1.018*scale*s,3.642,z),(1.039*scale*s,3.6,z)],.014,RUBBER,'body',6)


def _ramp(m, z, sign, scale, rise, run):
    """Taper on the *end* of the pod, leaving the side intakes exposed."""
    w = scale*.888
    sections = [(0,3.795),(.24,3.795-rise*.153),(.78,3.795-rise*.91),(1,3.795-rise)]
    for (a,y),(b,Y) in zip(sections,sections[1:]):
        u,v = z+sign*run*a,z+sign*run*b
        m.face([(-w,y,u),(w,y,u),(w,Y,v),(-w,Y,v)], CAP,'body',(0,1,0))
        for s in (-1,1):
            m.face([(w*s,y,u),(w*s,Y,v),(w*s,3.558,v),(w*s,3.558,u)],
                   MID,'body',(s,0,0))
    t = z + sign*run
    m.face([(-w,3.558,t),(-w,3.795-rise,t),(w,3.795-rise,t),(w,3.558,t)],
           CAST,'body',(0,0,sign))


def _pan(m, z, scale):
    # Existing feeder ends on twin ceramic posts. Extend the bolted lug
    # towards the roof penetration only; the shoe and the uplift stay put.
    for s in (-1,1):
        x = s*.687*scale
        end = z+.46
        m.box(x-.089,3.546,end-.103,x+.089,3.626,end+.103,CAST)
        m.box(x-.067,3.626,end-.08,x+.067,3.64,end+.08,CAP)
        turned(m,(x,3.64,end),(0,1,0),
               [(0,.046,DARK),(.039,.046,RUBBER),(.052,.069,RUBBER),(.066,.038,CAST),
                (.092,.038,RUBBER),(.101,.062,RUBBER),(.117,.034,CAST),(.14,.032,DARK)],
               'body',8,False)
        bend(m,[(x,3.842,z),(x,3.846,z+.117),(x,3.838,z+.298),
                (x,3.824,z+.387),(x,3.803,z+.435),(x,3.762,end)],.021,RUBBER,'body',7)
        m.rod((x,3.844,z+.024),(x,3.845,z+.084),.029,MID,n=6)


def _append(raw, m):
    """Add ordinary body faces, preserving the reverse-cab and NTE bindings."""
    before, rest = raw.split(b'\nvt ',1)
    uv, rest = rest.split(b'\nvn ',1)
    vn, groups = rest.split(b'\ng ',1)
    v0,t0,n0 = before.count(b'\nv '),uv.count(b'\nvt ')+1,vn.count(b'\nvn ')+1
    before += b''.join(b'\nv %.7f %.7f %.7f'%p for p in m.v)
    uv += b''.join(b'\nvt %.9f %.10f'%p for p in m.vt)
    vn += b''.join(b'\nvn %.7f %.7f %.7f'%p for p in m.vn)
    extra = b''.join(b'\nf'+b''.join(b' %d/%d/%d'%(i+v0,j+t0,k+n0) for i,j,k in f)
                     for f in m.groups['body'])
    groups = b'\ng '+groups
    base = groups.index(b'\ng body\n')
    end = groups.index(b'\ng ',base+1)
    return b''.join((before,b'\nvt ',uv,b'\nvn ',vn,groups[:end],extra,groups[end:]))


def _a1(raw, p, a, b, width, owners, read, write):
    """Resize the two shared A1 roof assemblies, retaining native instancing.

    Position definitions can be flipped for each fan and again by the cab.
    Find offsets in source coordinates and encode them for *each* end car.
    """
    centers = a+2.367,b-2.367
    fz = 2.95/3.824
    fx = .925/width
    def inside(xyz):
        x,y,t = xyz.T
        return ((abs(x)<.95)&(y>=3.539)&(y<=3.842)&
                (np.minimum(abs(t-centers[0]),abs(t-centers[1]))<1.913))

    def resize(xyz):
        q = xyz.copy()
        x,y,t = q.T
        center = np.where(t<0,centers[0],centers[1])
        # The motor, mesh and raised cross bars remain circular.
        fan = (abs(x)<.613)&(y>=3.81)&(abs(t-center)>.44)
        x *= np.where(fan, fz, fx)
        t[:] = center+(t-center)*fz
        y[y==3.539] = 3.841-.455
        return q

    moved = inside(p)
    q = resize(p)
    # Limit changes to the HVAC assembly. If future compaction mixes parts
    # or welds a live mesh to the casing we should fail instead of tearing it.
    groups = {}
    for group in raw.split(b'\ng ')[1:]:
        name = group.split(b'\n',1)[0].decode()
        indices = np.fromstring(group.split(b'\nf ',1)[1].replace(b'\nf ',b' ').replace(b'/',b' '),
                                dtype='i4',sep=' ').reshape(-1,3)[:,0]-1
        if not moved[indices].any():
            continue
        if name=='body':
            assert (moved[indices].reshape(-1,3).sum(axis=1)%3==0).all()
            continue
        assert name.startswith('repeat_body_') and moved[indices].all(),name
        groups[name] = np.unique(indices)
    assert len(groups)==6
    for model in owners:
        props = json.loads(read(instances.path(model['modelPropertiesResource'])))
        filename = instances.path(model['positionDefinitionsResource'])
        table = json.loads(read(filename))
        names = {g:part['positionDefinitions'] for part in props['parts'] for g in part['names']}
        entry = {row['name']:row for row in table['positionDefinitions']}
        mounts = dict(instances.mounts(props,table))
        k = -1 if names['body']==['back'] else 1
        for group, indices in groups.items():
            key, = names[group]
            assert sum(key in refs for refs in names.values())==1
            corrected = dict(name=key)
            for s,d in mounts[group][1]:
                direction = [s,1,s]
                world = p[indices]*direction + d
                assert inside(world).all()
                offsets = resize(world) - q[indices]*direction
                assert np.max(np.ptp(offsets,axis=0))<1e-6
                sign,loc = instances.transform((s,*np.rint(offsets.mean(axis=0)*1e7).astype(int)),k)
                corrected.setdefault('positionsFlipped' if sign<0 else 'positions',[]).append(loc)
            entry[key].clear()
            entry[key].update(corrected)
        list(instances.mounts(props,table))
        write(filename,instances.as_bytes(table))
    header,rest = raw.split(b'\nvt ',1)
    rows = header.split(b'\nv ')
    for i in np.flatnonzero(moved):
        rows[i+1] = b'%.7f %.7f %.7f'%tuple(q[i])
    return b'\nv '.join(rows)+b'\nvt '+rest


def _detail(key, raw, owners, read, write, palette):
    head = raw.split(b'\nvt ',1)[0].split(b'\nv ',1)[1]
    p = np.fromstring(head.replace(b'\nv ',b' '),sep=' ').reshape(-1,3)
    # First two apex vertices are the crown of the saloon. Profiled cab
    # surfaces are built separately and run beyond b towards the windscreen.
    a,b = sorted(p[(p[:,1]==3.616)&(p[:,0]==0),2][:2])
    shell = p[(p[:,1]==3.539)&(abs(p[:,2]-(a+2.367))<1.913)&(abs(abs(p[:,0])-.905)<.03)]
    assert len(shell)==4 and abs(shell[:,2].min()-a-.455)<1e-6,(key,a,b)
    width = float(max(shell[:,0]))
    scale = width/.899
    length = 1.912
    family = TYPES[key]
    if family=='A1':
        raw = _a1(raw,p,a,b,width,owners,read,write)
        width, length = .925,1.475
    m = Mesh(palette)
    for z in (a+2.367, b-2.367):
        _intake(m,float(z),family,scale,width,length)
        if family in ('express','city'):
            for sign in (-1,1):
                _ramp(m,float(z)+sign*length,sign,scale,.164,.344 if family=='city' else .278)
    if abs(p[:,1].max()-5.38)<1e-5 or key=='gz5' and p[:,1].max()>4:
        _pan(m,float(a+7.326),scale)
    return _append(raw,m)


def apply(vehicles,read,write):
    """Patch each shared file once. Do not add new textures or draw groups."""
    models = defaultdict(list)
    palettes = {}
    for car in vehicles:
        if not car['id'].startswith('cmetro_'):
            continue
        model = car['models'][0]
        models[instances.path(model['modelResource'])].append(model)
    for filename,owners in models.items():
        key = filename.rsplit('/',1)[1].split('_',1)[0]
        texture = instances.path(owners[0]['textureResource'])
        if texture not in palettes:
            palettes[texture] = Palette(read(texture))
        write(filename,_detail(key,read(filename),owners,read,write,palettes[texture]))
