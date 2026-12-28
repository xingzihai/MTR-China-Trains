"""Architectural set. Geometry and lights are local to each station."""
import numpy as np
from math import *
import random
WARM=0xE2A14F
WHITE=0xFBE0A9
INK=0x0D1733
BROWN=0x532C2B
CYAN=0x6CADDA
GOLD=0xA76636
TEAL=0x183F5A
def rgb(c):
 return ((c>>16)/255.,((c>>8)&255)/255.,(c&255)/255.)
class Stage:
 def __init__(self,idx,anchor):
  self.rng=random.Random(138+idx)
  self.anchor=anchor
  self.layers=[]
  self.q=[];self.colors=[]
  self.depth=0
 def flush(self):
  if not self.q:return
  q=np.asarray(self.q,dtype='f')
  N=len(q);a=np.empty((N,4,10),'f')
  a[:,:,3:6]=q
  a[:,:,:3]=q@self.R.T+self.refpoint
  a[:,:,6:]=np.asarray(self.colors,dtype='f')[:,None]
  self.layers.append(a[:,[0,1,2,0,2,3]].reshape(-1,10))
  self.q.clear(); self.colors.clear()
 def layer(self,x,depth,yaw=0,scale=1.):
  self.flush()
  self.R,self.refpoint=self.anchor(x,depth,yaw)
  self.R=self.R.astype('f')*scale
  self.depth=depth
 def face(self,a,b,c,d,col,m=0,g=1.):
  self.q.append((a,b,c,d))
  r,g0,b=rgb(col)
  self.colors.append((r*g,g0*g,b*g,m))
 def rect(self,l,b,r,t,z,c,m=0):
  self.face((l,b,z),(r,b,z),(r,t,z),(l,t,z),c,m)
 def box(self,x,y,z,w,h,d,col,m=0):
  l=x-w*.5;r=x+w*.5;t=y+h;b=y;f=z-d*.5;g=z+d*.5
  self.rect(l,b,r,t,f,col,m)
  self.face((l,b,g),(l,b,f),(l,t,f),(l,t,g),col,m,.68)
  self.face((r,b,g),(r,b,f),(r,t,f),(r,t,g),col,m,.78)
  self.face((l,t,f),(r,t,f),(r,t,g),(l,t,g),col,m,1.22)
  if y>.056:self.face((l,b,f),(r,b,f),(r,b,g),(l,b,g),col,m,.52)
 def rod(self,a,b,w,col,m=0):
  x,y,z=a;u,v,k=b
  up=hypot(u-x,v-y)+.00001
  dx=-(v-y)*w/(2*up);dy=(u-x)*w/(2*up)
  self.face((x-dx,y-dy,z),(u-dx,v-dy,k),(u+dx,v+dy,k),(x+dx,y+dy,z),col,m)
 def finish(self):
  self.flush()
  return np.concatenate(self.layers)
# City blocks and shoreline
def waterfront(s,left,right,z=0,step=3,fest=False):
 r=s.rng
 s.box((left+right)*.5,0,z+.8,right-left,.79,1.6,0x1E2541,4)
 s.rect(left,.69,right,.79,z-.04,0x8D7565)
 for j in range(left,right,step):
  s.box(j,.74,z+.05,.09,1.13,.09,0x313547)
  s.box(j,1.84,z,.325,.11,.13,WHITE,7)
  s.rect(j-.16,.27,j+.16,.42,z-.05,WARM,7)
  if fest:
   s.rect(j-.17,1.25,j+.17,1.63,z-.12,0xC84F28,7)
  if r.random()<.85:
   h=r.uniform(1.65,3.38)
   x=j+1.15
   s.box(x,.72,z+.38,.22,h*.47,.29,0x43312F,5)
   for k in range(8):
    w=r.uniform(.48,1.09);p=(k%3-1)*.6
    y=.89+h*.41+r.random()*.68+h*(.12 if k%3==1 else .04)
    s.box(x+p,y,z+.51+r.random()*.55,w,w*1.16,w,r.choice((0x0E293A,0x153342,0x1A453C,0x173941,0x1C3B52)),5)
def skyline(s,i):
 r=s.rng
 for k in range(2):
  d=351-k*83
  s.layer(741,d,(-8,10)[k],1.1)
  x=-290
  while x<360:
   w=r.randrange(8,20)
   h=r.randrange(9,40) if k==0 else r.randrange(6,26)
   if i in (2,5,7):h*=.26
   if i==4:h*=1.36
   h=max(1,h)
   j=r.randrange(-14,15);c=r.choice((0x0E1630,0x173156,0x19274A,0x193055,0x1D3352))
   s.box(x,0,j,w,h,6,c,r.choice((1,2,2,2)))
   if r.random()<.48:
    s.box(x,h,j,w*.64,r.randrange(1,4),5.6,c,5)
   tint=r.choice((0x4283B0,0x284179,0xD28555,0x5F67B3,0xC25359))
   s.rect(x-w*.48,h-.22,x+w*.48,h,j-3.07,tint,7)
   x+=w+r.uniform(.03,3.3)
def urban(s,i):
 r=s.rng
 s.layer(480,214,-11,1.0)
 x=-135
 while x<255:
  w=r.choice([3.8,5.1,6.9,8.7])
  h=r.randint(6,23)
  if x>15:h+=r.randrange(0,22)
  z=r.uniform(-13,16)
  c=r.choice((0x1B3357,0x202D49,0x152A4C,0x22325F))
  accent=r.choice((0xD8AE69,0x7B94B5,0x467EB4,0x604DB5))
  s.box(x,0,z,w,h,w*.71,c,r.choice((1,2,1)))
  bar=z-w*.355-.04
  s.rect(x-w*.49,h-.19,x+w*.49,h,bar,accent,7)
  if r.random()>.3:
   s.rect(x-w*.47,0,x-w*.45,h,bar,accent,7)
   s.box(x,h,z,w*.61,1.1,w*.58,INK,4)
   s.box(x+.3,h+1.1,z,.09,1.34,.09,0x723633)
   s.box(x+.3,h+2.44,z,.145,.21,.145,0xEF4032,7)
  x+=w+r.uniform(.05,2.33)
# Suzhou · Gate of the Orient. Each curved tower is built from
# cantilever floor plates, curving inward over the core of the portal.
def suzhou(s):
 urban(s,0)
 s.layer(244,175,10,1.)
 s.box(0,0,0,65,2.1,12,0x333963,1)
 for r in range(14):
  x=(r-6)*4
  s.box(x,2.,-3,3.83,1+.74*sin(r*1.6),4,0x836348,1)
 for r in range(70):
  t=r/69;y=2+r*.466
  outside=10.25-1.35*t+.56*cos(t*7)
  inside=3.85-.59*t-4.1*max(0,(t-.34)/.55)**3
  inner=max(.002,inside)
  w=outside-inner
  for sign in (-1,1):
   a=sign*(outside+inner)*.5
   z=-4+.55*sin(t*6)-.27*t
   s.box(a,y,z+3.86,w,.467,7.7,0x173555,2)
   left=a-.5*w;right=a+.5*w
   s.rect(left,y+.03,right,y+.093,z-.016,0x4978A0)
   s.rect(left,y+.316,right,y+.34,z-.017,0x233E5C)
   ex=outside*sign
   s.rect(ex-.072,y,ex+.072,y+.47,z-.048,0x8EB4CB,7)
   if inside>0:
    tint=0xD79F5B if t<.68 else WHITE
    s.rect(sign*inner-.115,y,sign*inner+.115,y+.466,z-.07,tint,7)
    s.rect(sign*inner-.18,y+.17,sign*inner+.18,y+.27,z-.078,WHITE,7)
   else:
    s.rect(-2.2,y+.11,2.2,y+.24,z-.072,0xC09E6C,7)
   if r==69:s.rect(left,y+.37,right,y+.49,z-.07,WHITE,7)
 for sign in (-1,1):
  for x in [4.14,4.93,5.78,6.51,7.4,8.29]:
   s.box(x*sign,2.2,-4.91,.053,32,.058,0x436990)
 for a in range(5):
  w=2.85-.23*a
  s.box(0,31.7+a*.38,-5.2,2*w,.12,.42,WARM,7)
 waterfront(s,-66,70,-8)
def color(a,b,t):
 t=min(1,max(0,t))
 c=np.array(rgb(a))*(1-t)+np.array(rgb(b))*t
 return sum(round(q*255)<<p for q,p in zip(c,(16,8,0)))
# Guangzhou · twisted ribs and elliptical floor rings.
def tower(s):
 urban(s,1)
 s.layer(221,175,-12)
 pal=[0xFDA957,0xFF736B,0xE8418B,0x9857D0,0x4173D7,0x52BFDA]
 def tone(t):
  k=min(len(pal)-2,int(t*5))
  return color(pal[k],pal[k+1],5*t-k)
 def pt(t,n):
  a=n*pi/10+2.66*t
  radius=1.01+2.02*(1.83*t-1.)**2
  return (.21+cos(a)*radius,2.5+t*29.7,radius*.83*sin(a))
 for n in range(20):
  for r in range(35):
   t=r/35;q=(r+1)/35
   p=pt(t,n);v=pt(q,n)
   s.rod(p,v,.125,color(tone(t),0xFFFFFF,.16*(n%3)),7)
   s.rod(p,pt(t,n+1),.077,tone(t),7)
   if r%2==0:s.rod(p,pt(q,n+1),.055,color(tone(t),INK,.45),7)
 for l in range(36):
  t=l/36
  s.box(0,2.5+29.7*t,0,1.09,.82,.91,color(tone(t),INK,.65),0)
 s.box(.18,31.72,0,3.96,.52,2.7,0xA56088)
 s.box(.18,32.24,0,2.19,.21,1.9,WHITE,7)
 for r in range(12):
  w=.65-.042*r
  s.box(.18,32.45+r*.522,0,w,.524,w,[WHITE,0x4265B8,0x4287BB,0x368FAB][r%4],7)
 s.box(.18,38.72,0,.16,.16,.16,0xFF5742,7)
 for j in range(7):s.box(-.2,1+j*.2,0,15-j*.86,.19,4,0x81645B,4)
 waterfront(s,-68,72,-5)
# A stepped profile of alternating bargeboards, tile rows and illuminated
# rafters. The finials rise in blocks along both sides of the roof.
def roof(s,x,y,z,width,depth,h,glaze=0x1A2B43):
 n=8
 for j in range(n):
  w=width*(1-.53*j/n);u=j/n
  a=y+h*u;b=y+h*(j+1)/n
  c=glaze if j%2==0 else 0x243653
  s.box(x,a,z,w,b-a,depth*(1-u*.75),c,5)
  if j==0:
   s.box(x,a-.21,z,w*.95,.18,depth*.935,0x552F2B,4)
   s.box(x,a-.065,z,w,.09,depth+.15,0xD08D38,7)
   for sign in (-1,1):
    for r in range(4):
     dx=x+(w*.46+r*.21)*sign
     s.box(dx,a+r*.12,z,.28,.18,depth+.17,0xD29A4D,7)
     s.box(dx,a+.16+r*.12,z,.28,.31,depth,glaze,4)
  if j==n-1:
   s.box(x,b,z,width*.64,.21,depth*.22,0x3A3649)
   s.box(x,b+.2,z,width*.61,.08,depth*.24,WARM,7)
 for i in range(max(4,int(width/.5))):
  a=(i/max(4,int(width/.5))-.48)*width
  s.box(x+a,y-.16,z-depth*.5,.079,.13,.13,0xFAC477,7)
def hall(s,x,y,z,w,d,h,m=0):
 s.box(x,y,z,w,h,d,BROWN,4)
 n=max(3,int(w/1.24))
 for j in range(n):
  a=x+((j+.5)/n-.5)*w
  if m==1 or s.rng.random()>.19:
   s.rect(a-w*.388/n,y+.28,a+w*.388/n,y+h-.36,z-d*.5-.035,s.rng.choice((0xBB6824,0xDE8335,0xE29438,0xC96D19,0xFAA93F)),7)
   s.box(a,y+.28,z-d*.5-.06,.082,h-.55,.1,0x673422)
   s.rect(a-w*.41/n,y+h*.63,a+w*.41/n,y+h*.63+.065,z-d*.5-.058,0x653020)
  s.box(a-.5*w/n,y,z-d*.5-.1,.152,h,.21,0x793920)
 s.box(x,y,z-d*.5-.24,w*1.13,.22,.58,0x583830,4)
 s.box(x,y+.2,z-d*.5-.53,w*1.13,.088,.09,WARM,7)
 for j in (-.42,.42):
  u=x+j*w
  s.box(u,y+h-.77,z-d*.5-.32,.32,.5,.38,0xE83D17,7)
  s.box(u,y+h-.91,z-d*.5-.32,.067,.11,.071,WARM,7)
def revised_ridges(s,j=0):
 # Mountain skyline in three depth planes. Square strata carry different
 # amounts of reflected skylight. The nearer bank has spruce trees.
 for k in range(3):
  s.layer(730,303-44*k,k*9-11,1.0)
  r=s.rng
  for a in range(-240,235,2):
   h=43-8*k+13*sin(a*.048+1.76*k+j)+8*sin(.087*a+.1*k)+2.24*sin(.24*a)+r.random()*1.6
   if j==1:h*=.98
   elif j==2:h*=.52
   z=sin(a*.13)*3
   a0=[0x2C4266,0x203359,0x132342][k]
   hh=max(1.,round(h))
   s.box(a,.02,z,2.02,hh,7.2,a0,5)
   if j==1:
    s.box(a,hh-.32,z-3.66,2.0,.55,.52,0x635665)
    for level in range(1,5):
     y=hh*.16*level
     u=a*.21+level
     val=round(y+2*sin(u))
     if val<.6:continue
     d=z-level*.61
     t=0x192B47 if level%2==0 else 0x202C4A
     if k==1:t=0x29364E
     s.box(a,0,d,2.01,val,6.9,t,5)
     if cos(u)+sin(3*u)>.003:s.box(a,val-.3,d-3.5,2,.28,.34,0x4F4261)
   if k>0 and r.random()<.68:
    y=hh;w=r.uniform(.77,2.42)
    s.box(a,y,z,.16,w,.19,0x242A3A,5)
    for n in range(3):
     d=w*(.86-.28*n)
     s.box(a,y+w*(.18+.47*n),z,d,w*.54,d,0x0C1F36 if k==2 else 0x18304B,5)
def fenghuang(s):
 revised_ridges(s)
 s.layer(280,166,-9)
 # Cascading timber housing on the bank above the river.
 for n,x in enumerate(range(-59,124,8)):
  r=s.rng
  level=11.2+3*sin(n*.62)+r.random()*6
  s.box(x,0,2,8.24,level,8,0x293446,4)
  s.box(x,level-.74,-2.1,8,.62,.29,0x332934)
  if n%5==0:
   s.box(x,level,-.1,.53,2.76,.55,BROWN)
   for a in range(8):
    z=r.uniform(-2,1);u=x+r.uniform(-1.3,1.3)
    s.box(u,level+1+r.uniform(0,2),z,1.4,1.4,1.4,0x153448,5)
   continue
  hall(s,x,level,1.,7.2,4.3,2.1)
  if n%2==1:
   level+=2.08;hall(s,x,level,1.,7.2,4.3,2.1)
  roof(s,x,level+2.2,1.,8.4,6.1,1.8)
 s.layer(262,137,-4)
 r=s.rng
 for x in range(-74,126,9):
  n=r.choice((2,3,4))
  z=r.uniform(2.,4.)
  for a in range(5):s.box(x-3+a*1.6,0,z-2.5,.27,2.37,.32,0x583624)
  for j in range(n):hall(s,x,2.3+j*2.47,z,8.63,5.33,2.5)
  roof(s,x,2.3+n*2.47,z,10,6.8,1.56)
  if x%4==1:
   z+=6
   s.box(x-2,0,z,10.91,13,5.9,0x3A3037,4)
   hall(s,x-2,13,z,11,6,3)
   roof(s,x-2,16,z,12,7.4,2)
 s.layer(257,116,7)
 s.box(0,0,1,6.8,1.8,5.5,0x45435C,4)
 for j in range(7):
  w=4.28-j*.315
  y=1.75+j*2.89
  hall(s,0,y,.3,w,w,1.98,1)
  roof(s,0,y+2,.3,w*1.39,w*1.35,.88)
 s.box(.01,22,0,.142,1.44,.14,WARM,7)
 s.box(.01,23.4,0,.29,.26,.26,WHITE,7)
# Modern concourse. Spatial arch ribs rise toward the tips of the roof.
def jinan(s):
 urban(s,3)
 s.layer(230,142,8)
 s.box(0,0,2,80,2.4,11,0x34415C,4)
 s.box(0,2.35,4,43.7,15,10,0xA06F47,1)
 for n in range(-21,22):
  x=n*1.04
  h=16.8+6.8*(abs(x)/22)**2
  s.box(x,2.4,-1.26,.105,h-2.4,.14,0x63777B,4)
  if n%5==0:
   s.box(x,2.4,-3.8,.51,h-.86,.75,0x847D72,4)
   for e in (-1,1):
    s.rod((x,h*.51,-4.46),(x+e*2.32,h-.4,-4.46),.41,0xCEA06C,7)
 for y in range(3,17,2):s.box(0,y,-1.29,43.7,.16,.235,0x695557)
 for e in (-1,1):
  for n in range(52):
   x=(n+.5)*.455*e
   y=16.48+7.47*(abs(x)/23.36)**2
   s.box(x,y,-.2,.48,1.53,12,0x566782,4)
   s.box(x,y+.21,-6.29,.48,.66,.15,0xFFD597,7)
   s.box(x,y+1.44,-6.33,.48,.16,.17,0x88CAE1,7)
   if n%3==0:s.box(x,y-.32,-2,.14,.6,8.55,0xAA805F)
 for a in range(11):
  s.box(a*2.05-10.25,2.4,-4.6,1.86,3.12,.18,0x356691,2)
 s.box(0,5.36,-4.8,24,.62,2.,0xECB366,7)
 waterfront(s,-96,120,-8,5)
def chongqing(s):
 r=s.rng
 for j in range(3):
  s.layer(260,264-j*55,10-j*9)
  for x in range(-122,222,11):
   h=max(1,17-j*8+11*cos(.058*x+j*.7))
   z=r.uniform(0.,9.)
   s.box(x,0,z,11.1,h,18,0x193449,5)
   s.box(x,h-.45,z-8.9,11.1,.44,.75,0xD38133,7)
   for u in (-2.7,2.7):
    w=4.9+(.6 if u<0 else 0.)
    dy=r.uniform(8,23)+(2-j)*3
    c=r.choice([0x142740,0x1C2C52,0x2E3046])
    s.box(x+u,h,z-4,w,dy,5,c,r.choice([1,1,2]))
    s.box(x+u,h+dy,z-4,w*.8,.83,4,c,5)
    s.box(x+u,h+dy-.125,z-6.66,w,.17,.23,0xCE884C,7)
    if r.random()>.6:s.rect(x+u+w*.44,h,x+u+w*.48,h+dy,z-6.58,0x7DA5BD,7)
 s.layer(296,85,-13)
 for x in range(-54,117,17):
  s.box(x,0,0,1.7,4.37,2.04,0x5A5A62,4)
  s.box(x,3.72,0,2.27,.58,2.28,0x777678,4)
  s.box(x,4.32,0,17.05,.38,2.56,0x823636,4)
  s.rect(x-8.5,4.52,x+8.5,4.65,-1.34,0xFF8F3C,7)
  s.box(x,6.66,0,17.05,.34,2.56,0x99573D,4)
  s.rect(x-8.5,6.88,x+8.5,6.995,-1.34,0xFBA943,7)
  for k in range(-4,4):
   y=4.68 if k%2==0 else 6.6
   for j in (-1.04,1.04):
    s.rod((x+k*2.125,y,j),(x+(k+1)*2.125,11.28-y,j),.118,0xD25A2E,7)
  s.box(x,7,-.64,.053,1.03,.06,0xA2A0AC)
  s.box(x,8,-.64,.25,.09,.08,WHITE,7)
def freight(s):
 revised_ridges(s,1)
 s.layer(220,128,10)
 for x in range(-75,98,6):
  s.box(x,0,1.,5.56,5.6,4.8,0x39465B,1)
  s.box(x,5.55,1,5.71,.18,5.1,0x546177)
  if x%12==-3%12:
   s.box(x,5.65,.12,2.14,5.74,1.72,0x536276,5)
   s.box(x,10.84,.12,2.36,.33,2.17,0xC06944,7)
   s.box(x,11.34,.12,2.25,.24,2.17,0x6E463C)
   for u in (-1,1):
    s.box(x+u*1.12,5.62,-.61,.135,5.91,.105,0x9E7262,4)
  for u in (-2.11,2.41):s.box(x+u,5.62,-.73,.25,.24,.24,WARM,7)
 s.layer(224,98,-4)
 r=s.rng
 for x in range(-82,151,5):
  h=r.uniform(2.1,3.4)
  s.box(x,0,3,4.83,h,4,0x213959,1)
  s.box(x,h,3,4.96,.26,4.25,0x724754)
  if x%3==0:
   s.box(x,h,3,.24,2,.24,0x533745)
   s.box(x,h+2,3,.21,.12,.14,WARM,7)
 for z in (-1.74,1.74):
  for e in (-1,1):
   s.rod((e*1.89,0,z),(e*.412,16.44,z),.197,0x58637C)
   for i in range(12):
    x=1.89-1.476*i/12;y=16.44*i/12
    s.rod((x*e,y,z),(-e*(x-.123),y+1.37,z),.082,0x776E71)
  for h in (11.6,13.7,15.8):
   s.box(0,h,z,6,.13,.18,0x4B5261)
   for e in (-1,1):
    s.rod((e*2.99,h,z),(0,h+.83,z),.135,0x79768A)
    s.box(e*2.62,h-.55,z,.118,.55,.12,0xAEBDA9,5)
    for side in (-1,1):
     for i in range(34):
      def pt(q):return (e*2.62+q*side,h-.6-2.1*sin(q*pi/34),z+q*side*.21)
      s.rod(pt(i),pt(i+1),.047,0x222840)
  s.box(0,16.42,z,.27,.19,.26,0xFF5720,7)
 s.rod((-26,1,-4),(-6,6.03,-4),.56,0x774343)
 s.rod((-26,1.33,-4),(-6,6.35,-4),.093,WARM,7)
 s.box(-6,0,-4,2.01,6.6,2.3,0x364461,1)
 waterfront(s,-48,115,-6,5)
def race(s):
 # Grandstand, floodlight gantry and twelve independently braced umbrella roofs.
 s.layer(218,92,-12)
 r=s.rng
 for x in range(-96,151,14):
  s.box(x,.01,0,14.02,4.6,10,0x233458,4)
  for j in range(16):
   h=1.12+j*.285;z=-9+j*.52
   s.box(x,h,z,14.,.34,.58,0x535473,5)
   for n in range(22):
    tint=[0x9F2B28,0x2558A0,0xBD3523,0x144870][(n//4+j//6)%4]
    if r.random()<.09:tint=0xBC7954
    s.box(x-6.3+n*.57,h+.28,z,.465,.34,.45,tint)
  s.box(x,5.8,.4,14,.21,.47,0xE1D2BC,7)
  s.box(x,4.4,2.8,14,2.15,4,0x40507B,1)
  s.box(x,6.49,2.8,14,.25,4.4,0x769FC1)
  s.box(x,0,1.3,.49,12.49,.52,0x91AED2)
  for j in range(9):
   rad=(j+1)*.746
   y=11.9+j*.248
   for k in range(-j-1,j+1):
    d=2*sqrt(max(0.,rad**2-((k+.5)*.744)**2))
    s.box(x+.745*(k+.5),y,1.34,.748,.26,d,0x7393BA if j%2 else 0xA4AEC6)
  for j in range(16):
   a=j*pi/8
   s.rod((x,9.4,1.3),(x+6.75*cos(a),13.85,1.3+6.75*sin(a)),.155,0x838EA3,7)
   s.rod((x+6.6*cos(a),14.14,1.3+6.6*sin(a)),(x+6.6*cos(a+pi/8),14.14,1.3+6.6*sin(a+pi/8)),.115,0xB5DDFF,7)
  if x%28==2:
   s.box(x+6,0,-.1,.18,16.43,.19,0x8990A3)
   for n in range(7):
    for j in range(3):
     s.box(x+4.68+n*.421,15.51+j*.456,-.28,.33,.325,.175,0xE0F0FF,7)
 s.box(0,0,-10,290,1.12,.37,0x475588,5)
 s.box(0,1.14,-10,290,.16,.54,0x87A4B8)
 for k in range(-45,87):
  s.box(k*2.3,.4,-10.29,2.27,.54,.05,0xD63A2C if k%2 else 0xCFDBDC)
def ridges(s,j=0):
 for k in range(3):
  s.layer(730,303-44*k,k*9-11,1.0)
  r=s.rng
  for a in range(-260,281,3):
   h=43-8*k+13*sin(a*.048+1.76*k+j)+8*sin(.087*a+.1*k)+2.24*sin(.24*a)+r.random()*1.6
   if j==1:h*=1.6
   elif j==2:h*=.52
   z=sin(a*.13)*3
   s.box(a,.02,z,3.2,max(h,.9),9,[0x192850,0x18274A,0x131C33][k],5)
   if j==1:s.box(a,max(h,.9)-.3,z-4.62,3.1,.32,.2,0x706069)
def deshengmen(s):
 ridges(s,2)
 s.layer(211,49,-7)
 # Dressed masonry courses, inset arrow slits and two independent roofs
 s.box(0,.02,1,31,3.42,4,0x4E474E,4)
 s.box(0,3.42,1,31,.24,4.21,0xA97151,4)
 for i in range(-23,24):
  s.box(i*.638,3.66,-.78,.42,.38,.45,0x874845,4)
  s.rect(i*.638-.155,3.44,i*.638+.15,3.59,-1.17,WARM,7)
 s.box(0,.06,-.18,8.61,4.6,3.88,0x60545D,4)
 s.box(0,4.6,-.18,8.04,3.83,3.52,0x665C62,4)
 for k in range(9):
  for y in (5.05,5.84,6.63,7.42):
   x=(k-4)*.835
   s.box(x,y,-1.95,.295,.38,.06,0x111629)
   s.rect(x-.169,y-.056,x+.17,y,-2.014,0xA27A55)
 s.box(0,8.09,-.19,8.19,.37,3.67,0x874B38)
 for x in (-3.8,3.8):s.box(x,4.51,-2.04,.117,3.89,.13,0xB38359,7)
 hall(s,0,8.43,-.32,8,3.21,1.03,1)
 roof(s,0,9.52,-.32,9.26,4.3,.77)
 hall(s,0,10.38,-.32,6.55,2.64,.87,1)
 roof(s,0,11.19,-.32,8.17,3.82,.997)
 for n in range(-5,6):
  h=1.47+.29*cos(n)
  s.box(n*2.85,.4,-3.1,.22,h,.18,0x33283A)
  for i in range(12):
   x=n*2.85+sin(i*3.15+i*.42)*.84
   s.box(x,h+.39+.53*cos(i),-3.5+i*.064,.51,.57,.56,[0x1F4C49,0x26655B,0x336958][i%3],5)
   s.box(x,h*.59,-3.5+i*.063,.08,1.29,.14,0x2A5749)
 s.box(0,.07,-3,52,.43,1.34,0x60514B,4)
 s.box(0,.48,-3.6,52,.06,.18,0xB28655,7)
def build_city(idx,anchor):
 s=Stage(idx,anchor)
 if idx not in (2,5):skyline(s,idx)
 [suzhou,tower,fenghuang,jinan,chongqing,freight,race,deshengmen][idx](s)
 return s.finish(),rgb(0x071233),rgb([0x59417E,0x59417E,0x533664,0x37658B,0x604372,0x774251,0x2E4963,0x234376][idx])
