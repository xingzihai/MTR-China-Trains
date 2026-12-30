"""Project clock for a fresh 60 Hz render. No source video or duplicate-frame mapping."""
from pathlib import Path
from bisect import bisect_right
from functools import lru_cache
import json
home=Path(__file__).resolve().parent
bounds=json.loads((home/'节拍帧.json').read_text())
anchors=json.loads((home/'变速锚点.json').read_text())
xs,ys=zip(*anchors)
assert len(anchors)==198 and bounds[-1]==7004 and len(bounds)==195 and bounds==[y for x,y in anchors if x%24==0]
assert [i for i in xs if i%24]==[4139,4143,4146]
def project(x,a,b):
 assert a[0]<=x<=a[-1],x
 i=min(len(a)-2,bisect_right(a,x)-1)
 return b[i]+(x-a[i])*(b[i+1]-b[i])/(a[i+1]-a[i])
@lru_cache(None)
def frame(n):
 return round(project(n,xs,ys))
@lru_cache(None)
def clock(n):
 return project(n,ys,xs)
def samples(start,end):
 first=frame(start)
 return [(n-first, clock(n)) for n in range(first,frame(end))]
assert all(clock(y)==x and frame(x)==y for x,y in anchors)
