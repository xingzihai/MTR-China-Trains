"""Check each new opening, then prove that the remaining video packets match the approved voice cuts."""
import av,numpy as np,hashlib
from journey import C,D,instrumental,sp,json,cards
from theme import meter,loud
def packets(path,n,new):
 with av.open(str(path)) as f:
  v=f.streams.video[0];a=f.streams.audio[0]
  assert v.average_rate==60 and v.frames==n and v.width==1920 and v.height==1080 and v.colorspace==1
  assert a.sample_rate==48000 and a.channels==2 and int(a.duration*a.time_base*48000)==n*800
  assert a.start_time==v.start_time==0
  if new: assert "曼波" not in f.metadata.get('comment','')
  head=hashlib.sha256();rest=hashlib.sha256();pts=[]
  for pack in f.demux(v):
   if pack.pts is None:continue
   t=pack.pts*pack.time_base*60
   pts.append(t)
   (head if t<96 else rest).update(bytes(pack))
  assert sorted(pts)==list(range(n))
 return head.digest(),rest.digest()
for path,n in ((C,1728),(D,4272)):
 new=instrumental(path)
 assert new.exists()
 fo,ro=packets(path,n,False)
 fn,rn=packets(new,n,True)
 assert fo!=fn and ro==rn
 with av.open(str(new)) as f:
  v=f.streams.video[0];v.thread_count=2
  for j,p in enumerate(f.decode(video=0)):
   assert p.time_base*p.pts*60==j
   if j>=96:break
   y=np.frombuffer(p.planes[0],dtype=np.uint8)[:p.planes[0].line_size*p.height:17]
   assert 13<y.mean()<238 and y.std()>2
  assert j==96
 meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_chapters','-of','json',str(new)]))
 assert [float(c['start_time']) for c in meta['chapters']]==[i/60 for i,_ in cards(path==D)[:-1]]
 w=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(new),'-vn','-ac','2','-ar','48000','-f','f32le','-']),dtype='f4').reshape(-1,2)[:n*800]
 assert w.shape==(n*800,2)
 print(new.name,n,'timestamps correct. First 96 frames decoded, remaining H.264 packets match voice cut.',flush=True)
 assert max(abs(meter(w)))<16
 print('LUFS / dBTP',loud(new),flush=True)
