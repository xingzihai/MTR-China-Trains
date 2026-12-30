# SPDX-License-Identifier: AGPL-3.0-only
"""UHD camera post processing and animation. Run from repository root."""
from pathlib import Path
import ctypes as ct
from math import *
import csv,os,sys,time,random,functools
import numpy as np
from PIL import Image
import skia as sk
out=Path(__file__).parent
src=Path("film/edit/motion/freight")
sys.path.insert(0,str(src))
W,H,nt=1920,1080,4
pix=np.empty((2160,3840,4),'u1')
info=sk.ImageInfo.Make(3840,2160,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType)
surf=sk.Surface.MakeRasterDirect(info,pix)
cv=surf.getCanvas()
cv.scale(2.,2.)
renderer=ct.CDLL(str(out/'freight.so'))
imptr=np.ctypeslib.ndpointer(dtype='u1',flags='C_CONTIGUOUS')
renderer.frame.argtypes=[imptr,imptr,imptr,ct.c_int]+[ct.c_float]*5+[ct.c_int]*2+[ct.c_float]*2+[ct.c_int,ct.c_float]
renderer.frame.restype=None
@functools.lru_cache(1)
def car(key):
 a=np.memmap(out/'frames'/(key+'.buf'),dtype='u1',mode='r')
 assert a.size==3840*2160*8
 return a
with Path('Promo/Shift/逐拍表.tsv').open(encoding='utf-8-sig') as fd:
 rows=list(csv.reader(fd,delimiter='\t'))[1:]
catalog={r[-1]:{'speed':int(r[5])} for r in rows}
def detail(ver,i):
 p=int((i-96)//24)
 r=rows[p]
 return r[-1],21.25+sum(int(k[5])/9 for k in rows[:p])+int(r[5])*(i-96-p*24)/216,p,(i-96-p*24)/24
def strong(q,size=8):return (1-clamp(q/size))**2
def section(filename,a,b):
 s=Path('Promo/'+filename).read_text()
 return s[s.index(a):s.index(b,s.index(a))]
SHADE='#020813'
exec(section('Velocity/source/cut.py',"F='#F8FAFF'","@functools.lru_cache(None)"))
exec(section('Shift/source/finish.py',"def stroke(","def logo("))
exec(section('Shift/source/travel.py','def gradient(','def frame('))
exec(section('Shift/source/travel.py','def optic(','def local(').replace('cv.drawImage(image,0,0,sample)','cv.scale(.5,.5);cv.drawImage(image,0,0,sample)'))
travel=sys.modules[__name__]
s=(src/'render.py').read_text()
exec(s[s.index("trains='"):s.index('# Port lighting')].replace('import av','').replace('(2,1000,2240,4)','(2,2000,4480,4)'))
exec(s[s.index("order='"):s.index('def render():')])
def render():
 start=time.monotonic()
 for key in order:
  if key not in trains or key in ('nx70','x70'):continue
  if '--only' in sys.argv and key not in sys.argv:continue
  folder=out/'frames'/key
  folder.mkdir(exist_ok=True)
  from acut import samples
  todo=[(n,q) for n,q in samples(key) if ('--samples' not in sys.argv or n==11) and (not (folder/f'{n:03d}.png').exists() or '--force' in sys.argv)]
  if not todo:continue
  j=trains.index(key)
  count=scene(key)
  for idx,f in todo:
   n=2520+j*24+f
   if key in panel0:view0(n,key,j,f)
   else:view1(n,key,j,f)
   dest=folder/f'{idx:03d}.png'
   im=Image.frombuffer('RGBA',(3840,2160),pix,'raw','BGRA',0,1).convert('RGB')
   import fastpr;fastpr.image(dest.with_suffix('.part'),im)
   dest.with_suffix('.part').replace(dest)
   if idx in (0,11,len(samples(key))-1):
    im.resize((960,540),Image.Resampling.LANCZOS).save(out/f'{key}-{idx:02d}.png')
    print(key,f,count,round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':render()
