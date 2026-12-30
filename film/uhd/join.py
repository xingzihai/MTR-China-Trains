"""Combine native HEVC intra periods and measured PQ statistics, keeping the timeline immutable."""
from layout import *
import numpy as np,struct,hashlib,shutil
import av
os.chdir(work)
def positions():
 for n in range(0,4656,24):
  if scene(n):yield n,Path('work/%04d.hevc'%n)
  else:yield n,Path('base/%04d.hevc'%n)
def join():
 traces=[]
 for j in range(22):
  a,b=starts[j:j+2]
  original=json.loads(Path('old/records/bands/%02d.json'%j).read_text())
  assert original['start']==a and original['end']==b
  log=[];interval=[]
  with Path(f'bands/{j:02d}.hevc').open('wb') as f:
   for n,p in positions():
    if not a<=n<b:continue
    raw=p.read_bytes()
    if raw[:4]==bytes([0,0,1,64]):raw=bytes([0])+raw
    assert raw[:5]==bytes([0,0,0,1,64]),(n,raw[:5])
    f.write(raw)
    if scene(n):
     m=json.loads(p.with_suffix('.json').read_text()); rec=m['records']
     assert m['scene']==scene(n)
     method=m['scene'];qp=m['qp']
    else:
     rec=original['records'][n-a:n+24-a];method='previous UHD'
     qp=original['qp']
     if 'change' in original:
      left,right,changed=original['change']
      if left<=n<right:qp=changed
    assert [a[0] for a in rec]==list(range(n,n+24))
    log+=rec
    interval.append([n,method,qp])
    traces.append((n,j,method,qp,len(raw),hashlib.sha256(raw).hexdigest()))
  assert len(log)==b-a
  Path(f'bands/{j:02d}.json').write_text(json.dumps(dict(start=a,end=b,gops=interval,records=log)))
 with open('gops.tsv','w') as f:
  print('start_frame','chapter_index','renderer','qp','bytes','sha256',sep='\t',file=f)
  for r in traces:print(*r,sep='\t',file=f)
 assert len(traces)==194 and sum(r[2]=='previous UHD' for r in traces)==131
 with open('shots.tsv','w') as f:
  print('beat','key','label','speed','rank','start_frame','width','height','model','renderer','action',sep='\t',file=f)
  for r,old in zip(rows,before):
   n=int(r['start_frame'])
   print(*(r[key] for key in ['beat','key','label','speed_kmh','rank','start_frame']),3840,2160,'v1.2.0',scene(n) or old['source'].split('/')[0],'new render' if scene(n) else 'native bitstream copy',sep='\t',file=f)
 print('Native UHD',len(traces)*24,'frames, 170 shots, 131 unchanged + 39 new + opening/hold/closing')
def validate():
 from reuse import units
 from package import filename
 old=json.loads(Path('base/hashes.json').read_text())
 count=0
 with av.open(str(filename)) as mp:
  for p in mp.demux(video=0):
   if not p.size:continue
   n=count;count+=1
   assert n==round(p.pts*p.time_base*60)
   vcl=[b for t,b in units(bytes(p)) if t<=31]
   assert len(vcl)==1
   if not scene(n):assert hashlib.sha256(vcl[0]).hexdigest()==old[str(n)],n
 assert count==4656
 def packets(p):
  with av.open(str(p)) as mp:
   return [hashlib.sha256(bytes(pkt)).digest() for pkt in mp.demux(audio=0) if pkt.size]
 prev_audio=packets(prev);assert prev_audio==packets(filename) and len(prev_audio)==910
 print('Verified all 3144 carried-over native pictures and 910 ALAC packets byte-for-byte')
if __name__=='__main__':
 import sys
 if 'verify' in sys.argv:validate()
 else:join()
