"""Instanced 3-D voxel stage. Same moving eye as the lead car. Units in metres.
Each prefabricated group is authored on a block lattice. The lattice spacing at
its centre on the target frame is one art pixel. Positive depth faces the water.
"""
import moderngl as gl
from math import *
import random
import numpy as np
from PIL import Image
from functools import lru_cache

VERT="""
#version 330
in vec3 position, norm, center, dimensions;
in vec4 pigment;
in vec2 bearing;
uniform vec2 truck,furniture;
uniform vec3 key;
uniform float reflectY;
uniform int shadowPass;
out vec4 color;
out vec3 normal;
out vec3 lightPos;
out vec3 p;
out vec3 cell;
out vec3 extent;
void main() {
  mat3 rot=mat3(bearing.x,0,bearing.y,0,1,0,-bearing.y,0,bearing.x);
  vec3 pt=center+rot*(dimensions*position);
  p=pt;
  normal=rot*norm;
  color=pigment;
  cell=position;
  extent=dimensions;
  vec3 tangent=normalize(cross(key,vec3(0,1,0)));
  lightPos=vec3(dot(pt-vec3(0,0,320),tangent)/400.,dot(pt-vec3(0,0,320),cross(tangent,key))/345.,-dot(pt-vec3(0,0,320),key)/690.);
  if(shadowPass==1){gl_Position=vec4(lightPos,1);return;}
  if(reflectY<0) pt.y=-5.8-pt.y;
  pt.xz+=(center.z<100.?furniture:truck);
  gl_Position=vec4(pt.x*500./192.,pt.y*500./108.-(11.4/108.)*pt.z,pt.z*1.0004-1.0,pt.z);
}
"""
FRAG="""
#version 330
uniform sampler2DShadow shadowmap;
uniform vec3 key, haze;
in vec3 normal;
in vec4 color;
in vec3 lightPos;
in vec3 p;
in vec3 cell;
in vec3 extent;
out vec4 frag;
void main() {
  float lit=1.;
  if (all(lessThan(abs(lightPos),vec3(.999))))
    lit=texture(shadowmap,lightPos*.5+vec3(.5,.5,.49935));
  float sun=max(dot(normal,key),0.)*lit;
  // Cool reflected skylight and a sunset key, accentuating small bevels.
  float up=normal.y;
  float shade=dot(normal,normalize(vec3(.9,.4,-.34)));
  vec3 rim=(.5-abs(cell))*extent*500./p.z;
  float edge=1.-smoothstep(.0,.38,dot(rim,vec3(1))-max(rim.x,max(rim.z,rim.y)));
  vec3 light=vec3(.58,.56,.81)+.14*up+.09*shade+vec3(.76,.53,.23)*sun;
  vec3 c=color.rgb*light+vec3(.045,.035,.105)*(1.-sun);
  c+=vec3(.21,.11,.025)*sun*(edge+max(cell.y,0.));
  c+=vec3(.21,.085,.035)*max(0.,normal.x)*lit;
  c*=.94+.12*cell.y;
  if(color.a<-.001) {
    // Lattice-locked leaf texture on the three principal cube faces.
    vec3 noiseCell=floor((cell+.5)*extent*500./p.z+.1);
    float b=fract(dot(noiseCell,vec3(.231,.471,.632))+fract(dot(floor(p*.79),vec3(.123,.731,.382))));
    vec3 grass=mix(c,color.rgb,.58);
    grass*=.79+step(.48,b)*.13+step(.72,b)*.22;
    c=grass+vec3(.34,.12,.029)*step(.83,b)*clamp(.35+cell.y+.3*cell.x,.0,1.);
  }

  c=mix(c,color.rgb,max(0.,color.a));
  c=mix(c,haze,clamp((p.z-295.)*.00057,0.,.74)*(1.-.42*color.a));
  frag=vec4(c,1.);
}
"""
def cube():
    data=[]
    for j in range(3):
        for s in (-1,1):
            normal=np.zeros(3);normal[j]=s
            for a,b in ((-1,-1),(1,-1),(1,1),(1,1),(-1,1),(-1,-1)):
                p=normal.copy();p[(j+1)%3]=a;p[(j+2)%3]=b
                data.append([*(p*.5),*normal])
    return np.array(data,'f')

@lru_cache(512)
def tint(c):
    return tuple(i/255 for i in bytes.fromhex(c))

class Stage:
    def __init__(self):
        self.ctx=c=gl.create_standalone_context(backend='egl')
        self.prg=P=c.program(vertex_shader=VERT,fragment_shader=FRAG)
        self.tex=c.buffer(cube().tobytes())
        self.shadow=c.depth_texture((1536,1536))
        self.shadow.repeat_x=self.shadow.repeat_y=False
        self.shadows=c.framebuffer(depth_attachment=self.shadow)
        self.target=c.simple_framebuffer((768,432),components=4)
        self.ctx.enable(gl.DEPTH_TEST)
        self.black=c.depth_texture((1,1))
        self.key=None
        self.instances=None
    def prepare(self,k):
        if self.key==k:return
        from blocks import diorama
        self.key=k
        if self.instances is not None:
            self.vao.release();self.instances.release()
        self.parts=[]
        self.rand=random.Random(928+sum(map(ord,k)))
        diorama(self,k)
        self.count=len(self.parts)
        self.instances=self.ctx.buffer(np.array(self.parts,'f').tobytes())
        self.parts=[]
        P=self.prg
        self.vao=self.ctx.vertex_array(P,[(self.tex,'3f 3f','position','norm'),(self.instances,'3f 3f 4f 2f /i','center','dimensions','pigment','bearing')])
        P['key'].value=(.727,.628,-.274)
        P['haze'].value=tint({'bjy':'ff9287','sjt':'fd9a81','gzh':'f392aa','szlh':'dc99c0','sh2':'f390ad','cd3':'ffa588','wu2':'ff945e','gz5':'e285a7','boom':'f392aa'}[k])
        self.black.use()
        self.shadows.use();self.shadows.clear()
        P['shadowPass'].value=1
        self.vao.render(instances=self.count)
        P['shadowPass'].value=0
        self.shadow.use()
    def grid(self,u,z,angle=0,dy=-2.1):
        sc=z/500
        anchor=(u-192)*sc
        co,si=cos(angle),sin(angle)
        def put(x,y,d,w,h,b,c,lit=0,rot=0):
            self.parts.append((anchor+(x*co-d*si)*sc,y*sc+dy,z+(d*co+x*si)*sc,w*sc,h*sc,b*sc,*tint(c),lit,cos(angle+rot),sin(angle+rot)))
        return put
    def shot(self,k,i,short):
        self.prepare(k)
        velocity=(80 if short else 70)/3.6
        if short and i>=72:velocity=90/3.6
        shift=(i%24-12)*velocity/60
        yaw=atan2(8.9,11.7)-atan2(335,2500)
        self.prg['truck'].value=(sin(yaw)*shift,cos(yaw)*shift)
        travel=(i-48)*(80 if short else 70)/216
        if short and i>72:travel+=(i-72)*10/216
        self.prg['furniture'].value=(sin(yaw)*travel,cos(yaw)*travel) if k!='boom' else (0.,0.)
        self.target.use()
        # Render direct and reflected world using the same moving camera.
        def view(vertical):
            self.target.clear(0.,0.,0.,0.)
            self.prg['reflectY'].value=vertical
            self.vao.render(instances=self.count)
            a=np.frombuffer(self.target.read(components=4,alignment=1),'u1').reshape(432,768,4)[::-1]
            return np.asarray(Image.fromarray(a).resize((384,216),Image.Resampling.BOX))
        return view(1.),view(-1.)
