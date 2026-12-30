"""Check dimensions, integrity, distinct exposures and complete shot order."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(1,str(Path(__file__).resolve().parents[2]))
from acut import samples
import csv,hashlib
from PIL import Image
base=Path(__file__).resolve().parent
seq='cq3 bj2 cq2n cq2 red ly1 hkm nc1'.split()
records=[];seen=set()
for key in seq:
 assert len(list((base/'frames'/key).glob('*.png')))==len(samples(key)),key
 for i,_ in samples(key):
  f=base/'frames'/key/f'{i:03d}.png'
  with Image.open(f) as im:
   assert im.mode=='RGB' and im.size==(3840,2160)
   im.verify()
  digest=hashlib.sha256(f.read_bytes()).hexdigest()
  assert digest not in seen, f
  seen.add(digest)
  records.append(f'{digest}  {f.relative_to(base)}\n')
assert len(records)==sum(len(samples(k)) for k in seq)
(base/'frames.sha256').write_text(''.join(records))
print(f'{len(records)} frames, 3840x2160, RGB8, all distinct, PNG checksums valid')
