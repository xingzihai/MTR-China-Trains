# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import sys,numpy as np
import cv2
from retime import samples
sys.path.insert(0,'film/edit/motion')
from track import flow
cv2.setNumThreads(1)
folder=Path(__file__).resolve().parent
def track(key):
 def read(i):
  a=cv2.imread(str(folder/'frames'/key/f'{i:03d}.png'),cv2.IMREAD_GRAYSCALE)
  return cv2.resize(a,(640,360),interpolation=cv2.INTER_AREA)
 start={'nx70':2952,'x70':3048}[key]
 frames=[read(i) for i,_ in samples(start,start+24)]
 m=np.array([flow(a,b) for a,b in zip(frames,frames[1:])])
 print(key,np.nanmedian(m),sum(m>0),sum(np.isfinite(m)))
 assert np.nanmedian(m)>0
for k in ('nx70','x70'):track(k)
