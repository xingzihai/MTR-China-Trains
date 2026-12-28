"""Ten ink landscapes and four miniature night stages on the original moving cameras.
Requires the original Velocity/Shift/Prism PYTHONPATH and caches described in Atlas.
Usage: python3 film.py test, or python3 film.py short all
"""
from pathlib import Path
import sys,os,time,ctypes as ct,subprocess as sp
import numpy as np
root=Path(__file__).resolve().parent
prism=root.parents[2]/'source'
review=root.parents[2]/'Review'/'source'
sys.path.insert(0,str(prism))
from prism import travel,detail,pix,stamp
import ink as K
out=Path(os.environ.get('ATLAS_INK','/tmp/patlas/ink'));out.mkdir(exist_ok=True,parents=True)
C=(prism/'ink.cpp').read_text()
def patch(x,y):
 global C
 assert x in C,x
 C=C.replace(x,y,1)
def make():
 global C
 patch('struct col {','#include "terrain.h"\nstruct col {')
 patch('float run,float enter,float pop)','float run,float enter,float pop,const U *atlas,int place,float sunfade)')
 patch('float lift=',"""if(t<0)zoom=1.016f+.083f*smooth(1+t/.315f);
  float lift=""")
 C=C[:C.index("    float ratio=")]+"""
    shade=backdrop(atlas,place,fx,fy,phase,t,speed,wave,thread,n,brush[idx]-127);
    if(y<430&&birds[idx]&&place!=4)
      shade=mix(shade,ink,birds[idx]/300.f);
    if(sunfade>.001f){
      float px=place==13?1260+phase*72:282-sunfade*74,py=place==13?173:261+sunfade*159;
      float r=sqrtf(sq(fx-px)+sq(fy-py));
      float p=gloss((fy-py)/293.f);
      float v=sat(lum(shade)/226);
      C hue=mix(C{47,31,93},C{255,112,63},p);
      C horizon=hue*(v*.856f)+C{14,12,42}+C{151,54,14}*(p*gloss((fx-px)/165.f));
      if(place!=13)horizon=mix(horizon,ivory,smooth((87-r)*.58f));
      else horizon=mix(horizon,shade,.62f);
      horizon=horizon*(1.f-.47f*smooth((fy-582.f)/79.f));
      shade=mix(shade,horizon,sunfade*.88f);
    }
"""+C[C.index('    float h=1.6f+py*c.barD;'):]
 patch('    shade=mix(shade,v,alpha);',"""    const C sky=art(atlas,place,sat(.5f+g[1]/649.f-phase*.018f),sat(fy*.00094f));
    float refl=sat(g[2]/236.f);
    v=mix(v,sky,refl*(.089f+.123f*gloss((fy-373.f)/128.f)));
    v=v+C{92,43,22}*(sunfade*gloss((fy-411.f)/371.f));
    shade=mix(shade,v,alpha);""")
 patch("shade=shade+C{1,1,1}*(n*11.f)","shade=shade+C{1,1,1}*(n*8.f)")
 R=(review/'wash.py').read_text()
 C+='\nextern "C" void roll'+R.split('extern "C" void roll',1)[1].split('"""',1)[0]
 f=out/'lens.cpp';so=out/'lens.so'
 if not so.exists() or not f.exists() or f.read_text()!=C or so.stat().st_mtime<(root/'terrain.h').stat().st_mtime:
  f.write_text(C)
  sp.run(['g++','-I',root,'-O3','-ffast-math','-march=native','-shared','-fPIC','-std=c++17',f,'-o',so],check=True)
 return ct.CDLL(str(so))
lib=make()
arr=np.ctypeslib.ndpointer(dtype=np.uint8,flags='C_CONTIGUOUS')
lib.paint.argtypes=[arr]*8+[ct.c_float]*8+[arr,ct.c_int,ct.c_float]
lib.develop.argtypes=[arr]*3
lib.petals.argtypes=[arr,ct.c_float,ct.c_float]
lib.roll.argtypes=[arr]*4+[ct.c_float]
lib.plate.argtypes=[arr,arr,ct.c_int,ct.c_int]
lib.roll.restype=lib.paint.restype=lib.petals.restype=lib.develop.restype=lib.plate.restype=None
atlas=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-nostdin','-threads','1','-i',root/'china.png','-filter_threads','1','-pix_fmt','rgb24','-f','rawvideo','-']),dtype='u1').reshape(1254,1254,3)
paper=np.load(K.tmp/'paper.npy')
hills=np.load(K.tmp/'hills.npy')
W,H=1920,1080
brush=K.byte(128+K.cloud(W,H,13,25,6)*61+K.noise(W,H,5,1020)*22)
boat=K.skiff()
keys=['25g','hxd1c','sz11','hxd3c','cd18','25k','25t','df4d','gz18','cr200j','qz25t','hxd3d','ss9g','ss8']
img=np.empty((H,W,3),'u1');car=np.empty((H,W,4),'u1')
oldkey=''
def inkframe(ver,i):
 global raw,oldkey
 cars=K.story[ver];cnt=24*len(cars)
 k=cars[i//24] if i>=0 else 'hxd3c'
 if k!=oldkey:
  raw=np.memmap(K.cache/(k+'.buf'),dtype='u1',mode='r',shape=(2,H,W,4))
  lib.develop(car,raw,paper);oldkey=k
 phase=i%24/24
 dist=sum(K.speed[a]/9 for a in cars[:i//24])+K.speed[k]/9*phase if i>=0 else 120*i/216
 speed=K.speed.get(k,120)
 pg=max(0,i/(cnt-1));sf=np.clip(1-(cnt-i-1)/19,0.,1.)
 lib.paint(img,car,raw,paper,hills,K.cranes(i/60),boat,brush,dist,speed/3.6,i/60,phase,pg,pg,0.,max(0.,1-phase*3)**2,atlas,keys.index(k) if i>=0 else 4,sf*sf*(3-2*sf))
 lib.petals(img,i/60,dist)
 pix[:,:,2::-1]=img;pix[:,:,3]=255
 j=672 if ver=='short' else 3024
 stamp(ver,'ink' if i>=0 else 'window',i+j,j if i>=0 else 576,j+cnt if i>=0 else 672,True)
 return np.ascontiguousarray(pix[:,:,2::-1])
widx=-1
def window(n):
 global widx
 block=n//24
 if block!=widx:
  k,d,p,ph=detail('short',576+block*24)
  assert keys[block]==k
  lib.plate(travel.sky,atlas,block,int(d*2.15+36))
  widx=block
 travel.local('short',576+n)
 stamp('short','window',576+n,576,672,True)
 shot=np.ascontiguousarray(pix[:,:,2::-1])
 if n>=78:lib.roll(shot,inkframe('short',n-96),paper,brush,(n-78)/17)
 return shot
def encode(ver,test=False):
 from PIL import Image
 start=time.monotonic()
 short=ver=='short'
 cnt=240 if short else 168
 if not test:
  cmd='ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 2 -preset veryfast -g 96 -keyint_min 12 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  p=sp.Popen(cmd+[str(out/(ver+'.mp4'))],stdin=sp.PIPE)
 refs={}
 for n in range(cnt):
  take=(n%24==10 or short and n in (86,92,95) or n==cnt-1)
  if test and not take:continue
  shot=window(n) if short and n<96 else inkframe(ver,n-96 if short else n)
  if take:
   Image.fromarray(shot).resize((704,396),Image.Resampling.LANCZOS).save(out/f'{ver}{n:03d}.jpg',quality=96)
   print(ver,n,round(time.monotonic()-start,2),flush=True)
  if not test:
   p.stdin.write(memoryview(shot))
   if n%24 in (0,10,23):refs[str(n)]=shot[::12,::12].copy()
 if not test:
  p.stdin.close();assert p.wait()==0
  np.savez(out/(ver+'.npz'),**refs)
if __name__=='__main__':
 for ver in ('all','short'):
  if ver in sys.argv or 'test' in sys.argv:encode(ver,'test' in sys.argv)
