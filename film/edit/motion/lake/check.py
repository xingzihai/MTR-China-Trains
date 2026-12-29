import argparse
from pathlib import Path
import numpy as np
import cv2
import subprocess as sp
cv2.setNumThreads(1)
base=Path(__file__).resolve().parent
def test(movie,t):
 src=sp.check_output('ffmpeg -nostdin -v error -threads 2'.split()+['-ss',str(t),'-i',str(movie),'-frames:v','24','-vf','scale=640:360','-filter_threads','1','-pix_fmt','gray','-f','rawvideo','-'])
 frames=np.frombuffer(src,'u1').reshape(24,360,640)
 values=[]
 for a,b in zip(frames,frames[1:]):
  pts=cv2.goodFeaturesToTrack(a,1400,.003,5)
  q,st,err=cv2.calcOpticalFlowPyrLK(a,b,pts,None,winSize=(15,15),maxLevel=3)
  f=(st.ravel()==1)&(err.ravel()<24)
  x,y=pts[f].reshape(-1,2).T
  delta=(q[f]-pts[f]).reshape(-1,2)[:,0]
  values.append(np.median(delta[(x>7)&(x<152)&(y>62)&(y<208)]))
 return np.array(values)
def main():
 parser=argparse.ArgumentParser(description='Measure horizontal motion of three lake shots.')
 parser.add_argument('--plates',type=Path,help='Directory of rendered or extracted clean plates')
 parser.add_argument('--previous',type=Path,help='Optional older 170-train master for comparison')
 args=parser.parse_args()
 plates=args.plates or (base if (base/'sh11.mp4').is_file() else base.parents[1]/'plates')
 for key,t in [('sh11',41.6),('bj19',42.4),('ss4g',41.2)]:
  f=plates/(key+'.mp4')
  if not f.is_file():parser.error(f'Missing plate: {f}')
  new=test(f,0.)
  if args.previous:
   old=test(args.previous,t)
   print(key,'median',round(np.median(old),2),'->',round(np.median(new),2),'min-max',np.round([old.min(),old.max(),new.min(),new.max()],2))
  else:
   print(key,'median',round(np.median(new),2),'min-max',np.round([new.min(),new.max()],2))
  print(key, 'flow',np.round(new,1))
if __name__=='__main__':main()
