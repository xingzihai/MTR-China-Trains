# SPDX-License-Identifier: AGPL-3.0-only
"""Native 2160p adaptation of Focus's elevation, horizon and water passes.
Run from the MTR-China-Trains root, after ../coast/mesh.py has generated
the eight 4K model buffers from Fine/Urban. No HUD is baked into this stage.
"""
from pathlib import Path
from math import *
from filmclock import shot
import os,sys,time,csv,subprocess as sp,ctypes as ct
import numpy as np
import skia as sk
from PIL import Image
out=Path(__file__).resolve().parent
here=Path.cwd()/'Promo/Prism/Focus/source/pass'
sys.path.insert(0,str(here))
from neighborhood import towns,rgb
def section(path,a,b):
 s=Path(path).read_text()
 return s[s.index(a):s.index(b,s.index(a))]
def build():
 ns=dict(here=here)
 exec(section(here/'pan.py','source=(here.parents',"(work/'pass.cpp')"),ns)
 c=ns['source']
 # Doubling pixel density does not change the dolly's field of view.
 for a,b in [
 ('W=1920,H=1080','W=3840,H=2160'),
 ('tw=1920,th=880','tw=3840,th=1760'),
 ('float sunx[1920]','float sunx[3840]'),
 ('glow((i-lumx)*.0038f)','glow((i*.5f-.25f-lumx)*.0038f)'),
 ('int(750-4.45f*(z-128)+metresHere*44.f)','int(2*(750-4.45f*(z-128)+metresHere*44.f))'),
 ('float u=(i-959.5f)','float u=(i*.5f-.25f-959.5f)'),
 ('for(int j=0;j<H;j++){','for(int jy=0;jy<H;jy++){ float j=jy*.5f-.25f;'),
 ('int row=clamp(int(j+offy[tile])','int row=clamp(jy+2*offy[tile]'),
 ('int((j-267.f)*1.39f+113.f)','int(2*((j-267.f)*1.39f+113.f))'),
 ('for(int i=0;i<W;i++){\n   int idx=(j*W+i)*4;','for(int px=0;px<W;px++){float i=px*.5f-.25f;\n   int idx=(jy*W+px)*4;'),
 ('auto &v=cols[i]','auto &v=cols[px]'),('int ix=i;','int ix=px;'),
 ('sunx[i]*','sunx[px]*'),('suny*sunx[i]','suny*sunx[px]'),
 ('int ex=clamp(int(reflectX)','reflectX*=2; int ex=clamp(int(reflectX)'),
 ]:
  assert a in c,a
  c=c.replace(a,b)
 c=c.replace('sunx[px]=glow','sunx[i]=glow')
 sky=(here/'sky.cpp').read_text()
 for a,b in [
 ('for(int y=0;y<880;y++){','for(int py=0;py<1760;py++){float y=py*.5f-.25f;'),
 ('int yr=y;', 'int yr=py;'),
 ('clamp(1192-y+int(6.f*sinf(y*1.1f+phase*.053f)),1,591)','clamp(2385-py+int(12.f*sinf(y*1.1f+phase*.053f)),1,1182)'),
 ('for(int x=0;x<1920;x++){','for(int px=0;px<3840;px++){float x=px*.5f-.25f;'),
 ('(879-y)*1920+x','(1759-py)*3840+px'),
 ('y*1920+x','py*3840+px'),
 ('clamp(x+dx,1,1918)','clamp(px+2*dx,1,3838)'),
 ('yr*1920+xx','yr*3840+xx')
 ]:
  assert a in sky,a
  sky=sky.replace(a,b)
 (out/'horizon.cpp').write_text(c+sky)
 sp.run(['g++','-O3','-march=native','-fopenmp','-ffast-math','-shared','-std=c++17','-fPIC',str(out/'horizon.cpp'),'-o',str(out/'horizon.so')],check=True)
if '--build' in sys.argv or not (out/'horizon.so').is_file():build()
if '--compile' in sys.argv:quit()
exec((here/'draw.py').read_text().replace('size=1920,880','size=3840,1760').replace('aa=0','aa=4').replace('2048,2048','4096,4096').replace("ctx.gc_mode='auto'",'''assert 'Intel' in ctx.info['GL_RENDERER']
print(ctx.info['GL_RENDERER'],flush=True)
ctx.gc_mode='auto'
'''))
keys='lr5 sy ha hs njql ts gzhp sytr'.split()
warm=['FFE7CE','FFF1D9','FFEDCB','FFEFBA','FFE1AA','FFB078','FFE6B0','FF9C66']
air=['DBBAAA','CDE3FD','CBD6A1','B8E4FE','F3BD82','FFA177','CDDCB2','E56E7E']
with Path('Promo/Shift/逐拍表.tsv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f,delimiter='\t'))[1:]
assert [r[-1] for r in rows[29:37]]==keys
sc=ct.CDLL(str(out/'horizon.so'))
ptr=np.ctypeslib.ndpointer(dtype='u1',flags='C_CONTIGUOUS')
I,F=ct.c_int,ct.c_float
sc.horizon.argtypes=[ptr,ptr,I,F]
sc.frame.argtypes=[ptr,ptr,ptr,I]+[F]*5+[I]*2+[F]*2
sc.horizon.restype=sc.frame.restype=None
pix=np.empty((2160,3840,4),'u1')
bg=np.empty((1760,3840,3),'u1')
info=sk.ImageInfo.Make(3840,2160,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType)
surf=sk.Surface.MakeRasterDirect(info,pix)
cv=surf.getCanvas();cv.scale(2,2)
black='#02060F'
exec(section('Promo/Velocity/source/cut.py','clamp=lambda','@functools.lru_cache'))
exec(section('Promo/Shift/source/travel.py','def gradient(','sample=sk.SamplingOptions'))
exec(section('Promo/Shift/source/travel.py','def wipe(','def local'))
t=time.monotonic()
for j,k in enumerate(keys):
 if '--only' in sys.argv and k not in sys.argv:continue
 stage=Stage(towns(j),rgb(warm[j]),rgb(air[j]),j in (2,3,5,7))
 vehicle=np.memmap(out/'frames'/(k+'.buf'),dtype='u1',mode='r')
 assert vehicle.size==3840*2160*8
 dest=out/'frames'/k;dest.mkdir(exist_ok=True)
 for idx,i in shot(k):
  if '--sample' in sys.argv and idx!=len(shot(k))//2:continue
  file=dest/f'{idx:03d}.png'
  if file.exists() and '--force' not in sys.argv:continue
  sc.horizon(stage.frame(i),bg,j,i)
  n=792+j*24+i
  d=21.25+sum(int(q[5])/9 for q in rows[:29+j])+70*i/216
  sc.frame(pix,vehicle,bg,1,d,70.,(1-clamp(i/7))**2,.11+j*.076,i,0,1,float(j),0.)
  if k=='sy':weather(n/60,False,.6)
  if n>=977:wipe((n-985)/42,.87)
  im=Image.frombuffer('RGBA',(3840,2160),pix,'raw','BGRA',0,1).convert('RGB')
  import fastpr;fastpr.image(file.with_suffix('.part'),im)
  file.with_suffix('.part').replace(file)
  if idx==len(shot(k))//2:im.resize((960,540),Image.Resampling.LANCZOS).save(out/(k+'.jpg'),quality=95)
  if idx in (0,len(shot(k))//2,len(shot(k))-1):print(k,idx,stage.num,round(time.monotonic()-t,2),flush=True)
 stage.release()
