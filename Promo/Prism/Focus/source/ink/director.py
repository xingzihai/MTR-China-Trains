"""Inspect or stream the new stage at full output resolution. Run test before master."""
from camera import out,generate
from pathlib import Path
import subprocess as sp
import numpy as np
from PIL import Image
import sys,time
def draw(ver,renderer,tests):
 start=time.monotonic();short=ver=='short';cnt=240 if short else 168
 if tests is None:
  cmd='ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -preset veryfast -g 96 -keyint_min 12 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  p=sp.Popen(cmd+[str(out/(ver+'.part.mp4'))],stdin=sp.PIPE)
 samples={}
 for n in (range(cnt) if tests is None else tests):
  shot=generate(ver,n,renderer)
  if tests is not None or n%24==11 or n==cnt-1:
   Image.fromarray(shot).save(out/f'{ver}{n:03d}.jpg',quality=97,subsampling=0)
   print(ver,n,round(time.monotonic()-start,1),flush=True)
  if tests is None:
   p.stdin.write(memoryview(shot))
   if n%24 in (0,10,23):samples[str(n)]=shot[::12,::12].copy()
 if tests is None:
  p.stdin.close();assert p.wait()==0
  (out/(ver+'.part.mp4')).replace(out/(ver+'.mp4'))
  np.savez(out/(ver+'.npz'),**samples)
if __name__=='__main__':
 from world import render_scene
 for ver in ['all','short']:
  if ver not in sys.argv:continue
  n=240 if ver=='short' else 168
  if 'master' in sys.argv:tests=None
  else:
   tests=[int(k)for k in sys.argv if k.isdigit()]
   if len(tests)==0:tests=sorted([*range(10,n,24),n-1]+([86,94]if ver=='short'else []))
  draw(ver,render_scene,tests)
