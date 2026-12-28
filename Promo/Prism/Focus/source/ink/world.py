"""Along the water · native cuboids, three independent depth/shadow passes."""
from pathlib import Path
import ctypes as ct,random,functools,os
from math import sin,cos,pi,sqrt,exp,atan2,floor
from camera import compile_so,arr,keys,here,brush,out
import numpy as np
W,H=2304,752
lib=compile_so('world',(here/'sandbox.cpp').read_text())
nums=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS')
lib.build.argtypes=[arr,nums,ct.c_int,ct.c_int]+[ct.c_float]*6+[nums]
lib.sky.argtypes=[arr,nums,ct.c_int,ct.c_float,ct.c_float,ct.c_float]
lib.render.argtypes=[arr,arr,arr,nums,ct.c_float,ct.c_float,ct.c_float,ct.c_int,ct.c_float,ct.c_float]
lib.build.restype=lib.sky.restype=lib.render.restype=None
colorlist=[
 ('0e1638','7e8bb4','fff2c5','243768',426,142,40),
 ('0b1839','76569a','fbb772','1d304b',108,219,42),
 ('0d173a','ea8d9a','ffdaa0','343760',560,264,33),
 ('191334','f58a5c','ffd165','1d2848',185,246,65),
 ('d3ded4','fff3d3','e96139','8eaaa0',547,178,77),
 ('eedaca','fff3d7','e95732','9fafa9',384,189,64),
 ('dfcab7','fff3cf','f27535','bc9c76',457,182,72),
 ('d6d4c4','f5ecd3','dc4123','a3b6a4',438,186,70),
 ('cfdad0','fff1cc','e45439','80a8a3',482,215,73),
 ('d5d8c7','fff0cd','e75b31','7faea2',213,216,98),
 ('68a2ba','f4edd7','fff4c2','459aaf',445,175,55),
 ('e5b79d','ffebc4','ed642f','a48775',433,206,92),
 ('cfaca4','fceac6','e55a33','91857e',486,224,90),
 ('efb674','fbecbe','ff6636','928083',223,280,91)]
@functools.lru_cache(8192)
def rgb(c):return tuple(bytes.fromhex(c))if isinstance(c,str)else c
def tint(c,f):return tuple(min(255,max(0,n*f))for n in rgb(c))
def mix(c,d,t):return tuple(a+(b-a)*t for a,b in zip(rgb(c),rgb(d)))
class Terrain:
 def __init__(self,k):
  self.k=k;self.id=keys.index(k); self.night=self.id<4
  self.r=random.Random(self.id*7909+7)
  self.entries=[];self.counts=[]
  a=colorlist[self.id]
  self.pal=np.array([rgb(v)for v in a[:4]],dtype='f')
  self.sx=a[4];self.sky=np.empty((H,W,3),'u1')
  self.geo=np.empty((3,H,W,4),'u1')
  lib.sky(self.sky,self.pal,self.id,-920 if self.id in (9,13) else self.sx,*a[5:])
  self.layer=0
  self.ground()
  self.resolve(.19,.35 if self.k not in ('qz25t','cr200j') else .16)
  self.main()
  self.resolve(.21,.039)
  self.near()
  self.resolve(.21,.006)
  print(k,self.counts,flush=True)
 def resolve(self,pitch,haze):
  data=np.array(self.entries,dtype='f')
  self.counts.append(len(self.entries))
  self.entries.clear()
  lib.build(self.geo[self.layer],data,len(data),self.layer,pitch,613.,haze,self.night,-.83 if self.k!='25t'else .69,.43 if not self.night else .28,self.pal[1])
  self.layer+=1
 def B(self,x,y,z,w,h,d,c,angle=0,glow=0):
  self.entries.append((x,y,z,w,h,d,sin(angle),cos(angle),*rgb(c),glow))
 def local(self,x,y,z,angle,scale=1):
  cs=cos(angle)*scale;sn=sin(angle)*scale
  def b(i,j,k,w,h,d,c,a=0,g=0):self.B(x+i*cs+k*sn,y+j*scale,z-i*sn+k*cs,w*scale,h*scale,d*scale,c,a+angle,g)
  return b
 def beam(self,b,pt,end,w,col,glow=0):
  x,y,z=pt; a,d,e=end
  dx=a-x;dy=d-y;dz=e-z
  n=max(1,int(max(abs(dx),abs(dy),abs(dz))/w))
  for i in range(n):
   t=(i+.5)/n
   b(x+t*dx,y+t*dy-w*.5,z+t*dz,max(w,abs(dx)/n),max(w,abs(dy)/n),max(w,abs(dz)/n),col,0,glow)
 def tree(self,x,y,z,s=1,palette='pine',a=.35):
  b=self.local(x,y,z,a,s); r=self.r
  col={'pine':'285450','spring':'46795f','maple':'d94924','gold':'d07926','sage':'818457','snow':'377180','night':'1e3344','bamboo':'31554a'}[palette]
  b(0,0,0,6,59,6,'4d3528')
  if palette in ('pine','snow','night'):
   for j,(lo,w) in enumerate(((17,39),(28,32),(39,26),(50,20),(59,12),(68,6))):
    b(0,lo,0,w,9,w,tint(col,.74+.12*j))
    for i in range(5):
     u,v=[r.randrange(-2,3)*w/6 for _ in range(2)]
     b(u,lo+6,v,w*.41,6,w*.41,'e5e4e0'if palette=='snow'else tint(col,r.uniform(.82,1.41)))
    if palette=='snow':b(0,lo+8,0,w*.91,4,w*.91,'fff3ea')
  else:
   for j in range(10):
    i,k=r.randrange(-4,5)*5,r.randrange(-4,5)*5
    h=56-(abs(i)+abs(k))*.38+r.uniform(-8,7)
    if j%3==0:b(i/2,34,k/2,abs(i)+5,5,abs(k)+5,'5c3926')
    b(i,h,k,18,13,18,tint(col,r.uniform(.76,1.18)))
    for _ in range(2):b(i+r.choice([-6,0,6]),h+9,k+r.choice([-6,0,6]),12,10,12,tint(col,r.uniform(.92,1.36)))
 def ground(self):
  k=self.k;B=self.B;r=self.r
  # Folded and terraced relief. Each vertical block is a closed solid;
  # nearer ledges cast hard directional shadows on their neighbours.
  snow=k in ('qz25t','25g','cd18')
  peak= k=='qz25t'
  karst=k in ('cr200j','ss8')
  night=self.night
  for row in range(2):
   n=15 if row==0 else 12
   for i in range(-220,2160,n):
    for j in range(9):
     z=80+row*-238+j*n
     x=i+j*.35*n
     X=x+z*.21
     f=sin(.023*X+.75*row+4.2*self.id)*.56+cos(.041*X+.73*j)+sin(.007*X+self.id*3.2)*1.2
     if peak:
      h=max(580-.96*abs(X-242),478-.89*abs(X-557),514-.65*abs(X-1480),329-.61*abs(X-1080),140)+f*19-171*row
     elif karst:
      if k=='cr200j':
       targets=((-35,500,150),(164,187,62),(402,424,108),(560,325,82),(833,243,210),(1080,417,225),(1720,476,230))
      else:targets=((-174,511,269),(550,386,218),(901,439,217),(1588,264,276))
      h=62+max(0,max(v*sqrt(max(0,1-((X-u)/w)**2))for u,v,w in targets))+.0
      h+=f*14-167*row
     else:h=(197 if k!='cd18'else 257)+(54 if k!='sz11' else 27)*f-72*row
     h=max(8,h*(.15+.85*(j/8)**.79)-(8-j)*3+r.uniform(-11,15));h=max(n,round(h/n)*n)
     c= ('263451' if night else '637677') if row==0 else ('1a243e' if night else '425e55')
     if peak:c=('52718a' if row==0 else '4e6060')
     if k in ('25t','df4d'):c=('966757' if row==0 else '765341')
     if k=='ss8':c=('75555a' if row==0 else '4a494a')
     angle=.31
     B(x,-91,z,n*1.21,h+91,n*1.21,tint(c,r.uniform(.82,1.19)),angle)
     if snow and h>(227 if peak else 213)-f*13-(77 if row else 0):
      B(x,h-(n*1.6),z,n*1.28,n*1.91,n*1.28,tint('fff4e9'if not night else'9dabc0',r.uniform(.92,1.08)),angle)
     elif j<3 and r.random()<.085:
      self.tree(x,h,z,.3 if row else .18,'pine' if not night else 'night')
  if k in ('sz11','gz18','hxd3d','hxd3c','hxd1c','25g','ss9g'):
   for x in range(-118,2170,52):
    h=r.uniform(48,173)*(1.51 if k=='gz18'else .81)
    self.office(x,-38,-372,r.choice([32,40,51]),h+104,.23)
 def office(self,x,y,z,w,h,angle=.24,c='668183'):
  r=self.r;b=self.local(x,y,z,angle)
  if self.night:c=r.choice(['323b58','3d4b6b','555775'])
  b(0,0,0,w,h,w,c)
  b(0,h,0,w*.67,w*.2,w*.67,tint(c,.76))
  for j in range(8,int(h)-7,11):
   b(0,j,0,w+2,4,w+2,tint(c,.65))
   for i in range(-int(w*.4),int(w*.43),8):
    if r.random()<.31:
     tone=r.choice(['ffa368','ffdf96','ace4fc'])if self.night else 'cddfd4'
     b(i,j,-w*.52,4,4,2,tone,0,.77)
 def tower(self,x,y,z,s=1,levels=4):
  b=self.local(x,y,z,.43,s)
  n=self.night
  main='a34729' if not n else '7d3d35'
  roof='284248' if not n else '303651'
  for j in range(levels):
   w=151-j*13;lo=j*62;d=w*.78
   b(0,lo,0,w*1.13,7,d*1.13,'987556')
   b(0,lo+7,0,w,34,d,main)
   b(0,lo+10,0,w+1,20,d+1,'ffb450'if n else 'ffc06d',0,.85)
   for side in (-1,1):
    for i in range(-4,5):b(i*w/8,lo+6,side*d/2,4,35,7,'582e21')
    for i in range(-3,4):b(side*w/2,lo+6,i*d/6,7,35,4,'673221')
    b(0,lo+13,side*d*.56,w*1.13,3,3,'ad4021')
   for t in range(6):
    u=w+46-15*t;v=d+44-13*t
    b(0,lo+38+t*4,0,u,5,v,roof)
    if t==0:b(0,lo+38,0,u+1,3,v+1,'ffc159',0,.86 if n else .27)
    if t%2==0:
     for i in (-1,1):
      for f in (-1,1):
       b(i*(w*.5+20+t),lo+40+t*1.9,f*(d*.5+17+t),14-t,6,14-t,roof)
   b(0,lo+61,0,w*.72,5,d*.62,'d58a36')
  y=levels*62
  for i in range(5):b(0,y+5*i,0,66-12*i,6,41-7*i,roof)
  b(0,y+21,0,5,28,5,'ad712a')
  b(0,y+43,0,9,8,9,'ffbb52',0,.8)

 def airport(self):
  r=self.r;n=self.night; k=self.k
  # Airside terminal. A folded canopy at Chengdu and a sweeping hexagonal
  # skylight pattern at Shenzhen. Tower and fuselage project into the pilot's view.
  b=self.local(345 if n else 284,10,-62,.29 if n else -.22)
  panel='7b8192' if n else 'aac0b8'
  glass='214368' if n else '608181'
  lit='ffcb7d' if n else 'ffe9ac'
  b(440,0,0,1520,94,164,panel)
  b(440,18,-86,1520,67,10,glass)
  for i in range(-315,1195,15):
   b(i,19,-93,3,73,5,panel)
   if r.random()<.72:b(i+7,22,-93,10,r.uniform(6,62),4,lit,0,.81)
  b(440,44,-98,1520,5,10,'577178')
  for j in range(-41,151):
   i=j*8
   m=cos(i*.012)**2
   y=round(22*m+6*cos(i*.037))*2
   if not n:y=13+abs((j+17)%74-37)*1.36
   b(i,90,0,8.2,8+y,194,panel)
   b(i,92+y,-16,8.3,9,227,'cad6d4')
   b(i,92+y,-131,8.4,4,5,'ffe8c6',0,.92)
   for z in range(-114,98,26):
    if (z//26+j)%3!=1:b(i,101+y,z,6,1.1,15,glass)
   if j%6==0:
    b(i,23,-113,6,70+y,6,'b4c4c5')
    self.beam(b,(i,71,-113),(i-22,93+y,-113),5,'ccd8ce')
  x=304 if n else 206
  b=self.local(x,0,-178,.4 if n else -.39)
  h=278 if n else 320
  # The runway is behind the rail line; the tower footing is seated in the apron.
  b(0,0,0,57,22,57,'444b5b')
  b(0,22,0,38,h,38,'b9b6ab')
  for side in (-1,1):
   b(13*side,22,-19,4,h,3,'555564')
   b(7*side,26,-20,3,h-5,4,lit,0,.71)
  for i in range(7):b(0,h+22+i*4,0,42+4*i,4.2,42+4*i,panel)
  b(0,h+51,0,79,6,79,lit,0,.93)
  b(0,h+57,0,72,23,72,'294c68')
  for j in range(-3,4):
   b(j*11,h+59,-37,8,16,2,'7ad0ea',0,.77)
   b(37,h+59,11*j,2,16,8,'e29041',0,.82)
  b(0,h+80,0,87,8,87,panel)
  b(0,h+88,0,64,6,64,lit,0,.82)
  b(0,h+94,0,51,13,51,'56646d')
  b(0,h+107,0,8,22,8,panel)
  b(0,h+129,0,12,7,12,'fc4b30',0,.9)
  jet=self.local(424 if n else 411,309 if n else 421,-7,.29,1.15)
  for i in range(-12,13):
   q=i*5
   jet(q,i*.74,0,5.1,11-max(abs(i)-8,0)*2,17-max(abs(i)-8,0)*3,'fffaf0',0,.86)
   jet(q,i*.74+5,-8,5,3,2,'485a6b')
   if i< -9:jet(q,i*.74+9,0,5.1,9+(-10-i)*6,4,'b63026')
  for i in range(1,13):
   for side in (-1,1):
    jet(-i*1.8,3,side*i*5,23-i,4,5.1,'cbd1cc')
    if i<6:jet(-41-2*i,0,side*i*5,10,4,5.1,'e5c8a2')
  jet(-4,0,-27,21,8,8,'cc4028')
  jet(-22,5,-61,8,6,6,'ed4021',0,1)
 def canton(self):
  B=self.B;r=self.r
  self.office(536,0,105,99,326,.33,'679e9d')
  self.office(677,0,125,90,394,.49,'69818a')
  self.office(1220,0,150,123,333,-.45)
  self.office(1715,0,37,88,420,.2)
  b=self.local(269,2,-54,.0)
  b(0,0,0,122,24,100,'6c857f')
  b(0,23,0,38,387,36,'9d8871',.3)
  for i in range(64):
   p=i/63
   y=21+6*i
   rad=27+88*(p-.6)**2
   tint1=mix('c15745','5c7296',p)
   if i%3==0:
    for j in range(18):
     a=j*pi/9
     b(rad*sin(a),y,rad*cos(a),rad*.4,3,4,tint1,-a)
   for j in range(10):
    for side in (-1,1):
     a=(j/10+side*p*.21)*2*pi
     b(rad*sin(a),y,rad*cos(a),7,7,7,('ca8a5b'if side>0 else'725055'))
  for i in range(6):b(0,407+4*i,0,65-7*i,4.1,65-7*i,'735969',i*.2)
  for i in range(4):b(0,431+16*i,0,12-2*i,16,12-2*i,'773f38')
  b(0,494,0,8,5,8,'e44c28',0,.81)
 def gate(self):
  r=self.r;n=self.night
  base=266 if self.k=='25g'else 306
  b=self.local(base,0,0,.23)
  stone='59617b'if n else '937865'
  for i in range(-25,55):
   x=i*28
   for j in range(10):
    if abs(x)<30 and j<6 or abs(x)<20 and j==6:continue
    b(x,12*j,0,27.6,11.8,100,tint(stone,r.uniform(.82,1.19)))
   b(x,120,0,28.1,9,119,'655851')
   b(x,129,-45,19,15,27,'9d8c7b')
   if n:b(x,144,-45,21,5,29,'d5e6eb')
   if i%4==0:b(x,90,-54,4,14,8,'ffb051',0,.95)
  if n:b(0,110,-53,300,6,9,'ffe8b1',0,.96)
  self.tower(base,127,-4,1.31 if n else 1.22,2 if n else 3)
  for x in (base-382,base+466,base+954,base+1240):
   self.tower(x,126,-.23*(x-base),.8,1)
 def dock(self):
  r=self.r;B=self.B
  for idx in range(31):
   x=idx*63-108
   for j in range(1+r.randrange(4)):
    tone=r.choice(['924b38','2c6379','654674','958587','277584'])
    b=self.local(x,35*j+3,-12,.15)
    b(0,0,0,60,33,41,tone)
    for i in range(-26,29,6):b(i,1,-21,2,31,2,tint(tone,.62))
  for anchor in [348,740,1270,1740]:
   b=self.local(anchor,0,37,-.34,.78 if anchor==348 else .76)
   c='cf6339';amber='ffe575'
   for u in [-64,64]:
    for w in [-58,58]:
     self.beam(b,(u,0,w),(u*.7,250,w),13,c)
     b(u,0,w,24,25,23,'605662')
    b(u*.7,203,0,13,39,142,'a34525')
   b(48,245,0,405,23,62,c)
   b(48,246,-35,405,4,4,amber,0,.9)
   b(-84,269,0,87,49,55,'da8754')
   for x in [-44,34]:
    b(x,267,0,18,144,16,c)
    self.beam(b,(x,398,0),(245 if x>0 else -148,260,0),4,'6c5560')
    self.beam(b,(x,378,-5),(187 if x>0 else -108,260,-5),4,'946154')
    b(x,407,0,21,9,21,'ff583f',0,.96)
   for x in [141,181]:b(x,137,0,3,124,3,'422d2d')
   b(161,130,0,72,34,46,'dd8f31')
 def industry(self):
  r=self.r;B=self.B
  for x,h in [(192,319),(275,393),(355,313),(1350,286),(1456,343)]:
   b=self.local(x,3,100,.4)
   for i in range(14):
    w=54-1.8*i
    b(0,h*i/14,0,w,h/14+1,w,'bc5039'if i%3 else 'c8b49e')
   b(0,h,0,32,5,32,'ff8453',0,.89)
   for j in range(8):
    d=15+3*j
    b(13*j,h+13+j*11,0,d,d,d,'7e7486')
  b=self.local(412,0,-105,.19)
  for i in range(-12,28):
   x=61*i
   b(x,135,0,62,16,90,'703d3d')
   b(x,131,-43,62,4,8,'ffbe62',0,.9)
   b(x,150,-36,4,60,5,'cf633a')
   self.beam(b,(x,150 if i%2 else 210,-36),(x+62,210 if i%2 else 150,-36),5,'ca6048')
   b(x,210,-35,62,6,5,'c38767')
   if i%4==0:b(x,0,0,27,135,83,'8d796d')

 def homestead(self):
  r=self.r
  for x in range(-165,2200,165):
   b=self.local(x,1,34,r.choice([-.42,.31,.18]),r.uniform(.81,1.12))
   c='dcd7be';wood='654437';tile='323837'
   b(0,0,0,156,172,112,c)
   for j in range(13):
    for side in [-1,1]:b(0,170+j*5,side*(66-j*5),187,6,6,tile)
   for v in (10,90):
    for u in (-51,0,51):
     b(u,v,-60,38,48,7,wood)
     b(u,v+3,-65,33,41,4,'c79752',0,.45)
     for i in (-10,0,10):b(u+i,v+2,-68,3,44,3,wood)
    b(0,v+61,-60,176,8,45,tile)
    b(0,v+60,-81,176,6,6,wood)
   for u in (-74,74):b(u,127,-88,11,27,15,'d4431d',0,.75)
  b=self.local(308,0,-113,-.16)
  for j in range(-27,28):
   h=sqrt(max(0,1-(j/27)**2))*100
   b(9*j,h,0,9.3,31,68,'856a4e')
   b(9*j,h+29,0,9.4,7,76,'e2d5b4')
   b(9*j,h+54,-32,9.2,4,6,'8b5a42')
   if j%2==0:b(9*j,h+33,-32,5,27,5,'d4c4a3')
 def bastion(self):
  b=self.local(277,157,0,.44)
  stone='93725e'
  b(0,0,0,164,181,145,stone)
  for j in range(9):
   for i in range(-4,5):
    color=tint(stone,self.r.uniform(.87,1.14))
    b(i*18,j*19,-73,17,18.4,5,color)
    b(81,j*19,i*16,5,18,15,color)
  for i in (-50,0,50):
   b(i,97,-79,22,38,8,'3d3330')
   b(i,132,-79,13,10,8,'3d3330')
  b(0,176,0,178,13,160,'be9567')
  for i in range(-3,4):
   b(25*i,187,-72,15,24,19,'ac875f')
   b(76,187,i*22,18,24,14,'ac875f')
  for i in range(75):
   x=350+22*i
   y=239+66*sin(i*.21)
   self.B(x,0,i*5,24,y,65,'9d836a')
   self.B(x,y,i*5,16,24,36,'bda386')
 def loess(self):
  B=self.B;r=self.r
  b=self.local(255,1,0,.41)
  for j in range(7):
   for i in range(-8,55):
    h=max(40,round(145+j*19+25*sin(.51*i)+14*cos(.7*j+i*.14)+r.uniform(-4,7)))
    b(i*27,0,j*63,27.4,h,66,tint('bb754c',r.uniform(.86,1.22)))
    b(i*27,h,j*63,27.6,7,68,r.choice(['bd8730','cc9041','db9930']))
    if i%4==0 and j%2==0:self.tree(255+i*25+j*25,h,58*j-12*i,.49,'gold')
  for i in (-135,0,135):
   b(i,0,-46,117,146,35,'d29a60')
   b(i,2,-65,62,92,8,'402b29')
   b(i,92,-65,46,15,8,'402b29')
   b(i,107,-65,22,10,8,'402b29')
   b(i,34,-70,43,49,3,'cf915b')
   for u in range(-2,3):b(i+u*8,33,-73,3,53,4,'533526')
   for u in range(3):b(i,40+u*18,-72,46,3,3,'6c3822')
 def hill(self,x,z,w,h,c):
  B=self.B;r=self.r
  for i in range(-w,w+1,25):
   for j in range(-128,135,25):
    a=max(0,1-(i/w)**2-(j/158)**2)
    if not a:continue
    y=max(6,round(h*(a**.44)/12)*12)
    B(x+i,-26,z+j,26,y+26,26,tint(c,r.uniform(.72,1.21)))
    B(x+i,y,z+j,26,5,26,tint('52704d',r.uniform(.76,1.19)))
    if 0<a<.6 and j<0 and r.random()<.29:self.tree(x+i,y,z+j,r.uniform(.41,.85),'pine')
 def main(self):
  r=self.r;B=self.B;k=self.k
  if k=='hxd1c':self.dock()
  if k=='hxd3c':self.industry()
  if k in ('sz11','cd18'):self.airport()
  if k in ('25g','ss9g'):self.gate()
  if k=='gz18':self.canton()
  if k=='25k':self.homestead()
  if k=='25t':self.loess()
  if k=='df4d':
   self.hill(264,0,515,171,'736748');self.bastion()
  if k=='hxd3d':
   self.hill(227,20,330,84,'655b40')
   self.tower(244,84,0,.97,4)
   b=self.local(824,-2,46,-.11)
   for i in range(-9,23):
    b(i*55,90,0,57,22,45,'754332')
    self.beam(b,(i*55,115 if i%2 else 154,-22),(i*55+55,154 if i%2 else 115,-22),5,'83523b')
    b(i*55,156,0,56,5,49,'432e2c')
    if i%4==0:b(i*55,0,0,27,111,53,'675d51')
  if k=='ss8':
   self.hill(485,20,190,148,'5f5347');self.tower(466,142,0,.51,3)
   for x in range(591,1310,135):self.hill(x,50,143,138+89*sin(x*.042),'665747')
  if k=='qz25t':
   for x in range(-137,2220,15):
    h=r.uniform(8,56)+31*sin(x*.04)
    B(x,0,112,18,max(4,h),138,tint('79664e',r.uniform(.8,1.23)),.21)
   for x in [148,464,891,1118]:
    b=self.local(x,1,3,.32)
    b(0,-30,0,9,171,9,'533e2e')
    for j,c in enumerate(['f2d66c','ae3e24','325a77','e9edda','356456']):
     b(16,120-16*j,0,37,13,6,c)
  if k=='cr200j':
   self.hill(-40,0,164,266,'3f5850')
   self.hill(595,0,186,191,'4b6355')
   self.hill(1665,35,378,215,'334e45')
   for x in range(80,1880,26):
    if r.random()<.59:self.tree(x,3,87,r.uniform(.32,.89),'sage')
   b=self.local(267,-7,-75,-.32,.89)
   b(0,0,0,195,17,43,'382d25')
   for x in (-34,34):b(x,17,0,7,52,8,'503021')
   for j in range(7):b(0,56+j*4,0,121-j*6,5,68-8*j,'4c4430')
   b(-64,19,0,2,112,2,'3e3727')
   b(-77,87,0,26,33,5,'d6452a')
  # Stone embankment ties far buildings into the water plane.
  B(956,-14,0,2330,31,108,'4c5560'if self.night else '696457')
  for i in range(-7,72):
   x=i*32
   B(x,15,-47,31,8,24,tint('847c63',r.uniform(.79,1.22)))
   if self.night:B(x,15,-60,23,4,3,'ffb673',0,.94)
 def near(self):
  k=self.k;r=self.r;B=self.B
  # independent foreground banks, trees, poles and lanterns
  if self.night or k in ('gz18','cd18'):
   for x in range(-260,2270,159):
    if k=='sz11' and 200<x<510:continue
    b=self.local(x,-4,0,.22)
    b(0,0,0,8,82,8,'334351')
    b(0,81,0,30,6,14,'4e5b65')
    b(0,77,-1,23,6,11,'fff6c0',0,.91)
    b(0,0,0,19,18,19,'525359')
   for i in range(-7,68):B(i*36,0,-11,35.2,14,27,'43505a')
   B(970,16,-7,2400,4,8,'ffcc76' if self.night else 'b8a784',0,.6)
  palette={'25g':'snow','25k':'maple','df4d':'gold','hxd3d':'maple','cd18':'spring','ss9g':'gold','25t':'sage','gz18':'spring','sz11':'night'}
  if k!='qz25t':
   for i in range(-245,2200,34):
    if (100<i<440) or r.random()>.45:continue
    size=r.uniform(.56,1.54)
    if i<100 and k in ('ss8','hxd3d','25k','df4d'):size*=2.28
    self.tree(i,0,34,size,palette.get(k,'pine'if not self.night else 'night'))
  if k=='25k':
   for x,h in [(87,2.55),(112,1.96),(387,1.48)]:
    self.tree(x,5,18,h,'maple')
  if k=='qz25t':
   for j in range(-5,106):
    y=143-106*(j/39.)+8*sin(j*.55)
    if y<0:break
    c=['a93f2c','eab141','f9edc4','276b5f','345985'][j%5]
    B(38+j*14,y,-212,14,22,3,c,.47)
    B(38+j*14,y+23,-212,16,2,2,'472b26')
   B(31,-21,-212,8,194,8,'483229')
  B(957,-18,0,2420,24,28,'41362a' if not self.night else '243445')
 def render(self,output,phase,speed,t,sunset):
  lib.render(output,self.sky,self.geo,self.pal,phase,speed,t,self.id,sunset,self.sx)
cached=functools.lru_cache(2)(Terrain)
frame=np.empty((1080,1920,3),'u1')
def render_scene(key,phase,speed,t,sunset):
 cached(key).render(frame,phase,speed,t,sunset)
 return frame
