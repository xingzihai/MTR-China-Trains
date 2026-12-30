"""Immutable 170-beat cut. Every picture is a newly rendered UHD PNG.
The old/ prefix selects scene *programs*, never encoded video.
"""
from pathlib import Path
import os,csv,json,hashlib,math
from bisect import bisect_right

base=Path(os.environ['MTR_ROOT']).resolve()
work=Path(__file__).resolve().parent
prev=Path(os.environ.get('MTR_MASTER',base/'input/MTR-China-Trains-170-Native-4K60-DV-HDR10-ALAC.mp4')).resolve()
edit=base/'MTR-China-Trains/film/edit'
rows=list(csv.DictReader((edit/'170.tsv').open(),delimiter='\t'))
before=list(csv.DictReader((work/'old/shots.tsv').open(),delimiter='\t'))
starts=[int(s[6:]) for s in (edit/'170.ffmetadata').read_text().splitlines() if s.startswith('START=')]+[4656]
model=os.getenv('MTR_MODEL','precision')
sets={'intro':(0,96),'pixel':(744,840),'yard':(1272,1656),'station':(1680,1872),'cab':(1872,2064),'nx70':(2952,2976),'x70':(3048,3072),'fly':(4152,4272),'end':(4272,4656)}
# Measured CQP choices, in chapter order, from v1.2.1 gops.tsv. Never read
# gops.tsv at runtime: join.py replaces it with the new measurements.
chapter_qps=(
 (18,)*4, (21,)+(22,)*5+(21,)*4, (19,)*4+(25,)*5+(19,)*8,
 (18,)*4, (18,)*8, (19,)*10, (20,)*16, (17,)+(18,)*8,
 (19,)*8, (20,)*11, (19,)*10, (19,)*8, (19,)*8+(18,19,19,19,18),
 (19,)*9, (19,)*4, (18,)*7, (19,)*4, (17,)*8, (28,)*5,
 (28,)+(18,)*7, (19,)*5, (19,)*16)
# Extra detail where the previous reference left plenty of bitrate budget.
offsets=(1,0,0,1,3,0,1,1,3,1,0,0,2,3,3,2,0,3,0,1,2,1)
qps=tuple(q-off for band,off in zip(chapter_qps,offsets) for q in band)
gops=range(0,4656,24)
def chapter(n):
 return bisect_right(starts,n)-1
def special(n):
 for key,(first,last) in sets.items():
  if first<=n<last:return key
def scene(n):
 return special(n) or before[(n-96)//24]['source'].split('/')[0]
def folder(n):
 k=special(n)
 if k in ('intro','end'):return Path(k,'frames'),n-sets[k][0]
 if k=='fly':return Path('fly/frames/smt'),n-sets[k][0]
 i,q=divmod(n-96,24)
 if k is None:return Path('old',before[i]['source']),q+int(rows[i]['plate_in'] or '0')
 return Path('containers' if k in ('nx70','x70') else k,'frames',rows[i]['key']),q
def path(n):
 d,q=folder(n);return d/f'{q:03d}.png'
def card(n):
 if 96<=n<4224:
  i=min(170,(n-96)//24+1)
  return Path('cards','words',('split' if 1728<=n<1860 else 'full')+'%03d.png'%i)
def inputs(n):
 pictures=[path(i) for i in range(n,n+24)]
 return pictures+list(dict.fromkeys(p for i in range(n,n+24) if (p:=card(i))))
def stamps(n):
 result={}
 for p in inputs(n):
  st=p.stat()
  result[str(p)]=[st.st_size,st.st_mtime_ns]
 return result
def clip(n):
 return Path(f'work/{n:04d}.hevc')
def write(dst,data):
 temp=dst.with_suffix(dst.suffix+'.tmp')
 temp.write_bytes(data)
 temp.replace(dst)
def digest(raw):return hashlib.sha256(raw).hexdigest()
recipe='native-emblems-1/'+digest((work/'fusion.glsl').read_bytes())
def checkpoint(n,verify=True):
 """Accept a complete 24-frame encode, even after approved removal of the PNGs."""
 p=clip(n)
 m=json.loads(p.with_suffix('.json').read_text())
 if m.get('recipe')!=recipe or m.get('model')!=model:raise ValueError(f'Old metadata at {n}')
 if m['scene']!=scene(n) or m['chapter']!=chapter(n) or not (1<=m['qp']<=51):raise ValueError(n)
 if not (len(m['records'])==len(m['mbits'])==24 and all(x>0 for x in m['mbits'])):raise ValueError(n)
 for frame,r in enumerate(m['records'],n):
  if not (len(r)==5 and r[0]==frame and all(map(math.isfinite,r)) and 0<=r[1]<=r[2]<=1):raise ValueError(frame)
 if list(m['inputs'])!=list(map(str,inputs(n))):raise ValueError(f'Input map changed at {n}')
 for name,stamp in m['inputs'].items():
  try:st=Path(name).stat()
  except FileNotFoundError:continue
  if stamp!=[st.st_size,st.st_mtime_ns]:raise ValueError(f'Input changed: {name}')
 if p.stat().st_size!=m['bytes'] or (verify and digest(p.read_bytes())!=m['sha256']):
  raise ValueError(f'Bad HEVC: {p}')
 return m
assert len(starts)==23 and len(chapter_qps)==22 and starts[0]==0
assert all((b-a)==24*len(q) for a,b,q in zip(starts,starts[1:],chapter_qps))
assert len(rows)==len(before)==170 and len(qps)==len(gops)==194
for i,r in enumerate(rows):
 n=96+i*24
 assert before[i]['key']==r['key'] and n==int(r['start_frame'])==int(before[i]['start_frame'])
 assert (before[i]['render']=='scaled')==bool(special(n))
assert sum(b-a for a,b in sets.values())==1512
assert len({path(n) for n in range(4656)})==4656
