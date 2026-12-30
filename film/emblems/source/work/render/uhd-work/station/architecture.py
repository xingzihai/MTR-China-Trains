"""Original block geometry for eight distinct platforms.
All architecture, sculpture, beams, luminaires and tunnel track are projected in metres.
The angle, roll and centre of projection match the pack's deferred vehicle pass."""
from math import sin,cos,pi,floor
import random,numpy as np,moderngl as gl
ctx=gl.create_standalone_context(backend="egl")
W,H=3840,1760
print(ctx.info['GL_RENDERER'],flush=True)
assert 'Intel' in ctx.info['GL_RENDERER']
geom="""
in vec3 corner,normal,centre,span,tint;
in float lamp;
uniform float run;
vec3 project(vec3 p){return vec3((p.z+.22*p.x+17.)/37.,(p.y-.14*p.x-4.)/5.2,(-p.x-.4)/12.);}
"""
shadow=ctx.program(vertex_shader='#version 330\n'+geom+"""
void main(){gl_Position=vec4(project(centre+span*corner),1.);}
""",fragment_shader="""#version 330
void main(){}
""")
scene=ctx.program(vertex_shader='#version 330\n'+geom+"""
out vec3 pos,n,paint,shade,face;
out float glow;
flat out vec3 size;
void main(){
 pos=centre+span*corner;n=normal;paint=tint;size=span*.5;
 face=span*corner;glow=lamp;shade=project(pos)*.5+.5;
 vec3 q=pos-vec3(8.9,1.6,11.7+run);
 float yaw=atan(8.9/11.7)-atan(335./2500.);
 float X=q.x*cos(yaw)-q.z*sin(yaw),d=-q.x*sin(yaw)-q.z*cos(yaw);
 gl_Position=vec4(2500.*X/960.,(156.5*d-2500.*q.y)/440.,1.0001*d-.41,d);
}
""",fragment_shader="""#version 330
in vec3 pos,n,paint,shade,face;
in float glow;
uniform vec3 key;
uniform float run;
uniform sampler2DShadow sm;
flat in vec3 size;
out vec4 rgb;
float soft(float t){return 1./(1.+t*t);}
float grid(vec3 v){vec3 p=fract(v*vec3(.103,.217,.143));p+=dot(p,p.yxz+19.33);return fract((p.x+p.y)*p.z);}
void main(){
 vec3 p=pos;vec3 view=vec3(8.9,1.6,11.7+run)-pos;
 float vis=1.;
 if(abs(shade.x-.5)<.495){
  vec3 uv=shade-vec3(0.,0.,.0021);
  vis=texture(sm,uv);
 }
 vec3 l=normalize(vec3(.42,4.58,p.z+1.6)-p);
 float bounce=max(dot(l,n),0.);
 float wall=(1.-.39*exp(-max(.0,p.y-1.36)*2.6))*(1.-.13*exp(-abs(5.74-p.y)*3.));
 float diff=(.58+.16*n.x+.058*n.z+.21*n.y+.17*bounce)*(.68+.32*vis)*wall;
 float d=abs(fract((p.z+1.)/7.)-.5);
 float band=.67+.30*soft(4.*d)+.12*soft(6.*(p.y-2.7));
 vec3 sides=size-abs(face)+abs(n)*4.;
 float edge=min(min(sides.x,sides.y),sides.z);
 float seam=(1.-smoothstep(.003,.016,edge));
 float g=grid(floor(p*14.));
 float ao=(1.-seam*.17)*(.96+g*.08);
 vec3 a=paint*ao*diff*(band+.06)*mix(vec3(.89,.94,1.05),key,.36);
 a+=key*(.09*soft((p.y-5.)*2.)+.025*soft((p.y-1.48)*2.7));
 a+=.12*key*pow(max(0.,dot(n,normalize(l+normalize(view)))),15.);
 a+=.074*vec3(.62,.86,.99)*seam;
 a=mix(a,paint*(.8+.45*glow),min(glow,1.));
 float fog=clamp((length(view)-20.)*.006,0.,.57);
 rgb=vec4(mix(a,vec3(.15,.24,.38),fog),1.);
}
""")
sm=ctx.depth_texture((4096,2048));sm.repeat_x=sm.repeat_y=False;sm.compare_func='<='
ms=ctx.framebuffer(depth_attachment=sm)
buf=ctx.simple_framebuffer((W,H),components=4,samples=4)
target=ctx.simple_framebuffer((W,H),components=4)
ctx.enable_only(gl.DEPTH_TEST | gl.CULL_FACE)
ctx.front_face='cw'
corners=np.array([[x,y,z]for x in[-.5,.5]for y in[-.5,.5]for z in[-.5,.5]],dtype='f4')
faces=np.array([[0,1,3,2],[4,6,7,5],[0,2,6,4],[1,5,7,3],[0,4,5,1],[2,3,7,6]])[:,[0,1,2,0,2,3]].ravel()
ns=np.repeat(np.array([[-1.,0,0],[1.,0,0],[0,-1.,0],[0,1.,0],[0,0,-1.],[0,0,1.]],dtype='f4'),6,axis=0)
vbo=ctx.buffer(np.hstack([corners[faces],ns]).astype('f4'))
active=None
ib=None
cubes=[]
def tex(h):return tuple(b/255 for b in bytes.fromhex(h))
def cube(x,y,z,a,b,c,t,k=0):
 cubes.append((x,y,z,a,b,c,*tex(t),k))
def build(s):
 global cubes
 cubes=[]
 pal=['e6d9e4 c28cbb 745266 faadc7','e2ba83 b53f22 79392b ffc083','9edbd0 457456 315548 95ffda','b97543 d49643 753721 fdb858','9e1b24 e48b34 592422 ffd477','d4d9db cf2637 687080 dcf5ff','abdedb 57afaf 21677a 87f0f8','d89d61 b26b45 147577 ffe384'][s]
 base,accent,shadow,beam=pal.split();r=random.Random(511+s)
 pale='e6e6e3';iron='303645';gold='d6a240';charcoal='282634'
 # Platform, low skirting and guard strips on the track side.
 cube(-6,1.30,-48,6.53,.24,115,'969ea9')
 cube(-8.08,3.84,-48,.42,5.3,115,shadow)
 cube(-1.2,5.98,-46,18,.30,112,shadow)
 for n in range(66):
  z=7.5-1.5*n
  cube(-3.22,1.435,z,.48,.05,1.494,'f5b737')
  cube(-2.89,1.455,z,.11,.05,1.494,pale,.36)
  for w in range(3):cube(-4.18-w*1.4,1.423,z,1.385,.02,1.485,'a0a7ac')
 for z0 in range(3,-83,-7):
  # high-relief wall bays and portal backs.
  zb=z0-.15
  cube(-7.825,3.44,zb,.12,3.94,6.93,base)
  cube(-7.70,1.66,zb,.21,.43,6.92,shadow)
  cube(-7.65,4.98,zb,.34,.36,6.96,shadow)
  for h in (1.94,4.81):cube(-7.64,h,zb,.3,.07,6.96,beam,.81)
  for k in (-1,1):cube(-7.56,3.37,zb+k*3.19,.38,3,.22,accent)
  if z0>=-25:
   if s in (0,2):
    # A moon gate looking into a tiered garden, or a panda mosaic in relief.
    for i in range(-14,15):
     h=round((14*14-i*i)**.5)
     if s==0:
      cube(-7.663,3.34,zb-i*.105,.12,.105*(1+2*h),.106,'f2d9ca',.43)
     for j in range(-14,15):
      if s==0:
       a=i*i+j*j
       if a>164 and a<217:cube(-7.53,3.34+j*.105,zb-i*.105,.25,.105,.105,'593743')
      else:
       col=None
       if (abs(i)-8)**2+(j-8)**2<=17:col='17253a'
       if i**2+.99*(j+1)**2<=106:col='f4f5ec'
       if (abs(i)-4)**2/8+(j+.34+.37*(abs(i)-4))**2/10<1 or abs(i)<2 and j in (-6,-5):col='182236'
       if abs(i)==4 and j==0:col='f0faf0'
       if col:cube(-7.52,3.4+j*.112,zb-i*.112,.29+.12*(1.-(i*i+j*j)/235),.112,.112,col,.135)
    if s==0:
     for m in range(10):cube(-7.47,2.18+m*.173,zb+.22+.33*sin(m*.39),.16,.21,.16,'623837')
     for m in range(73):
      x=r.uniform(-1.13,1.11);y=r.uniform(-.32,.30)-.3*abs(x)
      cube(-7.37+r.uniform(-.055,.056),3.96+y,zb+x,.18,.19,.23,r.choice(['fa9cc2','ffcdcc','f779a9','e44778']),.29)
    for q in [-1,1]:
     for m in range(3):
      z=zb+q*(1.74+m*.43);cube(-7.59,3.42,z,.17,2.83,.072,shadow)
      for h in (2.2,3.36,4.47):
       cube(-7.52,h,z,.12,.078,.3,shadow)
       if s==2:
        for t in range(4):cube(-7.47,h+.094*t,z+t*.089*(-1 if m%2 else 1),.11,.11,.21,'527e39')
   elif s==1:
    for m in range(12):
     z=zb-2.75+.50*m;h=r.choice([.74,.98,1.2]);cube(-7.48,2.95+h*.5,z,.19,h,.5,'eee4d6')
     cube(-7.40,3.02+h,z,.32,.17,.53,'314757')
     cube(-7.33,3.25,z,.11,.36,.17,'483833')
     for bump in [2.23,2.44,2.65]:cube(-7.55,bump,z,.33,.17,.48,r.choice(['578d9c','81a8b3','87b6af']))
   elif s==3:
    for k in (-1,1):
     z=zb+k*1.39
     cube(-7.595,3.38,z,.15,2.39,2.51,'81412f')
     for i,row in enumerate(['001000001000','011000001100','111100100111','110111111110','000111111010','000110001000','001010000100','000010001000']):
      for j,m in enumerate(row):
       if m=='1':cube(-7.45,4.05-i*.187,z-j*.19+1.04,.29,.19,.19,'df985e')
    for i in range(-12,13):
     for k in (-1,1):cube(-7.49,3.4+k*(1.24+.095*(i%2)),zb+i*.238,.24,.14,.225,'da9b57')
   elif s==4:
    cube(-7.65,3.27,zb,.20,2.68,6.12,'623026')
    cube(-7.46,2.55,zb,.45,.84,3.15,'bf9071')
    for h,w in ((3.17,1.24),(3.73,.90),(4.27,.57)):
     cube(-7.36,h,zb,.54,.38,w*1.58,'c5532b')
     for k in range(4):cube(-7.26,h+.19+k*.068,zb,.63,.068,2*w-.17*k,'e8ad47',.2)
     for k in (-1,0,1):cube(-7.018,h,zb+.49*w*k,.10,.35,.11,'ffe590',.64)
    for k in (-1,1):
     for a in range(3):cube(-7.52,3.42,zb+k*(2.1+a*.39),.24,2.71,.13,'d29b53')
   elif s==5:
    for i in range(10):
     for j in range(14):
      cube(-7.69,1.985+i*.318,zb-3.25+.50*j,.16,.309,.491,accent if i in(4,5) else r.choice(['faf6f2','f7f6f4','e6edf6']))
    cube(-5.93,1.89,zb,.63,.15,2.85,'a8b8c7')
    for z in (-1.16,1.16):cube(-5.93,1.68,zb+z,.53,.47,.20,'434650')
   else:
    for i in range(50):
     z=zb-3.12+i*.127
     if s==6:P=['0c536c','086584','459eb3','96ddd9','8adad4','69bbc7','068793','025971']
     else:P=['907354','d8bb78','158ba2','62d1d4','cc894f','954b36','c86747','da8961']
     for h in range(8):
      y=2.35+h*.31+.20*sin(i*.33+h*.27)+.097*cos(i*.22)
      cube(-7.54-.028*h,y,z,.54,.38,.128,P[h],.045)
  # Ribbed ceiling and track-side cove. Modulators share 7m pitch with crossbeams.
  for k in range(16):
   z=zb-3.27+.4375*k;shape=k/16.*2*pi
   if s in (0,2,6,7):
    y=5.37+.29*sin(shape*2.-.4)+.036*cos(shape)
    if s==2:y=5.57-.04*cos(shape)
    if s==7:y=5.21+.33*sin(shape)
    if s==6:y=5.15+.45*abs(sin(shape))
    if s==0:y=5.14+.32*sin(shape*2.)
    if s in (6,7):cube(-3.4,y+.06,z,10,.25,.17,accent)

    cube(-3.5,y+.16,z,10,.32,.41,pale)
    cube(-3.5,y-.011,z,10,.032,.06,beam if s!=0 else ('ffbdd3' if k<9 else 'a2d5fa'),.95)
   elif s in (1,3,4):
    cube(-3.5,5.65,z,10,.30,.40,'875137' if s!=4 else 'a77143')
    if k%4==0:
     cube(-3.5,5.35,z,10,.36,.23,accent)
     cube(-3.5,5.189,z,10,.08,.26,beam,.48)
   else:
    cube(-3.5,5.37,z,10,.35,.42,'c3c7d0')
    if k%4==0:cube(-3.5,5.15,z,10,.05,.1,'fffbde',1.)
  for x in ((-7.24,-2.1,1.19) if s in (0,1,6,7) else (-7.24,-4.49,-2.1,1.19)):
   cube(x,5.00,zb,.13,.54,6.96,shadow)
   cube(x,4.734,zb,.079,.047,6.87,beam,.90)
  # Supporting structure, joints and light housings
  z=zb+3.5
  for x in (-5.64,):
   cube(x,3.47,z,.72,4.21,.72,base if s!=1 else 'ceaf81')
   for y in [1.52,1.75,4.49,4.64]:
    cube(x,y,z,.79,.15,.83,shadow)
    cube(x,y+.08,z,.82,.044,.88,beam,.60)
   if s==5:cube(x,3.36,z,.733,.57,.734,accent)
   else:
    for k in (-1,1):cube(x+.37,3.06,z+k*.305,.032,2.44,.04,beam,.52)
   for n in range(6):
    t=(n+1)*.14
    cube(x,4.65+n*.127,z,.77+t,.125,.89+t*1.27,accent if n%2 or s==1 else base)
   if s==1:
    for n in range(8):
     for k in (-1,1):cube(x,4.66+n*.119,z+k*(.63+.28*n),.44,.32,.41,'ba3923')
   if s==4:
    for shift in (-1.35,1.35):
     cube(x,4.69,z+shift,.05,.79,.05,'896438')
     cube(x,4.13,z+shift,.40,.64,.40,'ffb832',1.)
     for h in [3.81,4.45]:cube(x,h,z+shift,.52,.10,.52,'8e4120')
     for u in (-.20,.20):cube(x+.21,4.13,z+shift+u,.03,.61,.038,'983e1c')
 return np.asarray(sorted(cubes,key=lambda b:-.54*b[0]-.87*b[2]),'f4')
def render(s,i,dest):
 global active,ib,mesh,depth
 if s!=active:
  if active is not None:ib.release();mesh.release();depth.release()
  active=s;data=build(s)
  print('Platform',s,len(data),'instanced boxes',flush=True)
  ib=ctx.buffer(data)
  mesh=ctx.vertex_array(scene,[(vbo,'3f 3f','corner','normal'),(ib,'3f 3f 3f 1f/i','centre','span','tint','lamp')])
  depth=ctx.vertex_array(shadow,[(vbo,'3f 12x','corner'),(ib,'3f 3f 16x/i','centre','span')])
  ms.use();ms.clear();ctx.disable(gl.CULL_FACE);depth.render(instances=len(cubes));ctx.enable(gl.CULL_FACE)
 scene['run'].value=(i-10)*.237
 scene['key'].value=tex(['f7ddec','ffdbbb','c9ffec','ffc189','ffbd88','ffffff','9ae7ef','ffd078'][s])
 buf.use();buf.clear(.036,.076,.13);sm.use(0);mesh.render(instances=len(cubes))
 ctx.copy_framebuffer(target,buf)
 target.read_into(dest,components=3,alignment=1)
