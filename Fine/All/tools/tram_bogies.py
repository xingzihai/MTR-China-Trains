"""Rebuild low-floor running gear in the finished fleet, before the NTE export.

Rails, couplings, doorways and passenger floors remain in MTR coordinates.
Each logical vehicle retains two *distinct* tracking points. A point where
there is no truck carries an underfloor bearer and a cable/brake junction.
In particular the two suspended sections of a five-module tram have no wheels.

Evidence and limits
-------------------
* https://www.crrcgc.cc/zj/28_1560/28_4298/28_4605/index.html
  Guangzhou Haizhu, one truck per module. The 8.60 / 9.18 / 8.60 m centres
  come from doi:10.16037/j.1007-869x.2020.03.033 (table 1).
* https://www.crrcgc.cc/pz/2014-10/10/article_4D7F9B8136564A7FB516BAE17229FFDA.html
  Suzhou 1, three trucks, through axles. See also the general five-module
  architecture in doi:10.13890/j.issn.1000-128x.2021.04.003.
* https://www.china-emu.cn/Trains/UrbanRails/Model/M-353-T.html
  Same URL pattern with 365, 354 and 355. Suzhou and Nanjing: 11.230 m
  between trucks and 1.850 m between axles. CNDDB / THP1 / Shenzhen:
  176, 175, 807 (1.800 m). See also 460, 257, 686, 107, 162.
* https://www.trainnets.com/archives/22982
  SF30 longitudinal drive, magnetic track brake and 600 mm wheel. A common
  in-service wheel diameter is used to clear the MTR passenger floor.
* https://strassenbahn-online.de/Betriebshof/LF100/CITADIS_x02_Technische_Daten/index.html
  Citadis 302 platform, 1.600 m example. Local batch dimensions may vary.
* https://www.china-emu.cn/Trains/UrbanRails/Model/M-165-T.html
  Also 187 and 660. The two intermediate Jacobs trucks are modelled once,
  on the centre module. They are not simulated physical joints.
* https://www.bea-tt.developpement-durable.gouv.fr/IMG/pdf/Rapport_BEATT_2011-001.pdf
  Translohr end and articulation axles, adapted here to the STE3 layout.
  Tyres sit on the MTR running rails and the central guide is cosmetic.

Unpublished dimensions are platform approximations. Repeated identical
centre modules share a neutral equipment layout. The two outer axles on
long single-unit cars remain at the stock MTR truck centres. No shared
source mesh, atlas, or vehicle ID is overwritten.
"""
# SPDX-License-Identifier: AGPL-3.0-only

from dataclasses import dataclass
from io import BytesIO
import json
from math import cos, pi, sin
from pathlib import Path

from PIL import Image

if __name__ == '__main__':
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from detail.geometry import Mesh
from detail.parts import bend, turned


RAIL = .26428
BLACK, RUBBER, CAST, PLATE = '242a30', '1c2025', '323943', '4c5963'
BRIGHT, EDGE, HUB, GOLD = '8f9899', 'a6b0b1', '6e7980', 'd2ac61'


@dataclass(frozen=True)
class Truck:
    name: str
    base: float       # metres between wheel centres on one truck
    radius: float
    axle: bool = False


COMBINO = Truck('storage', 1.8, .300)
FLEXX = Truck('through', 1.85, .300, True)
CITADIS = Truck('citadis', 1.6, .290)
LOW = Truck('low', 1.8, .290)
COUPLED = Truck('coupled', 1.8, .290, True)
PARTIAL = Truck('partial', 1.7, .302, True)
JACOBS = Truck('jacobs', 1.8, .300)
GUIDED = Truck('guided', 0., .305)
RIGID = Truck('rigid', 1.8, .302, True)

FOUR = {'gzh', 'gzhp', 'szlh', 'ws', 'whc', 'ha', 'hs'}
FIVE = dict.fromkeys(('szu1', 'szu2', 'njhx', 'njql'), FLEXX)
FIVE.update(dict.fromkeys(('sjt', 'cdt'), CITADIS))
FIVE.update(dict.fromkeys(('bjx', 'bjy', 'khlrt', 'dhlrt', 'ts'), LOW))
FIVE.update(dict.fromkeys(('sytr', 'wht', 'jx'), COUPLED))
THREE = {'dl202', 'sy'}
SHARED = {'nh', 'gm', 'qd', 'teda'}
TWIN = {'cc54', 'lr1', 'lr5', 'lj'}
FLEET = FOUR | FIVE.keys() | THREE | SHARED | TWIN


class Palette:
    """Sample the original swatch strip, preserving each car's atlas binding."""
    profile = {}
    stock = True

    def __init__(self, raw):
        self.swatches = {}
        with Image.open(BytesIO(raw)) as im:
            w, h = im.size
            strip = im.crop((0, 0, w - 1824, 192)).convert('RGBA')
            for y in range(8, strip.height, 16):
                for x in range(8, strip.width, 16):
                    a = strip.getpixel((x, y))
                    if a[3] == 255:
                        self.swatches.setdefault(a[:3], (x / w, 1 - y / h))
        self.chosen = {}

    def sample(self, colour):
        if colour not in self.chosen:
            rgb = bytes.fromhex(colour)
            key = min(self.swatches, key=lambda k: sum((a-b)**2 for a,b in zip(k, rgb)))
            self.chosen[colour] = self.swatches[key]
        return self.chosen[colour]


def _fasteners(m, side, x, y, z, rad, n=6):
    for i in range(n):
        a = (2*i+1)*pi/n
        m.disc((side*x, y+rad*sin(a), z+rad*cos(a)), (side,0,0), .012,
               GOLD if i == 0 else EDGE, n=6)


def _wheel(m, s, z, truck, driven):
    r = truck.radius
    y = RAIL + r
    # Preserve the 1.435-m gauge shoulder and the rail-top tangent. The
    # inside flange, resilient ring, dished web and hub have separate profiles.
    turned(m, (.684*s,y,z), (s,0,0), [
        (0,r-.023,CAST), (.006,r+.017,HUB), (.014,r+.022,BRIGHT),
        (.025,r+.020,HUB), (.034,r,EDGE), (.122,r,BRIGHT),
        (.131,r-.008,EDGE), (.131,r-.049,PLATE), (.125,r-.055,RUBBER),
        (.125,r-.074,BLACK), (.132,r-.079,HUB), (.132,r-.090,PLATE),
        (.116,r-.106,CAST), (.116,.127,CAST), (.141,.106,HUB)
    ], 'body', 40)
    _fasteners(m, s, .805, y, z, .155, 8)
    m.rod((s*.821,y,z),(s*1.087,y,z),.081,PLATE)
    if truck is JACOBS and driven:
        # The SFY family uses wheel-end drives rather than an outboard
        # longitudinal motor between the two axles.
        turned(m, (.859*s,y,z), (s,0,0),
               [(0,.157,CAST),(.018,.184,PLATE),(.23,.184,CAST),
                (.25,.158,HUB),(.263,.097,PLATE)], 'body', 24)
        _fasteners(m, s, 1.11, y, z, .119, 8)
    else:
        m.box(s*.892,y-.114,z-.146,s*1.108,y+.136,z+.146,PLATE)
        m.rod((s*1.107,y,z),(s*1.141,y,z),.109,HUB,n=16)
        m.disc((s*1.142,y,z),(s,0,0),.088,CAST)
        m.disc((s*1.143,y,z),(s,0,0),.041,BRIGHT)
        _fasteners(m, s, 1.144, y, z, .071)
    e = 1 if z > 0 else -1
    # Axlebox speed pickup and flexible cable to the frame.
    bend(m, [(s*1.113,y,z),(s*1.163,y,z),(s*1.171,y+.042,z-.021*e),
             (s*1.161,.724,z-.122*e),(s*1.092,.757,z-.181*e)], .011, BLACK, 'body', 6)


def _steel(m, truck, mode):
    d = truck.base/2
    y = RAIL + truck.radius
    driven = mode == 'motor'
    for z in (-d, d):
        if truck.axle:
            m.rod((-.731,y,z),(.731,y,z),.068,CAST,n=16)
        for s in (-1,1):
            if not truck.axle:
                m.rod((s*.471,y,z),(s*.718,y,z),.079,CAST)
                m.box(s*.435,.478,z-.131,s*.579,.695,z+.131,PLATE)
            if truck.axle or not driven:
                m.rod((s*.513,y,z),(s*.564,y,z),.173,BRIGHT,n=16)
                m.rod((s*.512,y,z),(s*.565,y,z),.098,CAST,n=16)
                m.box(s*.476,y+.078,z-.049,s*.598,y+.183,z+.059,PLATE)
            _wheel(m,s,z,truck,driven)
    m.box(-.649,.434,-.101,.649,.561,.101,CAST)
    for s in (-1,1):
        m.box(.417*s,.606,-d-.148,.608*s,.789,d+.148,CAST)
        m.box(.909*s,.673,-d-.16,1.096*s,.814,d+.16,CAST)
        m.box(1.095*s,.779,-d-.146,1.111*s,.807,d+.146,PLATE)
        # Magnetic rail brake hangs clear of the running surface.
        q = d - .347
        m.box(.695*s,.295,-q,.812*s,.331,q,HUB)
        m.box(.688*s,.331,-q+.019,.821*s,.421,q-.019,BLACK)
        for e in (-1,1):
            a = e*(q-.063)
            m.box(s*.719,.412,a-.027,s*.78,.668,a+.027,PLATE)
            m.box(s*.421,.627,a-.089,s*1.008,.72,a+.089,HUB)
            m.box(s*.466,.446,a-.077,s*.559,.672,a+.077,PLATE)
            m.rod((s*.47,.458,.045*e),(s*.523,.612,a),.029,HUB)
            m.box(s*.907,.811,a-.106,s*1.092,.872,a+.106,PLATE)
            for j in range(3):
                h = .566+.032*j
                m.box(s*.946,h,a-.072,s*1.089,h+.022,a+.072,BLACK)
            m.rod((s*1.124,.497,a+.105*e),(s*1.124,.791,a-.064*e),.019,BRIGHT)
            m.rod((s*1.124,.497,a+.105*e),(s*1.124,.69,a-.006*e),.036,PLATE)
            m.disc((1.117*s,.735,a),(s,0,0),.023,EDGE,n=6)
        if driven and truck is not JACOBS:
            if truck.axle:
                m.rod((s*.086,.604,0),(s*.451,.604,0),.169,PLATE,n=16)
                m.box(s*.201,.517,0,s*.343,.696,s*d,CAST)
            else:
                m.rod((s*.978,.515,-q),(s*.978,.515,q),.137,PLATE,n=16)
                for t in (-q+.062, q-.062):
                    m.rod((s*.978,.515,t-.014),(s*.978,.515,t+.014),.145,HUB,n=16)
                for t in (-1,1):
                    m.box(.914*s,.463,q*t,1.041*s,.618,d*t,CAST)


def _rubber(m, mode):
    # Two steering V-guide sets per axle. Keep lateral tyre centrelines on
    # Minecraft's two running rails, without requiring an extra track type.
    y = RAIL + GUIDED.radius
    m.box(-.58,.496,-.126,.58,.641,.126,CAST)
    for s in (-1,1):
        turned(m, (.607*s,y,0),(s,0,0),
               [(0,.226,CAST),(.016,.272,BLACK),(.057,.305,RUBBER),
                (.116,.305,RUBBER),(.123,.292,BLACK),(.131,.305,BLACK),
                (.177,.305,RUBBER),(.213,.271,BLACK),(.231,.163,RUBBER),
                (.234,.141,EDGE),(.207,.102,HUB),(.246,.068,PLATE)], 'body',40)
        _fasteners(m, s, .843, y, 0, .118, 8)
        m.rod((s*.471,y,0),(s*.615,y,0),.092,HUB)
        m.box(s*.422,.484,-.278,s*.559,.864,.278,PLATE)
        if mode == 'motor':
            m.rod((s*.105,y,0),(s*.464,y,0),.192,PLATE)
        for e in (-1,1):
            z = .445*e
            m.rod((s*.304,.603,0),(s*.157,.431,z),.039,CAST)
            m.rod((s*.059,.319,z),(s*.136,.405,z),.09,HUB,n=14)
            m.rod((s*.056,.315,z),(s*.074,.336,z),.095,BLACK,n=14)


def _bearer(m):
    # Shallow cross-bearer, conduit pair and brackets, well above the rail.
    m.box(-1.041,.79,-.093,1.041,.88,.093,CAST)
    m.box(-.464,.686,-.134,.464,.794,.134,PLATE)
    m.box(-.422,.679,-.107,.422,.687,.107,CAST)
    for s in (-1,1):
        m.box(.807*s,.759,-.146,.953*s,.918,.146,PLATE)
        for e in (-1,1):
            z = .054*e
            m.rod((s*.446,.722,z),(s*.913,.752,z),.018,BLACK,n=6)
            m.disc((.375*s,.677,z),(0,-1,0),.016,HUB,n=6)


def _layout(key, role, length):
    """Yield (MTR position, visible truck or None, equipment type) twice."""
    end = {'head':1, 'tail':-1}.get(role, 0)
    pad = round(length/2-.485, 4)
    if key in TWIN:
        return [(-round(length*.26,4), RIGID, 'motor'),
                (round(length*.26,4), RIGID, 'motor')]
    mode = 'motor' if end else 'trailer'
    z = 0.
    if key in FIVE:
        if role == 'mid':
            return [(-pad,None,'support'),(pad,None,'support')]
        if end:
            # Clear the tapered lower nose and coupler housing.
            pad = round(length/2-1.7,4)
        truck = FIVE[key]
        # Measured MTR module centres differ from the true pivot positions.
        if truck is FLEXX:
            mid, centre = {'szu1':(5.70,5.25),'szu2':(5.66,5.20)}.get(key,(6.46,4.53))
            z = end*(11.230 - length/2 - mid - centre/2)
        else:
            z = -.94*end
    elif key in FOUR:
        truck = COMBINO
        if key in ('gzh','gzhp','szlh'):
            z = end*(13.19-8-length/2) if end else (.59 if role=='mid' else -.59)
            if not end and (role=='mid') == (key=='gzh'):
                mode = 'motor'
        elif not end:
            mode = 'common'
    elif key in THREE:
        truck = PARTIAL
        z = end*(length/2-2.85)
    elif key in SHARED:
        truck = GUIDED if key=='teda' else JACOBS
        if not end:
            # One shared axle/truck just inside each articulation.
            offset = round(length/2-.035,4)
            return [(-offset,truck,'trailer' if key=='teda' else 'motor'),
                    (offset,truck,'trailer')]
        z = end*(length/2-(1.78 if key=='teda' else 3.23))
    else:
        raise ValueError(key)
    a = (-round(z,4) or 0.,truck,mode)
    support = (pad if z>0 or (z==0 and role!='tail') else -pad,None,'support')
    return sorted((a,support))


def _serialize(m, header):
    buf = [header.decode('ascii')]
    for key, table in (('v',m.v),('vt',m.vt),('vn',m.vn)):
        for values in table:
            buf.append(key+' '+' '.join(str(x) for x in values))
    buf += ['g body','usemtl default.png']
    for face in m.groups['body']:
        buf.append('f '+' '.join('%d/%d/%d'%point for point in face))
    return ('\n'.join(buf)+'\n').encode('ascii')


def apply(vehicles, read, write):
    """Modify existing MTR4 vehicle records, with independent mesh resources."""
    palettes, built = {}, {}

    def path(resource):
        return 'assets/'+resource.replace(':','/',1)

    def resource(source, truck, mode):
        tex = source['textureResource']
        kind = truck.name+'_'+mode if truck else 'bearer'
        uri = 'mtr:cnurban/bogie_lf_'+kind+'_'+tex.rsplit('/',1)[1][:-4]
        if uri not in built:
            if tex not in palettes:
                palettes[tex] = Palette(read(path(tex)))
            mesh = Mesh(palettes[tex])
            if truck is None:
                _bearer(mesh)
            elif truck is GUIDED:
                _rubber(mesh, mode)
            else:
                _steel(mesh, truck, mode)
            header = read(path(source['modelResource'])).split(b'\nv ',1)[0]
            assert b'powered by xingzihai' in header and b'mtllib' in header
            write(path(uri+'.obj'), _serialize(mesh,header))
            write(path(uri+'.json'), b'{"parts":[{"names":["body"],"positionDefinitions":["main"],"renderStage":"EXTERIOR"}],"modelYOffset":0}\n')
            write(path(uri+'_positions.json'), b'{"positionDefinitions":[{"name":"main","positions":[{}]}]}\n')
            built[uri] = dict(source,modelResource=uri+'.obj',
                              modelPropertiesResource=uri+'.json',
                              positionDefinitionsResource=uri+'_positions.json')
        return built[uri].copy()

    for car in vehicles:
        if not car['id'].startswith('curban_'):
            continue
        _, key, role = car['id'].split('_',2)
        if key not in FLEET:
            continue
        layout = _layout(key,role,car['length'])
        assert -car['length']/2 < layout[0][0] <= 0 <= layout[1][0] < car['length']/2
        assert layout[0][0] < layout[1][0]
        for number,(pos,truck,mode) in enumerate(layout,1):
            tag = 'bogie'+str(number)
            item, = car[tag+'Models']
            assert item['textureResource']==car['models'][0]['textureResource']
            car[tag+'Models'] = [resource(item,truck,mode)]
            car[tag+'Position'] = pos


def verify_zip(z):
    """Measure wheel contact rows in a compiled MTR4 or NTE ZIP, in car space."""
    from functools import lru_cache
    from statistics import mean

    @lru_cache(None)
    def rows(path):
        raw = z.read(path)
        # The tapered railside flange goes below the rail. Sample the running
        # band itself, on both sides, at the rail height.
        edges = {-1:set(), 1:set()}
        for line in raw.split(b'\nvt ',1)[0].splitlines():
            if line.startswith(b'v '):
                x,y,offset = map(float,line.split()[1:])
                if .712 < abs(x) < .82 and abs(y-RAIL) < .00001:
                    edges[1 if x>0 else -1].add(offset)
        assert edges[1] == edges[-1], path
        return sorted(edges[1])

    index = json.loads(z.read('assets/mtr/mtr_custom_resources.json'))
    cars = {c['id']:c for c in index.get('vehicles',[])}
    catalog = Path(__file__).resolve().parents[2]/'Urban/gallery/catalog.js'
    entries = json.loads(catalog.read_text(encoding='utf-8').split('=',1)[1].strip().rstrip(';'))
    report = {}
    for c in entries:
        key = c['key']
        if key not in FLEET:
            continue
        ids = [v['id'] for v in c['formation']]
        lengths = [v['length'] for v in c['formation']]
        if not cars:
            plan = json.loads(z.read('assets/mtr/ct3/trains/'+key+'.json'))
            assert plan['cars'] == ids and plan['lengths'] == lengths
        centres, stations = [], []
        offset = sum(lengths)/2
        for ix,(cid,length) in enumerate(zip(ids,lengths)):
            if cars:
                vehicle = cars[cid]
                mounts = []
                for tag in ('bogie1','bogie2'):
                    part, = vehicle[tag+'Models']
                    name = 'assets/'+part['modelResource'].replace(':','/')
                    mounts.append((name,-vehicle[tag+'Position']))
            else:
                car = json.loads(z.read('assets/mtr/ct3/cars/'+cid+'.json'))
                mounts = [('assets/mtr/ct3/'+name,parts[0][5][0][3])
                          for name,_,parts in car['shapes'][1:]]
            assert len(mounts) == 2, cid
            trucks = 0
            for name, origin in mounts:
                axles = rows(name)
                if not axles:
                    continue
                assert len(axles) == (1 if key=='teda' else 2), (name,axles)
                if key in FOUR or FIVE.get(key) is FLEXX:
                    assert abs(axles[1]-axles[0]-(1.8 if key in FOUR else 1.85)) < .00001
                trucks += 1
                centre = offset-length/2+origin
                centres.append(round(centre+mean(axles),5))
                stations.extend(round(centre+x,5) for x in axles)
            if key in FIVE:
                assert trucks == (1 if ix%2==0 else 0), cid
            elif key in SHARED:
                assert trucks == (2 if ix==1 else 1), cid
            else:
                assert trucks == (2 if key in TWIN else 1), cid
            offset -= length
        if key == 'gzh':
            assert centres == [13.19,4.59,-4.59,-13.19]
        if FIVE.get(key) is FLEXX:
            assert centres == [11.23,0.,-11.23]
        assert len(stations)==len(set(stations)), key
        report[key] = (centres,stations)
    assert set(report)==FLEET
    return report


if __name__ == '__main__':
    from zipfile import ZipFile
    if len(sys.argv) < 2:
        raise SystemExit('usage: tram_bogies.py /path/to/MTR4.zip [/path/to/MTR3.zip]')
    first = None
    for source in sys.argv[1:]:
        with ZipFile(source) as archive:
            checked = verify_zip(archive)
        print(source,len(checked),'trams,',sum(len(c) for c,_ in checked.values()),
              'running assemblies,',sum(len(s) for _,s in checked.values()),'axle rows')
        if first is None:
            first = checked
        assert first == checked, 'Cross-version tram mismatch'
