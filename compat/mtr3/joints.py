"""Double-sided MTR3 passageways built from the MTR4 rubber and tread swatches."""
# SPDX-License-Identifier: AGPL-3.0-only
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
from detail import gangway


def bellows_texture():
    """Pack the four 256 px materials with duplicate border pixels for mipmaps."""
    atlas = Image.new('RGB', (512, 512))
    with TemporaryDirectory() as folder:
        gangway.write(Path(folder))
        for i, name in enumerate(('bellows', 'lining', 'ceiling', 'tread')):
            x, y = i % 2 * 256, i // 2 * 256
            with Image.open(Path(folder, name+'.png')) as source:
                tile = source.resize((240, 240), Image.Resampling.LANCZOS)
            for a, w, left, right in ((0, 8, 0, 1), (8, 240, 0, 240), (248, 8, 239, 240)):
                for b, h, top, bottom in ((0, 8, 0, 1), (8, 240, 0, 240), (248, 8, 239, 240)):
                    patch = tile.crop((left, top, right, bottom))
                    atlas.paste(patch.resize((w, h)), (x+a, y+b))
    out = BytesIO()
    atlas.save(out, 'PNG')
    return out.getvalue()


def bellows_model():
    """Straight tube + reusable unit triangles for arbitrary banked end planes.

    OBJ channels are stored in the same order as the train meshes. The origin of
    the straight tube is the first car's inset plane and local -Z runs to car B.
    All open-ended cars have a shared sealing band between .6424 and .6827 on
    each side. The runtime adjusts the half-width and Z span for each physical
    collar. Fit the lining just above the deck and inside
    the 3.117–3.235 roof. See jointRing() in joints.js.
    """
    lines = ['# powered by xingzihai / MTR-China-Trains']
    count = 0
    ring = [(-.657, 1.007), (.657, 1.007), (.657, 3.13), (-.657, 3.13)]
    normals = [(0, 1, 0), (-1, 0, 0), (0, -1, 0), (1, 0, 0)]
    tiles = (3, 1, 2, 1)
    names = ('deck', 'wall', 'roof', 'wall')

    def panel(axis, half, inside, straight):
        nonlocal count
        tile = tiles[axis] if inside else 0
        n = normals[axis] if straight else (0, 0, 1)
        if not inside:
            n = tuple(-i for i in n)
        # Indices correspond to each unit triangle in drawJoints().
        corners = ((0, 1, 2), (2, 3, 0))[half]
        for i, corner in enumerate(corners):
            u, v = ((0, 0), (0, 1), (1, 1), (1, 0))[corner]
            if straight:
                px, py = ring[(axis+v) % 4]
                p = px, py, -u
            else:
                p = (int(i == 1), int(i == 2), 0)
            lines.append('v %g %g %g' % p)
            lines.append('vn %g %g %g' % n)
            x = ((tile % 2)*256 + 8.5 + 239*u)/512
            y = ((tile // 2)*256 + 8.5 + 239*v)/512
            lines.append('vt %.9f %.9f' % (x, 1-y))
        indices = [count+1, count+2, count+3]
        if not inside:
            indices.reverse()
        lines.append('f '+' '.join(f'{k}/{k}/{k}' for k in indices))
        count += 3

    for inside, suffix in ((False, '_outer'), (True, '_inner')):
        lines += ['g tube'+suffix, 'usemtl default.png']
        for axis in range(4):
            for half in range(2):
                panel(axis, half, inside, True)
        for axis in range(3):
            for half in range(2):
                lines += [f'g {names[axis]}{half}{suffix}', 'usemtl default.png']
                panel(axis, half, inside, False)
    return ('\n'.join(lines)+'\n').encode('ascii')
