"""Verify delivered streams, coverage, graphics alignment, audio contrast and continuity."""
from sheets import Plates
from master import *
import hashlib,numpy as np,av,soundfile as sf, re
from scipy import signal as sg
from legato.continuity import dips
def fingerprint(path):
 with av.open(str(path)) as media:
  stream=media.streams.audio[0]
  dig=hashlib.sha256()
  for pack in media.demux(stream):
   if pack.pts is None:continue
   dig.update(str((pack.pts,pack.dts,pack.duration,pack.size)).encode())
   dig.update(bytes(pack))
  return dig.hexdigest()
def check(ver):
 expected=chapters(ver);N=expected[-1][0]
 for voice in (False,True):
  path=title(ver,voice)
  print(path.name,flush=True)
  audit(path,N)
  sha=fingerprint(path)
  assert sha==fingerprint(track(ver,voice)),sha
  print('AAC frames + timestamps match',track(ver,voice).name,sha,flush=True)
  doc=json.loads(sp.check_output(['ffprobe','-v','error','-show_chapters','-of','json',path]))
  assert [float(x['start_time']) for x in doc['chapters']]==[i/60 for i,t in expected[:-1]]
  with av.open(str(path)) as movie:
   v=movie.streams.video[0];a=movie.streams.audio[0]
   assert v.start_time==0 and a.start_time==0 and a.sample_rate==48000 and a.channels==2
   assert int(a.duration*a.time_base*48000)==N*800
   pts=[];ak=[];body=hashlib.sha256();intro=hashlib.sha256()
   for q in movie.demux(v,a):
    if q.pts is None:continue
    if q.stream==a:ak.append(q.pts);continue
    t=q.pts*q.time_base*60
    pts.append(t);(intro if t<96 else body).update(bytes(q))
   assert sorted(pts)==list(range(N)) and set(np.diff(ak))=={1024}
   if voice:assert sig==body.digest() and begin!=intro.digest()
   else:sig=body.digest();begin=intro.digest()
  with av.open(str(path)) as movie:
   v=movie.streams.video[0];v.thread_count=3;v.thread_type='AUTO'
   prev=None;mind=255;gains=[]
   if not voice:plates=Plates(ver)
   for i,f in enumerate(movie.decode(video=0)):
    assert f.pts*f.time_base*60==i
    y=np.frombuffer(f.planes[0],dtype=np.uint8,count=f.planes[0].line_size*f.height).reshape(1080,-1)
    sample=y[::16,:1920:16].astype('i2')
    assert 14<sample.mean()<238 and sample.std()>2,(i,sample.mean(),sample.std())
    if prev is not None:mind=min(mind,np.abs(prev-sample).mean())
    prev=sample
    if i>=96 and i<96+len(keys[ver])*24 and (i-96)%24 in [0,11,23]:
     if not voice and (i-96)%24==11:plates.add(f,(i-96)//24+1)
     gains.append(y[800:886,310:744].copy())
    if voice and i==96:break
   assert i== (96 if voice else N-1) and mind>.15
   print('decoded',i+1,'minimum luma step',round(mind,3),'post-title stream matches' if voice else 'all frames','chapters',len(expected)-1)
   if not voice:
    plates.save()
    counts=[];lowest=1e9;incorrect=[]
    for n,k in enumerate(keys[ver]):
     if ver=='all' and 45<=n<77:continue
     lab=np.frombuffer(station(ver,k),dtype='u1').reshape(H,W,4)
     assert lab[:,:,3].max()>200
     mask=(lab[:,:,3]>231)&(lab[:,:,0]>238)
     score=min(q[mask].mean() for q in gains[n*3:n*3+3])
     counts.append(score)
     if score<184:incorrect.append((n,k,round(score,1)))
    print('station marks checked',len(counts),'lowest Y',round(min(counts),2),'flags',incorrect,flush=True)
  pcm=cache/(path.stem+'-check.wav')
  sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',path,'-vn','-map','0:a:0','-c:a','pcm_f32le','-af',f'atrim=end_sample={N*800}',pcm],check=True)
  x,rate=sf.read(pcm,dtype='float32');assert x.shape==(N*800,2)
  z=sg.sosfilt(sg.butter(2,[1500,14320],fs=48000,btype='bandpass',output='sos').astype('f'),x.mean(axis=1))
  energy=np.mean(z.reshape(-1,48)**2,axis=1)
  vals=[np.argmax(energy[t-30:t+31])-30 for t in range(1600,1600+400*len(keys[ver]),400)]
  print('onsets',len(vals),'max absolute offset ms',max(abs(np.array(vals))),'median',np.median(vals))
  dips(pcm,62.4 if ver=='all' else 20.)
  result=sp.run(['ffmpeg','-hide_banner','-nostats','-i',pcm,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,check=True)
  s=result.stderr.rsplit('Summary:',1)[1]
  l,tp=[float(re.search(t+r'\s*([-\d.]+)',s)[1]) for t in ('I:','Peak:')]
  print(l,'LUFS',tp,'dBTP',flush=True)
  assert -15.6<l<-14 and tp<-.7
if __name__=='__main__':
 for ver in (sys.argv[1:] or ['short','all']):check(ver)
