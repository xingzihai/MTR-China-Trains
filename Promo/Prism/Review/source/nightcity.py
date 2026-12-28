"""PRISM | skyline cutaways. Original illuminated miniature silhouettes and their rippled inversions.
The actual rail and horizontal camera movement set image-space bounds for the plates.
Run with the production Prism setup and PRISM_TMP pointing to the clean shot cache.
"""
import os,sys,subprocess,time,ctypes as ct
from pathlib import Path
from math import *
import random
sys.path=[x for x in sys.path if Path(x).resolve()!=Path(__file__).resolve().parent]
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.interpolate import PchipInterpolator
src=Path(__file__).resolve().parent
dest=Path(os.getenv('TRIAL_TMP','/tmp/prism-firstwatch'))/'nightcity'
dest.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(src.parents[1]/'source'))
from prism import pix,stamp,save
mir=(src.parents[1]/'source'/'mirror.py').read_text()
exec(mir[mir.index('def unit'):mir.index('ctx=gl.')])
def pos(i):
 u=movement(i/191,True)
 v=camera(u[:3],u[3:6],u[6],u[7])[0]
 def y(x,h):
  a=v@np.array([[x,h,0.,1.],[x,h,-20.,1.]]).T
  p,q=a[:2,:]/a[3,:];yy=(1-q)*540
  return [yy[0]+(yy[1]-yy[0])*(k-p[0])/(p[1]-p[0]) for k in (-1,-.5)]
 a=np.minimum(y(-18,.6),np.minimum(y(-2,.08),y(2.15,.06)))
 b=np.maximum(y(2.1,-1.09),y(-2,-1.1))
 return np.array([a[0]-3,(a[1]-a[0])/480,b[0]-2,(b[1]-b[0])/480],np.float32)
gold='#ffba49';warm='#fff5c6';cyn='#51e8fd';ink='#101842';red='#fd5545'
def plate(j):
 r=random.Random(123+j)
 im=Image.new('RGB',(736,800))
 pen=ImageDraw.Draw(im)
 def bar(x,y,w,h,c):pen.rectangle((x,y,x+w,y+h),fill=c)
 def L(x,y,u,v,c,w=1):pen.line((x,y,u,v),fill=c,width=w)
 def circle(x,y,r,c):pen.ellipse((x-r,y-r,x+r,y+r),fill=c)
 def poly(p,c):pen.polygon(p,fill=c)
 def block(x,b,w,h,c,neon):
  y=b-h
  bar(x,y,w,h,c);bar(x,y,w*.18,h,'#263268')
  for i in range(6,w-3,8):
   for k in range(7,h,10):
    if r.random()<.46:bar(x+i,y+k,3,4,r.choice([neon,'#284493','#3565b4']))
  L(x,y,x+w,y,neon,3);L(x+w,y,x+w,b,neon,2)
 def hall(x,b,w,h):
  bar(x-w*.38,b-h,w*.76,h,ink)
  bar(x-w*.37,b-h+2,w*.74,h*.76,'#9f383c')
  for dx in np.arange(-w*.32,w*.35,16):
   bar(x+dx,b-h+6,10,h*.6,gold)
   bar(x+dx+3,b-h+7,4,h*.5,warm)
   L(x+dx,b-h,x+dx,b,ink,2)
  for off in [0,5]:L(x-w*.41,b-off,x+w*.41,b-off,gold,2)
  for dx in np.arange(-w*.4,w*.41,8):L(x+dx,b,x+dx,b-10,red,2)
 def eave(x,y,w,h,colour=ink):
  a=[(x+u*w*.5,y-h*.25*abs(u)**4) for u in np.arange(-1,1.001,.05)]
  b=[(x+u*w*.5,y-h*(.19+.8*(1-abs(u))**2+.26*abs(u)**8)) for u in np.arange(-1,1.001,.05)]
  poly(a+b[::-1],colour)
  pen.line(a,fill=gold,width=5);pen.line(a,fill=warm,width=2)
  pen.line(b,fill=gold,width=3)
  L(x,y-h,x,y-h-12,gold,2)
  for sign in [-1,1]:
   L(x+sign*w*.46,y-h*.25,x+sign*w*.46,y+12,red,1)
   circle(x+sign*w*.46,y+16,5,red)
   circle(x+sign*w*.46,y+16,2,gold)
 def ridge(y,c):
  pts=[]
  for x in range(-4,742,3):
   hh=(sin(x/92+.42*j)*.38+sin(x/64.)*.2+sin(x/21)*.12+sin(x/10)*.042)*97
   pts.append((x,y+hh+r.uniform(-4,4)))
  poly(pts+[(736,800),(0,800)],c)
 mids=['#256a82','#575bcb','#645691','#5446a9','#435ecc','#255582','#5359c8','#624dbd']
 pal=[(7,12,47),(17,27,86),tuple(bytes.fromhex(mids[j][1:])),(175,119,201),(31,62,112)]
 for y in range(800):
  col=tuple(int(np.interp(y,[0,240,488,639,800],a)) for a in zip(*pal))
  L(0,y,736,y,col)
 for z in range(242):
  x=r.randrange(736);y=r.randrange(170,586)
  L(x,y,x+r.randrange(1,3),y,r.choice(['#596bc8','#684db2','#93befe']))
 if j in (0,2,3,5,7):
  if j in [0,2,3]:
   xx,yy=[(196,393),(0,0),(378,454),(183,482),(0,0),(311,389)][j]
   circle(xx,yy,53,'#abb8f8');circle(xx,yy,50,'#fff8df')
  ridge(579,'#415197');ridge(651,'#233468');ridge(708,'#102457')
 else:
  for k in range(2):
   for x in range(-30,736,48):block(x,760,55,r.randrange(48,212)-k*20,('#434992','#1e3574')[k],('#7397ff','#8991f7')[k])
 if j==0:
  for x,b in [(127,690),(432,717)]:hall(x,b,215,61);eave(x,b-61,243,65)
  hall(332,727,191,112);eave(332,615,223,63)
  hall(332,568,141,31);eave(332,537,171,69,'#152954')
  for t in range(12):
   x=51+t*12;pts=[(x+20*sin(a/40.+t*.2),515+a)for a in range(179-t*7)]
   pen.line(pts,fill='#16445a',width=3)
   for px,py in pts[::9]:L(px,py,px-4,py+6,'#4bc4a7',2)
  pen.arc((183,694,411,812),180,360,fill='#100f30',width=23)
  pen.arc((183,692,411,807),180,360,fill=gold,width=4)
 elif j==1:
  for x in [113,459,502]:block(x,760,42,r.randrange(115,206),ink,cyn)
  for v in range(321):
   a=v/320;b=328-22*a;w=17+39*(a*1.75-1)**2
   cc=tuple(int(np.interp(a,[0,.27,.52,.71,1],s)) for s in zip((255,115,51),(247,62,147),(181,60,251),(61,141,245),(64,241,241)))
   L(b-w,755-v,b+w,755-v,cc,2)
   for k in range(12):
    px=b+w*cos(k*pi/6+a*3)
    L(px,755-v,px+1,755-v,warm)
  for k in range(6):L(279,435+k*6,338,435+k*6,'#fbd3ff',2)
  L(305,436,305,346,cyn,7);L(305,380,305,332,warm,2);circle(305,331,4,red)
 elif j==2:
  for m in range(4):
   x=120+m*124;y=730-abs(m-2)*26
   for xx in range(x-48,x+50,16):L(xx,757,xx,y-55,ink,6)
   for k in range(2+(m%2)):hall(x,y-58*k,165,57)
   eave(x,y-58*(2+m%2),180,47)
  for a in range(5):
   hall(239,566-33*a,100-a*7,26);eave(239,540-33*a,115-a*7,33)
 elif j==3:
  for a in range(5):
   w=318-a*37
   hall(312,751-53*a,w,47)
   eave(312,704-53*a,w+12,49 if a<4 else 70,'#1f2352')
  L(312,440,312,398,gold,4)
 elif j==4:
  for k in range(4):
   x=91+k*102
   y=453+(k-2)**2*8
   poly([(x,750),(x+19,y),(x+88,y),(x+81,750)],ink)
   for n in range(7):
    L(x+n*10+6,749,x+n*10+21,y,cyn if n==0 else '#3060b6',3)
   for yy in range(y+8,743,7):
    u=x+19*(750-yy)/(750-y)
    L(u,yy,u+64,yy,'#7386db' if yy%3 else gold,1)
  for x in [123,404]:block(x,715,45,343,ink,gold)
  pen.rounded_rectangle((88,445,504,488),15,fill='#556ea4',outline=warm,width=4)
  for x in range(103,499,9):L(x,449,x+8,485,cyn,3)
  for y in [454,467,480]:L(92,y,497,y,warm,2)
 elif j==5:
  for x in [182,382]:
   y=435 if x<300 else 491
   for d in [-1,1]:
    L(x+d*33,y+260,x+d*8,y+36,'#10173e',6)
    for n in range(8):
     w=9+n*3
     L(x+d*w,y+36+27*n,x-d*(w+3),y+63+27*n,'#162040',3)
   for n in range(3):
    h=y+n*29
    L(x-52,h,x+52,h,ink,7);L(x-52,h,x,h-17,ink,3);L(x,h-17,x+52,h,ink,3)
    pts=[(u+x,h+(u/200)*56+23*sin(pi*u/200))for u in range(201)]
    pen.line(pts,fill='#182147',width=2)
   circle(x,y-18,3,red)
  ridge(713,'#131943')
 elif j==6:
  block(367,751,47,276,ink,cyn);block(413,751,55,248,'#263184',cyn)
  for x in [208,220,233]:L(x,740,x,434,'#9ebaff',5)
  L(220,468,220,355,'#a9caff',4)
  for y,r0 in [(643,54),(478,37),(412,13)]:
   for c in range(r0,0,-1):
    a=c/r0;circle(220,y,c,(int(253-120*a),int(95-60*a),int(194-74*a)))
   L(218-r0,y,222+r0,y,'#ffd2ff',7)
   L(218-r0,y+4,222+r0,y+4,'#ec5dcf',3)
  circle(220,355,5,red)
 else:
  for k in range(3):
   bar(92+14*k,755-17*k,349-28*k,14,'#a9b8d8')
   L(92+14*k,755-17*k,441-14*k,755-17*k,warm,4)
  for a in range(3):
   x=266;y=713-a*62;w=253-42*a
   hall(x,y,w,51)
   for u in range(0,8):L(x-w*.33+u*w*.095,y-49,x-w*.33+u*w*.095,y,red,5)
   pen.pieslice((x-w*.61,y-89,x+w*.61,y-37),0,180,fill='#133381',outline='#63bff3',width=3)
   poly([(x-w*.61,y-64),(x,y-125),(x+w*.61,y-64)],'#133381')
   for u in range(19):
    xx=x+w*.6*(u/9-1)
    L(xx,y-64,x,y-122,'#2787c1',2)
   pen.arc((x-w*.61,y-87,x+w*.61,y-35),0,180,gold,4)
  circle(266,461,11,warm);L(266,452,266,443,gold,4)
 for i in range(104):
  x=r.randrange(0,736);y=r.randrange(738,766)
  circle(x,y,r.randrange(1,4),r.choice([warm,gold,cyn]))
 p=np.asarray(im).astype('f')
 light=np.maximum(p-136,0.)
 bright=Image.fromarray(np.uint8(light))
 p+=np.asarray(bright.filter(ImageFilter.GaussianBlur(6))).astype('f')*1.27
 p+=np.asarray(bright.filter(ImageFilter.GaussianBlur(18))).astype('f')*.91
 return np.clip(p,0,255).astype('u1')
def build():
 so=dest/'scene.so'
 if not so.exists() or so.stat().st_mtime<(src/'nightcity.cpp').stat().st_mtime:
  subprocess.run(['g++','-std=c++17','-O3','-march=native','-ffast-math','-fPIC','-shared',src/'nightcity.cpp','-o',so],check=True)
 lib=ct.CDLL(str(so))
 ptr=np.ctypeslib.ndpointer(dtype=np.uint8,flags='C_CONTIGUOUS')
 lib.add.argtypes=[ptr,ptr,ct.c_int,np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS')]
 lib.add.restype=None
 t=time.monotonic()
 orig=Path(os.getenv('PRISM_TMP','/tmp/prism'))/'mirror/night.mp4'
 rd=subprocess.Popen('ffmpeg -loglevel error -nostdin -threads 1 -i'.split()+[orig]+ '-frames:v 192 -filter_threads 1 -f rawvideo -pix_fmt bgra -'.split(),stdout=subprocess.PIPE)
 wr=subprocess.Popen('ffmpeg -loglevel error -nostdin -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 1 -g 96 -keyint_min 12 -preset veryfast -crf 13 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000'.split()+[dest/'nightcity.mp4'],stdin=subprocess.PIPE)
 gold={}
 for i in range(192):
  if i%24==0:city=plate(i//24)
  assert rd.stdout.readinto(pix)==pix.nbytes
  lib.add(pix,city,i,pos(i))
  stamp('all','night',2136+i,2136,2328,True)
  if i%24 in (0,11,23):gold[str(2136+i)]=pix[::9,::9,2::-1].copy()
  if i%24==11:
   save(dest/f'f{i:03d}.jpg',864)
   print(i,time.monotonic()-t,flush=True)
  wr.stdin.write(memoryview(pix))
 wr.stdin.close();assert wr.wait()==0 and rd.wait()==0
 np.savez(dest/'nightcity.npz',**gold)
 print('done',time.monotonic()-t)
if __name__=='__main__':build()
