# SPDX-License-Identifier: AGPL-3.0-only
"""Check encoded render geometry. Requires OpenCV and ffmpeg/ffprobe."""
import sys,subprocess,json
from pathlib import Path
import numpy as np
import cv2
cv2.setNumThreads(1)
import os
out=Path(os.environ.get('COAST_TMP',Path(__file__).parent.resolve()))
def track_speed(a):
 # Sample the lit studs of the actual beam in metres. Equally spaced sleepers
 # are too closely spaced for ordinary pyramidal optical flow at this speed.
 yaw=np.arctan2(8.9,11.7)-np.arctan2(335.,2500.)
 s,c=np.sin(yaw),np.cos(yaw)
 dz=np.arange(-32.,-10.,.01)
 dx=2.49-8.9
 dist=-dx*s-dz*c
 x=(959.5+2500*(dx*c-dz*s)/dist-1)/3
 y=(596.5+2500*(1.6+.45)/dist-1)/3
 assert x.min()>0 and x.max()<639 and y.min()>0 and y.max()<359
 mapx,mapy=x[None,:].astype('f'),y[None,:].astype('f')
 lines=np.array([cv2.remap(f,mapx,mapy,cv2.INTER_LINEAR)[0] for f in a],dtype='f')
 # Positive shift means the fixed lights recede to lower world-relative z.
 errs=[np.mean((lines[:-1,150:-150]-lines[1:,150-i:-150-i])**2,axis=1) for i in range(-110,111)]
 return (np.argmin(errs,axis=0)-110)*.01
def test(f):
 meta=json.loads(subprocess.check_output('ffprobe -v error -show_streams -of json'.split()+[str(f)]))["streams"]
 assert len(meta)==1,meta
 m=meta[0]
 for k,val in dict(width=1920,height=1080,time_base='1/60000',avg_frame_rate='60/1',nb_frames='24',color_space='bt709',color_transfer='bt709',color_primaries='bt709',pix_fmt='yuv420p',codec_name='h264').items():
  assert m[k]==val,(k,m[k],val)
 a=np.frombuffer(subprocess.check_output('ffmpeg -v error -threads 1 -i'.split()+[str(f)]+'-filter_threads 1 -vf scale=640:360 -f rawvideo -pix_fmt gray pipe:1'.split()),dtype='u1').reshape(24,360,640)
 def flow(x0,x1,y0,y1,win):
  mask=np.zeros(a.shape[1:],dtype='u1')
  mask[y0:y1,x0:x1]=255
  v=[]
  for first,second in zip(a,a[1:]):
   pts=cv2.goodFeaturesToTrack(first,180,.01,6,mask=mask)
   ret,stat,err=cv2.calcOpticalFlowPyrLK(first,second,pts,None,winSize=(win,win),maxLevel=2)
   valid=(stat==1)&(err<20)
   with np.errstate(all='ignore'):
    if valid.sum(): v.append(3*np.median((ret-pts)[:,:,0][valid]))
  return np.array(v)
 bg=flow(7,147,67,200,15);ground=track_speed(a);train=flow(195,330,118,233,11)
 assert len(bg)==23 and np.all(bg>0) and abs(np.median(train))<.5
 assert np.max(abs(ground-130./216.))<.03
 return {'key':f.stem,'skyline_dx_px_frame':float(np.median(bg)),'positive_frames':int(sum(bg>0)),'min_dx':float(bg.min()),'nose_dx':float(np.median(train)),'rail_recession_m_per_frame':float(np.median(ground)),'min_recession':float(ground.min()),'max_recession':float(ground.max())}
if __name__=='__main__':
 print(json.dumps([test(out/(k+'.mp4')) for k in 'emu800 emu900 temu1000 temu2000 emu3000'.split()],indent=2))
