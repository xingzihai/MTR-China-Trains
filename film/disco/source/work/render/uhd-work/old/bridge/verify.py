# SPDX-License-Identifier: AGPL-3.0-only
"""Check native footage dimensions, unique frames and rail-relative motion."""
from pathlib import Path
from filmclock import shot
import csv,cv2,hashlib,sys
import numpy as np
cv2.setNumThreads(1)
sys.path.insert(0,str(Path.cwd()/'film/edit/motion'))
from track import flow
base=Path(__file__).resolve().parent.parent
for track_name,keys in [('bridge','tyloc ss4g sh11 tyexp bj19 df11 df11g crh6a crh1a'),('rain','tpyel tp381 khred')]:
 root=base/track_name
 if sys.argv[1:] and track_name not in sys.argv[1:]:continue
 extras='su1 gz5 fhm jn1 cq10' if track_name=='bridge' else 'tj1 cc1 nj1 wh2 heb1 wl1 wu2 xm1'
 if all((root/'frames'/k/f'{len(shot(k))-1:03d}.png').exists() for k in extras.split()):keys+=' '+extras
 with (root/'framecheck.tsv').open('w') as report:
  print('key\tframes\tmin_px\tmedian_px\tmax_px\tpositive_pairs\ttracked_pairs',file=report)
  sha=set()
  for k in keys.split():
   ims=[]
   for j,_ in shot(k):
    path=root/'frames'/k/f'{j:03d}.png'
    raw=path.read_bytes()
    assert raw[:8] == b'\x89PNG\r\n\x1a\n' and raw[24:26]==b'\x08\x02'
    im=cv2.imdecode(np.frombuffer(raw,'u1'),cv2.IMREAD_GRAYSCALE)
    assert im.shape==(2160,3840)
    scaled=cv2.resize(im,(640,360),interpolation=cv2.INTER_AREA)
    digest=hashlib.sha256(scaled).hexdigest();assert digest not in sha;sha.add(digest)
    ims.append(scaled)
   vals=np.array([flow(a,b) for a,b in zip(ims,ims[1:])])
   stats=np.nanpercentile(vals,[0,50,100])
   line=[k,len(ims),*('%.2f'%x for x in stats),sum(vals>0),sum(np.isfinite(vals))]
   print(*line,sep='\t',file=report,flush=True)
   print(*line,sep='\t',flush=True)
   if stats[1]<=0:print('Inspect background:',k,flush=True)
