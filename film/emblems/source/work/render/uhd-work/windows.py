"""Scan every 60-frame sliding window before packaging, including chapter overlaps."""
from layout import starts,scene,checkpoint,gops,work
import os,sys
import numpy as np
os.chdir(work)

def stat(partial=False):
 bits=np.full(4656,np.nan)
 status={}
 for n in gops:
  try:m=checkpoint(n,verify=False)
  except (OSError,ValueError,KeyError):
   if not partial:raise
   continue
  bits[n:n+24]=m['mbits']
  status[n]=m
 print(len(status),'of 194 GOPs measured')
 for j,(a,b) in enumerate(zip(starts,starts[1:])):
  x=bits[a:b]
  if np.isnan(x).any():continue
  peak=np.convolve(x,np.ones(60),mode='valid')
  print('%2d %4d mean%3.0f peak%3.0f at %4d  '%(j,len(x),x.mean()*60,peak.max(),a+peak.argmax()),
        *[round(v) for v in x.reshape(-1,24).mean(axis=1)*60])
 y=np.convolve(bits,np.ones(60),mode='valid')
 if np.isnan(y).all():return
 print('global covered frames',np.isfinite(bits).sum(),'mean Mbps',np.nanmean(bits)*60,
       'peak 1s Mbps',np.nanmax(y),'starting',np.nanargmax(y),flush=True)
 # Leave margin for RPUs, SEI and length fields under the Level 9 bitrate cap.
 hot=np.flatnonzero(y>=129.70)
 if not len(hot):return
 for region in np.split(hot,np.flatnonzero(np.diff(hot)>60)+1):
  i=int(region[np.argmax(y[region])])
  left=i//24*24; stop=(i+59)//24*24+24
  groups=list(range(left,stop,24))
  contribution=lambda n:bits[max(n,i):min(n+24,i+60)].sum()
  n=max(groups,key=contribution)
  # The original dash crossover was QP 28 for both 3936 and 3960.
  # If the added quality at frame 3960 exhausts the one-second budget,
  # recover that single QP step first to keep the two cuts consistent.
  if 3960 in groups and status[3960]['qp']<28 and contribution(3960)>12.:
   n=3960
  qp=status[n]['qp']
  print('Hot window',i,i+60,'%.2f Mbps'%y[i],'selected contributor',scene(n),n,
        'qp',qp,'consider: python3 master.py --qp',min(51,qp+1),f'{n}:{n+24}')
 if not partial:raise SystemExit('Review the above bitrate windows, then rerun windows.py and join.py.')
if __name__=='__main__':stat('--partial' in sys.argv)
