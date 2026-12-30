"""Frame-accurate assembly plan. Reuse only native intra-periods of the first UHD release."""
from pathlib import Path
import os,csv,json
base=Path(os.environ['MTR_ROOT'])
work=Path(__file__).resolve().parent
# The release master contains the same 3,144 picture payloads and ALAC packets.
prev=Path(os.environ.get('MTR_MASTER',base/'input/MTR-China-Trains-170-Native-4K60-DV-HDR10-ALAC.mp4')).resolve()
edit=base/'MTR-China-Trains/film/edit'
rows=list(csv.DictReader((edit/'170.tsv').open(),delimiter='\t'))
before=list(csv.DictReader((work/'old/shots.tsv').open(),delimiter='\t'))
starts=[int(s[6:]) for s in (edit/'170.ffmetadata').read_text().splitlines() if s.startswith('START=')]+[4656]
sets={'intro':(0,96,0,18),'pixel':(744,840,3,18),'yard':(1272,1656,6,20),'station':(1680,1872,7,18),'cab':(1872,2064,8,19),'nx70':(2952,2976,12,18),'x70':(3048,3072,12,18),'fly':(4152,4272,20,19),'end':(4272,4656,21,19)}
def scene(n):
 for key,(first,last,chap,q) in sets.items():
  if first<=n<last:return key
def folder(n):
 k=scene(n); start,end,_,_=sets[k]
 if k in ('intro','end'):return Path(k,'frames'),n-start
 if k=='fly':return Path('fly/frames/smt'),n-start
 label=rows[(n-96)//24]['key']
 return Path('containers' if k in ('nx70','x70') else k,'frames',label),(n-96)%24
def path(n):
 d,q=folder(n);return d/f'{q:03d}.png'
def card(n):
 if 96<=n<4224:
  i=min(170,(n-96)//24+1)
  return Path('cards','words',('split' if 1728<=n<1860 else 'full')+'%03d.png'%i)
for n,r in enumerate(rows):
 assert before[n]['key']==r['key'] and (before[n]['render']=='scaled')==bool(scene(int(r['start_frame'])))
assert sum(b-a for a,b,_,_ in sets.values())==1512
