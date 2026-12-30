# SPDX-License-Identifier: AGPL-3.0-only
"""Render a clean UHD plate. Run in repository root after build.py."""
import os,sys,subprocess as sp,ctypes as ct,random,time,math,functools,csv
from math import *
from acut import samples
from pathlib import Path
import numpy as np
import skia as sk
from PIL import Image
d=Path(__file__).resolve().parent
sys.path.append(str(d.parent/'ink'))
import fastpng
p=Path('Promo/Prism/source')
v=Path('Promo/Velocity/source')
sh=Path('Promo/Shift/source')
W,H=1920,1080
pix=np.empty((2160,3840,4),'u1')
spare=np.empty_like(pix)
info=sk.ImageInfo.Make(3840,2160,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType)
surf=sk.Surface.MakeRasterDirect(info,pix)
cv=surf.getCanvas();cv.scale(2.,2.)
lens=ct.CDLL(str(d/'lens.so'))
P=d
nt=4
imptr=np.ctypeslib.ndpointer(dtype='u1',flags='C_CONTIGUOUS')
lens.frame.argtypes=[imptr,imptr,imptr,ct.c_int]+[ct.c_float]*5+[ct.c_int]*2+[ct.c_float]*2+[ct.c_int,ct.c_float]
lens.frame.restype=None
lib=ct.CDLL(str(d/'silver.so'))
lib.expose.argtypes=[imptr,imptr,imptr,ct.c_float,ct.c_int,ct.c_int];lib.expose.restype=None
lib.optics.argtypes=[imptr,imptr,ct.c_int,ct.c_float,ct.c_int]+[ct.c_float]*5+[ct.c_int]
lib.optics.restype=None
def section(file,a,b):
 s=file.read_text();return s[s.index(a):s.index(b,s.index(a))]
SHADE='#020813'
exec(section(v/'cut.py',"F='#F8FAFF'","@functools.lru_cache(None)"))
exec(section(sh/'finish.py',"def stroke(","def logo("))
exec(section(sh/'travel.py','def gradient(','def frame('))
exec(section(sh/'travel.py','def wipe(','r=np.random.default_rng'))
exec(section(p/'prism.py','def optic(','def cap('))
exec(section(p/'prism.py','def print_copy(','def launch('))
exec(section(p/'prism.py','def river(','def scanner('))
travel=sys.modules[__name__]
stub=lib
sfile=Path(os.environ.get('MTR_SKY',str(Path.cwd().parent/'Promo/Velocity/source/sky.png')))
sky=np.asarray(Image.open(sfile).convert('RGB'))
assert sky.shape==(1080,8192,3)
keys='byd hkt hkt2 dlold ccold whsky cc54 cdsky dl202'.split()
speeds=[25,40,40,45,60,60,60,60,60]
tracks=[2,1,1,1,1,3,1,3,1]
start=time.monotonic()
for cell,key in enumerate(keys):
 if '--only' in sys.argv and key not in sys.argv:continue
 folder=d/'frames'/key
 folder.mkdir(exist_ok=True)
 env=d/f'{cell}.env'
 if not env.is_file() or env.stat().st_size != 4608*1640*4*3:sp.check_call([d/'vox',d,str(cell)])
 stock=np.memmap(d/'frames'/(key+'.buf'),dtype='u1',mode='r')
 bg=np.memmap(env,dtype='u1',mode='r')
 if not (stock.size==3840*2160*8 and bg.size==4608*1640*4*3):raise RuntimeError(key)
 for j,f in samples(key):
  if '--test' in sys.argv and j!=12:continue
  out=folder/f'{j:03}.png'
  if out.is_file() and '--force' not in sys.argv:continue
  q=cell*24+f
  dist=21.25+sum(speeds[:cell])/9+speeds[cell]*f/216
  lens.frame(pix,stock,sky,tracks[cell],dist,speeds[cell],strong(f,10),cell/154,(96+q)/60,int(key in ('hkt','hkt2')),4,1-smooth(q/29.),0.,0,q/216)
  river('all',q,216)
  lib.expose(pix,bg,stock,q,24,cell)
  fastpng.save(out.with_suffix('.part'),pix[:,:,2::-1].copy())
  out.with_suffix('.part').replace(out)
  if j in (0,12,23):print(key,j,f,round(time.monotonic()-start,1),flush=True)
