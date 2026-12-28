"""Check both finished MP4s, including on-screen model IDs, chapter markers and QR codes."""
import av,zxingcpp,subprocess as sp,json
from PIL import Image
import numpy as np
import film
from pathlib import Path
def probe(path):
 data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-show_format','-of','json',path]))
 c=data['chapters'];assert len(c)==17 and all(a['tags']['title'] for a in c)
 assert float(data['format']['duration'])==180
 with av.open(str(path)) as f:
  track=f.streams.video[0];track.thread_type="AUTO";track.thread_count=5
  assert (track.width,track.height,track.average_rate)==(1920,1080,24)
  audio=f.streams.audio[0]
  assert (audio.rate,audio.channels)==(48000,2)
  checks=[];qr=[];seen=[]
  for n,frame in enumerate(f.decode(video=0)):
   assert abs(frame.time-n/24)<1e-4
   ts=n//24
   if n%24:continue
   if ts in (167,169,171,177,178,179):
    code=zxingcpp.read_barcode(frame.to_image())
    assert code and code.text=='https://'+film.url+'/releases'
    qr.append(ts)
   if ts-1 in film.shots:
    k=ts-1
    # Compare each vehicle cell to a fresh render with the corresponding catalog record.
    film.render(ts)
    original=np.array(film.pix[:,:,2::-1],dtype='int16')
    screen=frame.to_ndarray(format='rgb24').astype('int16')
    ch,items=film.shots[k]
    split=len(items)==3 and k in (16,28,40,50,72,78,82,88,94,100,108,114,118,124,128,134,142,148,152)
    if len(items)==2:regions=[(48,115+417*j,1824,407) for j in range(2)]
    elif len(items)==4:regions=[(48+916*(j%2),115+417*(j//2),908,407)for j in range(4)]
    elif split:regions=[(48,115,1824,407),(48,532,908,407),(964,532,908,407)]
    else:regions=[(48,115+j*278,1824,268)for j in range(3)]
    for veh,(x,y,w,h) in zip(items,regions):
     assert veh['file'].is_file()
     sub=screen[y:y+h,x:x+w]; diff=np.mean(abs(sub-original[y:y+h,x:x+w]))
     assert diff<9 and np.std(sub)>21,(ts,veh['label'],diff)
     checks.append(diff);seen.append(veh['key'])
  assert len(seen)==len(set(seen))==154 and n==4319
  assert len(qr)==6
  print(path.name,n+1,'frames,',len(seen),'vehicles, QR',qr,'worst cell mean error',max(checks),'out of 255',flush=True)
 with av.open(str(path)) as f:
  samples=0;peak=0
  for frame in f.decode(audio=0):
   samples+=frame.samples;peak=max(peak,np.max(abs(frame.to_ndarray())))
  assert abs(samples-8640000)<=1024 and .32<peak<.999
  print('PCM',samples,'peak',round(float(peak),3),flush=True)
if __name__=='__main__':
 for fn in sorted(film.promo.glob('MTR-China-Trains-v1.0.0*.mp4')):probe(fn)
