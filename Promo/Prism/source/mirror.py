"""PRISM  ·  双生
真实网格按水面作几何镜像，利用两次相机投影计算直接视点和反射视点。
使用原工程资源与自制镜面轨道、拱桥、动态高光环境和水波。
python3 Promo/Prism/source/mirror.py night short all
"""
import os,sys,time,subprocess as sp,importlib.util,json,gc
from pathlib import Path
from functools import lru_cache
from math import *
os.environ.update(LP_NUM_THREADS='2',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
import numpy as np
from PIL import Image
import moderngl as gl
from scipy.interpolate import PchipInterpolator
root=Path(__file__).resolve().parents[3]
folder=Path(os.environ.get('PRISM_TMP','/tmp/prism'))/'mirror'
folder.mkdir(parents=True,exist_ok=True)
def load(section):
 p=root/'Fine'/section
 spec=importlib.util.spec_from_file_location(section,p/'tools/preview.py')
 lib=importlib.util.module_from_spec(spec);spec.loader.exec_module(lib)
 vv={v['id']:v for v in json.loads(lib.resource('mtr:mtr_custom_resources.json').read_text())['vehicles']}
 cat={v['key']:v for v in json.loads((p/'gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';'))}
 return {k:(lib,vv,c)for k,c in cat.items()}
models={**load('Urban'),**load('Rail'),**load('Metro')}
fleet={'night':'su1 gz5 fhm jn1 cq10 ss4g sh11 bj19'.split(),'short':'ss8 df11 ss9g crh6a crh1a'.split(),'all':'df11 df11g crh6a crh1a'.split()}
velo=[80,90,100,100,100,100,100,100]
def unit(v):
 return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-8)
def camera(eye,target,fov,roll):
 D=unit(target-eye);X=unit(np.cross(D,[0,1,0]));Y=np.cross(X,D)
 th=radians(roll)
 X,Y=cos(th)*X+sin(th)*Y,-sin(th)*X+cos(th)*Y
 fx=1/tan(radians(fov)*.5);fy=fx*16/9
 R=np.array([X,Y,D])
 p=np.array([[fx,0,0,0],[0,fy,0,0],[0,0,1.00061,-.19],[0,0,1,0]])
 m=np.eye(4);m[:3,:3]=R;m[:3,3]=-R@eye
 return p@m,D,X/fx,Y/fy
sea=-.57
Hmirror=np.array([[1.,0,0,0],[0,-1,0,sea*2],[0,0,1.,0],[0,0,0,1.]])
def movement(t,night):
 p=[
 [9.,.84,11.2, 0,.89,-4.1,51.,-6.],
 [10.76,-.33,12.6, 0,-.045,-5.3,56.,-1.],
 [14.6,-.46,9.7, 0,.02,-5.8,57.,.0],
 [15.44,-.31,3.8, 0,.37,-3.84,54.,2.3],
 [12.4,.36,6.18, .0,1.66,-3.72,48.,2.1],
 [8.49,1.88,11.17, 0,2.03,-4.6,43.,-.26]]
 if not night:
  p[0]=[12.65,.22,5.83,0.,1.45,-3.6,54.,3.3]
  p[1]=[14.31,-.34,6.71,0.,.58,-5.7,59.,.22]
  p[2]=[14.63,-.42,9.37,0.,.25,-5.92,58.,-.9]
  p[3]=[11.64,-.09,11.58,0.,.56,-4.83,57.,-4.1]
  p[4]=[9.11,.78,13.1,0.,1.14,-4.5,46.,-2.68]
  p[5]=[9.1,1.92,12.6,0.,2.,-4.91,42.,.01]
 return PchipInterpolator([0,.19,.43,.64,.845,1.],p)(t)
ctx=gl.create_standalone_context(backend='egl');ctx.gc_mode='auto'
V="""#version 330
in vec3 pos,nor;
in vec2 tex;
in float kind;
uniform mat4 vp;
uniform vec3 eye;
uniform sampler2D env;
uniform float night;
out vec3 p,n,light,refl;
out vec2 uv;
flat out int mat;
void main(){
 p=pos;gl_Position=vp*vec4(pos,1.);
 vec3 v=normalize(eye-p);n=nor;
 if(dot(v,n)<0.)n=-n;
 vec3 r=reflect(-v,n);
 vec3 e=textureLod(env,vec2(atan(r.x,r.z)*.159+.5,.5-asin(clamp(r.y,-1.,1.))*.318),1.65).rgb;
 vec3 b=mix(vec3(.94,.55,.34),vec3(.17,.28,.53),smoothstep(-.1,.45,r.y));
 vec3 d=mix(vec3(.7,.22,.42),vec3(.02,.19,.52),smoothstep(-.22,.31,r.y));
 float f=pow(1.-clamp(abs(dot(v,n)),0.,1.),3.);
 vec3 k=normalize(vec3(.82,.51,.84));
 float lam=sqrt(max(0.,dot(k,n)));
 light=mix(vec3(.38,.45,.58)+vec3(.83,.54,.32)*lam,vec3(.20,.29,.43)+vec3(.61,.62,.72)*lam,night)+vec3(.2,.21,.16)*n.y;
 refl=mix(b,d,night)*.56+e*vec3(.45,.57,.85);
 float point=max(0.,dot(r,k));
 float sun=max(0.,dot(r,normalize(vec3(-.88,.31,-.5))));
 refl+=vec3(.99,.42,.28)*(pow(sun,32.)*1.53+pow(point,45.)*.92);
 refl+=vec3(.14,.41,.70)*f;
 uv=vec2(tex.x,1.-tex.y);mat=int(kind+.1);
}"""
F="""#version 330
in vec3 p,n,light,refl;
in vec2 uv;flat in int mat;
uniform vec3 eye;
uniform sampler2D texmap;
uniform float dist,night,ref;
out vec4 rgba;
float band(float q,float w){float x=abs(fract(q)-.5);return 1./(1.+w*x*x);}
void main(){
 vec3 a=texture(texmap,uv).rgb;
 vec3 V=eye-p;
 float ds=length(V);V/=ds;
 float h=clamp(abs(dot(n,V)),0.,1.);
 float f=1.-h;f=f*f*f;
 bool glass=mat==13;
 bool win=glass||(a.b>a.r*1.32&&a.b<.52&&a.r<.22&&p.y>1.46&&p.y<3.56);
 float weight=win?.45+.42*f:.071+.27*f;
 vec3 c=mix(a*light*.89,refl*.89,weight);
 if(mat==11)c=a*1.66+vec3(.24,.32,.41);
 if(mat==12)c=a*vec3(.97,.78,.62);
 if(mat==14)c*=.59;
 float z=p.z+dist;
 float b=band(z/19.,160.);
 float m=band((z+h*8.)/19.,380.);
 float l=band((z+h*3.4)/6.333,120.);
 c+=vec3(.23,.86,1.)*(.08*b+(.041+weight)*m);
 c+=vec3(1.,.34,.065)*((.08+weight)*l*.92+(.09+.13*m)*(1.-smoothstep(.4,1.35,p.y)));
 c+=vec3(.86,.43,.11)*pow(max(0.,n.y),4.)*(.14+.22*b)*(1.-night);
 c-=max(vec3(0),c-.58)*.55;
 c=mix(c,mix(vec3(.74,.56,.69),vec3(.19,.23,.57),night),smoothstep(14.,94.,ds));
 rgba=vec4(c,glass?.72:1.-ref);
}"""
Vg="""#version 330
in vec3 pos,nor;in vec4 rgb;
uniform mat4 vp;
uniform float dist;
out vec3 tint,p;
flat out int mat;
void main(){
 p=pos-vec3(0.,0.,dist);
 mat=int(rgb.a+.001);
 tint=rgb.rgb;
 vec3 L=normalize(vec3(1.,1.,.7));
 if(mat==0)tint*=vec3(.45,.62,.86)+.6*max(.0,dot(L,nor));
 gl_Position=vp*vec4(p,1.);
}"""
Fg="""#version 330
in vec3 tint,p;
uniform vec3 eye;
uniform float ref,night,dist;
flat in int mat;
out vec4 rgba;
void main(){
 vec3 c=tint;
 if(mat==2){
  float z=fract((p.z+dist)/9.5)-.5;
  c*=.52+.48/(1.+z*z*120.);
 }
 if(mat==3){
  float z=fract((p.z+dist)/.615);
  c*=.72-.32*step(.51,z)-.37*(1.-smoothstep(.92,1.9,abs(p.x)))*smoothstep(-1.,1.,-p.z);
 }
 float fog=1.-exp(-.0082*max(0.,length(p-eye)-13.));
 c=mix(c,mix(vec3(.89,.48,.43),vec3(.13,.19,.43),night),fog);
 rgba=vec4(c,.75-ref*.5);
}"""
Vs="""#version 330
out vec2 uv;
void main(){uv=vec2(gl_VertexID%2,gl_VertexID/2)*2.;gl_Position=vec4(uv*2.-1.,.999999,1.);}"""
Fs="""#version 330
uniform vec3 D,X,Y,sun;
uniform float night,dist;
uniform sampler2D sky;
in vec2 uv;
out vec4 rgba;
void main(){
 vec3 v=normalize(D+X*(uv.x*2.-1.)+Y*(uv.y*2.-1.));
 bool down=v.y<0.;
 v.y=abs(v.y);
 float u=atan(v.x,-v.z);
 vec3 bg=texture(sky,vec2(u*.286-dist*.00037+.356,.605-v.y*2.65)).rgb;
 vec3 a=mix(vec3(.99,.39,.16),vec3(.18,.16,.44),smoothstep(.04,.37,v.y));
 a=mix(bg*vec3(.78,.5,.56)+vec3(.22,.04,.08),a,smoothstep(.26,.55,bg.r)*smoothstep(.036,.145,v.y));
 vec3 b=bg*vec3(.96,.85,1.14)+vec3(.015,.013,.069);
 b=mix(b,vec3(.03,.02,.11),smoothstep(.188,.36,v.y));
 vec3 c=mix(a,b,night);
 float s=length(v-sun);
 c+=mix(vec3(1.,.44,.11),vec3(.23,.44,1.),night)*(.47/(1.+55.*s*s)+.61/(1.+811.*s*s));
 c+=mix(vec3(.99,.87,.54),vec3(.8,.94,1.),night)*(1.-smoothstep(.041,.042,s));
 rgba=vec4(c,down?.41:.59);
}"""
V2=Vs.replace('.999999,','0.,')
Fb="""#version 330
uniform sampler2D raw;
in vec2 uv;
out vec4 rgba;
void main(){
 vec2 k=vec2(.8)/vec2(textureSize(raw,0));
 vec3 c=texture(raw,uv+k).rgb+texture(raw,uv-k).rgb+texture(raw,uv+vec2(-k.x,k.y)).rgb+texture(raw,uv+vec2(k.x,-k.y)).rgb;
 c*=.25;
 rgba=vec4(c*max(0.,max(c.r,max(c.g,c.b))-.48),1.);
}"""
Fp="""#version 330
in vec2 uv;
uniform vec3 D,X,Y,eye;
uniform vec2 sun;
uniform float night,dist,beat,energy,clock;
uniform sampler2D raw,light,noiseTex;
out vec4 rgba;
void main(){
 vec4 a=texture(raw,uv);
 vec2 t=uv;
 vec2 q=uv-.5;
 vec3 col=a.rgb;
 bool mirror=a.a<.5;
 float dx=1./float(textureSize(raw,0).x);
 if(mirror){
   vec3 v=D+X*q.x*2.+Y*q.y*2.;
   float r=(-.57-eye.y)/min(-.003,v.y);
   vec2 p=eye.xz+v.xz*r;
   vec2 f=noiseTex;
   f=texture(noiseTex,uv*vec2(.47,3.17)+vec2(-clock*.28,-clock*.012)).rg-.5;
   f+=.53*(texture(noiseTex,uv*vec2(1.49,7.34)+vec2(clock*.28,clock*.062)).rg-.5);
   float w=min(1.,3.5*abs(v.y))+.22;
   t+=vec2(.0035,.014)*w*f;
   vec2 d=vec2(.00032,.00148)*w;
   col=.52*texture(raw,t).rgb+.24*(texture(raw,t+d).rgb+texture(raw,t-d).rgb);
   col*=vec3(.71,.76,.91)*(.86+.07*f.y);
   col+=vec3(.034,.06,.126);
   float rule=abs(fract((p.y+dist)*.33)-.5);
   col+=vec3(.01,.22,.29)*(0.1/(1.+1700.*rule*rule))*smoothstep(.015,.16,-v.y);
 } else {
   vec2 d=vec2(dx*.355,dx*.58);
   if(a.a>.68&&a.a<.88)d=vec2(dx*4.,dx*(.35+q.y));
   col=col*.48+(texture(raw,t+d).rgb+texture(raw,t-d).rgb+texture(raw,t+vec2(-d.x,d.y)).rgb+texture(raw,t+vec2(d.x,-d.y)).rgb)*.13;
 }
 vec3 glow=textureLod(light,t,1.19).rgb*.55+textureLod(light,t,2.8).rgb*.87+textureLod(light,t,4.36).rgb*.63;
 col+=glow*(.205+beat*.064)*(1.-.76*smoothstep(.50,.88,dot(col,vec3(.27,.55,.18))));
 vec2 delta=(t-sun)*vec2(1.778,1.);
 col+=mix(vec3(.94,.39,.098),vec3(.13,.5,.99),night)*(.16/(1.+dot(delta,delta)*13.)+.22/(1.+dot(delta,delta)*16.+delta.y*delta.y*15000.));
 col*=1.034-.59*dot(q,q);
 col=(col-.3)*1.078+.294;
 col=mix(vec3(dot(col,vec3(.25,.67,.08))),col,1.16);
 col+=vec3(.009,.02,.053);
 float l=(uv.y-.22-uv.x*.13-energy*.42);
 col+=vec3(.09,.51,1.)*energy*(1./(1.+l*l*210.)+1.4/(1.+l*l*14822.));
 rgba=vec4(col,1.);
}""".replace('vec2 f=noiseTex;', 'vec2 f;')
T=ctx.program(vertex_shader=V,fragment_shader=F)
G=ctx.program(vertex_shader=Vg,fragment_shader=Fg)
S=ctx.program(vertex_shader=Vs,fragment_shader=Fs)
P=ctx.program(vertex_shader=V2,fragment_shader=Fp)
B=ctx.program(vertex_shader=V2,fragment_shader=Fb)
skyva=ctx.vertex_array(S,[]);postva=ctx.vertex_array(P,[]);bloomva=ctx.vertex_array(B,[])
for prog,data in ((T,dict(texmap=0,env=1)), (S,dict(sky=2)), (P,dict(raw=3,light=4,noiseTex=5)),(B,dict(raw=3))):
 for k,v in data.items():prog[k]=v
def bindimage(path,slot):
 im=Image.open(path).convert('RGB')
 tx=ctx.texture(im.size,3,im.tobytes());tx.build_mipmaps();tx.use(slot)
 return tx
env=bindimage(root/'Fine/assets/textures/env.jpg',1)
sky=bindimage(root/'Promo/Velocity/source/sky.png',2)
sky.repeat_y=False
rng=np.random.default_rng(348)
noise=ctx.texture((192,192),2,rng.integers(0,256,(192,192,2),dtype='u1').tobytes())
noise.filter=gl.LINEAR,gl.LINEAR;noise.use(5)
def geometry(t,car=True):
 v=t[:,:15].reshape(-1,3,5)
 if car:
  a=np.empty((len(t),3,9),dtype='f')
  a[:,:,:5]=v;a[:,:,8]=t[:,18:19]
  code=t[:,15:18].astype('i')-1
  x=(code>>12)/2047.5-1;z=(code&4095)/2047.5-1
  y=1-abs(x)-abs(z);pen=np.maximum(-y,0)
  a[:,:,5:8]=unit(np.stack([x-np.copysign(pen,x),y,z-np.copysign(pen,z)],2))
  return ctx.vertex_array(T,[(ctx.buffer(a),'3f 2f 3f 1f','pos','tex','nor','kind')])
 a=np.empty((len(t),3,10),dtype='f')
 a[:,:,:3]=v[:,:,:3]
 a[:,:,6:9]=t[:,None,15:18]/255
 a[:,:,9]=t[:,18:19]
 p,q,r=[v[:,k,:3]for k in range(3)]
 a[:,:,3:6]=unit(np.cross(q-p,r-p))[:,None,:]
 return ctx.vertex_array(G,[(ctx.buffer(a),'3f 3f 4f','pos','nor','rgb')])
@lru_cache(maxsize=2)
def stock(key):
 lib,cars,obj=models[key]
 t,im=lib.train(cars,[e['id']for e in obj['formation'][:3]])
 tx=ctx.texture(im.size,4,im.tobytes());tx.build_mipmaps(0,3)
 im.close()
 t=t[(t[:,18]!=12)|(t[:,2]>-8.)]
 p=t[:,:15].reshape(-1,3,5)[:,:,:3]
 area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5
 t=t[(area>.0035*np.maximum(0,-t[:,2]/20.-.4))|(t[:,2]>-10)]
 t=t[np.argsort(-t[:,2],kind='stable')]
 lib.obj.cache_clear()
 return geometry(t[t[:,18]!=13]),geometry(t[t[:,18]==13]),tx
@lru_cache(maxsize=2)
def bridge(mag):
 s=models['ss8'][0].Scenery(1)
 def box(x,y,z,w,h,d,col,m=0):
  s.box(x,y,z,w,h,d,[(col>>16)&255,(col>>8)&255,col&255],m)
 def beam(a,b,r,col,m=1):
  rgb=[(col>>16)&255,(col>>8)&255,col&255]
  s.beam(a,b,r,rgb)
  q,u,c=s.beams[-1];s.beams[-1]=q,u,(*c[:3],m)
 def bar(x,y,w,h,c,m=0):box(x,y,0,w,h,380,c,m)
 def rope(x,y,z,r,z0,z1,rad,col,m,step=24):
  pt=None
  for a in np.linspace(z0,z1,step):
   p=(x,y+r*cos(a),z+r*sin(a))
   if pt:beam(pt,p,rad,col,m)
   pt=p
 wall=0x29344B;frame=0x667B98;dusk=0x344777;metal=0xA9B9CA
 orange=0xFF8721;white=0xFFE9AB;blue=0x28B7FF;cyan=0x5CF3FF
 bar(.0,-.22,4.19,.38,wall,0)
 bar(0.,-.033,3.89,.061,0x566987,3)
 bar(.0,-.461,3.312,.125,wall)
 for x in (-1,1):
  bar(x*2.02,-.026,.16,.13,metal)
  bar(x*2.104,-.136,.046,.093,orange,1)
  bar(x*2.104,-.118,.053,.034,white,1)
  bar(x*2.09,-.265,.038,.023,0xF76D0B,1)
  bar(x*2.06,-.395,.12,.026,blue,2)
  bar(x*1.84,.021,.035,.026,blue,1)
  if not mag:
   bar(x*.751,.07,.162,.147,dusk)
   bar(x*.751,.155,.096,.051,metal)
  else:bar(x*.811,.19,.327,.37,dusk)
  for z in range(-150,150,4):
   box(x*2.12,-.285,z,.063,.17,.062,wall)
   box(x*1.93,.069,z,.055,.086,.284,blue,1)
   if z%12==0:
    box(x*2.01,.199,z,.15,.4,.09,wall)
    box(x*2.01,.426,z,.15,.086,.114,white,1)
 bar(0,5.38,.022,.023,wall)
 for z in range(-139,146,19):
  box(-2.84,3.19,z,.245,7.27,.224,dusk)
  box(-2.7,3.21,z,.042,6.72,.11,blue,1)
  box(-1.53,6.29,z,3.66,.127,.113,wall)
  beam((-2.83,4.86,z),(-.62,6.3,z),.08,wall,0)
  beam((-2.83,5.03,z),(-.55,6.55,z),.045,orange)
  box(0,5.911,z,.06,1.1,.044,wall)
  box(-2.82,6.87,z,.35,.12,.31,white,1)
 # The parallel span is placed on the far bank, keeping its masts behind the vehicle.
 for z in range(-171,173,38):
  box(-20,3.7,z,.84,9.2,1.22,dusk)
  box(-19.52,3.5,z,.081,8.,.08,orange,1)
  for x in (-19,-21):
   rope(x,.7,z,19.,-pi/2,pi/2,.384,dusk,0,43)
   rope(x+.22,.7,z,19.,-pi/2,pi/2,.068,orange if x==-19 else blue,1,43)
   rope(x,.7,z,18.5,-pi/2,pi/2,.112,orange if x==-19 else blue,1,43)
  for t in range(-18,19,2):
   rise=sqrt(18.88**2-t*t)
   box(-19,.71+rise/2,z+t,.061,rise,.061,0x809CDF,1)
   box(-19.0,.735,z+t,.116,.146,.12,orange,1)
 bar(-20,.40,3.75,.44,wall)
 bar(-18,.53,.078,.13,cyan,1)
 return geometry(s.triangles(),False)
def allocate(w):
 global W,H,fbo,out,raw,blur,halo,msaa
 W=w;H=9*w//16
 raw=ctx.texture((W,H),4);raw.repeat_x=raw.repeat_y=False;raw.use(3)
 fbo=ctx.framebuffer([raw],ctx.depth_renderbuffer((W,H)))
 msaa=ctx.simple_framebuffer((W,H),components=4,samples=4) if int(os.getenv("MIRROR_AA",4)) else fbo
 halo=ctx.texture((W//4,H//4),4);halo.repeat_x=halo.repeat_y=False;halo.use(4)
 blur=ctx.framebuffer([halo])
 out=ctx.simple_framebuffer((W,H),components=4)
def render(ver,i):
 night=ver=='night';f=fleet[ver]
 k=f[i//24];t=i/(len(f)*24.-1)
 speed=velo if night else [170]*(len(f)-2)+[200,210]
 d=sum(speed[:i//24])*.4/3.6+speed[i//24]*(i%24)/216-57.
 g=bridge(k=='fhm');solid,glass,tex=stock(k)
 pose=movement(t,night)
 eye=pose[:3];vp,D,X,Y=camera(eye,pose[3:6],pose[6],pose[7])
 sun=unit(np.array([-1.,.216,-.17 if night else .27]))
 if not night:sun=unit(np.array([-1.,.16,-.24]))
 sc=vp@np.array([*sun,0.])
 for pr in [G,S,T,P]:
  if 'night' in pr:pr['night']=float(night)
  if 'dist' in pr:pr['dist']=d
 for pr in [S,P]:
  for n,u in zip(['D','X','Y'],[D,X,Y]):pr[n].value=tuple(u)
 S['sun'].value=tuple(sun)
 P['sun'].value=tuple(.5+.5*sc[:2]/max(.001,sc[3]))
 P['eye'].value=tuple(eye)
 P['clock']=i/60
 P['beat']=float(max(0.,1-i%24/9.)**2)
 P['energy']=float(np.clip((t-.90)/.10,0,1)) if night else 0.
 msaa.use();msaa.clear()
 ctx.enable_only(gl.DEPTH_TEST)
 tex.use(0)
 for r in range(2):
  cam=vp if r==0 else vp@Hmirror
  e=eye if r==0 else (Hmirror@np.array([*eye,1.]))[:3]
  for pr in (G,T):
   pr['eye'].value=tuple(e)
   pr['vp'].write(cam.T.astype('f').tobytes())
   pr['ref']=float(r)
  solid.render()
  g.render()
  ctx.enable(gl.BLEND);ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE
  glass.render()
  ctx.disable(gl.BLEND)
 skyva.render(vertices=3)
 ctx.enable_only(0)
 if msaa is not fbo:ctx.copy_framebuffer(fbo,msaa)
 blur.use();bloomva.render(vertices=3)
 halo.build_mipmaps(0,5)
 out.use();postva.render(vertices=3)
 return out.read(components=3)
def main():
 sample='test'in sys.argv
 w=int(os.getenv('MIRROR_W','960' if sample else '1920'))
 allocate(w)
 for ver in [x for x in sys.argv if x in fleet]:
  t0=time.time()
  n=len(fleet[ver])*24
  if not sample:
   pipe=sp.Popen(['ffmpeg','-y','-nostdin','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-an','-filter_threads','1','-vf','vflip,scale=1920:1080:out_color_matrix=bt709:flags=lanczos,format=yuv420p','-c:v','libx264','-threads','1','-preset','veryfast','-crf','12','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',str(folder/f'{ver}.mp4')],stdin=sp.PIPE)
  for i in (list(range(0,n,15))+[n-1] if sample else range(n)):
   b=render(ver,i)
   if not sample:pipe.stdin.write(b)
   if sample or i%24==10:
    im=Image.frombytes('RGB',(W,H),b).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    im.save(folder/f'{ver}{"t" if sample else "m"}{i:03d}.jpg',quality=95,subsampling=0)
    print(ver,i,fleet[ver][i//24],round(time.time()-t0,2),flush=True)
  if not sample:pipe.stdin.close();assert pipe.wait()==0
if __name__=='__main__':main()
