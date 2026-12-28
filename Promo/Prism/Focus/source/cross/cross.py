"""FOCUS / 穿楼翻梁
Direct three-dimensional successor to Shift/source/gravity.py.
World-space buildings, station reliefs and cut-stone materials replace
the previous flat scenery, and the only texture inputs are the fleet.
"""
from pathlib import Path
import os,sys,subprocess as sp,time,json
from math import *
from functools import lru_cache
os.environ.update(LP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
import numpy as np
import moderngl as gl
fine=Path(__file__).resolve().parents[5]/'Fine'
sys.path.insert(0,str(fine/'Urban/tools'))
import preview
out=Path(os.getenv('CROSS_TMP','/tmp/pfocus/cross'))
out.mkdir(parents=True,exist_ok=True)
keys=dict(short='cq2 cq3 red hkq'.split(),all='cq3 bj2 cq2n cq2 red ly1 hkm nc1'.split())
keyinfo={}
for series in ('Urban','Metro'):
 preview.ASSETS=fine/series/'pack/assets'
 fleet=json.loads((fine/series/'gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';'))
 veh={v['id']:v for v in json.loads(preview.resource('mtr:mtr_custom_resources.json').read_text())['vehicles']}
 for c in fleet:keyinfo[c['key']]=c,veh,preview.ASSETS
W,H=1920,1080
ctx=gl.create_standalone_context(backend='egl')
ctx.gc_mode='auto'
samples=0
fb=ctx.simple_framebuffer((W,H),components=4,samples=samples)
mainTex=ctx.texture((W,H),4);mainTex.repeat_x=mainTex.repeat_y=False
scene=ctx.framebuffer([mainTex])
post=ctx.simple_framebuffer((W,H),components=4)
def unit(q):return q/np.maximum(np.linalg.norm(q,axis=-1,keepdims=True),1.e-12)
def view(eye,axis,roll=0.):
 z=unit(axis)
 x=unit(np.cross([0,1,0],z))
 y=np.cross(z,x)
 mat=np.eye(4)
 mat[:3,:3]=np.array([cos(roll)*x-sin(roll)*y,sin(roll)*x+cos(roll)*y,z])
 mat[:3,3]=-mat[:3,:3]@eye
 return mat
def write(p,name,mat):p[name].write(mat.astype('f4').T.tobytes())
flat="""#version 330
out vec2 q;
void main(){q=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(q*2.-1.,1.,1.);}
"""
sky=ctx.program(vertex_shader=flat,fragment_shader="""#version 330
uniform mat4 inv;
uniform int site;
in vec2 q;
out vec4 color;
void main(){
 vec3 r=normalize((inv*vec4(q*2.-1.,1.,1.)).xyz);



 float y=clamp(r.y,0.,1.);
 vec3 haze=site==0?vec3(1.,.61,.32):site==2?vec3(.99,.79,.49):site==3?vec3(.97,.61,.65):vec3(.74,.58,.68);
 vec3 zen=site==0?vec3(.36,.23,.46):site==2?vec3(.23,.43,.68):site==3?vec3(.31,.46,.79):vec3(.09,.17,.33);
 vec3 s2=mix(haze,zen,smoothstep(-.035,.36,y));
 float d=length(r-normalize(vec3(-.75,.148,-1.)));
 s2+=vec3(1.,.69,.27)*(.92*(1.-smoothstep(.023,.034,d))+.39*exp(-10.*d));
 vec2 p=floor(vec2(atan(r.z,r.x)*27.,r.y*54.));
 float cloud=sin(p.x*.53+p.y*.89)+1.75*sin(p.x*.23-p.y*.42)+cos(p.y*1.77+p.x*.2);
 s2=mix(s2,mix(zen,haze,.68),.33*step(1.53,cloud)*step(.13,r.y));
 color=vec4(site>3?vec3(.04,.07,.13):s2,1.);
}""")
skyvao=ctx.vertex_array(sky,[])


prog=ctx.program(vertex_shader="""#version 330
uniform mat4 vp;
uniform float dz;
in vec3 pos,norm,base;
in vec2 uv;
in float kind;
out vec2 tc;
out vec3 p,n,c; flat out int m;
void main(){
 tc=vec2(uv.x,1.-uv.y);n=norm;c=base;m=int(kind+.1);p=pos+vec3(0.,0.,dz);
 gl_Position=vp*vec4(p,1.);
}""",fragment_shader="""#version 330
uniform sampler2D tex;
uniform int site;
uniform vec3 eye;
uniform float time;
in vec2 tc; in vec3 p,n,c;
flat in int m;
out vec4 col;
const vec3 aqua=vec3(.14,.78,1.);
const vec3 gold=vec3(1.,.43,.10);
const vec3 sun=vec3(.62,.53,.58);
float line(float x,float y){return abs(fract(x/y+.5)-.5)*y;}
float g(float a){return 1./(1.+a*a);}
float hash(vec2 p){
 vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);
}
void main(){
 vec3 V=normalize(eye-p),N=normalize(n);
 if(dot(N,V)<0.)N=-N;
 vec3 R=reflect(-V,N);
 vec3 b=c;
 float a=1.;
 float d=length(eye-p);
 float s=site>3?.98:site==1?1.-smoothstep(-1.,3.2,p.z):.16;
 vec3 accent=site==0?vec3(1.,.54,.24):site==2?vec3(1.,.81,.31):site==3?vec3(1.,.53,.72):site==5?vec3(1.,.53,.22):site==6?vec3(.29,1.,.76):site==7?vec3(1.,.35,.14):site==8?vec3(1.,.87,.31):vec3(.4,.71,1.);
 float fr=pow(1.-max(0.,dot(N,V)),3.);
 float l=line(p.z-2.,4.);
 float falloff=1.-smoothstep(5.,11.,abs(p.x));
 float lamp=falloff*smoothstep(-1.,2.,p.y)*g(l*1.84);
 vec3 haze=vec3(.39,.32,.49);
 if(m>=10){
   vec4 t=texture(tex,tc);
   vec3 e=mix(vec3(.14,.25,.43),vec3(.84,.89,.97),smoothstep(-.27,.36,R.y));
   e+=accent*(.15+.36*g((R.y-.18)*16.))*g(line(20.*R.x+17.*R.z+p.z*.09,2.4)*4.);
   if(site==2) e=mix(e,vec3(.17,.38,.19),.39*step(R.y,.04));
   if(site>=4||site==1)e*=vec3(.73,.8,.89)+accent*g(line(3.*R.y+R.x,.69)*24.)*.5;
   float lam=max(0.,dot(N,sun));
   float pulse=g(line(p.z+R.z*10.,4.)*4.);
   vec3 ambient=vec3(.39,.45,.60)+N.y*.14;
   vec3 back=vec3(1.,.63,.44)*sqrt(lam)*(.59-.42*s)+vec3(.24,.28,.39)*s*lamp;
   vec3 tint=t.rgb*(ambient+back)*(.89+.11*smoothstep(0.,1.,N.z));
   e=mix(e*vec3(.36,.48,.8),vec3(.96,.44,.25),.25*(1.-s)*smoothstep(-.3,.05,R.y));
   if(m==12)tint=t.rgb*vec3(1.,.86,.76);
   if(m==13){
     tint=mix(t.rgb*vec3(.59,.77,1.),e,.39+.44*fr);a=.67+.3*fr;
   }else tint=mix(tint,e,.04+.19*fr);
   tint+=vec3(.76,.64,.46)*pow(max(0.,dot(R,sun)),52.)*(1.-s);
   tint+=mix(aqua,gold,.55+.45*R.y)*(pulse*.55*s+.71*g(R.y*25.))*(m==13?1.:.08+.55*fr);
   tint+=fr*.74*mix(vec3(.17,.58,.99),vec3(1.,.39,.15),max(0.,R.y))*.84;
   tint+=aqua*g((p.y+.27)*2.)*(.14+.25*fr);
   tint+=vec3(.48,.82,1.)*g(time*28.)*(.34+.91*fr);
   if(m==11)tint=t.rgb*1.8+vec3(.06,.09,.15);
   b=tint;
   b+=accent*vec3(.177,.121,.127)*(.36+fr)*pow(max(0.,1.-abs(p.y-2.93)*.30),2.);
   if(site==2)b=b*vec3(.97,.98,.84)+vec3(.05,.04,.012);
   if(site==0||site==3)b=b*vec3(1.02,.955,.942)+vec3(.052,.012,.004);
   if(site==8)b+=accent*.06*(.2+fr)*pulse;
 }else if(m==9){
   vec3 sun2=site==2?normalize(vec3(.6,.76,.42)):normalize(vec3(-.67,.59,.64));
   float facing=max(dot(N,sun2),0.);
   float level=.47+.145*N.y+.096*N.x+.67*facing;
   vec2 flatPos=abs(N.y)>.6?p.xz:vec2(abs(N.x)>.6?p.z:p.x,p.y);
   float noise=hash(floor(flatPos*4.));
   float cloud=.05*noise;
   if(site>=4){
     float border=line(p.z+3.,6.);
     level=.78+.16*max(N.x,0.)+.23*N.y+.18*lamp+.1*N.z;
     level*=.78+.22*smoothstep(.18,1.,border);
     level*=.78+.22*smoothstep(1.,2.1,p.y);
     float sheen=.062*g(.35*abs(p.z+R.z*12.-eye.z));
     b=c*(level+cloud)+accent*sheen;
   }else{
     b=c*(level+cloud);
     b*=.79+.21*smoothstep(-17.,11.,p.y);
     b+=vec3(.095,.064,.033)*facing;
     if(site==2){
      float bark=hash(floor(flatPos*5.));
      float glint=.065*step(.72,bark);
      b*=.74+.25*bark;
      b+=vec3(.12,.043,.03)*max(0.,N.x)+vec3(.07,.045,.018)*max(N.y,0.);
      b+=vec3(1.,.78,.24)*glint;
      float shade=step(abs(p.x+10.1),1.9)*step(p.y,-5.81);
      b*=1.-.48*shade;
    }
    if(site==0)b*=vec3(.99,.88,.85);
   }
 }else if(m==6){
   b=c*.47+accent*.038;
 }else if(m==7){
    vec2 xy=vec2(abs(N.x)>.9?p.z:p.x,p.y);
    vec2 grids=xy*19.5;
    vec2 cut=abs(fract(grids)-.5);
    float tile=1.-smoothstep(.398,.505,max(cut.x,cut.y));
    b=c*(.781+.074*hash(floor(grids)))*(.84+.19*lamp);
    b+=vec3(.37,.36,.30)*g(line(p.z+R.z*13.,7.)*4.)*(.42+fr);
    b=mix(vec3(.21,.20,.18),b,.65+.35*tile);
 }else if(m==8){
    float d2=line(p.z,2.);
    b=c*(.32+.3*max(N.y,0.));
    b+=accent*.18*g((abs(p.x)-2.42)*2.);
    b+=accent*.12*g(line(p.z+1.4*R.z,6.)*2.56)*step(.3,N.y);
    b+=accent*.07*hash(floor(p.xz*vec2(.8,1.35)));
    b*=.92+.11*hash(floor(p.xz*130.));
    if(d2<.015||line(p.x,1.)<.016)b*=.56;
 }else if(m==1){
   // Tower facades. Backlit apartment windows, edges and projecting sills.
   vec2 w=vec2(abs(N.x)>.6?p.z:p.x,p.y)/vec2(2.48,3.1);
   vec2 uv=fract(w);
   float r=hash(floor(w)+floor(p.xz*.016));
   float h=hash(floor(w)*2.);
   float win=step(.18,uv.x)*step(uv.x,.78)*step(.14,uv.y)*step(uv.y,.75)*(1.-abs(N.y));
   float curtain=(.58+.42*step(.06,abs(uv.x-.58)))*(.82+.18*step(.26,uv.y));
   vec3 night=vec3(.075,.145,.254)+aqua*.135*h;
   vec3 lit=mix(vec3(.38,.86,1.),vec3(1.,.66,.36),step(.29,h))*(.36+.58*h);
   b=c*((site==1?.51:.75)+.13*N.z+.035*r+.12*N.y)*(.67+.33*step(.07,uv.y));
   if(site!=1){
     b*=vec3(1.13,.945,.91);
     night=vec3(.09,.145,.245)+aqua*.058*h+gold*.1*max(N.z,0.);
     lit*=.84;
     if(site==0){b+=vec3(.19,.096,.024)*max(0.,N.z);lit*=vec3(1.18,.78,.52);}
   }
   b=mix(b,mix(night,lit,step(.61,r))*curtain,win);
   b+=gold*.079*max(N.z,0.);
 }else if(m==2){
   b*=.49+.14*N.y+.13*N.x-.16*step(line(p.z,2.),.026);
   b+=aqua*(.12+.18*lamp)*g((p.y-2.)*.67);
   b+=gold*(.14+.33*lamp)*g((p.y-5.8)*.97);
 }else if(m==3){
   b*=.63+.28*N.y-.26*step(line(p.z,4.),.045);
   b+=aqua*(.08+lamp*.21)*falloff;
 }else if(m==4){
   b=c*1.33;
 }else if(m==5){
   b=site==0?mix(vec3(.15,.19,.27),vec3(.88,.48,.25),.48+.22*hash(floor(p.xz*vec2(.25,1.4)))):mix(vec3(.095,.15,.30),vec3(.27,.22,.39),R.y);
   if(site==0)b+=gold*.6*g(line(p.x-p.z*.46+hash(floor(p.xz*.63))*5.,60.)*.25);
   b+=aqua*.12*hash(floor(p.xz*vec2(.35,1.75)));
   b+=gold*(.3+.42*hash(floor(p.xz*vec2(.53,3.))))*g(line(p.x,48.)*.22);
 }else b*=.69+.13*N.z+.11*N.y;
 if(site==2)haze=vec3(.95,.81,.61);
 if(site==0)haze=vec3(.89,.55,.38);
 if(site==3)haze=vec3(.71,.56,.68);
 if(site>=4)haze=vec3(.15,.19,.28);
 if(site>3 || site==1)b=mix(b,haze,1.-exp(-pow(max(0.,d-7.)*.0057,1.39)));
 else if(m<10)b=mix(b,haze,1.-exp(-pow(max(0.,d-15.)*(site==2?.0066:.0047),1.43)));
 else b=mix(b,haze,1.-exp(-pow(max(0.,d-18.)*.0032,1.39)));

 col=vec4(b,a);
}""")
prog['tex']=0
def mesh(t,raw=False):
 v=t[:,:15].reshape(-1,3,5)
 a=np.zeros((len(t),3,12),np.float32);a[:,:,:5]=v;a[:,:,11]=t[:,18:19]
 if raw:
  a[:,:,5:8]=unit(np.cross(v[:,1,:3]-v[:,0,:3],v[:,2,:3]-v[:,0,:3]))[:,None,:]
  a[:,:,8:11]=t[:,None,15:18]/255.
 else:
  code=t[:,15:18].astype('int')-1
  x=(code>>12)/2047.5-1
  z=(code&4095)/2047.5-1
  y=1-abs(x)-abs(z)
  pen=np.maximum(-y,0)
  a[:,:,5:8]=unit(np.stack([x-np.copysign(pen,x),y,z-np.copysign(pen,z)],2))
 return ctx.vertex_array(prog,[(ctx.buffer(a),'3f 2f 3f 3f 1f','pos','uv','norm','base','kind')])
@lru_cache(1)
def car(k):
 c,veh,preview.ASSETS=keyinfo[k]
 t,a=preview.train(veh,[q['id'] for q in c['formation'][:3]])
 tex=ctx.texture(a.size,4,a.tobytes());tex.build_mipmaps(0,3)
 a.close();preview.obj.cache_clear()
 return tex,mesh(t[t[:,18]!=13]),mesh(t[t[:,18]==13])


cyan=(43,207,255); orange=(255,123,41); silver=(156,186,213);dark=(18,28,51)
sc=preview.Scenery(1);B=sc.box
rng=np.random.default_rng(864)
B(0,-48,0,440,2,470,(25,26,55),5)
for row in range(3):
 x=-37-50*row
 for z in range(-190,130,21):
  z+=rng.uniform(-3,3)
  h=rng.uniform(22,45) if row==0 else rng.uniform(39,63+22*row)
  x0=x+rng.uniform(-9,9)
  r=rng.uniform(.7,1.25)
  v=rng.uniform(11,19)
  B(x0,-46+h*.5,z,v,h,16,(65*r,96*r,145*r),1)
  B(x0,-46+h,z,v+.6,.7,16.6,dark)
  B(x0,-45+h,z,v-.6,.18,16,cyan if rng.random()<.5 else orange,4)
  B(x0+1,-44+h,z,v*.72,1.9,12,(58,84,125))
  B(x0+1,-38+h,z,.3,11,.3,dark)
  B(x0+1,-32.5+h,z,.74,.74,.74,orange,4)
  for u in (-7.96,7.96):
   B(x0+v*.5,-46+h*.5,z+u,.25,h,.33,(104,158,242),4)
for side in (-1,1):
 B(side*12,-46.,-4,2,.65,204,(31,42,62))
 for y,col in ((-45.5,orange),(-45.,cyan)):
  B(side*12,y,-4,.36,.32,204,col,4)
for x in range(-72,115,19):
 h=rng.uniform(51,98)
 B(x,h*.5-47,-103,16,h,21,(59,97,161),1)
 B(x,h-47,-103,16,.31,21,cyan,4)
# Concrete tower on both sides of the rail slot.
B(0.,30.,-19.,42.,46.,36.,(115,160,218),1)
B(0.,-24.7,-19.,42.,45.,36.,(115,160,218),1)
for x in (-14.3,14.3):
 B(x,2.4,-19.,13.4,9.6,36.,(97,137,184),1)
 B(x/abs(x)*7.56,2.2,-19.,.12,8.62,36.,(58,78,119),2)
for y in (-2.08,6.93):
 B(0,y,-18.5,43,.32,36.8,silver,2)
 B(0,y+.04,-.03,43,.13,.16,orange,4)
for y in list(np.arange(9.17,53,3.1))+list(np.arange(-3.16,-44,-3.1)):
 B(0,y,-.79,42.4,.36,1.2,(133,152,213))
 for x in (-14,-6,6,14):
  B(x,y+.18,-.15,5.,.12,.05,(243,135,82),4)
for x in (-20.6,-11.2,-7.57,7.57,11.2,20.6):
 B(x,2,-.51,.64,94,.81,dark)
 B(x,2,-.09,.17,94,.08,cyan if abs(x)>8 else orange,4)
# Interior gantries, alternating light sources and steel fins.
for j in range(9):
 z=-2-j*4
 for s in (-1,1):
  x=s*6.98
  B(x,2.35,z,.78,9.32,.57,dark,2)
  B(x*.943,2.35,z,.066,8.66,.20,cyan,4)
  B(x*.943,2.35,z+.26,.06,7.4,.12,orange,4)
  B(x*.86,6.02,z,2.1,.78,.61,(85,108,158),2)
  B(x*.52,6.66,z,.36,.11,3.44,(190,230,255),4)
  B(x*.54,-1.76,z,.16,.064,3.54,cyan,4)
  for y in (.15,5.1):
   B(x*1.045,y,z-1.86,.13,.47,4.,dark)
   B(x*1.029,y,z-1.86,.05,.12,4.,orange,4)
 B(0,6.59,z,14,.64,.61,(52,83,125),2)
 B(0,6.21,z,11,.06,.38,orange,4)
sc.cubes=sorted(sc.cubes,key=lambda b: max(0,abs(b[0]-6)-b[3]*.5)**2+max(0,abs(b[1]-1.5)-b[4]*.5)**2+max(0,abs(b[2]+2)-b[5]*.5)**2)
from districts import relief,outdoor
# Inlay rails and tile details on the Liziba portal assembly.
for z in [-2-j*4 for j in range(9)]:
 for a in [-1,1]:
  B(a*6.93,-.4,z,.93,2.4,.79,(75,95,132),2)
  for k in range(3):
   B(a*6.42,2.7+.26*k,z,.16,.08,.73,(84,159,172),4)
  B(a*5.21,6.12,z,1.18,.36,.64,(136,102,59),9)
  B(a*5.21,5.87,z,1.05,.08,.43,(220,125,56),4)
for a in [-1,1]:
 B(a*4.27,-1.77,-18.5,.43,.12,37.,(244,171,70),9)
 B(a*6.19,5.41,-18.5,.17,.27,37.,(87,151,187),9)
liziba=mesh(sc.triangles(),True)
def station(site,fill,led):
 sc=preview.Scenery(1);b=sc.box
 b(0,-1.72,-3,50,.55,164,dark,8)
 b(-4.94,.23,-3,6.24,1.18,164,silver,8)
 b(-1.94,.825,-3,.15,.06,164,(255,201,71),4)
 b(-2.32,.84,-3,.28,.032,164,(255,204,54))
 b(-5.13,3.4,-3,.12,5.13,164,fill,7 if site==8 else 6)
 b(-5.01,1.,-3,.14,.17,164,dark)
 b(-5.01,5.79,-3,.14,.08,164,led,4)
 b(-5.12,5.97,-3,.61,.2,164,fill,7)
 b(-5.24,3.,-3,.1,14.,164,dark,2)
 b(1.3,2.8,-69,34,22,.8,dark,2)
 for j in range(-6,6):
  b(j*2.1,2.6,-68.4,.25,9.,.42,(34,54,65),2)
  b(j*2.1-.18,3.14,-68.23,.042,3.7,.24,led,4)
 for j in range(-2,3):
  b(0,2.76+j*.94,-68.,24,.055,.15,dark,2)
 b(7.90,2.,-34,.5,11.,67.,(42,66,78),2)
 if site==7:
  b(10.1,2.2,33.,.65,13.,76.,(60,59,87),2)
  for j in range(-1,14):
   z=j*5.4
   b(9.35,2.52,z,.92,7.95,.41,(90,44,27),7)
   b(8.87,2.52,z,.065,6.59,.1,(204,60,22),4)
   b(9.81,2.98,z+2.63,.61,5.49,4.71,(32,40,59),2)
   for y in (.37,5.59):b(9.26,y,z+2.52,.08,.085,4.88,(250,132,72),4)
  for y in (1.3,1.48,1.66): b(9.5,y,33,.18,.095,72,(168,100,80),2)
 for j in range(-10,0):
  b(7.54,3.21,j*6,.74,5.6,.32,fill,2)
  b(7.12,3.21,j*6,.04,5.6,.11,led,4)
 b(1.,6.64,-3,30,.28,164,(50,60,84),2)
 b(0,6.33,-3,4,.13,164,dark,2)
 for j in range(-11,11):
  z=j*6.+3.
  b(-4.61,3.32,z,.74,5.4,.44,fill,7)
  b(-4.2,3.32,z,.06,5.4,.063,led,4)
  b(-4.58,1.41,z,.91,.15,.55,dark,2)
  b(-4.56,5.92,z,.92,.23,1.1,fill,2)
  b(-3.25,6.15,z,3.62,.3,.59,fill,2)
  b(0,6.43,z,14,.57,.23,dark,2)
  for a in [-1.95,2.15,4.46]:
   b(a,6.,z,.28,.12,5.9,(38,49,63),2)
   b(a,5.91,z,.15,.065,5.38,led,4)
  if site==5:
   for u in range(4):
    b(-4.39+.61*u,5.21+.22*u,z,1.42,.22,.71,(137,48,29))
    b(-4.35+.61*u,5.18+.22*u,z,1.43,.026,.77,(235,161,63),4)
  if site==8:
   b(-3.95,3.15,z,1.24,5.8,.94,(255,203,20),7)
   b(-3.94,2.15,z,1.26,.17,.98,(183,36,38),7)
   b(-3.94,1.,z,1.26,.38,.97,(37,43,54),2)
  if site==7:
   b(-4.16,5.31,z-.9,.16,.93,.56,(215,22,13),7)
   b(-4.16,5.31,z+.9,.16,.93,.56,(215,22,13),7)
 if site==8:
  b(-5.03,3.3,-3,.11,.27,164,(188,27,35),7)
  b(-5.03,3.63,-3,.11,.15,164,(242,244,246),7)
  b(-5.03,2.98,-3,.11,.15,164,(242,244,246),7)
 relief(sc,site)
 return mesh(sc.triangles(),True)
def outside(site):
 sc=preview.Scenery(1);b=sc.box
 if site==0:
  for u in range(-4,5):
   z=-3+u*16
   b(0,-2.31,z,5.,1.25,2.2,(156,165,169),8)
   b(0,-1.50,z,.85,.85,1.22,(163,174,188),8)
   b(0,-20.,z,2.5,35,1.9,(137,166,171),8)
   b(-4.61,-1.69,z,.98,.39,16,(153,176,184),8)
   b(-4.61,-.82,z,.16,1.21,.17,silver,2)
  b(-4.61,-.21,-3.,.14,.1,129,(132,171,189),2)
  for j in range(-16,17):b(-4.61,-.85,-3+j*4,.08,1.25,.12,(132,171,189),2)
 if site==2:
  for u in range(-4,5):
   z=-6.+u*15
   b(-3.47,-48.74,z,.71,108.34,.84,(143,162,180),3)
   b(-1.19,5.44,z,5.48,.34,.74,(173,184,195),3)
   sc.beam((-3.47,3.32,z),(-1.57,5.44,z),.22,(133,169,189))
   b(-3.47,5.74,z,.47,.15,.38,orange,4)
 if site==3:
  b(-2.65,.26,0,.35,1.03,138,silver,3)
  b(-2.65,-.6,0,.28,.84,138,(106,122,145),3)
  b(-2.65,.85,0,.18,.11,138,orange,4)
  for j in range(-5,6):
   z=10.5*j
   b(-2.67,2.62,z,.2,5.2,.25,(169,182,188),2)
   b(-.36,5.11,z,5.,.22,.21,(181,194,212),2)
   b(.66,4.92,z,.34,.11,.28,dark)
   b(0,-8.,z,1.88,14.,1.35,(115,134,153),3)
  b(.66,4.84,0,.03,.03,138,dark)
 outdoor(sc,site)
 return mesh(sc.triangles(),True)
sites={'cq3':0,'cq2':1,'red':2,'hkq':3,'bj2':4,'ly1':5,'cq2n':6,'nc1':7,'hkm':8}
worlds=[outside(0),liziba,outside(2),outside(3),station(4,(51,103,175),(196,222,255)),station(5,(138,63,38),(246,186,99)),station(6,(18,118,106),(96,232,203)),station(7,(173,45,33),(255,178,128)),station(8,(231,214,159),(255,230,171))]

@lru_cache(None)
def rail(kind):
 sc=preview.Scenery(1);b=sc.box
 if kind=='saddle':
  b(0,-.47,-12,.84,1.43,172,silver,3)
  for s in (-1,1):
   for y in (-.91,.05):b(s*.424,y,-12,.019,.25,172,dark,3)
   for y,color in ((-.36,cyan),(-.54,orange)):
    b(s*.44,y,-12,.08,.091,172,color,4)
 elif kind=='sky':
  b(0,5.18,-12,1.87,.17,172,silver,3)
  for s in (-1,1):
   b(s*.84,4.56,-12,.18,1.15,172,(86,108,156),3)
   b(s*.58,4.04,-12,.81,.1,172,(76,98,126),3)
   for y,color in ((4.20,cyan),(4.9,orange)):b(s*.95,y,-12,.05,.097,172,color,4)
 else:
  b(0,-.42,-12,4.76,.8,172,(53,81,139),3)
  for z in np.arange(-96,45,.64):b(0,.018,z,2.68,.066,.22,(65,73,90),3)
  for s in (-1,1):
   b(s*.75,.102,-12,.12,.13,172,(171,185,202),3)
   b(s*2.36,.018,-12,.095,.06,172,cyan,4)
   b(s*2.39,-.3,-12,.04,.14,172,orange,4)
 return mesh(sc.triangles(),True)
# Rail trace. Begins inside the saddle beam, sweeps around the open portal, ascends to the ceiling.
arc=ctx.program(vertex_shader="""#version 330
uniform mat4 vp;
uniform float phase,delta;
in vec3 a;
out vec3 radiance;
void main(){
 float u=a.x;
 float p=3.141593*u;
 float v=a.z;
 float R=2.34+v*.133+a.y*(.062+.036*(1.-abs(v)));
 vec3 pos=vec3(.45-u*1.29-R*1.04*sin(p),1.95-R*cos(p),.42+delta+u*.86+v*.12);
 gl_Position=vp*vec4(pos,1.);
 float lead=phase-u+.034*v;
 radiance=mix(vec3(.16,.89,1.3),vec3(1.65,.53,.03),step(.5,v))*(1.2-abs(v)*.41)*smoothstep(-.025,.035,lead)*(1.-smoothstep(.28,.81,lead));
}""",fragment_shader="""#version 330
in vec3 radiance;
out vec4 color;
void main(){color=vec4(radiance,1.);}
""")
verts=np.array([(i/128,s,v) for v in (-1,0,1) for j in range(128) for i,s in [(j,-1),(j,1),(j+1,-1),(j+1,-1),(j,1),(j+1,1)]],'f4')
arcvao=ctx.vertex_array(arc,[(ctx.buffer(verts),'3f','a')])
# Quarter-resolution lens bloom.
low=[ctx.texture((480,270),3) for _ in range(2)]
for t in low:t.repeat_x=t.repeat_y=False
lfb=[ctx.framebuffer([x]) for x in low]
blur=ctx.program(vertex_shader=flat,fragment_shader="""#version 330
in vec2 q;
uniform sampler2D tex;
uniform vec2 axis;
uniform float bias;
out vec4 col;
void main(){
 vec3 c=vec3(0.);
 for(int i=-9;i<=9;i++){
 vec3 t=texture(tex,q+axis*float(i)).rgb;
 c+=t*smoothstep(bias,bias+.22,max(max(t.r,t.g),t.b))*exp(-.04*float(i*i));
 }
 col=vec4(c*.116,1.);
}
""")
blva=ctx.vertex_array(blur,[])
finish=ctx.program(vertex_shader=flat,fragment_shader="""#version 330
uniform sampler2D tex,glow;
in vec2 q;
out vec4 col;
void main(){
 vec2 v=q-.5;
 vec3 s=texture(tex,q).rgb;
 vec3 b=texture(glow,q).rgb;
 vec3 c=(s+b*.36-.039)*1.076;
 c=mix(c,vec3(dot(c,vec3(.29,.56,.15))),-.13);
 c*=1.03-.52*dot(v,v);
 c=min(c,vec3(.81))+.19*(1.-exp(-max(c-.81,vec3(0.))*5.3));
 col=vec4(c,1.);
}""")
finish['tex']=0;finish['glow']=1
fiva=ctx.vertex_array(finish,[])
def step(a,b,t):
 f=min(1,max(0,(t-a)/(b-a)));return f*f*(3.-2*f)
def draw(seq,i):
 k=seq[i//24]
 tex,solid,glass=car(k)
 t=(i-seq.index('red')*24)/60
 dz=t*(80/3.6 if t>0 else 75/3.6)
 sweep=step(-.81,-.046,t)
 reveal=step(-.038,.439,t)
 exit=step(.34,.79,t)
 x=5.97-3.09*sweep+10.13*reveal-4.16*exit
 y=1.64+.49*sin(4*t)-1.44*sweep+8.75*reveal-7.26*exit
 z=10.58-1.12*sweep+1.96*reveal
 center=.33+.17*sweep-.098*reveal-.065*exit
 f=2160.-870*sweep+380*reveal+770*exit
 roll=radians(-5.*sin(5*t)+22*step(-.53,-.07,t)-35*step(-.07,.33,t)+13*step(.33,.75,t))
 if t>=.4:
  x=7.62+(x-7.62)*.57;y=1.74+(y-1.74)*.41
  f=1740.+(f-1740.)*.45
  if t>=.8:
   a=step(.8,1.6,t);x=8.252-3.49*a;f=2055.-478.*a;y=1.74-.95*a
 if k=='cq3' and t>-.81:
  center+=.019
 site=sites[k]
 eye=np.array([x,y,z+dz]);target=np.array([0,1.76+.45*step(-.15,.11,t),dz])
 mat=view(eye,eye-target,roll)
 proj=np.array([[2*f/W,0,1-2*center,0],[0,2*f/H,0.,0],[0,0,-1.0002,-.18],[0,0,-1,0]])
 vp=proj@mat
 fb.use();fb.clear()
 ctx.disable(gl.DEPTH_TEST|gl.BLEND)
 mat[:3,3]=0
 prog['site'].value=site;sky['site'].value=site
 write(sky,'inv',np.linalg.inv(proj@mat));skyvao.render(vertices=3)
 ctx.enable(gl.DEPTH_TEST)
 tex.use(0)
 write(prog,'vp',vp);prog['eye'].value=tuple(eye)
 prog['time']=t;prog['dz'].value=dz;solid.render()
 prog['dz'].value=0.;rail(keyinfo[k][0]['kind']).render();worlds[site].render()
 ctx.enable(gl.BLEND);ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
 prog['dz'].value=dz;glass.render()
 if -.44<t<.34:
  write(arc,'vp',vp);arc['phase'].value=(t+.35)*2.94;arc['delta'].value=dz
  ctx.blend_func=gl.ONE,gl.ONE;arcvao.render()
 ctx.disable(gl.DEPTH_TEST|gl.BLEND)
 ctx.copy_framebuffer(scene,fb)
 for idx,(source,axis,bias) in enumerate(((mainTex,(.002,0),.64),(low[0],(0,.0024),-.23))):
  lfb[idx].use();source.use(0);blur['axis'].value=axis;blur['bias'].value=bias;blva.render(vertices=3)
 post.use();mainTex.use(0);low[1].use(1);fiva.render(vertices=3)
 return post.read(components=3)
import prism
def main(ver,probe):
 start=time.monotonic();seq=keys[ver];n=len(seq)*24
 first=288 if ver=='short' else 984
 if not probe:
  cmd='ffmpeg -nostdin -loglevel error -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -preset veryfast -g 96 -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()
  pipe=sp.Popen(cmd+[str(out/(ver+'.mp4'))],stdin=sp.PIPE)
 for i in range(n):
  if probe and i%24!=12: continue
  assert prism.detail(ver,i+first)[0]==seq[i//24]
  if ver=='short' and 48<=i<72 and (out/f'red{i-48}.rgb').exists():
   rgb=(out/f'red{i-48}.rgb').read_bytes()
  else:
   rgb=draw(seq,i)
   if ver=='all' and 96<=i<120:(out/f'red{i-96}.rgb').write_bytes(rgb)
  prism.pix[:,:,:3]=np.frombuffer(rgb,'u1').reshape((1080,1920,3))[::-1,:,::-1]
  prism.pix[:,:,3]=255
  prism.stamp(ver,'gravity',first+i,first,first+n,True)
  if i%24 in [0,12,23]:
   prism.save(out/(ver+str(i)+'.jpg'),724)
   print(ver,i,round(time.monotonic()-start,2),flush=True)
  if not probe:pipe.stdin.write(memoryview(prism.pix))
 if not probe:pipe.stdin.close();assert pipe.wait()==0
if __name__=='__main__':
 for v in ['all','short']:main(v,'test' in sys.argv)
