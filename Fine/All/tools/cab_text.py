"""Original local-language instruments and passenger labels on the Fidelity bake.

The labels live on the installed train, independent of the translated picker
and the map author's station data. Fixed instruments remain artwork. All active
lights, bus legends and train data use the original MTR parts and display types.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from pathlib import PurePosixPath
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from detail.parts import material
from detail.finishes import pad
from instances import as_bytes, path as asset

LOCAL = frozenset("""
    hkm hkq hkt hkt2 lr1 lr5 tp301 tp381 khred tyexp tyloc tcgreen
    khlrt dhlrt tpbr tpyel tw700t temu1000 temu2000 emu3000 emu800 emu900
""".split())
# Coordinates of whole printed tiles, including the one-pixel inset used by
# detail.geometry.Atlas.tile. An extra tuple marks artwork shared with stock
# using simplified characters. Allocate a second, guarded tile on a blank
# portion of that sheet; change only the appropriate vehicles' UV coordinates.
# A third value on a destination is the available height for the duplicate.
# fleet5's narrow emergency intercom is packed sideways at full resolution.
HEIGHTS = {'speed6': 2336, 'speed7': 1376, 'citymap11': 2528, 'fleet5': 2496, 'fleet6': 3104, 'citymap3': 2656, 'fleet8': 1952}
PANELS = {
    'speed6': (
        ('aux', 686, 1646, 184, 85),
        ('battery', 1274, 1646, 184, 85),
        ('brake', 882, 1646, 184, 85),
        ('check', 2346, 822, 296, 198),
        ('chill', 6, 1630, 184, 85),
        ('doors', 1992, 1130, 252, 174),
        ('emergency', 3233, 1852, 142, 34),
        ('filter', 1078, 1646, 184, 85),
        ('high', 2630, 469, 127, 73),
        ('net', 496, 1522, 178, 88),
        ('net', 496, 1622, 178, 88),
        ('notch', 2639, 1787, 426, 59),
        ('phone', 3861, 895, 132, 189),
        ('rack', 3710, 562, 31, 40),
        ('radio', 1640, 934, 144, 186),
        ('relay', 3861, 1096, 192, 184),
        ('speed', 2318, 1032, 288, 186),
        ('speed', 3296, 1101, 288, 186),
        ('switch', 3318, 1684, 364, 78),
        ('table', 3856, 1292, 200, 154),
        ('table1', 3596, 1297, 200, 154),
        ('tcms', 3538, 895, 311, 194),
        ('traction', 3990, 677, 72, 168),
        ('train', 2460, 1706, 476, 69),
    ),
    'speed7': (
        ('aux', 1010, 790, 184, 85),
        ('brake', 654, 796, 184, 85),
        ('check', 3410, 198, 296, 198),
        ('chill', 2460, 784, 184, 85),
        ('doors', 1000, 458, 252, 174),
        ('emergency', 3911, 947, 142, 34),
        ('filter', 1206, 798, 184, 85),
        ('high', 1420, 796, 127, 73),
        ('notch', 830, 975, 426, 59),
        ('phone', 3868, 198, 132, 189),
        ('radio', 3542, 408, 144, 186),
        ('relay', 1808, 441, 192, 184),
        ('speed', 2544, 430, 288, 186),
        ('switch', 2180, 881, 364, 78),
        ('tcms', 3718, 405, 311, 194),
        ('traction', 4012, 198, 72, 168),
        ('train', 654, 893, 476, 69),
    ),
    'citymap11': (
        ('airport', 2847, 1854, 320, 60),
        ('airport', 3179, 1854, 320, 60),
        ('ato', 3167, 678, 311, 194),
        ('aux', 1674, 1461, 184, 85),
        ('cab', 3654, 1533, 383, 70),
        ('chill', 298, 1208, 184, 85),
        ('depot', 1122, 1566, 305, 69),
        ('dest', 3974, 1006, 116, 126),
        ('doors', 1926, 700, 252, 174),
        ('emergency', 6, 1179, 142, 34),
        ('escape', 1674, 1558, 326, 69),
        ('filter', 1870, 1461, 184, 85),
        ('green', 3511, 1854, 320, 60),
        ('keys', 3818, 1188, 242, 123),
        ('khred', 1312, 1799, 244, 66),
        ('manual', 2038, 1966, 204, 53),
        ('notch', 1082, 1877, 426, 59),
        ('radio', 2394, 682, 144, 186),
        ('red', 2515, 1854, 320, 60),
        ('relay', 2550, 682, 192, 184),
        ('songshan', 1824, 1824, 320, 60),
        ('speed', 3490, 678, 288, 186),
        ('switch', 2066, 1500, 364, 78),
        ('tamsui', 2014, 1590, 320, 60),
        ('tcgreen', 518, 1807, 244, 66),
        ('tcms', 2844, 678, 311, 194),
        ('tp301', 6, 1769, 244, 66),
        ('tp381', 3773, 1775, 244, 66),
        ('traction', 4014, 198, 72, 168),
        ('tyexp', 1568, 1799, 244, 66),
        ('tyloc', 262, 1807, 244, 66),
    ),
    'fleet5': (
        ('aux', 3262, 1260, 184, 85, (2640, 2400)),
        ('battery', 3458, 1260, 184, 85, (3040, 2400)),
        ('brake', 1251, 1267, 184, 85, (2440, 2400)),
        ('cab', 1747, 1357, 383, 70, (8, 1968)),
        ('chill', 3066, 1256, 184, 85, (2840, 2400)),
        ('doors', 779, 522, 252, 174, (2172, 2344, 144)),
        ('emergency', 1724, 1665, 142, 34, (3764, 2452)),
        ('high', 503, 1319, 127, 73, (3620, 2412)),
        ('intercom', 1444, 198, 114, 259, (1056, 2372)),
        ('lr1', 1112, 1525, 244, 66),
        ('notch', 3478, 1594, 426, 59, (408, 1980)),
        ('radio', 2073, 458, 144, 186, (3804, 2012)),
        ('relay', 1211, 496, 192, 184, (1964, 2344, 144)),
        ('speed', 1444, 469, 288, 186, (1660, 2344, 144)),
        ('switch', 1747, 1267, 364, 78, (3240, 2408)),
        ('tcms', 2987, 438, 311, 194, (1332, 2344, 144)),
        ('traction', 1760, 465, 72, 168, (3964, 2032)),
    ),
    'fleet6': (
        ('aux', 1275, 1698, 184, 85, (1536, 3008)),
        ('battery', 3354, 1700, 184, 85, (1936, 3008)),
        ('brake', 3550, 1700, 184, 85, (1336, 3008)),
        ('cab', 3106, 1797, 383, 70, (2516, 3024)),
        ('chill', 1079, 1698, 184, 85, (1736, 3008)),
        ('doors', 2957, 912, 252, 174, (216, 2504)),
        ('emergency', 828, 2180, 142, 34, (2916, 2984)),
        ('high', 1471, 1698, 127, 73),
        ('intercom', 1988, 198, 114, 259, (3480, 2836)),
        ('lr5', 2963, 1959, 244, 66),
        ('notch', 2123, 2038, 426, 59, (2916, 3036)),
        ('radio', 3084, 706, 144, 186, (3940, 2908)),
        ('relay', 6, 748, 192, 184, (8, 2496)),
        ('speed', 1576, 736, 288, 186, (3612, 2696)),
        ('switch', 6, 1182, 364, 78, (2136, 3016)),
        ('tcms', 2761, 706, 311, 194, (3612, 2900)),
        ('traction', 3278, 466, 72, 168, (3940, 2724)),
    ),
    'citymap3': (
        ('aux', 1984, 1675, 184, 85, (2452, 2560)),
        ('cab', 1002, 1738, 383, 70, (3196, 2576)),
        ('chill', 1185, 1323, 184, 85, (2852, 2560)),
        ('filter', 2180, 1675, 184, 85, (2652, 2560)),
        ('high', 717, 1247, 127, 73, (3052, 2572)),
        ('hkm', 3267, 1863, 244, 66),
        ('hkq', 967, 1900, 244, 66),
        ('kwun', 2455, 1941, 320, 60),
        ('radio', 2435, 704, 144, 186, (3776, 2460)),
        ('tsuen', 2123, 1941, 320, 60),
        ('warm', 3328, 684, 144, 186, (3936, 2460)),
    ),
    'fleet8': (
        ('aux', 3659, 1088, 184, 85),
        ('battery', 2899, 1093, 184, 85),
        ('brake', 3855, 1088, 184, 85),
        ('chill', 3463, 1073, 184, 85),
        ('dhlrt', 956, 1193, 244, 66),
        ('high', 396, 762, 127, 73),
        ('khlrt', 2975, 1190, 244, 66),
        ('loop', 2707, 1099, 149, 68),
        ('radio', 2104, 441, 144, 186),
        ('relay', 1884, 444, 192, 184),
        ('tpbr', 6, 1203, 244, 66),
        ('tpyel', 1941, 1263, 244, 66),
    ),
}

CAB = {
    'hkm': '香港 荃灣綫', 'hkq': '香港 觀塘綫',
    'lr1': '香港 輕鐵610綫', 'lr5': '香港 輕鐵751綫',
    'tp301': '臺北 淡水信義線', 'tp381': '臺北 松山新店線',
    'tyexp': '桃園 機場線直達車', 'tyloc': '桃園 機場線普通車',
    'tcgreen': '臺中 綠線', 'khred': '高雄 紅線',
    'dhlrt': '新北 淡海輕軌', 'khlrt': '高雄 環狀輕軌',
    'tpbr': '臺北 文湖線', 'tpyel': '新北 環狀線',
}
STRIPS = {
    'tsuen': ('荃灣', '香港'), 'kwun': ('觀塘', '香港'),
    'tamsui': ('淡水信義', '臺北'), 'songshan': ('松山新店', '臺北'),
    'airport': ('機場', '桃園'), 'green': ('綠', '臺中'), 'red': ('紅', '高雄')
}
BAYS = {'aux': '輔助電源', 'battery': '蓄電池', 'filter': '空氣過濾',
        'brake': '制動控制', 'chill': '冷卻單元'}
SIGNS = {'train': '駕駛室    ·    CAB', 'cab': '駕駛室    CAB',
         'escape': '緊急疏散門', 'loop': '順 行', 'depot': '車庫   DEP'}


@lru_cache(None)
def _font(index, bold, size):
    weight = 'Bold' if bold else 'Regular'
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-' +
                              weight + '.ttc', size, index=index)


def _label(im, sheet, name):
    """Replace just the legend area. Preserve physical sockets, glass and icons."""
    ink = '#d6f0ff'
    text_index = 4 if sheet in ('citymap3', 'fleet5', 'fleet6') else 3
    w, h = im.size

    def put(rect, s, n, bg, fg=ink, bold=True):
        x, y, u, v = rect
        if isinstance(bg, Image.Image):
            im.paste(bg.crop(rect), (x, y))
        elif bg is not None:
            im.paste(bg, rect)
        # Downsample full glyphs after fitting, to retain the contours of
        # dense characters in the smallest printed labels.
        f = _font(text_index, bold, 4*n)
        left, top, right, bottom = f.getbbox(s)
        mask = Image.new('L', (right-left, bottom-top))
        ImageDraw.Draw(mask).text((-left, -top), s, font=f, fill=255)
        m = min(.25, (u-x)/mask.width, (v-y)/mask.height)
        mask = mask.resize((round(mask.width*m), round(mask.height*m)), Image.Resampling.LANCZOS)
        im.paste(fg, ((x+u-mask.width)//2, (y+v-mask.height)//2,
                      (x+u-mask.width)//2+mask.width, (y+v-mask.height)//2+mask.height), mask)

    if name in SIGNS:
        bg = im.getpixel((0, 0))
        fg = max((p for _, p in im.getcolors(w*h) if p != bg),
                 key=lambda p: sum((a-b)**2 for a, b in zip(p, bg)))
        im.paste(bg, (0, 0, w, h))
        put((3, 3, w-3, h-3), SIGNS[name], 64, None, fg)
    elif name in CAB:
        put((27, 6, 226, 30), CAB[name], 18, material('1c252e', 'metal', w, h, .16), '#abbac2')
    elif name in BAYS:
        put((46, 5, 178, 41), BAYS[name], 26, material('d6d7c8', 'metal', w, h, .18), '#20282f')
    elif name in STRIPS:
        line, city = STRIPS[name]
        c = im.getpixel((4, 4))
        im.paste(c, (0, 4, 46, 40))
        if len(line) == 4:
            # Keep the paired place names legible within the narrow line tab.
            put((3, 6, 43, 21), line[:2], 16, None, '#fdfff6')
            put((3, 23, 43, 38), line[2:], 16, None, '#fdfff6')
        else:
            put((3, 7, 43, 39), line, 25 if len(line) == 1 else 21, None, '#fdfff6')
        put((49, 3, 166, 32), city, 22, '#fdfff6', '#20374b')
    elif name == 'rack':
        # The five-across 700T cabin uses A B C D E. Other services on this
        # atlas now have entirely numeric seat badges (express_seats.py).
        im.paste('#2d3c48', (0, 0, w, h))
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf', 30)
        ImageDraw.Draw(im).text((15, 18), 'E', font=f, fill='#fafafa', anchor='mm')
    elif name == 'net':
        put((77, 10, 142, 21), '安全須知', 11, '#ede4d3', '#5c504a')
    elif name in ('table', 'table1'):
        first = name == 'table1'
        board = material('d7c2a2' if first else 'd8dad9', 'leather', w, h, .085)
        put((32, 104, 168, 133), '請收起小桌板', 14, board, '#7c6e5b' if first else '#646e73')
    elif name == 'emergency':
        put((7, 3, 135, 31), '緊急制動', 21, '#7b2829', '#fff1d2')
    elif name == 'manual':
        put((8, 5, 196, 48), '緊急駕駛', 23, '#3d4f5a')
    elif name == 'intercom':
        put((13, 20, 101, 45), '緊急通話', 21, '#b9312a', '#ffffff')
    elif name == 'dest':
        put((1, 7, 112, 72), '終點', 44, '#10191f', '#b2ecee')
    elif name == 'notch':
        for x, end, title in [(8, 128, '加一級'), (134, 254, '減一級'), (260, 420, '停穩開關門')]:
            put((x+47, 6, end, 53), title, 20, '#293342')
    elif name == 'doors':
        put((6, 2, 246, 33), '車門  /  DOORS', 20, '#142633')
        for x, title in [(66, '已關'), (186, '已開')]:
            put((x-44, 130, x+44, 161), title, 18, '#0c1921')
    elif name == 'keys':
        for row, (word, bg) in enumerate(zip(('開門', '關門', '確認'), ('#ad6220', '#327795', '#394c60'))):
            for col, side in enumerate(('左', '右')):
                x, y = col*121, row*41
                put((x+2, y+2, x+119, y+39), side+word, 23, bg, '#fff3d4')
    elif name == 'switch':
        for i, word in enumerate(('照明', '雨刷', '鳴笛', '確認')):
            put((6+90*i, 44, 87+90*i, 74), word, 20, '#243442')
    elif name == 'traction':
        put((4, 2, 69, 34), '牽引', 20, '#16242b', '#93dfc2')
        put((4, 131, 69, 165), '制動', 20, '#16242b', '#ffa653')
    elif name == 'speed':
        for x, word in ((32, '牽引'), (256, '制動')):
            put((x-17, 152, x+17, 173), word, 13, '#0e2234', '#8ba9bd')
    elif name == 'radio' or name == 'warm':
        put((14, 10, 130, 44), '調度通訊', 22, '#08191d', '#f6d695' if name == 'warm' else '#a3ebe0')
    elif name == 'relay':
        housing = material('323e49', 'metal', w, h, .29)
        for i, title in enumerate(('照明', '通風', '廣播', '前照', '儀表', '備用')):
            x, y = 32+i%3*64, 20+i//3*85
            put((x-23, y-10, x+23, y+13), title, 16, housing, '#ebf3f5')
    elif name == 'phone':
        # Avoid the mainland-specific CIR equipment acronym on this radio.
        put((14, 14, 77, 38), 'RADIO', 17, '#091c29', '#78dbe5')
        put((14, 38, 117, 63), '列車無線電', 17, '#091c29')
        put((72, 165, 117, 180), '結束', 13, '#a74643')
    elif name == 'tcms':
        put((5, 3, 105, 31), '車輛系統', 19, '#16506c')
        for x, word, c in ((56, '牽引', '#78dbe5'), (155, '制動', '#ffbe4c'), (254, '輔助', '#8ba9bd')):
            put((x-31, 123, x+31, 149), word, 17, '#102638', c)
        for i, word in enumerate(('圖示', '車門', '空調', '通訊')):
            put((3+77*i, 162, 72+77*i, 191), word, 16, '#1e4054' if i else '#187590')
    elif name == 'ato':
        put((5, 2, 147, 34), '全自動運行', 18, '#136572')
        put((10, 150, 301, 188), '緊急操作面板', 19, '#0b1e2a', '#ffbe4c')
    elif name == 'high':
        put((58, 8, 117, 38), '高壓', 24, '#e4c155', '#1a2226')
        put((58, 38, 117, 65), '危險', 23, '#e4c155', '#1a2226')
    elif name == 'check':
        put((9, 4, 112, 33), '出車檢查', 20, '#245067', '#e2f4ee')
        for i, word in enumerate(('制動', '車門', '號誌')):
            put((43, 46+i*38, 99, 74+i*38), word, 18, '#1c303a', '#edf4f2')
    else:
        raise KeyError(name)


def _turn(sheet, name):
    return sheet == 'fleet5' and name == 'intercom'


def paint(path, im):
    """In-place edit of a full MTR texture. Keep the original dimensions."""
    sheet = PurePosixPath(path).stem
    if sheet not in PANELS:
        return 0
    if im.size != (4096, HEIGHTS[sheet]) or im.mode != 'RGBA':
        raise ValueError('Expected the Fidelity bake in RGBA: ' + path)
    for name, x, y, w, h, *dst in PANELS[sheet]:
        patch = im.crop((x, y, x+w, y+h))
        _label(patch, sheet, name)
        if dst:
            x, y, *height = dst[0]
            if height:
                patch = patch.resize((w, height[0]), Image.Resampling.LANCZOS)
            elif _turn(sheet, name):
                patch = patch.transpose(Image.Transpose.ROTATE_90)
            blank = im.crop((x-5, y-5, x+patch.width+5, y+patch.height+5))
            if blank.getcolors(1) != [(blank.width*blank.height, (225, 229, 232, 255))]:
                raise ValueError(f'Occupied atlas destination {sheet} {name}')
        pad(im, patch, x, y)
    return len(PANELS[sheet])


def _relocate(sheet, raw):
    """Map tile extents including the rounded sub-UVs of the call panel."""
    size = np.array([4096, HEIGHTS[sheet]])
    top = np.array([0, size[1]])
    scale = np.array([1, -1])*size
    head, uv_body = raw.split(b'\nvt ', 1)
    uv_body, tail = uv_body.split(b'\nvn ', 1)
    rows = uv_body.split(b'\nvt ')
    points = np.fromstring(b' '.join(rows), sep=' ').reshape(-1, 2)*scale+top
    changes = set()
    for name, x, y, w, h, *dst in PANELS[sheet]:
        if not dst:
            continue
        use = np.flatnonzero(((points > [x, y]) & (points < [x+w, y+h])).all(axis=1))
        if not len(use):
            continue
        dx, dy, *height = dst[0]
        xy = points[use] - [x, y]
        if height:
            xy[:, 1] = 1 + (xy[:, 1]-1)*(height[0]-2)/(h-2)
        elif _turn(sheet, name):
            xy = np.column_stack((xy[:, 1], w-xy[:, 0]))
        for i, v in zip(use, (xy+[dx, dy]-top)/scale):
            rows[i] = b'%.10f %.10f' % tuple(v)
        changes.add(name)
    if not changes:
        return raw, changes
    return head + b'\nvt ' + b'\nvt '.join(rows) + b'\nvn ' + tail, changes


def prepare(vehicles, read, write):
    """Keep the same dynamic text sources; only localise no-service fallback."""
    moved = {}
    props = {}
    changed = 0
    for vehicle in vehicles:
        key = vehicle['id'].split('_')[1]
        if key not in LOCAL:
            continue
        for m in vehicle['models']:
            sheet = PurePosixPath(m['textureResource']).stem
            name = asset(m['modelResource'])
            if sheet in ('citymap3', 'fleet5', 'fleet6') and name not in moved:
                raw, edits = _relocate(sheet, read(name))
                if edits:
                    write(name, raw)
                moved[name] = edits
            prop = m['modelPropertiesResource']
            if not prop.endswith(('/led.json', '/platform_sign.json', '/platform_sign_s.json')):
                continue
            if prop not in props:
                data = json.loads(read(asset(prop)))
                altered = False
                for part in data['parts']:
                    if part.get('displayDefaultText', '').startswith('暂停服务'):
                        part['displayDefaultText'] = part['displayDefaultText'].replace('暂停服务', '暫停服務', 1)
                        altered = True
                if altered:
                    props[prop] = prop[:-5] + '_tc.json'
                    write(asset(props[prop]), as_bytes(data))
                else:
                    props[prop] = prop
            m['modelPropertiesResource'] = props[prop]
            changed += int(prop != props[prop])
    return {'models': sum(bool(edits) for edits in moved.values()),
            'islands': sum(len(edits) for edits in moved.values()), 'fallbacks': changed}
