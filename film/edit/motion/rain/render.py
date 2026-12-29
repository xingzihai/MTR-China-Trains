"""Rainy station inserts. Run from the project root using lens_compat.py."""
from pathlib import Path
import os,sys,subprocess as sp
out=Path(__file__).resolve().parent
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2',LP_NUM_THREADS='2',THREADS='2',PYTHONDONTWRITEBYTECODE='1')
sys.path.insert(0,str(out.parent/'tools'))
import lens_compat,prism as p
from math import exp,pi,sin
import numpy as np
monsoon=Path('Promo/Prism/Focus/source/monsoon').resolve()
def camera():
 s=(monsoon/'world.hpp').read_text()
 s=s[:s.index(' void bank(){')]+(out/'places.inc').read_text()+s[s.index(' void front(){'):]
 s=s.replace('city==4||city==1||city==3','city==4||city==1')
 (out/'world.hpp').write_text(s)
 stub=(monsoon/'monsoon.py').read_text()
 stub=stub.replace('str(srcdir),str(cpp)','str(where),str(cpp)')
 scope=dict(__file__=str(monsoon/'monsoon.py'),__name__='wet')
 os.environ['FOCUS_MONSOON_TMP']=str(out)
 exec(compile(stub,'monsoon.py','exec'),scope)
 scope['build']()
def render(key,city,beat):
 vehicle=np.memmap(out/'frames'/(key+'.buf'),mode='r',dtype='u1')
 q0=[-1,1,6][beat]
 _,dist,ix,_=p.detail('all',1944+max(0,q0)*24)
 if q0<0:dist-=80*.4/3.6
 if beat>0:dist+=80*.4/3.6
 test='test' in sys.argv
 if not test:
  opts='ffmpeg -y -nostdin -v error -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -preset veryfast -g 24 -keyint_min 24 -crf 11 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  proc=sp.Popen(opts+[str(out/(key+'.mp4'))],stdin=sp.PIPE)
 for f in ([0,12,23] if test else range(24)):
  n=(0 if beat==0 else [0,48,144][beat])+f
  q=(0 if beat==0 else [0,36,132][beat])+f
  u=q/192.
  total=1944+n
  amount=p.strong(f,10)
  p.travel.lens.frame(p.pix,vehicle,p.travel.sky,0,dist+1633+80*f/216,80,amount,ix/154,total/60.,0,2,0.,0.,1,(city*24+f)/192)
  p.optic(0,q,192,1.19-.14*sin(u*pi),2.83*sin(u*2*pi),834,538,amount*.3)
  p.travel.weather(total/60,True,.98)
  p.blizzard(total)
  for flash in (.22,.72):p.shade(0,0,p.W,p.H,'#AEDCFF',.27*exp(-abs(u-flash)*46),0)
  if f in (0,12,23):p.save(out/f'{key}-{f}.jpg',736)
  if not test:proc.stdin.write(memoryview(p.pix))
 print(key,'finished',flush=True)
 if not test:proc.stdin.close();assert proc.wait()==0
if __name__=='__main__':
 for series,keys in [('Urban',['tpyel']),('Metro',['tp381','khred'])]:
  if not all((out/'frames'/(k+'.buf')).exists() for k in keys):
   sp.run([sys.executable,'Promo/Velocity/source/vehicle.py',series,*keys],check=True,env={**os.environ,'VELOCITY_TMP':str(out)})
 camera()
 for i,(k,c) in enumerate([('tpyel',0),('tp381',2),('khred',3)]):render(k,c,i)
