# SPDX-License-Identifier: AGPL-3.0-only
"""Five 130 km/h matching angles for the 120–145 km/h intercut.
Run from project root with the original Fine and Promo sources on disk.
COAST_TMP optionally points to another output directory.
"""
from pathlib import Path
import os,sys,time
from math import atan2, sin, cos, degrees
import numpy as np
from subprocess import Popen, PIPE
base=Path.cwd()/'Promo/Prism/Island/source/coast'
sys.path.insert(0,str(base))
out=Path(os.environ.setdefault('COAST_TMP',str(Path(__file__).resolve().parent)))
import uhdshot as camera
def track(i,q):
 speed=130
 p=(q-11.5)*speed/216.
 yaw=atan2(8.9,11.7)-atan2(335.,2500.)
 eye=np.array([8.9,1.60,11.7+p])
 aim=eye+np.array([-sin(yaw),0.,-cos(yaw)])
 return eye,aim,2*degrees(atan2(960.,2500.)),0.,p,speed
camera.camera=track
orig_proj=camera.proj
def proj(*args):
 vp,D,X,Y=orig_proj(*args)
 # Velocity's off-axis principal point. Use the same displaced ray for the sea.
 vp[1]-=(56.5/540.)*vp[3]
 return vp,D+Y*(56.5/540.),X,Y
camera.proj=proj
orig_build=camera.stationset.build
def build(key):
 b,top,haze,sun,coat=orig_build(key)
 if key=='emu900': b[:,0]-=4
 if key=='temu1000':
  b[:,0]-=6
  b[:,1]-=2
 if key=='emu3000':
  # Light the inset facade panes, level trims, and spire separately.
  panes=np.isclose(b[:,4],.65)&np.isclose(b[:,5],.14)
  b[panes,9]=.96
  warm=panes&(np.sin(b[:,0]*15.+b[:,1]*9.)>.05)
  b[warm,6:9]=[1.,.76,.43]
  tower=(np.isclose(b[:,2],-172)&np.isclose(b[:,4],.12))
  b[tower,6:10]=[.19,.87,.83,.78]
  rims=np.isclose(b[:,3],.37)&np.isclose(b[:,4],.56)
  b[rims,6:10]=[1.,.84,.57,1.]
  # Keep the spire clear of the sun and passing catenary.
  sun=(-.2,.13)
 return b,top,haze,sun,coat
camera.stationset.build=build
for k,top,haze in [
 ('emu800','232552','eb856b'),('emu900','2b3c69','f2ae79'),
 ('temu1000','1b699a','cbd7c7'),('temu2000','404a86','ffb274'),
 ('emu3000','101c50','7985b6')
]:
 old=camera.stationset.settings[k]
 camera.stationset.settings[k]=(top,haze,*old[2:])
import ctypes as ct
def render_land(i,q,land):
 eye,target,fov,roll,*_=track(i,q)
 vp,D,X,Y=proj(eye,target,fov,roll)
 c,S,L=camera.c,camera.S,camera.L
 L['vp'].write(vp.T.astype('f4').tobytes())
 L['eye'].value=tuple(eye)
 for name,a in zip(['D','X','Y'],[D,X,Y]):
  S[name].value=tuple(a)
 S['viewpoint'].value=tuple(eye)
 vao,count,_,_=land
 camera.fbo.use()
 camera.fbo.clear(depth=1.)
 c.enable(camera.gl.DEPTH_TEST)
 camera.dep.use(5)
 for mirror in [1.,-1.]:
  L['mirror'].value=mirror
  vao.render(vertices=18,instances=count)
 camera.SVA.render(vertices=3)
 c.disable(camera.gl.DEPTH_TEST)
 c.copy_framebuffer(camera.resolve,camera.fbo)
 return camera.plate.read(alignment=1)

lib=ct.CDLL(str(out/'coast.so'))
ptr=np.ctypeslib.ndpointer(dtype='u1',flags='C_CONTIGUOUS')
lib.frame.argtypes=[ptr,ptr,ptr,ct.c_int]+[ct.c_float]*5+[ct.c_int]*2+[ct.c_float]*2+[ct.c_int,ct.c_float]
lib.frame.restype=None
pix=np.empty((2160,3840,4),dtype='u1')
def run():
 t=time.monotonic()
 for i,key in enumerate(camera.keys[:5]):
  if '--only' in sys.argv and not key in sys.argv: continue
  set_=camera.set_dress(i)
  folder=out/'frames'/key
  folder.mkdir(exist_ok=True)
  mesh=np.memmap(out/'frames'/(key+'.buf'),mode='r',dtype='u1')
  assert mesh.size==3840*2160*8
  from acut import samples
  for idx,q in samples(key):
   if '--samples' in sys.argv and idx!=11:continue
   dest=folder/f'{idx:03d}.png'
   if dest.exists() and '--force' not in sys.argv:continue
   world=np.frombuffer(render_land(i,q,set_),dtype='u1')
   assert world.size==3840*2160*4
   p=(q-11.5)*130/216
   m=19.2*58-.7+p
   lib.frame(pix,mesh,world,0,m,130.,max(0,1-q/9)**2,.78,51+i*.8+q/60,0,2,0.,0.,10,(q+.5)/24.)
   im=camera.Image.frombuffer('RGBA',(3840,2160),pix,'raw','BGRA',0,1).convert('RGB')
   im.save(dest.with_suffix('.part'),'PNG',compress_level=1)
   dest.with_suffix('.part').replace(dest)
   if idx in (0,11,len(samples(key))-1):
    im.resize((960,540),camera.Image.Resampling.LANCZOS).save(out/f'{key}-{idx:02d}.png')
    print(key,q,round(time.monotonic()-t,1),flush=True)
  for item in [set_[0],set_[3]]:item.release()
if __name__=='__main__':run()
