"""SHIFT — Night shift, camera crane above seven sidings.
Usage from MTR root: python3 Promo/Shift/source/depot.py all
"""
from pathlib import Path
import os,sys,time,subprocess as sp,random,json,importlib.util
from math import *
import numpy as np
import moderngl as gl
from PIL import Image
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[3]
work=Path(os.environ.get("SHIFT_TMP","/tmp/shift"))/'depot'
work.mkdir(parents=True,exist_ok=True)
cards={}
def mod(section):
 src=ROOT/'Fine'/section
 spec=importlib.util.spec_from_file_location("_depot"+section,src/'tools/preview.py')
 m=importlib.util.module_from_spec(spec)
 spec.loader.exec_module(m)
 vs={c['id']:c for c in json.loads(m.resource('mtr:mtr_custom_resources.json').read_text())['vehicles']}
 for c in json.loads((src/'gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';')):
  cards[c["key"]]=(m,vs,c,section)
 return m
urban=mod("Urban")
metro=mod("Metro")
roster='qd3 cs2 zz1 wh6 wu1 gy1 sz1 hf1 bj14 gz1 wx1 ty2 dl2 sh2 hz1 hkq'.split()
W,H=1920,1080
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-9)
def smooth(a,b,t):
 x=max(0.,min(1.,(t-a)/(b-a)));return x*x*(3.-2.*x)
def rig(i):
 t=i/60.
 a=smooth(.40,3.7,t);b=smooth(3.62,6.39,t)
 yaw=0.21*(1.-smooth(-.2,1.79,t)) - .43*sin(a*3.2) + .55*b
 roll=(-.105*sin(a*2*pi)+.122*sin(b*2*pi)+.038*cos(t*1.6))
 elevation=1.52+1.95*smooth(.2,1.8,t)+14.8*a-16.80*b
 distance=9.+17.*a-16.5*b+1.2*sin(t*1.8)
 target=np.array([0.,1.93, -1.-2.*a+2.*b])
 eye=target+np.array([sin(yaw)*distance,elevation-target[1],cos(yaw)*distance])
 z=unit(eye-target);x=unit(np.cross([0,1,0],z));y=np.cross(z,x)
 view=np.eye(4)
 view[:3,:3]=np.array([x*cos(roll)+y*sin(roll),y*cos(roll)-x*sin(roll),z])
 view[:3,3]=-view[:3,:3]@eye
 factor=1.6-.45*a+.61*b
 frustum=np.array([[factor,0,.23-.19*a+.19*b,0],[0,factor*W/H,-.01+.23*a-.23*b,0],[0,0,-1.0003,-.25],[0,0,-1,0]])
 return eye,frustum@view
ctx=gl.create_standalone_context(backend="egl")
ctx.gc_mode='auto'
vs="""#version 330
in vec3 pos,norm;
in vec2 tex;
in vec4 data;
out vec3 p,n;
out vec2 uv;
flat out vec4 tint;
uniform vec3 offset;
uniform mat4 vp;
void main(){p=pos+offset; n=norm; uv=vec2(tex.x,1.-tex.y); tint=data; gl_Position=vp*vec4(p,1.);}
"""
fs="""#version 330
in vec3 p,n;
in vec2 uv;
flat in vec4 tint;
uniform vec3 offset,eye;
uniform float base;
uniform int mono;
uniform sampler2D car,env;
out vec4 pixel;
const vec3 blue=vec3(.16,.71,1.), fire=vec3(1.,.34,.08),snow=vec3(.73,.96,1.),purple=vec3(.50,.24,.98);
float band(float x,float period){ return abs(fract(x/period+.5)-.5)*period; }
float glow(float x){return 1./(1.+x*x);}
float hash(vec3 v){vec3 vv=fract(v*vec3(.10369,.11813,.12771));vv+=dot(vv,vv.zxy+19.19);return fract((vv.x+vv.y)*vv.z);}
float sat(float x){return clamp(x,0.,1.);}
void main(){
 int k=int(tint.a+.5);
 float Z=p.z+base;
 vec3 N=normalize(n),V=normalize(eye-p);
 if(dot(N,V)<0.)N=-N;
 float d=length(p-eye);
 float shed=1.-smoothstep(24.,35.,Z);
 float dist=min(1.,abs(p.x)*.17);
 float axial=band(Z,9.);
 float flash=glow(axial*.57);
 vec3 c=tint.rgb;
 float x=band(p.x,6.);
 float lateral=abs(p.x);
 if(k==1){ // track and low beds
    float bow=abs(round(p.x/6.))*3.14;
    float a=p.z+bow;
    float shadow=.15+.85*max(smoothstep(1.13,1.95,x),smoothstep(-.48,.56,a));
    float aa=clamp(fwidth(Z),.19,1.);
    float tie=1.-smoothstep(.109,.109+aa*.42,band(Z,.62));
    float rail=abs(x-.75);
    c=vec3(.055,.075,.118)*(1.+.44*tie+.28*hash(floor(p*7.)));
    if(x>1.34)c*=1.13;
    if(x>2.26)c*=1.28;
    c+=vec3(.24,.38,.51)*(1.-smoothstep(.008,.026,abs(x-2.16)));
    float margin=abs(x-2.45);
    vec3 strip=lateral<3.?fire:blue;
    c+=strip*glow(9.*margin)*(.64+.4*flash);
    c+=snow*.67*glow(41.*margin);
    c+=vec3(.48,.83,1.)*glow((x-1.01)*4.)*glow((a-.77)*.74);
    c*=shadow;
    if(mono==1 && lateral<.54)c*=.52;
    c+=vec3(.95,.42,.28)*glow((lateral-6.)*.4)*glow((Z-32.)*.29);
 }else if(k==2){ // city extrusions
    float h=p.y+.003;
    vec2 st=vec2(abs(N.z)>.5?p.x:p.z,h)/vec2(1.32,2.51);
    vec2 f=abs(fract(st)-.5);
    float lit=hash(floor(vec3(p.x/1.32,h/2.51,p.z/1.32)));
    c*=.58+.2*N.y+.21*N.x;
    if(f.x<.37&&f.y<.24&&abs(N.y)<.5){
       c+=lit>.92?fire*.96:lit>.72?snow*.45:blue*.24;
    }
    c+=purple*glow(h*.057)*.25;
 }else if(k==3){ // structural steel
    c*=vec3(.49,.63,.8)*(.54+.2*N.y+.44*flash);
    c+=blue*(flash*.09+.05*glow((p.y-2.6)*.55));
    c+=fire*glow((Z-29.)*.65)*.44;
 }else if(k==4){ // ligatures
    c*=1.15;
 }else if(k==5){ // running surface
    c*=.43+.24*flash+.28*N.y;
    c+=blue*(.36*flash+.11)+fire*glow((Z-31.)*.18)*.39;

 }else if(k==6){

    c*=.44+.23*flash+.17*N.y;
 }else if(k>=10){
    vec4 texel=texture(car,uv);

    vec3 q=p-offset;
    vec3 R=reflect(-V,N);
    float rim=1.-abs(dot(N,V));
    float fres=rim*rim*rim;
    bool glass=k==13||(q.y>1.63&&q.y<3.5&&texel.r<.20&&texel.b>texel.r*1.17&&texel.b<.50);
    float kick=glow(band(Z+R.z*5.,9.)*2.);
    float px=sat(1.-abs(q.x)*.49);
    vec3 hue=mix(blue,fire,smoothstep(.35,1.,R.x*.5+.5));
    vec3 metal=textureLod(env,vec2(atan(R.x,R.z)*.159+.5,.5-asin(clamp(R.y,-1.,1.))*.318),glass?1.6:3.1).rgb;
    vec3 refl=metal*vec3(.49,.66,.95)+vec3(.057,.108,.212)+fire*glow(R.y*7.)*.35;
    refl+=snow*glow((R.y-.19)*48.)*(.68+.46*kick);
    float sun=sat(dot(N,normalize(vec3(-.74,.34,.57))));
    vec3 light=vec3(.39,.51,.69)+vec3(.33,.32,.32)*sat(N.y)+vec3(.49,.39,.29)*sqrt(sun);
    c=texel.rgb*light*(.97-.25*shed+.22*flash)*(1.-dist*.16);
    c=mix(c,refl,glass?.58+fres*.28:.048+fres*.23);
    c+=hue*(.018+.21*kick+.12*flash)*(glass?.79:.34);
    c+=vec3(1.,.44,.25)*glow((Z-30.)*.5)*(.058+.32*sat(N.x));
    c+=blue*(.22*smoothstep(.31,.99,rim)+.083*glow((q.y-.51)*7.));
    c+=fire*pow(sat(dot(R,vec3(-.82,.41,-.4))),16.)*.75;
    if(k==11)c=texel.rgb*1.55+vec3(.12,.16,.21);
    if(k==14)c*=.59;
    c*=1.-smoothstep(17.,75.,-q.z)*.35;
 }
 vec3 haze=mix(vec3(.18,.26,.49),vec3(.94,.36,.25),sat(.48+.45*normalize(p-eye).x-.16*normalize(p-eye).y));
 haze=mix(haze,vec3(.078,.18,.31),sat(shed*.87+.84*(1.-smoothstep(6.5,10.,p.y))*.8));
 float fog=1.-exp(-max(0.,d-11.)*(k>=10?.0033:.0078));
 c=mix(c,haze,fog);
 c+=fire*glow((Z-32.)*.3)*.03;
 pixel=vec4(c,1.);
}
"""
prog=ctx.program(vertex_shader=vs,fragment_shader=fs)
prog['car']=0;prog['env']=1
im=Image.open(ROOT/'Fine/assets/textures/env.jpg').convert('RGB')
env=ctx.texture(im.size,3,im.tobytes());env.build_mipmaps();env.use(1)
def geometry(data,train):
 v=np.empty((len(data),3,12),'f')
 v[:,:,:5]=data[:,:15].reshape(-1,3,5)
 if train:
  p=data[:,15:18].astype(np.int32)-1
  x,z=(p>>12)/2047.5-1,(p&4095)/2047.5-1
  y=1-abs(x)-abs(z)
  f=np.maximum(0,-y)
  v[:,:,5:8]=unit(np.stack([x-np.copysign(f,x),y,z-np.copysign(f,z)],2))
  v[:,:,8:11]=0
 else:
  a,b,c=[v[:,i,:3] for i in range(3)]
  v[:,:,5:8]=unit(np.cross(b-a,c-a))[:,None,:]
  v[:,:,8:11]=data[:,None,15:18]/255.
 v[:,:,11]=data[:,None,18]
 buf=ctx.buffer(v)
 return ctx.vertex_array(prog,[(buf,'3f 2f 3f 4f','pos','tex','norm','data')])
atlases={}
@lru_cache(maxsize=11)
def stock(k,close):
 m,vs,c,section=cards[k]
 t,atlas=m.train(vs,[x['id'] for x in c['formation'][:2]])
 m.obj.cache_clear()
 if section not in atlases:
  tex=ctx.texture(atlas.size,4,atlas.tobytes())
  tex.build_mipmaps(0,3);tex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
  atlases[section]=tex
 atlas.close()
 visible=(t[:,18]!=12)
 if not close:
  v=t[:,:15].reshape(-1,3,5)[:,:,:3]
  area=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
  visible&= (area>.001) | (t[:,2]>-1.35)

 if not close:visible&=(t[:,18]!=14)|(t[:,2]>-6)
 head=t[visible]
 if k!="wu1":
  length=c["formation"][0]['length']
  body=c["formation"][1]['length']
  v=head[:,:15].reshape(-1,3,5)[:,:,:3]
  area=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
  block=head[(head[:,2]<-length)&(area>.05)].copy()
  blocks=[head]
  for i in (1,2,3,4):
   sub=block.copy()
   sub[:,2:15:5]-=i*body
   blocks.append(sub)
  head=np.concatenate(blocks)
 return atlases[section],geometry(head,True)

def yard():
 s=metro.Scenery(1)
 b=s.box
 def beam(x,y,z,X,Y,Z,w,col,k=3):
  s.beam((x,y,z),(X,Y,Z),w,col)
  a,f,c=s.beams[-1]
  s.beams[-1]=(a,f,(*col,k))
 orange=(255,104,29); ice=(34,187,255);light=(201,247,255);amber=(255,209,114)
 metal=(69,85,113);panel=(103,120,137);dark=(25,36,55)
 b(0,-.11,62,49,.13,360,metal,1)
 b(0,-8.2,62,381,1,498,dark,3)

 for i in range(-3,4):
  x=i*6.
  for sign in [-1,1]:
   v=x+.75*sign
   b(v,.046,62,.086,.19,360,metal,5)
   b(v,.152,62,.092,.048,360,panel,5)
   b(v,.012,62,.215,.067,360,dark,5)
   b(x+sign*2.53,.014,62,.22,.12,360,panel,3)
   for z in range(-96,181,9):
    b(x+sign*2.53,.10,z,.17,.05,4.35,orange if i==0 else ice,4)
    b(x+sign*2.53,.11,z+2.6,.18,.065,.61,amber if i==0 else light,4)
  # numbered launch portals and light wells
  for sign in [-1,1]:
   b(x+sign*2.52,5.64,-38,.23,.42,138,metal,3)
   for z in range(-89,31,9):
    b(x+sign*2.5,5.381,z,.18,.12,6.6,light,4)
   b(x+sign*2.54,3.08,30.51,.13,6.14,.18,ice if i else orange,4)
  b(x,5.99,30.53,5.15,.14,.17,ice if i else orange,4)
  b(x,6.61,30.42,4.87,.87,.19,dark,3)
  for l in [-1,1]:
   b(x+l*1.54,6.62,30.57,1.46,.065,.1,ice,4)
  bars=['abcefg','cf','acdeg','acdfg','bcdf','abdfg','abdefg','acf']
  for offset,v in [(-.25,0),(.25,i+4)]:
   for tag,X,Y in [('a',0,.32),('b',-.171,.16),('c',.171,.16),('d',0,0),('e',-.171,-.16),('f',.171,-.16),('g',0,-.32)]:
    if tag in bars[v]:b(x+offset+X,6.6+Y,30.63,.35 if X==0 else .07,.07 if X==0 else .34,.05,light,4)
 # depot canopy
 b(0,8.12,-36,45,.36,133,panel,3)
 b(0,7.61,30.19,45,1.05,.42,metal,3)
 b(0,8.07,30.41,45,.12,.17,amber,4)
 b(0,7.21,30.42,45,.075,.18,ice,4)
 for z in range(-87,31,9):
  b(0,6.97,z,44,.38,.62,metal,3)
  b(0,6.8,z+.31,44,.12,.05,panel,3)
  for j in range(-7,7):
   h=j%2
   beam(j*3,7.12+.85*h,z,j*3+3,7.97-.85*h,z,.14,panel)
  for j in range(-4,4):
   x=j*6+3
   b(x,3.34,z,.49,6.72,.52,metal,3)
   b(x,1.11,z,.62,2.24,.63,panel,3)
   b(x,2.22,z,.67,.09,.69,orange,4)
   for l in [-1,1]:
    beam(x,4.75,z,x+l*1.68,6.7,z,.26,metal)
    b(x+l*.252,3.67,z,.096,2.41,.19,ice,4)
    b(x+l*.44,1.61,z,.13,.19,.42,orange,4)
   b(x,3.5,z+.31,.17,1.56,.12,light,4)
 for l in [-1,1]:
  b(l*22.,3.8,-32.2,.5,8.4,125,metal,3)
  for h in [1.67,2.34,4.97]:b(l*21.6,h,-32.2,.35,.12,125,orange,4)
  for z in range(26,201,12):
   x=l*21.7
   b(x,1,z,.79,2.,.78,metal,3)
   b(x,5.61,z,.24,11.25,.32,metal,3)
   b(x,5.64,z+.19,.093,10.97,.06,ice,4)
   b(x-l*1.66,10.98,z,3.57,.35,.42,panel,3)
   beam(x,8.4,z,x-l*2.57,10.87,z,.19,panel)
   b(x-l*2.49,10.7,z,2.06,.24,.54,amber,4)
   b(x-l*2.49,10.67,z+.31,1.99,.11,.14,light,4)
   b(x-l*1.66,11.37,z,.28,.33,.29,orange,4)
 return geometry(s.triangles(),False)
def towers():
 s=metro.Scenery(1);b=s.box
 r=random.Random(5142)
 for i in range(4):
  for j in range(-17,18):
   if i==0 and abs(j)<4:continue
   x=j*15+r.uniform(-1,1)
   z=-61-i*33+r.uniform(-7,8)
   h=r.uniform(16+i*4,30+i*14)
   skyscraper(b,r,x,z,h)
 for l in [-1,1]:
  for i in range(4):
   for j in range(-4,9):
    z=j*16+r.uniform(-1,1)
    x=l*(41+i*24+r.uniform(-4,4))
    h=r.uniform(9+i*8,25+i*15)
    skyscraper(b,r,x,z,h)
 return geometry(s.triangles(),False)
def skyscraper(b,r,x,z,h):
 w=r.randrange(7,14);d=r.randrange(7,14)
 color=r.choice([(32,38,61),(31,55,72),(45,44,66),(25,38,55)])
 light=r.choice([(31,155,246),(237,113,52),(168,67,187),(71,112,255)])
 b(x,h/2.-4,z,w,h+8,d,color,2)
 b(x,h+1.,z,w*.74,1.99,d*.63,color,2)
 b(x,h-.56,z,w+.07,.25,d+.07,light,4)
 if r.random()>.54:
  b(x,h+4.6,z,.31,5.29,.32,color,2)
  b(x,h+7.3,z,.38,.37,.38,(255,37,16),4)
 for side in [-1,1]:
  b(x+(w/2.-1.1)*side,h/2.,z+d/2.+.07,.23,h,.16,light,4)
  if r.random()>.36:b(x+(w/2.+.13)*side,h/2.,z+d/2.-.86,.21,h,.2,light,4)
scene=yard()
s=metro.Scenery(1)
s.box(0,.37,62,1.20,1.08,360,(105,120,156),6)
s.box(0,.78,62,1.26,.07,360,(252,137,28),4)
monobeam=geometry(s.triangles(),False)
city=towers()
quad="""#version 330
out vec2 tc;
void main(){vec2 xy=vec2((gl_VertexID<<1)&2,gl_VertexID&2);tc=xy;gl_Position=vec4(xy*2.-1.,0.,1.);}
"""
def screen(src):
 prog=ctx.program(vertex_shader=quad,fragment_shader='#version 330\nin vec2 tc;out vec4 pixel;\n'+src)
 return prog,ctx.vertex_array(prog,[])
sky,skyvao=screen("""
uniform mat4 inv;
uniform vec3 eye;
void main(){
 vec4 a=inv*vec4(tc*2.-1.,1.,1.);
 vec3 dir=normalize(a.xyz/a.w-eye);
 float h=clamp(dir.y*1.5,0.,1.);
 vec3 c=mix(vec3(1.,.43,.29),vec3(.22,.24,.56),smoothstep(.05,.54,h));
 c=mix(c,vec3(.045,.094,.205),smoothstep(.36,.86,h));
 float d=length(dir-normalize(vec3(.47,.24,-1.)));
 c+=vec3(.98,.46,.13)*(.046/(.051+d)+1.-smoothstep(.054,.055,d));
 pixel=vec4(c,1.);
}""")
final,finalvao=screen("""
uniform sampler2D raw;
void main(){
 vec2 uv=tc;
 vec3 c=textureLod(raw,uv,0.).rgb;
 vec3 m=textureLod(raw,uv,2.).rgb;
 vec3 n=textureLod(raw,uv,1.).rgb;
 c=mix(c,n,smoothstep(.18,.74,length(c-n))*.33);
 vec3 b=textureLod(raw,uv,4.).rgb;
 vec3 l=textureLod(raw,uv,6.).rgb;
 c+=max(vec3(0.),m-.56)*.14+max(vec3(0.),b-.42)*.24+max(vec3(0.),l-.31)*.24;
 vec2 q=uv-.5;
 c=(c-.03)*1.11*(1.-.64*dot(q,q));
 c=mix(c,vec3(.04,.13,.26),.058);
 c=mix(c,vec3(.826)+.174*(1.-exp(-max(c-.826,vec3(0.))*5.74)),step(.826,c));
 pixel=vec4(c,1.);
}
""")
hdr=ctx.texture((W,H),4);hdr.build_mipmaps(0,6);hdr.repeat_x=hdr.repeat_y=False
buffer=ctx.framebuffer([hdr])
pre=ctx.framebuffer([ctx.renderbuffer((W,H),4,samples=0)],ctx.depth_renderbuffer((W,H),samples=0))
out=ctx.simple_framebuffer((W,H),components=4)
def frame(i):
 eye,vp=rig(i)
 base=i/60.*80./3.6
 ai=i//24
 k=roster[ai]
 pre.use();pre.clear(0.,0.,0.,1.,depth=1.)
 ctx.enable_only(0)
 sky['inv'].write(np.linalg.inv(vp).T.astype('f').tobytes());sky['eye'].value=tuple(eye)
 skyvao.render(mode=gl.TRIANGLES,vertices=3)
 ctx.enable_only(gl.DEPTH_TEST)
 prog['base'].value=base
 prog['eye'].value=tuple(eye)
 prog['mono'].value=int(k=='wu1')
 prog['vp'].write(vp.T.astype('f').tobytes())
 for lane,stockkey in [(0,k),(-1,'qd3'),(1,'cs2'),(-2,'zz1'),(2,'wh6'),(-3,'nn1'),(3,'hkm')]:
  if i<38 and abs(lane)>1:continue
  if i<64 and abs(lane)>2:continue
  tex,vao=stock(stockkey,not lane)
  tex.use(0)
  dz=-3.14*abs(lane)-.14*lane
  prog['offset'].value=(lane*6.,1.11 if stockkey=='wu1' else 0.,dz)
  vao.render()
 prog['offset'].value=(0.,0.,-base)
 if k=='wu1':monobeam.render()
 scene.render()
 if i>54:city.render()
 ctx.enable_only(0)
 ctx.copy_framebuffer(buffer,pre)
 hdr.build_mipmaps(0,6);hdr.use(0)
 out.use();finalvao.render(mode=gl.TRIANGLES,vertices=3)
 return out.read(components=4)
def main():
 render='all' in sys.argv
 t=time.monotonic()
 if render:
  cmd=['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-s',f'{W}x{H}','-r','60','-pix_fmt','rgba','-i','-','-an','-filter_threads','1','-vf','vflip,scale=1920:1080:flags=lanczos:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','2','-preset','veryfast','-crf','12','-g','24','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(work/'all.mp4')]
  pipe=sp.Popen(cmd,stdin=sp.PIPE)
 for i in (range(384) if render else [int(x) for x in sys.argv[1:]]):
  b=frame(i)
  if render:
   pipe.stdin.write(b)
   if i%24==10:
    Image.frombytes('RGBA',(W,H),b).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB').resize((960,540),Image.Resampling.LANCZOS).save(work/f'qa{i:03d}.jpg',quality=94)
  else:
   im=Image.frombytes('RGBA',(W,H),b).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB')
   im.save(work/f'{i:03d}.jpg',quality=95,subsampling=0)
  if not render or i%4==0:print(i,roster[i//24],round(time.monotonic()-t,3),flush=True)
 if render:pipe.stdin.close();assert pipe.wait()==0
if __name__=='__main__':main()
