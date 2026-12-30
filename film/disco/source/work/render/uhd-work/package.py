"""Per-shot CM v4.0 metadata and single-layer Profile 8.1 MP4 assembly.
Metadata analysed from the uncompressed floating-point PQ output of fusion.glsl.
Master display is the BT.2020 / D65 1000-nit target, not a display calibration.
"""
import os,subprocess as sp,struct,json,math,sys,wave,hashlib
from pathlib import Path
import numpy as np
from rate import packets
from retime import frame,bounds
from layout import starts,model,recipe,checkpoint,gops,total
os.chdir(Path(__file__).resolve().parent)
root=Path(os.environ['MTR_ROOT'])
out=Path(os.getenv('MTR_OUTPUT',root/'Promo/Prism/UHD/DISCO-4K')).resolve()
title='普通MTR｜MTR 中国列车追加包 · 170 款完整版'
filename=out/'MTR-China-Trains-170-DISCO-4K60-DV-HDR10-ALAC.mp4'
dovi=Path('dv/dovi_tool').resolve()
soundtrack=Path('audio/disco.m4a').resolve()
pcm_id='a9e350b45f2f036f83d99e7b252044022ce63a0f666c67de1be3b1704de1dcb8'
def sha(data):
 return hashlib.sha256(data).hexdigest()

def mix_data():
 """Read the approved 48 kHz, 24-bit master with no rate or gain changes."""
 src=Path(os.environ['MTR_MIX']).resolve(strict=True)
 with wave.open(str(src),'rb') as w:
  assert (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())==(2,3,48000,total*800)
  raw=w.readframes(w.getnframes())
 assert sha(raw)==pcm_id, 'Mix must match the approved full-length edit'
 return src,raw

def verify_pcm(path,frames):
 _,raw=mix_data()
 decoded=sp.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-threads','1','-i',path,
                          '-map','0:a:0','-c:a','pcm_s24le','-f','s24le','-'])
 assert 0<frames<=total and decoded==raw[:frames*800*6], 'Decoded ALAC differs from the approved WAV'
 return sha(decoded)

def encode_soundtrack(path,frames):
 src,_=mix_data()
 path.parent.mkdir(parents=True,exist_ok=True)
 tmp=path.with_suffix('.partial.m4a')
 cmd=['ffmpeg','-v','error','-nostdin','-xerror','-y','-threads','1','-i',src,'-map','0:a:0']
 if frames!=total:cmd+=['-af',f'atrim=end_sample={800*frames}']
 cmd+=['-c:a','alac','-sample_fmt','s32p','-bits_per_raw_sample','24','-threads','1',
       '-movie_timescale','60000','-map_metadata','-1',tmp]
 sp.run(cmd,check=True)
 pcm_hash=verify_pcm(tmp,frames)
 tmp.replace(path)
 print('Verified ALAC 48 kHz / 24-bit stereo',800*frames,'samples per channel, PCM SHA-256',pcm_hash,flush=True)

def shot_splits(trial):
 # Match the retimed opening cuts, 170 vehicle entrances, ending and title.
 # The credit begins at frame 4484 on the old 24-frame grid, inside GOP 186.
 assert list(gops)==bounds[:-1] and total==bounds[-1]
 mark=frame(4484)
 points=[0,gops[1],gops[4]] if trial else [0,gops[1],*gops[4:174],gops[178],mark,total]
 assert len(points)==(3 if trial else 175) and all(a<b for a,b in zip(points,points[1:]))
 assert points[-1]==(starts[1] if trial else total)
 return points

def chapter_file():
 p=Path(os.environ['MTR_CHAPTERS']).resolve(strict=True)
 fields=p.read_text(encoding='utf-8-sig').splitlines()
 assert fields.count('TIMEBASE=1/60')==22 and len([s for s in fields if s.startswith('title=') and s[6:]])==22
 assert [int(s[6:]) for s in fields if s.startswith('START=')]==list(starts[:-1])
 assert [int(s[4:]) for s in fields if s.startswith('END=')]==list(starts[1:])
 return p

def nits(x):
 p=x**(32./2523.)
 return 1.e4*(max(p-.8359375,0.)/(18.8515625-18.6875*p))**(16384./2610.)
def sei(cll,fall):
 # ST 2086 (G,B,R,white point,mastering interval) and CTA-861.3
 data=bytes([137,24])+struct.pack('>8H2I',8500,39850,6550,2300,35400,14600,15635,16450,10000000,1)
 data+=bytes([144,4])+struct.pack('>HH',cll,fall)+b'\x80'
 rbsp=bytearray(b'\x00\x00\x00\x01\x4e\x01')
 for v in data:
  if v<=3 and rbsp[-2:]==b'\x00\x00':rbsp.append(3)
  rbsp.append(v)
 return rbsp
def inject(stream,output,seiunit):
 # Every closed GOP begins with one IDR picture, regardless of its length.
 data=stream.read_bytes()
 prefix=b'\x00\x00\x01\x26\x01'
 def escaped(i):return i-1 if data[i-1]==0 else i
 i=0; last=0; count=0
 while (i:=data.find(prefix,i))>=0:
  pos=escaped(i)
  output.write(memoryview(data)[last:pos]);output.write(seiunit)
  last=pos;i+=5;count+=1
 output.write(memoryview(data)[last:])
 return count
def config(records,splits):
 a=np.array(records,dtype='d')
 assert np.all(a[:,0]==np.arange(len(a))) and np.isfinite(a).all()
 cll=math.ceil(nits(max(a[:,2])))
 fall=math.ceil(max(a[:,4]))
 assert 0<fall<cll<=1000
 obj=json.loads(Path('dv/sample-2020.json').read_text())
 obj['level6'].update(max_content_light_level=cll,max_frame_average_light_level=fall)
 obj['shots']=[]
 for l,r in zip(splits,splits[1:]):
  shot=a[l:r,:];assert len(shot)>0
  # Bounds for CM 4.0. Average over pixels and frames in PQ space.
  low=min(12,math.floor(4095*min(shot[:,1])))
  high=max(2081,math.ceil(4095*max(shot[:,2])))
  av=max(1229,min(high-1,round(4095*shot[:,3].mean())))
  obj['shots'].append(dict(start=l,duration=r-l,metadata_blocks=[dict(Level1=dict(min_pq=low,max_pq=high,avg_pq=av))]))
 return obj,cll,fall
def run(trial=False,replace=False):
 splits=shot_splits(trial)
 chap=chapter_file()
 if trial:
  streams=[Path('bands/00.hevc')]
  first=chap.read_text(encoding='utf-8-sig').split('[CHAPTER]')[1]
  chap=Path('qa.ffmetadata')
  chap.write_text(';FFMETADATA1\n[CHAPTER]'+first)
  audio=Path('qa.m4a')
  dest=Path('qa.mp4')
  stem='qa'
 else:
  streams=[Path(f'bands/{n:02d}.hevc') for n in range(len(starts)-1)]
  audio=soundtrack
  out.mkdir(parents=True,exist_ok=True)
  dest=filename
  if dest.exists() and not replace:raise FileExistsError(f'Use --replace to update {dest}')
  stem='final'
 # Refuse archived measurements or stale bands after any GOP retune.
 records=[]
 for j,p in enumerate(streams):
  m=json.loads(p.with_suffix('.json').read_text())
  a,b=starts[j:j+2]
  assert (m.get('model'),m.get('recipe'),m['start'],m['end'])==(model,recipe,a,b),f'Run join.py first: {p}'
  status=[checkpoint(n,verify=False) for n in gops if a<=n<b]
  assert m['sources']==[s['sha256'] for s in status],f'Stale GOPs: rerun join.py for {p}'
  assert m['records']==[r for s in status for r in s['records']],p
  records.extend(m['records'])
 assert len(records)==splits[-1]
 encode_soundtrack(audio,len(records))
 obj,cll,fall=config(records,splits)
 conf=Path(stem+'.json');conf.write_text(json.dumps(obj,indent=2))
 rpu=Path(stem+'.rpu');hevc=Path(stem+'.hevc');dvfile=Path(stem+'.dv.hevc')
 print('RPU',len(obj['shots']),'shots, MaxCLL',cll,'MaxFALL',fall,flush=True)
 sp.run([dovi,'generate','-j',conf,'-o',rpu],check=True)
 with hevc.open('wb') as f:
  keys=sum(inject(p,f,sei(cll,fall)) for p in streams)
 assert keys==sum(n<splits[-1] for n in gops),(keys,len(records))
 sp.run([dovi,'inject-rpu','-i',hevc,'-r',rpu,'-o',dvfile],check=True)
 rates=np.array(packets(dvfile),dtype='d')*8.e-6
 assert len(rates)==len(records),(len(rates),len(records))
 sec=np.convolve(rates,np.ones(60),mode='valid')
 print('Video Mbps',60*rates.mean(),'peak 1s',sec.max(),'starting',sec.argmax(),flush=True)
 assert sec.max()<129.95,'Retune the peak window and rerun join.py and package.py'
 level=9
 sp.run([sys.executable,'mux/mux.py',dvfile,audio,chap,dest,'--max-cll',str(cll),'--max-fall',str(fall),'--level',str(level),'--title',title,'--artist','xingzihai']+(['--replace'] if trial or replace else []),check=True)
 verify_pcm(dest,len(records))
 probe=Path(stem+'.recovered.rpu')
 ff=sp.Popen(['ffmpeg','-nostdin','-v','error','-i',dest,'-map','0:v:0','-c','copy','-bsf:v','hevc_mp4toannexb','-f','hevc','-'],stdout=sp.PIPE)
 sp.run([dovi,'extract-rpu','-i','-','-o',probe],stdin=ff.stdout,check=True)
 assert ff.wait()==0
 # Annex B permits trailing_zero_8bits. Compare the 0x19...0x80 payloads.
 import re
 def payloads(name):
  data=re.split(b'\x00\x00\x00?\x01',name.read_bytes())[1:]
  assert len(data)==len(records)
  return [z.rstrip(b'\0') for z in data]
 assert payloads(rpu)==payloads(probe),'RPU round trip did not match'
 sp.run([dovi,'info','-i',probe,'-s'],check=True)
 print('RPU round-trip verified',dest)
if __name__=='__main__':run('--trial' in sys.argv,'--replace' in sys.argv)
