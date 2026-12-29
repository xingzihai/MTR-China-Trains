"""19 place-specific worlds and five original express / local railway backdrops."""
from math import *
from random import Random
from functools import lru_cache
class Geo:
 def __init__(self):self.cubes=[]
 def box(self,x,y,z,w,h,d,color,emit=0):
  if isinstance(color,str):color=int(color.removeprefix('#'),16)
  if min(w,h,d)<=0:return
  self.cubes.append((x,y,z,w,h,d,color,emit))
# zenith, horizon, solar image x, beam colour
palette={
 'c70':(0x5a3c6b,0xff9a52,559,0xffad48),
 'hxd3':(0x3e8dd7,0xfde7ad,1510,0xffe6b0),
 'hxd3c':(0x557ab1,0xffb97e,1323,0xffb766),
 'hxd2':(0x423e80,0xdba9ae,1728,0xff9666),
 'hxd1':(0x883e68,0xffca7c,1403,0xffa455),
 'gq70':(0x714470,0xffa986,1131,0xff9153),
 'p70':(0x73758e,0xe6ad8b,1220,0xffb65f),
 'hxd1c':(0x202f64,0xb75a5d,915,0xff7a24),
 '25b':(0x478cba,0xffde9b,1335,0xffd37e),
 '25g':(0x536192,0xffad79,1078,0xffa859),
 '25k':(0x162650,0x83aadc,1536,0xffbb80),
 'df4d':(0x846398,0xffbd80,1132,0xffa447),
 'hxd1d':(0x463e8b,0xf39491,339,0xff8840),
 'sz11':(0x324985,0xf2927d,1325,0xffaf5d),
 'hz19':(0x6e5487,0xffabab,1494,0xffbd77),
 'dg2':(0x468dd1,0xd6f1fd,1225,0xffe39b),
 'wzs1':(0x674d88,0xffb465,1244,0xffc064),
 'gz3':(0x141655,0xd66188,1490,0xea7aee),
 'cd18':(0x584a93,0xffbb97,1200,0xffb672)}
def tree(g,x,y,z,h,r,snow=False,aut=False):
 b=g.box
 b(x-.12*h*.25,y,z,.058*h,h,.058*h,0x583d36)
 for l in range(5):
  width=(.65+.32*r.random())*h*(1-l*.156)*.38
  cy=y+h*(.38+.155*l)
  for i in range(3):
   dx=r.uniform(-.12,.12)*h;dz=r.uniform(-.13,.14)*h
   b(x+dx-width*.52,cy,z+dz-width*.54,width,h*.157,width,r.choice([0xb75a32,0xc74e24,0xd98426,0xd44515,0xeaae31]if aut else[0x306442,0x497342,0x3c663a,0x689344,0x294c39]))
   if snow:b(x+dx-width*.52,cy+h*.153,z+dz-width*.54,width,.13,width,0xe5efff)
def ridge(g,k,r):
 b=g.box
 snow=k in ('25k','hxd1d')
 sand=k=='df4d'
 sky=k in ('gz3','sz11','hz19','gq70','hxd2','p70')
 for j in range(3):
  gap=1.25-.31*j
  ph=r.uniform(0,6.28)
  for i in range(-19,80):
   x=i*gap
   if x>=60:break
   z=53-j*12+r.random()*3
   y=(8.8-j*1.63)+(1+.2*j)*cos(.26*x+ph)+1.6*sin(.55*x+ph)+.5*cos(.92*x+ph)+r.uniform(-.28,.28)
   if sky:y=y*.49
   if k in ('cd18','dg2','wzs1'):y*=.4
   if snow:y+=1.85 if k=='hxd1d' else -.8
   if k=='25g':y+=2.7*cos(x*.71+ph)+1
   y-=.078*z if k!="hxd1d" else .062*z
   y=round(y*3)/3
   c=([0x896369,0xd2793d,0xe59546] if sand else [0x3e548a,0x395470,0x334f52])[j]
   b(x-.33*z,-11,z,gap+.55,11+y,2,c)
   if snow and y>5.41:b(x-.33*z,y-.4,z-.2,gap+.56,.42,2.2,0xffeee5 if j==0 else 0xc0d0eb)
 if k in ('dg2','sz11','gz3','hz19','hxd2','cd18','wzs1','hxd1c','25k'):
  for j in range(35):
   x=r.uniform(-6,57)
   z=r.uniform(21,25)
   w=r.randint(2,5)*.56
   h=r.randint(6,20)*.46*(1 if x<12 else 1.65)
   if k in ('cd18','sz11','dg2','wzs1'):h*=.48
   b(x-z*.33,0,z,w,h,1.86,r.choice([0x243749,0x343850,0x4A566A,0x464f6b]))
   b(x-z*.33+.15,h,z+.1,w*.8,.49,1.2,0x4c556c)
   for f in range(int(h/.57)):
    for u in range(int(w/.48)):
     if r.random()<.37:b(x-z*.33+.16+u*.48,h-.32-.57*f,z-.05,.27,.18,.07,r.choice([0x57bac7,0xffbb60,0xfde6a5,0x75aace]),.84)
 # Wisps of cuboid clouds with lit lower edges
 for _ in range(23):
  z=r.uniform(33,54);x=r.uniform(-14,51)-z*.33
  h=r.uniform(3.5,12.3)
  for i in range(r.randrange(2,8)):
   sc=r.uniform(.12,.58);d=r.uniform(.2,.64)
   b(x+1.71*i,h-sc,z-i*.36,r.uniform(1,5),sc+d,1.75,0xffe4cc,-r.uniform(.19,.53))
def foreground(g,k,r):
 b=g.box
 b(-12,-10,-4,75,9.8,29,0x36404e if k!='25k' else 0xced9eb)
 for i in range(-6,59,4):
  b(i,-.24,-2,3.96,.42,3,0x727985)
  b(i,-.28,-2.12,3.97,.1,.15,0xffbf64)
  b(i,.18,-2,.16,.38,1.2,0x302e33)
  if i%12==2:b(i,.54,-2,.16,.18,.24,0xffe0a2,.92)
 if k in ('25k','25b','hxd3c','dg2','hxd1','wzs1','25g'):
  for i in range(31):
   x=r.uniform(-8,51)
   tree(g,x,0,r.uniform(14,17),r.uniform(2,6),r,k=='25k',k=='hxd1')
 if k in ('25b','25g','hxd1','hxd3'):
  for i in range(210):
   x=r.uniform(-4,52)
   h=r.uniform(.21,.61)
   b(x-.11,.16,-1.55+r.uniform(-.05,.5),.31,h,.4,r.choice([0x4f7b37,0x738d3e,0x577234]))
   if i%4==0:b(x,h+.14,-1.51,.18,.16,.17,r.choice([0xf27237,0xffdf56,0xffeee4]))
def pavilion(g,x,y,z,w,brown):
 b=g.box
 for f in [0,.24,.48,.72,.96]:
  b(x+f*w,y,z,.24,2.7,.27,brown)
  if f<.9:
   b(x+f*w+.23,y+.28,z+.29,w*.23,2.4,.11,0xd48b41,.32)
   for i in range(1,5):b(x+f*w+i*w*.046,y+.25,z+.21,.051,2.41,.088,0x663a25)
 for h in [.21,1.2,1.35,2.32,2.52]:b(x,y+h,z-.068,w,.108,.29,0x733014)
 for i in range(11):
  x0=x-1.3+i*.33
  ww=w+2.6-.66*i
  if ww<.45:break
  b(x0,y+2.7+.18*i,z-1.22+.24*i,ww,.23,4.85-.30*i,0x302f38)
  b(x0,y+2.7+.18*i,z-1.25+.24*i,ww,.082,.085,0xa16a39)
  for j in range(round(ww/.3)):
   b(x0+.3*j,y+2.88+.18*i,z-1.29+.24*i,.076,.075,.26,0x524848)
 for xx in [x-1.31,x+w+.83]:
  for i in range(4):
   b(xx+.036*i,y+2.72+.14*i,z-1.22-.164*i,.44,.18,.36,0x383442)
  b(xx+.14,y+2.43,z-1.22,.19,.27,.22,0xffb73a,1.)
def rural(g,k,r):
 b=g.box
 if k=='25b':
  b(-2,0,2,13,5.5,5,0xe9c496)
  for i in range(2):
   pavilion(g,-2,.1+i*3,2,13,0x5a2e1c)
   for xx in (1.1,6.3,9.4):
    b(xx,2.21+3*i,1.54,.07,.29,.08,0x574234)
    b(xx-.2,1.62+3*i,1.35,.49,.65,.5,0xe33f1a,.56)
    b(xx-.15,1.56+3*i,1.4,.42,.13,.4,0xffb651,.73)
  tree(g,1.4,0,0,12,r)
  tree(g,12.,0,6,8,r)
  for i in range(17):
   b(7+i*.82,0,7+i*.56,38,.78+.55*i,3,0x6f8135)
   b(7+i*.82,.78+.55*i,7+i*.56,38,.188,2.7,0xe5ac34)
 elif k=='25g':
  for n in range(67):
   x=r.uniform(-4,1.7)
   h=r.uniform(6,11.9)-x*.94
   b(x,-.2,5+r.uniform(-1.,2.5),r.uniform(.25,.94),h,1.8,r.choice([0x9f613d,0xb57547,0x925539,0x765445]))
  tree(g,0,10.4,4.1,3.68,r)
  b(-4,0,.88,65,.2,13,0x337393)
  for m in range(176):
   b(r.uniform(0,54),.21,r.uniform(1,13),r.uniform(.26,2.12),.029,.09,r.choice([0x77abab,0xe09367,0xc26443]))
  b(3.12,0,4,4.27,3.1,4.2,0x434b52)
  pavilion(g,3.27,3.1,4.36,3.9,0xb33d1d)
  pavilion(g,3.61,6.5,4.67,3.2,0xab361b)
  b(5.16,9.12,6,.16,2.36,.2,0x493a2e)
 elif k=='25k':
  b(-5,0,3,38,7,6,0x9a5141)
  for y in [1.2,3.4,6.21,6.63,6.95]:
   b(-5,y,2.69,38,.187,6.5,0xffeed6 if y>6.8 else 0xb17b59)
  for u in range(13):
   x=-4+u*2.93
   for y in [1.47,3.88]:
    b(x,y,2.91,1.94,2.04,.13,0xffb14b,.69)
    for j in range(5):b(x+j*.46,y,2.82,.077,2,.15,0x532e29)
    for j in [0,.9,1.46,1.91]:b(x,y+j,2.78,2,.099,.17,0x523631)
   b(x-.58,0,2.61,.47,6.72,.56,0xc8875e)
  b(3.5,0,1.77,4.5,11.25,4.3,0xad6048)
  for y in [5.5,7.1,10.67,11.1]:
   b(3.24,y,1.54,5,.23,4.78,0xd2d0cb)
  for r1,c in [(1.48,0x513621),(1.29,0xffd477)]:
   for i in range(-16,16):
    width=sqrt(1-((i+.5)/16)**2)*r1
    b(5.73-width,9+i*r1/16,1.45+r1*.13,width*2,r1/16,.235,c,.66)
  b(5.68,8.95,1.49,.12,1.01,.15,0x3d271b)
  for n in range(6):b(5.71+n*.112,8.93-.085*n,1.47,.16,.15,.13,0x3d281a)
  for u in range(11):
   b(3.25+u*.216,11.26+u*.27,1.56+u*.206,4.97-u*.432,.297,4.83-u*.412,0xe4eaff if u%3==0 else 0x344260)
  b(5.67,13.86,3.71,.13,1.08,.14,0xffcf48)
  tree(g,.3,0,.81,9.57,r,True);tree(g,10.8,0,2.16,6.65,r,True)
 elif k=='df4d':
  for u in range(37):
   for j in range(4):
    h=1.46+.59*j+.8*sin(u*.44+j)
    b(u*1.47-6,0,3+j*2.05,1.49,h,2.1,[0xe9a149,0xc57c45,0xae6245,0xa05443][j])
  for i,x in enumerate((3,8.8,16,20,26,37)):
   z=1.2+i*1.12;h=10-i*.59
   b(x-.16,0,z,.32,h,.39,0xeee4ce)
   b(x-.37,h-.35,z-.19,.73,.73,.94,0xede9d5)
   for k0 in range(3):
    a=k0*pi*2/3+i*.81+.21
    for f in range(30):
     dx=(f+1)*.112
     wh=.35-.0051*f
     b(x+dx*cos(a)-wh*.5,h+dx*sin(a)-wh*.5,z-.22,wh,wh,.14,0xe7dfd4 if f<27 else 0xb43c27)
 else:
  for u in range(83):
   x=u*.72-9
   h=4.4+2.6*sin(x*.37)+1.9*cos(x*.73)
   b(x,0,10,.76,h,3.42,0x575a79)
   b(x,h,10,.76,.21,3.42,0xf3e6d7)
   if u%2:
    for j in range(6):
     w=1.64-.21*j
     b(x-w*.5,h+.31*j,9,w,.33,1.3,0x233547 if j<5 else 0xc9d6e6)
def make(k):
 r=Random(k+'mc.r1')
 far=Geo();near=Geo()
 ridge(far,k,r);foreground(near,k,r)
 if k in ('hxd1d','25g','25b','25k','df4d'):rural(near,k,r)
 elif k in ('sz11','dg2','hz19','wzs1','cd18','gz3'):
  from metro import build
  build(near,k)
 else:
  from industry import build
  build(near,k)
 return far,near
