# SPDX-License-Identifier: AGPL-3.0-only
"""Run from the MTR-China-Trains repository root. python render.py {street,port,city} [--sample]"""
from pathlib import Path
import sys, os, time
from PIL import Image
import moderngl as gl
d=Path(__file__).resolve().parent
source=Path.cwd()/'film/edit/motion'
kind=sys.argv[1]
assert kind in ['street','port','city']
os.environ.update(MIRROR_AA='4',OMP_NUM_THREADS='4',OPENBLAS_NUM_THREADS='1',LP_NUM_THREADS='2')
original=gl.create_standalone_context
def intel(*a,**k):
 c=original(*a,**k)
 print(c.info['GL_RENDERER'],flush=True)
 assert 'intel' in c.info['GL_RENDERER'].lower() and c.max_samples>=4
 return c
gl.create_standalone_context=intel
base=Path.read_text
def uhd(self,*a,**k):
 text=base(self,*a,**k)
 if self.name=='mirror.py':
  text=text.replace('tx.build_mipmaps(0,3)','tx.build_mipmaps(0,4);tx.anisotropy=8.')
  text=text.replace('area>.0035','area>.000875')
  text=text.replace('light,t,1.19','light,t,2.19').replace('light,t,2.8','light,t,3.8').replace('light,t,4.36','light,t,5.36').replace('halo.build_mipmaps(0,5)','halo.build_mipmaps(0,6)')
 return text
Path.read_text=uhd
if kind=='street':
 path=source/'street/dhlrt.py'
 code=path.read_text().split("quick='test'")[0]+"\nframes={'dhlrt':24}\nget=ns['render']\n"
else:
 path=source/'local/rig.py'
 code=path.read_text().split("ns['allocate']")[0]
# The mirror shader source uses floor division only for the integer shot index.
# Preserve the time itself for pose, the lighting shader and longitudinal movement.
class ShotClock(float):
 def __floordiv__(self,unit):return int(super().__floordiv__(unit))
from acut import samples
code=code.replace("i=round(t*143)", "i=t*143")
env={'__name__':'cinema','__file__':str(d/path.name)}
exec(compile(code,str(path),'exec'),env)
scene=env['ns']
scene['allocate'](3840)
for key,offset in env['frames'].items():
 folder=d/'frames'/key
 folder.mkdir(exist_ok=True,parents=True)
 if key=='tp301':
  canopy=(source/'local/canopy.py').read_text().replace('Surface(690,200)','Surface(1380,400)').replace('c.clear(0);','c.clear(0);c.scale(2,2);').replace('1080,1920','2160,3840').replace('[:200,475:1165','[:400,950:2330')
  signs={}
  exec(compile(canopy,'canopy.py','exec'),signs)
 start=time.monotonic()
 for idx,q in samples(key):
  if '--sample' in sys.argv and idx!=11:continue
  out=folder/f'{idx:03d}.png'
  if out.is_file():continue
  data=env['get'](ShotClock(q+offset))
  assert scene['ctx'].error=='GL_NO_ERROR'
  if key=='tp301': data=signs['add'](data,q)
  im=Image.frombytes('RGB',(3840,2160),data,'raw','RGB',0,-1)
  temp=out.with_suffix('.tmp')
  import fastpr;fastpr.image(temp,im)
  temp.replace(out)
  if idx in (0,11,len(samples(key))-1): print(key,q,round(time.monotonic()-start,1),'sec',flush=True)
