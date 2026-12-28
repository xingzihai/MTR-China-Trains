"""Build each backdrop in camera-relative metres (water at y=-10).
The camera travels freely in this coordinate system after the first setup.
"""
import numpy as np,random
from math import *
import metropolis
settings={
 'emu800':('2f3461','ff977d',(-.148,.097),(.71,.40,.29)),
 'emu900':('375285','ffc589',(-.14,.149),(.74,.56,.34)),
 'temu1000':('2180b5','ffddbb',(-.249,.14),(.79,.56,.37)),
 'temu2000':('2f88bc','eeddb0',(-.153,.151),(.76,.59,.46)),
 'emu3000':('2d7cbb','b7d7e6',(-.087,.204),(.75,.62,.54)),
 'tw700t':('34569a','fbb886',(-.159,.111),(.83,.57,.37))
}
def rgb(c):return tuple(v/255 for v in bytes.fromhex(c.lstrip('#'))) if isinstance(c,str) else c
def tint(c,k):return tuple(v*k for v in rgb(c))
def build(key):
 rng=random.Random(23416+sum(map(ord,key)))
 boxes=[];top,haze,sun,coat=settings[key];pick=rng.choice
 def b(x,y,z,w,h,d,c,lit=0):
  assert min(w,h,d)>0,(key,w,h,d)
  if key=='emu900':
   y=-4+(y+4)*.811;h*=.811
  if key=='emu3000' and z<-90:x+=7.8
  boxes.append((x,y,z,w,h,d,*rgb(c),lit))
 def col(x,z,a,y,w,d,c):b(x,(a+y)/2,z,w,max(.1,y-a),d,c)
 if key in ['emu800','emu3000','tw700t']:metropolis.build(b,key,rng)
 def tree(x,z,y,s,amber=False):
  col(x,z,y,y+3.9*s,.51*s,.5*s,'583433')
  c=pick(['426336','577849','467853','4d6b53','44614c'] if not amber else ['a66332','b78034','ca723b','996437'])
  b(x,y+3.21*s,z,3.56*s,1.53*s,3.61*s,tint(c,.75))
  for i in (-1,0,1):
   b(x+i*1.14*s,y+(4.72-.61*abs(i))*s,z+(-.5+i%2)*s,1.91*s,2.43*s,2.87*s,tint(c,1.03-i*.11))
 if key=='emu900':hsinchu(b,col,tree,rng)
 if key=='temu1000':cliffs(b,col,tree,rng)
 if key=='temu2000':orchard(b,col,tree,rng)
 # Layered Three-dimensional distant foothills.
 grey=int(key in ['emu800','tw700t'])
 for row in range(2):
  for i in range(-39,40):
   x=i*5.7
   z=-282+row*37+rng.uniform(-6,6)
   h=round(10+5.24*cos(i*.183+row*5.1)+7.44*cos(i*.283+1.441*row)+rng.uniform(-1.65,1.65))-row*3.16
   h=max(-7.,h)
   if key in ['temu1000','temu2000']:h=max(-7.,h+7+8*sin(x*.15+row*1.2)) if key!='temu1000' or x>0 else -9.8
   if key=='temu1000' and x<0:continue
   shade=['5c8192','406a77'] if not grey else ['5c526e','494765']
   col(x,z,-10,h,5.74,23,tint(shade[row],rng.uniform(.9,1.1)))
   b(x,h,z,5.88,.42,23.12,tint(shade[row],1.10))
 for i in range(25):
  x=rng.randrange(-130,150);z=rng.randrange(-288,-197);y=rng.randrange(16,58)
  c=pick(['df8076','dc7b79','fab378'] if grey else ['ffdfa5','fff1cc','fce8cb'])
  for j in range(rng.randint(3,6)):
   b(x+j*2,y+j*.97,z+j*2,rng.randrange(11,39),1.21,3.14,tint(c,1-j*.04),.78)
 return np.asarray(boxes,'f'),rgb(top),rgb(haze),sun,coat


def hsinchu(b,col,tree,r):
 # Clock pavilion, scalloped window bays, twin arching entrances,
 # dormer windows and tiled concave mansard.
 x,z=-28.,-116.
 cream='edd6ac';gold='c18338';white='fff1da'
 roof='354e50';stone='937961';cream2='cdad78';night='3e3841'
 for i in range(-16,17):
  xx=9.8*i; zz=r.uniform(-206,-162); hh=r.randint(11,32)
  b(xx,hh*.5-9,zz,9.01,hh,13,r.choice(['776760','847469','6d6878','786361']))
  b(xx,hh-8.6,zz,9.54,.72,13.41,'a69c92')
  for j in range(5,hh,3):
   for m in [-2.71,0,2.71]:
    b(xx+m,j-10,zz+6.67,1.72,1.44,.31,r.choice(['d6ab76','5b575f','515265','615c52','f8ba66']),.76)
 col(0,-124,-11,-4,310,139,'917865')
 for i in range(19):
  b(0,-3.94,-134+4*i,218,.18,3.9,r.choice(['aa9b87','9f947d','aca193']))
 b(x,-.94,z,128,6.10,14,cream2)
 b(x,2.18,z,129,.49,15,cream)
 b(x,2.5,z,128.6,.32,14.33,stone)
 for i in range(7):b(x,2.9+i*.366,z,127.9,.47,15.33-1.76*i,tint(roof,1.22-.055*i))
 for sign in (-1,1):
  for j in range(14):
   xx=x+sign*(9.58+j*3.97)
   b(xx,-1.36,z+7.14,2.54,4.18,.31,cream)
   b(xx,-1.33,z+7.32,1.72,3.89,.29,night)
   for k in range(8):
    ang=k*pi/7;b(xx+cos(ang),.49+sin(ang),z+7.49,.47,.49,.34,white)
   b(xx,1.45,z+7.54,.39,.63,.54,cream)
   b(xx,-1.37,z+7.5,.18,3.68,.19,gold)
   for y in [-1.28,-.47,.33]:b(xx,y,z+7.51,1.68,.11,.25,gold)
   b(xx,-2.63,z+7.69,2.66,.31,.56,stone)
   for t in (-1,1):
    b(xx+t*1.77,-.78,z+7.29,.41,5.82,.84,cream)
    b(xx+t*1.77,1.81,z+7.49,.61,.42,.85,white)
  for j in range(4):
   xx=x+sign*(20+14.5*j)
   tree(xx,-96,-3.97,r.uniform(1.34,1.9))
 b(x,1,z+1,15.6,10,17.78,cream)
 b(x,1,z+10.11,11.5,9.3,.69,'dfb87e')
 for sign in (-1,1):
  xx=x+sign*2.7
  b(xx,-.8,z+10.61,3.68,6.24,.49,night)
  b(xx,-.8,z+10.94,.31,5.52,.37,gold)
  for yy in (-.34,1.36):b(xx,yy,z+10.91,3.6,.23,.3,gold)
  for j in range(12):
   ang=pi*j/11;b(xx+1.91*cos(ang),1.83+1.96*sin(ang),z+11.04,.66,.73,.84,white)
   if j not in (0,11):b(xx+1.75*cos(ang),1.72+sin(ang)*.89,z+10.53,.81,1.81*sin(ang),.51,night)
  for i in (-2.28,2.28):
   col(xx+i,z+11.15,-3.72,1.91,.69,.77,white)
   b(xx+i,1.81,z+11.11,.86,.53,1.04,cream2)
  for i in (6,7):
   col(x+sign*i,z+10.42,-3.81,5.33,.63,.89,white)
  b(xx,3.86,z+11.29,.58,1.14,.69,cream2)
 for j in range(4):b(x,5.27+j*.33,z+1.6,15.83+j*.31,.37,19+j*.34,cream if j%2 else stone)
 for j in range(17):
  h=j*.41;w=17.06-.51*j if j<13 else 10.46-1.21*(j-13)
  b(x,6.42+h,z+1.69,w,.53,w+2.52,tint(roof,1.47-j*.029))
  b(x,6.68+h,z+1.69,w+.05,.098,w+2.63,'557c72')
  for k in [-.43,-.34,-.23,-.12,0,.12,.23,.34,.43]:
   b(x+k*w,6.42+h,z+3.01+.5*w,.08,.49,.22,'759076')
 for s in [-1,1]:
  b(x+s*3.71,8.13,z+10.18,1.77,1.96,1.36,night)
  for j in range(16):
   b(x+s*3.71+cos(j*pi/8),8.13+sin(j*pi/8),z+10.81,.43,.48,.53,cream)
 # Street-facing clock.
 b(x,14.30,z+1.83,4.36,3.8,4.29,cream)
 for j in range(26):
  a=j*2*pi/26
  b(x+1.43*cos(a),14.51+1.43*sin(a),z+4.31,.42,.42,.34,roof)
  b(x+1.22*cos(a),14.51+1.22*sin(a),z+4.29,.32,.34,.17,white,1)
 b(x,14.5,z+4.2,2.27,2.27,.14,white,1)
 b(x,14.95,z+4.49,.193,1.02,.16,night);b(x+.39,14.49,z+4.49,.97,.21,.16,night)
 for j in range(9):
  d=[5.41,4.78,4.63,4.3,3.99,3.41,2.63,1.77,1.08][j]
  b(x,16.26+.38*j,z+1.84,d,.45,d,tint(roof,1.5-.062*j))
 b(x,20.1,z+1.84,.24,1.91,.24,gold)
 for i in range(-16,17):
  xx=i*6.18
  if abs(xx+18)>19:
   tree(xx,-64,-4,r.uniform(.73,1.21))
  if i%2==0:
   b(xx,-1.06,-79,.19,6,.19,'3e4447')
   b(xx,2.02,-79,.58,.73,.57,'fffadb',1)
   b(xx,2.46,-79,.73,.23,.72,roof)
def cliffs(b,col,tree,r):
 # Stepped sedimentary headlands descending to the eastern Pacific.
 for row,(d,dx) in enumerate([(219,-34.),(159,-37.),(101,-12.),(67,-16.)]):
  for slice in range(5):
   z=-d+slice*3.5
   offset=dx+1.4*slice+3.2*sin(.24*slice+row*1.6)
   for j in range(42):
    x=offset+2.12*j
    ht=round(4.23*sqrt(j)+11.7*sin(j*.12+row*1.4)+r.uniform(-2.6,2.6)+5-2.23*slice)
    if row==1:
     ht=round(ht*.86-2.)
    if row==0:
     ht=round(ht*.75)
    if row==3: ht=round(-4.13+1.38*sqrt(j)+r.random())
    if row==2:ht=max(-6.,ht*.73-3.96)
    ht=max(-8.,ht)
    stone=r.choice(['7d8884','9faba1','83948f','626d75','9ca295'])
    col(x,z,-10,ht,2.16,5.11,tint(stone,1.14-.084*row))
    grass=r.choice(['447451','648643','688a4f','4a7045','738852'])
    b(x,ht+.24,z,2.18,.52,5.41,grass)
    if j==0:
     for vi in range(-9,int(ht),2):
      rng=r.uniform(-1.05,2.24)
      b(x-1.6-rng,vi,z,1.99+rng*.34,2.3,5.53,tint(stone,r.uniform(.78,1.18)))
      if r.random()<.31:
       b(x-2.4-rng,vi+.97,z,2.34,.56,5.62,tint(grass,.78))
    if j<11 and slice==0:
     for yy in range(-8,int(ht),4):
      b(x,yy,z-2.4,2.23,.56,.61,tint(stone,1.36))
    if slice==4 and ht>0:
     for yy in range(-9,int(ht),4):
      b(x,yy,z+2.62,2.12,.62,.36,tint(stone,1.18))
      if r.random()<.44:
       b(x,yy,z+3.,2.42,1.04,1.07,tint(grass,.81))
     if j%3==0:tree(x,z,ht,r.uniform(.37,.66))
    if j<4:
     for k in range(3):
      b(x-r.uniform(1.3,6),-9.71,z+r.uniform(-3,3),r.uniform(2.38,7.26),.18,r.uniform(.35,.88),'d1f7f2',.92)
   if slice%2==0:
    for i in range(3):
     xx=offset-r.uniform(1.1,4.7);zz=z+r.uniform(-4,4)
     h=r.uniform(-9.1,-7.2)
     col(xx,zz,-10,h,r.uniform(1.21,2.77),2.71,r.choice(['636d68','596560']))
 for i in range(142):
  b(r.uniform(-114,-18),r.uniform(-9.91,-9.7),r.uniform(-135,-54),r.uniform(1.1,6.09),.11,.32,r.choice(['7bd9db','b1ede1','549dad']),.84)
 # Close turquoise water, foam streaks and a small launch.
 xx=-34.;z=-109.
 for j in range(3):b(xx,-9.92+.33*j,z,6.11+.53*j,.37,2.72+.29*j,'f8f1db' if j!=1 else '4b9fd8')
 b(xx+1,-8.31,z,3.2,1.42,1.74,'ece0bd')
 b(xx+1,-8.24,z+.94,2.91,.82,.19,'275468')
 b(xx,-7.92,z,.096,3.82,.127,'ad7853')
 b(xx,-6.21,z,.94,.39,.19,'eb694b')
def orchard(b,col,tree,r):
 # Taitung harvest terraces with Luye's striped hot air balloons.
 for row in range(7):
  y=-6.81+row*1.29
  z=-47-21*row
  for i in range(-12,13):
   x=i*16.4
   c=r.choice(['a0ae3a','869f4d','aabb4c','d5b54f','c4aa47','d9ad38'])
   col(x,z,-11,y,16.4,21,c)
   for j in range(14):
    b(x-7.46+j*1.12,y+.098,z,.24,.21,20.31,tint(c,.82))
   if (i+row)%7==0:
    tree(x,z,y,r.uniform(.78,1.24))
   if (i*7+row)%11==0:
    b(x,y+1.84,z,5.73,3.86,4,'f2d4ab')
    for j in range(4):b(x,y+3.96+j*.44,z,6.22-j*.51,.54,5.04-j*1.18,'ae4632')
    for j in (-1,0,1):b(x+j*1.83,y+1.94,z+2.07,.89,1.55,.17,'493e32')
   b(x,y+.15,z+10.37,16.32,.31,.27,'78904a')
  for i in range(34):
   x=r.uniform(-82,89)
   b(x,y+.46,z+10.4,.44,.98,.43,r.choice(['4d9546','678c40','919c33']))
 for x,y,z,s,colr in [(-33,13,-121,1,['c43a26','ffa632','ffe4ac','e95433']),(-12,15,-146,.68,['3276ab','74e4e4','ffffff','0e5584']),(-56,20,-202,.53,['ffa632','fcb723','ffffef','cf302d']),(48,21,-153,.76,['18788c','408ac3','f7dd98','16196b'])]:
  sizes=[3,4,5,6,7,8,9,10,11,11,11,11,10,9,8,6,4]
  for j,n in enumerate(sizes):
   xx=x;yy=y+(j-8)*.651*s;d=.84*s
   for k in range(-n,n+1):
    a=sqrt(max(.05,n*n-k*k))
    b(xx+k*d*.5,yy,z,d*.51,s*.66,d*a,colr[(k//2 if j>4 else 2)%4])
  b(x,y-7.4*s,z,1.71*s,1.46*s,1.62*s,'a56c32')
  for k in [-1,1]:b(x+k*.68*s,y-6.29*s,z,.12*s,1.77*s,.16*s,'483829')
