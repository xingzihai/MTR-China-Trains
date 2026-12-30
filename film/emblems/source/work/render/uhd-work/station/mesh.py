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
W,H=3840,2160
fine=Path.cwd()/'Fine'
series=sys.argv[1]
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
f=5000
yaw=atan2(eye[0],eye[2])-atan2(670,f)
vp=np.array([[2*f/W,0,0,0],[0,2*f/H,228/H,0],[0,0,-1.0002,-.18],[0,0,-1,0]])@view(eye,[sin(yaw),0,cos(yaw)])
sun=unit(np.array([.68,1.,.81]))
center=np.array([0,1.9,-14.])
light=np.diag([1/16,1/18,-1/100,1])@view(center+sun*37,sun)
ctx=gl.create_standalone_context(backend='egl')
assert 'Intel' in ctx.info['GL_RENDERER'], ctx.info['GL_RENDERER']
print(ctx.info['GL_RENDERER'],flush=True)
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
uniform vec3 eye,sun;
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
 for(int i=0;i<4;i++)sh+=texture(sm,sp+vec3(float(i%2)-.5,float(i/2)-.5,0.)*.00024)*.25;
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
 vec3 c=mix(tint,vec3(.2,.23,.42),.45*(1.-exp(-max(0.,-p.z-8.)*.016)));
 outcol=vec4(c,alpha);
 float effect=mat==11?.995:(window?.8:.06+.32*fr+.09*max(0.,N.y));
 data=vec4(clamp((1.-p.z)/48.,0.,1.),R.z*.5+.5,effect,alpha);
}""")
depth=ctx.depth_texture((4096,4096));depth.compare_func='<='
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
def render(car):
 t0=time.time()
 key=car['key']
 # Dolly back along the viewing axis for the two double-deckers.
 rig=eye*np.array([1.20,1.,1.20]) if key in ('hkt','hkt2') else eye
 camera=np.array([[2*f/W,0,0,0],[0,2*f/H,228/H,0],[0,0,-1.0002,-.18],[0,0,-1,0]])@view(rig,[sin(yaw),0,cos(yaw)])
 prog['vp'].write(camera.T.astype('f4').tobytes())
 prog['eye'].value=tuple(rig)
 names=[q['id'] for q in car['formation']]
 if series=='Rail' and fleet.index(car)>=38:
  names=names[next(j for j,x in enumerate(names) if not x.startswith(('cn_df','cn_hxd','cn_ss'))):]
 chosen=[];length=0.
 for name in names:
  chosen.append(name);length+=vehicles[name]['length']
  if length>46:break
 t,atlas=preview.train(vehicles,chosen,card=car)
 tex=ctx.texture(atlas.size,4,atlas.tobytes())
 tex.build_mipmaps(0,3);tex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR;tex.anisotropy=min(ctx.max_anisotropy,16);tex.use(0)
 solid=mesh(t[t[:,18]!=13]);glass=mesh(t[t[:,18]==13]) if (t[:,18]==13).any() else None
 depthfb.use();depthfb.clear(depth=1.)
 ctx.enable_only(gl.DEPTH_TEST)
 solid[2].render()
 fbo.use();fbo.clear(0,0,0,0,depth=1.)
 solid[1].render()
 if glass:
  ctx.enable(gl.BLEND);ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA
  glass[1].render()
 with open(folder/(key+'.buf'),'wb') as ff:
  for i,sf in enumerate(singles):
   ctx.copy_framebuffer(out,sf)
   d=out.read(components=4)
   a=np.frombuffer(d,np.uint8).reshape(H,W,4)[::-1].copy()
   ff.write(a)
   if i==0:
    im=Image.fromarray(a[:,:,:3])
    im.resize((640,360),Image.Resampling.LANCZOS).save(folder/(key+'.jpg'),quality=92)
 for m in (solid,glass):
  if m:
   for obj in m:obj.release()
 tex.release();atlas.close()
 preview.obj.cache_clear()
 print(series,key,chosen[0],round(time.time()-t0,2),flush=True)
for car in fleet:
 if len(sys.argv)>2 and car['key'] not in sys.argv[2:]:continue
 if (folder/(car['key']+'.buf')).exists() and (folder/(car['key']+'.buf')).stat().st_size==W*H*8:continue
 render(car)
