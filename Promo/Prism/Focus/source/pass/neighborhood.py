"""Original block architecture. Units are metres, box anchors at base center."""
from math import *
from functools import lru_cache
import random
@lru_cache(None)
def rgb(s):
 return tuple(c/255 for c in bytes.fromhex(s))
def ax(s,z): # world X for a screen-space placement along the depth plane z
 d=(s-960)/2500
 return z*(.28+.96*d)/(.96-.28*d)
def towns(index):
 scene=[]
 rng=random.Random(index+447)
 u=rng.uniform;a=rng.randint;pick=rng.choice
 def b(x,y,z,w,h,d,color,k=0,scale=1.):
  if w<=0 or d<=0 or h<=0:return
  if z>20 and (x<-.14*z-w-d*.15-6 or x>.855*z+w+d*.44+6):return
  r,g,l=rgb(color)
  scene.append((x-.5*w,y,z-.5*d,w,h,d,r*scale,g*scale,l*scale,k))
 def bush(x,y,z,r,leaf,bright=1):
  for l in range(3):
   m=(1.,.89,.6)[l]
   b(x,y+.57*r*l,z,2*r*m,.61*r,2*r*m,leaf,5,(.73+.13*l)*bright)
   for j in range(4):
    dx,dz=((1,0),(-1,0),(0,1),(0,-1))[j]
    if a(0,4):
     b(x+dx*m*r,y+.57*r*l,z+dz*m*r,(1 if dx else 1.28)*r,.6*r,(1 if dz else 1.28)*r,leaf,5,bright*u(.83,1.18))
 def tree(x,y,z,h,leaf='67933F',snow=False):
  unit=h/9.
  bark='73604A' if not snow else '716975'
  b(x,y,z,unit*.86,h*.70,unit*.86,bark,1)
  for j in range(4):
   dx,dz=((1,0),(-1,0),(0,1),(0,-1))[j]
   dy=h*u(.36,.65)
   b(x+dx*unit*.95,y+dy,z+dz*unit*.95,(1 if not dx else 2.2)*unit,.67*unit,(1 if not dz else 2.2)*unit,bark,1)
   b(x+dx*unit*1.65,y+dy,z+dz*unit*1.65,.62*unit,1.65*unit,.62*unit,bark,1)
   if not snow:bush(x+dx*unit*2.1,y+dy+1.27*unit,z+dz*unit*2.1,unit*1.48,leaf,u(.87,1.06))
   else:
    b(x+dx*unit*1.65,y+dy+1.45*unit,z+dz*unit*1.65,2.8*unit,.68*unit,2.8*unit,'E6F2FF',1)
    b(x+dx*unit*1.6,y+dy+1.55*unit,z+dz*unit*1.6,1.8*unit,1.19*unit,1.8*unit,'D3E3FC',1)
  bush(x,y+h*.69,z,unit*1.96,'E4EFFF' if snow else leaf)
 def palm(x,y,z,h):
  r=h/19
  for j in range(13):
   b(x+floor(j*.24)*r,y+j*r,z,1.27*r,r*1.1,1.27*r,'854730',1,.75+.09*(j%4))
  x+=2*r;y+=12*r
  for f in range(11):
   ang=f*pi*2/11
   l=pick(['1A5040','325B32','446B34','285941'])
   bend=pick([.55,.82,1.,1.2])
   for i in range(9):
    px=x+round(cos(ang)*i)*r;pz=z+round(sin(ang)*i)*r
    py=y+round(i*.99-.127*bend*i*i)*r
    b(px,py,pz,r*1.65,r*1.12,r*1.65,l,5,u(.8,1.12))
    if 2<i<8:b(px,py-r*.67,pz,r*1.92,.77*r,1.92*r,l,5,.92)
 def tower(cx,z,w,h,wall='CFB58E',modern=False,dense=False):
  y=1.5
  d=w*.64
  b(cx,y,z,w,h,d,wall,6)
  b(cx,h+y,z,w+.78,.68,d+.78,'CCD5D1')
  b(cx,h+y+.6,z,w*.42,1.65,d*.41,'AEB9C0')
  b(cx-w*.07,y+h+1.4,z,.24,3.4,.24,'5B8198')
  n=max(3,int(w/(1.87 if dense else 3.25)))
  nf=max(2,int(h/(2.85 if dense else 3.68)))
  floorh=h/nf
  for i in range(n):
   step=w/n;xx=cx-w/2+(i+.5)*step
   if modern or i%3==0:
    b(xx-step*.43,y,z-d/2-.17,.28,h,.4,wall,0,1.075)
   for j in range(nf):
    k=j*floorh+y
    lit=(a(0,7 if index in (0,7) else 35)==0)
    b(xx,k+floorh*.16,z-d*.5-.1,step*(.82 if modern else .67),floorh*(.76 if modern else .58),.21,'FFCC7A' if lit else pick(['2A516E','2A5066','437190'] if not modern else ['377793','4A8CA7','5A9EBC']),3 if lit else 2)
   if dense and i%3==0:
    for j in range(nf):
     b(xx,j*floorh+y+.13,z-d*.5-.37,step*.98,.3,.69,'C1D2D4',0)
  for j in range(nf):
   k=j*floorh+y
   b(cx-w*.5-.08,k+floorh*.18,z,.19,floorh*.58,d*.85,'497495',2)
   if modern:b(cx,k,z-d*.5-.16,w+.4,.23,.67,'BAC7D3')
  for i in range(4):
   b(cx-w*.5-.23,y,z+d*(i-1.5)/4,.36,h,.64,wall)
 def ridge(z,c,N,amp,level,unit,fall=0):
  for layer in range(N):
   for j in range(-5,ceil(z*.84/unit)):
    x=j*unit
    h=(.51+.23*sin(x/z*(9.4+index)+index*1.41)+.15*cos(x/z*32.6+z*1.04)+u(-.067,.068))*amp+level-layer*fall
    h=round(h/unit)*unit
    if h<=0:continue
    b(x,-4,z+layer*unit,unit+.03,h+4,unit+.03,c,1,u(.86,1.14))
    if index==5:b(x,h-.38,z+layer*unit,unit+.17,unit*.25,unit+.21,'B19658',1)
 def little_roof(x,y,z,w,d,h,f=1,c='394956'):
  for j in range(5):
   ww=w*(1.-j*.139);dd=d*(1.-j*.17)
   b(x,y+j*h/5,z,ww,h/5+.03,dd,c,6,1.11-j*.117)
   b(x,y+j*h/5,z-dd/2,ww,.093,.18,'BE9D65',0)
   for s in (-1,1):
    b(x+s*ww*.49,y+j*h/5+.12,z-dd/2,.52,.36,.62,c,6)
  b(x,y+h,z,w*.36,.41,.57,c,6)
  for s in (-1,1):b(x+s*w*.195,y+h+.13,z,.54,.6,.61,c,6)
 def villa(x,z,size):
  b(x,1.3,z,size,4.6,size*.72,'E7D7BB',6)
  for i in range(4):
   b(x+(i-1.5)*size*.217,2.1,z-size*.36,.91,2.2,.23,'704637')
  little_roof(x,5.65,z,size+1.5,size*.8,1.78)
 def arch(x,y,z,w,rise,ivory=False):
  for i in range(-38,39):
   t=i/38;xx=x+t*w*.5;m=w/76
   b(xx,y,z,m+.02,.82,3.8,'ABA49E',6)
   b(xx,y+.87,z-1.95,m+.01,.18,.21,'FAF4DF')
   if abs(i)%3==1:b(xx,y-2,z,m,2.1,1.87,'78625F',6)
   for dz in [-1.72,1.72]:
    b(xx,y+.5+rise*(1-t*t),z+dz,m+.06,1.18,.7,'FFF6E7')
    if i%3==0:b(xx,y+.62,z+dz,.14,rise*(1-t*t),.14,'E5E8ED')
   if i%31==0:b(xx,-1,z,m*2.35,y+1,3.1,'958778',6)
 # Volumetric block clouds. Faces receive a cloud-specific diffuse treatment.
 for j in range(11):
  x=u(-.17,.81)*710;z=710+u(-100,100);y=u(65,146)
  c='FFBEA1' if index in (5,7) else 'DCE5F0'
  for t in range(8):
   b(x+t*12,y+a(0,3)*3.5,z+u(-7,5),u(22,58),u(4,15),36,c,7,u(.95,1.03))
 # Distant highlands and lower foothills.
 ridge(548,'957D70' if index==5 else '44617E',2,[64,22,39,78,59,69,60,25][index],[34,11,16,23,23,20,17,6][index],6.6)
 ridge(362,'B07150' if index==5 else '41695D',3,[50,17,41,52,49,41,32,9][index],[17,5,8,14,12,11,27,2][index],3.8,4.1)
 for i in range(21):
  x=i*11.6-33; z=u(254,300)
  if index in (3,5,7,2) and i<10:continue
  tower(x,z,u(8.4,11.3),u(11,39 if index!=5 else 22),pick(['9FA9B3','C6B5AA','9FC3CD']),True)
 # Green ground and trampled verge either side of river/scenery.
 wat=index in (2,3,5,7)
 baseZ=(113 if wat else 61)
 b(114,-10,baseZ+206,600,11.25,412,('DFECFC' if index==1 else '789347'),1)
 if wat:
  b(114,-4,baseZ,550,5.43,1.72,'857E78',6)
  b(114,1.4,baseZ,550,.23,2.2,'CFCBB1')
 if index==0:
  for i,(z,h,c) in enumerate([(152,39,'D8CDBF'),(187,34,'A7C5C7'),(185,43,'E2C6B6'),(152,31,'8DB59D'),(192,35,'D7B4B0'),(175,44,'B4CCD5'),(158,39,'C7BB8E')]):
   tower(ax(69+i*315,z),z,15,h,c,False,True)
  for i in range(13):tree(-9.+i*8.5,1.2,u(65,87),u(5,8))
 if index==1:
  # Tiered oval stadium with an open ring and inclined edge bands.
  cx=ax(76,174);cz=174
  for i in range(112):
   q=2*pi*i/112
   X=cos(q);Z=sin(q)
   for j in range(5):
    z=cz+Z*(21+j*1.2);x=cx+X*(31+j*2.3)
    b(x,1.4+j*4.26,z,4.1,4.3,3.35,['435981','9AACC6','ACBDD2','809CB8','D6E6ED'][j],0)
    b(x,1.45+j*4.26,z,4.36,.28,3.4,'FFB973',3)
    if j==4:
     b(x,22.56,z,5.45,1.8+4*abs(X),4.33,'F0F5F9')
     b(x,24.1+4*abs(X),z,5.78,.82,4.5,'D3F3FF')
  for i in (0,3,4,5,6,7,8):tree(ax(17+i*260,82),1.2,82,u(6.2,10.15),'CEDDEE',True)
  for i in range(13):
   x=ax(74+72*i,140)
   b(x,1.29,140,1.3,6.4,1.33,'DFE4DD')
   b(x,7.5,140,4.12,.44,2.72,'79C5D7')
   b(x,7.91,140,4.22,.25,2.72,'F3FCFE')
 if index==2:
  for i in range(14):villa(i*14-25,u(127,146),u(9,14))
  x=ax(270,113)
  b(x,-2,113,14.5,4.1,12,'C7B593',6)
  for i in range(2):
   base=2.1+i*7.75;w=12-i*3.5
   for j in range(5):
    for side in (-1,1):
     b(x+(j-2)*w/4,base,113+side*w*.36,.66,4.4,.66,'99322B')
     b(x+(j-2)*w/4,base+3.5,113+side*w*.36,.97,.32,.97,'EEA950')
   b(x,base+3.85,113,w+.85,.69,w*.79,'2B735E')
   b(x,base+3.92,113,w+1.25,.16,w*.81,'FEAB51')
   little_roof(x,base+4.48,113,w+4,w*.95,3.2,c='394F61')
  b(x,17.45,113,.46,1.9,.52,'EFAD56')
  for i in range(14):tree(-8+i*9.5,1.3,u(117,133),u(7,14),'619A35')
  for i in (0,1):
   for col in (-1,1):
    b(x+col*(5.7-i*1.75),4.93+i*7.75,108.43+i*1.16,.84,1.11,.78,'FF8B2D',3)
    b(x+col*(5.7-i*1.75),4.58+i*7.75,108.43+i*1.16,.23,.4,.23,'CE433F')

  arch(ax(728,119),3.0,119,23,3.2)
 if index==3:
  arch(ax(271,115),4.77,115,30,9.8,True)
  for i in range(19):tree(-10+i*8.9,1.2,u(161,185),u(6,11),'308465')
  for i in range(5):tower(ax(731+i*313,208),208,17,u(21,39),'EAD3AD')
 if index==4:
  x=ax(443,143)
  tower(x,143,29,31,'819CAB',True)
  tower(x+23,169,26,25,'A4BCC3',True)
  for i in range(14):
   tree(ax(i*187-75,81),1.25,u(76,85),u(8,14),pick(['EDA62D','E5742F','D3A726','EBBA44']))
  tree(ax(91,74),1.27,74,15.95,'FFC442')
 if index==5:
  for i in range(5):
   for j in range(46):
    x=j*4.35-34;z=212+i*7
    h=10+3.45*i+6.13*sin(x*.095+i*.25)+u(.01,2.4)
    b(x,0,z,4.42,h,7.1,'A6654D',1)
    b(x,h,z,4.56,1.23,7.2,'BC9150',1)
  for i in range(12):villa(i*12-11,u(142,155),u(9,14))
  arch(ax(275,128),4.58,128,91,2.)
  for i in range(16):tree(i*16-14,1.22,154,u(6,11),'9E994B')
 if index==6:
  for i in range(7):tower(ax(118+i*336,175),175,u(14,21),u(23,42),'9DB9BA',True)
  tree(ax(115,78),1.24,78,20,'427239')
  for i in range(12):tree(i*9,1.21,u(92,117),u(11,19),'557239')
  for j in range(32):
   z=u(63,68)
   h=u(2.3,3.1)
   bush(j*2-8,1.27,z,h,'477035')
   for k in range(18):
    b(j*2-8+u(-1.8,1.8),u(2.33,1.23+1.78*h),z-u(2.4,4.1),.53,.51,.63,pick(['FD2C7F','F25591','DB2461','FF81B4']),5)
 if index==7:
  for j in range(8):tower(ax(766+j*182,170),170,13,u(13,31),'B4807C',False)
  for t,z,h in [(8,80,17),(415,103,16),(601,92,12),(1580,119,15),(1870,88,16)]:
   x=ax(t,z)
   b(x,-3,z,4.4,4,6,'A08864',6)
   palm(x,1,z,h)
 # Guard rail at the far edge, to ground each passing train.
 b(16,2.1,43,140,.39,.62,'5E6D76')
 b(16,2.58,43,140,.074,.73,'B2B6B5')
 for j in range(-18,25):b(j*1.76,-1,43,.23,3.56,.23,'66747A')
 if wat:scene=[(x,y+2.77,z,w,h,d,r,g,b,k) if z>45 else (x,y,z,w,h,d,r,g,b,k) for x,y,z,w,h,d,r,g,b,k in scene]
 scene.sort(key=lambda item:item[2])
 return scene
