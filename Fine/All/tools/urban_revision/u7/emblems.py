"""Revise exterior enamel and film markings in the Precision body meshes.

Sources for the three isolated marks are in assets/SOURCES.md.
The real photographs themselves are not included in this module.
"""
# SPDX-License-Identifier: AGPL-3.0-only
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from PIL import Image

BASE = 'assets/mtr/cnurban/'
ASSETS = Path(__file__).resolve().parent / 'assets'

# Half-open triangle ranges in g body. Check the vertex, UV and normal
# references before patching. A different pack revision must be reviewed.
DROP = {
    'hkt2_single': (
        (10,22,'11570df62f9b6fd1'),        # left decorative wings
        (96,108,'21ab7524d388680d'),      # right decorative wings
        (3293,3383,'a745490c8e7ccad2'),  # lower discs and duplicate 128
        (6482,6572,'1bb1f6862fd7092f'),
        (13343,13447,'c783d366a68c4ba3'),# outer dots
    ),
    'byd_head': ((10111,10193,'384b295a6be8bd00'),),  # corporate oval & letters
    'fhm_head': ((9433,9439,'45fa2637a9502792'),),    # invented gold lettering
}
VERIFY = {
    'hkt2_single': ((3545,3549,'fbae47a623787268'),(6734,6738,'bb9b687ce7dbd346')),
    'gm_head': ((13091,13093,'864a8288c2bbe66d'),(15165,15167,'9056a49861ac50aa')),
}


def _body(key, data):
    head, *groups = data.split(b'\ng ')
    slot, = (j for j,g in enumerate(groups) if g.startswith(b'body\n'))
    pre, *faces = groups[slot].rstrip(b'\n').split(b'\nf ')
    for lo, hi, digest in DROP.get(key,()) + VERIFY.get(key,()):
        if sha256(b'\n'.join(faces[lo:hi])).hexdigest()[:16] != digest:
            raise ValueError('Review markings on changed mesh: ' + key)
    if key in VERIFY:
        front, rest = head.split(b'\nvt ', 1)
        banner, *points = front.split(b'\nv ')
        def update(indices, fn):
            for num in indices:
                x,y,z = map(float,points[num-1].split())
                points[num-1] = ('%.8f %.8f %.8f' % fn(x,y,z)).encode()
        if key == 'hkt2_single':
            # Re-use the lettering layer on each side. Original UV orientation
            # is preserved. Keep clear of belt mouldings and door apertures.
            for first in (1315,25793):
                update(range(first,first+4),lambda x,y,z: (
                    1.0003 if x>0 else -1.0003, 1.421+(.197 if y>3.26 else -.197),
                    1.437 if z>0 else -1.437))
        elif key == 'gm_head':
            # Align the serial under the emblem; leave the glass surface,
            # wipers, light clusters and driver controls unchanged.
            update(range(12371,12375),lambda x,y,z: (
                .171 if x>0 else -.171, 1.184+(.046 if y>1.17 else -.046),z+.002))
        head = b'\nv '.join([banner]+points) + b'\nvt ' + rest
    for lo,hi,_ in sorted(DROP.get(key,()),reverse=True):
        del faces[lo:hi]
    groups[slot] = b'\nf '.join([pre]+faces)
    return b'\ng '.join([head]+groups)


def _decal(im, box, art, target, ramp=None):
    """Keep the underlying paint ramp sampled on the clear tile edges."""
    x0,y0,x1,y1 = box
    w,h = x1-x0,y1-y0
    tile = im.crop((x0,y0,x0+1,y1)).resize((w,h))
    if ramp is not None:
        # The 128 plaque moved from the upper sill to the darker lower-deck
        # film. Match its vertical shading from the two adjacent plain strips.
        top,bottom = ramp
        for y in range(h):
            row=tuple(round(a+(b-a)*y/(h-1)) for a,b in zip(top,bottom))
            tile.paste(row+(255,),(0,y,w,y+1))
    art = art.convert('RGBA').resize(target,Image.Resampling.LANCZOS)
    tile.alpha_composite(art,((w-art.width)//2,(h-art.height)//2))
    im.paste(tile,(x0,y0))


def apply(vs,read,write):
    for key in ('hkt2_single','byd_head','gm_head','fhm_head'):
        p=BASE+key+'.obj'
        write(p,_body(key,read(p)))
    for num in (6,7):
        p=BASE+'fleet%d.png'%num
        with Image.open(BytesIO(read(p))) as src:
            im=src.convert('RGBA')
        if num==6:
            assert im.size == (4096,3104)
            with Image.open(ASSETS/'hkt2.png') as art:
                _decal(im,(8,2982,932,3095),art,(898,109),((150,41,49),(140,37,45)))
            with Image.open(ASSETS/'byd.png') as art:
                _decal(im,(2572,2853,3466,2966),art,(493,106))
        else:
            assert im.size == (4096,1824)
            # Preserve the pack's GM104 identity; the photo shows GM105.
            serial=im.crop((2894,1267,3123,1320))
            serial.putalpha(serial.getchannel('R').point(lambda x: min(255,max(0,(x-34)*1.2))))
            white=Image.new('RGBA',serial.size,(245,245,240))
            white.putalpha(serial.getchannel('A'))
            with Image.open(ASSETS/'gm.png') as art:
                _decal(im,(2894,1267,3123,1320),art,(117,49))
            _decal(im,(991,1102,1081,1153),white,(86,46))
        buf=BytesIO()
        im.save(buf,'PNG',compress_level=3)
        write(p,buf.getvalue())
    return 'HK Tramways 128 lower crest, SkyRail blue side film, SFY06 red crest, Fenghuang cab'
