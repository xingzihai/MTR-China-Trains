"""Supplement the 13 anonymous Fidelity plates. See docs/precision-makers.md.

Only the inset between the fasteners and above the credit rail is printable.
The sheet locations below are final, post-resolution coordinates in Fidelity.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
import numpy as np
from PIL import Image, ImageDraw
from detail.identity import L, stamp, symbol, typefit

# Only put verified original makers here. Keep suppliers and developers
# separate so that neither can be counted as a confirmed assembly plant.
MAKERS = {'ccold': '沈阳新阳光'}
SUPPLIERS = {'hxd3': '北车大连机辆'}
DEVELOPERS = {'25g': '长春客车厂'}

_MAIN = 'assets/mtr/cnrail/mainline.png'
_DL = 'assets/mtr/cnurban/fleet2.png'
_CC = 'assets/mtr/cnurban/fleet6.png'
# key -> (UV island [left, top, right, bottom), source RGBA digest prefix)
ISLANDS = {
    _MAIN: {
        '25g': ((3539,1670,3801,1761), '793ad9c044b604bf'),
        '25k': ((3815,1670,4077,1761), '837c4e32a0dbd35b'),
        '25t': ((7,1675,269,1766), 'dae472cbc93732ff'),
        '25b': ((3030,1677,3292,1768), '69df8418043246e8'),
        'qz25t': ((589,1682,851,1773), '1457ed1a3e48e6cc'),
        'hxd3': ((1234,3980,1416,4043), 'ad5050688db015e5'),
        'c70': ((3070,3980,3252,4043), '5c836bde2996b27d'),
        'p70': ((3274,3980,3456,4043), 'fec527dc8c6eccd2'),
        'nx70': ((3478,3980,3660,4043), '0828e6c8f2f2c565'),
        'x70': ((3682,3980,3864,4043), 'cf992f48857f1038'),
        'gq70': ((3886,3980,4068,4043), '86c7669113b9c75e'),
    },
    _DL: {'dlold': ((2962,2568,3368,2709), '5f5e4532dde7b809')},
    _CC: {'ccold': ((2118,2696,2524,2837), 'b6c07e3756213afe')},
}
# Heading | model | technical value. No fictitious serials or dates.
DATA = {
    '25g': ('长春客车厂研制', '25G', '120 km/h'),
    '25k': ('快速客车', '25K', '140 km/h'),
    '25t': ('提速客车', '25T', '160 km/h'),
    '25b': ('普通客车', '25B', '120 km/h'),
    'qz25t': ('高原供氧客车', '25T', '青藏铁路'),
    'c70': ('通用敞车', 'C70', '载重 70 t'),
    'p70': ('通用棚车', 'P70', '载重 70 t'),
    'nx70': ('共用平车', 'NX70', '均布 70 t'),
    'x70': ('集装箱专用平车', 'X70', '载重 70 t'),
    'gq70': ('轻油罐车', 'GQ70', '载重 70 t'),
    'dlold': ('大连公交  201路', 'DL3000', '3001'),
    'ccold': ('沈阳新阳光', '仿200型', '953号车'),
}
_INK = '#102731'


def prepare(vehicles, read, write):
    """Check exact source artwork once, before other colour passes."""
    for path, rows in ISLANDS.items():
        with Image.open(BytesIO(read(path))) as im:
            for key, (box, digest) in rows.items():
                src = im.crop(box).convert('RGBA')
                if not sha256(src.tobytes()).hexdigest().startswith(digest):
                    raise ValueError(f'Unexpected Fidelity plate on {path}: {key}')


@lru_cache(maxsize=1)
def _stock():
    # Match detail.identity.plate exactly in the editable inset. Exclude
    # screws, frame and credit from this patch. Keep RGB during CNR compositing.
    y,x = np.ogrid[:364,:1048]
    tint = 192+26*np.cos(x*.008+y*.003)+10*np.sin(x*.016+y*.003)
    tint += np.random.default_rng(82).normal(0,6,(364,1))
    art = Image.fromarray((tint[...,None]+np.array([-7,0,3])).clip(0,255).astype('uint8'))
    d = ImageDraw.Draw(art)
    d.line((65,138,981,138), '#46575c', 4)
    d.line((65,142,981,142), '#e1ecea', 3)
    d.rectangle((16,265,1031,347), '#233842')
    return art


def _engrave(key, size):
    art = _stock().copy()
    if key == 'hxd3':
        # The logo refers to the supplier in the third CNR contract.
        stamp(art, symbol('cnr','native'), (69,27,348,123))
        typefit(art, (370,32,976,121), '大连机辆供货', _INK)
        typefit(art, (68,156,980,247), 'HXD3 0426', _INK, 'din')
    else:
        title, model, spec = DATA[key]
        typefit(art, (66,32,982,121), title, _INK)
        split = 520 if key in ('dlold','ccold') else 444
        draw = ImageDraw.Draw(art)
        draw.line((split,144,split,261), '#46575c', 4)
        draw.line((split+4,144,split+4,261), '#e1ecea', 3)
        typefit(art, (67,157,split-22,246), model, _INK, 'din' if model.isascii() else 'sc')
        typefit(art, (split+24,164,981,241), spec, _INK, 'din' if spec.isascii() else 'sc')
    return art.resize(size, L).convert("RGBA")


def paint(path, im):
    """Touch only the engraved face, never the screws, credit or UV gutter."""
    for key, ((x,y,r,b), _) in ISLANDS.get(path, {}).items():
        width, height = r-x, b-y
        src = _engrave(key, (width,height))
        left, top = round(width*.057), round(height*.051)
        rect = (left, top, width-left, round(height*.721))
        im.paste(src.crop(rect), (x+left, y+top))
