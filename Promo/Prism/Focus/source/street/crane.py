"""Re-project actual mesh per frame onto the original uncaptioned rolling-stock plate.
The plate supplies vehicle surfaces only. All world-space points use Shift metre coordinates.
"""
from pathlib import Path
import os,sys,json,importlib.util
from functools import lru_cache
import numpy as np
from math import *
from scipy.interpolate import CubicSpline
import moderngl as gl
here=Path(__file__).resolve().parent
work=Path(os.environ.get('FOCUS_STREET','/tmp/pfocus/street'));work.mkdir(exist_ok=True,parents=True)
orig=here.parents[3]/'Shift/source/street.py'
fine=here.parents[4]/'Fine'
W,H=1920,1080
seq='bjx lr1 cdt nh szu2 teda ws jx lj szu1 qd whc bj1 njhx gm wht'.split()
def unit(q):return q/np.maximum(np.linalg.norm(q,axis=-1,keepdims=True),1.e-12)
def view(eye,target):
 z=unit(eye-target);x=unit(np.cross([0,1,0],z));y=np.cross(z,x)
 mat=np.eye(4);mat[:3,:3]=np.array([x,y,z]);mat[:3,3]=-mat[:3,:3]@eye
 return mat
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
def camera(i):
 beat=i/24;dist=beat*70/9
 x,y,z,fov,center,h,roll=cam(beat)
 eye=np.array([x,y,z+dist])
 yaw=atan(x/z)-atan((1-2*center)*tan(radians(fov)/2))
 tilt=atan((y-h)/np.hypot(x,z))-.004
 target=eye+np.asarray((-sin(yaw)*cos(tilt),-sin(tilt),-cos(yaw)*cos(tilt)))
 f=1/tan(radians(fov)/2)
 proj=np.array([[f,0,0,0],[0,f*W/H,0,0],[0,0,-1.0006,-.18],[0,0,-1,0]])
 o=radians(roll)
 orient=np.array([[cos(o),sin(o),0,0],[-sin(o),cos(o),0,0],[0,0,1,0],[0,0,0,1]])@view(eye,target)
 vp=proj@orient;vp[1,:]*=-1.
 return vp,dist,eye
def project(vp,pts):
 v=np.asarray(pts); clip=v@vp[:,:3].T+vp[:,3]
 return ((clip[:,:2]/clip[:,3:]+1)*np.array([[960,540]])).round(1)
@lru_cache(maxsize=2)
def load(section):
 p=fine/section
 spec=importlib.util.spec_from_file_location(section,p/'tools/preview.py')
 lib=importlib.util.module_from_spec(spec);spec.loader.exec_module(lib)
 vehicles={v['id']:v for v in json.loads(lib.resource('mtr:mtr_custom_resources.json').read_text())['vehicles']}
 catalog=json.loads((p/'gallery/catalog.js').read_text().split('=',1)[1].strip().rstrip(';'))
 return lib,vehicles,{v['key']:v for v in catalog}
def geometry(key):
 f=work/(key+'.msh')
 if f.exists():return np.fromfile(f,dtype='f').reshape(-1,3)
 lib,vs,cats=load('Metro' if key=='bj1' else 'Urban')
 pieces=[];front=0
 for unit in cats[key]['formation'][:4]:
  car=vs[unit['id']];z=front-car['length']/2
  for name,shift in [('models',0),('bogie1Models',car['bogie1Position']),('bogie2Models',car['bogie2Position'])]:
   model=car[name][0]
   tr=lib.obj(lib.resource(model['modelResource']))
   pts=np.ascontiguousarray(tr[tr[:,18]!=12,:15].reshape(-1,3,5)[:,:,:3].reshape(-1,3))
   props=json.loads(lib.resource(model['modelPropertiesResource']).read_text())
   if props['parts'][0]['positionDefinitions']==['back']:pts[:,[0,2]]*=-1
   pts[:,2]+=z-shift
   pieces.append(pts)
  front-=car['length']
 lib.obj.cache_clear()
 data=np.concatenate(pieces)
 data.tofile(f)
 return data

def set_matrix(p,name,mat):
 p[name].write(mat.astype('f4').T.tobytes())
class Stock:
 def __init__(self,ctx):
  self.ctx=ctx;self.key=None
  self.prog=ctx.program(vertex_shader="""#version 330
uniform mat4 vp;
uniform float dz;
in vec3 point;
void main(){gl_Position=vp*vec4(point+vec3(0,0,dz),1);}
""",fragment_shader="""#version 330
uniform sampler2D image;
uniform vec3 grade,ambient;
layout(location=0) out vec4 color;
void main(){
 vec3 c=texelFetch(image,ivec2(gl_FragCoord.xy),0).bgr;
 float g=dot(c,vec3(.21,.72,.07));
 float head=1.-smoothstep(.15,.74,gl_FragCoord.y/1080.);
 c=c*grade+ambient*(.037+.045*g)+vec3(1.,.82,.62)*head*.02;
 c=mix(c,ambient,.065*head);
 color=vec4(c.bgr,1.);
}
""")
  self.tex=ctx.texture((W,H),4);self.prog['image'].value=0
 def prepare(self,key):
  if self.key==key:return
  if self.key is not None:self.vao.release();self.buffer.release()
  self.buffer=self.ctx.buffer(geometry(key))
  self.vao=self.ctx.vertex_array(self.prog,[(self.buffer,'3f','point')])
  self.key=key
 def draw(self,i,video,ambient=(.35,.44,.54)):
  self.prepare(seq[i//24])
  vp,d,e=camera(i);j=i//24
  self.tex.write(video);self.tex.use(0)
  set_matrix(self.prog,'vp',vp)
  self.prog['dz'].value=d
  self.prog['grade'].value=(.95,.90,.89) if j in (0,1,2) else (.82,.85,.975) if j in (11,12,15) else (.887,.94,.99)
  self.prog['ambient'].value=ambient
  self.ctx.enable_only(gl.DEPTH_TEST)
  self.vao.render()
def verify():
 s=orig.read_text()
 d={**globals()};exec(s[s.index('cam=CubicSpline'):s.index(' focus=np.array')]+' return vp,dist,eye\n',d)
 for i in range(384):
  r,dz,e=d['draw'](i);r[1]*=-1
  v,z,E=camera(i)
  assert np.array_equal(r,v) and dz==z and np.array_equal(e,E)
 print('384 original camera tracks aligned')
if __name__=='__main__':
 verify()
 for j,key in enumerate(seq):
  n=j*24+12;vp,d,e=camera(n)
  p=project(vp,[[-8,4,d],[-8,10,d],[-10,8,d-15],[-50,30,d-15],[0,2,d],[-36,5,d-75]])
  print(key,len(geometry(key)),e.round(1),p.astype(int).tolist(),flush=True)
