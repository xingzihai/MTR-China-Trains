"""Refine original MTR diffuse/alpha materials on the packed texture pages.

Find complete, padded UV islands by reproducing the recipes in detail/.
A material must match byte for byte before being rewritten. Art, text,
wrapped liveries and labels never pass this test. Keep the original UVs
and exact transparency. These are ordinary RGBA textures in both clients.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from collections import Counter, defaultdict
from functools import lru_cache
import re

import numpy as np
from PIL import Image

from detail import enamel, finishes, optics

_PAGES = re.compile(r'assets/mtr/(?:cnrail/(?:mainline|speed[1-7])|'
                    r'cnmetro/citymap(?:[1-9]|10|11)|cnurban/fleet[1-8])\.png')
_BACKGROUND = (225, 229, 232, 255)

# Known @metal keys only. Do not infer metal from a grey base colour.
_METAL = """272e34 323943 4c5963 596068 63717b 6e7980 778791 83929f 8a9499
8f9899 94a2b2 98a4aa 9ca2a4 a2afb5 a3adb8 a4b2bb a7acb0 a7b3b8 a8b6bc
acb9bd adb9c2 afbbc3 b6bcbf""".split()

# Machined flanges, wheel shoulders and exposed fasteners in running.py.
_TURNED = '777e83 6b7275 9eabb3 9ba6ac adb6b9 7a8389 a4afb0 98a4a7 b6b7b1'.split()


def _finish(source, adjustment):
    a = np.array(source)
    rgb = a[:, :, :3]
    rgb[:] = np.rint(rgb + adjustment).clip(0, 255).astype('uint8')
    return Image.fromarray(a)


def _bell(x, width):
    return np.exp(-np.square(x / width))


def _glazing(tile, kind):
    """Two reflected surfaces of a laminate, with soft absorption at the edges.

    These are the exterior-only UVs in optics.glass_uv. Preserve all inner
    tints, the screen-printed perimeter, inspection etch and cab sight line.
    """
    w, h = tile.size
    y, x = np.mgrid[:h, :w]
    u, v = (x + .5) / w, (y + .5) / h
    cool = np.array([.77, .94, 1.])
    if kind == 'screen':
        # Follow the derivative of the existing windshield. Broad return
        # plus a fainter displaced image at the second glass-air boundary.
        crest = v - .276 + .063*u - .086*np.cos(4*u-2.4)
        sheen = (9*_bell(crest, .127) + 11*_bell(crest-.012, .019)
                 + 4*_bell(crest-.042, .009) - 3*_bell(crest-.203, .15))
        strength = .57 + .43*np.square(2*u-1)
        return _finish(tile, (strength*sheen)[:, :, None] * cool)
    dd = np.minimum(np.minimum(x, w-1-x), np.minimum(y, h-1-y))
    clear = np.clip((dd-13)/9, 0, 1)
    clear *= np.clip((np.minimum(y, h-1-y)-19)/6, 0, 1)
    if kind != 'leaf':
        mark = np.maximum(w-45-x, h-41-y)
        clear *= np.clip(mark/8., 0, 1)
    t = v + .049*u - .211
    lower = _bell(v-.89+.016*u, .055)
    reflection = (7*_bell(t, .098) + 12*_bell(t+.007, .019)
                  + 4*_bell(t-.021, .009) - 4*_bell(t-.19, .126))
    # Roll the bright return away before the dark ceramic edge.
    edge = _bell(dd-23, 8)
    delta = ((reflection-4*edge)[:, :, None]*cool +
             lower[:, :, None]*np.array([4., 3.4, 2.7]))
    gain = .44 if kind == 'period' else .78 if kind == 'leaf' else 1.
    return _finish(tile, delta * (gain*clear)[:, :, None])


def _steel(tile, response):
    """Recover longitudinal grain from the CC0 Metal 011 surface.

    The original finish already supplies albedo variation. A second, grazing
    pass weights the existing tangent slopes by local roughness, rather than
    stamping a specular highlight on each bolt or adding random noise.
    """
    r = np.asarray(response, dtype='f')
    rough = np.clip((r[:, :, 2]-153)/94, .18, .88)
    # Preserve horizontal brushing along the long UV axis. A short spatial
    # average suppresses isolated bright specks on very small components.
    slope = (r[:, :, 1]-127.5) - .21*(r[:, :, 0]-127.5)
    slope = np.pad(slope, ((0, 0), (3, 3)), mode='edge')
    brushed = sum(slope[:, i:i+tile.width] for i in range(7)) / 7.
    gain = .25 + np.asarray(tile)[:, :, 1].mean()/220
    light = np.clip(-14.*(brushed-brushed.mean())*(1.-rough), -9., 9.)
    light = (light - light.mean())*gain
    return _finish(tile, light[:, :, None]*np.array([.92, .98, 1.]))


def _clearcoat(tile):
    # The abscissa of enamel.patch is panel slope, not a position on the
    # train. Keep the upright central region unchanged to match neighbouring
    # lettering. Shoulder and sill returns attenuate in occluded regions.
    slope = np.linspace(-1., 1., 160)[None, :]
    exposure = np.linspace(.28, 1., 28)[:, None]
    upper = (6.2*_bell(slope-.351, .039) + 2.3*_bell(slope-.427, .094)
             - 2.9*_bell(slope-.215, .054))
    lower = 3.7*_bell(slope+.341, .045) - 2.8*_bell(slope+.223, .069)
    delta = (upper[:, :, None]*np.array([.86, .95, 1.]) +
             lower[:, :, None]*np.array([1., .962, .9]))
    return _finish(tile, delta*exposure[:, :, None])


@lru_cache(maxsize=1)
def _stock():
    lut = defaultdict(list)
    def put(kind, source, result):
        lut[source.getpixel((0, 0))].append((kind, source, result))
    for style in ('screen', 'coach', 'period', 'leaf', 'city'):
        tile = optics._glass(style)
        put(style, tile, _glazing(tile, style))
    sampled, response = finishes.sample('metal')
    for name in _METAL:
        rgb = np.array(list(bytes.fromhex(name)), dtype='f')
        pixels = np.clip(rgb*sampled, 0, 255).astype('uint8')
        tile = Image.fromarray(pixels).convert('RGBA')
        put('metal', tile, _steel(tile, response))
    return lut


@lru_cache(maxsize=1)
def _palette_codes():
    # Recover the possible enamel colours from the reserved pigment strip.
    # RGB channels in finishes.pigment are independent. A short row is a
    # unique key for each channel, including clipped highlights.
    lookup = [{}, {}, {}]
    for i in range(256):
        sample = np.asarray(finishes.pigment(bytes([i]*3)))
        for j in range(3):
            lookup[j][sample[7, :, j].tobytes()] = i
    assert all(len(m) == 256 for m in lookup)
    return lookup


def _palette(im):
    keys = _palette_codes()
    samples = np.asarray(im.crop((0, 0, 2272, 192)))
    samples = samples.reshape(12, 16, 142, 16, 4).transpose(0, 2, 1, 3, 4)
    inks = set()
    for strip in samples[:, :, 7].reshape(-1, 16, 4):
        if strip[7, 3] != 255:
            continue
        try:
            inks.add(bytes(keys[j][strip[:, j].tobytes()] for j in range(3)))
        except KeyError:
            continue
    if not inks:
        return {}
    inks = sorted(inks)
    # Use one pixel to narrow candidates only. paint() still checks all
    # 4480 source pixels before applying any change.
    base = np.frombuffer(b''.join(inks), dtype='uint8').reshape(1, -1, 3) / 255
    preview = enamel.response(base, np.array([[[-1.]]]), np.array([[[-1.]]]))
    lut = defaultdict(list)
    for i, ink in enumerate(inks):
        lut[preview.getpixel((i, 0))].append(ink.hex())
    return lut


def _corners(im):
    """Find starts of padded islands. Read in strips to bound peak memory."""
    blank = np.frombuffer(bytes(_BACKGROUND), dtype='u4')[0]
    for y in range(192, im.height-37, 192):
        page = np.asarray(im.crop((0, y, im.width, min(im.height, y+198))))
        a = page.view('u4')[:, :, 0]
        j, i = np.nonzero((a[:-6, 1:-5] != blank) &
                          (a[:-6, :-6] == blank) &
                          (a[:-6, 1:-5] == a[5:-1, 6:]) &
                          (a[:-6, 1:-5] == a[1:-5, 1:-5]))
        for x, v in zip(i, j):
            if v+y > 192 and im.getpixel((int(x)+1, int(v)+y-1)) == _BACKGROUND:
                yield int(x)+6, int(v)+y+5


def paint(path, im):
    """In-place refinement. Return counts for build logs, no new PNGs."""
    counts = Counter()
    if not _PAGES.fullmatch(path):
        return counts
    assert im.mode == 'RGBA' and im.width == 4096
    palette = _palette(im)
    known = _stock()
    # Material candidates are collected before touching the atlas so guard
    # pixels and neighbouring slots are never affected by traversal order.
    for x, y in list(_corners(im)):
        sample = im.getpixel((x, y))
        for style, tile, finished in known.get(sample, ()):
            w, h = tile.size
            if im.crop((x, y, x+w, y+h)).tobytes() == tile.tobytes():
                finishes.pad(im, finished, x, y)
                counts[style] += 1
                break
        else:
            for ink in palette.get(sample, ()):
                tile = enamel.patch(ink)
                if im.crop((x, y, x+160, y+28)).tobytes() == tile.tobytes():
                    finishes.pad(im, _clearcoat(tile), x, y)
                    counts['enamel'] += 1
                    break

    # Only the exact unpadded 16x16 running-gear swatches are eligible.
    samples = np.asarray(im.crop((0, 0, 2272, 192)))
    keys = {finishes.pigment(bytes.fromhex(c)).tobytes() for c in _TURNED}
    t = np.arange(16)[None, :] - 7.5
    v = np.arange(16)[:, None] - 7.5
    roll = (9.*_bell(v-1.85, 1.02)-4.5*_bell(v+.82, .98))
    light = roll*np.clip((t+5.5)/6., 0., 1.)
    for y in range(0, 192, 16):
        for x in range(0, 2272, 16):
            cell = samples[y:y+16, x:x+16]
            if cell.tobytes() in keys:
                im.paste(_finish(Image.fromarray(cell), light[:, :, None]), (x, y))
                counts['turned'] += 1
    return counts
