"""Focus 1080p60 street insert. Full 3D world and plate reprojection through identical lens."""
import time,subprocess as sp
from crane import *
import prism as P
from diorama import *
from PIL import Image
ctx=gl.create_standalone_context(backend='egl')
fb=ctx.simple_framebuffer((W,H),components=4)
shadow=ctx.depth_texture((1536,1536))
shadow.repeat_x=False;shadow.repeat_y=False
sf=ctx.framebuffer(depth_attachment=shadow)
stock=Stock(ctx)
common='''#version 330
in vec3 point,origin,basisX,basisY,basisZ;
uniform mat4 vp;'''
solid=ctx.program(vertex_shader=common+'''
in vec3 face,rgb;
in float mat;
out vec3 p,n,ink;
flat out int m;
void main(){
 mat3 M=mat3(basisX,basisY,basisZ);
 p=M*point+origin;
 n=M*face;
 ink=rgb;m=int(mat);
 gl_Position=vp*vec4(p,1);
}
''',fragment_shader=(here/'lit.frag').read_text())
solid['depth'].value=2
sun=ctx.program(vertex_shader=common+'''
void main(){
 mat3 M=mat3(basisX,basisY,basisZ);
 gl_Position=vp*vec4(M*point+origin,1);
}
''',fragment_shader='''#version 330
void main(){}
''')
sky=ctx.program(vertex_shader='''#version 330
uniform mat4 inv;
out vec3 ray;
void main(){
 vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;
 gl_Position=vec4(p,1.,1.);
 ray=(inv*vec4(p,1.,1.)).xyz;
}''',fragment_shader='''#version 330
uniform vec3 horizon,zenith;
in vec3 ray;
out vec4 color;
void main(){
 vec3 v=normalize(ray);
 vec3 c=mix(horizon,zenith,smoothstep(-.04,.39,v.y));
 float d=max(0.,dot(v,normalize(vec3(.075,.122,-1.))));
 float x=d*d;x*=x;x*=x;x*=x;x*=x;x*=x;
 c+=vec3(.29,.14,.048)*x;
 c+=vec3(.7,.81,.66)*smoothstep(.9987,.9989,d);
 color=vec4(c.bgr,1);
}''')
quad=ctx.vertex_array(sky,[])
unitbox=ctx.buffer(cube())
class Set:
 def __init__(self,j):
  self.j=j
  x=landscape(j)
  self.buf,self.vao,self.n=x.upload(ctx,solid,unitbox)
  self.cast=ctx.vertex_array(sun,[(unitbox,'3f 12x','point'),(self.buf,'3f 3f 3f 3f 16x /i','origin','basisX','basisY','basisZ')])
  self.hor,self.sky,key=map(rgb,colors[j])
  self.ambient=tuple(.86*a for a in self.hor)
  beam=unit(np.array([.74,.77,.32]))
  origin=np.array([-11,1,(j+.5)*70/9-13])
  light=np.diag([1/43,1/39,-1/157,1])@view(origin+beam*92,origin)
  sf.use();sf.clear()
  ctx.enable_only(gl.DEPTH_TEST)
  set_matrix(sun,'vp',light)
  self.cast.render(instances=self.n)
  set_matrix(solid,'light',light)
  solid['shot'].value=j;solid['beam'].value=tuple(beam)
  solid['key'].value=tuple(.61+.46*v for v in key)
  solid['horizon'].value=self.hor
  sky['horizon'].value=self.hor
  sky['zenith'].value=self.sky
 def release(self):
  self.buf.release();self.cast.release();self.vao.release()
 def frame(self,i):
  vp,d,e=camera(i)
  fb.use();fb.clear()
  ctx.disable(gl.DEPTH_TEST)
  # Use the original unprojected directions without the camera translation.
  inv=vp@np.array([[1.,0,0,e[0]],[0,1.,0,e[1]],[0,0,1.,e[2]],[0,0,0,1.]])
  set_matrix(sky,'inv',np.linalg.inv(inv));quad.render(vertices=3)
  stock.draw(i,memoryview(P.pix),self.ambient)
  shadow.use(2);set_matrix(solid,'vp',vp)
  solid['z'].value=d;solid['eye'].value=tuple(e)
  # Bound scene fragment shading to the nearest surface using a depth prepass.
  set_matrix(sun,'vp',vp)
  fb.color_mask=(False,False,False,False);fb.use()
  self.cast.render(instances=self.n)
  fb.color_mask=(True,True,True,True);fb.use()
  ctx.depth_func='=='
  self.vao.render(instances=self.n)
  ctx.depth_func='<'
  fb.read_into(P.pix,components=4,alignment=1)
  j=i//24;k=i%24;p=(k-11.5)/24
  if j in (0,1,2,3,9,10,11,13,14,15):
   P.glow2(1781-480*p,260+105*p,1094,574,'#ffcc88' if j!=15 else '#ff67cd',.14)
  if j in (11,12,15):
   P.glow2(1536-k*33,218,870,211,'#82dfff',.13)
  if i<285 or i>=318:P.ext('street',i,384)
  P.stamp('all','street',312+i,312,696,True)
def run(frames):
 t=time.monotonic()
 test=bool(frames)
 source=P.D/'street/all.mp4'
 samples=work/'previews' if test else work
 samples.mkdir(exist_ok=True)
 if not test:
  enc=sp.Popen('ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -filter_threads 1 -vf scale=out_color_matrix=bt709,format=yuv420p -threads 1 -an -c:v libx264 -crf 13 -preset veryfast -g 96 -keyint_min 12 -color_primaries bt709 -colorspace bt709 -color_trc bt709 -video_track_timescale 60000'.split()+[str(work/'all.mp4')],stdin=sp.PIPE)
  dec=sp.Popen(['ffmpeg','-v','error','-nostdin','-threads','1','-i',str(source)]+ '-filter_threads 1 -vf scale=in_color_matrix=bt709 -threads 1 -f rawvideo -pix_fmt bgra -'.split(),stdout=sp.PIPE)
 old=-1
 for i in (frames or range(384)):
  j=i//24
  assert P.detail('all',312+i)[0]==seq[j]
  if j!=old:
   if old>=0:stage.release()
   stage=Set(j);stock.prepare(seq[j]);old=j
   print('Beat',i,seq[j],stage.n,round(time.monotonic()-t,3),flush=True)
  if test:
   neg=sp.check_output(['ffmpeg','-v','error','-threads','1','-ss',str(i/60),'-i',str(source),'-frames:v','1','-filter_threads','1','-vf','scale=in_color_matrix=bt709','-threads','1','-f','rawvideo','-pix_fmt','bgra','-'])
   P.pix[:]=np.frombuffer(neg,dtype='u1').reshape(H,W,4)
  else:assert dec.stdout.readinto(P.pix)==P.pix.nbytes
  stage.frame(i)
  if test or i%24==12:P.save(samples/f'f{i:03}.jpg',1920 if test else 928)
  if not test:enc.stdin.write(memoryview(P.pix))
 if not test:
  assert dec.wait()==0
  enc.stdin.close();assert enc.wait()==0
 print('Done',round(time.monotonic()-t,3),flush=True)
if __name__=='__main__':run(list(map(int,sys.argv[1:])))
