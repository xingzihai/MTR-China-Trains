# SPDX-License-Identifier: AGPL-3.0-only
"""Use the global DISCO edit clock for each native run_b shot.

Only filenames use integer output indices. Cameras and animators receive the
original continuous clock in scene units. The original master is never read.
"""
from pathlib import Path
from functools import lru_cache
import csv
import retime

with Path(__file__).with_name("shots.tsv").open(encoding="utf-8-sig") as f:
    _rows = {r["key"]: int(r["start_frame"]) for r in csv.DictReader(f, delimiter="\t")}
assert len(_rows) == 170

@lru_cache(None)
def shot(key):
    start = _rows[key]
    seq = tuple((i, float(t-start)) for i,t in retime.samples(start, start+24))
    assert len(seq)==retime.frame(start+24)-retime.frame(start)
    assert seq and all(j==i and 0. <= t < 24. for j,(i,t) in enumerate(seq)), (key, seq)
    assert all(a<b for (_,a),(_,b) in zip(seq,seq[1:])), key
    return seq

def offset(key, scene):
    return retime.frame(_rows[key]) - retime.frame(3648) if scene=="race" else 0

def chase(fleet, scene):
    """The 700T adds one vehicle to the first camera rig, not the second."""
    a,b,origin=(0,4,3648) if scene=='race' else (3,20,3672)
    for idx in range(a,b):
        key = fleet[idx]
        assert _rows[key]==origin+idx*24
        for j,local in shot(key):
            yield j+offset(key,scene), idx*24+local, key
