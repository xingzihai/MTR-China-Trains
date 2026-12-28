"""Ink across the water. Riding the projected train camera through three planes of
brush-painted karst, with flying cranes and drifting petals. Uses the original
pack's deferred colour / depth / normal / reflection buffers."""
import os,sys,subprocess as sp,time,ctypes as ct,random as rnd
from math import *
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
here=Path(__file__).resolve().parent
tmp=Path(os.environ.get('PRISM_TMP','/tmp/prism'))/'ink'
tmp.mkdir(exist_ok=True,parents=True)
cache=Path(os.environ.get('VELOCITY_TMP','/tmp/speed'))/'frames'
W=1920;H=1080; WW=3400;HH=620
rng=np.random.default_rng(713)
r=rnd.Random(713)
u=r.uniform
sat=lambda x:np.clip(x,0,1)
byte=lambda x:np.clip(x,0,255).astype('u1')
def noise(w,h,a,b):
 return np.array(Image.fromarray(rng.standard_normal((max(b,1),max(a,1)),dtype='f')).resize((w,h),Image.Resampling.BICUBIC))
def cloud(w,h,k,j,n):
 z=np.zeros((h,w),dtype='f')
 for q in range(n):
  z+=noise(w,h,k*2**q,j*2**q)*(.64**q)
 return z
def inkline(d,points,tone,width):
 d.line([tuple(map(round,p)) for p in points],tone,max(1,round(width)),joint="curve")
def pine(d,x,y,h,c,dr=0):
 # Wrinkled trunk with drooping branch edges, clusters of dry brush tips
 topx=x+dr
 inkline(d,[(x,y),(x+dr*.36,y-h*.36),(x+dr*.18,y-h*.65),(topx,y-h)],c,h*.04)
 for k in range(6):
  dx=dr*(1-k/8)+u(-.05,.05)*h
  a=x+dx;b=y-h*(1-k*.12)
  w=h*u(.09,.17)*(1+.22*k)
  w1=w*u(.7,1.3)
  d.polygon([(a-w1,b+h*.126),(a,b),(a+w,b+h*.16),(a,b+h*.10)],c)
  if h>16:
   for j in range(int(h/3)):
    xx=u(-w1,w);q=b+abs(xx)/max(w,w1)*h*.14+u(-.036,.036)*h
    inkline(d,[(a+xx,q),(a+xx+u(-.03,.03)*h,q+h*.052)],c,1)
def pavilion(d,x,y,s,c):
 def p(v):return [(round(x+a*s),round(y-b*s)) for a,b in v]
 def l(v,w=1.0):inkline(d,p(v),c,s*w)
 for j in range(3):
  h=j*26;w=48-j*7
  l([(-w*.66,h),(w*.66,h)],5)
  l([(-w*.40,h),(w*.40,h)],3)
  for a in [-.54,-.31,.31,.54]:
   l([(a*w,h),(a*w,h+24)],3)
  for a in [-1,1]:
   d.polygon(p([(0,h+18),(a*w*.82,h+18),(a*w,h+24),(a*w*1.12,h+31),(a*w*.88,h+27),(a*w*.36,h+30),(0,h+44)]),c)
   l([(0,h+46),(a*w*.39,h+32),(a*w*.75,h+30),(a*w,h+32)],1.2)
   l([(a*w*.73,h+22),(a*w*.73,h+15)],1.2)
 l([(0,83),(0,118)],2);l([(-2,99),(2,99)],5);l([(-2,108),(2,108)],4)
def ridge(layer,cx,cy,rad,weight,depth,temple=False):
 # Sawtooth edge, deeply folded light and shadow, vertical broken brush strokes
 x0=max(0,int(cx-rad*1.7));x1=min(WW,int(cx+rad*1.7));w=x1-x0
 h=HH
 x=(np.arange(w,dtype='f')+x0-cx)/rad
 y=np.arange(h,dtype='f')[:,None]
 variation=cloud(w,1,6,1,6)[0]
 sides=cloud(w,h,8,3,6)
 fleck=cloud(w,h,32,19,5)
 wav=cloud(w,h,16,3,5)
 flip=r.choice([-1,1])
 bent=x+(y-cy)*(u(-.0011,.0011))
 falloff=np.abs(bent+.062*sides+.014*fleck)
 face=(y-cy)-(480-cy*.48)*np.power(falloff,1.9)*.68
 top=face+31*variation+9*wav
 edge=sat(.55+top*.29)
 fade=sat(1.03-(y-cy)/(h-cy)+.09*sides+.022*fleck)
 ridges=(.50+.11*sides+.17*wav+.044*fleck+.12*flip*x+.045*variation)
 ridges+=.1*np.sin(bent*33+.76*sides)+.16*np.exp(-np.abs(top)/13)
 mass=edge*(.45+.55*sat(top*.042+.31))*sat(.19+fade*1.23)*sat(ridges)*weight
 mass*=sat((h-y)/27)
 mark=Image.fromarray(byte(mass*255))
 d=ImageDraw.Draw(mark)
 # Soft outlines that break into flying white, fine trees punctuating crags.
 cut=top>1
 crest=np.where(np.any(cut,axis=0),np.argmax(cut,axis=0),h)
 if temple:
  xx=int(cx-x0)
  b=int(np.percentile(crest[max(0,xx-19):xx+20],30))+7
  pavilion(d,xx,b,.87,round(244*weight))
 for j in range(1,w-1):
  a=crest[j]
  if a>=h-6:continue
  if r.random()<.44 and abs(crest[j+1]-a)<16:
   inkline(d,[(j,a),(j+1,crest[j+1])],int(180*weight*(h-a)/(h-cy+1)),1.)
  if r.random()<.095 and depth:
   sz=u(3,9)*(1+depth*.42)
   if r.random()<.07:sz*=2
   pine(d,j,a+4,sz,int(min(248,255*weight*(h-a)/(h-cy+1))),u(-2,2))
 for j in range(int(rad*.93)):
  xx=r.randrange(w);yy=int(crest[xx]+u(0,136))
  if yy>h-4:continue
  length=u(11,108);width=u(.4,3);sign=1 if xx+x0>cx else -1
  pts=[(xx,yy)]
  for t in range(1,6):
   xp=pts[-1][0]+.041*sign*length+u(-2,2);yp=yy+length*t/5
   pts.append((xp,yp))
  if r.random()<.26:c=round(weight*255*u(.06,.16))
  else:c=round(weight*255*u(.5,.97)*(h-yy)/(h-cy+1))
  if depth:inkline(d,pts,c,width)
 a=np.array(mark.filter(ImageFilter.GaussianBlur(1.8 if not depth else .58)),dtype='f')/255
 wash=np.array(mark.filter(ImageFilter.GaussianBlur(5)),dtype='f')/255
 mass=(.53*a+.24*wash+.23*mass)*(1+fleck*.048)
 plane=layer[:,x0:x1]
 plane[:]=np.maximum(plane,mass)
def hills():
 bg=[]
 data=[
 [(170,281,268),(675,348,183),(812,143,255),(920,253,168),(1130,55,185),(1240,194,265),(1580,230,265),(1770,193,166),(1900,260,217),(2240,60,210),(2380,173,179),(2536,112,219),(2890,302,241)],
 [(100,178,238),(244,201,221),(568,408,158),(916,465,213),(1210,266,245),(1360,271,148),(1610,222,215),(1890,380,187),(2130,34,182),(2480,225,320),(2670,95,175),(2870,302,212)],
 [(170,215,207),(512,389,214),(840,358,217),(1110,475,247),(1290,460,311),(1760,319,231),(2300,184,186),(2590,275,216),(2900,300,190),(3150,372,200)]
 ]
 for depth,group in enumerate(data):
  layer=np.zeros((HH,WW),'f')
  for j,(cx,cy,w) in enumerate(group):ridge(layer,cx,cy,w,(.43,.68,.96)[depth],depth,depth==1 and j==1)
  fog=cloud(WW,HH,6,13,4)
  y=np.arange(HH,dtype='f')[:,None]
  layer*=sat(1.-.59*sat(fog*.74-.23)*sat((y-117)/228))
  if depth==2:
   fg=Image.fromarray(byte(layer*255));d=ImageDraw.Draw(fg)
   for j in range(420):
    x=u(0,WW);y=558+20*sin(x/118)+11*sin(x/33)+14*sin(x/201)
    pine(d,x,y,u(6,47),r.randrange(86,167),u(-6,6))
   layer=np.maximum(layer,np.asarray(fg,dtype='f')/255*sat((600-np.arange(HH)[:,None])/55))
  bg.append(byte(layer*255))
 return np.stack(bg)
def paper():
 p=cloud(W,H,4,4,6)
 p+=.46*noise(W,H,308,222)+.67*noise(W,H,W,H)+.24*noise(W,H,101,H)
 return byte(p*20+128)
def sky():
 # Stipple and silk threads as overprint
 g=Image.new('L',(W,H),128);d=ImageDraw.Draw(g)
 for i in range(7600):
  x=u(0,W);y=u(0,H)
  a=u(0,2*pi)
  b=u(1,12);dx=b*cos(a);dy=b*sin(a)
  inkline(d,[(x,y),(x+dx*.62,y+dy*.52),(x+dx,y+dy)],r.randrange(78,182),1.)
 return byte(np.asarray(g,dtype='f')+paper().astype('f')-128)
if __name__=='__main__':
 # Generate the two static plates together to preserve the random stream.
 if not all((tmp/f'{key}.npy').exists() for key in ('paper','hills')):
  for name,func in [('paper',sky),('hills',hills)]:
   t=time.perf_counter();a=func();np.save(tmp/(name+'.npy'),a);print(name,a.shape,time.perf_counter()-t,flush=True)
 r.seed(713);rng=np.random.default_rng(713)
def skiff():
 m=Image.new('L',(264,178));d=ImageDraw.Draw(m)
 d.polygon([(14,89),(43,92),(156,92),(192,85),(175,96),(53,98),(27,93)],224)
 d.polygon([(53,91),(60,83),(76,77),(130,77),(146,91)],207)
 for a in (64,74,126,137):
  d.line([(a,90),(a-4,81)],118,2)
 d.polygon([(108,72),(100,60),(103,42),(101,9),(70,68)],196)
 d.polygon([(107,74),(111,33),(109,12),(118,34),(128,65)],216)
 d.line([(105,2),(111,86)],221,2)
 d.polygon([(104,5),(122,7),(132,3),(118,8),(105,8)],218)
 d.ellipse((159,68,162,73),234);d.polygon([(152,70),(160,63),(169,70)],228)
 d.polygon([(149,91),(155,75),(162,73),(170,92)],222)
 d.line([(139,71),(201,98)],208,2)
 for i in range(60):
  a=u(0,183);y=u(96,111)
  d.line([(a,y),(a+u(4,60),y-.5)],r.randrange(28,114),1)
 for i in range(65):
  y=u(98,159);x=107+u(-1,1)*max(9,(162-y))
  d.line([(x,y),(x+u(2,23),y)],r.randrange(28,92),1)
 return np.array(m)
def cranes(t):
 im=Image.new('L',(W,430),0);d=ImageDraw.Draw(im)
 # Projected neck and tail of cranes heading left. Primary feather tips trail on the upstroke.
 for j,(f,h,a) in enumerate([(0,0,.94),(90,-31,.76),(134,28,.68),(212,7,.70),(257,-56,.53),(319,22,.54),(344,-35,.39),(405,-63,.38),(453,-28,.44)]):
  x=564-t*275+f;y=179+h+17*sin(t*1.93+j*.23)
  angle=sin(t*5.08+j*2.44)
  scale=1+.2*sin(t*1.5+j)
  a*=scale
  def p(pts):
   return [(round(x+a*xx),round(y+a*yy))for xx,yy in pts]
  for wing in (-1,1):
   elev=angle*34*(1 if wing==1 else .65)+(4 if wing==1 else -6)
   mid=angle*16+wing*5+6;tip=14+wing*18
   d.polygon(p([(-7,0),(-3+wing*9,-mid),(tip+3,-elev),(tip+9,-elev+2),(tip+4,-elev+5),(3+wing*9,-mid+5),(9,0)]),220)
   for b in range(4):
    d.line(p([(3+wing*9,-mid+5),(tip+5+b*1.8,-elev+b*2)]),241,1)
  d.polygon(p([(-42,-5),(-29,-8),(-24,-8),(-14,-4),(-3,-6),(10,-3),(39,0),(10,1),(-10,0),(-26,-5)]),243)
  d.line(p([(3,0),(35,4)]),212,1)
 return np.array(im)
def compile_lib():
 path=tmp/'ink.so'
 if not path.exists() or path.stat().st_mtime<(here/'ink.cpp').stat().st_mtime:
  sp.run(['g++','-O3','-ffast-math','-march=native','-std=c++17','-fopenmp','-shared','-fPIC',(here/'ink.cpp'),'-o',path],check=True)
 lib=ct.CDLL(str(path))
 im=np.ctypeslib.ndpointer(dtype=np.uint8,flags='C_CONTIGUOUS')
 lib.paint.argtypes=[im]*8+[ct.c_float]*8
 lib.develop.argtypes=[im]*3
 lib.develop.restype=lib.paint.restype=None
 lib.petals.argtypes=[im,ct.c_float,ct.c_float]
 lib.petals.restype=None
 return lib
story={'short':'cd18 25k df4d hxd3d gz18 cr200j'.split(),'all':'gz18 qz25t hxd3d 25t cr200j ss9g ss8'.split()}
speed={'cd18':140,'25k':140,'df4d':145,'hxd3d':160,'gz18':160,'cr200j':160,'qz25t':160,'25t':160,'ss9g':170,'ss8':170}
def run(version,tests):
 b=compile_lib()
 out=np.empty((H,W,3),'u1')
 car=np.empty((H,W,4),'u1')
 paper=np.load(tmp/'paper.npy');hills=np.load(tmp/'hills.npy')
 boat=skiff();brush=byte(128+cloud(W,H,13,25,6)*61+noise(W,H,5,1020)*22)
 keys=story[version];length=24*len(keys)
 if not tests:
  pipe=sp.Popen(['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080','-framerate','60','-i','-','-an','-filter_threads','1','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','1','-preset','veryfast','-crf','12','-movflags','+faststart',tmp/(version+'.mp4')],stdin=sp.PIPE)
 marks=[0.]
 for k in keys:marks.append(marks[-1]+speed[k]/9.)
 prev=None;start=time.perf_counter()
 for i in tests or range(length):
  key=keys[i//24];t=i/60
  if key!=prev:
   raw=np.memmap(cache/(key+'.buf'),dtype='u1',mode='r',shape=(2,H,W,4))
   b.develop(car,raw,paper);prev=key
  u0=i/(length-1);phase=i%24/24
  d=marks[i//24]+speed[key]/9*phase
  b.paint(out,car,raw,paper,hills,cranes(t),boat,brush,d,speed[key]/3.6,t,phase,u0,d/marks[-1],max(0.,.35-i*.049,.53-(length-i-1)*.061),max(0.,1-phase*3)**2)
  b.petals(out,t,d)
  if tests or i%24==12:
   im=Image.fromarray(out)
   im.save(tmp/f'{version}{i:03}.jpg',quality=96,subsampling=0)
   im.resize((960,540),Image.Resampling.LANCZOS).save(tmp/f'{version}{i:03}s.jpg',quality=96,subsampling=0)
   print(version,i,key,round(time.perf_counter()-start,3),flush=True)
  if not tests:pipe.stdin.write(memoryview(out))
 if not tests:pipe.stdin.close();assert pipe.wait()==0
if __name__=='__main__':
 if len(sys.argv)>1:
  for v in sys.argv[1:]:
   if v in story:
    run(v,[int(a) for a in sys.argv[2:] if a.isdigit()])
