"""Render the real pack meshes from a common tracking rig, plus deferred light data."""
import sys,os,time,json
from pathlib import Path
from math import *
from PIL import Image
import numpy as np
import moderngl as gl
src=Path(__file__).resolve().parent
work=Path(os.getenv("VELOCITY_TMP","/tmp/speed"))
folder=work/'frames'
folder.mkdir(parents=True,exist_ok=True)
W,H=1920,1080
fine=src.parents[2]/'Fine'
series='Urban'
sys.path.insert(0,str(fine/series/'tools'))
import preview
vehicles={v['id']:v for v in json.loads(preview.resource('mtr:mtr_custom_resources.json').read_text())['vehicles']}
fleet=json.loads((fine/series/'gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';'))
def unit(q):return q/np.maximum(np.linalg.norm(q,axis=-1,keepdims=True),1.e-12)
def view(eye,axis):
 z=unit(axis)
 x=unit(np.cross([0,1,0],z))
 y=np.cross(z,x)
 mat=np.eye(4)
 mat[:3,:3]=np.array([x,y,z])
 mat[:3,3]=-mat[:3,:3]@eye
 return mat
eye=np.array([8.9,1.6,11.7])
f=2500
yaw=atan2(eye[0],eye[2])-atan2(335,f)
vp=np.array([[2*f/W,0,0,0],[0,2*f/H,114/H,0],[0,0,-1.0002,-.18],[0,0,-1,0]])@view(eye,[sin(yaw),0,cos(yaw)])
sun=unit(np.array([.68,1.,.81]))
center=np.array([0,1.9,-14.])
light=np.diag([1/16,1/18,-1/100,1])@view(center+sun*37,sun)
ctx=gl.create_standalone_context(backend='egl')
ctx.gc_mode='auto'
sh=ctx.program(vertex_shader="""#version 330
uniform mat4 light;
in vec3 p;
void main(){gl_Position=light*vec4(p,1.);}
""",fragment_shader="#version 330\nvoid main(){}")
prog=ctx.program(vertex_shader="""#version 330
uniform mat4 vp;
in vec3 pos,norm;
in vec2 uv;
in float kind;
out vec2 tc; out vec3 p,n; flat out int mat;
void main(){tc=vec2(uv.x,1.-uv.y);p=pos;n=norm;mat=int(kind+.1);gl_Position=vp*vec4(pos,1.);}
""",fragment_shader="""#version 330
uniform mat4 light;
uniform sampler2D tex,env;
uniform sampler2DShadow sm;
uniform vec3 eye,sun;uniform float trackD;
in vec2 tc; in vec3 p,n; flat in int mat;
layout(location=0) out vec4 outcol;
layout(location=1) out vec4 data;
void main(){
 vec4 t=texture(tex,tc);
 if(t.a<.02)discard;
 vec3 V=normalize(eye-p),N=normalize(n);
 if(dot(N,V)<0.)N=-N;
 vec3 R=reflect(-V,N);
 float fr=1.-max(0.,dot(N,V));
 vec3 sp=(light*vec4(p+N*.014,1.)).xyz*.5+.5;
 sp.z-=.00003;
 float sh=1.;
 if(all(lessThan(abs(sp-.5),vec3(.499)))) {
 sh=0.;
 for(int i=0;i<4;i++)sh+=texture(sm,sp+vec3(float(i%2)-.5,float(i/2)-.5,0.)*.00047)*.25;
 }
 float lam=max(0.,dot(N,sun));
 vec3 amb=vec3(.39,.48,.69)+vec3(.14,.14,.16)*N.y;
 vec3 key=vec3(.88,.74,.65)*(.14+sh*.86)*sqrt(lam);
 float rim=pow(max(0.,dot(R,normalize(vec3(-.95,.5,-.24)))),9.);
 vec3 base=t.rgb;
 bool glass=mat==13;
 bool window=glass||(p.y>1.64&&p.y<3.55&&base.r<.21&&base.b>base.r*1.27&&base.b<.48);
 vec3 e=textureLod(env,vec2(atan(R.x,R.z)*.159+.5,.5-asin(clamp(R.y,-1.,1.))*.318),window?1.4:3.9).rgb;
 e=e*vec3(.35,.56,.92)+mix(vec3(.42,.19,.24),vec3(.02,.09,.20),smoothstep(-.12,.18,R.y))*.49;
 float s=pow(max(0.,dot(R,sun)),64.)*sh;
 vec3 tint=base*(amb+key);
 float fres=.024+.56*pow(fr,4.);
 if(mat==14)tint*=.78;
 if(mat==12)tint=base*(vec3(.98,.84,.69)+.12*N.y);
 if(window){
   tint=mix(base*vec3(.47,.62,.8),e,glass?.46+fres*.61:.35+fres*.5);
   tint+=vec3(.09,.25,.35)*smoothstep(-.04,.0,R.y)*(1.-smoothstep(.0,.03,R.y));
 } else {tint=mix(tint,e,fres*.52);}
 tint+=s*vec3(.92,.81,.68)+rim*vec3(.57,.25,.06);
 tint+=vec3(.1,.38,.56)*fr*fr*max(0.,N.x);
 if(mat==11)tint=t.rgb*1.65+vec3(.04,.07,.1);
 float alpha=glass?.67+fr*.29:1.;
 vec3 c=mix(tint,vec3(.04,.12,.16),.32*(1.-exp(-max(0.,-p.z-8.)*.016)));
 float d=abs(mod(p.z+trackD+3.,12.)-6.);
 float shine=abs(mod(3.*R.x+7.*R.z+trackD+p.z+3.,12.)-6.);
 float br= .38+.62*smoothstep(4.1,6.,d);
 vec3 modc = c*vec3(.64,.86,1.01)*br;
 modc += vec3(.13,.74,1.)*(.06+.53*float(window)+.3*fr)/(1.+shine*shine*3.);
 modc+=vec3(1.,.27,.08)*(.14+.78*float(window)+.25*fr)/(1.+pow(max(0.,(6.-shine)*2.),2.));
 if(mat==11) modc=c*2.;
 outcol=vec4(modc,alpha);
 float effect=mat==11?.995:(window?.8:.06+.32*fr+.09*max(0.,N.y));
 data=vec4(clamp((1.-p.z)/48.,0.,1.),R.z*.5+.5,effect,alpha);
}""")
depth=ctx.depth_texture((2048,2048));depth.compare_func='<='
depth.repeat_x=depth.repeat_y=False
depthfb=ctx.framebuffer(depth_attachment=depth)
env=Image.open(fine/'assets/textures/env.jpg').convert('RGB')
et=ctx.texture(env.size,3,env.tobytes());et.build_mipmaps()
depth.use(2);et.use(1)
prog['tex']=0;prog['env']=1;prog['sm']=2
for program in (sh,prog):program['light'].write(light.T.astype('f4').tobytes())
prog['vp'].write(vp.T.astype('f4').tobytes())
prog['eye'].value=tuple(eye);prog['sun'].value=tuple(sun)
aa=4
rb=[ctx.renderbuffer((W,H),4,samples=aa) for _ in range(2)]
fbo=ctx.framebuffer(rb,ctx.depth_renderbuffer((W,H),samples=aa))
out=ctx.simple_framebuffer((W,H),components=4)
singles=[ctx.framebuffer([b])for b in rb]
def mesh(t):
 v=t[:,:15].reshape(-1,3,5)
 a=np.empty((len(t),3,9),np.float32);a[:,:,:5]=v;a[:,:,8]=t[:,18:19]
 code=t[:,15:18].astype('int')-1
 x=(code>>12)/2047.5-1
 z=(code&4095)/2047.5-1
 y=1-abs(x)-abs(z)
 pen=np.maximum(-y,0)
 n=np.stack([x-np.copysign(pen,x),y,z-np.copysign(pen,z)],2)
 a[:,:,5:8]=unit(n)
 buf=ctx.buffer(a)
 return buf,ctx.vertex_array(prog,[(buf,'3f 2f 3f 1f','pos','uv','norm','kind')]),ctx.vertex_array(sh,[(buf,'3f 24x','p')])

from pathlib import Path
import subprocess as sp
import skia as sk
target=Path(os.getenv('SHIFT_TMP','/tmp/shift'))
target.mkdir(exist_ok=True,parents=True)
navy=np.array([.02,.07,.1])
train=next(c for c in fleet if c['key']=='smt')
t,atlas=preview.train(vehicles,[q['id'] for q in train['formation'][:2]])
tex=ctx.texture(atlas.size,4,atlas.tobytes());tex.build_mipmaps(0,3);tex.use(0)
solid=mesh(t[t[:,18]!=13]);glass=mesh(t[t[:,18]==13])
world=ctx.program(vertex_shader="""#version 330
out vec3 ray;
uniform mat3 rays;
void main(){
 vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;
 gl_Position=vec4(p,1.,1.);
 ray=rays*vec3(p,1.);
}
""",fragment_shader="""#version 330
in vec3 ray;
out vec4 color;
uniform float dist, pulse, time;
uniform vec3 eye;
const vec3 warm=vec3(1.,.255,.05),ice=vec3(.08,.73,1.),pearl=vec3(.86,1.,1.);
float line(float x,float period){return abs(mod(x+period*.5,period)-period*.5);}
float halo(float x){return 1./(1.+x*x);}
float lit(float x,float taper){return 1.-smoothstep(.78,1.,abs(x)/taper);}
void main(){
 vec3 D=ray+vec3(1e-6);
 float floorY=-1.;
 vec3 lengths=(vec3(sign(D.x)*5.,D.y>0.?6.5:floorY,-135.)-eye)/D;
 float d=min(min(lengths.y,lengths.x),lengths.z);
 vec3 p=eye+d*D;
 float x=abs(p.x),y=p.y,z=p.z+dist;
 vec3 c=vec3(.034,.063,.116);
 float aa=max(.015,.0064*d);
 float f=lengths.y>lengths.x ? y+1.0 : (D.y>0.?12.5-x:x-5.);
 float wire=line(z-3.,12.);
 float closure=lit(wire,.28+aa);
 float seg=lit(line(z,2.),.029+aa*.16);
 c*=1.35-.49*closure-.52*seg-.61*lit(line(f,1.25),.018);
 c+=ice*(.065*halo((f-3.)*.87)+.17*halo((f-8.)*.87)*halo((wire-3.)*.8));
 c+=warm*(.054*halo((f-2.)*1.8)+.048*halo((f-9.)*2.));
 c+=vec3(.18,.28,.31)*halo((f-9.)*7.)*lit(wire-3.,1.8);
 if(f<0.){
   c*=.56;
   c+=ice*.26*halo((x-4.)*9.);
   c+=warm*.29*halo((x-1.5)*6.);
   c+=ice*.085*halo((x-2.5)*2.)*lit(line(z,1.5),.03+aa);
 }else{
   float k=abs(f-9.1);
   float off=lit(wire-3.,1.96+aa);
   c+=ice*(.17*halo((k-.19)*8.)+.42*halo(k*1.9)+.63*lit(k,.205+aa*.1))*off;
   c+=pearl*lit(k,.168+aa*.1)*off;
   c+=warm*(.32*halo((f-2.)*6.)+.84*halo((f-2.)*30.)+.59*lit(f-2.,.048));
   c+=ice*(.33*halo((f-4.95)*4.)+.78*halo((f-4.95)*29.))*lit(wire,4.);
   c+=ice*.19*lit(f-5.35,.015)*lit(wire,4.);
   c+=warm*(.38*halo((f-11.5)*3.)+.88*halo((f-11.5)*18.))*lit(line(z,4.),1.2);
   c+=pearl*.68*lit(line(z-9.,48.),.175+aa)*lit(f-6.5,5.6);
 }
 if(D.y<0.){
  float da=(.48-eye.y)/D.y;
  vec3 p2=eye+da*D;
  float b=abs(p2.x);
  if(b<1.27){
   c=vec3(.115,.148,.17)*(.77+.23*lit(line(p2.z+dist,.62),.12));
   c+=ice*.48*halo((b-1.13)*49.)+warm*.47*halo((b-.83)*19.);
   c+=ice*.12*lit(line(p2.z+dist,5.),.1);
   c+=vec3(.24,.32,.34)*halo((b-.05)*13.);
   d=da;
  }else if(abs(eye.x)>1.27&&D.x<0.){
    float cx=(1.27-eye.x)/D.x;
    float cy=eye.y+cx*D.y;
    if (cx<d&&cy<.48&&cy>floorY)c=vec3(.03,.07,.10)+ice*halo((cy-.33)*25.)+warm*.54*halo((cy+.19)*12.);
  }
 }
 float fog=1.-exp(-.0092*d);
 c=mix(c,vec3(.2,.38,.55),fog);
 float q=length((gl_FragCoord.xy-vec2(960.,540.))/vec2(1210.,920.));
 color=vec4(c*(1.-.51*q*q)*(.88+pulse*.22),1.);
}
""")
vao=ctx.vertex_array(world,[])
def smooth(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def shot(i):
 t=i/60
 translate=smooth((t-.38)/.9)
 zoom=smooth((t-1.1)/.47)
 meet=1.245
 z=(meet-t)*(24+21*(1-translate)+66*zoom)
 x=.04+3.32*translate+.5*zoom
 y=1.05+1.22*translate-.67*zoom
 a=.38*smooth((t-.72)/.47)+.87*zoom
 pitch=-.018+.091*translate-.11*zoom
 roll=.085*sin(t*4.1)*translate+.089*zoom
 h=np.array([x,y,z])
 F=1570-210*translate-440*zoom
 cam=view(h,[sin(a)*cos(pitch),sin(pitch),cos(a)*cos(pitch)])
 mat=np.array([[cos(roll),-sin(roll),0,0],[sin(roll),cos(roll),0,0],[0,0,1,0],[0,0,0,1]])@cam
 vp=np.array([[2*F/W,0,0,0],[0,2*F/H,0,0],[0,0,-1.0002,-.12],[0,0,-1,0]])@mat
 rays=mat[:3,:3].T@np.diag([W/(2*F),H/(2*F),-1.])
 dist=t*430/3.6+4.15
 fbo.use();fbo.clear()
 ctx.enable_only(0)
 world['rays'].write(rays.T.astype('f').tobytes());world['eye'].value=tuple(h);world['dist'].value=dist;world['pulse'].value=1.-smooth((i%24)/10)
 vao.render(vertices=3)
 ctx.enable_only(gl.DEPTH_TEST)
 prog['vp'].write(vp.T.astype('f').tobytes());prog['eye'].value=tuple(h);prog['trackD'].value=dist
 solid[1].render()
 ctx.enable(gl.BLEND);ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA
 glass[1].render()
 ctx.copy_framebuffer(out,singles[0])
 frame=np.frombuffer(out.read(components=4),np.uint8).reshape(H,W,4)[::-1].copy()
 # anamorphic headlight flares attached to the two actual lamps on the mesh
 if t<1.26:
  surf=sk.Surface.MakeRasterDirect(sk.ImageInfo.Make(W,H,sk.ColorType.kRGBA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType),frame)
  cv=surf.getCanvas()
  def flare(x,y,w,h,col,b):
   if b<=0:return
   cv.save();cv.translate(x,y);cv.scale(w,h)
   g=sk.GradientShader.MakeRadial((0,0),1,[(round(min(1,b*j)*255)<<24)|col for j in [1,.5,.22,.08,.025,0]],[0,.08,.22,.43,.76,1])
   cv.drawCircle(0,0,1,sk.Paint(Shader=g,BlendMode=sk.BlendMode.kPlus));cv.restore()
  a=1.-smooth((t-1.11)/.15)
  for side in (-.595,.595):
   pos=vp@np.array([side,2.065,-1.635,1.])
   if pos[3]<.1:continue
   x,y=(pos[:2]/pos[3])*[960,-540]+[960,540]
   r=min(52,6+98/pos[3])
   flare(x,y,r*11,r*11,0x53b7ff,.61*a)
   flare(x,y,r*2.25,r*2.25,0xedfcff,1.25*a)
   flare(x,y,r*47,10,0x52b9ff,.94*a)
   flare(x,y,r*69,r*1.43,0x1058ff,.42*a)
   flare(960+(960-x)*.48,540+(540-y)*.48,r*4,r*4,0x446fea,.12*a)
 return frame,vp
ctx.enable_only(gl.DEPTH_TEST)
depthfb.use();depthfb.clear(depth=1.)
solid[2].render()
if __name__=='__main__':
 fullout="video" in sys.argv
 if fullout:
  pipe=sp.Popen(['ffmpeg','-v','warning','-y','-f','rawvideo','-pixel_format','rgba','-video_size','1920x1080','-framerate','60','-i','-','-vf','scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p','-filter_threads','1','-c:v','libx264','-threads','3','-preset','veryfast','-crf','12','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',str(target/'launch.mp4')],stdin=sp.PIPE)
 for i in (range(96) if fullout else (0,28,46,57,65,72,76,81,90)):
  fr,vp=shot(i)
  if fullout:
   if i>=40:
    step=.14 if i<72 else .235
    more=shot(i-step)[0].astype(np.uint16)
    more+=shot(i+step)[0]
    more+=fr
    fr=(more//3).astype('u1')
   pipe.stdin.write(memoryview(fr))
  else:Image.fromarray(fr[:,:,:3]).resize((960,540)).save(target/f'op{i}.jpg',quality=97)
 if fullout:pipe.stdin.close();assert pipe.wait()==0
