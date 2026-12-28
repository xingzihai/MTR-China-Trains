"""PRISM // The model-maker's rail table, shot from a first-person viewpoint.
Continues the preceding city shot on frame 120. Draw with table.py or inspect frames by number.
Shares the source city from Shift/atlas with the original scene extended into a room.
Hand, workshop and miniature luminous signs modelled here as original voxel props.
"""
import os,time,sys,subprocess,random,json
from math import *
from pathlib import Path
import numpy as np
from PIL import Image
import moderngl as gl
t0=time.time()
src=Path(__file__).resolve().parent
work=Path(os.environ.get('PRISM_TMP','/tmp/prism'))/'table'
work.mkdir(parents=True,exist_ok=True)
root=src.parents[2]
sys.path.insert(0,str(root/'Fine/Urban/tools'))
import preview as p
v={d['id']:d for d in json.loads(p.resource('mtr:mtr_custom_resources.json').read_text())['vehicles']}
spec=next(x for x in json.loads((p.ROOT/'gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';')) if x['key']=='smt')
train,atlas=p.train(v,[q['id'] for q in spec['formation']])
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-10)
W,H=1920,1080
ctx=gl.create_standalone_context(backend='egl')
ctx.gc_mode='auto'
prog=ctx.program(vertex_shader="""#version 330
uniform mat4 vp;
uniform vec3 eye,ex,ez,ey;
uniform float zoom;
in vec3 p,n,rgb;
in float mode;
in vec2 uv;
out vec3 pos,normal,colour;
flat out int m;
out vec2 tc;
void main(){
  pos=eye+p.x*ex+p.y*ey+p.z*ez;
  normal=n.x*ex+n.y*ey+n.z*ez;
  colour=rgb; m=int(mode+.5);tc=vec2(uv.x,1.-uv.y);
  gl_Position=vp*vec4(pos,1.);
}
""",fragment_shader="""#version 330
uniform vec3 cam;
uniform float clock,stage,tableau,tick,on;
uniform mat3 basis;
uniform sampler2D tex,env;
in vec3 pos,normal,colour;
in vec2 tc;
flat in int m;
out vec4 frag;
float sat(float u){return clamp(u,0.,1.);}
float beam(float u){return 1./(1.+u*u);}
float rep(float u,float f){return (fract(u/f+.5)-.5)*f;}
float hash(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
const vec3 cyan=vec3(.18,.9,1.5), gold=vec3(1.8,.61,.19);
void main(){
 vec3 v=cam-pos;float d=length(v);v/=d;
 vec3 n=normalize(normal);
 if(dot(v,n)<0.)n=-n;
 float up=sat(n.y);
 float lit=sat(dot(n,vec3(.66,.5,.56)));
 vec3 c=colour*(.46+.54*lit+.33*up);
 float alpha=1.;
 float fog=(d-length(cam-vec3(-35,5,-90))*.64*stage);
 vec3 atmosphere=vec3(.114,.221,.398);
 float ft=1.-exp(-max(fog-21.,0.)*.00163);
 float day=1.;
 vec3 local=basis*(pos-vec3(-75.,0.,-58.));
 if(m<20 && tick>=0. && (abs(local.x)>520.||abs(local.z)>325.))discard;
 if(m>=20){
  vec3 l=local*0.001;
  vec3 vn=basis*n;
  vec3 L=vec3(-.535,.38,-.37)-l;
  vec3 R=vec3(.676,.4,-.34)-l;
  vec3 sun=normalize(vec3(.31,.55,-.86));
  float a=sat(dot(normalize(L),vn))/(.38+dot(L,L)*5.);
  float b=sat(dot(normalize(R),vn))/(.38+dot(R,R)*6.);
  float key=sat(dot(vn,sun));
  float rim=sat(dot(vn,normalize(vec3(-.21,.82,.5))));
  vec3 hot=vec3(1.08,.588,.246);
  vec3 night=vec3(.18,.39,.81);
  vec3 lum=vec3(.22,.26,.34)+rim*vec3(.41,.35,.31)+hot*(a*1.83+b*1.49)+night*key*.89;
  vec3 lamp=vec3(.21,.83,1.1)*(on*sat(dot(normalize(vec3(.13,.18,.0)-l),vn)))/(.75+dot(l,l)*2.);
  vec3 base=colour;
  float age=hash(floor(local.xz*.07+vec2(0.,local.y*.053)));
  if(m==20||m==21){ // oiled wood, planks and end-grain
    vec2 grain=vec2(local.x*.038+local.y*.05,(abs(vn.y)>.5?local.z:local.y)*.15);
    if(abs(vn.x)>.7)grain=vec2(local.z*.018,local.y*.19);
    base*=.81+.16*hash(floor(grain))+.19*hash(floor(grain*vec2(.23,.48)));
    float g=beam((local.z+157.)*.0039)*beam((abs(local.x)-353.)*.0043);
    if(m==20&&local.y< -33.&&vn.y>.9){
      base*=.91-.63*g;
      vec2 pt=local.xz;
      float AO=0.;
      AO+=.92*beam(max(abs(pt.x)-519.,0.)*.018)*beam(max(abs(pt.y)-323.,0.)*.038);
      AO+=.91*beam(max(abs(pt.x-271.)-119.,0.)*.035)*beam(max(abs(pt.y-441.)-80.,0.)*.072);
      AO+=.91*beam(max(abs(pt.x-645.)-62.,0.)*.031)*beam(max(abs(pt.y-411.)-53.,0.)*.045);
      AO+=.83*beam(max(abs(pt.x+437.)-162.,0.)*.087)*beam(max(abs(pt.y-470.)-85.,0.)*.073);
      AO+=.83*beam(max(abs(pt.x-684.)-71.,0.)*.017)*beam(max(abs(pt.y-160.)-64.,0.)*.043);
      AO+=.91*beam(max(abs(pt.x+821.)-103.,0.)*.027)*beam(max(abs(pt.y-24.)-57.,0.)*.046);
      AO+=.91*beam(max(abs(pt.x-688.)-133.,0.)*.027)*beam(max(abs(pt.y+70.)-61.,0.)*.046);
      AO+=.69*beam(max(abs(pt.x+879.)-50.,0.)*.026)*beam(max(abs(pt.y-362.)-44.,0.)*.041);
      AO+=.81*beam(max(abs(pt.x+683.)-59.,0.)*.028)*beam(max(abs(pt.y+256.)-48.,0.)*.039);
      AO+=.88*beam(max(abs(pt.x-684.)-71.,0.)*.023)*beam(max(abs(pt.y+252.)-64.,0.)*.029);
      base*=max(.16,1.-AO);
      base+=hot*(.34*beam((pt.x-673.)*.009)*beam((pt.y-167.)*.0083)+.35*beam((pt.x+841.)*.01)*beam((pt.y-372.)*.009));
      base+=vec3(.09,.29,.37)*on*beam((pt.y-348.)*.036);
    }
  }else if(m==22){ // metal bevels, gloss
   vec3 r=reflect(-v,n);
   float f=pow(1.-abs(dot(v,n)),3.);
   base+=vec3(.42,.54,.84)*(.39*beam(r.y*5.)+.56*f);
   base+=.83*hot*pow(sat(dot(basis*r,normalize(L))),32.);
  }else if(m==24){ // stitched fabric and skin pixels
   base*=.912+.119*age;
  }
  c=base*(lum+lamp*.54);
  if(m==23)c=colour;
  if(m==22 && local.y<18. && local.x>110. && local.z>345.){
   float x=local.x-290.,z=local.z-416.-105.*on;
   float shadow=beam(x*.011)*beam(z*.015)*(smoothstep(68.,89.,tick)-smoothstep(126.,147.,tick));
   c*=1.-shadow*.75;
   c+=vec3(.03,.32,.43)*on*beam((local.x-183.)*.059)*beam((local.z-418.)*.018);
  }
  if(m==24&&local.z>372.&&local.x>146.&&tick>65.&&tick<146.)c+=vec3(.06,.20,.27)*on*sat(-vn.y);
  if(m==25)c=colour*(.145+on*1.66);
  if(m==26)c=colour*(.19+(1.-on)*1.08);
  if(m==27)c=colour*(.2+.72*on);
  if(m==28)c=colour*(.87+.16*age);
  if(m==29)c=colour*(.85+.15*sin(clock*1.8));
  if(m==30){ // stepped evening sky
   float h=sat((local.y+120.)*.00149);
   c=mix(vec3(1.,.47,.28),vec3(.20,.19,.44),smoothstep(.06,.44,h));
   c=mix(c,vec3(.025,.066,.18),smoothstep(.44,.93,h));
   vec2 g=floor(local.xy/19.);
   c+=vec3(.75,.76,.98)*step(.995,hash(g));
   c+=vec3(.28,.09,.22)*beam((local.x-194.)*.003)*beam((local.y-432.)*.004);
  }
  if(m==31){
   float height=local.y;
   c=colour*vec3(.68,.63,.83);
   float k=hash(floor(local.xy/vec2(24,24)));
   c+=vec3(.67,.385,.17)*step(.75,k)*(1.-step(.31,abs(fract(local.x/24.)-.5)))*(1.-step(.31,abs(fract(height/24.)-.5)));
  }
  if(tick>=172. && m!=32){
   float k=smoothstep(172.,214.,tick);
   vec3 q=local-vec3(214.,196.,0.);
   c*=1.-k*.63*beam(q.x*.0036)*beam((q.y-27.)*.0027);
  }
  if(m==32){
   c=colour*(.96+.3*beam((local.y-204.)*.041));
  }
  ft=.126*sat((d-550.)*.0008);
 }else if(m>=10){
   vec4 t=texture(tex,tc);
   float w=pow(1.-sat(dot(n,v)),3.);
   vec3 r=reflect(-v,n);
   vec3 e=textureLod(env,vec2(atan(r.x,r.z)*.159+.5,.5-asin(clamp(r.y,-1.,1.))*.318),m==13 ? 1.5:4.).rgb;
   e=(e*vec3(.4,.56,.84)+vec3(.19,.09,.16)*beam(6.*r.y));
   float z=pos.z;
   float strip=beam(rep(z,16.)*.52);
   float ref=beam(rep(z+r.z*22.,16.)*.82);
   float refl=beam(rep(z+r.z*9.+5.,16.)*1.);
   float side=beam(rep(z-7.,16.)*.75);
   c=t.rgb*(vec3(.39,.5,.7)+vec3(.51,.4,.37)*lit+up*vec3(.18,.20,.21)+.22*strip);
   bool glass=m==13||(t.r<.21&&t.b>1.22*t.r&&pos.y>13.5);
   vec3 glint=(cyan*ref*.32+gold*refl*.25+cyan*strip*.14+gold*side*.16);
   if(glass){
    c=mix(t.rgb*vec3(.6,.77,.95),e,.38+.49*w)+vec3(.08,.23,.38)*beam(42.*r.y)+glint*.66;
    if(m==13)alpha=.72+.28*w;
   }else c=mix(c,e,.034+.29*w)+glint*(w*.52+.084);
   if(m==11)c=t.rgb*1.68+vec3(.07,.1,.18);
   if(m==12)c=t.rgb*vec3(1.,.83,.75);
   c+=w*vec3(.14,.51,.69)*max(0.,n.x);
   if(m!=11)c*=vec3(.709,.718,.742);
   ft*=.72;
 }else if(m==1){ // light
   c=colour;ft*=.42;
 }else if(m==2||m==3||m==4){ // voxel glass walls
   if(up<.2){
    float horiz=abs(n.x)>.5?pos.z:pos.x;
    vec2 grid=vec2(horiz*.386,pos.y*.292);
    vec2 g=floor(grid);
    float tag=hash(g);
    vec2 win=abs(fract(grid)-.5);
    float on=smoothstep(.52,.535,tag);
    if(m==4)on=smoothstep(.29,.3,tag)*(.26+.74*hash(vec2(g.x,7.)));
    float a=(1.-smoothstep(.33,.42,win.x))*(1.-smoothstep(.245,.33,win.y));
    vec3 window=m==3?mix(vec3(.48,.21,.09),vec3(1.11,.77,.43),tag):mix(vec3(.04,.15,.34),vec3(.38,.72,.95),tag);
    c+=a*window*on*(.26+.75*hash(vec2(17.,g.y)));
    c+=beam(rep(pos.y+.14,3.42)*7.)*vec3(.045,.075,.124);
    if(m==4)c+=vec3(.075,.14,.29)*step(.45,win.x);
    c*=.58+.42*smoothstep(0.,22.,pos.y);
   }
 }else if(m==5){ // water, ripples and reflected voxel lights
   float ripple=hash(floor(pos.xz*vec2(.61,2.)+vec2(clock*.72,0.)));
   float phase=pos.x*.22+pos.z*.094+ripple*.65;
   float u=pos.z+.64*pos.x+92.;
   vec3 spec=gold*beam((u+84.)*.07)+cyan*beam((u-47.)*.12)+vec3(1.,.13,.4)*beam((u+20.)*.077);
   c=vec3(.022,.098,.174)+vec3(.019,.081,.12)*ripple;
   c+=spec*(.09+.47*pow(ripple,7.))*pow(sin(phase),2.);
   c+=.23*gold*beam((pos.z+82.)*.18)*ripple;
   ft*=.55;
 }else if(m==6){ // embedded tracers on elevated tracks
   float radius=length((pos.xz-vec2(0.,-79.))*vec2(1.,.85));
   float a=1.-smoothstep(-20.,12.,radius-stage*467.);
   float head=beam((radius-stage*467.)*.053);
   c=colour*(.17+1.25*a+1.7*head);
   ft*=.13;
 }else if(m==7){
   c=colour*(.52+.5*lit+.38*up);
   float road=rep(pos.z,8.);
   float shadow=smoothstep(-1.2,.2,pos.z-(-271.+clock*119.4444));
   c*=.44+.56*shadow;
   c+=vec3(.06,.125,.17)*beam(road*.89);
   c*=1.-.32*step(abs(road),.045);
 }else if(m==8){
   c+=vec3(.08,.16,.24)*beam(rep(pos.z,16.)*.6);
 }
 if(m<20){
  ft*=1.-.82*tableau;
  float rpm=length((local.xz-vec2(272.,339.))*vec2(1.,1.));
  float delta=rpm-(tick-120.)*12.0;
  float state=(1.-smoothstep(-30.,22.,delta))*on;
  float head=beam(delta*.025)*on;
  c*=1.-.23*tableau+.36*head;
  if(m==1 || m==6)c*=1.-.35*tableau+.95*state+1.5*head;
  if(m==6)c+=colour*(state*.68+head*1.42);
  if(m==6 || m==1)c+=vec3(.23,.57,.72)*head;
  if(m==8)c+=vec3(.06,.65,.81)*state;
  if(m==7)c+=vec3(.12,.28,.35)*state;
  if(m==1 && abs(local.z-9.)<240.)c+=vec3(.01,.03,.032)*state;
  if(m==2||m==3||m==4)c+=vec3(.11,.25,.28)*head+vec3(.16,.32,.33)*state*(.31+.62*up);
  if(m==5)c+=vec3(.14,.54,.66)*(.36*state+.26*head);
  if(m==0&&local.y<1.1)c+=.27*state*vec3(.09,.14,.19);
 }
 c=mix(c,atmosphere,ft);
 frag=vec4(c,alpha);
}""")
quad="""#version 330
out vec2 uv;
void main(){
 vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 uv=p;gl_Position=vec4(p*2.-1.,1.,1.);
}"""
def pass2(shader):
 p=ctx.program(vertex_shader=quad,fragment_shader="#version 330\nin vec2 uv;out vec4 frag;\n"+shader)
 return p,ctx.vertex_array(p,[])
sky,skyv=pass2("""uniform mat3 ray;
void main(){vec3 r=normalize(ray*vec3(uv*2.-1.,1.));
 vec3 c=mix(vec3(.37,.32,.48),vec3(.025,.092,.225),smoothstep(-.09,.30,r.y));
 c+=vec3(.57,.24,.09)*pow(max(0.,dot(r,normalize(vec3(-.75,.085,-.68)))),42.);
 frag=vec4(c,1.);
}""")
bright,bv=pass2("""uniform sampler2D orig;
void main(){
 vec2 d=vec2(1./1920.,1./1080.);
 vec3 c=(texture(orig,uv+d).rgb+texture(orig,uv-d).rgb+texture(orig,uv+vec2(d.x,-d.y)).rgb+texture(orig,uv-vec2(d.x,-d.y)).rgb)*.25;
 frag=vec4(c*smoothstep(.63,1.,max(c.r,max(c.g,c.b))),1.);
}""")
blur,blv=pass2("""uniform sampler2D orig;uniform vec2 delta;
void main(){vec3 c=texture(orig,uv).rgb*.20416;
 for(int i=1;i<=2;i++){
 vec2 d=delta*(i==1?1.40733:3.29421);
 c+=(texture(orig,uv+d).rgb+texture(orig,uv-d).rgb)*(i==1?.30401:.09391);}
 frag=vec4(c,1.);
}""")
final,fv=pass2("""uniform sampler2D orig,bloom,halo;
void main(){
 vec2 s=2.*uv-1.;
 float v=1.066-.121*dot(s,s);
 vec2 q=vec2(.465/1920.,.465/1080.);
 vec3 c=(texture(orig,uv+q).rgb+texture(orig,uv-q).rgb+texture(orig,uv+vec2(q.x,-q.y)).rgb+texture(orig,uv+vec2(-q.x,q.y)).rgb)*.25;
 vec3 a=texture(bloom,uv).rgb;
 vec3 b=texture(halo,uv).rgb;
 c+=a*.24+b*.46;
 c=(c-.16)*1.092+.154;
 c=mix(vec3(dot(c,vec3(.31,.57,.12))),c,1.064);
 c*=v;
 vec3 hi=max(c-vec3(.8),vec3(0.));
 c=min(c,vec3(.8))+hi/(hi*5.+1.);
 frag=vec4(c,1.);
}""")
fb=ctx.simple_framebuffer((W,H),components=4,samples=int(os.getenv("TABLE_MSAA","0")))
def target(w,h):
 t=ctx.texture((w,h),4)
 t.repeat_x=False;t.repeat_y=False
 return t,ctx.framebuffer([t])
ori,out=target(W,H);a1,b1=target(W//4,H//4);a2,b2=target(W//4,H//4);a3,b3=target(W//8,H//8);a4,b4=target(W//8,H//8)
master=ctx.simple_framebuffer((W,H),components=4)
for u,j in [('orig',0),('bloom',1),('halo',2)]:final[u].value=j
img=ctx.texture(atlas.size,4,atlas.tobytes());img.build_mipmaps(0,4)
env=Image.open(root/'Fine/assets/textures/env.jpg').convert('RGB')
imgenv=ctx.texture(env.size,3,env.tobytes());imgenv.build_mipmaps(0,5)
prog['tex']=0;prog['env']=1
def vao(a):
 b=ctx.buffer(a)
 return ctx.vertex_array(prog,[(b,'3f 2f 3f 3f 1f','p','uv','n','rgb','mode')])
def stock(t):
 v=t[:,:15].reshape(-1,3,5)
 a=np.zeros((len(t),3,12),np.float32);a[:,:,:5]=v;a[:,:,11]=t[:,18:19]
 code=t[:,15:18].astype('int')-1
 x=(code>>12)/2047.5-1
 z=(code&4095)/2047.5-1
 y=1-abs(x)-abs(z)
 pen=np.maximum(-y,0)
 n=np.stack([x-np.copysign(pen,x),y,z-np.copysign(pen,z)],2)
 a[:,:,5:8]=unit(n)
 return vao(a)
smt=stock(train[train[:,18]!=13]);glass=stock(train[train[:,18]==13])
del train
class Scene:
 def __init__(self):
  self.c=[];self.b=[]
 def cube(self,x,y,z,w,h,d,col,m=0):self.c.append((x,y,z,w,h,d,*col,m))
 def beam(self,u,v,w,h,col,m=0):self.b.append((*u,*v,w,h,*col,m))
 def build(self):
  corners=np.array([[x,y,z] for x in [-.5,.5] for y in [-.5,.5] for z in [-.5,.5]],np.float32)
  quads=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
  idx=quads[:,[0,1,2,0,2,3]].reshape(-1,3)
  cubes=np.array(self.c,np.float32).reshape(-1,10)
  a=cubes[:,None,:3]+corners*cubes[:,None,3:6]
  c=cubes[:,6:]
  if self.b:
   b=np.array(self.b,np.float32);u,v=b[:,:3],b[:,3:6]
   z=unit(v-u);x=unit(np.cross(np.array([0,1,0],np.float32),z));y=np.cross(z,x)
   mat=np.stack([x*b[:,6:7],y*b[:,7:8],v-u],1)
   a=np.concatenate((a,corners@mat+((u+v)*.5)[:,None,:]))
   c=np.concatenate((c,b[:,8:]))
  if self is world_ref and not bak:
   q=a.mean(axis=1)-[-75.,0.,-58.]
   u=np.abs(q[:,0]*.703845-q[:,2]*.71035)
   v=np.abs(q[:,0]*.71035+q[:,2]*.703845)
   w=np.max(np.abs(a-a.mean(axis=1)[:,None,:]),axis=(1,2))*1.42
   keep=(u<520.+w)&(v<325.+w)
   a=a[keep];c=c[keep]
  t=a[:,idx,:].reshape(-1,3,3)
  data=np.zeros((len(t),3,12),np.float32)
  data[:,:,:3]=t
  data[:,:,5:8]=unit(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))[:,None,:]
  data.reshape(len(a),-1,12)[:,:,8:]=c[:,None,:]
  print('triangles',len(data),flush=True)
  return vao(data)
def mul(c,f):return tuple(x*f for x in c)
white=(.88,.94,1.);ice=(.24,.91,1.42);gold=(1.52,.58,.12);rose=(1.42,.093,.35);blue=(.14,.42,1.25);mint=(.04,1.36,.73)
steel=(.29,.38,.51);cold=(.089,.166,.3);ink=(.035,.076,.131)
rng=random.Random(43217)
def choose(seq):return rng.choice(seq)
world=Scene();box=world.cube;beam=world.beam

# Maglev viaduct. The track top is inside the train's wrap-around skirt.
for z in range(-552,545,8):
 box(0,11.86,z+4,2.32,.99,7.98,steel,7)
 box(0,11.18,z+4,1.74,.43,7.96,cold)
 box(0,10.86,z+4,2.37,.23,7.97,steel)
 for x in [-1.16,1.16]:
  box(x,11.72,z+4,.057,.19,7.93,ink)
  box(x,11.41,z+4,.056,.072,7.92,ice,1)
  box(x,10.89,z+4,.047,.052,7.9,blue,1)
  box(x,11.64,z+4,.046,.036,6.67,white)
 if z%16==0:
  box(0,5.7,z,1.42,9.94,1.54,cold,8)
  box(0,10.4,z,2.42,.72,1.94,steel)
  box(0,1,z,2.47,.69,2.61,steel)
  box(-2.04,10.35,z,4.22,.43,.42,steel)
  box(-3.98,13.87,z,.153,7.5,.153,cold)
  box(-3.892,14.21,z,.055,5.48,.122,mul(ice,.77),1)
  box(-3.98,17.04,z,.18,.43,.42,white,1)
  box(-3.98,17.58,z,.23,.11,.27,rose,1)
  box(-3.98,12.41,z,.19,.1,15.99,steel)
  box(-3.98,11.68,z,.16,.081,15.99,cold)
  box(-3.98,12.48,z,.175,.051,15.99,gold,1)
# Scenic river, stepped quay walls, road grid.
box(-160,-.45,0,2500,.66,2048,(.073,.22,.36),5)
def offset(z):return round(25*sin(z*.012-1.2)/5)*5
def river(z):return -142+offset(z)
for z in range(-965,966,10):
 for s in [-1,1]:
  edge=river(z)+s*60
  box(edge+s*482,.34,z,964,.79,10.02,(.066,.138,.207))
  box(edge+s*1.82,.86,z,3.66,.41,10.08,(.27,.33,.43))
  box(edge,.75,z,.08,.18,10.,gold,1)
  box(edge+s,1.84,z,.14,2.13,.14,steel)
  box(edge+s,2.91,z,.31,.35,.33,mul(gold,1.2),1)
  box(edge+s*7,.81,z,6,.09,10.,ink)
  box(edge+s*6.4,.91,z,.12,.081,5.,gold,1)
  box(edge+s*5.7,.91,z,.26,.051,1.6,white,1)
# Broad roads overland.
for x in range(-633,624,54):
 if -252<x<-42:continue
 box(x,.77,0,6.9,.072,1600,ink)
 for s in [-1,1]:
  box(x+s*3.3,.816,0,.085,.023,1600,mul(ice,.35),1)
 for j in range(32):
  z=rng.uniform(-455,425);ind=choose([-1,1])
  box(x+ind*1.84,1.24,z,1.61,.81,3.5,choose([steel,cold,ink,white]))
  box(x+ind*1.84,1.31,z+ind*1.76,1.5,.21,.16,gold if ind<0 else rose,1)
# define centerlines by arc length
class Line:
 def __init__(self,points,col,w=5.5,lights=True,spacing=24):
  self.pts=np.asarray(points)
  self.ss=np.r_[0,np.cumsum(np.linalg.norm(np.diff(self.pts,axis=0),axis=1))]
  self.L=self.ss[-1]
  self.col=col
  for a,b in zip(self.pts,self.pts[1:]):
   axis=unit(np.cross([0,1,0],b-a));z=unit(b-a)
   beam(a-z*.37,b+z*.37,w,1.43,cold)
   beam(a+[0,.78,0]-z*.15,b+[0,.78,0]+z*.15,w+.35,.29,steel)
   for sign in [-1.,1.]:
    delta=axis*(w*.5*sign)+[0,.42,0]
    beam(a+delta-z*.29,b+delta+z*.29,.56,.94,col,6)
    delta=axis*(w*.51*sign)+[0,1.05,0]
    beam(a+delta-z*.29,b+delta+z*.29,.54,.33,col,6)
    delta=axis*.85*sign+[0,1.,0]
    beam(a+delta-z*.15,b+delta+z*.15,.23,.13,ink)
  for s in np.arange(0.,self.L,spacing):
   x,y,z=self.at(s)
   box(x,y*.5,z,1.72,y-.59,1.83,cold)
   box(x,y-1.,z,2.97,.68,2.97,steel)
   if lights:
    a=unit(np.cross([0,1,0],self.at(s+.1)-self.at(s-.1)))
    x,y,z=np.asarray([x,y,z])+a*(w*.5-.08)
    box(x,y+2.62,z,.14,4.1,.14,steel)
    box(x,y+4.68,z,.42,.34,.42,col,1)
 def at(self,s):return np.array([np.interp(s,self.ss,z) for z in self.pts.T])
def path(x,y,z,col):
 return Line(np.stack((x,np.full_like(x,y),z),1),col)
u=np.arange(-720.,720.,7.)
green=path(u,6.7,-78.+np.maximum(u-58.,0.)*.44,mint)
red=path(u,9.6,122.-u*.22,rose)
azure=path(u,6.7,-378.-u*.23,blue)
sapphire=path(139.+63.*np.sin(u*.011),10.,u,ice)
golden=path(-295.+42.*np.cos(u*.009),14.,u,gold)
a=np.linspace(0,2*pi,139)
orb=path(69.+116.*np.cos(a),21.,-75.+126.*np.sin(a),gold)
orange=path(u,7.,279.+51.*np.sin(u*.012),gold)
robin=path(u,27.,-.73*u+54.*np.sin(u*.007)+10.,(.56,.41,1.41))
routes=[green,red,azure,sapphire,golden,orb,orange,robin]
# Suspension bridge at the mouth of downtown.
for st in [-1,1]:
 z=-78+st*4
 box(-161,6.3,z,165.,1.05,.91,(.69,.27,.16))
 box(-161,7.,z,165.,.34,.68,gold,1)
 for x in [-218,-104]:
  box(x,21.,z,2.86,42.82,2.72,(.61,.22,.145))
  box(x+1.45,26,z,.13,31.5,1.21,gold,1)
  box(x,42.7,z,3.04,.37,3.11,(1.,.21,.04),1)
  if st>0:
   for y in (33.,38.7):
    box(x,y,-78,2.43,1.11,9.94,(.59,.22,.16))
    box(x,y+.61,-78,1.1,.24,9.32,gold,1)
 def cable(x):
  dx=abs(x+161)
  if dx<=57:return 13.+28.*(dx/57.)**2
  return 41.-(dx-57.)*.64
 for x in range(-268,-54,3):
  y=cable(x);y1=cable(x+3)
  beam([x,y,z],[x+3,y1,z],.58,.52,gold,1)
  box(x,4.+.5*y,z,.104,y-8.,.104,(.68,.31,.18))
  box(x,y+.37,z,.39,.43,.39,white,1)
# Landmarks. A stepped, deliberately voxel-scale Oriental Pearl and towers.
def pearl(x,z):
 for a in [0,2*pi/3,4*pi/3]:
  dx,dz=cos(a),sin(a)
  beam([x+22*dx,0,z+22*dz],[x+4*dx,36,z+4*dz],3.5,3.5,steel)
  beam([x+24*dx,0,z+24*dz],[x+6*dx,36,z+6*dz],.58,.69,ice,1)
  box(x+4*dx,76,z+4*dz,3.1,76,3.1,(.49,.56,.68))
  box(x+5.65*dx,76,z+5.65*dz,.78,76,.78,white,1)
  box(x+4*dx,77,z+4*dz,3.52,26,3.52,(.41,.23,.49))
 for y in range(65,93,6):box(x,y,z,10,1,10,rose,1)
 box(x,128,z,2.12,42,2.12,white,1);box(x,149,z,.83,16,.83,rose,1)
 box(x,157,z,1.84,.93,1.84,white,1)
 for y,r in [(42,15),(112,11),(134,4)]:
  for j in range(-r,r+1):
   rd=round(sqrt((r+.4)**2-j*j))
   for i in range(0,rd,2):
    l=round(sqrt(rd*rd-i*i))
    color=(.84,.19,.41) if (j+23)%3 else (1.,.29,.44)
    if j in [0,1]:color=(.22,.32,.55)
    if j in [-2,2]:color=(1.21,.59,.49)
    box(x,y+j,z,2*l,1.,(i+1)*2,color,1 if j not in [0,1] else 4)
   if j%2==0:
    for a in np.arange(0.,2*pi,.24):
     box(x+cos(a)*rd,y+j,z+sin(a)*rd,.48,.56,.48,(1.53,.55,.57),1)
pearl(-41,-205)
def deco(x,z,h):
 for j in range(9):
  rad=28-1.8*j;yy=h*(1-(1-j/9)**1.48);y2=h*(1-(1-(j+1)/9)**1.48)
  box(x,(y2+yy)*.5,z,rad,y2-yy,rad,(.17,.25,.42),4)
  box(x,y2,z,rad+.41,.67,rad+.41,gold,1)
  for dx in [-1,1]:
   for dz in [-1,1]:
    box(x+dx*(.5*rad-.31),(yy+y2)*.5,z+dz*(.5*rad-.31),.62,y2-yy,.62,mul(gold,.77),1)
 box(x,h+6,z,2.8,12,2.8,cold)
 box(x,h+9,z,.89,17,.89,gold,1)
deco(-244,-217,121.)
deco(-272,-254,138.)
# footprints blocked by elevated routes and camera
rpts=np.vstack([r.pts for r in routes])[:,::2]
def ok(x,z,rad):
 if abs(x)<rad+7 or abs(x-river(z))<71+rad:return False
 if (x+41)**2+(z+205)**2<(rad+22)**2:return False
 if (x+250)**2+(z+230)**2<(rad+36)**2:return False
 return np.min(np.sum((rpts-[x,z])**2,axis=1))>(rad+4)**2
def tower(x,z,w,d,h):
 tint=choose([steel,cold,(.1,.21,.28),(.21,.19,.3),(.13,.28,.44),(.11,.13,.23)])
 tag=choose([2,2,3,3,4]);rim=choose([gold,ice,ice,blue,rose])
 box(x,.5*h,z,w,h,d,tint,tag)
 box(x,h+.64,z,w*.63,1.34,d*.67,mul(tint,.68))
 if h>31:
  box(x,h-.93,z,w*1.02,.61,d*1.02,mul(rim,.7),1)
  for s in [-1.,1.]:
   box(x+w*.48*s,h*.5,z+d*.5,.53,h,.29,mul(rim,.52),1)
  box(x-.41*w,h+1,z+.4*d,.48,.78,.56,rose,1)
  if h>74:
   box(x,h+6,z,.64,12,.64,steel)
   box(x,h+12,z,.77,1,.72,rose,1)
for x in range(-644,393,27):
 for z in range(-690,476,27):
  w=rng.randint(9,20);d=rng.randint(11,23);radius=hypot(w,d)*.5
  if not ok(x,z,radius):continue
  h=choose([14,18,23,33,42,53,68])
  if x>6 and z>-230:h*=.39
  if x>-77 and z>-141:h=min(15.,h)
  if x<-210 and z<-90:h*=1.42
  if x>0 and -310<z<-90 and x<78:h=min(9,h)
  if x>100 and z>-180:h*=.75
  tower(x,z,w,d,h)
for i in range(658):
 x=rng.randint(-465,365);z=rng.randint(-433,353)
 if not ok(x,z,1.1):continue
 box(x,2.22,z,.83,3,.83,ink)
 box(x,4.4,z,3.36,3.42,3.36,choose([(.024,.21,.24),(.047,.27,.23),(.03,.18,.19)]))
 box(x,6.64,z,2.25,1.52,2.25,(.077,.27,.24))
# Station canopy and platforms, aligned with east-west line at -78.
for x0 in [53.]:
 for z0 in [-78.]:
  for s in [-1,1]:
   z=z0+5.7*s
   box(x0,8.31,z,58.,.72,5.27,steel)
   box(x0,8.72,z-2.42*s,58.,.09,.37,gold,1)
   for x in np.arange(x0-26,x0+28.,5.2):
    box(x,11.32,z,.4,5.8,.45,white)
    box(x,14.5,z-1.49*s,.46,.61,9.6,ice,1)
   box(x0,14.1,z-1.68*s,59.,.68,9.74,(.17,.32,.48))
   box(x0,14.55,z,58.,.18,.33,gold,1)
world_ref=world;bak=True;original=world.build();bak=False;fixed=world.build();world_ref=None
del world
# Articulated miniature consists on the surrounding lines.
def mini(col):
 s=Scene()
 s.cube(0,2.68,0,3.12,2.89,12.32,(.86,.93,1.))
 s.cube(0,2.94,0,3.16,1.05,12.39,ink)
 s.cube(0,2.197,0,3.18,.49,12.39,col,1)
 s.cube(0,4.21,0,2.93,.24,12.08,white,1)
 s.cube(0,4.44,0,2.35,.34,5.17,steel)
 for i in range(6):
  s.cube(0,2.96,-4.95+i*1.98,3.18,.73,1.43,(1.13,.71,.43),1)
 for x in [-.89,.89]:s.cube(x,2.61,6.24,.55,.37,.12,white,1)
 return s.build()
sets=[mini(c) for c in [rose,mint,gold,blue,ice]]
traffic=[
 (0,1,405,37,6,1),(0,2,907,-38,7,2),(0,1,607,33,6,0),(1,3,436,29,7,1),(1,0,933,-31,6,2),
 (2,2,521,31,7,2),(2,3,904,-37,7,3),(3,0,516,28,5,0),(3,4,844,-33,6,1),
 (4,1,488,29,8,1),(4,2,681,33,7,2),(4,0,967,-34,6,0),
 (5,3,30,32,5,4),(5,2,209,32,5,2),(5,1,412,32,5,0),(5,4,608,32,5,1),
 (6,1,506,37,6,4),(6,2,821,-34,7,1),(7,3,768,-37,8,2),(7,2,423,39,8,1)]

def sat(x):return max(0,min(1,x))
def smooth(x):u=sat(x);return u*u*(3-2*u)
def lerp(x,y,t):return x*(1-t)+y*t
def place(obj,x,y,z,dx=0.,dz=1.):
 prog['ey'].value=(0.,1.,0.)
 prog['eye'].value=(x,y,z);prog['ex'].value=(dz,0.,-dx);prog['ez'].value=(dx,0.,dz)
 obj.render()

# Local workshop axes. The city has a machined edge and is mounted in a warm timber plinth.
origin=np.array([-75.,0.,-58.])
heading=.79
B=np.array([[cos(heading),0.,sin(heading)],[0.,1.,0.],[-sin(heading),0.,cos(heading)]])
prog['basis'].write(B.astype('f4').tobytes())
def inst(obj,pos=(0.,0.,0.),rot=np.identity(3)):
 prog['eye'].value=tuple(origin+B@pos)
 prog['ex'].value,prog['ey'].value,prog['ez'].value=map(tuple,(B@rot).T)
 obj.render()
def rx(a):return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def ry(a):return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
def rz(a):return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
wood=(.44,.239,.121);oak=(.58,.343,.163);mahogany=(.259,.116,.065);copper=(.71,.36,.17)
night=(.069,.104,.16);shadow=(.032,.047,.083);graphite=(.155,.196,.239);linen=(.891,.81,.67);teal=(.021,.338,.347)
mint2=(.131,1.19,.965);coral=(1.,.173,.084);bulb=(1.7,1.11,.51);brite=(1.7,.77,.26)
reds=(.758,.123,.060);blue2=(.105,.28,.458);mustard=(.989,.615,.121);skin=(.97,.63,.38)
room=Scene()
def cube(x,y,z,w,h,d,c,m=20):room.cube(x,y,z,w,h,d,c,m)
def pole(a,b,w,h,c,m=22):room.beam(a,b,w,h,c,m)
# control strip containing the pivot and a row of status lamps
def slab(x,y,z,w,h,d,c,trim):
 cube(x,y,z,w,h,d,c,22)
 cube(x,y+h*.5+2,z,w-6,4,d-6,trim,22)
 cube(x,y+h*.5+5,z,w-15,2,d-15,c,22)
 for dx in [-1,1]:
  for dz in [-1,1]:
   px=x+dx*(w/2-15);pz=z+dz*(d/2-15)
   cube(px,y+h/2+7,pz,7,3,7,steel,22)
   cube(px,y+h/2+9,pz,2,.75,5,shadow,22)
ax=np.array([264.,23.,434.])
slab(264,-23,434,261,32,181,graphite,copper)
cube(264,-1,434,83,1.8,145,shadow,23)
cube(264,5,434,44,9,133,night,23)
for s in [-1,1]:
 x=264+26*s
 cube(x,12,434,16,24,73,cold,22)
 cube(x,28,434,13,17,51,steel,22)
 cube(x,34,434,14,14,32,graphite,22)
 cube(x+9*s,24,434,5,16,16,copper,22)
 cube(264+49*s,.35,434,3,3,119,linen,23)
 for j in range(-3,4):
  cube(264+57*s,.5,434+j*18,8 if j%2 else 14,3,2,linen,23)
for j in range(4):
 cube(176,0,393+j*26,27,6,19,night,22)
 cube(176,4,393+j*26,21,3,12,[coral,brite,ice,mint2][j],26 if j<2 else 25)
for k in range(-7,8):
 cube(351,0,434+k*8,31,4,4,shadow,22)
for s in [-1,1]:
 cube(264,1.,434+s*65,45,5,7,mint2 if s==1 else coral,25 if s==1 else 26)
# City surround
for s in [-1,1]:
 cube(523*s,-17,0,8,47,666,night,22)
 cube(526*s,6.8,0,2,2,664,copper,22)
 cube(0,-17,329*s,1055,47,8,graphite,22)
 cube(0,6.9,328*s,1040,2,1.5,copper,22)
 cube(0,-10.2,334*s,1035,2.6,1.9,ice,25)
 cube(0,-24.,335*s,1040,1.3,1.16,steel,22)
 for j in range(-8,9):
  cube(j*58,6.81,331*s,6,1,3,bulb,23)
for x in (-534,534):
 for z in [-320,320]:cube(x,-12,z,19,53,41,copper,22)
cube(0,-22,0,1048,40,660,shadow,22)
cube(0,-29,0,1088,22,683,mahogany)
cube(0,-37,0,1098,9,690,graphite,22)
# Dresser, tools, warm lamps
def lamp(x,z,side):
 cube(x,-23,z,135,34,116,night,22)
 cube(x,-5,z,118,6,102,copper,22)
 cube(x,15,z,36,41,42,graphite,22)
 for u in [-1,1]:
  pole((x,14,z+14*u),(x+side*61,201,z-73+14*u),13,13,teal,22)
  pole((x+side*61,201,z-73+14*u),(x-side*85,290,z+12+14*u),13,13,teal,22)
 cube(x+side*61,201,z-73,39,35,66,copper,22)
 cube(x-side*85,290,z+12,38,32,52,copper,22)
 for j in range(4):
  d=54+j*31
  cube(x-side*85,269-j*20,z+12,d,21,d,teal,22)
 cube(x-side*85,203,z+12,149,8,149,bulb,23)
 cube(x-side*85,188,z+12,93,27,93,bulb,23)
lamp(-663,-261,-1)
def books(x,z,number,y=-39):
 for j in range(number):
  w=rng.randint(23,39);h=rng.randint(118,198)
  cc=choose([blue2,reds,linen,teal,cold,coral,mul(mahogany,1.4)])
  cube(x+w*.5,y+h/2,z,w,h,105,cc,21)
  for h0 in [17,h-19,h-24]:cube(x+w*.5,y+h0,z+53,w*.95,3,1,linen,22)
  cube(x+w*.5,y+h*.56,z+53,w*.54,22,2,mahogany,22)
  x+=w+3
def pot(x,y,z,f=1):
 cube(x,y+61*f,z,117*f,119*f,96*f,mul(reds,.86),21)
 cube(x,y+103*f,z,129*f,18*f,104*f,copper,21)
 cube(x,y+119*f,z,109*f,5*f,89*f,mahogany,22)
 for i in range(15):
  dx=rng.randint(-2,2);dz=rng.randint(-2,2)
  h=rng.randint(55,163)-7*(abs(dx)+abs(dz))
  cube(x+dx*21*f,y+(117+h*.5)*f,z+dz*18*f,24*f,h*f,24*f,choose([(.19,.405,.22),(.4,.625,.165),(.058,.311,.22)]),24)
pot(685,-39,-254,1.3)
books(568,-88,7)
books(-929,0,7)
def lantern(x,y,z,s):
 for q in [-1,1]:
  cube(x,y+q*76*s,z,117*s,20*s,103*s,graphite,22)
  cube(x,y+q*64*s,z,91*s,11*s,92*s,copper,22)
  for b in [-1,1]:cube(x+q*44*s,y,z+b*43*s,8*s,131*s,8*s,graphite,22)
 cube(x,y,z,78*s,128*s,75*s,bulb,23)
 cube(x,y+96*s,z,61*s,28*s,62*s,night,22)
 cube(x,y+126*s,z,27*s,28*s,26*s,copper,22)
lantern(695,80,166,1.32)
lantern(-874,33,370,.88)
# Desk blueprint with a miniature tram and coloured pencils.
cube(-450,-39,463,341,2.5,175,(.073,.219,.364),22)
for n in range(-10,11):cube(-450+n*15,-36.6,463,.87,.66,167,(.17,.47,.58),23)
for n in range(-5,6):cube(-450,-36.6,463+n*15,329,.67,.87,(.17,.48,.59),23)
for n in range(3):
 x=-559+n*91;z=458
 cube(x,-32,z,87,8,24,shadow,22)
 cube(x,-19,z,88,24,26,linen,22)
 cube(x,-17,z,89,9,27,night,22)
 for k in range(6):cube(x-34+k*13,-17,z,10,6,27.5,ice,27)
 cube(x,-25,z,89,5,27.6,coral,23)
 cube(x,-6,z,87,1.5,23,white,22)
for idx,cc in enumerate((mustard,teal,coral)):
 z=391+idx*22; x=-221+idx*14
 pole((x,-31,z),(x+140,-31,z+51),11,12,cc,22)
 pole((x+140,-31,z+51),(x+154,-31,z+56),8,9,linen,21)
 pole((x+154,-31,z+56),(x+158,-31,z+57.5),4,5,graphite,22)
# chunky cup with a square handle
for j in range(4):
 cube(626,11+j*6,392,121+j*2,108+2*j,122+j*2,teal,22)
cube(626,86,392,114,1,114,mahogany,23)
for s in [-1,1]:cube(706,28+s*39,392,59,14,28,teal,22)
cube(733,28,392,16,81,28,teal,22)
# Desk and shelf
for j in range(-6,6):
 cube(0,-73,j*110+5,2320,64,109,mul(wood,.83+rng.random()*.405),20)
cube(0,-67,619,2327,68,96,mahogany)
cube(0,-49,665,2313,3.5,4,copper,22)
for x in [-885.,885.]:
 cube(x,-393,306,114,618,93,mahogany)
 cube(x,-366,336,97,494,49,cold,22)
for n in range(11):
 cube(0,-716,n*180-652,2900,18,176,mul(wood,.62),20)
for x in [-955,955]:
 cube(x,301,-505,384,690,187,mahogany)
 for j in range(3):
  y=125+j*216
  cube(x,y,-409,342,185,91,night,20)
  cube(x,y+92,-358,340,4,7,bulb,23)
  if j==1:books(x-130,-361,8,y-91)
  elif j==0:books(x-130,-361,6,y-91)
  else:
   pot(x+62,y-92,-362,.64);lantern(x-99,y-28,-360,.7)
for x in [-738,738]:
 cube(x,208,-542,88,1390,141,mahogany)
 cube(x-35,287,-466,3,1361,6,copper,22)
for y in [-258.,388.]:cube(0,y,-556,1466,22,84,mahogany)
for y in [-10.,568.]:
 cube(0,y,-561,1581,33,144,wood)
 cube(0,y+20,-561,1579,12,153,oak)
for x in [-455.,0.,455.]:cube(x,264,-569,22,567,63,wood)
# Voxel landscape outside the window
for x in range(-2200,2250,72):
 h=rng.randint(180,375)
 cube(x,h*.5-226,-1200,67,h+380,105,choose([cold,night,graphite]),31)
 cube(x,h-36,-1200,47,19,73,steel,28)
 if rng.random()>.79:
  cube(x,h+3,-1200,4,76,4,steel,28)
  cube(x,h+41,-1200,8,7,8,coral,23)
for x in range(-2200,2260,66):
 h=rng.randint(149,245)
 cube(x,h*.5-142,-930,67,h+300,80,choose([night,shadow,night]),31)
 if rng.random()<.48:cube(x,h+7,-930,37,34,56,graphite,31)
for n in [-1.,1.]:
 cube(n*1590.,-40,-604,1718,2300,79,mahogany)
 cube(n*1280.,12,-301,63,1560,1610,wood)
cube(0,925,-578,3226,686,100,mahogany)
cube(0,315,-578,23,523,33,copper,22)
for j in range(54):
 x=rng.randint(-115,105)*21
 z=-1210-rng.randint(0,21)*30
 y=rng.randint(17,33)*21
 cube(x,y,z,rng.randint(5,24)*21,21*rng.randint(1,3),70,(.23,.20,.36),28)
for j in range(-4,5):
 size=round(sqrt(4.8**2-j*j))
 cube(677,455+j*20,-1140,(2*size+1)*20,20,23,(1.45,1.22,.78),23)
cube(0,380,-1800,6540,3900,40,night,30)
roomV=room.build()
# Human-scale voxel hand, right cuff, sleeve, fingers, wrist fastening. Handle points along local +Y.
room=Scene()
cube(0,43,0,22,94,22,copper,22)
cube(0,39,0,15,74,23,steel,22)
cube(0,85,0,94,35,35,reds,22)
for sign in [-1,1]:
 cube(sign*46,85,0,10,37,37,coral,23)
 cube(sign*54,85,0,7,31,31,graphite,22)
 cube(sign*58.2,85,0,3,18,18,linen,23)
leverV=room.build()
room=Scene()
# Grasp wraps over grip, with three visible folded finger segments and a thumb.
cube(13,31,-1,75,32,71,skin,24)
cube(14,37,18,69,21,52,mul(skin,1.03),24)
for i in range(4):
 w=18;u=-17+i*18
 cube(u,8,-28,w-1.1,35,20,mul(skin,.992-i*.019),24)
 cube(u,-11,-23,w-1.1,13,27,mul(skin,.9-i*.021),24)
cube(-24,14,28,23,37,26,mul(skin,1.02),24)
cube(-28,-4,23,18,11,24,mul(skin,.88),24)
cube(25,25,53,62,51,59,skin,24)
handV=room.build()
room=Scene()
cube(0,0,16,81,76,36,shadow,24)
cube(0,0,26,84,80,7,mint2,23)
cube(0,0,34,84,80,8,linen,24)
cube(0,0,274,97,98,473,blue2,24)
cube(0,0,53,102,103,34,night,24)
cube(0,0,76,103,101,12,mustard,24)
cube(0,0,91,103,101,12,coral,24)
cube(0,50,165,31,5,103,linen,24)
for i in range(3):cube(0,54,132+26*i,21,3,13,teal,22)
armV=room.build()


# Rail hologram, three slashes assembled by scrolling beams from the miniature.
gems=[]
for j,colour in enumerate((coral,(1.22,1.38,1.56),ice)):
 room=Scene()
 for n in (-1.,1.):
  cube(n*20,83.,0,6,166,6,colour,32)
  cube(n*13,83.,0,2,166,4,colour,32)
 cube(0,83.,0.,18,166,4,mul(colour,.87),32)
 for y in np.arange(2.,166.,9.):
  cube(0,y,-1,41,4,3,mul(colour,.82),32)
 for y in [0.,165.]:
  cube(0,y,0,46,4,7,colour,32)
 gems.append(room.build())
room=Scene()
for idx in range(91):
 x,z=rng.randint(-397,397),rng.randint(-270,240)
 h=rng.randint(6,126)
 cube(x,h*.5,z,1.14,h,1.07,choose([blue2,teal,copper]),23)
 cube(x,h,z,3.6,3.6,3.6,choose([ice,white,bulb]),23)
spark=room.build()
from scipy.interpolate import PchipInterpolator
# Camera pose in modelmaker coordinates; start at exactly the Shift atlas view.
def initial():
 t=2.;rise=smooth((t-.6)/1.46);late=(t-2.2)/2
 z=-271.+t*(430/3.6)
 a=lerp(.515-.124*sin(pi*sat(t/1.1)),.84+.146*late,rise)
 pitch=lerp(-.017+.078*smooth(t/1.),.63+.071*late,rise)
 R=lerp(14.69-1.34*sin(pi*sat(t/.98)),417.+33.*late,rise**2.05)
 eye=np.array([-.0,13.94,z])
 eye=lerp(eye,np.array([-83.,29.,-41.+14.*late]),rise**3.0)
 eye+=np.array([sin(a)*cos(pitch),sin(pitch),cos(a)*cos(pitch)])*R
 focus=a-lerp(.1328,.016,rise)
 Z=unit(np.array([sin(focus)*cos(pitch),sin(pitch),cos(focus)*cos(pitch)]))
 return [*(B.T@(eye-origin)),*(B.T@(eye-origin-R*Z)),1310.-25.*late,-.068*sin(pi*rise)]
camkeys=[[0,*initial()],
 [5,7,285,398,-13,28,9,1292,-.01],
 [23,-56,448,873,-44,41,-22,1121,-.037],
 [46,5,451,1096,4,46,38,1138,0.],
 [62,51,419,1014,79,31,133,1166,.014],
 [87,109,296,790,215,14,279,1235,.018],
 [107,157,219,685,271,30,408,1133,.016],
 [120,162,210,689,274,45,408,1183,-.009],
 [128,167,216,697,269,38,410,1108,-.007],
 [141,188,276,794,160,37,258,1132,-.02],
 [179,193,464,1046,-68,39,26,1154,-.035],
 [216,114,508,1164,-197,70,-38,1209,-.009],
 [277,13,491,1080,-225,89,-54,1268,0.],
 [383,-130,402,995,-229,96,-63,1325,.009]]
K=np.array(camkeys)
curve=PchipInterpolator(K[:,0],K[:,1:])
def draw(i,legacy=False):
 t=(i+120.)/60
 pose=curve(i)
 eye=origin+B@pose[:3];tar=origin+B@pose[3:6];f,roll=pose[-2:]
 kick=exp(-abs(i-121)/6.4)
 f+=43*kick
 roll+=.009*cos(i*.92)*kick
 Z=unit(eye-tar);X=unit(np.cross([0.,1.,0.],Z));Y=np.cross(Z,X)
 X,Y=X*cos(roll)+Y*sin(roll),Y*cos(roll)-X*sin(roll)
 view=np.eye(4);view[:3,:3]=np.array([X,Y,Z]);view[:3,3]=-view[:3,:3]@eye
 near=2.94;far=9200.
 vp=np.array([[2*f/W,0,0,0],[0,2*f/H,0,0],[0,0,-(far+near)/(far-near),-2*far*near/(far-near)],[0,0,-1,0]])@view
 def upload(u,A):u.write(A.T.astype('f4').tobytes())
 fb.use();fb.clear(.025,.049,.14)
 if legacy:
  ctx.enable_only(0)
  upload(sky['ray'],np.stack([X*(W*.5/f),Y*(H*.5/f),-Z],1))
  skyv.render(vertices=3)
 ctx.enable_only(gl.DEPTH_TEST)
 img.use(0);imgenv.use(1)
 upload(prog['vp'],vp);prog['cam'].value=tuple(eye);prog['clock'].value=t;prog['stage'].value=smooth((t-1.18)/1.34)
 prog['tableau'].value=0 if legacy else smooth(i/29.);prog['tick'].value=-1 if legacy else i;prog['on'].value=smooth((i-118)/4.)
 ctx.enable(gl.CULL_FACE)
 theta=lerp(-.787,.91,smooth((i-99)/21.))
 L=rx(theta)
 if not legacy:inst(leverV,ax,L)
 if 55<i<158:
  enter=1.-smooth((i-61.)/34.);leave=smooth((i-124.)/27.)
  Hrot=ry(.14-.18*enter+.6*leave)@rx(-.174+.128*smooth((i-97)/23.)-.27*leave)
  center=ax+L@[0,85,0]+[237*enter+331*leave,94*enter+16*leave+27*sin(leave*pi),155*enter+222*leave]
  inst(handV,center,Hrot)
  wrist=center+Hrot@[23,27,64]
  inst(armV,wrist,ry(.697+.3*leave-.096*smooth((i-98.)/24.))@rx(.31+.11*enter+.15*leave))
 if i>139 and i<225:
  u=smooth((i-139)/86.)
  inst(spark,[u*176.,6+148*u,0],np.diag([1.-.82*u,.05+.9*sin(pi*u),1.-.92*u]))
 if i>=169:
  for m,part in enumerate(gems):
   z=smooth((i-169-m*8.)/27.)
   if z<.001:continue
   sc=.85+.06*sin(pi*(i-211.)/185.)
   inst(part,np.array([212.+(m-1)*70.,155.+4.1*sin((i-207)*.042),74]),rx(-.157)@np.array([[sc,.48*z*sc,0],[0,z*sc,0],[0,0,z*sc]]))
 if i<33:
  ctx.disable(gl.CULL_FACE)
  place(smt,0,12.,-271.+t*(430/3.6))
  ctx.enable(gl.CULL_FACE)
 for no,sid,start,speed,count,_ in traffic:
  path=routes[no]
  for j in range(count):
   arc=start+t*speed-copysign(12.69*j,speed)
   if no==5:arc=arc%path.L
   if not 0.<arc<path.L:continue
   vec=path.at(arc)
   fwd=unit(path.at(min(path.L,arc+5.))-path.at(max(0.,arc-5.)))*copysign(1.,speed)
   place(sets[sid],*vec,fwd[0],fwd[2])
 place(original if legacy else fixed,0,0,0)
 if not legacy:inst(roomV)
 ctx.disable(gl.CULL_FACE)
 if i<33:
  ctx.enable(gl.BLEND)
  place(glass,0,12.,-271.+t*(430/3.6))
 ctx.enable_only(0)
 ctx.copy_framebuffer(out,fb)
 ori.use(0);b1.use();bv.render(vertices=3)
 for a,b,delta in [(a1,b2,(4./W,0.)),(a2,b1,(0.,4./H)),(a1,b3,(15./W,0.)),(a3,b4,(0.,15./H))]:
  a.use(0);b.use();blur['delta'].value=delta;blv.render(vertices=3)
 ori.use(0);a1.use(1);a4.use(2);master.use();fv.render(vertices=3)
 return master.read(components=3,alignment=1)
def render():
 frames=list(map(int,sys.argv[1:]))
 if not frames:
  ff='ffmpeg -nostdin -hide_banner -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf vflip,scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -preset veryfast -crf 12 -color_primaries bt709 -color_trc bt709 -colorspace bt709'.split()
  proc=subprocess.Popen(ff+[str(work/'end.mp4')],stdin=subprocess.PIPE)
 for i in frames or range(384):
  if i==0:raw=draw(i,True)
  elif i<17:
   left=np.frombuffer(draw(i,True),dtype='u1').astype(np.uint16)
   right=np.frombuffer(draw(i),dtype='u1').astype(np.uint16)
   m=round(smooth(i/17.)*255)
   raw=((left*(255-m)+right*m)//255).astype('u1').tobytes()
  else:raw=draw(i)
  if frames or i%12==0 or i==383:
   print(i,round(time.time()-t0,3),flush=True)
   im=Image.frombytes('RGB',(W,H),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
   im.save(work/f'f{i:03d}.jpg',quality=95)
   im.resize((880,495),Image.Resampling.LANCZOS).save(work/f's{i:03d}.jpg',quality=92)
  if not frames:proc.stdin.write(raw)
 if not frames:
  proc.stdin.close();assert proc.wait()==0
if __name__=='__main__':render()
