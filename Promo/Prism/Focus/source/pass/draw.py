"""Block film camera. Project dynamic solid geometry plus sunlight depth pass.
Positive world Z points into the shot. The camera dolly follows the rail.
"""
import numpy as np, moderngl as gl, os
ctx=gl.create_standalone_context(backend='egl',require=330)
ctx.gc_mode='auto'
sun=np.array([-.73,1.,-.65])
sun=sun/np.linalg.norm(sun)
sidel=np.cross([0,1,0],sun);sidel/=np.linalg.norm(sidel)
up=np.cross(sun,sidel)
L=np.eye(4)
L[:3,:3]=np.array([sidel,up,sun])
L[:3,3]=-L[:3,:3]@np.array([31,10,128])
L=np.diag([1/149,1/105,-1/184,1])@L
vsrc="""#version 330
in vec3 lo,span,albedo;
in float mat;
in vec3 vert,norm;
out vec3 p,n,c;
flat out int kind;
uniform float shift;
void main(){
    p=lo+span*vert;n=norm;c=albedo;kind=int(mat+.5);
    float x=dot(p.xz,vec2(.96,-.28))+shift*.495;
    float z=dot(p.xz,vec2(.28,.96))+shift*.869;
    gl_Position=vec4(2500.*x/960.,(2500.*(p.y-5.7)-156.5*z)/440.,1.003*z-2.,z);
}
"""
frag="""#version 330
in vec3 p,n,c;
flat in int kind;
uniform mat4 light;
uniform sampler2DShadow sh;
uniform vec3 sun,tint,fog;
uniform float wet, shift;
out vec4 color;
float hash(vec3 x){
    x=fract(x*vec3(.1031,.1030,.0973));x+=dot(x,x.yxz+33.33);
    return fract((x.x+x.y)*x.z);
}
void main(){
    if(wet>0.5 && p.y<2.77)discard;
    vec3 ps=(light*vec4(p+n*.088,1.)).xyz*.5+.5;
    float shadow=1.;
    if(all(lessThan(abs(ps-.5),vec3(.499))))shadow=texture(sh,ps-vec3(0,0,.00015));
    float z=dot(p.xz,vec2(.28,.96));
    float noise=hash(floor(p*vec3(6.,5.,6.)))-.5;
    float blocks=hash(floor(p+vec3(.01)))-.5;
    vec3 ct=c;
    vec3 sheen=tint*(.015+.85*shadow*max(0.,dot(n,sun)));
    vec3 sk=vec3(.555,.639,.758)*(.89+.225*n.y+.102*n.x);
    float rough=(kind==1||kind==5)?.185:.065;
    vec3 t=(sk+sheen)*ct*(1.+rough*(noise*.83+blocks*.57));
    if(kind==2){ // blue-green glazing
        float wave=floor(p.y*.37)+floor(p.x*.27);
        t=mix(t,c,.57)+vec3(.04,.075,.122)*(.9+.85*sin(wave*2.61));
        t+=tint*.18*pow(max(0.,1.-abs((p.x-.55*p.y)-13.-shift*.33)*.076),3.);
    }
    if(kind==3)t=c*1.17; // warm windows
    if(kind==4)t=mix(c,c*tint,.45)+vec3(.02,.04,.052)*n.y;
    if(kind==5)t+=ct*vec3(.16,.175,.042)*shadow;
    if(kind==6){ // stone blocks and half-block courses
        vec2 tc=vec2(dot(p.xz,abs(n.zx)),p.y);
        float edge=min(fract(tc.x),fract(tc.y));
        t*=.91+.09*smoothstep(.0,.095,edge);
    }
    if(kind==7){ // clouds
        t=c*(.905+.115*n.y+.055*n.x);
    }
    float air=1.-exp(-max(0.,z-51.)*.00217);
    if(kind==7)air*=.21;
    float lum=dot(c,vec3(.26,.6,.14));
    t=mix(t,fog,air*.853);
    t+=vec3(.013,.025,.038);
    color=vec4(t,1.);
}
"""
shad=ctx.program(vertex_shader="""#version 330
uniform mat4 light;
in vec3 lo,span,vert;
void main(){gl_Position=light*vec4(lo+span*vert,1.);}""",fragment_shader="#version 330\nvoid main(){}")
view=ctx.program(vertex_shader=vsrc,fragment_shader=frag)
for u in [shad,view]:u['light'].write(L.T.astype('f').copy())
view['sun'].value=tuple(sun)
view['sh'].value=0
cube=[]
for d in range(3):
 for side in range(2):
  for i,j in [(0,0),(0,1),(1,0),(1,0),(0,1),(1,1)]:
   if side:i,j=j,i
   xyz=[0,0,0];xyz[d]=side;xyz[(d+1)%3]=i;xyz[(d+2)%3]=j
   n=[0,0,0];n[d]=side*2-1
   cube.append(xyz+n)
cb=ctx.buffer(np.array(cube,'f'))
tex=ctx.depth_texture((2048,2048));tex.compare_func='<='
tex.repeat_x=tex.repeat_y=False
shadow=ctx.framebuffer(depth_attachment=tex)
size=1920,880
aa=0
fbo=ctx.framebuffer(ctx.renderbuffer(size,4,samples=aa),ctx.depth_renderbuffer(size,samples=aa))
resolve=ctx.simple_framebuffer(size,components=4)
class Stage:
 def __init__(self,data,light,fog,wet=False):
  self.num=len(data)
  self.buf=ctx.buffer(np.array(data,'f'))
  self.p=ctx.vertex_array(view,[(cb,'3f 3f','vert','norm'),(self.buf,'3f 3f 3f f /i','lo','span','albedo','mat')])
  self.s=ctx.vertex_array(shad,[(cb,'3f 12x','vert'),(self.buf,'3f 3f 16x /i','lo','span')])
  ctx.enable(gl.DEPTH_TEST)
  ctx.disable(gl.CULL_FACE)
  shadow.use()
  shadow.clear(depth=1.)
  self.s.render(vertices=36,instances=self.num)
  view['wet'].value=float(wet)
  view['tint'].value=light
  view['fog'].value=fog
  tex.use(0)
 def frame(self,i):
  view['shift'].value=(i-11.5)*70/3.6/60
  ctx.enable(gl.CULL_FACE);ctx.front_face='cw'
  fbo.use()
  fbo.clear(0,0,0,0,depth=1.)
  self.p.render(vertices=36,instances=self.num)
  ctx.copy_framebuffer(resolve,fbo)
  return np.frombuffer(resolve.read(components=4),dtype='u1')
 def release(self):
  self.s.release();self.p.release();self.buf.release()
