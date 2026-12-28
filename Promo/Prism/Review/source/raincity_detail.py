"""Distant landmark architectural shapes. All coordinates in the projected skyline."""
from math import sin,cos,pi
def landmark(ctx):
 i=ctx['i']
 b,office,line,poly,el,roof=[ctx[k]for k in 'b office line poly el roof'.split()]
 dark,blue,glass,gold,white,cyan,pink,cloud=[ctx[k]for k in 'dark blue glass gold white cyan pink cloud'.split()]
 def onion(x,y,w,h,k):
  # Bulb taper and highlighted ribs.
  for side in [-1,1]:
   path=[(x+side*u*w,y-v*h)for u,v in [(0,0),(.65,.01),(.89,.15),(1.,.34),(.87,.57),(.51,.74),(.16,.9),(0,1.05)]]
   poly(path,k if side>0 else glass);line(path[1:],gold,3)
   for scale in (.23,.49,.78):
    line([(x+(u-x)*scale,v)for u,v in path[1:]],cyan,1)
 def spire(x,y):
  line([(x,y),(x,y-35)],gold,3);line([(x-9,y-23),(x+9,y-23)],white,2)
 def arches(x,y,w,h,num):
  for j in range(num):
   a=x+j*w/num;z=w/(2*num)-3
   el(a+z,y,z,z,gold);b(a,y,2*z,h,gold)
   el(a+z,y,z-3,z-3,dark);b(a+3,y,2*z-6,h,dark)
   b(a+z,y-z+4,2,h+z-5,gold)
 if i==3:
  # Wuhan, Yellow Crane Tower.
  for level in range(5):
   y=539-level*62;w=155-level*18
   b(-w*.62,y,w*1.24,71,'#8e3030')
   arches(-w*.56,y+28,w*1.12,28,7)
   b(-w*.77,y+50,w*1.54,7,gold);b(-w*.77,y+47,w*1.54,3,white)
   for j in range(-3,4):b(j*w*.18-2,y+4,4,42,'#fd9a3d')
   roof(y,w,43 if level<4 else 56,'#a4361c')
  line([(0,243),(0,193)],white,4)
  for y in range(201,230,8):el(0,y,6,3,gold)
 elif i==4:
  # Harbin dome.
  b(-94,351,188,265,'#b05e3b');arches(-86,387,180,41,9)
  onion(0,351,100,125,'#10625e');spire(0,218)
  b(-101,351,202,8,gold);b(-104,431,208,6,white)
  for x in [-130,130]:
   b(x-33,452,66,147,'#974138')
   onion(x,450,39,58,'#126866');spire(x,385)
   arches(x-29,474,64,45,3)
  el(0,524,95,89,'#df8645')
  b(-98,524,196,88,'#df8645')
  arches(-75,530,156,73,3)
  el(0,466,21,21,dark);el(0,466,17,17,white);el(0,466,13,13,glass)
 elif i==5:
  # Urumqi bazaar tower and Tianshan ridges.
  poly([(-46,270),(46,270),(68,615),(-68,615)],'#d36837')
  for h in range(278,555,12):
   w=44+(h-270)/17
   b(-w,h,2*w,2,gold)
   for j in range(-5,6):line([(j*8,h),(j*8+4,h+5),(j*8,h+11)],'#7a3042',2)
  for y in [281,351,454,514]:
   w=51+(y-280)/15
   b(-w,y,2*w,13,blue);b(-w,y,2*w,2,cyan);b(-w,y+12,2*w,3,white)
  b(-43,211,86,62,'#c6531a');arches(-37,228,78,27,5)
  b(-56,257,112,8,gold);b(-51,209,102,6,white)
  el(0,210,40,22,glass);b(-2,160,4,37,gold)
  for x in (-137,139):
   onion(x,552,63,56,'#384884')
   b(x-62,554,124,61,'#bb5026');arches(x-56,577,115,32,5)
 elif i==6:
  # Wuhu Changjiang bridge.
  for x,s in [(56,1),(-187,.7)]:
   for k in range(1,14):
    for side in [-1,1]:
     line([(x,514-s*(65+13*k)),(x+side*s*(33+k*18),538)],(255,162+5*k,76),2)
   for side in [-1,1]:
    line([(x+47*side,620),(x+34*side,547),(x,526-s*210),(x,523-s*273)],glass,15)
    line([(x+47*side,620),(x+34*side,547),(x,526-s*210),(x,523-s*273)],cyan,4)
   el(x,523-s*273,5,5,pink)
  b(-309,538,890,19,dark);b(-309,537,890,3,white);b(-309,556,890,5,gold)
 elif i==7:
  # Xiamen twin sails.
  for x,scale in [(79,.90),(-84,1)]:
   pts=[]
   for z in range(350):
    u=z/350;w=72*(1-u**2.68);y=587-z*scale
    dx=x-u*40
    b(dx-w,y,w*2,2,glass if z%7<5 else cyan)
    b(dx-w,y,w*.45,2,dark if z%7<5 else blue)
    pts.append((dx+w,y))
    b(dx-w,y,4,2,gold)
   line(pts,white,4)
   for a in (.25,.42,.66):
    line([(x+a*72-40*t/350-a*72*(t/350)**2.68,587-t*scale) for t in range(350)],cyan,2)
