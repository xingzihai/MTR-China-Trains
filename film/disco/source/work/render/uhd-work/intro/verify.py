# SPDX-License-Identifier: AGPL-3.0-only
"""Compare locally drawn frames with reference thumbnails and validate native plates."""
from pathlib import Path
from PIL import Image
import sys,hashlib,retime
import numpy as np
here=Path(__file__).parent
full='--full' in sys.argv
clock=dict(retime.samples(0,96))
targets=list(clock) if full else [retime.frame(i) for i in (0,12,23,25,56,70,89,95)]
seen=set()
stats=[]
board=Image.new('RGB',(960,270*len(targets))) if not full else None
for j,n in enumerate(targets):
    p=here/f'frames/{n:03d}.png'
    fingerprint=hashlib.sha256(p.read_bytes()).hexdigest()
    assert fingerprint not in seen,n
    seen.add(fingerprint)
    with Image.open(p) as im:
        assert im.mode=='RGB' and im.size==(3840,2160)
        actual=im.resize((640,360),Image.Resampling.LANCZOS)
    ref=here.parent/f'ref/{int(clock[n]):04d}.jpg'
    if not ref.exists():continue
    original=Image.open(ref).convert('RGB')
    a=np.asarray(original,'f')
    b=np.asarray(actual,'f')
    corr=np.corrcoef(a.ravel(),b.ravel())[0,1]
    mae=abs(a-b).mean()
    stats.append((n,corr,mae,fingerprint))
    if board:
        board.paste(original.resize((480,270)),(0,j*270))
        board.paste(actual.resize((480,270)),(480,j*270))
if stats:
    print('Correlation: min %.4f, mean %.4f'%(min(t[1] for t in stats),np.mean([t[1] for t in stats])))
    print('MAE: max %.3f, mean %.3f'%(max(t[2] for t in stats),np.mean([t[2] for t in stats])))
    if board:
        board.thumbnail((920,1440))
        board.save(here/'compare.jpg',quality=94)
        for n,r,err,_ in stats:print(n,'%.4f %.2f'%(r,err))
    else:
        with (here/'checks.tsv').open('w') as fd:
            print('frame','corr','mae','sha256',file=fd,sep='\t')
            for row in stats:print(*row,file=fd,sep='\t')
print('Unique frames:',len(seen))
