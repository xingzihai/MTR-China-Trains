"""Street to estuary, 70 km/h. Camera rides a swinging crane for 16 beats."""
import sys,os,json,time,subprocess,random,importlib.util
from pathlib import Path
from math import *
os.environ.setdefault("LP_NUM_THREADS","2")
import numpy as np
import moderngl as gl
from PIL import Image
from scipy.interpolate import CubicSpline
tmp=Path(os.getenv("SHIFT_TMP","/tmp/shift"))/'street'
tmp.mkdir(exist_ok=True,parents=True)
fine=Path(__file__).resolve().parents[3]/'Fine'
def load(section):
 p=fine/section
 spec=importlib.util.spec_from_file_location(section,p/'tools/preview.py')
 lib=importlib.util.module_from_spec(spec);spec.loader.exec_module(lib)
 vehicles={v['id']:v for v in json.loads(lib.resource('mtr:mtr_custom_resources.json').read_text())['vehicles']}
 catalog=json.loads((p/'gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';'))
 return lib,vehicles,{v['key']:v for v in catalog}
urban,metro=load('Urban'),load('Metro')
seq='bjx lr1 cdt nh szu2 teda ws jx lj szu1 qd whc bj1 njhx gm wht'.split()
R=random.Random(457)
pick=R.choice
sc=urban[0].Scenery(1)
b=sc.box
def col(v):
 if isinstance(v,str):v=int(v,16)
 return [v>>16,v>>8&255,v&255]
def q(x,y,z,w,h,d,c,m=0):b(x,y,z,w,h,d,col(c),m)
def beam(a,z,c):sc.beam(a,z,.16,col(c))
def vary(c,r=.8):return np.array(col(c))*R.uniform(r,1)
# Same rail runs from market boulevard to the bay
ice=0x69F0FF
amber=0xFFAC45
ink=0x1E2239
def quay():
 q(0,-1.46,50,9,3,340,0x39405C)
 q(0,.088,50,8.6,.18,335,0x656884,3)
 q(0,.143,50,3.9,.106,331,0x828195,3)
 for s in [-1,1]:
  q(.745*s,.21,50,.201,.045,333,0x2D273F)
  q(.745*s,.23,50,.084,.028,335,0xD1D9FF,1)
  q(1.98*s,.195,50,.057,.025,333,0xFDD38A,6)
  q(4.23*s,.25,50,.47,.47,331,0x686B86)
  q(4.18*s,.84,127,.11,.08,180,0x18253F)
  q(4.11*s,.8,127,.045,.031,180,ice,6)
  for i in range(-120,224,4):
   if i>36:q(4.18*s,.53,i,.12,.57,.13,0x18253F)
   q(1.76*s,.204,i,.06,.025,1.8,0xFADAB0)
   if i%8==0 and i>36:
    q(4.28*s,.58,i,.15,.78,.38,ink)
    q(4.28*s,.985,i,.155,.09,.3,amber,6)
   if i%20==0 and s<0:
    q(-3.67,3,i,.187,5.75,.187,0x293F5C)
    q(-1.95,5.672,i,4.2,.11,.11,0x303854)
    beam((-3.67,4.46,i),(-1.6,5.64,i),0x303854)
    q(-.125,5.61,i,.31,.18,.23,0x5E5B70)
    q(-3.67,4.52,i,.26,.62,.26,0xffcca0,6)
 q(0,5.41,50,.034,.034,320,0x24213D)
 q(0,-3.7,50,420,.98,304,0x34538B,2)
 for i in range(-48,181,9):
  q(0,-3.5,i,4,4,3,0x494264)
  q(0,-2.2,i,6,.65,4,0x54516F)
 for i in [-18,21,102,122,159]:
  for x in (2.96,-2.96):
   for j in range(-4,5):
    q(x,.19,i+j*.43,1.44,.026,.24,0xE7CECC)
quay()
def platform():
 for z in [-12,113]:
  q(-4.42,.36,z,4.98,.44,15.5,0x9F9AB3)
  q(-2,.59,z,.12,.035,15,amber,6)
  q(-4.22,3.9,z,5.18,.32,14.,ink)
  q(-1.64,3.874,z,.036,.068,13.5,ice,6)
  q(-4.4,4.19,z,4.5,.26,13,0x49698B)
  for i in [-6,-2,2,6]:
   q(-3.63,2,z+i,.22,3.63,.26,0x586889)
   q(-3.48,2,z+i,.08,2.5,.22,0xFFE6C1,6)
   q(-3.76,1.15,z+i,.83,.75,1.45,0x6A5683)
   q(-3.42,3.24,z+i,.45,.61,1.73,0x1F315C)
   for j in range(3):q(-3.19,3.34-j*.132,z+i,.04,.07,1.24,amber,6)
platform()
def tree(x,z,tone):
 y=R.uniform(3.76,4.58)
 q(x,.67,z,1.24,.69,1.31,0x6C6A7E)
 q(x,y*.5,z,.37,y,.37,0x5C3D4D)
 for s in [-1,1]:
  beam((x,2.6,z),(x+1.25*s,4.41,z+.75*s),0x523344)
 for _ in range(27):
  a,b1,c=[R.randint(-2,2)*.81 for __ in range(3)]
  if a*a+b1*b1+c*c>5.73:continue
  b(x+a,y+b1,z+c,R.uniform(.82,1.92),R.uniform(.86,2),R.uniform(.82,1.93),vary(pick(tone),.81),5)
pink=(0xFFC4C6,0xEB6E89,0xF781A7,0xFEA8AB)
rust=(0xF86126,0xFFAE28,0xB52A12,0xE75C3C)
mint=(0x629364,0x38705D,0x426373)
def market(z0,n):
 q(-27,-1.29,z0+5*n,47,3.1,10*n+7,0x706B80,3)
 q(16.7,-1.36,z0+5*n,25,3.1,10*n+7,0x39415D,3)
 for j in range(n):
  z=z0+j*10+5
  h=pick([8,11,11,14,17])
  c=pick([0x926478,0xCF835F,0xDCBFA2,0x767E98,0x37627C])
  x=-10.7
  q(x-5,h/2,z,10,h,9.8,c)
  q(x-4.5,h+.06,z,11,.47,10,ink)
  q(x-5,h+1.1,z+1,2.3,2.4,4.,pick([ink,0xB8C1C8]))
  for y in range(5,h,3):
   q(x-.3,y-1,z,1.63,.181,9.91,ink)
   for i in range(-3,4,2):
    q(x,y,z+i,.38,2.,1.5,ink)
    q(x+.15,y,z+i,.154,1.81,1.38,pick([0x294762,0xE7B281,0x8BA9C9,0xFFC789]),pick([1,6]))
    q(x+.27,y,z+i,.17,1.96,.09,ink)
  q(x,1.99,z,.74,3.89,9.5,0x253D61)
  c=pick([0xED6142,0xFF8160,0x19BBC4])
  q(x,3.72,z,2.9,.23,9.5,ink)
  for i in range(-4,5):
   q(x+.29,2.13,z+i,.31,2.84,.86,pick([0xFFD698,0x81ACAB,0xFFB069]),6)
   q(x+.73,3.55,z+i,1.64,.38,1.,c if i%2 else 0xF9D1BB)
  for i in [-3.5,3.5]:
   q(x+1.6,3.1,z+i,.27,.8,.3,ink)
   q(x+1.6,3.1,z+i,.61,.62,.6,0xFA5432,6)
  q(x+1.1,6.1,z-3,1.54,4.,.37,ink)
  q(x+1.1,6.1,z-2.79,1.36,3.8,.07,pick([ice,amber]),6)
  for k in range(-2,3):
   q(x+1.1,6.11+k*.65,z-2.68,.72,.25,.21,ink)
  if abs(z+12)>9 and abs(z-113)>9:tree(-5.1,z,pink if z0>0 else rust)
  if z<-2 or z>118:tree(8.33,z,mint if z0<0 else pink)
market(-78,11)
market(94,10)
for z in range(-85,201,7):
 if 32<z<90:continue
 q(-5.9,2.48,z,.155,5.1,.14,ink)
 q(-5.6,4.78,z,.86,.33,.38,0xFFCCA3,6)
 for j in range(7):
  b(-5.85,1,z+j*.9,.7,.93,.9,vary(pick(mint)))
  q(-5.85,1.58,z+j*.9,.26,.32,.27,pick([0xE0839D,0xF9D470]))
for i in range(-76,186,6):
 if 36<i<88:continue
 x=-8
 q(x,.55,i,1.86,.63,3.67,pick([0xF37645,0x364B60,0xEDD1BB]))
 q(x,1.01,i-.16,1.75,.75,2.16,0x313251)
 q(x,1.36,i-.16,1.83,.16,2.32,0x694D6F)
 for z in [i-1.1,i+1.1]:
  q(x,.45,z,1.98,.47,.54,ink)
  q(x,.7,i+1.84,.85,.15,.17,0xffdb9a,6)
# Warm skyline through the canyon
def hotel(x,z):
 h=R.randint(10,49)
 w=R.randint(6,11)
 d=R.randint(6,14)
 q(x,h/2-2,z,w,h+2,d,pick([0x414779,0x406989,0x516094,0x776182]),4)
 q(x,h-1,z,w+.48,1,d+.42,ink)
 q(x,h+1,z,w*.51,4,d*.63,ink)
 q(x,h-1.56,z,w+.17,.12,d+.17,pick([ice,amber]),6)
 if h>30:
  q(x,h+3,z,.2,6,.2,ink)
  q(x,h+6,z,.32,.49,.34,0xFE574D,6)
for row in range(2):
 for j in range(-133,170,14):
  hotel(-36-19*row-R.random()*8-(47 if 35<j<90 else 0),j)
for x in range(-29,41,14):hotel(x,-108)
for z in [39,77,89]:
 for j in range(3):
  q(-18-j*8,-2.37,z-j*3,3,1.92,6,ink)
  q(-18-j*8,-.98,z-j*3,2.7,1.33,3.1,0xD5AD92)
  q(-18-j*8,-.92,z-j*3,2.77,.58,3.22,amber,6)
scenery=sc.triangles()
W,H=1920,1080
sun=[-.52,.56,-.76];horizon=[255,173,128];zenith=[71,136,193];tint=[255,196,137]

ctx=gl.create_standalone_context(backend='egl')
fb=ctx.simple_framebuffer((W,H),components=4,samples=0)
out=ctx.simple_framebuffer((W,H),components=4)
env=Image.open(fine/'assets/textures/env.jpg').convert('RGB')
ref=ctx.texture(env.size,3,env.tobytes())
ref.build_mipmaps()
sm=ctx.depth_texture((1280,1280));sm.repeat_x=sm.repeat_y=False
sf=ctx.framebuffer(depth_attachment=sm)
sp=ctx.program(vertex_shader="""#version 330
uniform mat4 light;
uniform float dz;
in vec3 p;
void main(){ gl_Position=light*vec4(p+vec3(0,0,dz),1); }
""",fragment_shader="""#version 330
void main(){}""")
program=ctx.program(vertex_shader="""#version 330
uniform mat4 vp;
uniform float dz;
in vec3 p,n,col;
in vec2 uv;
in float mode;
out vec3 pos,N,rgb;
out vec2 tc;
flat out int m;
void main(){pos=p+vec3(0,0,dz); N=n; rgb=col; tc=vec2(uv.x,1.-uv.y);m=int(mode); gl_Position=vp*vec4(pos,1);}""",fragment_shader="""#version 330
uniform mat4 light;
uniform float nose;
uniform vec3 eye,sun,horizon,zenith,warm;
uniform sampler2D atlas,ref;
uniform sampler2DShadow shadow;
in vec3 pos,N,rgb;
in vec2 tc;
flat in int m;
out vec4 color;
vec3 sky(vec3 r){
return mix(horizon,zenith,smoothstep(-.03,.43,r.y)) + vec3(1,.75,.42)*pow(max(dot(r,sun),0.),32.)*.5;
}
void main(){
vec3 n=normalize(N),v=normalize(eye-pos);
if(dot(n,v)<0.) n=-n;
vec3 r=reflect(-v,n);
vec4 tx=vec4(rgb,1.);
if(m>=10) tx=texture(atlas,tc);
vec3 c=tx.rgb;
float a=1.;
float fres=pow(max(0.,1.-dot(n,v)),3.);
float ndl=max(0.,dot(n,sun));
vec3 so=(light*vec4(pos+n*.024,1.)).xyz*.5+.5;
so.z-=.00014;
float sh=1.;
if(all(lessThan(abs(so-.5),vec3(.499)))) {
sh=0.;
sh=texture(shadow,so);
}
vec3 fill=vec3(.571,.629,.726)+n.y*vec3(.13,.14,.135);

float key=max(0.,dot(n,normalize(vec3(.6,.45,.4))));
float z2=fract((pos.z-.6)/20.)-.5;
float lamp=1./(1.+pow(abs(z2)*13.,2.));
c*=fill*.95+warm*max(0.,ndl)*(.11+.63*sh)+vec3(.94,.9,.93)*key*(m>9?.56:.21);
if(m<10 && m!=6){
 c*=.76+.24*smoothstep(.25,2.5,pos.y);
 if(m==3){
   vec2 g=pos.xz/vec2(.47,.84);g.y+=.5*floor(g.x);
   vec2 q=abs(fract(g)-.5);
   c*=.78+.25*fract(dot(floor(g),vec2(3.16431,89.3424)));
   c*=1.-.28*smoothstep(.464,.478,max(q.x,q.y));
   c*=.57+.43*max(smoothstep(-.15,.43,pos.z-nose),smoothstep(1.3,2.4,abs(pos.x)));
   c+=vec3(.3,.12,.025)*exp(-abs(abs(pos.x)-1.98)*9.);
   c+=vec3(.08,.09,.16)*fres;
 }
 if(m==4){
   vec2 g=vec2(pos.x+pos.z,pos.y)/vec2(1.42,2.9);
   vec2 q=abs(fract(g)-.5);float k=fract(dot(floor(g),vec2(34.5964,77.181)));
   if(q.x<.36&&q.y<.33)c=k<.28?vec3(1.,.65,.33):mix(c*.46,vec3(.44,.54,.7),.6*max(0.,n.x));
 }
 if(m==2){
  float rip=fract(dot(floor(pos.zx*vec2(.72,3.5)),vec2(17.314,42.442)));
  c=mix(vec3(.049,.27,.46),vec3(.68,.38,.4),fres);
  c+=rip*.09+vec3(1.,.62,.31)*smoothstep(.48,.81,dot(r,sun))*(.19+.92*smoothstep(.79,1.,rip));
 }
 if(m==5)c+=vec3(.29,.08,.04)*sh;
 c*=.91;
}
if(m>=10){
 c+=vec3(.035,.14,.22)*fres+lamp*.12*vec3(1.,.52,.2);
}
if(m==11||m==6)c=max(c,tx.rgb*1.31);
if(m==12)c=mix(c,tx.rgb,.29);
if(m==1)c=mix(c,sky(r),.25);
if(m==10||m==13||m==14){
vec3 e=textureLod(ref,vec2(atan(r.x,r.z)/6.283+.5,.5-asin(clamp(r.y,-1.,1.))/3.1416),m==13?1.:3.).rgb;
e=mix(e,sky(r),.24+max(0.,r.y)*.36);
float spec=pow(max(dot(r,sun),0.),48.)*sh;
if(m==13){
c=mix(tx.rgb*vec3(.62,.79,.94),e*vec3(.67,.84,.96),.31+.52*fres);
a=.66+.34*fres;
}else{
c=mix(c,e,.035+.18*fres);}
c+=spec*vec3(.97,.72,.52);
 c+=vec3(.35,.65,.89)*pow(max(0.,dot(r,normalize(vec3(.15,.56,.58)))),12.)*(.34+fres);
 float shine=1./(1.+pow(abs(fract((pos.z+r.z*9.)*.15)-.5)*17.,2.));
 c+=vec3(1.,.64,.32)*shine*(m==13?.42:.097);

}
if(m!=6&&m!=11&&m!=1){
vec3 over=max(c-.72,vec3(0.));
c=min(c,vec3(.72))+.28*(1.-exp(-over*3.57));
}
float d=length(eye-pos);
c=mix(c,mix(vec3(.78,.55,.61),horizon,sh),1.-exp(-pow(d*.0081,1.72)));
c=vec3(dot(c,vec3(.28,.58,.14)))*(-.17)+1.17*c;
c=(c-.43)*1.105+.43;
vec2 edge=gl_FragCoord.xy/vec2(960.,540.)-1.;
c*=1.043-.128*dot(edge,edge);
color=vec4(c,a);
}""")
skyprogram=ctx.program(vertex_shader="""#version 330
uniform mat4 inv;
out vec3 ray;
void main(){
vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;
gl_Position=vec4(p,1.,1.);
ray=(inv*vec4(p,1.,1.)).xyz;
}
""",fragment_shader="""#version 330
uniform vec3 horizon,zenith;
in vec3 ray;
out vec4 color;
void main(){
vec3 r=normalize(ray);
float n=fract(sin(dot(gl_FragCoord.xy,vec2(13.3,91.1)))*179.32);
vec3 c=mix(horizon,zenith,smoothstep(-.04,.34,r.y));
float s=dot(r,normalize(vec3(-.43,.135,-1.)));
c+=vec3(1,.66,.25)*pow(max(s,0.),33.);
c+=vec3(.7,.74,.63)*smoothstep(.997,.9972,s);
color=vec4(c+(n-.5)*.005,1.);
}
""")
skyvao=ctx.vertex_array(skyprogram,[])
def unit(q):return q/np.maximum(np.linalg.norm(q,axis=-1,keepdims=True),1.e-12)
sun=unit(np.array(sun))
for name,val in [('sun',sun),('horizon',np.array(horizon)/255),('zenith',np.array(zenith)/255),('warm',unit(np.array(tint))*1.78)]:
 program[name].value=tuple(val)
for name,i in [('atlas',0),('ref',1),('shadow',2)]:program[name].value=i
def build(t,hastex):
 v=t[:,:15].reshape(-1,3,5)
 data=np.zeros((len(t),3,12),np.float32)
 data[:,:,:5]=v
 data[:,:,11]=t[:,18:19]
 normals=unit(np.cross(v[:,1,:3]-v[:,0,:3],v[:,2,:3]-v[:,0,:3]))
 if hastex:
  code=t[:,15:18].astype('int')-1
  x=(code>>12)/2047.5-1
  z=(code&4095)/2047.5-1
  y=1-abs(x)-abs(z)
  pen=np.maximum(-y,0)
  n=np.stack([x-np.copysign(pen,x),y,z-np.copysign(pen,z)],2)
  data[:,:,5:8]=np.where(code[:,:,None]>=0,unit(n),normals[:,None,:])
 else:
  data[:,:,5:8]=normals[:,None,:]
  data[:,:,8:11]=t[:,None,15:18]/255.
 b=ctx.buffer(data.tobytes())
 return ctx.vertex_array(program,[(b,'3f 2f 3f 3f 1f','p','uv','n','col','mode')]),ctx.vertex_array(sp,[(b,'3f 36x','p')])
world=build(scenery,False)
del scenery,sc
def view(eye,target):
 z=unit(eye-target)
 x=unit(np.cross([0,1,0],z))
 y=np.cross(z,x)
 mat=np.eye(4)
 mat[:3,:3]=np.array([x,y,z])
 mat[:3,3]=-mat[:3,:3]@eye
 return mat
ctx.gc_mode='auto'
def loadtrain(k):
 lib,vehicles,cats=metro if k=='bj1' else urban
 tr,atlas=lib.train(vehicles,[v['id'] for v in cats[k]['formation'][:4]])
 corners=tr[:,:15].reshape(-1,3,5)
 tr=tr[(tr[:,18]!=12) | ((corners[:,:,2].max(axis=1)>-16)&(corners[:,:,0].max(axis=1)>-1))]
 tex=ctx.texture(atlas.size,4,atlas.tobytes());tex.build_mipmaps(0,3)
 tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
 atlas.close();lib.obj.cache_clear()
 return tex,build(tr[tr[:,18]!=13],True),build(tr[tr[:,18]==13],True)
# Focal framing, aspect, dolly and crane worked out against a stationary local nose
#               x   y    z    fov   cx    h    roll
cam=CubicSpline([0,2,4,6,8,10,12,14,16],[
 [7.6,1.41,11.7,43,.336,1.91,0],
 [4.5,.93,9,49,.406,1.984,3],
 [5.8,4.08,9,48,.368,2.16,4],
 [10.4,8.3,10,46,.29,2.53,-2],
 [16.0,14.1,9.5,51,.27,2.2,-8],
 [12,8.97,5.1,53,.275,2.23,-6],
 [5.2,2.7,8.42,51,.325,2.03,5],
 [2.64,.78,9,47,.465,1.85,2],
 [6.6,1.92,9.2,46,.338,1.96,0],
],bc_type='natural')
def draw(i):
 beat=i/24
 dist=beat*70/9
 x,y,z,fov,center,h,roll=cam(beat)
 eye=np.array([x,y,z+dist])
 yaw=atan(x/z)-atan((1-2*center)*tan(radians(fov)/2))
 tilt=atan((y-h)/np.hypot(x,z))-.004
 target=eye+np.asarray((-sin(yaw)*cos(tilt),-sin(tilt),-cos(yaw)*cos(tilt)))
 f=1/tan(radians(fov)/2)
 proj=np.array([[f,0,0,0],[0,f*W/H,0,0],[0,0,-1.0006,-.18],[0,0,-1,0]])
 o=radians(roll)
 orient=np.array([[cos(o),sin(o),0,0],[-sin(o),cos(o),0,0],[0,0,1,0],[0,0,0,1]])@view(eye,target)
 vp=proj@orient
 focus=np.array([0,0,floor(dist/8)*8-5])
 light=np.diag([1/38,1/38,-1/190,1])@view(focus+sun*80,focus)
 lm=light.astype('f4').T.tobytes()
 sf.use();sf.clear()
 ctx.enable_only(gl.DEPTH_TEST)
 sp['light'].write(lm)
 sp['dz'].value=0.
 world[1].render()
 sp['dz'].value=dist
 stock[1].render()
 fb.use();fb.clear()
 ctx.disable(gl.DEPTH_TEST)
 rot=orient.copy()
 rot[:3,3]=0
 skyprogram['inv'].write(np.linalg.inv(proj@rot).astype('f4').T.tobytes())
 skyprogram['horizon'].value=tuple(np.array(horizon)/255)
 skyprogram['zenith'].value=tuple(np.array(zenith)/255)
 skyvao.render(vertices=3)
 ctx.enable(gl.DEPTH_TEST)
 tex.use(0);ref.use(1);sm.use(2)
 program['light'].write(lm);program['vp'].write(vp.astype('f4').T.tobytes());program["eye"].value=tuple(eye);program["nose"].value=dist
 program['dz'].value=dist
 stock[0].render()
 program['dz'].value=0.
 world[0].render()
 program['dz'].value=dist
 ctx.enable(gl.BLEND)
 glass[0].render()
 ctx.copy_framebuffer(out,fb)
 return out.read(components=3,alignment=1)
start=time.time()
test=len(sys.argv)>1
if not test:
 pipe=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size {W}x{H} -framerate 60 -i pipe:0 -filter_threads 1 -vf vflip,scale=out_color_matrix=bt709,format=yuv420p -threads 1 -an -c:v libx264 -crf 12 -preset veryfast -color_primaries bt709 -colorspace bt709 -color_trc bt709 -movflags +faststart {tmp}/plate.mp4'.split(),stdin=subprocess.PIPE)
last=None
for i in (list(map(int,sys.argv[1:])) if test else range(384)):
 k=seq[i//24]
 if k!=last:
  if last:del tex,stock,glass
  tex,stock,glass=loadtrain(k);last=k
 rgb=draw(i)
 if test or i%24==12: Image.frombytes('RGB',(W,H),rgb).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(tmp/f'f{i:03}.jpg',quality=96)
 if not test:pipe.stdin.write(rgb)
 if test or i%24==0 or i==383:print(i,k,time.time()-start,flush=True)
if not test:
 pipe.stdin.close();assert pipe.wait()==0

 from street_finish import finish
 finish(tmp)
