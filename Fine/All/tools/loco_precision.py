"""Class-specific running gear for the rail locomotives of the Fidelity pack.

The pivot represents the midpoint of the two extreme axles. Numbers in the
table are new-wheel diameter and consecutive axle distances, starting at
the OUTER end of each truck, in millimetres. The back truck is rotated
about Y, including the axles, brakes and all their small components.

Evidence for the dimensions (other detailing is representative):
HXD3D https://www.crrcgc.cc/dl/2016-04/20/article_D801B2B30B0E487880A9ED77E479BC3B.html
       https://m.kezhandl.com/h-nd-153.html (16,720 mm extreme wheelbase)
HXD3  https://www.crrcgc.cc/dl/2017-03/27/article_499F77968AAC4C8BBDD7F056EAFD9CF3.html
HXD3C https://www.crrcgc.cc/dl/2017-03/28/article_7983750FF0F340E98A6354930487BABE.html
       https://doc.mbalib.com/view/037242af3c48e16057475260f25b137f.html (14,700)
HXD1C https://www.crrcgc.cc/qsy/2014-01/06/article_CCED99A139524B0EB88892EA7F5F6A64.html
HXD1D https://zh.wikipedia.org/wiki/和谐1D型电力机车
HXD1  https://zh.wikipedia.org/wiki/和谐1型电力机车
HXD2  https://www.crrcgc.cc/crrcgc/2016-01/25/article_47197D8E883743EAAC68957E13618DB0.html
FXD1-J https://china-emu.cn/Trains/Model/CR200J1-A/
SS8 https://china-emu.cn/Trains/Model/Detail-40092-306-S.html
SS9G https://www.yeyahui.com/archives/73958.html
SS4G https://www.newton.com.tw/wiki/韶山機車/10665081
DF4B https://zh.wikipedia.org/wiki/东风4B型内燃机车
DF4D https://blog.sina.com.cn/s/blog_44f59d72010007f2.html
DF8B https://zh.wikipedia.org/wiki/东风8B型内燃机车
DF11 https://zh.wikipedia.org/wiki/东风11型内燃机车
DF11G https://scaletoy.cn/8529/
"""
# SPDX-License-Identifier: AGPL-3.0-only
from io import BytesIO
import json
from math import acos, cos, sin, pi
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image

import instances

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from detail import finishes, running, surface
from detail.geometry import Mesh
from detail.running import _CAST, _FRAME, _HOSE, _bolt, _hex, _sleeve


# id -> diameter, pitch, brake disc, height of central support, extreme wheelbase.
# The cab deck is lower than on a full-size locomotive. As on other MTR stock
# it conceals the upper rim. The contact point and rolling radius do not move.
SPECS = {
    'hxd3d': (1250, (2350, 2000), True, 1195, 16720),
    'hxd3': (1250, (2250, 2000), False, 0, 14700),
    'hxd3c': (1250, (2250, 2000), False, 0, 14700),
    'hxd1c': (1250, (2250, 2000), False, 0, 16260),
    'hxd1d': (1250, (2150, 2000), True, 0, None),
    'hxd1': (1250, (2800,), True, 0, None),
    'hxd2': (1250, (2600,), False, 0, None),
    'cr200j_power': (1250, (2900,), True, 0, 11900),
    'ss4g': (1250, (2900,), False, 1070, 11100),
    'ss8': (1250, (2900,), False, 1050, 11900),
    'ss9g': (1250, (2150, 2150), False, 1200, 15870),
    'df4b': (1050, (1800, 1800), False, 0, None),
    'df4d': (1050, (1800, 1800), False, 0, None),
    'df8b': (1050, (1800, 1800), False, 0, None),
    'df11': (1050, (2000, 2000), False, 0, None),
    'df11g': (1050, (2000, 2000), False, 0, None)
}


class Page:
    """Read the actual colour chips, cast-metal and rubber in the existing UV map."""
    stock = True
    profile = {}

    def __init__(self, data):
        self.colors = {}
        self.tiles = {}
        with Image.open(BytesIO(data)) as page:
            self.width, self.height = page.size
            assert page.mode == 'RGBA'
            strip = page.crop((0, 0, self.width, 192))
            self.chips = {strip.crop((x, y, x+16, y+16)).tobytes(): self.uv(x+8, y+8)
                          for y in range(0, 192, 16) for x in range(0, self.width, 16)}
            # Re-find the padded tiles rather than copying or reallocating a
            # single texel of the car texture. The maps were losslessly packed.
            raw = page.tobytes()
            for c in (_CAST, _FRAME, _HOSE):
                original = running_tile(c)
                size = original.width
                # First and last rows repeat in the padding.
                offset = raw.find(original.crop((0, 1, size, 2)).tobytes())
                if offset < 0 or offset % 4:
                    raise ValueError('Missing material on rail page: ' + c)
                y, x = divmod(offset//4, self.width)
                y -= 1
                if original.tobytes() != page.crop((x, y, x+size, y+size)).tobytes():
                    raise ValueError('Corrupt rail hardware tile: ' + c)
                self.tiles['pbr', c] = [self.uv(x+i, y+j) for i, j in
                                        [(1, 1), (1, size-1), (size-1, size-1), (size-1, 1)]]

    def uv(self, x, y):
        return x/self.width, 1-y/self.height

    def sample(self, c):
        if c not in self.colors:
            chip = finishes.pigment(bytes.fromhex(c)).convert('RGBA')
            self.colors[c] = self.chips[chip.tobytes()]
        return self.colors[c]


def running_tile(c):
    """Use the original renderer's pigment and grain functions."""
    from detail.geometry import Atlas
    a = Atlas(2048, 1024)
    finishes.texture(a, c, [(0, 0, 0), (0, 1, 0), (0, 0, 1)])
    x, y, w, h = a.rectangles[0]
    return a.image.crop((x+6, y+6, x+w-6, y+h-6))


def axles(pitch):
    z = [sum(pitch)/2000]
    for gap in pitch:
        z.append(round(z[-1]-gap/1000, 5))
    return z


class Truck(Mesh):
    """Keep the shared bearing, cable and resilient mount. Adapt the inner
    face to the 1353 mm wheel back-to-back and cap each wheel at deck level."""
    gauge = {.642: .6765, .653: .6845, .672: .699, .69: .712, .705: .726}
    wheel_radius = None

    def face(self, points, *args, **kwargs):
        if self.wheel_radius is not None:
            points = [((1 if x > 0 else -1)*self.gauge.get(abs(x), abs(x)), y, z)
                      for x, y, z in points]
        super().face(points, *args, **kwargs)

    def box(self, x, y, z, X, Y, Z, *args, **kwargs):
        if self.wheel_radius is not None and abs(x) == .639 and abs(X) == .84:
            r = self.wheel_radius
            span = ((r+.034)**2 - (.969-.180-r)**2)**.5
            middle = (z+Z)*.5
            z, Z = middle-span, middle+span
            x = .6765 if x > 0 else -.6765
        super().box(x, y, z, X, Y, Z, *args, **kwargs)


def disc_brake(m, s, z, h, r):
    """Ventilated annulus on the wheel web with a visible shoe and carrier."""
    prev = None
    for R, x, paint in ((.474, .827, _CAST), (.494, .847, '56646c'), (.565, .85, '717c85'),
                        (.580, .85, 'bac2c5'), (.590, .85, '687884'), (.724, .85, '9ba6ac'),
                        (.741, .85, '64737c'), (.759, .85, '9ba6ac'), (.774, .85, '717c85'),
                        (.786, .839, '596572'), (.786, .825, _CAST)):
        limit = acos((h-.965)/(R*r))
        edge = [(x*s, h-R*r*cos(limit*(j/20-1)), z-s*R*r*sin(limit*(j/20-1)))
                for j in range(41)]
        if prev:
            for i in range(1, len(edge)):
                m.face((prev[i-1], prev[i], edge[i], edge[i-1]), paint, normal=(s, 0, 0))
        prev = edge
    for j in range(-4, 5):
        t = j*pi/8
        _hex(m, s, .852, h-.525*r*cos(t), z+.525*r*sin(t), .014, 'b6b7b1', .006)
    # Caliper is on the inboard edge of the leading wheel.
    m.box(s*.856, h-.183, z-.523, s*.942, h+.042, z-.354, _CAST)
    m.box(s*.94, h-.112, z-.534, s*1.009, h+.095, z-.445, _FRAME)
    m.rod((.944*s, h-.092, z-.413), (1.026*s, h-.092, z-.413), .056, '64737c')
    _hex(m, s, 1.026, h-.092, z-.413, .023)


def tread_brake(m, s, z, h, r):
    # The upper end of a full-height brake shoe would pierce the MTR floor.
    prev = None
    for i in range(7):
        t = -.426 + .105*i
        edge = [(s*x, h+sin(t)*R, z-cos(t)*R) for x, R in
                ((.722, r+.012), (.812, r+.012), (.812, r+.081), (.722, r+.081))]
        if s < 0:
            edge.reverse()
        if prev:
            _sleeve(m, prev, edge, _CAST)
        else:
            m.face(edge[::-1], '596572')
        prev = edge
    m.face(prev, '596572')
    m.box(.795*s, h-.117, z-r-.045, .982*s, h+.108, z-r-.115, _FRAME)
    _bolt(m, s, .984, h-.034, z-r-.074, .024)


def axle(m, r, z, disc):
    h = .18+r
    m.rod((-1.013, h, z), (1.013, h, z), .097, _CAST, n=12)
    # Cylindrical drive housing, reduction case, bolted flange and ribs.
    m.rod((-.541, h-.084, z-.372), (.334, h-.084, z-.372), .231, _FRAME, n=20)
    for x in (-.507, -.409, .247):
        m.rod((x, h-.084, z-.372), (x+.024, h-.084, z-.372), .241, _CAST, n=20)
    m.box(.296, h-.242, z-.546, .575, h+.117, z+.147, _CAST)
    m.rod((.577, h-.043, z-.049), (.607, h-.043, z-.049), .196, '515961', n=18)
    for i in range(8):
        _bolt(m, 1, .608, h-.043+.154*cos(i*pi/4), z-.049+.154*sin(i*pi/4), .017)
    for s in (-1, 1):
        m.wheel_radius = r
        running._wheel(m, s, z, h, r, False)
        m.wheel_radius = None
        (disc_brake if disc else tread_brake)(m, s, z, h, r)
        # Split link from axlebox to frame. Lower bracket and damper.
        x = 1.196*s
        m.rod((x, h-.071, z+.132), (x, h-.049, z+.324), .031, '53606a')
        for dy, dz in ((-.071, .132), (-.049, .324)):
            m.rod((1.113*s, h+dy, z+dz), (1.219*s, h+dy, z+dz), .047, _CAST)
            _hex(m, s, 1.22, h+dy, z+dz, .024, 'bac2c5')
        m.box(.985*s, h-.079, z+.3, 1.147*s, .89, z+.361, _FRAME)
        m.box(1.124*s, h-.089, z-.373, 1.213*s, h-.046, z-.215, _CAST)
        x = 1.204*s
        m.rod((x, h-.073, z-.339), (x, .821, z-.339), .043, '3d4145')
        m.rod((x, .821, z-.339), (x, .913, z-.339), .022, 'bac2c5')
        m.box(1.106*s, .888, z-.383, 1.231*s, .922, z-.288, _FRAME)
        _bolt(m, s, 1.233, .904, z-.334, .014)


def bogie(page, spec):
    diameter, pitch, disc, support, _ = spec
    z = axles(pitch)
    m = Truck(page)
    layouts = []

    def repeat(start, origins):
        """Compile a symmetric component to native positions inside one truck."""
        group = 'repeat_body_'+str(len(layouts))
        m.groups[group] = m.groups['body'][start:]
        del m.groups['body'][start:]
        poses = tuple((s, 0, 0, round((t-s*origins[0])*1e7))
                      for s in (1, -1) for t in origins)
        layouts.append(('body', group, 0, poses))

    a = z[0]+.378
    m.box(-.62, .854, -.94*a, .62, .946, .94*a, _CAST)
    for s in (-1, 1):
        m.box(.902*s, .821, -a, 1.147*s, .953, a, _CAST)
        m.box(.917*s, .937, -a, 1.155*s, .968, a, _FRAME)
        m.box(.919*s, .793, -a, 1.157*s, .829, a, '3c4349')
        for end in (a, -a):
            m.box(.674*s, .738, end-.051, .934*s, .917, end+.051, _CAST)
            _hex(m, s, 1.151, .877, .975*end, .018, 'a4afb0')
        if support:
            # A raised saddle over the inboard side of this truck bridges
            # to the higher engine-room deck without intruding in the cab.
            height = support/1000
            m.box(.912*s, .964, -.862, 1.103*s, height, .154, _HOSE)
            m.box(.882*s, height-.047, -.958, 1.142*s, height, .189, _FRAME)
    if support > 1100:
        start = len(m.groups['body'])
        running.coil(m, 1.174, .960, -.701, .066, support/1000-.998, .010)
        repeat(start, (-.701, -.327, -.023))
    midpoints = [(v+w)*.5 for v, w in zip(z, z[1:])]
    for mid in midpoints:
        m.box(-1.11, .793, mid-.123, 1.11, .947, mid+.123, _CAST)
    start = len(m.groups['body'])
    running._bolster(m, 1, .718, midpoints[0], True, False)
    repeat(start, midpoints)
    # Reuse an intact rigid wheelset and all its hardware via native MTR
    # offsets. The rotation at the inner end keeps the calipers inboard.
    template = len(m.groups['body'])
    axle(m, diameter/2000, z[0], disc)
    wheelset = 'repeat_body_'+str(len(layouts))
    m.groups[wheelset] = m.groups['body'][template:]
    del m.groups['body'][template:]
    poses = [(1, 0, 0, 0), (-1, 0, 0, 0)]
    if len(z) == 3:
        poses.append((1, 0, 0, round((z[1]-z[0])*1e7)))
    layouts.append(('body', wheelset, 0, tuple(poses)))
    return m, layouts


def shrink_reservoir(car, read, write):
    """Keep underbody equipment clear of the new rolling circles.

    The machine-room transformer and its air tanks are separate from the
    truck. A stretched or relocated tank must also carry every repeated
    strap and cap, even when those have been packed in a flipped template.
    Work in the unflipped frame, and recover the new rigid offset per pose.
    """
    import numpy as np
    key = car['id'][3:].removesuffix('_b')
    model = car['models'][0]
    pos = instances.path(model['positionDefinitionsResource'])
    table = json.loads(read(pos))
    props = json.loads(read(instances.path(model['modelPropertiesResource'])))
    obj = instances.path(model['modelResource'])
    source = read(obj)
    header, raw = source.split(b'\nv ', 1)
    vertices, tail = raw.split(b'\nvt ', 1)
    lines = vertices.split(b'\nv ')
    def offsets(points):
        x, y, z = points.T
        r = np.abs(z)
        sign = np.sign(z)
        if key in ('hxd3', 'hxd3c'):
            mask = (np.abs(x) <= 1.251) & (y >= .358) & (y <= 1.111) & (r > 1.575) & (r < 2.991)
            return np.where(mask, -.48*sign*(r-1.575), 0)
        if key == 'cr200j_power':
            # The pair under the nose formerly started at 5.85 m, over
            # the leading wheel at 5.95 m. Shift them beyond the tread.
            case = (np.abs(x) <= 1.19) & (y > .35) & (y < .975) & (r < 2.59)
            tank = ((np.abs(x) > .603) & (np.abs(x) < 1.032) & (y >= .529) & (y <= .958)
                    & (r > 5.84) & (r < 7.79))
            return np.where(case, -.13*z, np.where(tank, np.where(z > 0, .94, -.39), 0))
        start, end, scale = {'hxd3d': (2.60, 3.47, .71),
                             'hxd2': (2.564, 3.112, .72),
                             'ss4g': (1.07, 2.143, .72)}[key]
        mask = ((np.abs(x) <= 1.25) & (y > .50) & (y <= 1.101) &
                (r >= start-.001) & (r < end+.001))
        return np.where(mask, (scale-1)*sign*(r-start), 0)
    points = np.fromstring(vertices.replace(b'\nv ', b' '), sep=' ').reshape(-1, 3)
    shift = offsets(points)
    for i in np.flatnonzero(shift):
        moved = points[i, 2]+shift[i]
        lines[i] = lines[i].rsplit(b' ', 1)[0] + b' ' + f'{moved:.7f}'.encode()
    groups = {g: a[:, :3].astype('f8') for g, a in instances.parse(source)}
    parts = {name: row for row in props['parts'] for name in row['names']}
    changes = {}
    for group, (base, poses) in instances.mounts(props, table):
        if base != 'body':
            continue
        row = parts[group]
        placement, = row['positionDefinitions']
        updates = []
        p = groups[group]
        delta = offsets(p)
        for s, xyz in poses:
            # All vertices must agree on one offset, otherwise this would
            # distort an unrelated component covered by the same template.
            dz = offsets(p*[s, 1, s]+xyz)-s*delta
            if np.ptp(dz) > .000002:
                raise ValueError(('Non-rigid relocation', key, group, s, xyz))
            updates.append(round(float(np.mean(dz)), 6))
        if changes.setdefault(placement, updates) != updates:
            raise ValueError(('Conflicting relocation', key, placement))
    for row in table['positionDefinitions']:
        if row['name'] not in changes:
            continue
        poses = row.get('positions', []) + row.get('positionsFlipped', [])
        k = -1 if parts['body']['positionDefinitions'] == ['back'] else 1
        for pose, dz in zip(poses, changes[row['name']], strict=True):
            if dz:
                pose['z'] = round(pose.get('z', 0)-16*k*dz, 7)
    write(pos, instances.as_bytes(table))
    write(obj, header+b'\nv '+b'\nv '.join(lines)+b'\nvt '+tail)


def apply(vehicles, read, write):
    """Patch the in-memory MTR4 index before it is converted for MTR3/NTE."""
    pages, trucks, definitions = {}, {}, set()
    with TemporaryDirectory(prefix='mtr-locomotive-') as root:
        for car in vehicles:
            if not car['id'].startswith('cn_'):
                continue
            key = car['id'][3:].removesuffix('_b')
            if key not in SPECS:
                continue
            spec = SPECS[key]
            diameter, pitch, disc, support, wheelbase = spec
            if wheelbase:
                pivot = (wheelbase-sum(pitch))/2000
                car['bogie1Position'], car['bogie2Position'] = -pivot, pivot
            if key in ('hxd3', 'hxd3c', 'hxd3d', 'hxd2', 'ss4g', 'cr200j_power'):
                shrink_reservoir(car, read, write)
            texture = car['models'][0]['textureResource']
            if texture not in pages:
                pages[texture] = Page(read(instances.path(texture)))
            truck_key = texture, diameter, pitch, disc, support
            if truck_key not in trucks:
                stem = f'bogie_precision_{key}'
                truck, layouts = bogie(pages[texture], spec)
                model = Path(root)/(stem+'.obj')
                surface.write(truck, model)
                old = read(instances.path(car['bogie1Models'][0]['modelResource']))
                signature = old.split(b'# MTR China Trains', 1)[0]
                if len(signature) > 400 or b'powered by xingzihai' not in signature:
                    raise ValueError('Missing source signature')
                raw = model.read_bytes().replace(b'\nv ', b'\nmtllib coats.mtl\nv ', 1)
                write('assets/mtr/cnrail/'+stem+'.obj', signature+raw)
                trucks[truck_key] = 'mtr:cnrail/'+stem, layouts
            ref, layouts = trucks[truck_key]
            for idx in (1, 2):
                # Store a single mesh per class. The rear truck gets the
                # reverse transform for every native placement, not just body.
                rear = idx == 2
                prop = ref + ('_rear' if rear else '')
                if prop not in definitions:
                    body = dict(names=['body'], positionDefinitions=['back' if rear else 'main'],
                                renderStage='EXTERIOR')
                    props = instances.as_bytes(dict(parts=[body], modelYOffset=0))
                    table = instances.as_bytes(dict(positionDefinitions=[
                        dict(name='main', positions=[{}]), dict(name='back', positionsFlipped=[{}])]))
                    props, table = instances.encode_layouts(table, props, layouts)
                    write(instances.path(prop+'.json'), props)
                    write(instances.path(prop+'_positions.json'), table)
                    definitions.add(prop)
                car[f'bogie{idx}Models'] = [dict(
                    modelResource=ref+'.obj', textureResource=texture,
                    modelPropertiesResource=prop+'.json',
                    positionDefinitionsResource=prop+'_positions.json', flipTextureV=True)]
