"""PRISM. Rival trains, paired ink panels and impact frame.
Run from the MTR directory: python3 Promo/Prism/source/comic.py short all
Inputs: two clean moving plates rendered by Promo/Shift/source/race.py and Fine/Rail.
A geometry matte is projected with the original camera. No text or soundtrack.
"""
import os,sys,time,ctypes as ct,subprocess as sp
from pathlib import Path
from functools import lru_cache
from math import *
import numpy as np
from PIL import Image
import av
from av.video.reformatter import Colorspace
src=Path(__file__).resolve().parent
out=Path(os.getenv('PRISM_TMP','/tmp/prism'))/'comic'
out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(src.parents[1]/'Shift/source'))
os.environ.setdefault('LP_NUM_THREADS','1')
os.environ.setdefault('PYTHONDONTWRITEBYTECODE','1')
from race import context
from race import gl,vehicles,cars,preview,breakdown,proj,fleet
ctx=context
W,H=1920,1080
plate=Path(os.getenv('SHIFT_TMP','/tmp/shift'))/'race'
shade=ctx.program(vertex_shader="""#version 330
uniform mat4 vp;
in vec3 pos;
uniform vec3 off;
void main(){gl_Position=vp*vec4(pos+off,1.);}
""",fragment_shader="""#version 330
uniform float who;
out float frag;
void main(){frag=who;}
""")
maskfb=ctx.simple_framebuffer((W,H),components=1)
@lru_cache(4)
def model(key,allcars):
 names=[e['id'] for e in cars[key]['formation'][:8 if allcars else 2]]
 mesh,atlas=preview.train(vehicles,names);atlas.close()
 v=mesh[:,:15].reshape(-1,3,5)[:,:,:3]
 area=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=-1)
 valid=(mesh[:,18]!=12)&(area>np.where(v[:,0,2]<-51,.024,.00016))
 buf=ctx.buffer(np.ascontiguousarray(v[valid],dtype='f4'))
 preview.obj.cache_clear()
 return ctx.vertex_array(shade,[(buf,'3f','pos')])
def matte(ver,i):
 k=fleet[ver][i//24]
 st,t,base,gap,eye,tar,ang,roll=breakdown(ver,i)
 vp,D,X,Y=proj(eye,tar,ang,roll)
 maskfb.use();maskfb.clear(0,0,0,0,depth=1.);ctx.enable_only(gl.DEPTH_TEST)
 shade['vp'].write(vp.T.astype('f4').tobytes())
 for key,x,z,code in [(k,0.,base,1.),('crh380d',-5.8,base+gap,.5)]:
  shade['off'].value=(x,0.,z)
  shade['who'].value=code
  model(key,ver=='all').render()
 # Read from bottom to top. All dimensions in unscaled plate pixels.
 matte=np.frombuffer(maskfb.read(components=1,alignment=1),np.uint8)
 def uv(x,y,z):
  p=vp@np.array([x,y,z+base,1])
  return p[:2]/p[3]*[960,-540]+[960,540]
 def guide(x,y):
  A=uv(x,y,0)
  B=uv(x,y,-3)
  C=uv(x,y,-13)
  t=(A-B)/np.linalg.norm(A-B)
  half=abs(t[0]*(uv(x+.05,y,0)-A)[1]-t[1]*(uv(x+.05,y,0)-A)[0])
  ratio=half/abs(t[0]*(uv(x+.05,y,-13)-C)[1]-t[1]*(uv(x+.05,y,-13)-C)[0])
  slope=(1-1/ratio)/max(.1,np.linalg.norm(C-A))
  return [*A,*t,half,slope]
 R=uv(0.,1.87,-1.7);L=uv(-5.8,1.87,gap-1.7)
 guides=np.array([*R,*L,*guide(1.63,.145),*guide(-1.63,.145)],'f')
 return matte,guides
def compile_code():
 sp.check_call(['g++','-O3','-std=c++17','-fPIC','-shared','-march=native','-ffast-math',str(src/'comic.cpp'),'-o',str(out/'comic.so')])
bins=out/'comic.so'
if not bins.exists() or bins.stat().st_mtime<(src/'comic.cpp').stat().st_mtime:compile_code()
lib=ct.CDLL(str(bins))
ptr=np.ctypeslib.ndpointer(dtype='uint8',flags='C_CONTIGUOUS')
lib.draw.argtypes=[ptr,ptr,ptr,np.ctypeslib.ndpointer(dtype='float32',flags='C_CONTIGUOUS'),ct.c_int,ct.c_int]
lib.draw.restype=None
def produce(ver,indices=None):
 t0=time.monotonic()
 final=indices is None
 total=288 if ver=='short' else 480
 if final:
  pipe=sp.Popen(['ffmpeg','-y','-nostdin','-v','error','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080','-framerate','60','-i','-','-an','-filter_threads','1','-vf','scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p','-c:v','libx264','-threads','1','-preset','veryfast','-crf','12','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(out/(ver+'.mp4'))],stdin=sp.PIPE)
 film=av.open(str(plate/(ver+'.mp4')))
 st=film.streams.video[0];st.thread_count=1
 assert st.frames==total
 output=np.empty((H,W,3),np.uint8)
 for i,f in enumerate(film.decode(st)):
  if not final and i not in indices:continue
  mattebuf,guide=matte(ver,i)
  rgb=f.to_ndarray(format='rgb24',src_colorspace=Colorspace.ITU709)
  lib.draw(output,rgb,mattebuf,guide,i,int(ver=='all'))
  if final:pipe.stdin.write(memoryview(output))
  if (not final) or i%24==10:
   Image.fromarray(output).resize((848,477),Image.Resampling.LANCZOS).save(out/f'{ver}-{i:03d}.jpg',quality=97,subsampling=0)
   print(ver,i,fleet[ver][i//24],round(time.monotonic()-t0,2),flush=True)
 film.close()
 if final:
  assert i+1==total
  pipe.stdin.close();assert pipe.wait()==0
if __name__=='__main__':
 for ver in sys.argv[1:]:
  args=ver.split(':')
  produce(args[0],None if len(args)==1 else list(map(int,args[1].split(','))))
