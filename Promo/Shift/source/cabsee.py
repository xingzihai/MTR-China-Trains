"""SHIFT | opposite platform, 8 substitutions from inside the cab.
Run python3 Promo/Shift/source/cabsee.py [sample frame numbers]
The driver desk and the oncoming consists are read from the original pack's
3D gallery. Separate lens for the panel, as in a split-diopter setup.
"""
from pathlib import Path
from math import *
import numpy as np, moderngl as gl
import subprocess as sp, json,re,sys,os,io,base64,gzip,random,time,gc
from PIL import Image
src=Path(__file__).resolve().parent
folder=Path(os.environ.get('SHIFT_TMP','/tmp/shift'))/'cabsee'
folder.mkdir(parents=True,exist_ok=True)
fine=src.parents[2]/'Fine'
keys='bs1 nb1 cd1 sy1 nt1 hh1 nn1 sjz1'.split()
W,H=1920,1080
ctx=gl.create_standalone_context(backend='egl')
ctx.gc_mode='auto'
ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA
ctx.depth_func='<='
lamps={}
def geometry(key,desk=False):
 gal=fine/('Urban' if key=='bs1' else 'Metro')/'gallery/3d'
 def read(n):
  js=(gal/(n+'.js')).read_text()
  return json.loads(js[js.index('{'):js.rindex('}')+1])
 model=read(key);atlas=read(model['atlas'])
 im=Image.open(io.BytesIO(base64.b64decode(atlas['albedo'].split(',')[1]))).convert('RGBA')
 out=[[],[]]; maxv=0.
 for item in model['instances']:
  if item['rail'] or item.get('car',0)>(0 if desk else 2):continue
  m=model['items'][item['mesh']]
  geo=np.frombuffer(gzip.decompress(base64.b64decode(m['geo'])),np.float32).reshape(-1,8).copy()
  geo[:,2]+=item['z']; geo[:,7]=1-geo[:,7]
  for p in m['parts']:
   g=p['stage']
   if g in ('taillight','cabopen'):continue
   mat=1 if g in ('glass','pane') else 2 if g in ('light','cabclosed') else 3 if g=='headlight' else 4 if g=='interior' else 0
   ar=geo[p['start']:p['start']+p['count']]
   if desk:
    if g not in ('interior','light','cabclosed','body'):continue
    tr=ar.reshape(-1,3,8)
    x,y,z=tr[:,:,:3].mean(1).T
    ar=tr[(np.abs(x)<.85)&(z>-1.68)&(z<-.94)&(y<2.08)&(y>1.38)].reshape(-1,8)
    if not len(ar):continue
   elif g=='interior' and item.get('car',0)>0:continue
   if mat==3:
    lamps[key]=tuple(ar[(ar[:,0]>.4)&(ar[:,1]<2.)&(ar[:,2]>-1.),:3].mean(0))
   maxv=max(maxv,ar[:,7].max())
   out[int(mat==1)].append(np.column_stack([ar,np.full(len(ar),mat,'f4')]))
 h=min(im.height,ceil(maxv*im.height/16)*16+16)
 sub=im.crop((0,0,im.width,h))
 tex=ctx.texture(sub.size,4,sub.tobytes());tex.build_mipmaps(0,3);tex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
 tex.repeat_x=tex.repeat_y=False
 result=[]
 for vs in out:
  if not vs:continue
  v=np.concatenate(vs);v[:,7]*=im.height/h
  buf=ctx.buffer(v)
  result.append((buf,ctx.vertex_array(car,[(buf,'3f 3f 2f 1f','xyz','norm','uv','kind')])))
 return tex,result
def release(obj):
 tex,vao=obj;tex.release()
 for b,v in vao:v.release();b.release()
def render(obj):
 tex,vao=obj;tex.use(0);ctx.enable_only(gl.DEPTH_TEST)
 for i,(_,m) in enumerate(vao):
  if i==1:ctx.enable(gl.BLEND)
  m.render()
def u(prog,**kw):
 for k,v in kw.items():
  if k in prog:prog[k].value=v
cam="""
uniform vec3 eye,shift;
uniform vec4 lens;
uniform float run,day,tick,carD;
vec4 shoot(vec3 p) {
 vec3 v=p-eye;
 float s=sin(lens.x),c=cos(lens.x);
 float d=-v.z*c+v.x*s;
 float X=v.x*c+v.z*s;
 float y=v.y+lens.y*d;
 float r=lens.w;
 return vec4(vec2(X*cascade(r)-y*r,y*cascade(r)+X*r)*lens.z/vec2(960.,540.),1.0002*d-.082,d);
}
""".replace('cascade(r)','(1.-.5*r*r)')
common="""
uniform float day,tick,carD,run;
uniform vec3 eye;
const vec3 ice=vec3(.14,.83,1.25),warm=vec3(1.39,.55,.18);
float glow(float x){return 1./(1.+x*x);}
float dist(float x,float dx){return dx*abs(fract(x/dx+.5)-.5);}
float sat(float x){return clamp(x,0.,1.);}
vec3 fog(vec3 v){
 float f=1.-exp(-max(-v.z-3.,0.)*.011);
 return mix(vec3(.018,.078,.16),mix(vec3(.81,.33,.23),vec3(.1,.32,.52),smoothstep(.05,.36,normalize(v).y)),day)*f;
}
"""
display=(fine/'Metro/gallery/light.js').read_text().split('// Digit segments')[1].split('vec3 env')[0]
display=display[display.index('float digit'):]
car=ctx.program(vertex_shader='#version 330\n'+cam+"""
in vec3 xyz,norm;
in vec2 uv;
in float kind;
out vec3 n,position;
out vec2 tc;flat out int mat;
uniform int isDesk;
uniform vec3 state;
uniform vec4 desk;
void main(){
 tc=uv;mat=int(kind+.1);position=xyz+shift;n=norm;
 if(isDesk==0) gl_Position=shoot(position);
 else{
  vec3 a=position-desk.xyz;
  if(abs(a.x-.471*desk.w)<.155&&a.y>.074&&a.y<.212&&a.z>-.246&&a.z<-.075){
   float a1=state.y*.063;
   mat2 m=mat2(cos(a1),sin(a1),-sin(a1),cos(a1));
   vec2 pivot=vec2(.076,-.129);
   position.yz=desk.yz+pivot+m*(a.yz-pivot);n.yz=m*n.yz;
  }
  vec3 p=position-vec3(.01,2.40,-2.14);
  float d=p.z*.868-p.y*.496;
  float y=p.z*.496+p.y*.868;
  gl_Position=vec4((-p.x*1.12+(-.13-lens.x)*d)*1.,y*1.98-d*.584,d*1.0002-.085,d);
 }
}""",fragment_shader='#version 330\n'+common+"""
uniform sampler2D image;
uniform int isDesk;
uniform vec3 state;
uniform vec4 desk;
in vec3 n,position;
in vec2 tc;flat in int mat;
out vec4 color;
"""+display+"""
void main(){
 vec4 t=texture(image,tc,-.45);
 if(t.a<.01)discard;
 vec3 N=normalize(n);
 vec3 V=normalize(eye-position);
 if(dot(N,V)<0.)N*=-1.;
 float f=1.-dot(N,V);f=f*f;
 float z=run-position.z;
 float light=glow(dist(z+2.,6.)*.85);
 vec3 R=reflect(-V,N);
 vec3 c=t.rgb;
 if(isDesk==1){
   vec3 e=display(c);
   vec3 a=c*vec3(.35,.55,.81)*(.83+.34*N.y);
   a+=c*(ice*.13*light+warm*.41*day);
   if(mat==2)a=e*vec3(.97,1.12,1.14)*1.03;
   if(mat==4 && c.r>c.g*1.35)a+=c*.45;
   color=vec4(a,1.);return;
 }
 float band=glow(dist(z+R.z*3.,6.)*2.9);
 float y=position.y;
 float d=-position.z;
 float back=smoothstep(35.,43.,z);
 vec3 ambience=mix(vec3(.29,.42,.57),vec3(.51,.59,.77),back);
 vec3 surface=ambience+vec3(.43,.39,.34)*max(0.,N.z)+light*vec3(.19,.24,.32);
 vec3 reflection=mix(vec3(.05,.20,.32),vec3(.47,.67,.88),smoothstep(-.12,.45,R.y));
 vec3 side=mix(ice,warm,day);
 reflection+=ice*.67*band+side*.37*glow((R.y-.07)*13.)+side*.18;
 if(mat==4)surface=vec3(.84,.74,.66);
 vec3 col=c*surface;
 float shiny=.045+.43*f;
 if(mat==1){
   col=c*vec3(.56,.68,.83); shiny+=.38;
 }
 col+=reflection*shiny*.74;
 col+=side*max(0.,N.x)*f*.39;
 col+=side*glow((y-1.22)*3.)*.21*band;
 if(mat==2)col=c*1.24;
 if(mat==3)col=vec3(1.77,2.18,2.65);
 col=col*exp(-max(d-7.,0.)*.017)+fog(position-eye);
 color=vec4(col,mat==1?.61+.27*f:1.);
}""")
world=ctx.program(vertex_shader='#version 330\n'+cam+"""
in vec3 xyz,tint;
in float kind;
out vec3 p,paint;
flat out int t;
void main(){t=int(kind+.5); p=xyz+shift; paint=tint;gl_Position=shoot(p);}""",fragment_shader='#version 330\n'+common+"""
in vec3 p,paint;flat in int t;out vec4 color;
float hash(vec2 u){vec3 v=fract(vec3(u.xyx)*vec3(.103,.109,.111));v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
void main(){
 float x=p.x,y=p.y,z=run-p.z;
 float d=-p.z;
 vec3 v=p-eye,dir=normalize(v);
 vec3 N=normalize(cross(dFdx(p),dFdy(p)));
 float air=smoothstep(34.,45.,z);
 float light=glow(dist(z+2.,6.)*.8);
 vec3 luminous=mix(ice,warm,air);
 vec3 tone=paint*(.75+.29*N.y+.19*N.x);
 if(t==1){
  float sun=dot(normalize(vec3(.055,.103,-1.)),dir);
  vec3 sky=mix(vec3(1.33,.66,.32),vec3(.033,.22,.44),smoothstep(-.02,.37,dir.y));
  float block=floor((dir.x+.036)*112.);
  float floorY=dir.y-(.008+.062*hash(vec2(block,1.4)));
  sky=mix(vec3(.77,.33,.18)+vec3(.26,.14,.10)*glow(35.*dir.y),sky,smoothstep(0.,.0018,floorY));
  sky+=warm*(.32*glow((1.-sun)*125.)+1.83*smoothstep(.9995,.99975,sun));
  color=vec4(sky,1.);return;
 }
 if(t==2){
  float a=abs(N.x)>.5?z:x;
  vec2 tile=vec2(a*.94,y*.53);
  vec2 q=abs(fract(tile)-.5);
  float k=hash(floor(tile));
  float shade=smoothstep(.23,.31,q.y)+smoothstep(.34,.39,q.x);
  vec3 win=mix(vec3(.09,.30,.52),vec3(.94,.60,.29),step(k,.28));
  tone=mix(win*(.56+.58*k),tone,min(1.,shade));
 }
 if(t==3)tone=paint;
 if(t==0){
  tone*=vec3(.48,.72,.95)+light*.47;
  tone+=luminous*(.4*glow((y-1.13)*5.)+.17*glow((y-4.38)*2.));
  if(y<.24)tone+=luminous*(.17*glow((x-2.6)*2.)+.075*light);
 }
 if(t==0 && y<.3 && x< -1.88){
   tone*=1.-.6*smoothstep(carD-.2,carD+.8,d);
   tone+=ice*.24*glow((d-carD+.74)*1.8);
 }
 if(t==4)tone=mix(vec3(.32,.65,.89),vec3(1.1,.66,.31),air)*(.38+.63*light);
 float fogg=exp(-max(d-3.,0.)*.011);
 color=vec4(tone*fogg+fog(v),1.);
}""")
def route(maglev=False):
 boxes=[]
 def box(x,y,z,sx,sy,sz,c,m=0):
  boxes.append((x,y,z,sx,sy,sz,*c,m))
 dark=(.09,.135,.19);steel=(.24,.32,.42);gray=(.18,.24,.31);cyan=(.31,1.35,1.65);white=(1.35,1.48,1.62);gold=(1.45,.55,.1)
 box(0,0,-220,800,500,1,white,1)
 box(-2,-.22,-100,10,.32,210,dark)
 for z0 in (145,175,205):
  box(-1.,9.,-z0,54.,1.71,4.5,gray)
  box(-1.,9.91,-z0,55.,.18,4.5,gold,3)
  for s0 in (-1,1):
   box(-2.+s0*5.7,4.1,-z0,1.3,8.2,3.6,gray)
 for x in [-3.98,0]:
  if maglev and x:
   box(x,.1,-75,2.82,.4,155,steel);continue
  for z in np.arange(0,146,.62):
   box(x,0,-z,2.44,.11,.26,steel)
  for s in (-1,1):
   box(x+s*.75,.096,-75,.12,.11,150,dark)
   box(x+s*.75,.155,-75,.08,.035,150,white,4)
   box(x+s*1.37,.06,-75,.064,.10,150,dark)
   box(x+s*1.37,.118,-75,.033,.018,150,cyan,3)
  box(x,5.39,-75,.018,.018,150,dark)
 box(-2,6,-19,11,.3,42,gray)
 for s in (-1,1):
  x=-2+s*4.74
  box(x,2.8,-19,.33,6.4,42,gray)
  for y in [.55,.86,1.14,1.48,2.1,2.2,2.3,4.4]:
   box(x-s*.24,y,-19,.16,.10,42,cyan if y==1.14 else dark,3 if y==1.14 else 0)
  for z in range(0,40,2):
   box(x-s*.25,3,-z,.22,6,.12,dark)
   box(-2+s*3.78,5.67,-z,1.73,.36,.22,steel)
   if z%6==4:
    box(x-s*.42,4.28,-z,.22,.19,2.16,white,3)
    box(x-s*.41,2.81,-z,.11,2.77,.048,cyan,3)
    box(x-s*.42,.43,-z,.07,.22,.73,gold,3)
    box(-2,5.67,-z,8.55,.18,.19,steel)
   else:box(x-s*.33,2.63,-z,.22,.55,.12,gold,3)
  x=-2+s*4.45
  box(x,.32,-105,.24,.89,130,steel)
  box(x,.79,-105,.063,.046,130,gold,3)
  for z in range(40,170,4):
   box(x,.95,-z,.10,.55,.14,dark)
   box(x,1.22,-z,.17,.04,.16,white,3)
   if z%12==4:
    box(x,3.68,-z,.18,7.4,.22,dark)
    box(x-s*.14,4.19,-z,.09,1.03,.18,cyan,3)
    box(-2+s*2.25,7.28,-z,4.54,.28,.33,dark)
    box(-2+s*2.25,7.12,-z,2.99,.05,.11,gold,3)
    box(-2+s*2.,6.12,-z,.05,1.49,.08,dark)
  rng=random.Random(171+s)
  for j in range(3):
   for z in range(49,187,12):
    y=rng.randint(4,30)+j*10
    x=-2+s*(13+rng.randint(1,7)+j*11)
    w=rng.randint(6,11)
    box(x,y*.5-2,-z,w,y+4,10,rng.choice((dark,gray,steel)),2)
    box(x,y+.24,-z,w+.2,.48,10.25,dark)
    box(x,y+.61,-z,w*.6,.76,6,gray)
    box(x-s*w*.48,y*.5,-z+5.07,.13,y,.12,cyan if rng.random()<.67 else gold,3)
    box(x,y+.48,-z,w+.22,.07,10.25,gold,3)
 b=np.asarray(boxes,'f4')
 corners=np.array([[x,y,z] for x in [-.5,.5] for y in [-.5,.5] for z in [-.5,.5]],'f4')
 inds=np.array([[0,1,3,2],[4,5,7,6],[0,2,6,4],[1,3,7,5],[0,1,5,4],[2,3,7,6]])[:,[0,1,2,0,2,3]].ravel()
 a=np.empty((len(b),36,7),'f4')
 a[:,:,:3]=b[:,None,:3]+b[:,None,3:6]*corners[inds]
 a[:,:,3:]=b[:,None,6:]
 buf=ctx.buffer(a)
 return buf,ctx.vertex_array(world,[(buf,'3f 3f 1f','xyz','tint','kind')])
def smooth(x):
 x=max(0,min(x,1));return x*x*(3-2*x)
sz=(W,H)
r1=route();r2=route(True);desk=geometry('bj1',True)
u(car,desk=(0.,1.749,-1.363,.9838028),image=0)
# Optical pass, windshield, anisotropic flares, velocity blur in the local
# vanishing-point frame and simple lens bloom.
vs="""#version 330
out vec2 tc;
void main(){tc=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(2.*tc-1.,0.,1.);}
"""
blur=ctx.program(vertex_shader=vs,fragment_shader="""#version 330
in vec2 tc;out vec4 col;
uniform sampler2D image;uniform vec2 delta;uniform int extract;
void main(){
 vec3 c=vec3(0.);
 for(int j=-6;j<=6;j++){
  vec3 v=texture(image,tc+delta*float(j)).rgb;
  if(extract==1)v=v*max(max(v.r,v.g),v.b);
  c+=v*((7.-abs(float(j)))/49.);
 }
 col=vec4(c,1.);
}
""")
effect=ctx.program(vertex_shader=vs,fragment_shader='#version 330\n'+cam+"""
uniform sampler2D image,bloom,depth;
uniform vec3 lamp;
in vec2 tc;out vec4 col;
const vec2 sz=vec2(1920.,1080.);
const vec3 blue=vec3(.13,.65,1.24),gold=vec3(1.26,.37,.07);
float glow(float a){return 1./(1.+a*a);}
float sat(float v){return clamp(v,0.,1.);}
vec3 shine(float x){
 vec4 q=shoot(vec3(-3.98+lamp.x*x,lamp.y,lamp.z-carD));
 if(q.w<.001)return vec3(0.);
 vec2 L=sz*(tc-.5-.5*q.xy/q.w);
 float strength=15./(11.+carD);
 float l=length(L);
 return vec3(.40,.73,1.14)*strength*(
  .35*glow(l/38.)+1.84*glow(l/12.)+.41*glow(L.y/2.45)*glow(L.x/138.)+.10*glow(L.y/8.)*glow(L.x/240.));
}
float capsule(vec2 p,vec2 a,vec2 b){
 vec2 d=b-a;
 return length(p-(a+d*sat(dot(p-a,d)/dot(d,d))));
}
void main(){
 vec2 v=tc*2.-1.;vec2 xy=v*sz*.5;
 vec2 vp=vec2(-tan(lens.x),lens.y)*lens.z;
 float d=.082/(1.0002-(texture(depth,tc).r*2.-1.));
 bool interior=d<1.7;
 vec2 shake=(xy-vp)*(.031/(max(2.,d)))*(interior?0.:(tc.x<.58?.33+1.12*(1.-smoothstep(2.2,8.1,d)):1.14));
 vec3 center=texture(image,tc).rgb;
 vec3 bloom1=texture(bloom,tc).rgb;
 vec3 c=center;
 for(int j=1;j<4;j++)c+=texture(image,tc+shake*float(j)/sz).rgb+texture(image,tc-shake*float(j)/sz).rgb;
 c=mix(center,c/7.,.84);
 vec3 g=mix(blue,gold,day);
 vec3 edge=mix(g,blue,.2);
 vec3 lampFX=shine(-1.)+shine(1.);
 float x=xy.x+(-.14-lens.x)*268.;
 float y=xy.y-lens.w*xy.x*.58+(lens.y-.061)*640.;
 float near=.57+.43*sin(run*1.047+x*.0038);
 float mask=1.;
 float led=glow((y-424.)*.015)*glow((abs(x)-672.)*.006);
 if(!interior){
  // Dashboard back-cowl and the lower glass line.
  float hood=y+213.-.000029*x*x;
  float edgeD=hood-3.;
  if(edgeD<1.)c=vec3(.043,.065,.11)+g*(.022+.034*near)+vec3(.022,.03,.05)*glow((edgeD+45.)*.12);
  c+=edge*(.16*glow(edgeD*.32)+.054*glow((edgeD+23.)*.56));
  if(hood>0.){
   vec3 refl=texture(image,vec2(.5+(tc.x-.5)*1.20,.32-.285*tc.y)).rgb;
   c+=refl*.048+lampFX;
   c+=blue*.027*glow((y+40.)*.003);
  }
  float bar=max(abs(x)-919.+.095*y, y-495.+x*x*.000062);
  float corner=abs(x)+.88*y-1178.;
  bar=max(bar,corner);
  vec3 panel=vec3(.018,.031,.060)+edge*(.025+.022*near);
  panel+=vec3(.021,.037,.057)*smoothstep(9.,16.,bar);
  panel+=edge*(.17*glow((bar-10.)*.34)+.094*glow((bar-30.)*.51));
  panel*=1.-.42*glow((bar-23.)*.60);
  c=mix(c,panel,smoothstep(-2.,.5,bar));
  mask*=1.-.94*smoothstep(-15.,12.,max(bar,-hood));
  c+=edge*(.053*glow(bar*.072));
  c+=edge*.04*led;
  // Parked wiper, driver side.
  float wiper=min(capsule(vec2(x,y),vec2(753,-209),vec2(742,303))-4.,capsule(vec2(x,y),vec2(856,-216),vec2(748,27))-5.);
  if(wiper<1. && bar<-1.)c=mix(vec3(.024,.045,.08)+edge*.15*glow((wiper+1.)*2.),c,smoothstep(-1.,1.,wiper));
 }
 c+=max(vec3(0.),bloom1-.07)*.245*mask;
 c+=vec3(.10,.05,.03)*day*glow(length((xy-vp-vec2(145.,150.))*.003));
 c*=1.02-.154*dot(v,v);
 c=(c-.066)*1.12+.048;
 c=min(c,vec3(.714))+max(vec3(0.),c-.714)/(vec3(1.)+2.76*max(vec3(0.),c-.714));
 col=vec4(c,1.);
}
""")
glowVA=ctx.vertex_array(blur,[])
fullscreen=ctx.vertex_array(effect,[])
def rt(down=1,dtype='f2',depth=False):
 size=(W//down,H//down)
 texture=ctx.texture(size,4,dtype=dtype)
 texture.repeat_x=texture.repeat_y=False
 z=ctx.depth_texture(size) if depth else None
 if z:z.compare_func=''
 return ctx.framebuffer([texture],z),texture,z
fb,base,depth=rt(depth=True)
g1,h1,_=rt(5)
g2,h2,_=rt(5)
out,end,_=rt(dtype='f1')
def post(params):
 ctx.enable_only(0)
 base.use(0)
 g1.use();u(blur,image=0,extract=1,delta=(5./W,0));glowVA.render(vertices=3)
 g2.use();h1.use(0);u(blur,extract=0,delta=(0,4./H));glowVA.render(vertices=3)
 out.use();base.use(0);depth.use(1);h2.use(2)
 u(effect,**params,image=0,depth=1,bloom=2,lamp=lamps[prev])
 fullscreen.render(vertices=3)
 return out.read(components=3)

prev=None
def draw(i):
 global prev,train
 k=keys[i//24]
 if k!=prev:
  if prev:release(train);gc.collect()
  train=geometry(k);prev=k
 t=i/60;ph=(i%24)/24;ramp=min(1.,t/1.57)
 a=1.57*(ramp-ramp**3+.5*ramp**4)
 run=(t*80-3*a)/3.6
 def accumulated(t0):
  f=min(1.,t0/1.57)
  return 1.57*(f-f**3+.5*f**4)
 D=(19.6+.67*cos(i//24*2.14))-ph*160/9+3*(a-accumulated((i//24)*.4))/3.6
 day=smooth((run-27)/14)
 feel=.5-.5*cos(t*2.8)
 yaw=-.173-.078*feel-.025*ph**3-.065*smooth((i-147)/40)
 pitch=.065+.024*feel
 eye=(.022*sin(t*13),2.39+.009*cos(t*17),0.)
 lens=(yaw,pitch,1730+180*feel+100*ph*ph+156*smooth((i-150)/41),.016*sin(t*4.21))
 params=dict(run=run,day=day,tick=t,carD=D,eye=eye,lens=lens)
 fb.use();fb.clear(0,0,0,0)
 ctx.enable_only(gl.DEPTH_TEST)
 u(world,**params,shift=(0,0,run))
 (r2 if k=='bs1' else r1)[1].render()
 u(car,**params,isDesk=0,shift=(-3.98,0,-D),state=(77+3*smooth(t/1.57),4-4*smooth((t-.74)/.95),100))
 render(train)
 u(car,isDesk=1,shift=(0,0,0))
 render(desk)
 return post(params)
def main():
 st=time.time()
 sample=sys.argv[1:]
 if not sample:
  cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-an','-filter_threads','1','-vf','vflip,scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p','-c:v','libx264','-threads','2','-preset','veryfast','-crf','12','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',str(folder/'all.mp4')]
  enc=sp.Popen(cmd,stdin=sp.PIPE)
 for i in (map(int,sample) if sample else range(192)):
  b=draw(i)
  if sample or i%24==10:
   img=Image.frombytes('RGB',sz,b,'raw','RGB',0,-1)
   img.save(folder/f'f{i:03d}.jpg',quality=96,subsampling=0)
   img.resize((960,540),Image.Resampling.LANCZOS).save(folder/f't{i:03d}.jpg',quality=95)
   print(i,round(time.time()-st,2),flush=True)
  if not sample:enc.stdin.write(b)
 if not sample:
  enc.stdin.close();assert enc.wait()==0
  print("done",round(time.time()-st,2),flush=True)
if __name__=='__main__':main()
