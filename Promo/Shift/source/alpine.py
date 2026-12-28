"""A panorama made from a continuous three dimensional ridged height field.
Snow accumulates on slopes that face up. Elevations, cloud and water are periodic."""
import numpy as np,os
from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
import math
work=Path(os.getenv('SHIFT_TMP','/tmp/shift'))
r=np.random.default_rng(22451)
w,h=8192,650
x=np.arange(w,dtype='f')
y=np.arange(h,dtype='f')[:,None]
def noise(xlen,ylen,H=h):
 a=r.standard_normal((ylen,xlen),dtype='f')
 return np.asarray(Image.fromarray(np.tile(a,(1,3))).resize((w*3,H),Image.Resampling.BICUBIC).crop((w,0,w*2,H)))
def byte(x):return np.clip(x,0,255).astype('uint8')
def sat(x):return np.clip(x,0,1)
def blend(a,b,f):return a+(b-a)*f[:,None]
def col(c):return np.array(c,dtype='f')
def gradient(stops):
 return np.stack([np.interp(y,[i for i,c in stops],[c[k] for i,c in stops]) for k in range(3)],-1).astype('f')
def sky():
 im=gradient([(0,(18,37,85)),(80,(48,69,128)),(210,(142,124,178)),(300,(238,143,124)),(389,(255,176,107)),(570,(255,229,170))])
 fog=noise(14,13)*.54+noise(37,31)*.38+noise(62,91)*.19+noise(181,183)*.12+noise(325,320)*.098+noise(799,570)*.04+noise(1370,581)*.02
 cloud=sat((fog-.12)*3)
 rise=np.maximum(0,cloud-np.roll(cloud,-6,axis=0))
 pic=im*(1.-cloud[...,None]*.33)+np.array([12,10,21],dtype='f')*cloud[...,None]
 pic+=rise[...,None]*col([129,54,22])*(.15+y[...,None]*.0027)
 for p in [433,4678]:
  d=np.hypot(x-p,y-248)
  pic+=col([244,119,24])/(1.+(d/246)**2)[...,None]
  pic+=sat((68-d)/2)[...,None]*col([230,246,184])
 return pic
pic=sky()
def chain(k,num,zoff,amp,step,lit,shade,atm,tint):
 global pic
 n=370
 a=np.zeros((n,w),dtype='f')
 for i in range(8):
  scale=2**i
  a+=np.abs(noise(num*scale,min(n,3*scale),n))*(.56/scale**.97)
 peaks=col([330,760,820,980,1720,2850,2990,4200,4910,5100,5600,5800,6800,7460,7900])+(k*250)
 mask=np.array([np.maximum(0., 1-abs((x-p+w/2)%w-w/2)/(203+350*(j%4==1))) for j,p in enumerate(peaks)]).max(axis=0)
 z=np.arange(n,dtype='f')[:,None]
 a=(1.2-a)*amp*.65+mask*amp*.37
 a+=np.sin(x*2*np.pi/w*9-k)*amp*.12
 a*=np.sin((z+40)/(n+75)*np.pi)
 if step>1:a=(a//step)*step
 top=zoff-a+z*.31
 if k==0:
  for i,a0 in enumerate(top[1]):pic[int(a0):,i,:]=[210,123,135]
 occ=np.zeros(w,dtype='f')+4e3
 for j in range(1,n-1):
  gx,gy=np.gradient(a[j]),(a[j+1]-a[j-1])*.26
  nz=1/np.sqrt(1+gx*gx+gy*gy)
  occ=np.minimum(occ-.17,top[j])
  lam=sat((gx*.92+gy*.26+.29)*nz) * (.23+.77*sat((occ-top[j]+4)*.28))
  b=blend(col(shade),col(lit),lam)
  snow=sat((a[j]/amp+.24*nz-.65)*10)
  if k<2:
   snowcolor=blend(col([157,149,194]),col([255,246,216]),sat(1.35*lam))
   b=blend(b,snowcolor,snow)
  b=blend(b,col(tint),sat(atm+(top[j]/650)**2*.51+j*.00017))
  a0=np.minimum(h-1,np.maximum(0,top[j].astype('i')))
  a1=np.minimum(h,np.maximum(a0+1,top[j+1].astype('i')+1))
  left=np.maximum(1,a1-a0)
  loops=(left+3)//4
  for t in range(0,int(left.max()),4):
   indices=np.where(left>t)[0]
   for m in range(4):
    jj=a0[indices]+t+m
    pic[np.minimum(h-1,jj),indices]=b[indices]
 print(k,flush=True)
chain(0,22,378,402,1,[250,140,91],[58,78,123],.23,[250,156,143])
chain(1,32,463,266,1,[249,147,72],[32,45,90],.12,[223,119,111])
chain(2,29,522,168,2,[164,88,94],[15,27,64],.02,[125,103,144])
def base():
 p=Image.fromarray(byte(pic))
 g=ImageDraw.Draw(p)
 for z in range(3):
  u=noise(23+z*7,2,2)[0]*.57+noise(106+z*41,2,2)[0]*.32+noise(408,2,2)[0]*.10
  line=(539+z*44+u*(22-4*z)+23*np.sin(12*np.pi*x/w+z)).astype(int)
  col=[(70,55,99),(42,44,74),(28,31,58)][z]
  for i,k in enumerate(line):
   g.line((i,k,i,h),col)
   l=r.integers(2,7+z*8)
   if r.random()<.46:g.polygon([(i-3,k+5),(i,k-l),(i+3,k+5)],col)
   if z==2 and r.random()<.07:g.rectangle((i,k+4,i+2,k+5),(237,155,72))
 p=Image.fromarray(byte(np.asarray(p,dtype='f')+r.standard_normal((h,w,1),dtype='f')*1.12))
 a=np.asarray(p,dtype='f')
 glow=np.asarray(Image.fromarray(byte((a-174)*2)).filter(ImageFilter.GaussianBlur(15)),dtype='f')
 a+=glow*.25
 a[:,0:144]=a[:,0:144]*np.linspace(0,1,144,dtype='f')[None,:,None]+a[:,w-1:w]*np.linspace(1,0,144,dtype='f')[None,:,None]
 n=430
 dx=noise(184,413,n)+noise(614,414,n)*.56
 dy=noise(37,411,n)+noise(172,411,n)*.68
 dd=np.arange(n,dtype='f')[:,None]/430
 rows=np.clip((h-1-dd*430+dy*(2+dd*41)).astype('i'),0,h-1)
 water=a[rows,((x+dx*8).astype('i'))%w,:]*(.67-.28*dd[...,None])+np.array([5,16,31])+dx[...,None]*3
 out=Image.fromarray(byte(np.concatenate((a,water))))
 out.save(work/'mount.png',compress_level=1)
 out.crop((0,0,1920,1080)).resize((960,540)).save(work/'mount.jpg',quality=96)
base()
