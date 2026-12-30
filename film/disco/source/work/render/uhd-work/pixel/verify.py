# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import csv,hashlib,sys,os,retime
import numpy as np
from PIL import Image
out=Path(__file__).resolve().parent
keys='bjy sjt gzh szlh'.split()
reference=out.parent/'ref'
test='--test' in sys.argv
show=[12] if test else [0,12,23]
size=(640,360) if test else (320,180)
sheet=Image.new('RGB',(2*size[0],4*len(show)*size[1]))
lines=[]
for idx,key in enumerate(keys):
 for q,clock in retime.samples(744+idx*24,768+idx*24):
    if test and q!=12:continue
    path=out/'frames'/key/f'{q:03d}.png';n=retime.frame(744+idx*24)+q
    with Image.open(path) as im:
      assert im.size==(3840,2160) and im.mode=='RGB'
      im.load()
      m=hashlib.sha256(im.tobytes()).hexdigest()
      src=im.resize((640,360),Image.Resampling.LANCZOS)
    orig=reference/f'{int(clock):04d}.jpg'
    def vis(pic):
        return np.asarray(pic.convert('L'),dtype='f')[65:242,8:636].flatten()
    if orig.exists():
      old=Image.open(orig)
      a,b=vis(old),vis(src)
      corr=np.corrcoef(a,b)[0,1]
      diff=np.abs(a-b).mean()
      if q in show:
        yy=(idx*len(show)+show.index(q))*size[1]
        sheet.paste(old.resize(size),(0,yy));sheet.paste(src.resize(size),(size[0],yy))
        print(n,key,q,'%.4f %.3f'%(corr,diff),flush=True)
    else:corr=diff=None
    lines.append((key,q,n,m,corr,diff))
assert len(set(x[3] for x in lines))==len(lines)
if reference.exists():sheet.save(out/('preview.jpg' if test else 'compare.jpg'),quality=95,subsampling=0)
with (out/('test.tsv' if test else 'checks.tsv')).open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['key','local','global','sha256_rgb','luma_correlation','luma_mae']);w.writerows(lines)
if reference.exists():print('median',np.median([x[4] for x in lines]),'minimum',min(x[4] for x in lines))
