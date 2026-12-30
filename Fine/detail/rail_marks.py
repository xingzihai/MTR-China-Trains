"""Railway emblems in a monochrome print colour. See docs/rail-marks.md."""
# SPDX-License-Identifier: AGPL-3.0-only
from math import cos, sin, radians
from PIL import Image, ImageDraw

# These refer to the exact sets in Rail/tools/emu.py, not an entire family.
_SF = '中车青岛四方机车车辆股份有限公司'
_CC = '中车长春轨道客车股份有限公司'
MAKERS = {
    'cr400af': _SF, 'cr400afa': _SF, 'cr400afb': _SF, 'cr400afz': _SF,
    'cr400bf': _CC, 'cr400bfa': _CC, 'cr400bfb': _CC, 'cr400bfc': _CC,
    'cr300af': _SF, 'cr300bf': '中车唐山机车车辆有限公司',
    'crh2g': _SF, 'crh2eng': _SF, 'crh380a': _SF, 'crh6a': '中车南京浦镇车辆有限公司',
    'crh1a': '青岛四方庞巴迪铁路运输设备有限公司',
    'crh2a': '南车青岛四方机车车辆股份有限公司',
    'crh2e': '南车青岛四方机车车辆股份有限公司',
    'crh3c': '唐山轨道客车有限责任公司',
    'crh5a': '长春轨道客车股份有限公司',
    'crh380b': '长春轨道客车股份有限公司',
    'crh380cl': '长春轨道客车股份有限公司',
    'crh380d': '青岛四方庞巴迪铁路运输设备有限公司',
    # These locomotive names never apply to the coaches coupled behind them.
    'hxd1': '株洲电力机车有限公司', 'hxd2': '大同电力机车有限责任公司',
    'hxd1d': '南车株洲电力机车有限公司', 'hxd1c': '南车资阳机车有限公司',
    'hxd3d': '大连机车车辆有限公司', 'hxd3c': '大连机车车辆有限公司',
    'ss4g': '株洲电力机车厂', 'ss8': '株洲电力机车厂', 'ss9g': '株洲电力机车厂',
    'df4b': '大连机车车辆厂', 'df4d': '大连机车车辆厂', 'df8b': '戚墅堰机车车辆厂',
    'df11': '戚墅堰机车车辆厂', 'df11g': '戚墅堰机车车辆厂',
    # Series credit, not a claim of identical builders on the twelve cars.
    'tw700t': '川崎重工／日本車輌／日立',
    'temu1000': '日立製作所', 'temu2000': '日本車輌製造',
    'emu3000': '日立製作所', 'emu800': '日本車輌製造',
    'emu900': 'Hyundai Rotem',
}
_CR = frozenset('cr400af cr400afa cr400afb cr400afz cr400bf cr400bfa cr400bfb cr400bfc cr300af cr300bf cr200j cr'.split())
_CRH = frozenset('crh1a crh2a crh2g crh2e crh2eng crh3c crh5a crh6a crh380a crh380b crh380cl crh380d crh'.split())
_RAIL = frozenset('rail hxd3d hxd1d hxd3c hxd1 hxd2 hxd1c hxd3 ss4g ss8 ss9g df4b df4d df8b df11 df11g 25g 25k 25t 25b qz25t c70 p70 nx70 x70 gq70'.split())
_TRA = frozenset('temu1000 temu2000 emu3000 emu800 emu900 tra'.split())


def mark(key, color, size):
    """Return a transparent RGBA tile. Retain aspect ratio when cropping the ink."""
    if key not in _CR | _CRH | _RAIL | _TRA | {'tw700t', 'crrc'}:
        return None
    side = max(320, 3 * size)
    mask = Image.new('L', (side, side))
    pen = ImageDraw.Draw(mask)

    def shape(*pieces, ink=255):
        # Local coordinates on a 100-unit square. A six-tuple extends the
        # current boundary with a cubic Bezier; a pair adds a straight edge.
        loop = []
        for p in pieces:
            if len(p) == 2:
                loop.append(p)
                continue
            a, b = loop[-1]
            for j in range(1, 33):
                t = j / 32
                u = 1 - t
                loop.append(tuple(u**3 * v + 3*u*u*t*p[k] + 3*u*t*t*p[k+2] + t**3*p[k+4]
                                  for k, v in enumerate((a, b))))
        pen.polygon([(round(x * side / 100), round(y * side / 100)) for x, y in loop], fill=ink)

    def rect(a, b, c, d, ink=255):
        shape((a,b), (c,b), (c,d), (a,d), ink=ink)

    def arc(cx, cy, radius, start, end):
        for k in range(151):
            angle = radians(start + (end-start)*k/150)
            yield (cx + radius*cos(angle), cy + radius*sin(angle))

    if key in _RAIL:
        # The rail head and the horseshoe are separate raised pieces.
        shape(*arc(50,48,41,120,420), *arc(50,48,31.75,420,120))
        shape((42,11), (42,5,44,3,47,3), (53,3), (56,3,58,5,58,11))
        # Curve the rail web into the base without a step. The foot reaches
        # well outside the ring's two ends and has a small radiused corner.
        shape((35.5,53.5), (35.5,46), (35.5,42,39,40,43,40), (57,40),
              (61,40,64.5,42,64.5,46), (64.5,53.5), (58,55,53.3,57,53.3,62),
              (53.3,82), (53.3,86,54.5,88,59,89), (75,92.4),
              (76.5,92.7,77,93.1,77,94.6), (77,98), (23,98), (23,94.6),
              (23,93.1,23.5,92.7,25,92.4), (41,89), (45.5,88,46.7,86,46.7,82),
              (46.7,62), (46.7,57,42,55,35.5,53.5))
    elif key in _TRA:
        # Open crown, twin horizontal rails and a continuous central web.
        shape(*arc(50,50,48,8,352), *arc(50,50,39,352,8))
        shape(*arc(50,50,48,188,352), *arc(50,50,39,352,188))
        rect(45.6,0,54.4,12,0)
        rect(1,44,45.5,50,0)
        rect(54.5,44,99,50,0)
        rect(4,35,96,44)
        rect(2,50,98,59)
        shape((36,26), (36,16), (42,12,58,12,64,16), (64,26), (56,29),
              (54,30), (54,63), (54,66,55,67,57,67.5), (77,72), (77,78),
              (23,78), (23,72), (43,67.5), (45,67,46,66,46,63), (46,30))
    elif key == 'tw700t':
        # Waving T. The two sets of vanes stay separate in monochrome.
        shape((23,37), (37,24,60,21,79,33), (60,28,40,28,23,37))
        shape((10,49), (15,42,23,37,21,41), (20,43,14,46,10,49))
        for i in range(3):
            y = 56 + i*7
            x = 7 - i*1.5
            shape((x,y), (x+5,y-7,x+18,y-14,x+23,y-12),
                  (x+22,y-6,x+13,y-12,x,y))
        for i in range(4):
            y = 41 + i*7
            x = 61 - i*6.6
            shape((x,y), (x+11,y-1,x+24+i*3,y+3+i*3,x+35+i*4,y+5+i*2.2),
                  (x+27+i*4,y+10+i*2.3,x+17,y+2+i*2,x,y))
    elif key == 'crrc':
        # Two flanges with external stubs. The centre is unprinted metal,
        # separating the double C and short inset strokes all the way through.
        rect(43.5,3,56.5,14)
        rect(43.5,86,56.5,97)
        rect(3,9.5,97,19.5)
        rect(3,80.5,97,90.5)
        q = side / 100
        def rounded(a,b,c,d,r,ink=255):
            pen.rounded_rectangle(tuple(round(i*q) for i in (a,b,c,d)),
                                  radius=round(r*q), fill=ink)
        rounded(4,25.5,96,74.5,13)
        rounded(16,35.5,84,64.5,4,0)
        rounded(27,44.5,73,55.5,2)
        rect(43.5,24,56.5,76,0)
    elif key in _CR:
        # CR connected ribbon, long horizontal badge on a dark window strip.
        shape((50,36), (48,38.5), (35,38.5), (30,38.5,29,39,26,43),
              (17,56), (14,60,16,61.5,19,61.5), (31,61.5),
              (35,61.5,37,60,40,56), (50,41.5), (53,37,55,36,60,36),
              (96,36), (99,36,99,38,97,41), (90,50.5),
              (89,52,87,52,85,52), (76,52), (82,58,87,61,95,62), (96,64),
              (82,64), (72,64,69,54,57,52), (59,50), (73,50),
              (77,50,80,46,83,41.5), (85,39,84,38.5,81,38.5), (69,38.5),
              (65,38.5,63,40,61,43), (50,59), (48,62,46,64,41,64), (5,64),
              (1,64,1,62,3,59), (15,42), (18,38,20,36,25,36))
    elif key in _CRH:
        # Converging streaks of the high-speed rail emblem.
        # Five independent strokes. Offset the tips so the negative
        # channels remain open at the small size of the body label.
        shape((98,36),(83,36),(70,36,64,32,64,27),(64,20,71,18,81,18),
              (93,18),(88,14),(80,13,61,12,55,22),(48,35,63,46,82,46),
              (95,46),(97,43,98,39,98,36))
        shape((74,10),(51,11,34,22,36,40),(37,54,49,66,67,75),
              (73,72,77,68,81,64),(60,56,47,43,47,31),(47,21,55,13,74,10))
        shape((57,11),(37,14,22,30,21,47),(20,64,27,78,34,87),
              (40,87,47,85,51,84),(38,71,30,57,30,42),(30,28,40,16,57,11))
        shape((40,16),(18,26,5,49,10,82),(14,85,18,86,22,87),
              (15,69,10,37,40,16))
        shape((20,30),(5,44,0,62,3,75),(4,59,7,44,20,30))
    out = Image.new('RGBA', (size, size), '#' + color.lstrip('#'))
    out.putalpha(mask.resize((size, size), Image.Resampling.LANCZOS))
    return out
