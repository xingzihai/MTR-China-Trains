"""Decoded-frame and sound conformity. Includes every beat of all four releases."""
from assemble import *
from scipy import signal
import hashlib
def reference_rgb(fr):
 # Sample at the same coordinates as our RGB references. Explicit BT.709
 # avoids defaults for colour conversion which vary between PyAV builds.
 def channel(j):
  plane=fr.planes[j]
  a=np.frombuffer(plane,dtype='u1',count=plane.line_size*plane.height).reshape(plane.height,-1)
  x=np.arange(0,W,9);y=np.arange(0,H,9)
  return a[np.ix_(y>>int(j>0),x>>int(j>0))].astype('f')
 l=(channel(0)-16)*(255/219)
 u=(channel(1)-128)*(255/224)
 v=(channel(2)-128)*(255/224)
 return np.clip(np.stack((l+1.5748*v,l-.187324*u-.468124*v,l+1.8556*u),-1)+.5,0,255).astype('u1')
def validate(ver,talk):
 num=len(sheets[ver])
 movie=root/(f'Prism-{num}'+(''if talk else '-Music')+'.mp4')
 count=length(ver)
 c=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',str(movie)]))
 vs,a=c['streams'][:2]
 assert (vs['width'],vs['height'],vs['codec_name'],vs['color_space'],vs['avg_frame_rate'],int(vs['nb_frames']))==(1920,1080,'h264','bt709','60/1',count)
 assert a['sample_rate']=='48000' and a['channels']==2 and a['codec_name']=='aac'
 assert all(abs(float(m['duration'])-count/60)<1e-4 and float(m['start_time'])==0 for m in (vs,a))
 assert len(c['chapters'])==len(shots(ver))
 gold={}
 for chap,(b,name,f,g) in zip(c['chapters'],shots(ver)):
  assert abs(float(chap['start_time'])-f/60)<1e-5 and abs(float(chap['end_time'])-g/60)<1e-5
  with np.load(stage/(slug(ver,b,talk)+'.npz')) as ref:
   offset=f-min(map(int,ref)) if name=='table' else 0
   gold.update({int(key)+offset:ref[key] for key in ref})
 keys=[row[0] for row in sheets[ver]]
 rows=list(csv.reader((root/'逐拍表.tsv').open(encoding='utf-8-sig'),delimiter='\t'))[1:]
 col=2 if ver=='short' else 1
 units=sorted((r for r in rows if r[col]),key=lambda r:float(r[col]))
 assert len(units)==len(set(keys))==num
 assert all(k==line[-1] and int(line[5])==catalog[k]['speed'] and i*24+96==round(60*float(line[col])) for i,(k,line) in enumerate(zip(keys,units)))
 assert sorted(int(r[5])for r in units)==[catalog[k]['speed'] for k in keys]
 peaks=[]
 packet_sig=hashlib.sha256()
 stills=0
 prev=None;minimum=np.inf;seen=0
 with av.open(str(movie)) as file:
  st=file.streams.video[0];st.thread_count=4;st.thread_type='AUTO'
  for pack in file.demux(st):
   if pack.pts!=None and pack.pts*pack.time_base>=1.6:packet_sig.update(bytes(pack))
   for fr in pack.decode():
    assert fr.pts*fr.time_base*60==seen,(seen,fr.pts)
    y=np.frombuffer(fr.planes[0],np.uint8,count=fr.planes[0].line_size*H).reshape(H,-1)[::16,:W:16].astype(np.int16)
    assert 12<y.mean()<240 and y.std()>2,(seen,y.mean(),y.std())
    if prev is not None:
     motion=np.abs(y-prev).mean()
     minimum=min(motion,minimum)
     if motion<.16:stills+=1
    prev=y
    if seen in gold:
     thumb=reference_rgb(fr)
     err=np.abs(thumb.astype('i2')-gold[seen]).mean()
     assert err<8,(seen,err)
     peaks.append(err)
    seen+=1
 assert len(peaks)==len(gold)==count//8 and seen==count
 audio=sp.check_output(['ffmpeg','-v','error','-i',str(movie),'-vn','-ac','1','-ar','48000','-f','f32le','-'])
 audio=np.frombuffer(audio,dtype='f4')
 assert count*800<=len(audio)<count*800+1024
 sos=signal.butter(2,[1500,14320],fs=48000,btype='bandpass',output='sos')
 y=signal.sosfilt(sos,audio[:count*800])
 p=np.mean(y.reshape(-1,48)**2,axis=1)
 delta=[np.argmax(p[i-30:i+31])-30 for i in range(1600,1600+num*400,400)]
 assert max(map(abs,delta))<16,delta
 print(f'{movie.name}  {count/60:.1f} s   {num} consists   {len(c["chapters"])} chapters')
 print(f'  PTS verified {seen}/{count}   static pairs below 0.16 luma {stills}   min delta {minimum:.3f}')
 print(f'  RGB shot reference check {len(peaks)}/{count//8}   MAE max {max(peaks):.3f} / 255')
 print(f'  AAC transient peak within 30 ms of each of {len(delta)} edits   min / median / max   {min(delta)} / {np.median(delta):.1f} / {max(delta)} ms',flush=True)
 return packet_sig.hexdigest()
if __name__=='__main__':
 print('H.264 BT.709    1920 x 1080    60p    AAC stereo 48 kHz')
 for v in sys.argv[1:]:
  a=validate(v,True)
  b=validate(v,False)
  assert a==b
  print('  H.264 packets after the opening match exactly.',flush=True)
