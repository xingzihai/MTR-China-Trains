# SPDX-License-Identifier: AGPL-3.0-only
"""Render from repo root using the same UHD vehicle buffers as the coast sequence."""
from pathlib import Path
from filmclock import shot
from math import exp, sin, pi
import csv,sys,subprocess as sp,ctypes as ct,os,random,time
import numpy as np
from PIL import Image
out=Path(__file__).resolve().parent
sys.path.append(str(out.parent/'cards/lib'))
import skia as sk
W,H=3840,2160
N=4
extra='--classic' in sys.argv
build=out/'classic' if extra else out
build.mkdir(exist_ok=True)
p=Path('Promo/Prism/source')
src=Path('film/edit/motion/rain')
root=Path('Promo')
def native():
 # Retain optical coordinates in original scene units. Double both our shading
 # rate and scene sampling resolution, including coordinates in the reflection.
 s=(src/'moist.cpp').read_text()
 s=s.replace('W=1920,H=1080','W=3840,H=2160')
 s=s.replace('float u=(i-959.5f)','float u=(i*.5f-.25f-959.5f)')
 s=s.replace('for(int j=0;j<H;j++){','for(int jy=0;jy<H;jy++){ float j=jy*.5f-.25f;')
 s=s.replace('for(int i=0;i<W;i++){\n   int idx=(j*W+i)*4;', 'for(int ix=0;ix<W;ix++){ float i=ix*.5f-.25f;\n   int idx=(jy*W+ix)*4;')
 s=s.replace('auto &v=cols[i]', 'auto &v=cols[ix]').replace('clamp(1395-j,175,570)','clamp(1395.f-j,175.f,570.f)')
 s=s[:s.index('   // Steel passing')] + s[s.index('   color=(color+V{-6,-6,-5})'):]
 (build/'wet.cpp').write_text(s)
 w=((p.parent/'Focus/source/monsoon/world.hpp' if extra else src/'world.hpp')).read_text().replace('width=2080,height=646,aa=2','width=4160,height=1292,aa=2')
 w=w.replace(')*aa,',')*aa*2,').replace(')*aa,w};',')*aa*2,w};').replace('2500*p.w*radius','5000*p.w*radius')
 w=w.replace('aa*540.f','aa*1080.f').replace('.006f*x+alt','.003f*x+alt')
 w=w.replace('y+=4)for(int x=2;x<width-4;x+=4)','y+=8)for(int x=2;x<width-4;x+=8)').replace('8.2f,pt.color','16.4f,pt.color')
 w=w.replace('inline Pixel get(int layer,float x,int y)const{','inline Pixel get(int layer,float x,float v)const{ x*=2;int y=clamp(int(v*2),0,height-1);')
 w=w.replace('int row=y<=595.f?int(y):max(2,(int)(1189-y));','float row=y<=595.f?y:max(2.f,1189.f-y);')
 (build/'world.hpp').write_text(w)
 t=(p/'glass.cpp').read_text()
 t=t.replace('W=1920,H=1080','W=3840,H=2160').replace('1918.99f','3838.99f').replace('1078.99f','2158.99f')
 t=t.replace('float beacon=960+(1380-y)*axe;', 'float beacon=1920+(2760-y)*axe;')
 t=t.replace('fno<23?beacon-x:-3000', 'fno<23?.5f*(beacon-x):-3000')
 t=t.replace('int(y/step)][int(x/step)','int(.5f*y/step)][int(.5f*x/step)').replace('dx=(x-drop.x)/drop.s,dy=(y-drop.y)/drop.s','dx=(.5f*x-drop.x)/drop.s,dy=(.5f*y-drop.y)/drop.s')
 t=t.replace('x-32*dx,y-28*dy','x-64*dx,y-56*dy')
 # Preserve subframe droplet velocity while the scanner crosses the windshield.
 t=t.replace('int fno,int type','float fno,int type')
 (build/'glass.cpp').write_text(t)
 for f in ('wet','glass'):
  name=build/(f+'.so')
  sp.run(['g++','-O3','-std=c++17','-march=native','-fPIC','-shared','-ffast-math','-fopenmp',str(build/(f+'.cpp')),'-o',str(name)],check=True)
if '--build' in sys.argv or not (build/'glass.so').exists():native()
lens=ct.CDLL(str(build/'wet.so'))
stub=ct.CDLL(str(build/'glass.so'))
ptr=np.ctypeslib.ndpointer(dtype=np.uint8,flags='C_CONTIGUOUS')
I,F=ct.c_int,ct.c_float
lens.frame.argtypes=[ptr,ptr,ptr,I]+[F]*5+[I]*2+[F]*2+[I,F]
stub.optics.argtypes=[ptr,ptr]+[I]*3+[F]*5+[I]
stub.drops.argtypes=[ptr,ptr,F,I,F,I]
lens.frame.restype=stub.optics.restype=stub.drops.restype=None
pix=np.empty((H,W,4),'u1')
spare=np.empty_like(pix)
sky=np.zeros(1,dtype='u1')
info=sk.ImageInfo.Make(W,H,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType)
surf=sk.Surface.MakeRasterDirect(info,pix)
cv=surf.getCanvas();cv.scale(2,2)
nt=N
def clip(path,A,B):
 t=path.read_text();s=t[t.index(A):t.index(B,t.index(A))]
 exec(compile(s,str(path),'exec'),globals())
clip(root/'Velocity/source/cut.py','clamp=lambda','@functools.lru_cache')
clip(root/'Shift/source/travel.py','r=np.random.default_rng(222)','def local')
clip(p/'prism.py','def blizzard(n):','# Full-width montage')
with open(root/'Prism/逐拍表.tsv',encoding='utf-8-sig') as file:
 v=[int(r[5]) for r in list(csv.reader(file,delimiter='\t'))[1:]]
 assert len(v)==154
black='#02060F'
clip(root/'Shift/source/travel.py','def gradient(','sample=sk.SamplingOptions')
clip(root/'Shift/source/travel.py','def wipe(','r=np.random.default_rng(222)')
start=time.monotonic()
pairs=list(zip('tj1 cc1 nj1 wh2 heb1 wl1 wu2 xm1'.split(),range(8))) if extra else [('tpyel',0),('tp381',2),('khred',3)]
for beat,(key,city) in enumerate(pairs):
 N=nt=4
 folder=out/'frames'/key;folder.mkdir(exist_ok=True,parents=True)
 vehicle=np.memmap(out/'frames'/(key+'.buf'),mode='r',dtype='u1')
 assert vehicle.size==8*W*H
 idx=77+(beat if extra else [0,1,6][beat])
 dist=21.25+sum(v[:idx])*.4/3.6 + (0 if extra else -1 if beat==0 else 1)*80*.4/3.6
 end=len(shot(key))
 for num,f in shot(key):
  if '--sample' in sys.argv and num not in ([end//2,end-2,end-1] if key=='xm1' else [end//2]):continue
  name=folder/f'{num:03d}.png'
  if name.exists():continue
  n=beat*24+f if extra else [0,48,144][beat]+f
  q=n if extra else [0,36,132][beat]+f
  u=q/192.
  total=1944+n
  amount=(1-clamp(f/10))**2
  lens.frame(spare,vehicle,sky,2 if key=='wu2' else 0,dist+1633+80*f/216,80,amount,idx/154,total/60.,0,N,0.,0.,1,(city*24+f)/192)
  stub.optics(pix,spare,0,int(q),192,1.19-.14*sin(u*pi),2.83*sin(u*2*pi),1668,1076,amount*.3,N)
  weather(total/60,True,.98)
  blizzard(total)
  for flash in (.22,.72):shade(0,0,1920,1080,'#AEDCFF',.27*exp(-abs(u-flash)*46),0)
  if extra and q>181:wipe((q-193)/48)
  image=Image.frombytes('RGB',(W,H),pix.tobytes(),'raw','BGRX')
  temp=name.with_suffix('.tmp')
  import fastpr;fastpr.image(temp,image)
  temp.replace(name)
  if num in (0,end//2,end-1):print(key,num,round(time.monotonic()-start,1),'sec',flush=True)
