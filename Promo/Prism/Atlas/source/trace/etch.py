"""CUT LINE | lit architectural drafting sections behind a moving MTR train.
Run from the project root with PYTHONPATH as in ../BRIEF.md. This uses the
same G-buffer, optics, lighting rig and original glass shader as PRISM.
"""
from prism import *
from pathlib import Path
import math,os
src=Path(__file__).resolve().parent
work=Path(os.getenv('ATLAS_TMP','/tmp/patlas'))/'trace';work.mkdir(parents=True,exist_ok=True)
libfile=work/'glaze.so'
rp=src.parents[2]
if not libfile.exists() or libfile.stat().st_mtime<(src/'glaze.cpp').stat().st_mtime:
 sp.run(['g++','-O3','-ffast-math','-fopenmp','-march=native','-std=c++17','-I',str(rp/'source'),'-I',str(rp/'Review/source'),'-shared','-fPIC',str(src/'glaze.cpp'),'-o',str(libfile)],check=True)
ds=ct.CDLL(str(libfile))
ds.engrave.argtypes=[imptr]*5+[ct.c_float]*5+[ct.c_int]*2
ds.reveal.argtypes=[imptr,imptr,ct.c_float]
ds.engrave.restype=ds.reveal.restype=None
tint={'df4b':'#FFAF58','df8b':'#FE875C','fs2':'#FF7464','km1':'#FF7C74','cq1':'#FF724F','sx1':'#F57C70','csm':'#FF9654','jh1':'#FAAE4F','sh11':'#FE7A59','ss4g':'#FEB952'}
# Engraving ink. The sheet runs wider than frame for parallax.
wht='#E1F8FF';ice='#6BE4FE';nav='#05283E';cool='#3E9FCB';deep='#031423'
def panel():
 a=np.zeros((1120,2432,4),'u1')
 s=sk.Surface.MakeRasterDirect(sk.ImageInfo.Make(2432,1120,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kOpaque_AlphaType),a)
 v=s.getCanvas();v.clear(sk.ColorBLACK);v.translate(256,0)
 return a,s,v
wall,sw,cw=panel();sheet,ss,cs=panel();flare,sf,cf=panel()
def ink(c,a=1,t=0):
 return sk.Paint(Color=ccol(c,a),Style=(sk.Paint.kStroke_Style if t else sk.Paint.kFill_Style),StrokeWidth=t,AntiAlias=True)
def seg(x,y,u,v,c=ice,t=1.6,a=.8):
 page.drawLine(x,y,u,v,ink(c,a,t))
def boxx(x,y,w,h,c=ice,t=1.6,a=.8,fill=None):
 r=sk.Rect.MakeXYWH(x,y,w,h)
 if fill:page.drawRect(r,ink(fill))
 if c:page.drawRect(r,ink(c,a,t))
def circle(x,y,r,c=ice,t=1.5,a=.8,fill=None):
 if fill:page.drawCircle(x,y,r,ink(fill))
 if c:page.drawCircle(x,y,r,ink(c,a,t))
def chain(ps,c=ice,t=1.8,a=.88,loop=False,fill=None):
 p=sk.Path();p.moveTo(*ps[0])
 for pt in ps[1:]:p.lineTo(*pt)
 if loop:p.close()
 if fill:page.drawPath(p,ink(fill))
 if c:page.drawPath(p,ink(c,a,t))
def profile(ps,c=wht,t=3,a=.89):
 chain(ps,deep,t+6,1);chain(ps,c,t,a)
def dim(x1,y1,x2,y2,c=cool,o=.81):
 seg(x1,y1,x2,y2,c,1.3,o)
 for x,y in [(x1,y1),(x2,y2)]:
  seg(x-6,y+7,x+6,y-7,c,2,o);seg(x-4,y-5,x+5,y+5,c,1.2,o)
def circlept(x,y,r,a):
 return (x+cos(a)*r,y+sin(a)*r)
def bolts(x,y,r,count=24,size=3,c=wht):
 for m in range(count):
  a=m*2*pi/count
  circle(*circlept(x,y,r,a),size,c,1.6,.74,deep)
def ticks(x,y,r,count=96,phase=0,start=0,end=tau,c=cool):
 for m in range(count):
  a=m*(end-start)/count+start+phase
  seg(*circlept(x,y,r,a),*circlept(x,y,r+(15 if m%5==0 else 6),a),c,1.35,.94)
def saw(x,y,w,h,step=9,c=cool):
 for u in np.arange(0,w-h,step):seg(x+u,y+h,x+u+h,y,c,1.25,.87)
def slab(x,y,w,h=11,c=wht):
 boxx(x,y,w,h,c,1.9,.94,nav)
 saw(x,y+1,w,h-2,10)
 seg(x,y+h+4,x+w,y+h+4,cool,1.35)
def windows(x,y,w,h,n,rows=3,c=ice):
 boxx(x,y,w,h,c,1.5,.89,deep)
 for i in range(1,n):
  z=x+w*i/n
  seg(z,y,z,y+h,c,2.15 if i%5==0 else 1,.96 if i%5==0 else .57)
  if i%8==5:seg(z+3,y+h*.2,z+w/n-3,y+h*.2-(w/n-6),wht,1,.79)
 for i in range(1,rows):
  z=y+h*i/rows;seg(x,z,x+w,z,c,1.3,.7)
def stairs(x,y,u,v):
 n=round(abs(u-x)/8)
 w=(u-x)/n;h=(v-y)/n
 chain([(x,y-34),(u,v-34),(u,v+12),(x,y+12)],ice,1.4,.88,True,nav)
 for j in range(n):
  a=x+j*w;b=y+j*h
  seg(a,b,a+w,b,wht,1.6);seg(a+w,b,a+w,b+h,wht,1.5)
  if j%5==0:seg(a,b,a,b-32,ice,1.1,.67)
 seg(x,y-34,u,v-34,amber,3,.97)
def roof(f,x1,x2,n,h=26,c=wht):
 dx=(x2-x1)/n
 ps=[(x1+dx*i,f(x1+dx*i)) for i in range(n+1)]
 lower=[(x,y+h) for x,y in ps]
 chain(ps+list(reversed(lower)),cool,1.45,.8,True,deep)
 for (x,y),(u,v) in zip(ps,ps[1:]):
  z=(x+u)/2;b=(y+v)/2+h
  chain([(x,y),(z,b),(u,v)],ice,1.7,.97)
  circle(z,b,1.6,wht,1.2,.98)
 chain(lower,ice,2.1,.95);profile(ps,c,3.3)
 chain([(x,y-8)for x,y in ps],c,1.2)
def i_steel(x,y,w,h,c=ice):
 boxx(x,y,w,h,c,1.6,.87,nav)
 for z in (x+4,x+w-4):seg(z,y,z,y+h,c,1.1,.71)
 for z in (y,y+h-6):
  boxx(x-4,z,w+8,6,wht,1.45,.92,nav)
def gantry(x,y,h,spread=54):
 w=19;i_steel(x-w*.5,y,w,h)
 for i in range(1,int(h/37)):
  yy=y+i*37
  seg(x-w*.45,yy-37,x+w*.45,yy,ice,1.2)
  seg(x-w*.45,yy,x+w*.45,yy-37,ice,1.2)
 seg(x-spread,y,x+spread,y,wht,5)
 chain([(x-spread,y),(x,y+spread*.59),(x+spread,y)],ice,2)
def grid(k):
 global page
 page=cw;cw.clear(sk.ColorBLACK);cs.clear(sk.ColorBLACK);cf.clear(sk.ColorBLACK)
 rand=random.Random(k)
 # Axes and marks parallel to the trajectory, accompanied by construction lines.
 for y in [97,130,181,650,716,776]:
  seg(-200,y,2100,y,cool,1.1,.56)
 for x in range(-192,2112,64):
  seg(x-5,776,x+5,776,wht,1.5,.8);seg(x,770,x,782,wht,1.5,.8)
  seg(x,173,x,189,ice,1.35,.86)
 x0=rand.randint(0,100)
 for x in range(-175+x0,2140,212):
  dim(x,112,x,771,ice,.45)
  for y in [130,180,651]:
   circle(x,y,4,ice,1,.66,nav)
  dim(x,150,x+212,150)
  seg(x,182,x+212,768,cool,1,.53)
  for m in range(22):
   y=120+30*m;seg(x,y,x+7,y,cool,1.1,.62)
 # Receding ceiling grid and lattice at the far side of the track.
 for j in (0,6,14,21,49,58,90,112,152,173,222):
  seg(-200,j-45,2130,170+j*.25,ice,1.35,.55)
 for i in range(19):
  x=-165+i*129
  seg(x,-90,x+169,204,cool,2)
  seg(x+12,-90,x+181,204,cool,1)
 # Broken light levels around the lower section.
 for y in range(562,710,7):
  length=rand.randint(133,710)
  x=rand.randint(-120,332)
  seg(x,y,x+length,y,ice,1.8 if y%3==0 else 1,.43)
 page=cs
def wiretower(x,y,h):
 n=11
 for i in range(n):
  a=i/n;b=(i+1)/n
  for s in (-1,1):
   seg(x+s*(13+a*a*38),y+h*a,x+s*(13+b*b*38),y+h*b,wht,2.4)
   seg(x+s*(13+a*a*38),y+h*a,x-s*(13+b*b*38),y+h*b,ice,1.1)
   seg(x+s*(13+a*a*38),y+h*a,x-s*(13+a*a*38),y+h*a,cool,1.1,.86)
 for z,d in [(y,74),(y+66,91),(y+127,80)]:
  chain([(x-d,z+21),(x-11,z),(x+11,z),(x+d,z+21),(x-d,z+21)],ice,2.5,.93)
  for u in (x-d,x+d):
   seg(u,z+21,u,z+52,wht,2.4)
   for i in range(5):seg(u-5,z+25+i*5,u+5,z+25+i*5,ice,1.7)
   for s in [-1,1]:
    chain([(u+s*j*21,z+52+31*sin(pi*j/16))for j in range(17)],cool,1.3,.94)
def foshan():
 # The station section is stacked rather than a two-dimensional city badge.
 for x in range(-130,1100,122):
  for y in (235,393,536):i_steel(x,y,14,116)
 for y in [220,368,515,654]:slab(-175,y,1290,15)
 for j,y in enumerate((368,515,654)):
  for i in range(2):
   x=i*362+31
   if j%2:x+=45
   stairs(x,y,x+192,y-129)
   seg(x+200,y-115,x+317,y-115,ice,4)
   windows(x+212,y-101,97,96,5,2)
  for x in range(-120,880,102):
   seg(x,y-116,x+69,y-116,wht,3.5,.89)
 for z in (261,410,562):
  for x in range(-20,605,24):
   circle(x,z,1.6,cool,1.1,.69)
 for y in (213,508,647):
  seg(-40,y,740,y,amber,3,.9)
def kunming():
 # Transfer underneath the fan-shaped hall. A stalk splits into the roof ribs.
 for i in range(4):
  x=27+i*419
  windows(x,395,419,170,24,8)
  for j in range(-8,9):
   a=j/8
   ps=[(x+209+(185*a)*(q**1.6),530-243*q+48*a*a*q*q)for q in np.linspace(0,1,30)]
   chain(ps,ice,1.5,.80)
  i_steel(x+198,450,21,118,wht)
  for d in [-1,1]:
   profile([(x+209,461),(x+209+21*d,409),(x+209+116*d,303)],ice,3)
  roof(lambda t:287-85*cos((t-x-209)*pi/419)**2,x,x+419,21,41)
 slab(-199,568,1500)
 for z in [5,57,127,192]:
  seg(-47,610+z*.17,722,610+z*.17,ice,1.35)
 for x in [137,569]:
  stairs(x,566,x+118,645)
 seg(-30,582,851,582,amber,4)
def chongqing():
 global page
 page=cw
 # Wire contours of a steep valley, with terraces of staggered blocks.
 for n in range(16):
  chain([(u,264+89*sin(.007*u+.4)+26*sin(.016*u)+7*sin(.056*u)+6*n+.43*n*sin(.014*u))for u in range(-120,1860,5)],ice,1.1,.75)
 for j in range(-5,15):
  x=j*60;y=340+104*sin(.009*x)+32*cos(.28*j)
  windows(x,y,58,595-y,3,12)
 page=cs
 for x in [-67,207,481,755]:
  i_steel(x,519,35,260)
  chain([(x-50,508),(x+10,581),(x+25,581),(x+85,508)],wht,4,.94,True,nav)
  for j in range(7):
   u=x-44+j*19;seg(u,518,x+12+1.55*j,567,ice,1.5)
  windows(x-122,405,274,74,14,3)
  for q in (x-81,x+106):
   i_steel(q,314,13,90)
   chain([(q-33,299),(q+7,342),(q+41,299)],ice,2.4)
  roof(lambda t:303-58*max(0,1-((t-x-15)/137)**2)**.5,x-122,x+152,18,16)
 slab(-160,479,1200,33)
 for i in (397,474):seg(-125,i,960,i,amber,3.5,.96)
def shaoxing():
 # Old stone arches with an underground island below, drawn in vertical section.
 for m in range(10):
  x=-76+m*97
  y=270+22*sin(m*2)
  windows(x,y,95,95,6,3)
  chain([(x-5,y+8),(x+5,y-9),(x+46,y-32),(x+91,y-12),(x+103,y+6),(x+84,y+2),(x+46,y-17),(x+8,y+7)],wht,2.5,.89,True,nav)
  for u in (x,x+93):i_steel(u,y+5,6,75)
 for x,r in [(186,169),(-83,94),(495,125)]:
  for k in range(4):
   half=[(x+r*cos(t),479-(r-28+k*12)*sin(t)*.8)for t in np.linspace(0,pi,45)]
   if k==0:chain(half,wht,4,.98,False,deep)
   else:chain(half,ice,1.7,.9)
  for t in np.linspace(0,pi,30):
   a=x+r*cos(t);b=479-r*sin(t)*.8
   seg(a,b+18*sin(t),a,b-6*sin(t),ice,1.4)
 for i in range(4):
  y=475+i*6;seg(-60,y,960,y,amber if i==0 else ice,2.4 if i==0 else 1.2,.73)
 slab(-40,516,1100,18);slab(-40,642,1100,12)
 for x in range(-22,850,211):
  windows(x,554,180,85,7,1);i_steel(x+188,534,14,107)
  seg(x,542,x+184,542,wht,4)
def airport():
 # Airfield tower, triangular hangers and the airport interchange footbridge.
 x=113
 chain([(x-44,590),(x-21,353),(x+21,353),(x+41,590)],ice,2,.87,True,deep)
 for q in range(-3,4):
  seg(x+q*6,354,x+q*11,590,ice,1.2)
 for y,w,d,h in [(321,72,36,35),(264,57,46,55),(252,68,64,11)]:
  chain([(x-w,y),(x+w,y),(x+d,y+h),(x-d,y+h)],wht,2.2,.95,True,nav)
  for j in range(-4,5):seg(x+w*j/5,y,x+d*j/5,y+h,ice,1.5,.88)
 for j,h in enumerate([24,41,70,46,28]):
  u=x-33+j*15;seg(u,251,u,251-h,ice,1.7);circle(u,251-h,2,amber,2)
 # Two storeys of the steel terminal.
 windows(-70,524,1020,111,39,5)
 windows(-70,448,1020,63,43,3)
 roof(lambda t:427-21*sin(t*.006),-115,1250,49,22)
 for x in range(-100,900,216):
  i_steel(x,521,19,121)
  chain([(x-57,439),(x+8,509),(x+73,439)],wht,3,.86)
 for y in [512,643]:slab(-150,y,1250,10)
 seg(-140,508,1140,508,amber,4)
 # The distant ramp departs from the control tower.
 page.save();page.translate(297,339);page.rotate(-13)
 sh=[(-104,-53),(-87,-52),(-52,-13),(-25,-11),(-61,-59),(-49,-60),(29,-13),(77,-12),(99,-5),(104,0),(88,4),(37,6),(-34,43),(-46,43),(-12,6),(-63,1),(-95,-7),(-115,-26),(-107,-27),(-86,-21)]
 chain(sh,wht,2.3,.97,True,nav)
 seg(-55,-8,87,-3,amber,3.2,.93)
 for z in range(-47,71,7):circle(z,-5,1.3,wht,1.2,.94)
 for z in [-67,-39]:seg(z,-7,z-177,-7,cool,1.2,.8)
 page.restore()
def jinhua():
 # Offset wave section over a pair of central platforms.
 for j in range(19):
  ps=[(x,256+j*6+52*sin((x+j*1.7)*.015)+28*sin(.009*x+.06*j))for x in range(-175,1248,6)]
  chain(ps,ice if j%5 else wht,1.4 if j%5 else 2.7,.82)
 for x in range(-147,1150,223):
  i_steel(x,417,23,95)
  for j in range(6):
   q=x+11
   chain([(q-85-j*3,399),(q,467+j*4),(q+85+j*3,399)],ice,1.35)
  seg(x+38,436,x+207,436,wht,4)
  seg(x+46,446,x+201,446,cool,1.7)
  windows(x+36,456,167,56,10,2)
 slab(-200,396,1300);slab(-200,515,1300,16)
 for x in (29,408,785):
  windows(x-41,548,299,106,14,3)
  stairs(x+226,542,x+52,652)
  i_steel(x+281,534,15,121)
 slab(-200,657,1458,12)
 for y in [386,546]:seg(-100,y,1380,y,amber,3.1,.91)
def shanghai():
 # Elevated glass canopy, island section and suspended concourse.
 for x in [233,823,1413]:
  for d in [86,99,118]:
   i_steel(x-d,537,8,179);i_steel(x+d,537,8,179)
  windows(x-257,446,514,86,23,3)
  for u in (-1,1):
   seg(x+u*99,582,x+u*259,534,wht,3)
   seg(x+u*70,520,x+u*166,452,ice,3)
   for j in range(9):
    z=129+j*14;seg(x+u*z,533,x+u*z,570-j*4,ice,1.5)
   i_steel(x+u*139-8,296,16,123)
  for j in range(-6,7):
   z=x+j*37
   seg(z,236+.0021*(37*j)**2,z,420,ice,1.45,.7)
  for j in range(7):
   chain([(x+225*cos(t),374-(177-j*9)*sin(t))for t in np.linspace(0,pi,55)],ice,1.55 if j%3 else 2.9,.86)
  roof(lambda z:365-187*sqrt(max(0,1-((z-x)/293)**2)),x-293,x+293,30,24)
 slab(-80,532,1333);slab(-80,416,1333,20)
 seg(-84,408,1017,408,amber,5)
def engine():
 # V-block section, alternating gas and exhaust paths, piston pins and crank.
 # Coordinates are local to each bank centreline.
 for x in range(-35,1231,118):
  windows(x,229,104,66,8,1)
  for y in (217,212,301):seg(x,y,x+110,y,cool,1.5,.96)
 page.save();page.translate(235,529);page.scale(.83,.83)
 for dr in [-1,1]:
  page.save();page.rotate(34*dr)
  boxx(-59,-326,118,199,wht,3,.87,deep)
  for a in [-1,1]:
   boxx(63*a-4,-357,11,251,ice,2,.91,nav)
   for y in range(-336,-143,12):seg(60*a,y,80*a,y+15,ice,1.7)
   boxx(32*a-6,-401,13,79,ice,2,.92,deep)
   for y in range(-397,-352,7):seg(32*a-14,y,32*a+14,y+4,wht,2)
  boxx(-79,-350,158,28,wht,3,.88,nav)
  saw(-79,-348,158,24,13)
  boxx(-12,-365,24,43,amber,2,.87,deep)
  boxx(-55,-260,110,109,wht,3,.98,nav)
  for y in range(-248,-176,11):
   seg(-55,y,55,y,amber if y==-248 else ice,3,.93)
  chain([(-28,-162),(22,-162),(17,-33),(34,25),(-37,25),(-16,-37)],wht,2.8,.97,True,nav)
  seg(-7,-148,-7,-40,ice,2.2)
  for r in (23,12):circle(0,-162,r,amber,3,1,deep)
  profile([(-122,-301),(-122,-328),(-84,-366),(-48,-366)],ice,5)
  page.restore()
 for r in (115,100,88,76,48,16):
  circle(0,0,r,wht if r in (115,48) else ice,3,.89,deep)
 bolts(0,0,91,20,4,wht)
 ticks(0,0,115,80,c=amber)
 page.restore()
def blower():
 x=239;y=427
 for i in [0,14,26,45]:
  chain([(x,y-141+i),(x+89,y-218+i),(x+309,y-218+i)],ice if i else wht,2,.93)
 chain([(x,y+127),(x-68,y+191),(x-247,y+191)],wht,3)
 for v in (6,13,25):chain([(x,y+127-v),(x-68,y+191-v),(x-247,y+191-v)],ice,1.4,.92)
 for r in [184,170,139,125,100,50,26,16,10]:
  circle(x,y,r,wht if r in (170,125,16) else ice,2.6 if r>110 else 2,.92,nav if r==184 else deep)
 for j in range(8):
  a=j*tau/8
  for u in (a-.06,a,a+.06):
   seg(*circlept(x,y,51,u),*circlept(x,y,100,u+.12),ice,2.3)
 for j in range(24):
  a=j*tau/24
  chain([circlept(x,y,r,a+.31*(1-(r-50)/76)**2) for r in range(26,122,3)],wht,2,.98)
 for j in range(21):
  a=j*tau/21
  seg(*circlept(x,y,128,a),*circlept(x,y,138,a+.12),amber,2.4,.92)
 bolts(x,y,153,26,4);ticks(x,y,190,118,c=amber)
 dim(11,427,450,427,ice,.6);dim(239,190,239,648,ice,.55)
def electricity():
 global page
 page=cw;wiretower(102,219,489);wiretower(441,152,540)
 page=cs
 # Diamond current collector, visible linkages, insulators and collector strip.
 for u in [-38,264,591]:
  p=[]
  for j in range(29):
   p.append((u+j*12,227+35*sin(j*pi/28)))
  chain(p,wht,2.2,.76)
  for j in range(0,28,4):
   q=u+j*12;seg(q,p[j][1],q,285,ice,1.3,.92)
 seg(-144,285,1400,285,amber,4.6,.97)
 for x in (211,221):
  for s in (-1,1):
   for n in (-1,1):
    chain([(x,296+n*5),(x+s*148,431+n*5),(x,564+n*5)],deep,8,.98)
    chain([(x,296+n*5),(x+s*148,431+n*5),(x,564+n*5)],wht if x==221 else ice,3.5,.95)
 for x in (68,363):
  for r in (17,10,4):circle(x,431,r,amber,2,.98,nav)
 for x in (89,345):
  for yy in range(572,633,9):
   boxx(x-19,yy,38,6,ice,1.4,.96,nav)
  boxx(x-4,569,8,69,wht,2.0)
 profile([(106,327),(129,306),(171,293),(273,293),(320,306),(350,327)],ice,3.8)
 boxx(130,288,177,16,wht,2,.97,nav);saw(128,289,179,12)
 slab(46,555,368,13);slab(-178,641,1400,14)
def layout(k):
 global page,amber
 amber=tint[k]
 grid(k)
 if k in ('df8b','df4b','ss4g'):
  page=cw
  for x in range(-153,2040,473):gantry(x,132,610,206)
  for y in [139,153,666,675,689]:
   seg(-180,y,2139,y,ice,1.7)
  roof(lambda x:101+25*sin(x*.008),-159,2143,100,31)
  page=cs
 {'fs2':foshan,'km1':kunming,'cq1':chongqing,'sx1':shaoxing,'csm':airport,'jh1':jinhua,'sh11':shanghai,'df4b':engine,'df8b':blower,'ss4g':electricity}[k]()
 for x in (-6,481):
  dim(x,191,x,671,ice,.81)
  for y in range(195,668,16):
   seg(x-3,y,x+(10 if y%64==3 else 4),y,ice,1.1,.92)
 for y in [181,674]:
  dim(-7,y,479,y,ice,.74)
  for x in range(7,480,16):
   seg(x,y-4,x,y+(8 if x%64==7 else 3),ice,1.2,.87)
 cf.save();cf.translate(-256,0)
 cf.drawImage(ss.makeImageSnapshot(),0,0,sk.SamplingOptions(),sk.Paint(ImageFilter=sk.ImageFilters.Blur(6.,6.)))
 cf.restore()
def render(v,n):
 lo=480 if v=='short' else 2328
 count=96 if v=='short' else 192
 t=n+lo
 k,d,p,phase=detail(v,t)
 if n%24==0 or preview:layout(k)
 u=scanner(n,count)
 strength=smooth((min(u,1-u)-.02)/.25)
 hot=strong(n%24,10);cam=n%24-11.5
 travel.frame(k,d,p/len(sheets[v]),hot,t/60,6,u,.79)
 ds.engrave(pix,car(k),wall,sheet,flare,cam*2.15+13,cam*.26+.42*cos(n*.117),n*37.,u,hot,int(tint[k][1:],16),n*3)
 optic(0,n,count,1.03+.055*strength+.025*sin(pi*n/count)**2,1.38*cos(n*pi/count),781,489,.27*strength)
 if v=='short' and n<7:
  spare[:]=pix;ds.reveal(pix,spare,smooth((n+1)/7))
 stamp(v,'trace',t,lo,lo+count,True)
 return k
def run(v):
 N=96 if v=='short' else 192
 st=time.monotonic();refs={}
 if not preview:
  flags='-an -c:v libx264 -preset veryfast -crf 13 -threads 2 -filter_threads 1 -vf scale=out_color_matrix=bt709,format=yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -g 96 -video_track_timescale 60000'.split()
  wr=sp.Popen('ffmpeg -v error -nostdin -y -f rawvideo -pixel_format bgra -video_size 1920x1080 -framerate 60 -i -'.split()+flags+[str(work/(v+'.mp4'))],stdin=sp.PIPE)
 for i in range(N):
  if preview and i%24 not in (10,21):continue
  k=render(v,i)
  if i%24 in(10,21):
   save(work/f'{v}{i:03}.jpg',960)
   print(k,i,round(time.monotonic()-st,2),flush=True)
  if not preview:
   if i%24 in (0,10,16,21,23):refs[str(i)]=pix[::9,::9,2::-1].copy()
   wr.stdin.write(memoryview(pix))
 if not preview:
  wr.stdin.close();assert wr.wait()==0
  np.savez(work/(v+'.npz'),**refs)
if __name__=='__main__':
 preview='test' in sys.argv
 for v in ['short','all']:run(v)
