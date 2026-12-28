"""Read back the actual review encodes, including every presentation timestamp."""
import hashlib,json,sys,os
from deliver import *
from journey import D,cards
import av,numpy as np
from theme import meter,loud
def read(path):
 N=4272 if path==D else 1728; samples=N*800
 with av.open(str(path)) as f:
  v=f.streams.video[0];a=f.streams.audio[0]
  assert v.average_rate==60 and v.frames==N and v.width==1920 and v.height==1080 and v.colorspace==1
  assert a.sample_rate==48000 and a.channels==2 and int(a.duration*a.time_base*48000)==samples
  assert v.start_time==a.start_time==0
  v.thread_count=3;v.thread_type='AUTO'
  ah=hashlib.sha256();vh=hashlib.sha256()
  k=0;prev=None;mins=100
  pts=[]
  for packet in f.demux(v,a):
   if packet.pts is None:continue
   if packet.stream==a:ah.update(bytes(packet))
   else:
    vh.update(bytes(packet))
    pts.append(packet.pts*packet.time_base*60)
  assert sorted(pts)==list(range(N))
 if path in [C,D]:
  with av.open(str(path)) as f:
   v=f.streams.video[0];v.thread_count=3;v.thread_type='AUTO'
   for frame in f.decode(video=0):
    assert frame.time_base*frame.pts*60==k
    p=frame.planes[0]
    y=np.frombuffer(p,dtype=np.uint8,count=p.line_size*p.height).reshape(p.height,-1)[::16,:1920:16].astype('i2')
    assert 13<y.mean()<238 and y.std()>2,(k,y.mean(),y.std())
    if prev is not None:mins=min(mins,np.abs(y-prev).mean())
    prev=y;k+=1
  print(path.name,'verified presentation frames',k,'minimum mean luma change %.3f'%mins)
  assert k==N and mins>.15
 meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_chapters','-of','json',str(path)]))
 stamps=[float(c['start_time']) for c in meta['chapters']]
 assert stamps==[i/60 for i,_ in cards(path==D)[:-1]],stamps
 w=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ac','2','-ar','48000','-f','f32le','-']),dtype='f4').reshape(-1,2)[:samples]
 assert w.shape==(samples,2)
 print(path.name,len(pts),'PTS /',len(stamps),'chapters',flush=True)
 delta=meter(w)
 assert max(abs(delta))<16
 print('integrated LUFS, true peak dBTP',loud(path),flush=True)
 return vh.digest(),ah.digest()
if 'D' in sys.argv:
 read(D);sys.exit(0)
v1,a1=read(A)
v2,a2=read(B)
assert v1==v2 and a1!=a2
print('H.264 bitstream identical for A/B.',flush=True)
v3,a3=read(C)
assert a2==a3 and v2!=v3
print('AAC bitstream identical for B/C.',flush=True)
