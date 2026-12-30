# SPDX-License-Identifier: AGPL-3.0-only
"""UHD 60p inserts for the MTR China Trains 170-train edit, launched from repo root.
Usage: python rebuild.py lake [--sample] [keys...], or select sunset / taoyuan.
"""
from pathlib import Path
from PIL import Image
import os, sys, time
import moderngl
from filmclock import shot
wd=Path(__file__).resolve().parent
source=Path.cwd()/'film/edit/motion'
kind=sys.argv[1]
target,cut,var,keys={
 'lake': ('shore_motion.py',"world['allocate'](", 'world','ss4g sh11 bj19'),
 'classic': ('shore_motion.py',"world['allocate'](", 'world','su1 gz5 fhm jn1 cq10'),
 'sunset': ('track_sunset.py',"m['allocate'](", 'm','df11 df11g crh6a crh1a'),
 'taoyuan': ('taoyuan.py',"def produce(", 'ns','tyloc tyexp'),
}[kind]
start=time.monotonic()
os.environ.update(MIRROR_AA='4',OMP_NUM_THREADS='4',OPENBLAS_NUM_THREADS='1',LP_NUM_THREADS='2')
original=moderngl.create_standalone_context
def intel(*args,**kwargs):
 c=original(*args,**kwargs)
 print('Renderer:', c.info['GL_RENDERER'],flush=True)
 assert 'intel' in c.info['GL_RENDERER'].lower() and c.max_samples>=4
 return c
moderngl.create_standalone_context=intel
launch=(source/('lake' if kind=='classic' else kind)/target).read_text().split(cut,1)[0]
if kind=='classic': launch=launch.split('script=ns')[0]
params={'__file__':str(wd/target),'__name__':'cinema'}
exec(compile(launch,str(source/kind/target),'exec'),params)
scene=params[var]
mode='all' if kind=='sunset' else 'night'
scene['allocate'](3840)
class SceneTime(float):
 # Mirror and its dynamic variants use i//24 only to index fleet, speed,
 # and profile tables. Leave dolly, reflection, and shader time fractional.
 def __floordiv__(self, span):
  return int(float(self)//span)
def render(k,j):
 assert 0<=j<24,j
 local=(scene['fleet'][mode].index(k)*24+j) if kind!='taoyuan' else j
 if kind=='taoyuan':
  slot=keys.split().index(k)
  scene.update(slot=slot,key=k,cut=[72,168][slot])
 raw=scene['render'](mode,SceneTime(local))
 assert len(raw)==3840*2160*3
 assert scene['ctx'].error == 'GL_NO_ERROR'
 return Image.frombytes('RGB',(3840,2160),raw,'raw','RGB',0,-1)
for key in keys.split():
 if len(sys.argv)>2 and '--all' not in sys.argv and not all(x.startswith('--') for x in sys.argv[2:]) and key not in sys.argv[2:]: continue
 folder=wd/'frames'/key
 folder.mkdir(parents=True,exist_ok=True)
 for q,clock in shot(key):
  if '--sample' in sys.argv and q!=11:continue
  name=folder/f'{q:03d}.png'
  if name.exists(): continue
  image=render(key,clock)
  temp=name.with_suffix('.tmp')
  import fastpr;fastpr.image(temp,image)
  temp.replace(name)
  if q in (0,11,23):
   image.resize((800,450),Image.Resampling.LANCZOS).save(wd/f'{key}-{q}.jpg',quality=96,subsampling=0)
   print(key,q,round(time.monotonic()-start,1),'sec',flush=True)
