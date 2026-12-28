"""World-space voxel neighborhoods, bridge piers, trees and station relief panels.
Dimensions here are in metres and use the source gravity camera's +Z track direction.
"""
from math import sin,cos,pi,exp,sqrt
from random import Random
ink=(26,43,61);gilt=(225,182,103);lit=(246,167,76);red=(171,52,36);ash=(116,133,157);milk=(205,218,227)
def shift(c,s):return tuple(max(0,min(255,a*s)) for a in c)
def tower(s,x,z,y,f,w,d,pal,r,tight=False):
 b=s.box
 top=y+f*3.1
 surf=pal[r.randrange(len(pal))]
 b(x,y+f*1.55,z,w,f*3.1,d,surf,1)
 b(x,top+.25,z,w+.4,.55,d+.44,ink,9)
 b(x,top+.58,z,w+.6,.12,d+.65,shift(surf,1.2),9)
 b(x+.55,top+1.55,z,w*.65,1.94,d*.59,shift(surf,.95),9)
 for a in [-1,1]:
  b(x+w*a*.47,y+f*1.55,z+d*.494,.47,3.1*f,.54,shift(surf,1.16),9)
  b(x+w*.499,y+f*1.55,z+d*a*.405,.57,3.1*f,.65,shift(surf,1.21),9)
 if f>7:
  b(x-.4,top+2.88,z,1.64,.96,2.,ash,9)
  if r.random()<.72:
   b(x-.4,top+5.02,z,.14,3.75,.14,ink,9)
   b(x-.4,top+6.9,z,.27,.22,.27,(222,77,38),4)
 if tight:
  for h in range(f):
   yt=y+3.1*h
   if yt<-24 or yt>30:continue
   b(x,yt+.12,z+d*.5,w+.4,.22,.61,shift(surf,1.21),9)
   b(x+w*.5,yt+.12,z,.76,.22,d+.4,shift(surf,1.12),9)
   b(x+w*.5,yt+1.06,z+d*.29,1.01,2.,d*.22,shift(surf,.61),9)
   b(x+w*.5,yt+1.92,z+d*.29,1.16,.44,d*.25,shift(surf,1.19),9)
   b(x+w*.5,yt+1.28,z+d*.29,1.28,.87,d*.2,ink,9)
   b(x+w*.54,yt+1.51,z-d*.21,.66,.79,1.13,ash,9)
   if h%3==0:b(x+w*.5,yt+.36,z,.75,.13,d,(183,122,73),4)
def tree(s,x,y,z,h,r,pal):
 b=s.box;col=pal[r.randrange(len(pal))]
 b(x,y+.27*h,z,.084*h,.54*h,.084*h,(83,55,43),9)
 a=.39*h
 for k in range(3):
  w=a*(1.-.28*k)
  b(x,y+h*(.42+.194*k),z,w,h*.27,w,shift(col,.89+.19*k),9)
 b(x-a*.35,y+h*.58,z-a*.17,.29*h,.25*h,.21*h,shift(col,.99),9)
 if h>5:
  b(x+a*.3,y+h*.47,z-a*.11,.28*h,.24*h,.24*h,shift(col,.72),9)
  b(x,y+h*.956,z,.08*h,.12*h,.08*h,shift(col,1.3),9)
def outdoor(s,site):
 b=s.box
 r=Random(7000+site)
 if site==0:
  # Southern end of the bridge looking north-west, terraced city and river far below.
  b(0,-20.5,-22,800,1.,640,(47,72,101),5)
  palette=[(180,139,116),(168,123,97),(207,174,142),(146,157,176),(135,135,153)]
  for j in range(3):
   for i in range(-8,8):
    x=22*i+11*(j%2)
    h=-18+j*12+6*sin(.062*x)+r.uniform(-3,3)
    z=-123-j*28+r.uniform(-6,6)
    b(x,h-28,z,22,56,34,(54,75,78),9)
    channel=abs(x-(z+18)*.746)<51.
    if channel:h-=6.5*j
    levels=r.randrange(1,5) if channel else r.randrange(4,14)
    tower(s,x,z,h,levels,r.uniform(12,17),13,palette,r,j==0 and i%2==0)
  for j in range(10):
   z=-83+22*j
   b(-122,-20,z,51,22,23,(78,91,101),9)
   tower(s,-108,z,-9,r.randint(6,18),17,14,palette,r)
  # Double red arches with stepped masonry piers, rails, cross bracing and pins.
  bx=-29;zc=-61
  for a in (-1,1):
   zz=zc+a*3.65
   for b1 in [-1,1]:
    xx=bx+b1*21
    for k in range(4):b(xx,-17.+3.5*k,zz,5-k*.8,4.4,3.3-k*.45,(132,123,117),9)
   b(bx,-4.62,zz,193,1.17,1.15,(147,53,44),9)
   b(bx,-3.56,zz,193,.69,.12,(211,110,72),9)
   b(bx,-3.12,zz,193,.14,.16,(245,163,77),4)
   def at(j):return bx+j*.50,-3.8+11.*(1-(j/42.)**2),zz
   for j in range(-42,42,2):
    a1=at(j);a2=at(j+2)
    s.beam(a1,a2,.68,(222,66,27))
    if j%4==0:
     x1,h1,_=a1
     b(x1,(h1-4.3)/2,zz,.19,h1+4.3,.24,(157,86,64),9)
     if a==1:
      b(x1,h1,zc,.4,.4,7.3,(188,54,38),9)
      b(x1+1,-4.02,zc,.35,.52,7.5,(65,54,51),9)
   for j in range(-80,73,12):
    b(bx+j,-2,zz,.14,2.59,.14,ink,9)
    b(bx+j,-.66,zz,.49,.24,.29,lit,4)
  b(bx,-4.61,zc,193,1.18,7.4,(101,100,107),9)
  for j in range(-8,5):
   b(j*18,-13.,-104.8,18.,1.4,1.6,(144,116,97),9)
   b(j*18,-11.96,-104.8,18.01,.22,1.63,(236,144,79),4)
   b(j*18,-16.5,-104.8,1.,8.,1.2,(99,72,61),9)
 if site==2:
  # Stepped landscape. Near trees have linked branches and 5 levels of canopy.
  green=[(35,111,70),(48,102,73),(55,118,75),(111,138,67),(78,115,76)]
  for j in range(-13,12):
   for i in range(-18,7):
    x=i*5.8;z=j*5.8
    y=-11.8+1.03*sin(.2*x)+1.51*cos(.21*z)+2.47*sin(.098*x+.06*z)+.104*max(0,-x-29)+.037*max(0,-z-45)
    y=round(y/.55)*.55
    b(x,y-7,z,5.8,14,5.8,r.choice([(65,85,56),(65,84,47),(86,94,49)]),9)
    b(x,y+.25,z,5.81,.53,5.81,r.choice([(105,131,65),(75,115,61),(89,122,67),(106,124,75)]),9)
    if x>-36. and x<8 and z>-26 and z<27:
     for q in range(4):
      bloom=(216,203,97) if q==3 else green[(i+j+q)%4]
      b(x+sin(i+q*1.46+j)*2.,y+.69,z+cos(j*1.86+q)*2.2,.48,.41,.52,bloom,9)
    if x<3 and (x<-8 or z<-23) and r.random()<.69:
     tree(s,x+r.uniform(-2,2),y+.49,z+r.uniform(-2,2),r.uniform(5.1,11.1),r,green)
  for j in range(3):
   for i in range(-23,9):
    z=-84-j*35
    x=i*9.1
    y=2.3+7.*j+(5.+2*j)*sin(x*.09+3*j)+5*sin(.031*x-2.*j)+r.uniform(-1,2)
    b(x,y*.5-11,z,9.1,22+y,35,(59+8*j,94-7*j,84-5*j),9)
    b(z-18,y*.5-11,x,35,22+y,9.1,(59+8*j,94-7*j,84-5*j),9)
  # Footpath on the near hillside with lanterns and edge fencing.
  for i in range(-10,11):
   hh=6+.67*(i%4)
   xx=-16.+.75*sin(i*.88);zz=1.45*i
   b(xx,hh*.5-9,zz,.23,hh,.23,(111,138,54),9)
   for a in range(4):
    b(xx+.05,hh-9-a*.71,zz+.35*sin(i+a),.58,.41,.99,(121,157,59),9)
  for j in range(-7,7):
   z=6*j
   b(-10.1,-5.73,z,3.3,.56,6,(143,86,54),9)
   for q in range(8):
    b(-10.1,-5.42,z-2.58+.75*q,3.38,.097,.69,(188-17*(q%3),129,79),9)
   b(-10.1,-10.21,z,.62,9.1,.62,(83,62,50),9)
   for d in [-1.,1.]:
    b(-10.1+d*1.47,-4.67,z,.11,1.6,.11,ink,9)
    b(-10.1+d*1.47,-4.11,z,.13,.14,6.11,(166,97,42),9)
   if j%2==0:
    b(-11.59,-4.13,z,.24,3.9,.24,ink,9)
    b(-11.59,-2.23,z,.54,.75,.54,lit,4)
 if site==3:
  # Kowloon estate facades stagger with the passing gantries.
  pal=[(194,125,109),(212,147,138),(101,166,164),(178,167,145),(143,142,166)]
  b(-12,-28,0,236,2,340,(46,53,68),9)
  for j in range(3):
   for i in range(-7,3):
    x=22*i-6+j*9
    z=-80.-j*33+r.uniform(-4.,4.)
    tower(s,x,z,-27,r.randint(10,25),17.,14.,pal,r,j==0 and i%2==0)
  for j in range(3):
   for i in range(-3,2):
    z=24*i+7+2*j;x=-30.-29*j+r.uniform(-3,1)
    tower(s,x,z,-27,r.randint(9,15)+j*4,16,17,pal,r,j==0)
  for j in range(-4,5):
   z=12.1*j
   b(-10.1,-12,z,10,.92,12.1,(123,127,146),9)
   b(-10.1,-20,z,2.,16.,1.8,ash,9)
   b(-6.05,-10.77,z,.6,1.64,12.1,ash,9)
   b(-6.05,-10.16,z,.67,.11,12.1,lit,4)
   b(-12.21,-8.12,z,.2,7.6,.2,ink,9)
   b(-12.21,-4.34,z,.78,.24,.28,(244,153,85),4)
def relief(s,site):
 # Wall sculptures built from stepped stone, roof eaves, arch members and raised glazing.
 b=s.box
 if site==8:
  for j in range(-6,9):
   z=j*6
   b(-4.86,4.12,z,.18,1.34,3.62,ink,9)
   for dy in [-.63,.63]:b(-4.75,4.12+dy,z,.06,.08,3.5,(238,218,183),4)
   for k in (-1,0,1):
    u=z+k*.96
    b(-4.74,4.12,u,.06,.22,.68,(255,205,55),4)
    for sign in (-1,1):
     for step in (0,1,2):
      b(-4.74,4.12+sign*.104*step,u-.29+.103*step,.06,.132,.153,(255,205,55),4)
  return
 color={4:(37,86,136),5:(59,39,48),6:(18,68,74),7:(119,42,31)}[site]
 interval={4:(-6,1),5:(-3,4),6:(-6,1),7:(-2,7)}[site]
 def panel(z0):
  def p(z,y,w,h,c,d=.18,lit=False):
   b(-5.04+.5*d,y,z+z0,d,h,w,c,4 if lit else 9)
  def eave(u,v,w,tiers,pigment):
   for k in range(tiers):
    wi=w*(1.-k*.17)
    p(u,v+k*.138,wi,.154,pigment,.37-.017*k)
    for a in (-1,1):
     p(u+wi*a*.48,v+.063+k*.138,.15,.15,gilt,.39-.017*k)
   p(u,v-.081,w,.067,(206,142,61),.395,True)
   for a in [-1,1]:p(u+w*a*.49,v+.16,.12,.11,pigment,.4)
  p(0,3.4,5.87,4.51,color,.09)
  for i in range(-3,4):
   p(i*.81,3.42,.025,4.39,shift(color,1.4),.13)
  for i in [-1,1]:
   p(i*2.49,3.37,.054,4.18,shift(color,1.3),.24)
   for k in range(6):
    p(i*2.57,1.96+k*.61,.12,.12,gilt,.26)
   p(0,3.4+i*2.17,5.66,.052,gilt,.24)
   p(i*2.76,3.4,.055,4.31,gilt,.24)
  if site==4:
   p(0,2.47,5.19,1.59,(188,184,151),.23)
   eave(0,3.34,3.08,3,(76,123,141))
   for u in range(-3,4):
    p(.38*u,2.52,.26,1.25,(30,71,112),.28)
    p(.38*u,2.43,.21,.52,(95,161,216),.3,True)
   for a in [-1,1]:
    u=a*1.87
    p(u,3.08,1.06,2.74,(214,182,116),.31)
    for i in [-1,0,1]:p(u+i*.24,2.61,.13,1.3,(44,89,127),.36)
    eave(u,4.39,1.3,4,(69,125,139))
    p(u,5.01,.062,.41,gilt,.35)
    p(u,3.91,.83,.79,ink,.36)
    for j in range(-4,5):p(u,3.91+j*.076,2*sqrt(.344**2-(j*.076)**2),.086,(249,231,177),.38,True)
    for a0 in range(0,12):
     p(u+.278*sin(a0*pi/6.),3.91+.278*cos(a0*pi/6.),.031,.036,ink,.399)
    p(u,4.,.052,.25,ink,.41)
    p(u-.114,3.89,.28,.053,ink,.42)
  if site==5:
   p(0,2.4,5.12,1.38,red,.22)
   for x in [-1,0,1]:
    p(.6*x,2.14,.31,.83,ink,.27)
    p(.6*x,2.59,.21,.105,ink,.27)
   for x in range(-5,6):p(.42*x,3.01,.09,.29,(243,202,126),.26)
   p(0,3.66,2.54,.83,(171,43,27),.28)
   for x in range(-4,5):
    p(.27*x,3.63,.14,.56,(228,155,59),.34,x%2==0)
   eave(0,3.46,2.97,2,(48,88,86))
   eave(0,4.11,3.21,4,(48,88,86))
   for a in (-1,1):
    u=1.95*a;p(u,3.21,.76,.82,(181,56,31),.30)
    eave(u,3.56,1.09,3,(52,98,99))
    p(u,4.03,.074,.4,gilt,.41)
    p(u,2.31,.59,.93,(119,32,26),.29)
  if site==6:
   for j in range(-7,8):
    h=1.17+.58*sin(j*.88)+.19*cos(j*.42)
    p(.335*j,2.03+h*.5,.37,h,(34,100,98),.17)
    p(.335*j,2.87+h,.36,.22,(86,157,125),.18)
    p(.335*j,3.79-.99*(j/7)**2,.071,1.62-1.55*(j/7)**2,(201,163,75),.293)
    p(.335*j,4.55-1.74*(j/7)**2,.34,.18,(239,161,77),.302,True)
   p(0,2.97,5.3,.19,gilt,.30)
   for u in (-2.,2.):p(u,2.25,.24,1.33,gilt,.28)
   for j in range(5):p((j%2-.4)*.52,1.75+.16*j,2.72-.18*j,.056,(107,187,183),.26,j%2==0)
  if site==7:
   for k in range(5):
    p(0,1.83+k*.148,3.91-k*.45,.172,shift(gilt,1-.072*k),.33-k*.019)
   for a in [-1,1]:
    p(.39*a,3.14,.45,1.79,(189,143,84),.24)
    p(.58*a,3.14,.052,1.85,(255,207,100),.3,True)
   p(0,3.5,.69,2.34,(225,188,117),.32)
   p(0,3.5,.42,2.11,(126,61,33),.38)
   for j in range(7):p(0,2.75+j*.246,.21,.099,(244,173,76),.412,True)
   p(0,4.67,.89,.16,gilt,.35)
   p(.11,4.96,.29,.59,gilt,.35)
   for j in range(5):
    p(-.11-.11*j,5.09+.038*sin(j*1.38),.14,.32,(227,69,42),.34)
   for a in [-1.,1.]:
    for j in range(4):
     p(a*(.92+.38*j),2.74+.27*j,.43,.79,(178,71,39),.19)
     p(a*(.92+.38*j),3.18+.27*j,.43,.096,(237,149,74),.21,True)
  p(0,1.48,5.09,.14,(160,123,83),.3)
 for j in range(*interval):panel(j*6)
