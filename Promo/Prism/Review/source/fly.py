"""C | Low chase and crane. Reuse the voxel diorama. Multi-sample in scene time;
the train stays sharp because the rig travels with it. No labels are motion blurred."""
import os, sys, time
from pathlib import Path
project=Path(__file__).resolve().parents[3]
for sub in ['Velocity','Shift','Prism']:sys.path.insert(0,str(project/sub/'source'))
from prism import *
outdir=Path(os.getenv('TRIAL_TMP','/tmp/prism-firstwatch'))/'fly'
outdir.mkdir(parents=True,exist_ok=True)
source=project/'Shift/source/atlas.py'
s=source.read_text().split('def render(ver,')[0]
def swap(a,b):
 global s
 assert a in s
 s=s.replace(a,b,1)
swap('fixed=world.build()', '''# Bank of reflective trackside balises. Two close gantry flashes.
for zz in range(-363,-166,8):
 box(2.59,11.12,zz,.13,2.62,.17,cold)
 box(2.59,12.07,zz,.164,.47,.20,ice,1)
 box(2.59,11.58,zz,.19,.21,.165,white,1)
 box(2.59,11.65,zz+4,.082,.14,8.,cold)
 box(2.672,11.71,zz+4,.065,.061,8.,ice,1)
 box(2.64,11.27,zz+4,.12,.049,8.,gold,1)
for zz in [-292.,-242.,-205.]:
 box(3.33,12.44,zz,.34,8.5,.3,ink)
 box(3.52,12.44,zz,.074,8.21,.093,ice,1)
 box(3.47,15.38,zz,.22,.54,.38,gold,1)
 box(1,16.75,zz,5.05,.41,.27,cold)
 box(1,16.55,zz,5.05,.05,.24,ice,1)
fixed=world.build()''')
swap('t=i/60','''# Catch the nose from below. Hold the track speed. Release upwards with a cubic acceleration.
 t=i/60
 chase=1.-smooth((t-.55)/.73)
 jolt=exp(-t*18.)
 pulse=jolt*sin(t*76.)
 drift=smooth(t/.34)
''')
swap('eye=np.array([-.0,13.94,z])','''a=lerp(a,.657-.285*drift+.162*smooth((t-.36)/.61),chase)
 pitch=lerp(pitch,-.098+.138*smooth(t/.9)-.023*pulse,chase)
 R+=chase*(-4.75+3.66*drift-.66*pulse-2.19*smooth((t-.38)/.38))
 f=lerp(f,1930.+166.*(1.-drift)+92.*pulse,chase)
 eye=np.array([-.0,13.94-.16*chase,z])''')
swap('focus=a-split','focus=a-split*(1.+.04*chase)')
swap('roll=-.068*sin(pi*rise)','roll=-.068*sin(pi*rise)+chase*(-.075+.109*drift-.023*pulse)')
# Frames in the last half-second return exactly to the camera of the next plate.
ns={'__file__':str(source)}
exec(compile(s,str(source),'exec'),ns)
def grab(q):
 offset=2.8*sin(max(0.,min(1.,(q-46)/71.))*pi*2)
 def take(n):
  return np.frombuffer(ns['draw'](n,'all'),np.uint8).reshape(H,W,3)[::-1]
 if 10<=q<=14 or 27<=q<=32:
  v=take(q+offset).astype('uint16')*2
  for step in [-.245,-.164,-.082,.082,.164,.245]:
   v+=take(q+offset+step)
  pix[:,:,2::-1]=((v+4)>>3).astype('u1')
 elif 1<=q<=54:
  # 155 degree shutter, longer near the two markers. Bright highlights
  # integrate in a higher-precision buffer.
  width=.134 if q<10 else .202
  v=take(q+offset-width).astype('uint16')
  v+=take(q+offset).astype('uint16')*2
  v+=take(q+offset+width)
  pix[:,:,2::-1]=((v+2)>>2).astype('u1')
 else:pix[:,:,2::-1]=take(q+offset)
 pix[:,:,3]=255
 if q<=9:
  glow2(1760-222*q,550,685,540,'#77D8FF',.35*strong(q,10))
 if q<72:
  # Brand, speed and scale pinned in screen space.
  k,d,p,phase=detail('short',1224+q)
  dash(k,p,48,phase,'atlas')
  power=(1-smooth((q-6)/6))
  if power:
   glow2(1588-226*power,895,310,83,'#FF6637',.49*power)
 else:shade(0,0,W,142,SHADE,.82,0)
def render():
 test=list(map(int,sys.argv[1:]))
 if not test:
  c='ffmpeg -v error -y -nostdin -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 2 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 3 -preset veryfast -g 96 -keyint_min 12 -crf 14 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  v=sp.Popen(c+[str(outdir/'fly.mp4')],stdin=sp.PIPE)
 gold={}
 for q in test or range(120):
  grab(q)
  if q%24 in (0,11,23):gold[str(q+1224)]=pix[::9,::9,2::-1].copy()
  if test or q%6==0 or q==119:
   save(outdir/f'f{q:03d}.jpg',816)
   print(q,round(time.time()-ns['t0'],2),flush=True)
  if not test:v.stdin.write(memoryview(pix))
 if not test:
  v.stdin.close();assert v.wait()==0
  np.savez(outdir/'fly.npz',**gold)
if __name__=='__main__':render()
