"""Projected hand-painted vignettes. Coordinates in a 1920 × 1080 ink camera."""
from PIL import Image, ImageDraw
from math import *
import random
def paint_city(k):
 z=3
 bg=Image.new('RGBA',(720*z,630*z))
 d=ImageDraw.Draw(bg)
 def flat(a):return tuple(round(i*z)for i in a)
 def pt(ar):return [flat(p)for p in ar]
 def line(ar,c,w=1.4):d.line(pt(ar),c,max(1,round(w*z)),joint="curve")
 def poly(ar,c):d.polygon(pt(ar),c)
 def box(a,b,c,e,h):d.rectangle(flat((a,b,c,e)),h)
 def oval(a,b,c,e,h):d.ellipse(flat((a,b,c,e)),h)
 rnd=random.Random(363)
 ink='#13232B'; ivory='#FFE6A9';stone='#4B5C59'; red='#BE3921';fir='#173232';dark='#0B1A23';sun='#FCBC53'
 if k=='gz18':
  # Canton Tower. Twisted ruled generators, core, observation decks and antenna.
  for n in range(2):
   for i in range(35):
    a=rnd.randrange(665)
    b=rnd.randrange(12,43)
    h=rnd.randrange(48,149) if n==0 else rnd.randrange(20,74)
    c=('#64746CB2','#3D5250C4')[n];v=589-h
    box(a,v,a+b,583,c)
    line([(a+b*.5,v-8),(a+b*.5,v)],c)
    for j in range(7):
     xx=rnd.randrange(a,a+b)
     yy=rnd.randrange(v,575)
     line([(xx,yy),(xx+3,yy)],'#D9A07EBF',.85)
  cx=220;top=179;bot=582;half=58
  def side(t):return sqrt((t*1.20-.51)**2+.293**2)*96
  def yp(t):return top+(bot-top)*t
  # Layered, tapered transmitter.
  for w,hi in ((2,44),(4,72),(6,100),(10,127),(14,149)):
   box(cx-w,hi,cx+w,top,ink)
   for yi in range(hi,top,13):box(cx-w,yi,cx+w,yi+3,red)
  oval(cx-3,40,cx+3,46,red)
  # Pale open lattice through a shadowed core.
  q=[(cx-side(i/36),yp(i/36))for i in range(37)]
  poly(q+[(2*cx-x,y)for x,y in reversed(q)],'#F9DCBBDD')
  for flip in (-1,1):line([(cx+flip*(x-cx),y)for x,y in q],ink,3.)
  box(cx-16,top,cx+16,bot,stone)
  for s in range(-6,7):
   t=s*pi/12
   line([(cx+side(0)*sin(t+1.14),top),(cx+side(1)*sin(t-1.18),bot)],ink,2)
   line([(cx+side(0)*sin(t-1.14),top),(cx+side(1)*sin(t+1.18),bot)],'#374442D8',1.2)
  for i in range(35):
   t=i/34; y=yp(t);w=side(t)
   line([(cx-w,y),(cx,y+2),(cx+w,y)],'#192828E2',1.6)
  for t in (0,.075,.1,.125,.68,.93):
   y=yp(t);w=side(t)+1
   box(cx-w,y-1,cx+w,y+3,ink);box(cx-w+2,y,cx+w-2,y+1,ivory)
  for i in range(-4,5):oval(cx+i*12-4,top-9,cx+i*12+4,top-3,ink)
  for i in range(3):
   x=408+67*i
   poly([(x,561),(x+6,373+i*29),(x+29,303+i*29),(x+31,558)],stone)
   line([(x+9,472),(x+29,312+i*29)],ivory,1.6)
  box(0,562,720,584,ink);box(0,566,720,569,sun)
  for j in range(80):
   x=rnd.randrange(710)
   line([(x,581),(x+3,581)],ivory,1.)
 if k=='cd18':
  # Anshun Bridge silhouette; layered eaves, suspended lanterns and three stone arches.
  for n in range(3):
   x=70+208*n
   for dy,col in [(0,dark),(-3,stone),(-7,'#C59C6F'),(-11,ink),(-14,stone)]:
    line([(x+98*cos(i*pi/50),566+dy-53*sin(i*pi/50))for i in range(51)],col,4.5)
   box(x+90,506,x+116,569,ink)
   for j in range(4):box(x+87-j,546+j*6,x+119+j,550+j*6,stone)
  box(0,468,719,501,ink)
  for j in range(3):box(0,472+9*j,719,475+9*j,('#F2C887','#A95F3F',stone)[j])
  for x in range(1,716,13):box(x,456,x+3,477,dark)
  box(0,462,719,466,red)
  def room(cx,y,w,h):
   x=cx-w*.5
   box(x,y,x+w,y+h,ink);box(x+1,y+h*.31,x+w-1,y+h-4,ivory)
   for b in range(round(x+1),round(x+w),8):
    box(b,y,b+2,y+h,red)
    box(b,y+h*.6,b+6,y+h*.63,dark)
   for b in range(round(x),round(x+w),25):
    box(b,y,b+4,y+h,dark)
    line([(b,y+h-12),(b+12,y+h)],ink,1.6)
    line([(b,y+h-12),(b-12,y+h)],ink,1.6)
   box(x,y+h-6,x+w,y+h,dark)
  def attic(cx,y,w):
   for s in [-1,1]:
    u=w*.5
    pts=[(cx,y-30),(cx+u*s*.48,y-29),(cx+u*s*.55,y-24),(cx+u*s*.65,y-18),(cx+u*s*.76,y-14),(cx+u*s*.9,y-12),(cx+u*s,y-22),(cx+u*s*.97,y-10),(cx+u*s*.8,y-1),(cx,y)]
    poly(pts,ink);line(pts[:7],fir,2.8);line(pts[7:],red,2.6)
    line([(cx,y-30),(cx+u*.48*s,y-33),(cx+u*.52*s,y-38)],ink,3.5)
    for n in range(10):
     a=n*u/19*s
     line([(cx+a,y-24),(cx+1.29*a,y-5)],stone,1.2)
    x=cx+u*s*.86
    line([(x,y-5),(x,y+17)],dark,1.2)
    oval(x-5,y+1,x+5,y+14,red);line([(x,y+1),(x,y+14)],'#FFAA4A',2.3)
    line([(x,y+12),(x,y+22)],red)
  room(350,407,700,60)
  for x,base,wide in [(93,405,174),(460,405,174),(639,405,178)]:
   attic(x,base,wide);room(x,base-61,114,33);attic(x,base-60,150)
  room(273,392,168,76);attic(273,405,230);room(273,321,135,55)
  attic(273,335,198);room(273,275,96,35);attic(273,284,147)
  for x in range(6,700,36):
   oval(x-6,473,x+6,489,red);box(x-1,488,x+1,496,red)
  line([(0,567),(686,567)],fir,2)
  for i in range(90):
   x=rnd.randrange(686);y=rnd.randrange(568,592)
   line([(x,y),(x+rnd.randrange(10,43),y)],(stone,ink,ivory,red)[i%4],.7)
 return bg.resize((720,630),Image.Resampling.LANCZOS)
