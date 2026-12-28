"""SHIFT / all lines. MTR Shanghai TR08 from the pack, original voxel night diorama.
Run from Desktop/MTR with dependencies in README. 'test' makes a few sample frames.
All coordinates are metres. The scenic city, trains on background lines and dimensions
of landmarks are original miniatures and deliberately stylized for the final pullback.
"""
import os,time,sys,subprocess,random,json
from math import *
from pathlib import Path
import numpy as np
from PIL import Image
import moderngl as gl
t0=time.time()
src=Path(__file__).resolve().parent
work=Path(os.environ.get('SHIFT_TMP','/tmp/shift'))/'atlas'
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
uniform vec3 eye,ex,ez;
uniform float zoom;
in vec3 p,n,rgb;
in float mode;
in vec2 uv;
out vec3 pos,normal,colour;
flat out int m;
out vec2 tc;
void main(){
  pos=eye+p.x*ex+p.y*vec3(0.,1.,0.)+p.z*ez;
  normal=n.x*ex+n.y*vec3(0.,1.,0.)+n.z*ez;
  colour=rgb; m=int(mode+.5);tc=vec2(uv.x,1.-uv.y);
  gl_Position=vp*vec4(pos,1.);
}
""",fragment_shader="""#version 330
uniform vec3 cam;
uniform float clock,stage;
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
 if(m>=10){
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
fb=ctx.simple_framebuffer((W,H),components=4,samples=0)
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
fixed=world.build()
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
 prog['eye'].value=(x,y,z);prog['ex'].value=(dz,0.,-dx);prog['ez'].value=(dx,0.,dz)
 obj.render()
def draw(i,ver):
 t=i/60
 fast=True # shared camera path
 rise=smooth((t-.6)/(1.46 if fast else 1.81))
 light=smooth((t-1.18)/(1.34 if fast else 1.65))
 late=(t-2.2)/2.
 z=-271.+t*(430/3.6)
 a=lerp(.515-.124*sin(pi*sat(t/1.1)),.84+.146*late,rise)
 pitch=lerp(-.017+.078*smooth(t/1.),.63+.071*late,rise)
 R=lerp(14.69-1.34*sin(pi*sat(t/.98)),417.+33.*late,rise**2.05)
 f=lerp(2500.,1310.-25.*late,smooth((t-.28)/1.67))
 eye=np.array([-.0,13.94,z])
 eye=lerp(eye,np.array([-83.,29.,-41.+14.*late]),rise**3.0)
 eye+=np.array([sin(a)*cos(pitch),sin(pitch),cos(a)*cos(pitch)])*R
 split=lerp(.1328,.016,rise)
 focus=a-split
 Z=unit(np.array([sin(focus)*cos(pitch),sin(pitch),cos(focus)*cos(pitch)]))
 X=unit(np.cross([0.,1.,0.],Z));Y=np.cross(Z,X)
 roll=-.068*sin(pi*rise)
 X,Y=X*cos(roll)+Y*sin(roll),Y*cos(roll)-X*sin(roll)
 view=np.eye(4);view[:3,:3]=np.array([X,Y,Z]);view[:3,3]=-view[:3,:3]@eye
 near=lerp(.12,3.,rise);far=2800.
 vp=np.array([[2*f/W,0,0,0],[0,2*f/H,0,0],[0,0,-(far+near)/(far-near),-2*far*near/(far-near)],[0,0,-1,0]])@view
 def upload(u,A):u.write(A.T.astype('f4').tobytes())
 fb.use();fb.clear()
 ctx.enable_only(0)
 upload(sky['ray'],np.stack([X*(W*.5/f),Y*(H*.5/f),-Z],1))
 skyv.render(vertices=3)
 ctx.enable_only(gl.DEPTH_TEST)
 img.use(0);imgenv.use(1)
 upload(prog['vp'],vp);prog['cam'].value=tuple(eye);prog['clock'].value=t;prog['stage'].value=light
 place(smt,0,12.,z)
 ctx.enable(gl.CULL_FACE)
 place(fixed,0,0,0)
 for no,sid,start,speed,count,_ in traffic:
  path=routes[no]
  for j in range(count):
   arc=start+t*speed-copysign(12.69*j,speed)
   if no==5:arc=arc%path.L
   if not 0.<arc<path.L:continue
   vec=path.at(arc)
   fwd=unit(path.at(min(path.L,arc+5.))-path.at(max(0.,arc-5.)))*copysign(1.,speed)
   place(sets[sid],*vec,fwd[0],fwd[2])
 ctx.disable(gl.CULL_FACE)
 ctx.enable(gl.BLEND)
 place(glass,0,12.,z)
 ctx.enable_only(0)
 ctx.copy_framebuffer(out,fb)
 ori.use(0);b1.use();bv.render(vertices=3)
 for a,b,delta in [(a1,b2,(4./W,0.)),(a2,b1,(0.,4./H)),(a1,b3,(15./W,0.)),(a3,b4,(0.,15./H))]:
  a.use(0);b.use();blur['delta'].value=delta;blv.render(vertices=3)
 ori.use(0);a1.use(1);a4.use(2);master.use();fv.render(vertices=3)
 return master.read(components=3,alignment=1)
def render(ver,test=False,frames=None):
 print('start',ver,round(time.time()-t0,2),flush=True)
 n=216 if ver=='short' else 264
 if not test:
  ff='ffmpeg -hide_banner -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf vflip,scale=out_color_matrix=bt709,format=yuv420p -c:v libx264 -force_key_frames 3.6 -threads 1 -preset veryfast -crf 12 -color_primaries bt709 -color_trc bt709 -colorspace bt709'.split()
  proc=subprocess.Popen(ff+[str(work/(ver+'.mp4'))],stdin=subprocess.PIPE)
 for i in (frames or [0,30,46,60,70,78,84,94,112,150,n-1]) if test else range(n):
  raw=draw(i,ver)
  if test or i%24==0 or i==n-1:
   print(i,round(time.time()-t0,3),flush=True)
   im=Image.frombytes('RGB',(W,H),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
   im.save(work/f'{ver}{i:03d}.jpg',quality=95)
   im.resize((880,495),Image.Resampling.LANCZOS).save(work/f'check{ver}{i:03d}.jpg',quality=92)
  if not test:proc.stdin.write(raw)
 if not test:
  proc.stdin.close();assert proc.wait()==0
if len(sys.argv)>1 and sys.argv[1]=='test':
 render(sys.argv[2] if len(sys.argv)>2 else 'short',True,[int(q) for q in sys.argv[3:]])
elif len(sys.argv)>1 and sys.argv[1]=='short':
 render('short')
else:
 # Shared end shot. IDR at frame 216 allows a lossless trim for the 48-train edit.
 render('all')
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(work/'all.mp4'),'-frames:v','216','-c','copy',str(work/'short.mp4')],check=True)
