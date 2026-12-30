from layout import starts,scene,checkpoint,gops,work,idx,endof,total,path,clip
import os,sys
import numpy as np
os.chdir(work)
def measure():
 bits=np.full(total,np.nan)
 status={}
 for n in gops:
  try:m=checkpoint(n,verify=False)
  except (OSError,ValueError,KeyError):continue
  bits[n:endof(n)]=m['mbits']
  status[n]=m
 return bits,status
def hot(bits,status,limit=129.6):
 y=np.convolve(bits,np.ones(60),mode='valid')
 if np.isnan(y).all():return None
 i=int(np.nanargmax(y));peak=y[i]
 if peak<limit:return None
 groups=gops[idx(i):idx(i+59)+1]
 n=max(groups,key=lambda n:bits[max(n,i):min(endof(n),i+60)].sum())
 qp=status[n]['qp']+(2 if peak>146 else 1)
 if qp>42:raise RuntimeError('Inspect high bitrate range')
 return n,qp,peak
def stat(partial=False):
 bits,status=measure()
 if not partial:assert len(status)==194
 for j,(a,b) in enumerate(zip(starts,starts[1:])):
  x=bits[a:b]
  if np.isnan(x).any():continue
  peak=np.convolve(x,np.ones(60),mode='valid')
  print('%2d %4d mean%3.0f peak%3.0f at %4d'%(j,len(x),x.mean()*60,peak.max(),a+peak.argmax()))
 y=np.convolve(bits,np.ones(60),mode='valid')
 if not np.isnan(y).all():
  print('covered',np.isfinite(bits).sum(),'mean Mbps',np.nanmean(bits)*60,'peak 1s Mbps',np.nanmax(y),'starting',np.nanargmax(y),flush=True)
 a=hot(bits,status)
 if a:
  print('retune',a)
  if not partial:sys.exit(1)
if __name__=='__main__':stat('--partial' in sys.argv)
