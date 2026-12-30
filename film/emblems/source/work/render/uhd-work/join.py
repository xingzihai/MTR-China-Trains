"""Assemble the newly encoded closed GOPs, then compare each VCL after muxing."""
from layout import (Path,work,starts,checkpoint,clip,digest,write,scene,rows,
                    model,recipe,gops,prev)
import av,os,sys,json,io,struct
os.chdir(work)

def join(trial=False):
 # Validate all requested checkpoints before replacing any band output.
 # For --trial use only the opening, leaving full-film audit tables alone.
 ends=starts[:2] if trial else starts
 status={n:checkpoint(n,verify=False) for n in gops if n<ends[-1]}
 Path('bands').mkdir(exist_ok=True)
 traces=[]
 for j,(a,b) in enumerate(zip(ends,ends[1:])):
  log=[];interval=[];src=[]
  target=Path(f'bands/{j:02d}.hevc')
  tmp=target.with_suffix('.partial.hevc')
  with tmp.open('wb') as f:
   for n in range(a,b,24):
    m=status[n]
    raw=clip(n).read_bytes()
    if digest(raw)!=m['sha256']:raise ValueError(f'Corrupt checkpoint at {n}')
    src.append(m['sha256'])
    if raw.startswith(b'\0\0\1\x40'):raw=b'\0'+raw
    assert raw.startswith(b'\0\0\0\1\x40'),(n,raw[:5])
    f.write(raw)
    log.extend(m['records'])
    interval.append([n,scene(n),m['qp']])
    traces.append((n,j,scene(n),m['qp'],len(raw),digest(raw)))
  assert len(log)==b-a
  info=dict(recipe=recipe,model=model,start=a,end=b,gops=interval,records=log,sources=src)
  tmp.replace(target)
  write(target.with_suffix('.json'),json.dumps(info).encode())
 if trial:
  assert len(traces)==4
  print('Opening only: 96 native frames staged for package.py --trial')
  return
 assert len(traces)==194
 table=io.StringIO()
 print('start_frame','chapter_index','renderer','qp','bytes','sha256',sep='\t',file=table)
 for r in traces:print(*r,sep='\t',file=table)
 write(Path('gops.tsv'),table.getvalue().encode())
 table=io.StringIO()
 print('beat','key','label','speed','rank','start_frame','width','height','model','renderer','action',sep='\t',file=table)
 for r in rows:
  n=int(r['start_frame'])
  print(*(r[key] for key in ['beat','key','label','speed_kmh','rank','start_frame']),
        3840,2160,model,scene(n),'new render',sep='\t',file=table)
 write(Path('shots.tsv'),table.getvalue().encode())
 print('Native UHD',len(traces)*24,'frames, 170 shots, all newly rendered, 22 chapters')

def annex_vcl(data):
 # Annex B permits either 3- or 4-byte start codes and trailing_zero_8bits.
 pos=data.find(b'\0\0\1')
 assert pos>=0
 while pos>=0:
  start=pos+3
  pos=data.find(b'\0\0\1',start)
  if ((data[start]>>1)&63)<=31:
   yield data[start:len(data) if pos<0 else pos].rstrip(b'\0')

def mp4_vcl(data):
 i=0
 while i<len(data):
  length=struct.unpack_from('>I',data,i)[0];i+=4
  assert length>=2 and i+length<=len(data)
  if ((data[i]>>1)&63)<=31:yield data[i:i+length].rstrip(b'\0')
  i+=length

def frames():
 for n in gops:
  m=checkpoint(n,verify=False)
  raw=clip(n).read_bytes()
  assert digest(raw)==m['sha256'],n
  slices=list(annex_vcl(raw))
  assert len(slices)==24,n
  yield from slices

def audio_packets(p):
 with av.open(str(p)) as mp:
  assert mp.streams.audio[0].codec_context.name=='alac'
  return [digest(bytes(pkt)) for pkt in mp.demux(audio=0) if pkt.size]

def validate():
 from package import filename
 count=0;expected=frames()
 with av.open(str(filename)) as mp:
  for p in mp.demux(video=0):
   if not p.size:continue
   n=count;count+=1
   assert n==p.pts*p.time_base*60 and p.is_keyframe==(n%24==0),n
   vcl=list(mp4_vcl(bytes(p)))
   assert len(vcl)==1 and next(expected)==vcl[0],f'VCL mismatch at frame {n}'
 assert count==4656 and next(expected,None) is None
 source=audio_packets(Path('audio/170.m4a'))
 assert len(source)==910 and source==audio_packets(filename)
 if prev.is_file():assert source==audio_packets(prev)
 print('Verified all 4656 pictures against the newly encoded VCL payloads and 910 unchanged ALAC packets')
if __name__=='__main__':
 if 'verify' in sys.argv:validate()
 else:join('--trial' in sys.argv)
