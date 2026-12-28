"""SHIFT / 竞速，美术化的双线追车镜头。

运行示例
    python3 Promo/Shift/source/race.py short 1440 0 movie
    python3 Promo/Shift/source/race.py all 1440 0 movie
    python3 Promo/Shift/source/race_check.py
    python3 Promo/Shift/source/race.py all 2560 4 poster

约定把 1 个模型单位当作 1 米。按帧积分，主线按 250、310、350 km/h
分段。邻线 CRH380D 始终按 310 km/h 推进，310 段领先 4.7 m。
末 24 帧锁定站台机位，轨道和站台停住，运动模糊转到列车上。
两辆车各取镜头可见的前部，短版 2 节，全版带远景简化车厢最多 8 节。
速度、编组名称见追加包逐拍表。桥梁、站台和同轨道走向均为宣传片场景。
输出到 ${SHIFT_TMP:-/tmp/shift}/race。画面先以指定宽度渲染，再统一为 1080p60。
"""
import os,sys,json,time,subprocess as sp
from pathlib import Path
from math import *
from functools import lru_cache
import numpy as np
import moderngl as gl
from PIL import Image
from scipy.interpolate import PchipInterpolator
src=Path(__file__).resolve().parent
root=src.parents[2]
vsrc=src.parents[1]/'Velocity/source'
out=Path(os.environ.get("SHIFT_TMP","/tmp/shift"))/'race'
out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'Fine/Rail/tools'))
import preview
vehicles={v['id']:v for v in json.loads(preview.resource('mtr:mtr_custom_resources.json').read_text())['vehicles']}
cars={v['key']:v for v in json.loads((preview.ROOT/'gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';'))}
def norm(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-12)
context=gl.create_standalone_context(backend='egl')
context.gc_mode='auto'
c=context
trainvert="""#version 330
in vec3 pos,nor;
in vec2 tex;
in float kind;
uniform mat4 vp;
uniform vec3 eye;
uniform vec3 offset;
out vec3 p,n,l,reflection;
out vec2 uv;
flat out int mat;
uniform sampler2D env;
uniform float shed;
void main(){
 p=pos+offset;
 gl_Position=vp*vec4(p,1.);
 vec3 V=normalize(eye-p);
 n=nor;
 if(dot(V,n)<0.)n=-n;
 float d=clamp(dot(V,n),.0,1.);
 vec3 R=reflect(-V,n);
 vec3 G=textureLod(env,vec2(atan(R.x,R.z)*.159+.5,.5-asin(clamp(R.y,-1.,1.))*.318),1.35).rgb;
 vec3 E=mix(vec3(.84,.42,.29),vec3(.13,.29,.49),smoothstep(-.07,.42,R.y));
 reflection=.62*G*vec3(.67,.87,1.)+.74*E+.17*smoothstep(.84,1.,R.y);
 float fr=(1.-d)*(1.-d);fr*=fr;
 float sun=max(0.,dot(n,normalize(vec3(.92,.54,.74))));
 float b=cos(p.z*.2856);
 float shadow=smoothstep(.91,.995,b);
 l=(vec3(.36,.46,.63)+vec3(.23,.17,.18)*n.y + vec3(.77,.50,.32)*sqrt(sun)*(1.-.62*shadow)*(1.-.6*shed));
 float flare=max(0.,dot(R,normalize(vec3(-.99,.22,-.1))));
 float s=max(0.,dot(R,normalize(vec3(.92,.54,.74))));
 reflection+=vec3(1.,.56,.27)*(1.6*pow(flare,16.)+pow(s,32.));
 reflection+=vec3(.08,.25,.32)*fr;
 uv=vec2(tex.x,1.-tex.y);
 mat=int(kind+.1);
}"""
trainfrag="""#version 330
in vec3 p,n,l,reflection;
in vec2 uv;
flat in int mat;
uniform vec3 eye;
uniform sampler2D texmap;
uniform float shed,blur;
out vec4 rgba;
void main(){
 vec4 t=texture(texmap,uv);
 if(t.a<.015)discard;
 vec3 c=t.rgb;vec3 v=eye-p;
 float inv=inversesqrt(dot(v,v));
 vec3 V=v*inv;
 float f=clamp(1.-abs(dot(n,V)),0.,1.);
 float fr=f*f*f;
 vec3 a=c*l;
 bool glass=mat==13;
 bool dark=glass||(c.b>c.r*1.27&&c.b<.45&&c.r<.24&&p.y>1.6&&p.y<3.46);
 float ratio=dark?.49+.34*fr:.047+.35*fr;
 vec3 col=mix(a,reflection,ratio);
 if(mat==11)col=c*1.68+vec3(.12,.16,.19);
 if(mat==12)col=c*vec3(.95,.77,.55);
 if(mat==14)col*=.67;
 float wave=abs(fract((p.z+dot(n,V)*7.)*.0454545)-.5);
 float pulse=1./(1.+700.*wave*wave);
 float b=abs(fract((p.z+dot(n,V)*3.)*.22727)-.5);
 float h=1./(1.+b*b*43.);
 col+=((vec3(.41,.66,.82)*pulse+vec3(.7,.48,.25)*shed*h)*(ratio*.94+.065));
 col*=vec3(.91,.96,1.)+(1.-smoothstep(.2,1.56,p.y))*vec3(-.42,-.39,-.28);
 float fog=smoothstep(11.,105.,1./inv);
 col=mix(col,vec3(.56,.47,.56),fog*.94);
 col-=max(col-.65,vec3(0.))*.34;
 rgba=vec4(col,glass?.77:min(1.,blur*inv));
}"""
worldvert="""#version 330
in vec3 pos,nor;
in vec4 color;
uniform vec3 eye;
uniform mat4 vp;
uniform float gap;
out vec3 tint;
out vec3 p;
flat out int mat;
void main(){
 p=pos;
 gl_Position=vp*vec4(p,1.);
 mat=int(color.w+.1);
 vec3 n=nor;
 if(dot(n,eye-p)<0.)n=-n;
 float sun=max(0.,dot(n,normalize(vec3(.92,.54,.74))));
 vec3 c=color.rgb;
 tint=c*(vec3(.34,.44,.72)+vec3(.18,.20,.19)*n.y +vec3(.84,.53,.25)*sun);
 if(mat==1)tint=c;
}"""
worldfrag="""#version 330
in vec3 tint,p;
flat in int mat;
uniform vec3 eye;
uniform float gap,base,blur;
out vec4 rgba;
void main(){
 vec3 c=tint;
 if(mat==2||mat==3){
   float x=min(abs(p.x),abs(p.x+5.8));
   float z=base-p.z+float(p.x< -2.9)*gap;
   c*=1.-.76*(1.-smoothstep(.66,2.56,x))*smoothstep(-1.45,2.,z);
   float s=abs(fract(p.z*.04545)-.5);
   float flash=1./(1.+s*s*100.);
   c+=vec3(.04,.13,.22)*flash;
   if(mat==3)c+=vec3(.32,.26,.25)*(.22+.75*smoothstep(.92,.99,s*2.));
 }
 if(mat==4){
   float track=abs(p.x-2.79);
   c+=vec3(.36,.13,.06)/(1.+track*track*14.);
   c*=.75+.25*smoothstep(.005,.014,abs(fract(p.z*.72)-.5));
   c*=.84+.16*smoothstep(.005,.018,abs(fract(p.x*1.45)-.5));
 }
 vec3 q=eye-p;
 float d=length(q);
 float fog=1.-exp(-.0068*max(0.,d-10.));
 c=mix(c,vec3(.69,.49,.52),fog);
 rgba=vec4(c,min(1.,blur/d));
}"""
screenvert="""#version 330
out vec2 uv;
void main(){uv=vec2(gl_VertexID%2,gl_VertexID/2)*2.;gl_Position=vec4(uv*2.-1.,0.,1.);}"""
skyfrag="""#version 330
in vec2 uv;
uniform vec3 D,X,Y;
uniform float base;
uniform sampler2D sky;
out vec4 rgba;
void main(){
 vec3 v=normalize(D+(uv.x*2.-1.)*X+(uv.y*2.-1.)*Y);
 float u=atan(v.x,-v.z);
 float h=v.y;
 vec3 bg=texture(sky,vec2(u*.285-base*.00037-.11,.64-h*3.2)).rgb;
 vec3 color=mix(vec3(.93,.37,.24),vec3(.14,.19,.44),smoothstep(.03,.29,h));
 color=mix(color,vec3(.041,.09,.21),smoothstep(.23,.6,h));
 vec3 P=bg*vec3(.8,.46,.44)+vec3(.13,.06,.16);
 color=mix(P,color,smoothstep(.29,.68,bg.r)*smoothstep(.005,.055,h));
 float s=length(v-normalize(vec3(-.37,.139,-1.)));
 color+=vec3(1.,.52,.19)*(.60/(1.+66.*s*s)+.74/(1.+2700.*s*s)+1.-smoothstep(.026,.027,s));
 if(h<-.01){
   float d=-23./h;
   float q=base+d*v.z;
   float r=sin(.5*q+sin(v.x*93.))*smoothstep(.075,.37,-h);
   vec3 water=texture(sky,vec2(u*.285-base*.00037-.11,.77-.6*h+.004*r)).rgb;
   float glint=1./(1.+(u+.355)*(u+.355)*85.);
   vec3 lake=water*vec3(1.03,1.04,1.31)+vec3(.089,.070,.084)+vec3(1.,.48,.23)*glint*(.36+.066*r);
   color=mix(color,lake,smoothstep(.01,.04,-h));
 }
 rgba=vec4(color,0.);
}"""
postfrag="""#version 330
in vec2 uv;
uniform sampler2D raw;
uniform vec3 flow;
uniform vec2 sun;
uniform float flare,impact;
out vec4 rgba;
void main(){
 vec4 a=texture(raw,uv);
 vec3 c=a.rgb;
 vec2 q=uv-.5;
 if(a.a<.002){
  vec2 m=vec2(.38)/vec2(textureSize(raw,0));
  vec3 b=texture(raw,uv+vec2(m.x,m.y)).rgb+texture(raw,uv-vec2(m.x,m.y)).rgb;
  vec3 d=texture(raw,uv+vec2(m.x,-m.y)).rgb+texture(raw,uv-vec2(m.x,-m.y)).rgb;
  c=c*.38+(b+d)*.155;
 }
 if(a.a>.006){
  vec2 dir=(flow.xy-flow.z*q)*a.a;
  dir*=min(1.,.086/(length(dir)+.00001));
  float cnt=1.;
  for(int i=-3;i<=3;++i){
    vec4 b=texture(raw,uv+dir*(float(i)/3.));
    float w=clamp(200.*b.a,0.,1.);
    c+=b.rgb*w;
    cnt+=w;
  }
  c/=cnt;
 }
 vec2 e=(uv-sun)*vec2(1.778,1.);
 float z=dot(e,e);
 c+=vec3(.35,.12,.038)*flare*(1./(1.+z*13.)+.66/(1.+z*14.+e.y*e.y*14000.));
 c*=1.046-.67*dot(q,q);
 c=(c-.30)*1.075+.30;
 c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.13);
 c+=vec3(.008,.023,.048);
 c+=impact*vec3(.24,.39,.74)*(.3+1./(1.+abs(q.y)*40.));
 rgba=vec4(c,1.);
}"""

def scene(station):
 s=preview.Scenery(1)
 b=s.box
 beam=s.beam
 steel=(75,88,116); black=(22,27,48); cream=(188,195,219)
 gold=(255,173,44); ice=(91,215,255); pink=(255,77,76)
 # A 1 km viaduct, rectilinear architecture in the same scale as the train.
 def bar(x,y,w,h,col,mat=0):b(x,y,-410,w,h,920,col,mat)
 bar(-2.9,-.59,11.9,1.,(85,83,98),2)
 bar(-2.9,-1.71,10.76,1.67,steel)
 for x in [-5.8,0]:
  bar(x,-.082,3.45,.1,(94,89,98),2)
  for edge in [-.75,.75]:
   bar(x+edge,.082,.125,.129,(69,71,81),2)
   bar(x+edge,.156,.083,.048,(171,163,162),3)
  bar(x,5.39,.018,.018,(28,34,61))
  bar(x,6.27,.017,.02,(51,59,76))
  for z in np.arange(-865,48,.615):
   b(x,.002,z,2.77,.079,.286,(207,195,199),2)
 for x,sign in [(-8.62,-1),(2.82,1)]:
  if station and sign==1:continue
  bar(x,.006,.48,.33,(158,150,168))
  bar(x,.186,.041,.027,gold,1)
  bar(x+.18*sign,.48,.079,.75,steel)
  bar(x+.18*sign,.95,.079,.08,black)
  bar(x+.18*sign,.74,.079,.05,(55,128,184),1)
  bar(x+.33*sign,-.45,.11,.34,black)
  bar(x+.41*sign,-.46,.08,.11,gold,1)
  bar(x+.35*sign,-.85,.096,.044,(197,84,25),1)
  for z in range(-862,46,11):
   b(x+.18*sign,.61,z,.089,.91,.1,steel)
   b(x+.419*sign,-.46,z,.09,.11,.66,cream,1)
  for z in range(-858,42,44):
   if sign==1 and z< -100:
    # No intrusion of the jib into the movement of the tracking rig.
    continue
   b(x,.26,z,.52,.69,.61,steel)
   b(x,3.47,z,.17,7.28,.28,steel)
   b(x-sign*.089,3.41,z,.036,6.67,.17,black)
   b(x-sign*.11,3.59,z,.056,4.71,.09,ice,1)
   b(x,6.83,z,.64,.15,.24,black)
   b(x,6.77,z,.42,.08,.22,cream,1)
   dest=0 if sign==1 else -5.8
   beam((x,6.95,z),(dest-.41*sign,6.38,z),.057,steel)
   beam((x,5.12,z),(dest+.47*sign,6.53,z),.061,steel)
   beam((x-1.3*sign,5.78,z),(dest,5.39,z),.031,steel)
   b(dest,5.81,z,.028,.88,.029,black)
   b(x,7.2,z,.13,.13,.13,pink,1)
 for z in range(-836,55,22):
  b(-2.9,-2.74,z,10,.51,2.34,steel)
  b(-2.9,-14.,z,5.1,22.,2.12,black)
  for x in (-9.07,3.27):
   if station and x>0:continue
   b(x,-1.34,z,.29,3.,.30,black);b(x,-.87,z,1.31,.18,.30,steel)
   b(x,.82,z,.10,2.0,.10,steel)
   b(x,1.84,z,.23,.17,.26,ice,1)
   b(x,.48,z,.14,1.93,.14,(23,95,141),1)
 if station:
  bar(8.05,.49,12.40,1.76,(67,70,91))
  bar(8.05,1.35,12.41,.109,(159,152,145),4)
  bar(1.93,1.416,.16,.032,cream)
  bar(2.79,1.417,.17,.034,gold,1)
  bar(2.79,1.437,.083,.013,(255,217,85),1)
  bar(3.03,1.42,.05,.02,(207,128,42),1)
  bar(7.48,6.31,11.27,.39,steel)
  bar(7.48,6.57,11.47,.21,cream)
  bar(2.00,5.99,.17,.41,black)
  bar(2.13,5.91,.09,.054,(217,238,255),1)
  bar(4.36,6.04,.28,.12,(255,231,185),1)
  for z in range(-865,49,9):
   x=7
   b(x,3.8,z,.47,4.96,.64,cream)
   b(x,2.33,z,.52,1.84,.69,steel)
   b(x,3.35,z,.53,.18,.71,ice,1)
   b(x,5.87,z,9.9,.25,.42,steel)
   beam((x,4.52,z),(x-3.,5.89,z),.24,cream)
   b(2.79,1.45,z,.28,.014,.17,cream,1)
   b(4.49,4.99,z,2.13,.71,.19,black)
   b(4.49,5.28,z,2.13,.09,.20,ice,1)
   b(4.49,5.61,z,.12,.57,.09,black)
   b(3.69,4.91,z,.31,.38,.21,gold,1)
   b(4.78,5.03,z,1.16,.067,.21,cream,1)
   b(4.51,4.86,z,.67,.038,.21,cream,1)
 return s.triangles()
def build(t,program,train=True):
 if train:
  v=np.empty((len(t),3,9),'f')
  v[:,:,:5]=t[:,:15].reshape(-1,3,5)
  v[:,:,8]=t[:,18:19]
  code=t[:,15:18].astype('int')-1
  x=(code>>12)/2047.5-1;z=(code&4095)/2047.5-1
  y=1-abs(x)-abs(z);pen=np.maximum(-y,0)
  v[:,:,5:8]=norm(np.stack([x-np.copysign(pen,x),y,z-np.copysign(pen,z)],2))
  return c.vertex_array(program,[(c.buffer(v),'3f 2f 3f 1f','pos','tex','nor','kind')])
 v=np.empty((len(t),3,10),'f')
 v[:,:,:3]=t[:,:15].reshape(-1,3,5)[:,:,:3]
 v[:,:,6:9]=t[:,None,15:18]/255
 v[:,:,9]=t[:,18:19]
 a,b,e=[v[:,i,:3] for i in range(3)]
 v[:,:,3:6]=norm(np.cross(b-a,e-a))[:,None,:]
 return c.vertex_array(program,[(c.buffer(v),'3f 3f 4f','pos','nor','color')])
def proj(eye,target,fov,roll):
 D=norm(target-eye)
 X=norm(np.cross(D,[0,1,0]))
 Y=np.cross(X,D)
 th=radians(roll)
 X,Y=cos(th)*X+sin(th)*Y,-sin(th)*X+cos(th)*Y
 fx=1/tan(radians(fov/2));fy=fx*16/9
 R=np.array([X,Y,D])
 k=np.array([[fx,0,0,0],[0,fy,0,0],[0,0,1.0007,-.25],[0,0,1.,0]])
 view=np.eye(4);view[:3,:3]=R;view[:3,3]=-R@eye
 return k@view,D,X/fx,Y/fy
def camera(act,t):
 # A rising dolly, move between the two train noses, then arc over the advancing train.
 if act==0:
  k=[0,.36,.75,1]
  poses=[
   [9.,1.91,12.6, 0,2.,-4.9,42,0],
   [7.,2.37,14.1, 0,1.96,-5.,38,-2.5],
   [2.8,3.07,17.3, -1.66,1.68,-5.,32,-3.5],
   [-1.46,3.18,21.5,-2.73,1.8,-3.,34,0]]
 elif act==1:
  k=[0,.34,.77,1]
  poses=[
   [-1.46,3.18,21.5,-2.73,1.8,-3.,34,0],
   [-2.79,2.11,19.,-2.94,1.81,0.,33,0],
   [.93,5.,21.,-3.24,1.65,-2.,35,2.8],
   [6.2,8.7,19.4,-3.74,1.91,-2.88,42,5.8]]
 elif act==2:
  k=[0,.36,.72,1]
  poses=[
   [6.2,8.7,19.4,-3.74,1.91,-2.88,42,5.8],
   [12.,9.86,12.,-2.25,1.8,-4.,54,3.],
   [12.,4.55,7.,0.,1.98,-4.3,58,-2.],
   [6.7,1.65,3.94,0.,1.74,-4.39,64,-4.8]]
 else:
  k=[0,1]
  poses=[[3.83,2.27,26.85,0.,2.15,10.35,46.,0.],[3.83,2.27,26.85,0.,2.15,10.35,46.,0.]]
 return PchipInterpolator(k,poses)(t)
def breakdown(ver,frame):
 a,b,d=[96,96,96] if ver=='short' else [168,120,192]
 k0=250/3.6/60;k1=310/3.6/60;k2=350/3.6/60
 if frame<a:
  act=0;t=frame/a;dist=(frame-a)*k0-b*k1-d*k2;gap=4.7+(frame-a)*(k1-k0)
 elif frame<a+b:
  act=1;t=(frame-a)/b;dist=(frame-a-b)*k1-d*k2;gap=4.7
 elif frame<a+b+d-24:
  act=2;t=(frame-a-b)/(d-24);dist=(frame-a-b-d)*k2;gap=4.7-(frame-a-b)*(k2-k1)
 else:
  act=3;t=(frame-a-b-d+24)/24;dist=-24*k2;gap=4.7-(frame-a-b)*(k2-k1)
 pose=camera(act,t)
 eye=pose[:3]+[0,0,dist];tar=pose[3:6]+[0,0,dist]
 if act==3:
  dist+=t*24*k2
  amp=np.clip((t-.46)*4,0,1)
  eye+=[.018*amp*sin(t*22),.019*amp*sin(t*51),0.]
  pose[7]=.49*amp*sin(t*40)
 return act,t,dist,gap,eye,tar,*pose[-2:]

fleet={'short':'crh2a cr300bf crh5a cr300af crh380a crh380d crh3c crh380b cr400afz cr400bfc cr400bf cr400af'.split(),
       'all':'cr300bf crh5a crh2e cr300af crh2eng crh2g crh2a crh380cl crh380a crh3c crh380d crh380b cr400afa cr400bfb cr400afz cr400bfa cr400afb cr400bfc cr400bf cr400af'.split()}
def run(ver,width,samples,mode):
 w=width;h=w*9//16
 t0=time.monotonic()
 full=ver=='all'
 # Long chase exposes distant cars for several beats. Early depth rejection saves
 # work on small geometry hidden by the two leading cars.
 T=c.program(vertex_shader=trainvert,fragment_shader=trainfrag.replace('if(t.a<.015)discard;','') if full else trainfrag)
 S=c.program(vertex_shader=screenvert.replace('0.,1.);}', '.999997,1.);}') if full else screenvert,fragment_shader=skyfrag)
 G=c.program(vertex_shader=worldvert,fragment_shader=worldfrag)
 P=c.program(vertex_shader=screenvert,fragment_shader=postfrag)
 SVA=c.vertex_array(S,[]);PVA=c.vertex_array(P,[])
 T['env']=1;T['texmap']=0;S['sky']=2;P['raw']=3
 env=Image.open(root/'Fine/assets/textures/env.jpg').convert('RGB')
 e=c.texture(env.size,3,env.tobytes());e.build_mipmaps();e.use(1)
 sky=Image.open(vsrc/'sky.png').convert('RGB')
 bg=c.texture(sky.size,3,sky.tobytes());bg.build_mipmaps();bg.use(2)
 bg.repeat_y=False
 @lru_cache(maxsize=2)
 def land(station):return build(scene(station),G,False)
 @lru_cache(maxsize=3)
 def model(k):
  names=[a['id'] for a in cars[k]['formation'][:2]]
  t,atlas=preview.train(vehicles,names)
  tex=c.texture(atlas.size,4,atlas.tobytes());tex.build_mipmaps(0,3)
  tex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
  # Cabin furniture up to the first bogie. Passenger interiors are hidden behind body panels.
  t=t[(t[:,18]!=12)|(t[:,2]>-8.)]
  t=t[~((t[:,18]==14)&(t[:,2]<-32.))]
  if full:
   # Preserve the distant profile and livery with progressively reduced exterior geometry.
   tail=[a['id'] for a in cars[k]['formation'][2:8]]
   shift=sum(vehicles[x]['length'] for x in names)
   u,b=preview.train(vehicles,tail);b.close()
   u[:,2:15:5]-=shift
   p=u[:,:15].reshape(-1,3,5)[:,:,:3]
   area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5
   u=u[((u[:,18]==10)|(u[:,18]==13))&(area>.007+.000002*(u[:,2]+50)**2)]
   t=np.concatenate([t,u])
   t=t[np.argsort(-t[:,2],kind='stable')]
  solid=build(t[t[:,18]!=13],T)
  glass=build(t[t[:,18]==13],T)
  preview.obj.cache_clear();atlas.close()
  return solid,glass,tex
 fbo=c.simple_framebuffer((w,h),components=4,samples=samples)
 tmp=c.framebuffer([c.texture((w,h),4)])
 tmp.color_attachments[0].repeat_x=tmp.color_attachments[0].repeat_y=False
 tmp.color_attachments[0].use(3)
 final=c.simple_framebuffer((w,h),components=4)
 posters=[
   (2.42,2.53,16.4, -2.83,2.66,-1.55, 38.7,-2.2, 1.48,-248.5),
   (7.7,3.55,17., -3.37,3.34,-1.7, 36.4,3.6, 3.43,-241.6),
   (0.45,1.62,15.3, -2.79,2.7,-.5, 38.8,-1.27, 1.88,-356.)]
 def render(i):
  k=fleet[ver][i//24] if mode!='poster' else 'cr400af'
  st,t,base,gap,eye,tar,ang,roll=breakdown(ver,i)
  if mode=='poster':
   x,y,z,xx,yy,zz,ang,roll,gap,base=posters[i]
   eye=np.array([x,y,z+base]);tar=np.array([xx,yy,zz+base])
  vp,D,X,Y=proj(eye,tar,ang,roll)
  for pr in [T,G]:
   pr['vp'].write(vp.T.astype('f4').tobytes());pr['eye'].value=tuple(eye)
  for name,a in zip(['D','X','Y'],[D,X,Y]):S[name].value=tuple(a)
  G['base']=S['base']=base;G['gap']=gap
  T['shed']=float(st==3)
  speed=([250,310,350,350][st])/216
  ve=speed*.24
  P['flow'].value=(X[2]/np.dot(X,X)*ve*.5,Y[2]/np.dot(Y,Y)*ve*.5,D[2]*ve)
  pSun=vp@np.array([-.37,.139,-1.,0.])
  P['sun'].value=tuple(.5+.5*pSun[:2]/max(.01,pSun[3]))
  P['flare']=.6 if st==3 else min(1.,max(0.,pSun[3]))
  P['impact']=max(0.,1.-abs((t-.713)*4.7)) if st==3 else 0.
  G['blur']=0 if st==3 else 1.25
  T['blur']=(.125+1.10*np.clip((t-.36)*3.,0,1)) if st==3 else 0.
  fbo.use();fbo.clear(depth=1.)
  c.disable(gl.DEPTH_TEST)
  if not full:SVA.render(vertices=3)
  c.enable(gl.DEPTH_TEST)
  def draw(key,x,z):
   solid,glass,tex=model(key)
   tex.use(0)
   T['offset'].value=(x,0.,z)
   solid.render()
   c.enable(gl.BLEND)
   c.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE)
   glass.render()
   c.disable(gl.BLEND)
  draw(k,0.,base)
  draw('crh380d',-5.8,base+gap)
  land(st==3).render()
  if full:SVA.render(vertices=3)
  c.disable(gl.DEPTH_TEST)
  c.copy_framebuffer(tmp,fbo)
  final.use();PVA.render(vertices=3)
  return final.read(components=3),k
 def jpeg(frame,i):
  im=Image.frombytes('RGB',(w,h),frame).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  name=f'poster-{i}.jpg' if mode=='poster' else f'{ver}-{i:03d}.jpg'
  im.save(out/name,quality=96,subsampling=0)
 def log(i,key):print(ver,i,key,round(time.monotonic()-t0,2),flush=True)
 if mode=='movie':
  enc=sp.Popen(['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x{h}','-framerate','60','-i','-','-filter_threads','1','-vf','vflip,scale=1920:1080:out_color_matrix=bt709:flags=lanczos,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','1','-preset','veryfast','-crf','12','-movflags','+faststart',str(out/(ver+'.mp4'))],stdin=sp.PIPE)
  for i in range(len(fleet[ver])*24):
   frame,k=render(i)
   enc.stdin.write(frame)
   if i%24==10:jpeg(frame,i);log(i,k)
  enc.stdin.close();assert enc.wait()==0
 else:
  for i in (range(3) if mode=='poster' else map(int,mode.split(','))):
   frame,k=render(i);jpeg(frame,i);log(i,k)
 log('-','DONE')
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
