import sys,os,random,json,time,subprocess
from pathlib import Path
import numpy as np
from math import *
from PIL import Image
root=Path(__file__).parent
os.environ.update(LP_NUM_THREADS='3',MESA_SHADER_CACHE_DISABLE='true')
sys.path[:0]=[str(root/'py'),str(Path('Fine/Urban/tools').resolve())]
import moderngl as gl
import preview,scenes,railstyles
cards=json.loads((preview.ROOT/'gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';'))
vehicles={o['id']:o for o in json.loads(preview.resource('mtr:mtr_custom_resources.json').read_text())['vehicles']}
key=sys.argv[1]
c=next(i for i in cards if i['key']==key)
sc=preview.Scenery(1)
sun,horizon,zenith,tint=scenes.setup(c, random.Random('urban:'+key), sc)
scenery=sc.triangles()
cars,at=preview.train(vehicles,[x['id'] for x in c['formation']])
both,merged=railstyles.render_track(c['kind'],cars,at,start=-195,stop=32)
train,track=both[:len(cars)],both[len(cars):]
at.close()
print(key,len(train),len(scenery),len(track),merged.size,sun,horizon,zenith,tint)
W,H=1280,720
ctx=gl.create_standalone_context(backend='egl')
fb=ctx.simple_framebuffer((W,H),components=4,samples=4)
out=ctx.simple_framebuffer((W,H),components=4)
tex=ctx.texture(merged.size,4,merged.tobytes())
tex.filter=(gl.LINEAR,gl.LINEAR)
env=Image.open('Fine/assets/textures/env.jpg').convert('RGB')
ref=ctx.texture(env.size,3,env.tobytes())
ref.build_mipmaps()
sm=ctx.depth_texture((2048,2048));sm.repeat_x=sm.repeat_y=False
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
for(int i=0;i<4;i++)sh+=texture(shadow,so+vec3(float(i%2)-.5,float(i/2)-.5,0.)*.00056)*.25;
}
vec3 fill=vec3(.571,.629,.726)+n.y*vec3(.13,.14,.135);
c*=fill+warm*max(0.,ndl)*(.087+.55*sh);
if(m==11||m==6)c=max(c,tx.rgb*1.19);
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
c+=spec*vec3(.48,.43,.37);
}
if(m!=6&&m!=11&&m!=1){
vec3 over=max(c-.72,vec3(0.));
c=min(c,vec3(.72))+.28*(1.-exp(-over*3.57));
}
float d=length(eye-pos);
c=mix(c,horizon,1.-exp(-pow(d*.0064,1.62)));
c=vec3(dot(c,vec3(.28,.58,.14)))*(-.12)+1.12*c;
c=(c-.43)*1.055+.43;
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
rails=build(track,True)
stock=build(train[train[:,18]!=13],True)
glass=build(train[train[:,18]==13],True)
def view(eye,target):
 z=unit(eye-target)
 x=unit(np.cross([0,1,0],z))
 y=np.cross(z,x)
 mat=np.eye(4)
 mat[:3,:3]=np.array([x,y,z])
 mat[:3,3]=-mat[:3,:3]@eye
 return mat
def draw(i):
 t=i/95
 if key=='cq2':
  dist=-19.8+24*t
  x,y,z,fov,center,h=8.9+4*sin(pi*t)-3*t,5.1-4.65*t,23-10*t,38,.39-.15*t,1.9
 elif key=='smt':
  dist=-61+65*t
  x,y,z,fov,center,h=17-12*t,8-7*t,15+2*t,41-11*t,.27+.06*t,1.83
 else:
  dist=-14+16*t
  x,y,z,fov,center,h=9.75-5.95*t,3.9-2.64*t,10+5.3*t,52-6*t,.37+.03*t,2.6 if key=='hkt' else 2.
 eye=np.array([x,y,z+dist])
 yaw=atan(x/z)-atan((1-2*center)*tan(radians(fov)/2))
 tilt=atan((y-h)/np.hypot(x,z))-.004
 target=eye+np.asarray((-sin(yaw)*cos(tilt),-sin(tilt),-cos(yaw)*cos(tilt)))
 f=1/tan(radians(fov)/2)
 proj=np.array([[f,0,0,0],[0,f*W/H,0,0],[0,0,-1.0006,-.18],[0,0,-1,0]])
 vp=proj@view(eye,target)
 focus=np.array([0,0,dist-9])
 light=np.diag([1/28,1/28,-1/190,1])@view(focus+sun*80,focus)
 lm=light.astype('f4').T.tobytes()
 sf.use();sf.clear()
 ctx.enable_only(gl.DEPTH_TEST)
 sp['light'].write(lm)
 sp['dz'].value=0.
 world[1].render();rails[1].render()
 sp['dz'].value=dist
 stock[1].render()
 fb.use();fb.clear()
 ctx.disable(gl.DEPTH_TEST)
 rot=view(eye,target)
 rot[:3,3]=0
 skyprogram['inv'].write(np.linalg.inv(proj@rot).astype('f4').T.tobytes())
 skyprogram['horizon'].value=tuple(np.array(horizon)/255)
 skyprogram['zenith'].value=tuple(np.array(zenith)/255)
 skyvao.render(vertices=3)
 ctx.enable(gl.DEPTH_TEST)
 tex.use(0);ref.use(1);sm.use(2)
 program['light'].write(lm);program['vp'].write(vp.astype('f4').T.tobytes());program['eye'].value=tuple(eye)
 program['dz'].value=0.
 world[0].render();rails[0].render()
 program['dz'].value=dist
 stock[0].render()
 ctx.enable(gl.BLEND)
 glass[0].render()
 ctx.copy_framebuffer(out,fb)
 return out.read(components=3,alignment=1)
start=time.time()
test='test' in sys.argv
if not test:
 pipe=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size {W}x{H} -framerate 24 -i pipe:0 -filter_threads 1 -vf vflip -threads 1 -an -crf 13 -preset fast -pix_fmt yuv420p -movflags +faststart {root}/{key}.mp4'.split(),stdin=subprocess.PIPE)
for i in ([0,47,95] if test else range(96)):
 rgb=draw(i)
 if i in (0,47,95):Image.frombytes('RGB',(W,H),rgb).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(root/f'{key}-{i}.jpg',quality=95)
 if not test:pipe.stdin.write(rgb)
 if i%12==0 or i==95: print(i,time.time()-start)
if not test:
 pipe.stdin.close();assert pipe.wait()==0
