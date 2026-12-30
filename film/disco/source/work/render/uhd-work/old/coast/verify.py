from pathlib import Path
from PIL import Image
from hashlib import sha256
import sys
from acut import samples
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
dirs=sorted(f for f in (p/'frames').iterdir() if f.is_dir())
expected=set(('emu800 emu900 temu1000 temu2000 emu3000' if len(sys.argv)==1 else 'c70 hxd3 25b hxd3c sz11 hxd2 hxd1 25g gq70 p70 hxd1c gz3 dg2 wzs1 hz19 25k cd18 df4d hxd1d').split())
assert {f.name for f in dirs}==expected
digests=set()
with (p/'frames.sha256').open('w') as out:
 for folder in dirs:
  fs=sorted(folder.glob('*.png'))
  assert len(fs)==len(samples(folder.name)),folder
  for i,f in enumerate(fs):
   assert f.name==f'{i:03d}.png'
   with Image.open(f) as im:
    assert im.size==(3840,2160) and im.mode=='RGB'
    im.verify()
   h=sha256(f.read_bytes()).hexdigest()
   assert h not in digests,f
   digests.add(h)
   print(h, f.relative_to(p),file=out)
  print(folder.name,len(fs),'distinct 3840x2160 RGB frames')
print(len(digests),'frames')
