"""Refilm the double chase at 1920x1080. MRT writes a second plate for comic separation."""
from pathlib import Path
import sys,os
folder=Path(__file__).resolve().parent
src=folder.parents[2]/'source'
base=src.parents[1]/'Shift/source/race.py'
target=Path('/tmp/pfocus/dash');target.mkdir(exist_ok=True,parents=True)
from surge import pix,spare,dll,data,stamp,save,P
import ctypes as ct
import numpy as np
from PIL import Image
from math import *
import subprocess as sp
def mesh_version():
 s=base.read_text()
 def change(a,b):
  nonlocal s
  assert a in s,a
  s=s.replace(a,b)
 change("out=Path(os.environ.get(\"SHIFT_TMP\",\"/tmp/shift\"))/'race'","out=target")
 change("  vp,D,X,Y=proj(eye,tar,ang,roll)",'''  if st==3:
   phase=i%24
   lookup=[0,7,11,16,23]
   start=i-phase
   phase=float(PchipInterpolator(lookup,[2.,7.6,10.4,16.,23.])(phase))
   st,t,base,gap,eye,tar,ang,roll=breakdown(ver,start+phase)
   ang*=float(PchipInterpolator(lookup,[.572,.677,.79,1.,.986])(phase))
  if k=='cr400bfc':
   # Drop to the parapet to glimpse the snowy ridge as the Winter Olympics train passes.
   eye[1]-=2.25*sin(pi*(i%24)/23)
  vp,D,X,Y=proj(eye,tar,ang,roll)
  backdrop=make_set(k,i//24)
  T['light'].value=(.041,-.025,-.061) if k in ('cr300bf','cr300af','crh2g','cr400afb','cr400afz','crh380cl') else (-.058,-.024,.057)
  S['zenith'].value=backdrop[2];S['horizon'].value=backdrop[3]
  S['viewpoint'].value=tuple(eye)
  S['sunDir'].value=backdrop[-1]''')
 change("S['sky']=2;",'')
 change("sky=Image.open(vsrc/'sky.png').convert('RGB')",'''import world
 L=c.program(vertex_shader=(folder/'land.vert').read_text(),fragment_shader=(folder/'land.frag').read_text())
 U=c.program(vertex_shader=(folder/'light.vert').read_text(),fragment_shader="#version 330"+chr(10)+"void main(){}")
 dep=c.depth_texture((2560,2560));shadow=c.framebuffer(depth_attachment=dep)
 dep.repeat_x=dep.repeat_y=False
 L['shadows']=5
 @lru_cache(maxsize=1)
 def make_set(key,beat):
  cubes,top,hz=world.build(key)
  n=len(cubes)
  buffer=c.buffer(cubes)
  uv=c.vertex_array(U,[(buffer,'3f 3f 16x /i','pos','sz')])
  c.enable(gl.DEPTH_TEST);shadow.use();shadow.clear(depth=1.)
  uv.render(vertices=18,instances=n);uv.release()
  vao=c.vertex_array(L,[(buffer,'3f 3f 4f /i','pos','sz','pigment')])
  _,_,_,_,e,a,*_=breakdown(ver,beat*24+12)
  dz=norm((e-a)*np.array([1.,0.,1.]))
  dx=np.array([dz[2],0.,-dz[0]])
  org=e*np.array([1.,0.,1.])
  angle=.153 if key in ('crh2e','crh2eng','crh3c','crh380a','cr400af','cr400bf') else -.127
  z=dz*cos(angle)+dx*sin(angle);x=dx*cos(angle)-dz*sin(angle)
  org+= (z-dz)*(197 if angle>0 else 103)
  az=norm(-dz-.155*dx+np.array([0.,.119,0.]))
  L['basis'].write(np.array([x,[0,1,0],z],'f').tobytes());L['origin'].value=tuple(org)
  L['sky'].value=top;L['haze'].value=hz
  L['solar'].value=tuple(norm(dx*.82+np.array([0.,.67,0.])+dz*.45))
  return vao,n,top,hz,tuple(az)
 sky=env''')
 change(" bg=c.texture(sky.size,3,sky.tobytes());bg.build_mipmaps();bg.use(2)"," bg=e")
 change('  if full:SVA.render(vertices=3)','''  L['vp'].write(vp.T.astype('f').tobytes());L['eye'].value=tuple(eye)
  vao,N,*_=backdrop;dep.use(5)
  L['mirror'].value=1.;vao.render(vertices=18,instances=N)
  L['mirror'].value=-1.;vao.render(vertices=18,instances=N)
  if full:SVA.render(vertices=3)''')
 change('(.125+1.10*np.clip((t-.36)*3.,0,1))','(.01+1.27*np.clip((t-.461)*5.21,0,1))')
 change("P['flare']=.6 if st==3 else min(1.,max(0.,pSun[3]))","P['flare']=.39 if st==3 else .32*max(0.,pSun[3])")
 change(" fbo=c.simple_framebuffer((w,h),components=4,samples=samples)"," plate=c.texture((w,h),4);mask=c.texture((w,h),1)\n fbo=c.framebuffer([plate,mask],c.depth_renderbuffer((w,h)))")
 change('  c.copy_framebuffer(tmp,fbo)', '  plate.repeat_x=plate.repeat_y=False;plate.use(3)')
 change('  return final.read(components=3),k',"""  image=np.frombuffer(final.read(components=3,alignment=1),np.uint8).reshape(1080,1920,3)
  matte=np.frombuffer(mask.read(alignment=1),np.uint8)
  guides=projection(vp,base,gap)
  return process(image,matte,guides,i,ver),k""")
 change("'-crf','12'","'-crf','13'")
 change('vflip,scale=1920:1080:out_color_matrix=bt709:flags=lanczos,format=yuv420p','scale=out_color_matrix=bt709,format=yuv420p')
 change("'rgb24'","'bgra'")
 change("'-movflags','+faststart'","'-g','96','-video_track_timescale','60000','-movflags','+faststart'")
 change("Image.frombytes('RGB',(w,h),frame).transpose(Image.Transpose.FLIP_TOP_BOTTOM)","Image.frombuffer('RGBA',(w,h),frame,'raw','BGRA',0,1).convert('RGB').resize((720,405))")
 change("if i%24==10:jpeg(frame,i);log(i,k)","if i%24==10:jpeg(frame,i);log(i,k)")
 change('range(len(fleet[ver])*24)',"range(len(fleet[ver])*24)")
 ns={'__file__':str(base),'__name__':'virtual','target':target,'folder':folder,'process':process,'projection':projection}
 exec(compile(s,str(base),'exec'),ns)
 def mrt(s,v):
  return s.replace('out vec4 rgba;','layout(location=0)out vec4 rgba;layout(location=1)out float id;').replace('void main(){','void main(){id='+v+';')
 ns['skyfrag']=mrt((folder/'terrain.frag').read_text(),'0.')
 ns['worldfrag']=mrt(ns['worldfrag'],'0.')
 ns['trainfrag']=mrt(ns['trainfrag'],'offset.x< -1.? .5:1.').replace('uniform vec3 eye;', 'uniform vec3 eye,offset,light;').replace('vec3 col=mix(a,reflection,ratio);','vec3 col=mix(a*(1.+light),reflection,ratio);')
 ns['run'](sys.argv[1],1920,0,sys.argv[2] if len(sys.argv)>2 else 'movie')
# Projection of the two rails and leading noses, shared with the previous hand-timed split.
lib=ct.CDLL(str(P/'comic/comic.so'))
ptr=np.ctypeslib.ndpointer(dtype='uint8',flags='C_CONTIGUOUS')
lib.draw.argtypes=[ptr,ptr,ptr,np.ctypeslib.ndpointer(dtype='float32',flags='C_CONTIGUOUS'),ct.c_int,ct.c_int]
lib.draw.restype=None
part=(src/'comic.py').read_text().split(' def uv(x,y,z):')[1].split(' return matte,guides')[0]
exec('def projection(vp,base,gap):\n def uv(x,y,z):'+part+' return guides')
rgb=np.empty((1080,1920,3),'u1')
def process(col,mask,guide,n,ver):
 full=ver=='all'
 lib.draw(rgb,np.ascontiguousarray(col[::-1]),mask,guide,n,int(full))
 spare[:,:,2::-1]=rgb
 if full:
  ii=np.interp(n,[0,45,94,168,240,288,312,341,380,417,456,479],[0,23,47,96,120,192,216,235,243,251,264,287])
  pars=data(round(ii))
  for center in (365,413):
   if abs(n-center)<12:
    amt=(1.+cos(pi*(n-center)/12))/2
    pars[0]+=amt*.51;pars[1]+=amt*234;pars[2]+=amt*68;pars[4:6]=0
 else:pars=data(n)
 dll.chase(pix,spare,pars)
 start=3288 if full else 936
 stamp(ver,'race',start+n,start,3768 if full else 1224,True)
 return memoryview(pix)
ns0={}
if __name__=='__main__':mesh_version()
