# SPDX-License-Identifier: AGPL-3.0-only
"""Check every 4K PNG for dimensions, valid data and distinct content."""
from pathlib import Path
from PIL import Image
import hashlib
from filmclock import shot
from retime import frame
d=Path(__file__).resolve().parent
seen=set()
with (d/'frames.sha256').open('w') as f:
 for k in 'fs2 km1 cq1 df4b sx1 df8b csm jh1'.split():
  for j,_ in shot(k):
   p=d/'frames'/k/f'{j:03d}.png'
   with Image.open(p) as im:
    assert im.size==(3840,2160) and im.mode=='RGB'
    im.verify()
   h=hashlib.sha256(p.read_bytes()).hexdigest()
   assert h not in seen
   seen.add(h)
   print(h,str(p.relative_to(d)),sep='  ',file=f)
  print('checked',k,flush=True)
assert len(seen)==frame(2760)-frame(2568)
