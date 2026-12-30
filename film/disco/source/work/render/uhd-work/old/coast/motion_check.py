# SPDX-License-Identifier: AGPL-3.0-only
"""Measure background motion on the retained track and compare with the HD cut."""
import csv
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(1,str(Path(__file__).resolve().parents[2]))
from acut import samples
import cv2,numpy as np
cv2.setNumThreads(1)
base=Path(__file__).resolve().parent
sys.path.insert(0,str(Path('film/edit/motion').resolve()))
from track import flow
with Path('film/edit/170.tsv').open(encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f,delimiter='\t'))
with Path('film/edit/motion/background.tsv').open(encoding='utf-8-sig') as f:
    prev={r['key']: r for r in csv.DictReader(f,delimiter='\t')}
print('beat','key','median_px','original_px','positive_pairs','tracked_pairs',sep='\t')
for r in rows:
    key=r['key']
    if sys.argv[1:] and key not in sys.argv[1:]:continue
    folders=[base/'frames'/key,base.parent/'freight/frames'/key]
    p=next((f for f in folders if f.is_dir()),None)
    if p is None:continue
    def decode(q):
        raw=cv2.imread(str(p/f'{q:03d}.png'),cv2.IMREAD_GRAYSCALE)
        assert raw.shape==(2160,3840)
        return cv2.resize(raw,(640,360),interpolation=cv2.INTER_AREA)
    frames=[decode(i) for i,_ in samples(key)]
    moves=np.array([flow(a,b) for a,b in zip(frames,frames[1:])])
    m=np.nanmedian(moves)
    print(r['beat'],key,'%.2f'%m,prev[key]['median_px'],sum(moves>0),sum(np.isfinite(moves)),sep='\t',flush=True)
    assert m>0,key
