import av,numpy as np,json
from pathlib import Path
def sizes(i):
 src=Path('bands/%02d.hevc'%i)
 with av.open(str(src),'r','hevc') as obj:
  return np.array([p.size*8.e-6 for p in obj.demux(video=0) if p.size])
def stat():
 import sys
 all=[]
 for i in range(22):
  if not Path('bands/%02d.json'%i).exists():continue
  x=sizes(i)
  all.append(x)
  s=np.convolve(x,np.ones(60),mode='valid')
  print('%2d %4d mean%3.0f peak%3.0f at %3d  '%(i,len(x),x.mean()*60,s.max(),s.argmax()),*[round(v) for v in x.reshape(-1,24).mean(axis=1)*60])
 if len(all)==22:
  x=np.concatenate(all)
  y=np.convolve(x,np.ones(60),mode='valid')
  print('global',x.size,x.mean()*60,y.max(),y.argmax(),flush=True)
if __name__=='__main__':stat()
