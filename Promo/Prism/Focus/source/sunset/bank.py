"""Six original banks built from 3D blocks. Local x is the bank tangent, local z points inland."""
import math,random,numpy as np
from math import cos,sin,sqrt
from functools import lru_cache
V='''#version 330
in vec3 cube,N,coords,size;
in vec4 tone;
uniform mat4 vp;
uniform mat3 basis;
uniform vec3 offset;
out vec3 tint;
void main(){
 vec3 pt=coords+cube*size;
 vec3 w=offset+basis*pt;
 gl_Position=vp*vec4(w,1.);
 float d=clamp(pt.z,0.,520.);
 float ao=smoothstep(-.6,.42,cube.y);
 float shade=.57+.18*ao+dot(N,vec3(.31,.34,-.021));
 vec3 gain=vec3(.84,.95,1.19)+vec3(.51,.115,-.17)*max(0.,N.x+N.y);
 float air=smoothstep(150.,480.,d);
 vec3 fog=mix(vec3(.81,.33,.32),vec3(.39,.25,.59),smoothstep(0.,.21,pt.y/d));
 tint=tone.rgb*gain*shade+vec3(.056,.048,.116);
 if(tone.a==1.) tint=tone.rgb;
 else if(tone.a==2.) tint=tone.rgb*(.84+.08*N.x+.12*ao);
 else if(tone.a==3.) tint=tone.rgb*(.89+.08*ao-.053*N.x-.11*N.y);
 if(tone.a<3.) tint=mix(tint,fog,.05+.58*air);
}
'''
F='''#version 330
in vec3 tint;
uniform float ref;
out vec4 rgba;
void main(){rgba=vec4(tint,.60-.24*ref);}
'''
def unit():
 v=[]
 for a in range(3):
  for n in (1,-1):
   norm=np.eye(3)[a]*n
   for i,j in ((-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)):
    v.append([*np.roll([n/2,i/2,j/2],a),*norm])
 return np.array(v,dtype='f')
def make(q):
 R=random.Random(835+q*314);f=R.uniform;c=R.choice;I=R.randint
 blocks=[]
 def b(x,y,z,w,h,d,clr,m=0):
  blocks.append((x,y+h*.5,z,w,h,d,((clr>>16)&255)/255.,((clr>>8)&255)/255.,(clr&255)/255.,m))
 def tree(x,z,y,scale=1.,kind=0):
  bark=0x533939
  b(x,y,z,.7*scale,4.4*scale,.7*scale,bark)
  lc=([0x2c4d44,0x415738,0x608047,0x6c8b47],[0xa6324b,0xcb444c,0xe56b4c,0xffa65b],[0x132d40,0x234758,0x285c5b,0x487563])[kind]
  for i,(w,h,base) in enumerate([(4.4,1.2,2.25),(5.6,2.,3.35),(4.2,1.4,5.29),(2.65,.65,6.6)]):
   b(x+f(-.4,.4)*scale,y+base*scale,z,w*scale,h*scale,(w-.1)*scale,lc[i])
   if i in (1,2):
    for k in range(6):
     b(x+f(-.5,.5)*w*scale,y+(base+f(-.34,h-.68))*scale,z+f(-.52,-.28)*w*scale,1.3*scale,1.16*scale,1.17*scale,c(lc))
 def tower(x,z,h,w,col):
  b(x,0,z,w,h,w,col)
  b(x,h,z,w*.71,1.7,w*.7,0x333a54)
  if h>24:
   for k in (-.43,.43):
    b(x+w*k,.5,z-w*.51,.45,h,.62,0xc0b1ac)
    if q==5:b(x+w*k+.36,1,z-w*.52,.20,h-1,.42,0xffcb73,1)
  for i in range(1,int(h/2.1)):
   if q==5:
    for k in range(5):
     b(x+(.17*k-.34)*w,i*2.1+.42,z-w*.51,w*.096,.42,.29,c((0xff9650,0x914090,0x60afdc,0x213655,0xfcc663)),1)
   b(x,i*2.1,z,w+.22,.32,w+.22,0x11182e)
   if R.random()>.38:
    a=f(.8,2.1)
    b(x+f(-.33,.33)*w,i*2.1-.86,z-w*.5,a,.52,.23,c((0xff9945,0xffdf9e,0xfed1ba,0x84ddff)),1)
 def tiled(x,z,y,w,steps,gold):
  cl=0x382835 if not gold else 0x893627
  border=0x654359 if not gold else 0xffa635
  for i in range(steps):
   b(x,y+.34*i,z,w-i*1.33,.4,.78*w-i*.94,cl if i%2==0 else (0x3c465b if not gold else 0xc75818))
  b(x,y-.15,z,w+.26,.19,w*.78+.2,border,int(gold))
  if gold:
   for a in [-1,1]:
    for j in range(4):b(x+a*(w*.5-.53+.33*j),y+.46*j-.1,z,1.18-.17*j,.48,.78*w+.16,border,1)
    for j in range(1,5):
     for side in (-1,1):b(x+a*(.5*w-.1-j*.66),y+.22*j,z+side*(.39*w-j*.27),.77,.37,.75,border,1)
 def pagoda(x,z,y,story):
  w=14.3 if story==5 else 8.4
  for j in range(story):
   half=w*(1-.051*j)*.5
   dh=4.04 if story==5 else 2.78
   b(x,y,z,half*2,dh,half*1.65,0xbd3924 if story==5 else 0x894a39)
   b(x,y+.73,z-half*.82,half*1.86,dh-1.06,.25,0x21162a)
   for s in (-1,1):
    b(x+s*half*1.15,y+.26,z-.90*half,.49,dh-.2,.47,0xbc281a)
    b(x+s*half*1.32,y+dh-1.17,z-1.1*half,.62,.82,.62,0xff5015,1)
   for i in range(-3,4):
    b(x+half*.301*i,y+.18,z-half*.81,.36,dh-.12,.51,0xd78134)
    if i<3:b(x+half*.301*(i+.5),y+1.,z-half*.84,.50,.82,.4,0xffcc75,1)
   b(x,y+.05,z,half*2.48,.41,half*2.01,0xd3a583)
   b(x,y+.6,z,half*2.46,.18,half*2.01,0xda3e1b)
   tiled(x,z,y+dh,half*2.93+(3 if story==5 else 0),4 if story==5 else 2,True)
   y+=dh+(1.35 if story==5 else .69)
  for j in range(5):
   b(x,y+j*.45,z,7-1.25*j,.51,6.8-1.25*j,0xd36b18)
  b(x,y+2,z,.58,2.1,.61,0xffcc75,1)
 def house(x,z,y,w):
  hh=R.choice((12,14,15,13,15)); cl=c((0xe3dacc,0xc7b395,0xd2cbc3))
  b(x,y,z,w,hh,8,cl)
  for i in (1,4,7,10):
   b(x,y+i,z-4,w*.8,1.5,.23,0x3a2e3a)
   for k in (-2,-1,0,1,2):
    b(x+k*w*.149,y+i+.37,z-4.15,w*.096,.81,.28,0xef9143 if R.random()>.25 else 0x382b37,1)
   b(x,y+i+1.52,z-4.46,w+.5,.22,1.85,0x302332)
  for i in range(5):b(x,y+hh+i*.53,z,w+1.5-i*.2,.59,10-i*1.86,0x232335 if i%2==0 else 0x3f3843)
  for a in [-1,1]:
   b(x+a*w*.485,y,z,.52,hh+1.8,8.15,cl);b(x+a*w*.485,y+hh+1.72,z,.70,.35,8.58,0x221e32)
   b(x+a*w*.375,y+2.75,z-5,.62,.87,.62,0xfb5617,1)
 def crane(x,z,h):
  for j in (-1,1):
   b(x+3.95*j,1,z,1,h*.49,1.35,0xc44825)
   b(x+3.95*j,1,z+5,1,h*.49,1.35,0x84211b)
  b(x,h*.49,z+2.5,10,1.4,7.2,0xc1492b)
  b(x,h*.48,z,2.4,h*.43,2.4,0x84242c)
  b(x-2,h*.67,z,4.5,2.6,3.3,0xe09352)
  b(x-2.5,h*.70,z-1.7,3.25,1,.22,0x182841)
  b(x,h*.71,z-.15,26,.9,1.4,0xe66639)
  for j in range(18):
   b(x+12-j*.666,h*.756+j*.226,z-.15,.8,.256,.36,0x2c262e)
   b(x-8+j*.44,h*.756+j*.226,z-.15,.5,.281,.38,0x252330)
  b(x,h*.91,z,.48,.61,.46,0xff6440,1)
  b(x+10,h*.4,z,.34,h*.31,.36,0x2b2436)
  for i in range(9):
   b(x,2.5+1.5*i,z-.4,7.87,.2,.38,0xef7028)
  b(x,h*.69,z-1.96,13,.17,.31,0xffbe4d,1)
  b(x+10,h*.4,z,1.1,.91,.91,0x2b2637)
 # Sky, mountains, urban backline and luminous low cloud slabs in distinct planes.
 for j in range(66):
  x=f(-210,770);z=f(410,530);y=f(.197,.39)*z
  cl=c((0xe76841,0xff9a50,0xed683c,0xff9162) if q<=3 else (0xef6071,0xf47568,0xfe977d,0xca5b8a))
  for i in range(I(2,5)):b(x+f(-30,28),y+.82*i*3,z+f(-7,7),f(12,53),f(1.15,4.8),f(3,16),cl,3)
 for k in range(3):
  z=338+49*k
  for x in range(-161,526,5):
   h=18+12*k+10*cos(x*.03+q*1.5+k)+3*cos(x*.062+q+k)+I(0,3)
   b(x,0,z,5.08,h,18,[0x403450,0x514360,0x544365][k],2)
 for j in range(-9,31):
  x=j*12+f(-1,1);z=f(225,267);h=f(7,24) if q!=5 else f(10,42)
  if abs(x)<24:h*=.51
  if q==1:h*=.45
  tower(x,z,h,f(7,12),c([0x365086,0x263556,0x554260,0x525d78]))
 b(89,-.57,201,330,1.67,60,0x49455b)
 b(89,.9,171,330,.34,1,0xe0a791)
 if q==0:pagoda(0,190,1.15,9)
 if q==1:
  for a in (-14,13):
   tree(a,161,.8,2.46,0)
   for l in range(21):
    h=f(2.2,9.1)
    b(a+f(-5.1,5.1),12.2-h,155.0+f(-1,1),.36,h,.28,c([0x60742a,0x839526,0x40632c]))
  for i in range(-4,15):
   house(i*14,181+I(0,4),1,12)
  for i in range(-20,21):
   y=1.8+sqrt(max(0,1-(i/20)**2))*4.6
   b(i*.64,y,159,.67,1.55,7,0xc6b5a4)
   for j in (-1,1):
    b(i*.64,y+2.93,159+3.22*j,.68,.31,.74,0xd7b89c)
    if i%3==0:b(i*.64,y+1.46,159+3.22*j,.42,1.76,.39,0x876053)
   if abs(i)>16:b(i*.64,-.8,159,.66,y+1.,7,0xb3958e)
 if q==2:
  for i in range(6):b(0,.85+i*.64,183,43-i*3.3,.68,23-i*.45,0x6b4c50 if i%2 else 0x885438)
  pagoda(0,183,4.67,5)
 if q==3:
  for k in range(7):crane(28*k-3,184,33 if k%2==0 else 26)
  for i in range(-8,21):
   for j in range(I(1,3)):b(i*7,1.16+j*2.2,175,6.62,2.1,4,c([0xc85630,0x273958,0x456c88,0xc48a53]))
 if q==4:
  for x,z,r in [(-6.,188,14.5),(10.55,175,9.)]:
   for k in range(-17,18):
    a=sqrt(1-(k/18)**2)
    y=1.12+(1-a)*r*.87
    b(x+k*r/18,y,z,r/18+.02,r*(1+a)*1.03-(1-a)*r*.87,2+r*.34*a,0xf6eadc if k%3 else 0xddc3b3)
    b(x+k*r/18,y,z-1-r*.17*a,r/18+.02,1.17,1,0xffcf81,1)
    b(x+k*r/18,y+2.31,z-1-r*.17*a,r/18+.02,.23,.27,0x4c334a)
    b(x+k*r/18,r*(1+a)*1.03+.96,z,r/18+.07,.56,2+r*.37*a,0xffcb83,1)
   b(x,1.2,z-2.9,1.6*r,3,7,0x59506c)
   for j in range(-6,7):
    b(x+r*j*.118,1.8,z-6.52,.35,2.41,.36,0xffd778,1)
   b(x,2.55,z-5.91,1.8*r,.72,.33,0xffd889,1)
 if q==5:
  for i in range(16):
   w=11.6-i*.37-.06*i*i/3.
   b(0,1.05+i*2.32,190,w,2.4,w,0x355481)
   for k in [-.47,-.23,0,.23,.47]:
    b(w*k,1.05+i*2.32,190-w*.5,.21,2.36,.5,0xfaab68,1)
  b(0,38,190,.77,3.3,.8,0xffdb96,1)
  for i in range(19):
   x=f(-30,36)
   if abs(x)>6:
    b(x,1,173,.43,f(6,13),.43,0xfb957e if i%3 else 0x52cdd9,1)
  for i in range(-5,19):
   if abs(i)>=1:tower(i*14,185,I(12,25),I(7,13),c((0x654a68,0x263557,0x354278)))
 for j in range(-11,29):
  x=j*6.1
  if q in (0,1,2,4) and abs(x)>(15 if q in (1,4) else 5):tree(x,166+f(-3.7,1.8),.86,f(.55,1.56),c((0,0,1,2)) if q<3 else 2)
  if j%2==0:
   b(x,-.5,164,.33,4.9,.4,0x241e30)
   b(x,4.38,164,.75,.48,.72,0xffc575,1)
 b(70,-.8,166,300,1.79,7,0x30324e)
 b(70,.83,162.4,300,.28,.59,0xff712e,1)
 return np.array(blocks,dtype='f')
def build(ctx):
 prog=ctx.program(vertex_shader=V,fragment_shader=F)
 mesh=ctx.buffer(unit())
 @lru_cache(maxsize=1)
 def city(which):
  data=make(which)
  buf=ctx.buffer(data)
  print('new bank',which,len(data),flush=True)
  return ctx.vertex_array(prog,[(mesh,'3f 3f','cube','N'),(buf,'3f 3f 4f /i','coords','size','tone')]),len(data)
 def draw(which,x,z,shift,theta,vp,r):
  t=theta-.175
  R=np.array([[cos(t),0,sin(t)],[0,1,0],[sin(t),0,-cos(t)]],dtype='f')
  prog['basis'].write(R.T.copy())
  dx=sin(theta)-sin(t);dz=cos(t)-cos(theta)
  prog['offset']=(x+188*dx,0.,z+shift+188*dz)
  prog['vp'].write(vp.T.astype('f').tobytes())
  prog['ref']=float(r)
  obj,n=city(which)
  obj.render(instances=n)
 return draw
