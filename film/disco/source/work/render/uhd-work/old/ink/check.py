# SPDX-License-Identifier: AGPL-3.0-only
"""Read complete image data, check framing, CRC, unique frame hashes and count."""
from pathlib import Path
from hashlib import sha256
from PIL import Image
from acut import samples
d=Path(__file__).resolve().parent
names='gz18 qz25t hxd3d 25t cr200j ss9g ss8'.split()
rows=[];seen=set()
for name in names:
    count=len(samples(name))
    for n in range(count):
        f=d/'frames'/name/f'{n:03d}.png'
        with Image.open(f) as im:
            assert im.format=='PNG' and im.size==(3840,2160) and im.mode=='RGB',f
            im.verify()
        sig=sha256(f.read_bytes()).hexdigest()
        assert sig not in seen,f
        seen.add(sig)
        rows.append(f'{sig}  {f.relative_to(d)}\n')
    print(name,count,'OK',flush=True)
assert len(rows)==sum(len(samples(name)) for name in names)
(d/'frames.sha256').write_text(''.join(rows))
print(len(rows),'ink frames, UHD RGB 8-bit plates. All IDAT CRCs valid.')
