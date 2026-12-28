"""Shenzhen on the bay. Custom architectural lights in the deferred horizon map."""
from pathlib import Path
import os,sys,random
from math import *
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
here=Path(__file__).resolve().parent
for m in ('Velocity','Shift','Prism'):sys.path.insert(0,str(here.parents[2]/m/'source'))
def shenzhen():
 r=random.Random(8177)
 K=3;W=2000;H=1080
 colors=[(7,7,42),(32,28,98),(77,62,182),(176,97,180),(254,154,124),(234,106,117)]
 col=np.array([np.interp(np.arange(1080),[0,200,303,446,601,640],ch) for ch in zip(*colors)]).T
 im=Image.fromarray(col[:,None,:].astype('u1')).resize((W*K,H*K))
 d=ImageDraw.Draw(im)
 def path(a,c,w=1):d.line([(int(x*K),int(y*K)) for x,y in a],fill=c,width=round(K*w),joint='curve')
 def face(a,c):d.polygon([(int(x*K),int(y*K))for x,y in a],fill=c)
 def rect(x,y,w,h,c):d.rectangle((round(K*x),round(K*y),round((x+w)*K),round((y+h)*K)),c)
 def circle(x,y,z,c,w=1):d.ellipse((int(K*(x-z)),int(K*(y-z)),int(K*(x+z)),int(K*(y+z))),outline=c,width=round(w*K))
 for i in range(280):
  x=r.randrange(2000);y=r.randrange(430)
  rect(x,y,.5,.5,'#afcff0')
 for l in (0,1):
  for j in range(71):
   x=r.randrange(2020);w=r.randrange(19,61);y=r.randrange(293 if x>665 else 461,551)+l*48
   b=r.choice(['#584b91','#886092','#615997'] if not l else ['#2d345c','#202954','#222555'])
   rect(x,y,w,651-y,b)
   path([(x,y+60),(x,y),(x+w,y),(x+w,y+69)],r.choice(['#92ebff','#fc84ce','#fbb283','#c5adff']),1.5)
   for yy in range(y+6,640,6):
    for xx in range(x+4,x+w-2,6):
     if r.random()>.71:rect(xx,yy,3,1.6,r.choice(['#9899d2','#997dce','#faaf83','#fea280']))
 # Four silver corner blades sweep into the pointed crown of Ping An.
 x=350;top=294
 face([(x,top),(x-19,top+56),(x-38,633),(x+37,633),(x+22,top+56)],'#142359')
 face([(x,top),(x+22,top+56),(x+37,633),(x+6,633)],'#3160aa')
 for i in range(70):
  y=top+58+i*4;w=19+.057*(y-352)
  path([(x-w,y+2),(x+3,y),(x+w,y+2)],r.choice(['#3877c7','#73b8ed','#243774','#5294da']),1)
  for j in range(6):
   if r.random()>.5:rect(x-w+2+w*j/3,y+1,3,1.4,r.choice(['#94eaff','#ffdb9c','#bfc5ff']))
 for a,b in [(-18,-37),(-14,-28),(-2,-3),(2,7),(15,26),(20,36)]:
  path([(x,top),(x+a,top+57),(x+b,635)],'#91ecff',2.5 if abs(a)>16 else 1.3)
 for i in range(6):
  w=20+i*3; y=355+i*47
  path([(x-w,y+1),(x+2,y-2),(x+w,y+2)],'#ebf8ff',1.86)
 rect(x-2,top-1,4,4,'#ff7858')
 # Curved diamond exoskeleton of the Spring Bamboo.
 x=453
 def edge(t):return 36*(1-(1-t)**2.27)**.68*(1-.2*t)
 def vertex(t,a):return x+edge(t)*sin(a),398+t*226+cos(a)*4
 face([vertex(j/100,-pi/2)for j in range(101)]+[vertex(j/100,pi/2)for j in range(100,-1,-1)],'#132958')
 for j in range(3,100):
  path([vertex(j/100,-1.53+a*.153)for a in range(21)],('#a966be' if j%3==0 else '#403b9f'),1.3)
 for s in (-1,1):
  for j in range(22):
   pts=[]
   for i in range(101):
    t=i*.01;a=(s*t*4+j*.5+pi)%(2*pi)-pi
    if abs(a)<pi/2:pts.append(vertex(t,a))
    elif len(pts)>1:path(pts,'#ffb9df',1);pts=[]
    else:pts=[]
   if pts:path(pts,'#f5b3ea',1)
  path([vertex(j/100,s*pi/2)for j in range(101)],'#fff0d1',2)
 # The waterfront wheel.
 x=242;y=527;z=64
 for a in [-1,1]:path([(x,y),(x+39*a,637)],'#4d5892',5)
 for a in range(36):
  u=a*pi/18;v=(x+z*cos(u),y+z*sin(u))
  path([(x,y),v],'#8cbde9',.8);circle(*v,2.4,'#ffe3b6',2.6)
 for r0 in (z-5,z):circle(x,y,r0,'#fac2e2',1.8)
 circle(x,y,5,'#fff6c9',4)
 for y in [614,627,632,637,640]:
  rect(0,y,2000,3,'#071a4b')
  for x in range(0,2000,8):
   rect(x,y,6,1.9,r.choice(['#ffdaa3','#73bfff','#ff9d8c','#ffcc82']))
 im=im.crop((0,0,W*K,645*K)).resize((W,645),Image.Resampling.LANCZOS)
 a=np.asarray(im).astype('f')
 g=Image.fromarray(np.clip((a-135)*1.95,0,255).astype('u1'))
 a+=.6*np.asarray(g.filter(ImageFilter.GaussianBlur(4)))+.64*np.asarray(g.filter(ImageFilter.GaussianBlur(10)))
 ter=np.zeros((H,W,3),dtype='u1');ter[:645]=np.clip(a,0,255)
 for i in range(435):
  row=np.roll(a[644-int(i*.92)],int(r.gauss(0,4+i*.023)),0)
  ter[i+645]=np.clip(row*r.uniform(.14,.46)+[0,4,12],0,255)
 return ter
if __name__=='__main__':
 import prism as p
 out=Path(os.getenv('WASH_TMP',str(Path(os.getenv('TRIAL_TMP','/tmp/prism-firstwatch'))/'wash')))/'sz';out.mkdir(parents=True,exist_ok=True)
 art=shenzhen()
 k,d,_,_=p.detail('short',624)
 start=int(d*2.15+36)
 p.travel.sky[:,(np.arange(2000)+start)%8192]=art
 for i in [12]+[j for j in range(24)if j!=12]:
  n=624+i
  p.travel.local('short',n)
  p.stamp('short','window',n,576,672,True)
  a=np.ascontiguousarray(p.pix[:,:,2::-1])
  a.tofile(out/f'{i:02}.buf')
  if i in (0,5,12,18,23):
   Image.fromarray(a).resize((960,540),Image.Resampling.LANCZOS).save(out/f'view{i:02}.jpg',quality=96)
  print(i,flush=True)
