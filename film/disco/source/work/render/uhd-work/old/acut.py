"""Sampling grid for the model-specific UHD plates. Output starts at zero per key."""
from pathlib import Path
from functools import lru_cache
import csv,retime
with Path(__file__).with_name('shots.tsv').open() as f:
    start={r['key']:int(r['start_frame']) for r in csv.DictReader(f,delimiter='\t')}
@lru_cache(None)
def samples(key):
    lo=start[key]
    result=tuple((i,float(q-lo)) for i,q in retime.samples(lo,lo+24))
    assert len(result)==retime.frame(lo+24)-retime.frame(lo)
    assert all(i==j and 0<=q<24 for j,(i,q) in enumerate(result)),key
    return result
