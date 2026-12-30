# SPDX-License-Identifier: AGPL-3.0-only
"""Rebuild street shots from the Shift vehicle shader and Focus street designs."""
import os,sys,time,types,ctypes as ct,subprocess as proc,gc
from pathlib import Path
from PIL import Image
import numpy as np
import skia as sk
import moderngl as gl
from math import *
d=Path(__file__).resolve().parent
project=Path.cwd()/'Promo'
street=project/'Prism/Focus/source/street'
os.environ.update(FOCUS_STREET=str(d),SHIFT_TMP=str(d))
sys.path.insert(0,str(street))
import crane as rig
from diorama import *
W,H=3840,2160
ctx=gl.create_standalone_context(backend='egl'); ctx.gc_mode='auto'
print(ctx.info['GL_RENDERER'],flush=True)
assert 'intel' in ctx.info['GL_RENDERER'].lower() and ctx.max_samples>=4
# Keep the Shift car shader but use the same multisampled depth buffer for both layers.
shift=(project/'Shift/source/street.py').read_text()
def section(text,a,b): return text[text.index(a):text.index(b,text.index(a))]
shader=section(shift,'sun=[-.52','ctx=gl.')+section(shift,'env=Image.open','skyprogram=ctx.')+section(shift,'def unit(q)','world=build(')+section(shift,'def loadtrain(k)','cam=CubicSpline')
shader=shader.replace('1280,1280','3072,3072').replace('tex.build_mipmaps(0,3)','tex.build_mipmaps(0,4);tex.anisotropy=16.')
shader=shader.replace('960.,540.','1920.,1080.').replace('uniform float nose;','uniform float nose; uniform vec3 grade,ambient;')
shader=shader.replace('color=vec4(c,a);','''float g=dot(c,vec3(.21,.72,.07));
float head=1.-smoothstep(.15,.74,gl_FragCoord.y/2160.);
vec3 halo=max(vec3(0.),c-.40)*smoothstep(.69,1.,max(c.r,max(c.g,c.b)))*smoothstep(.38,.88,g);
c+=halo*.34*(1.05-g);
c=c*grade+ambient*(.037+.045*g)+vec3(1.,.82,.62)*head*.02;
c=mix(c,ambient,.065*head);
color=vec4(c.bgr,a);''')
ns={**globals(),'fine':rig.fine,'urban':rig.load('Urban'),'metro':rig.load('Metro')}
exec(shader,ns)
class Stock:
 def __init__(self,ctx): self.key=None
 def prepare(self,k):
  if self.key==k: return
  if self.key is not None:
   self.stock=self.glass=self.tex=None
   gc.collect();ctx.gc()
  self.tex,self.stock,self.glass=ns['loadtrain'](k)
  self.key=k
 def draw(self,i,ambient):
  j=i//24;vp,z,e=rig.camera(i)
  prog=ns['program'];sp=ns['sp']
  origin=np.array([0,0,floor(z/8)*8-5])
  light=np.diag([1/38,1/38,-1/190,1])@rig.view(origin+ns['sun']*80,origin)
  ns['sf'].use();ns['sf'].clear()
  ctx.enable_only(gl.DEPTH_TEST)
  rig.set_matrix(sp,'light',light)
  sp['dz'].value=z
  self.stock[1].render()
  fb.use()
  self.tex.use(0);ns['ref'].use(1);ns['sm'].use(2)
  rig.set_matrix(prog,'light',light);rig.set_matrix(prog,'vp',vp)
  prog['eye'].value=tuple(e)
  prog['nose'].value=z;prog['dz'].value=z
  prog['grade'].value=(.95,.90,.89) if j in (0,1,2) else (.82,.85,.975) if j in (11,12,15) else (.887,.94,.99)
  prog['ambient'].value=ambient
  self.stock[0].render()
  ctx.enable(gl.BLEND);ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE
  self.glass[0].render()
  ctx.disable(gl.BLEND)
here=street
unit,view,camera,set_matrix=rig.unit,rig.view,rig.camera,rig.set_matrix
focus=(street/'render.py').read_text()
content=section(focus,'fb=ctx.simple','  fb.read_into(')
content=content.replace('1536,1536','3072,3072').replace('components=4)','components=4,samples=4)').replace("fragment_shader=(here/'lit.frag').read_text()","fragment_shader=(here/'lit.frag').read_text().replace('960.,540.','1920.,1080.')").replace('stock.draw(i,memoryview(P.pix),','stock.draw(i,')
exec(content.replace('quad','background_quad'))
out=ctx.simple_framebuffer((W,H),components=4)
pix=np.empty((H,W,4),dtype='u1')
spare=np.empty_like(pix)
# Supersample Prism effects in original screen coordinates.
g=(project/'Prism/source/glass.cpp').read_text()
g=g.replace('W=1920,H=1080','W=3840,H=2160').replace('1918.99f','3838.99f').replace('1078.99f','2158.99f')
g=g[:g.index('extern "C" void drops')]
g=g.replace('float h=abs(f((x+y*.48f)/8)-.5f),j=abs(f((y-x*.48f)/8)','float h=abs(f((x+y*.48f)/16)-.5f),j=abs(f((y-x*.48f)/16)').replace('p+2.2f,q+2','p+4.4f,q+4').replace('p+2.2f,q-2','p+4.4f,q-4')
if not (d/'glass.so').exists() or (d/'glass.cpp').read_text()!=g:
 (d/'glass.cpp').write_text(g)
 proc.check_call(['g++','-shared','-fPIC','-O3','-fopenmp','-ffast-math','-march=native','-std=c++17',str(d/'glass.cpp'),'-o',str(d/'glass.so')])
lens=ct.CDLL(str(d/'glass.so'))
lens.optics.argtypes=[ct.c_void_p]*2+[ct.c_int]*3+[ct.c_float]*5+[ct.c_int]
lens.optics.restype=None
def optic(mode,n,count,z,r,x,y,a):
 spare[:]=pix
 lens.optics(pix.ctypes.data,spare.ctypes.data,mode,n,count,z,r,2*x,2*y,a,2)
travel=types.SimpleNamespace(sample=sk.SamplingOptions(sk.FilterMode.kLinear))
ICE='#56F6FF';APR='#FF6637';SHADE='#020813'
pr=(project/'Prism/source/prism.py').read_text()
exec(section(pr,'def strong(','def length('))
exec(section((project/'Velocity/source/cut.py').read_text(),'clamp=lambda t:','@functools.lru_cache'))
exec(section((project/'Shift/source/travel.py').read_text(),'def glow2(','sample=sk.'))
exec(section(pr,'def slices('," if name=='depot':").replace('cv.drawImage(pic,0,0,travel.sample)','cv.scale(.5,.5);cv.drawImage(pic,0,0,travel.sample)').replace('W','1920').replace('H,','1080,').replace(',H)',',1080)'))
def develop(i):
 global surf,cv
 ctx.copy_framebuffer(out,fb)
 out.read_into(pix,components=4,alignment=1)
 surf=sk.Surface.MakeRasterDirect(sk.ImageInfo.MakeN32Premul(W,H),pix,pix.strides[0])
 cv=surf.getCanvas();cv.scale(2,2)
 j=i//24;k=i%24;p=(k-11.5)/24
 if j in (0,1,2,3,9,10,11,13,14,15):glow2(1781-480*p,260+105*p,1094,574,'#ffcc88' if j!=15 else '#ff67cd',.14)
 if j in (11,12,15):glow2(1536-k*33,218,870,211,'#82dfff',.13)
 if i<285 or i>=318:ext('street',i,384)
 assert ctx.error=='GL_NO_ERROR'
 return pix
png_source=d/'print.cpp'
if not (d/'print.so').exists() or (d/'print.so').stat().st_mtime<png_source.stat().st_mtime:
 proc.check_call(['g++','-std=c++17','-O3','-march=native','-fPIC','-shared',str(png_source),'-o',str(d/'print.so'),'-l:libdeflate.so.0'])
writepng=ct.CDLL(str(d/'print.so')).pngOut
writepng.argtypes=[ct.c_char_p,ct.c_void_p,ct.c_int,ct.c_int]
writepng.restype=ct.c_int
start=time.monotonic()
for j,key in enumerate(rig.seq):
 if '--trial' in sys.argv and j not in (0,2,5,8,11,12,15):continue
 folder=d/'frames'/key
 folder.mkdir(exist_ok=True,parents=True)
 if all((folder/f'{q:03}.png').is_file() for q in range(24)):continue
 stage=Set(j);stock.prepare(key)
 for q in ([11] if '--trial' in sys.argv or '--sample' in sys.argv else range(24)):
  path=folder/f'{q:03}.png'
  if path.exists():continue
  i=24*j+q
  stage.frame(i);im=develop(i)
  tmp=path.with_suffix('.tmp')
  if writepng(os.fsencode(tmp),im.ctypes.data,W,H): raise OSError(tmp)
  tmp.replace(path)
  if q in (0,11,23):print(i,key,round(time.monotonic()-start,1),'sec',flush=True)
 stage.release()
