# SPDX-License-Identifier: AGPL-3.0-only
"""Validate full 216-frame sequence including every PNG header and no duplicate file."""
from pathlib import Path
import hashlib, struct, sys
d=Path(__file__).resolve().parent
keys='byd hkt hkt2 dlold ccold whsky cc54 cdsky dl202'.split()
seen=set()
manifest=[]
for key in keys:
    folder=d/'frames'/key
    assert len(list(folder.glob('*.png')))==24,key
    for i in range(24):
        p=folder/f'{i:03d}.png'
        data=p.read_bytes()
        assert data[:8]==bytes.fromhex('89504e470d0a1a0a') and data[-8:]==bytes.fromhex('49454e44ae426082')
        assert struct.unpack('>IIBB',data[16:26])==(3840,2160,8,2)
        token=hashlib.sha256(data).hexdigest()
        assert token not in seen,p
        seen.add(token)
        manifest.append(token+'  '+str(p.relative_to(d)))
    print(key,24,flush=True)
assert len(manifest)==216
(d/'frames.sha256').write_text('\n'.join(manifest)+'\n')
