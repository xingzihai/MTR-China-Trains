"""Re-project the original MTR meshes, crane motion and track onto the sixteen paintings."""
import os,sys,time
import numpy as np
from pathlib import Path
import subprocess as sp
import moderngl as gl
from PIL import Image
import prism as P
from math import *
import gc
here=Path(__file__).resolve().parent
work=Path(os.getenv('ATLAS_STREET','/tmp/patlas/street')); work.mkdir(exist_ok=True,parents=True)
orig=here.parents[3]/'Shift/source/street.py'
src=orig.read_text()
s=src[:src.index('def platform():')].replace('quay()\n','quay()\n').replace(' q(0,-3.7,50',' return\n q(0,-3.7,50')
s+=src[src.index('def unit('):src.index('sun=unit(')]
s+=src[src.index('def view('):src.index("ctx.gc_mode")]
s+=src[src.index('cam=CubicSpline'):src.index(' focus=np.array')]
s+=' return vp,dist,eye,yaw,tilt,o\n'
m={'__file__':str(orig),'W':1920,'H':1080}
exec(s,m)
seq=m['seq']
W,H=1920,1080
ctx=gl.create_standalone_context(backend='egl')
fb=ctx.simple_framebuffer((W,H),components=4)
fb.use()
# Background matte projected past the train on a broad cyclorama. Use an overscan
# margin to compensate for angular camera velocity and give the eye some drift.
src0=ctx.texture((W,H),4)
src0.use(0)
paper=Image.open(here/'street.png').convert('RGB')
wall=ctx.texture(paper.size,3,paper.tobytes());wall.use(1)
wall.filter=(gl.LINEAR,gl.LINEAR)
glass=ctx.program(vertex_shader='''#version 330
uniform mat4 vp;
uniform float delta;
in vec3 p;
out vec3 pos;
void main(){pos=p+vec3(0,0,delta);gl_Position=vp*vec4(pos,1);}
''',fragment_shader='''#version 330
in vec3 pos;
uniform sampler2D plate,atlas;
uniform vec2 cell,ofs;
uniform float night,deck,phase;
uniform int id;
uniform vec3 grade;
out vec4 outc;
void main(){
vec2 uv=gl_FragCoord.xy/vec2(1920,1080);
vec3 base=texture(plate,uv).bgr;
vec3 art=texture(atlas,cell+(.5+.94*(uv-.5)+ofs)*vec2(.246,.244)).rgb;
float g=dot(base,vec3(.21,.72,.07));
vec3 c=base*grade+art*(.037+.045*g);
if(deck>.5){
 if(id>=11 && pos.y>1.04)discard;
 if(id==12&&pos.y>.39)discard;
 float x=abs(pos.x);
 float z=pos.z;
 if (x>1.5&&pos.y<.22){
  c=mix(c,art,.18);
  c+=vec3(1.,.56,.28)*(.055+.09*night);
 }
 if(id==5&&x<1.1&&pos.y>.17){
  float groove=smoothstep(.105,.085,abs(x-.75));
  c=mix(c,vec3(.14,.16,.19),groove*.87);
  c+=vec3(.45,.46,.44)*smoothstep(.038,.024,x);
 }
 if(id==12){
  c*=vec3(.74,.72,.77);
  if(x>1.48&&pos.y>.16){
   float grout=step(.978,fract(z*1.1))+step(.973,fract(x*1.44));
   vec3 reflect=texture(atlas,cell+vec2(.002+.239*uv.x,.159-.42*max(0.,uv.y-.59))).rgb;
   c=mix(vec3(.44,.405,.409),reflect,.19);
   c+=vec3(.12,.106,.09)*exp(-2.52*abs(x-1.95));
   c*=1.-.18*grout;
   if(abs(x-1.77)<.105)c=vec3(.92,.65,.16)*(.875+.061*cos(x*170.)*cos(z*162.));
   if(abs(x-1.52)<.024)c=vec3(.2,.19,.21);
   c*=1.-.37*max(0.,1.-abs(x-1.45));
  }
 }
}else{
 float head=smoothstep(.74,.15,uv.y);
 c+=vec3(1.,.82,.62)*head*.02;
 c=mix(c,art,.065*head);
}
outc=vec4(c.bgr,1);
}
''')
for n,i in (('plate',0),('atlas',1)):glass[n].value=i
sky=ctx.program(vertex_shader='''#version 330
void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;gl_Position=vec4(p,1.,1.);}
''',fragment_shader='''#version 330
uniform sampler2D atlas;
uniform vec2 cell,ofs;
uniform float night,phase,bank;
uniform int id;
out vec4 outc;
void main(){
 vec2 uv=gl_FragCoord.xy/vec2(1920,1080);
 vec2 q=uv-.5;
 q=vec2(q.x+bank*.562*q.y,q.y-bank*1.778*q.x);
 q=q*vec2(.856,.86)+ofs+.5;
 if(id==0)q.x=1.-q.x;
 vec2 m=cell+clamp(q,.017,.983)*vec2(.247,.245);
 vec3 c=texture(atlas,m).rgb;
 float glow=.35+.45*(1.-uv.y);
 vec3 a=vec3(.80,.82,.91);
 if(id==12)a=vec3(.23,.18,.22);
 c=mix(c,vec3(dot(c,vec3(.24,.63,.13))),.13);
 c=mix(c,a,.07+.09*glow);
 c*=.91-.21*dot(uv-.5,uv-.5)+.035*sin(phase*3.14);
 c+=vec3(.019,.022,.047);
 if(id==12)c*=vec3(.76,.70,.77);
 if(id==15)c*=vec3(.87,.83,.98);
 outc=vec4(c.bgr,1.);
}
''')
skyvao=ctx.vertex_array(sky,[])
sky['atlas'].value=1
def mesh(tr):
 tri=np.ascontiguousarray(tr[:,:15].reshape(-1,3,5)[:,:,:3],dtype='f')
 b=ctx.buffer(tri)
 return b,ctx.vertex_array(glass,[(b,'3f','p')])
def train(k):
 lib,vs,cat=m['metro'] if k=='bj1' else m['urban']
 tr,at=lib.train(vs,[v['id'] for v in cat[k]['formation'][:4]])
 at.close();lib.obj.cache_clear()
 tr=tr[tr[:,18]!=12]
 return mesh(tr)
sc=m['sc'].triangles()
world=mesh(sc)
# Draw with the original camera roll, lens and running speed.
def draw(i):
 j=i//24;k=i%24;p=(k-11.5)/24
 night=float(j in (11,12,15))
 vp,d,e,yaw,tilt,o=m['draw'](i)
 _,_,_,a,b,bank=m['draw'](j*24+11.5)
 shift=(max(-.055,min(.055,(yaw-a)*.24+.06*p)),max(-.05,min(.05,(tilt-b)*.18)))
 fb.clear()
 for pr in (glass,sky):
  pr['cell'].value=((j%4)*.25+.0015,(j//4)*.25+.0025)
  pr['ofs'].value=shift
  pr['id'].value=j
 sky['bank'].value=(o-bank)*.65
 sky['phase'].value=k/24
 ctx.disable(gl.DEPTH_TEST)
 skyvao.render(vertices=3)
 # Same top-down NDC as the decoded video frame.
 vp[1,:]*=-1
 glass['vp'].write(vp.astype('f').T.tobytes())
 glass['night'].value=night
 glass['grade'].value=((.95,.9,.89) if j in (0,1,2) else (.82,.85,.975) if j in (11,12,15) else (.887,.94,.99))
 ctx.enable(gl.DEPTH_TEST)
 glass['delta'].value=d
 glass['deck'].value=0.
 stock[1].render()
 glass['delta'].value=0.
 glass['deck'].value=1.
 world[1].render()
 fb.read_into(P.pix,components=4,alignment=1)
 # Colour cast and sensor bloom around the skyline, reflected on the tram windows.
 if j in (0,1,2,3,9,10,11,13,14,15):
  P.glow2(1781-480*p,260+105*p,1094,574,'#ffcc88' if j!=15 else '#ff67cd',.20)
 if j in (11,12,15):
  P.glow2(1536-k*33,218,870,211,'#82dfff',.19)
 if i<285 or i>=318:P.ext('street',i,384)
 P.stamp('all','street',312+i,312,696,True)
t0=time.time()
tests=list(map(int,sys.argv[1:]))
if not tests:
 enc=sp.Popen('ffmpeg -v error -y -nostdin -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -filter_threads 1 -vf scale=out_color_matrix=bt709,format=yuv420p -threads 2 -an -c:v libx264 -crf 13 -preset veryfast -g 96 -keyint_min 12 -color_primaries bt709 -colorspace bt709 -color_trc bt709 -video_track_timescale 60000'.split()+[str(work/'all.mp4')],stdin=sp.PIPE)
start=int(os.environ.get('STREET_START','0'))
dec=sp.Popen('ffmpeg -v error -nostdin -threads 1 -ss'.split()+[str(start/60),'-i']+[str(P.D/'street/all.mp4')]+ '-filter_threads 1 -vf scale=in_color_matrix=bt709 -f rawvideo -pix_fmt bgra -'.split(),stdout=sp.PIPE)
for i in range(start,384):
 assert dec.stdout.readinto(P.pix)==P.pix.nbytes
 if tests and i not in tests:continue
 if i%24==0 or tests:
  if 'stock' in globals():
   stock[1].release();stock[0].release();del stock
   gc.collect()
  assert P.detail('all',312+i)[0]==seq[i//24]
  stock=train(seq[i//24]);print(i,seq[i//24],time.time()-t0,flush=True)
 src0.write(memoryview(P.pix));draw(i)
 if tests or i%24==12:P.save(work/('f%03d.jpg'%i),928)
 if not tests:enc.stdin.write(memoryview(P.pix))
assert dec.wait()==0
if not tests:enc.stdin.close();assert enc.wait()==0
print('Done',time.time()-t0,flush=True)
