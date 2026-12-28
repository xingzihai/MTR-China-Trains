"""Original solid scenery for Pier-2, Tamsui, Jiannan Road and Banqiao.
Distances along the sight line are in metres; photograph each place at its own scale.
"""
import numpy as np
from math import *
import random
def unit(v):return v/max(.0001,np.linalg.norm(v))
def pose(idx,q):
 t=(idx*24+q)/95.
 p=q/23.
 creep=(1-p)**3*.36
 eye=np.array([8.86+.46*sin(2*pi*t)+creep,1.84+.62*sin((t-.4)*pi)+.19*t,10.64+.41*cos(2*pi*t)+creep])
 tar=np.array([0.,1.99,-4.28+.23*sin(2*pi*t)])
 return eye,tar,43.7+1.7*cos(t*pi)+.53*creep,-1.8+2.6*t
def scene(idx,ctx,C):
 eye,tar,fov,_=pose(idx,11.5)
 D=unit((tar-eye)*[1.,0.,1.])
 X=np.cross(D,[0.,1.,0.]);Y=np.array([0.,1.,0.])
 B=np.column_stack((X,Y,D))
 mid=eye*[1.,0.,1.]
 scale=2*tan(radians(fov*.5))
 def left(z,u=.134):return (u-.5)*scale*z
 sun=unit(D+X*left(1,[.218,.057,.306,.247][idx])+Y*[.154,.098,.104,.175][idx])
 r=random.Random(92021+idx);pick=r.choice;rand=r.uniform
 solids=[]
 def pigment(col,m):return ((col>>16)/255.,((col>>8)&255)/255.,(col&255)/255.,m)
 def b(x,y,z,w,h,d,col,m=0):
  solids.append([x,y+h*.5,z,w,0,0,0,h,0,0,0,d,*pigment(col,m)])
 def beam(a,d,size,col,m=0):
  a=np.array(a);d=np.array(d)
  c=(a+d)*.5;v=d-a
  h=unit(np.cross(v,[0.,0.,1.] if abs(unit(v)[2])<.95 else [0.,1.,0.]))
  f=unit(np.cross(h,v))
  solids.append([*c,*h*size,*v,*f*size,*pigment(col,m)])
 def tree(x,z,size,y=.47):
  b(x,y,z,.28*size,2.75*size,.28*size,0x51383a)
  for j,(w,h) in enumerate([(1.9,1.42),(2.43,1.95),(1.63,2.68),(1.22,3.35)]):
   b(x+.22*(j%2),y+h*size,z,w*size,.91*size,w*size,[0x163337,0x215040,0x3f6752,0x97a568][j])
  for j in range(4):
   b(x+size*rand(-1.1,1.1),y+size*rand(1.5,3.2),z-size*rand(.64,1.25),.74*size,.88*size,.72*size,pick([0x284654,0x7a8048,0x3f7252]))
 def lamp(x,z,h=3.4):
  b(x,.51,z,.09,h,.09,0x252739)
  b(x,h+.4,z,.36,.49,.36,0xffca78,1);b(x,h+.89,z,.41,.11,.41,0x263349)
 def tower(x,z,w,h,c,lit=0xffd78c,mat=2):
  b(x,.36,z,w,h,w*.91,c,mat)
  for j in [-.48,.48]:
   b(x+j*w,.41,z-w*.459,w*.056,h+.39,.47,0x34445c)
   if lit:b(x+j*w,.71,z-w*.46-.25,.16,h,.17,lit,1)
  for j in range(1,int(h*.25)):b(x,j*4,z,w+.3,.34,w*.91+.21,0x302e42)
  b(x,h+.31,z,w+.39,.38,w*.95,lit or c,1 if lit else 0)
  b(x,h+.7,z,w*.83,1.93,w*.79,0x323442)
  b(x+w*.28,h+2.6,z,.18,.25,.18,0xff2715,1)
 def sailboat(x,z,s):
  for j,(y,w,col)in enumerate([(-.51,6.7,0x293b59),(-.16,7.7,0xf2f5e3),(.27,6.9,0x337ba5),(.72,3.7,0xd8dbf4)]):
   b(x,y*s,z,w*s,.47*s,2.28*s,col)
  b(x,.81*s,z-1.13*s,2.91*s,.3*s,.26*s,0xffc791,1)
  b(x+.44*s,1.07*s,z,.115*s,6.69*s,.14*s,0x7c6c6a)
  for j in range(8):b(x+(.68+.135*j)*s,(6.8-.63*j)*s,z,(.33+.27*j)*s,.68*s,.11*s,0xffcfb3 if j%3 else 0xff8581)
 # Volumetric cloud shelves and distant mountains.
 for j in range(43):
  z=rand(271.,385.);x=rand(-.51,.51)*z;y=rand(.06,.33)*z
  for l in range(4):
   b(x+rand(-8.,8.),y+l*2,z+l,rand(19,55),2.16,10.,([0xf6aa71,0xdc6a64,0xd66464,0xb04566],[0xffb18f,0xeb8081,0xd0677d,0xb8557c],[0xf69085,0xc75f75,0x8a4a6b,0x734078],[0xa55a79,0x7d4d79,0x563765,0x4c3262])[idx][l],5)
 for k in range(2):
  for j in range(-63,64):
   y=16+9*sin(j*.161+idx+3*k)+3*cos(j*.31)+rand(0.,3.4)
   z=302-k*71+rand(-8.,8.)
   b(j*3.1,-.56,z,3.18,y,18.,([0x95537b,0x623f70] if idx<2 else [0x42476c,0x373357])[k],5)
 # City at the far bank.
 for j in range(-34,35):
  x=j*5.61;z=rand(173,232);h=r.randint(5,[22,11,22,39][idx])
  if idx==1 and x<8:continue
  tower(x,z,rand(4.,9.),h,pick([0x193052,0x464261,0x485572,0x323759]),None,pick([2,3]))
 for k in range(2):
  z=135-k*42.
  b(0,-.57,z+17,181,1.28,32.,0x55475b,4)
  b(0,.71,z+17,181,.23,32.4,0xa87d76)
  b(0,.58,z+.85,181,.133,.49,0xffb55a if idx<2 else 0x57befb,1)
  for i in range(-48,49):
   b(i*1.77,-.47,z+.91,.25,1.36,.44,0x2e3445)
   if i%3==0 and k:lamp(i*1.77,z+1.4)
   if r.random()<.62:tree(i*1.77,z+rand(4.,7.),rand(.63,1.24),.9)
 if idx==0:
  # Kaohsiung. Tall skyline with the split stem of 85 Sky Tower.
  z=194;x=left(z,.24)
  for sign in (-1,1):
   tower(x+sign*4.84,z,6.32,21.,0x163852,0xfcaf62,3)
   b(x+sign*3.22,17,z-3.54,1.15,6.7,.77,0x252c43)
  b(x,15.6,z,6.27,21.4,5.74,0x173355,3)
  for k in (-1,1):b(x+k*2.99,15.7,z-2.91,.24,21.33,.23,0xf49144,1)
  for l in range(6):b(x,16.2+4*l,z,6.44,.33,5.92,0x21334e)
  b(x,37,z,1.81,4.1,2.23,0x43465a);b(x,41,z,.38,5.63,.38,0xff9952,1)
  # Orange lattice crane at the wharf, counterweight and suspended hook.
  X0=left(108,.092)
  for x,z,h in [(X0,108,17.),(5.8,114,12.),(29.,119,14.)]:
   orange=0xe96228; navy=0x513344;yellow=0xffc372
   for j in (-1,1):
    b(x+2.46*j,.83,z,1.72,1.45,3.1,navy)
    beam((x+2.46*j,2,z),(x+j,8,z),.78,orange)
   b(x,7.45,z,7.3,1.19,5.12,orange)
   b(x+1.,8.64,z,3.3,2.72,3.85,0xba4623);b(x-.56,8.84,z-2.05,2.87,1.97,2.28,0xff9942)
   b(x-.63,9.31,z-3.25,2.39,1.06,.14,0xffd377,1)
   for j in range(10):
    for a in (-1,1):b(x+a*.82,8.6+j*.962,z,.19,.991,.62,orange)
    beam((x-(-1)**j*.82,8.6+j*.962,z),(x+(-1)**j*.82,8.6+(j+1)*.962,z),.19,orange)
   for j in range(15):
    for a in (-.61,.61):
     beam((x-3.+j,11+a+.64*j,z),(x-2.+j,11+a+.64*(j+1),z),.23,orange)
    beam((x-3.+j,11+.61*(-1)**j+.64*j,z),(x-2.+j,11-.61*(-1)**j+.64*(j+1),z),.13,yellow)
   beam((x,18.1,z),(x+11.7,21.2,z),.068,navy)
   b(x+11.76,8.4,z,.081,12.23,.081,navy);b(x+11.76,8.12,z,.76,.64,.65,0xffae39,1)
   b(x,18.32,z,.46,.46,.46,0xff8a2c,1)
  for n in range(-6,8):
   x=n*11;z=88.
   b(x,.04,z,10.89,4.5,9.6,0xb55841,4)
   for l in range(6):b(x,4.54+.36*l,z,11.1-1.7*l,.36,10.1,0x553849)
   for j in (-1,0,1):
    b(x+j*3.2,1.2,z-4.83,2.45,2.6,.25,0x3b3338)
    for m in (-.7,0,.7):b(x+j*3.2+m,1.9,z-5.,.57,1.56,.15,0xffad58,1)
  b(0,-.57,88,165,1.21,13.6,0x6a4f52,4)
  for i in range(-20,21):
   if i%2==0:tree(i*3.,81.7,1.09)
   lamp(i*3.,81.,3.)
 elif idx==1:
  # White sail and fan cables. Tamsui Lovers' Bridge and small moorings.
  x=left(115,.113);z=115.
  b(x,2.75,z,96,.77,3.74,0xd6b7c8)
  b(x,3.41,z-1.91,96,.18,.18,0xff8783,1)
  for j in range(-24,25):
   b(x+j*2,3.42,z-1.87,.138,1.2,.17,0xead9d5)
   if j%5==0:b(x+j*2,-.56,z,1.32,3.5,3.6,0x827999)
  b(x,4.55,z-1.82,96,.122,.16,0xffca7d,1)
  for side in (-1,1):
   beam((x+1.,.51,z+side*2.6),(x-3.16,22.5,z+side*.33),.69,0xebe4f2)
   beam((x+1.3,.51,z+side*2.6),(x-2.96,22.5,z+side*.33),.19,0xff9b95,1)
   for j in range(13):
    beam((x-3.+.14*j,22.3-.44*j,z+side*.48),(x+side*(25.-1.82*j),3.42,z+side*1.55),.085,0xffdac5,1)
  for j in range(-7,8):sailboat(j*8.+2,rand(63.,81.),rand(.62,.97))
 elif idx==2:
  # Miramar. Forty-eight gondolas, cross-spokes and rim lights.
  x=left(143,.139);z=143.;y=15.7
  indigo=0x303563; aqua=0x4cfff4
  b(x,0,z,29.,6.2,15.,0x3d516a,3)
  for j in range(4):
   b(x,1.51*j,z,29.52,.21,15.5,0x697491)
  b(x,6.24,z,29.68,.32,15.6,aqua,1)
  for a in (-1,1):
   for m in (-1,1):beam((x+m*4.35,6.39,z+a*1.65),(x,y,z+a*1.59),.52,0x9694b9)
  b(x,y-.66,z,1.66,1.61,4.1,0xffd859,1)
  def wheel(n,rad,off=0):return (x+cos(n*pi/24.)*rad,y+sin(n*pi/24.)*rad,z+off)
  for j in range(48):
   col=[aqua,0x71cfff,0x548cf7,0x9d8afd,0xe574ce,0xff83af,0xfca259,0xffe76f][j//6]
   for o in [-.69,.69]:
    beam(wheel(j,9.2,o),wheel(j+1,9.2,o),.169,col,1)
    beam(wheel(j,8.43,o),wheel(j+1,8.43,o),.105,col,1)
    beam(wheel(j,9.2,o),wheel(j+1,8.43,o),.079,0x5977bb)
    if j%2==0:beam(wheel(j,8.43,o),wheel(0,0,o),.068,col,1)
   X0,Y0,Z0=wheel(j,9.57,-.43)
   b(X0,Y0-.46,Z0,.81,.86,1.25,0x323c7b)
   b(X0,Y0-.23,Z0-.63,.69,.43,.17,col,1)
   b(X0,Y0+.36,Z0,.94,.14,1.46,0xefe1bf)
  for j in range(12):
   tower(j*7.-10,rand(104.,127.),6,rand(14.,26.),0x354970,pick([0x226ba4,0x9bcfda]),3)
 else:
  # Banqiao district lights, cut-corner municipal tower and festive civic plaza.
  x=left(161,.156);z=161.
  tower(x,z,11,28,0x364461,0x6ec3ff,3)
  for side in (-1,1):
   b(x+side*4.18,.66,z-6.2,2.29,26.,2.47,0x67738e,2)
   b(x+side*3.17,3.1,z-7.5,.31,21.,.46,0xffbf68,1)
   b(x+side*3.77,25.71,z-6.95,2.73,.67,2.1,0x62cbd5,1)
  b(x,27.81,z-1.,7.,2.74,8.,0xaab0bb)
  b(x,29.66,z-1.,6.79,.33,8.41,0xffce69,1)
  for i in range(-1,2):b(x+i*1.18,30.5,z,.21,1+r.random()*2,.21,0xff6d58,1)
  for a in (-1,1):
   for i in range(6):
    tower(x+a*(12+9.*i),rand(133.,178.),rand(5.,9.),rand(11.,22.),0x293d6c,pick([0xffba56,0xe05e8c,0x35cdd9,0x5269ee]),pick([2,3]))
  # Seasonal light tree, triangular LED fan built with stepped grids.
  x=left(86,.105);z=86.
  for j in range(24):
   w=7.*(1.-j/24.)
   b(x,.48+j*.456,z,w,.52,w,0x173752)
   b(x,.52+j*.456,z,w+.17,.17,w+.17,[0xffc059,0xff6c66,0x41b6fa,0x6fd6f3][j//6],1)
   for a in range(0,round(w*3.)):
    b(x+rand(-.48,.48)*w,.69+j*.456,z-.5*w,.148,.196,.25,0xffefce,1)
  b(x,11.33,z,.31,1.62,.3,0xffec86,1);b(x,11.96,z,1.3,.34,.29,0xffeb77,1)
  for j in range(-25,27):
   xx=j*2.
   if abs(x-xx)>4.1:tree(xx,z+2,rand(.8,1.36))
   lamp(xx,z,3.81)
   for h in range(7):b(xx-1+h*.28,4+.53*(h/3.-1)**2,z,.155,.155,.21,0xffc965,1)
  b(0,-.57,91.,121,1.17,18,0x334665,4)
 data=np.asarray(solids,dtype='f4')
 data[:,:3]=data[:,:3]@B.T+mid
 for k in [3,6,9]:data[:,k:k+3]=data[:,k:k+3]@B.T
 vao=ctx.vertex_array(C,[(ctx.buffer(data),'3f 3f 3f 3f 4f /i','coords','ax','ay','az','mat')])
 return vao,len(solids),sun
