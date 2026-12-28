from cut import *
import av
from scipy import signal as sig
def check(ver):
 seq=sheets[ver];nveh=len(seq)
 assert len(set(c[0] for c in seq))==nveh
 original=root/f'Velocity-{nveh}.mp4'
 music=root/f'Velocity-{nveh}-Music.mp4'
 nn=length(ver)
 def peaks(src):
  a=sp.check_output(['ffmpeg','-v','error','-i',str(src),'-vn','-f','f32le','-ar','48000','-ac','1','pipe:1'])
  x=np.frombuffer(a,dtype='f4')
  assert nn*800<=len(x)<=nn*800+1024
  y=sig.sosfilt(sig.butter(2,[1500,14320],fs=48000,btype='band',output='sos'),x[:nn*800])
  t=np.mean(y.reshape(-1,48)**2,axis=1)
  offsets=np.array([np.argmax(t[i-30:i+31])-30 for i in range(1600,1600+nveh*400,400)])
  print(src.name,'transient offsets (ms) median, min, max',np.median(offsets),offsets.min(),offsets.max(),flush=True)
  assert max(abs(offsets))<16
 def decode(src):
  with av.open(str(src)) as f:
   st=f.streams.video[0]
   st.thread_type='AUTO';st.thread_count=5
   assert (st.width,st.height,st.average_rate,st.frames)==(1920,1080,60,nn)
   for n,frame in enumerate(f.decode(video=0)):
    assert abs(frame.time-n/60)<.00001
    if 96<=n<96+nveh*24 and (n-96)%24 in (0,23):
     yield (n,frame.to_ndarray(format='rgb24')[::7,::7].astype('int16'))
   assert n+1==nn
 peaks(original);peaks(music)
 worst=0;checklist=[]
 for n,view in decode(original):
  k=seq[(n-96)//24][0]
  render(ver,n)
  d=abs(pix[::7,::7,2::-1].astype('int16')-view)
  error=d.mean()
  worst=max(worst,error)
  assert error<9,(n,k,error)
  checklist.append((n,error))
 print('decoded',nn,'frames. Compared first/last frame of',nveh,'beat slots. Max mean error on 0–255 scale:',round(worst,2),flush=True)
 assert len(checklist)==2*nveh
 # Check all encoded post-intro timestamps and data, allowing extra H264 headers in the first packet.
 def stream(src):
  with av.open(str(src)) as f:
   for p in f.demux(video=0):
    if p.pts is not None and float(p.pts*p.time_base)>=1.6:
     nal=bytes(p)
     while nal and nal[4]&31 in (7,8): # concat can prepend SPS / PPS at each IDR.
      nal=nal[4+int.from_bytes(nal[:4],'big'):]
     yield (p.pts*p.time_base,nal)
 a=stream(original);b=stream(music)
 for j,(o,m) in enumerate(zip(a,b)):
  assert o==m,(j,o[0],m[0])
 print('post-intro video packets',j+1,'same edit',flush=True)
 assert j+1==nn-96
for v in sys.argv[1:]:check(v)
