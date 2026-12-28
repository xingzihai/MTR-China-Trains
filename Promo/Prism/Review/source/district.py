"""Prism | district portraits • original pixel-art environments, spatially tracked China Trains.
Run python3 Promo/Prism/Review/source/district.py short all from the MTR workspace after the
Velocity/vehicle.py render. 384×216 artboard with a 5× integer projection for 1080p.
City portraits use local motifs and silhouettes, not verified sightlines.
Reference notes for the design:
Wuhu, asymmetric cable-stayed towers and double deck
https://www.wuhu.gov.cn/xwzx/zwyw/27085111.html
Songjiang, square pagoda
https://www.songjiang.gov.cn/xwzx/001001/20230512/c4c19d4a-44bb-4ca1-b8fb-5c59f52f5276.html
Longhua, a portal inspired by Shenzhen North's transport hub
https://www.szlhq.gov.cn/lhq/fwztgb/zsyz3/ldzdpq/bzswzxpq/index.html
"""
import os,sys,subprocess as sp,time,random
from math import *
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFilter,ImageOps
import numpy as np
src=Path(__file__).resolve().parent
target=Path(os.getenv("TRIAL_TMP","/tmp/prism-firstwatch"))/'district'
target.mkdir(exist_ok=True,parents=True)
cars=Path(os.getenv('VELOCITY_TMP','/tmp/speed'))/'frames'
keys={'short':'cd3 sh2 wu2 gz5'.split(),'all':'bjy sjt gzh szlh'.split()}
w,h=384,216
x=np.arange(w,dtype='f')[None,:];y=np.arange(h,dtype='f')[:,None]
Y,X=np.mgrid[:h,:w]
dither=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]],'f')[Y%4,X%4]/16-.5
g=ImageDraw.Draw
def col(c):
 if isinstance(c,str):return tuple(bytes.fromhex(c.lstrip('#')))
 return tuple(c)
def rgb(c):return np.array(col(c),dtype='f')
def mix(a,b,t):return tuple((rgb(a)*(1-t)+rgb(b)*t).astype(int))
def byte(a):return np.clip(a,0,255).astype('u1')
def sat(a):return np.clip(a,0,1)
def b(d,x,y,W,H,c):d.rectangle((x,y,x+W-1,y+H-1),col(c))
def line(d,x,y,x2,y2,c):d.line((x,y,x2,y2),col(c))
def dot(d,x,y,c):d.point((x,y),col(c))
def poly(d,p,c):d.polygon(p,col(c))
def circ(d,x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),col(c))
def glint(d,x,y,r,c='fffdda',cc='78ffff'):
 if r<1:return
 line(d,x-r,y,x+r,y,cc)
 line(d,x,y-r-1,x,y+r+1,cc)
 if r>=3:poly(d,[(x-r+2,y),(x,y-r+1),(x+r-2,y),(x,y+r-1)],c)
 dot(d,x,y,'ffffff')
def stepgradient(z,stops,bands=6):
 t=np.maximum(0,np.round((z+dither*bands*.6)/bands)*bands)
 cc=[rgb(c)for a,c in stops]
 return np.stack([np.interp(t,[a for a,c in stops],[c[i]for c in cc])for i in range(3)],-1)
def clouds(r,dim):
 a=Image.new('RGBA',(600,h))
 d=g(a)
 def puff(x,y,l,p):
  # Horizontal shadow strata cut by illuminated banks of cumulus.
  pieces=[(x+i,y,r.randint(2,6)+int(l*.10*sin(pi*i/l)**2))for i in range(0,l,5)]
  for j,t in enumerate((1.,.75,.42)):
   for xx,yy,rr in pieces:
    a1=int(rr*t)
    d.ellipse((xx-rr,y-a1,xx+rr,y+1),col(p[j]))
   b(d,x-5,y-1,l+12,4,p[1])
  b(d,x-11,y+3,l+30,1,p[0])
  for m in range(6):
   i=r.randint(-3,l);line(d,x+i,y+m+4,x+i+r.randint(3,17),y+m+4,p[m%2])
 for xx,yy,l in [(37,47,41),(80,67,62),(185,35,88),(272,58,118),(392,29,70),(453,64,79)]:
  puff(xx+24,yy,l,['f990a8','c963a3','88499b'] if yy>44 else ['b064a6','6c408e','4a3c9c'])
 for _ in range(81):
  xx=r.randrange(600);yy=r.randint(41,95)
  b(d,xx,yy,r.randint(2,35),1,r.choice(['f181a6','ffb085','eb609c']) if yy>67 else r.choice(['a960ab','8551a4']))
 return a
def mountain(r,j):
 a=Image.new('RGBA',(600,h))
 d=g(a)
 x=np.arange(600)
 k=np.array([r.randrange(25,54) for i in range(14)])
 k[4]=36;k[5]=54
 if j==0:
  cols=['ba558f','ec80a1','ffab91']
 else:cols=['714992','9c5a9f','ec7898']
 top=121+21*j-(np.interp(x,np.arange(14)*47,k)+np.interp(x,np.arange(62)*10,r.uniform(-1,1)*np.array([r.uniform(-6,6) for _ in range(62)])))
 top=np.int32(top+np.sin(x*.21)*1.5+np.sin(x*.37)*.8+np.sin(x*.92)*1.3)
 for i in x:
  t=top[i]
  line(d,i,t,i,144,cols[0])
  if top[i-3]>t:
   a1=r.randint(0,2)+min(8,int((top[i-5]-t)*1.2))
   line(d,i,t,i,t+max(1,a1),cols[1]);dot(d,i,t,cols[2])
 return a
def towers(r,level,short):
 a=Image.new('RGBA',(960,h))
 d=g(a);q=r.choice
 for x in range(0,960,3 if not level else 10):
  start=122
  top=r.randrange(83,112) if not level else r.randrange(65,115)
  top=int(top+min(23,max(0,(53-abs((x%480)-190))*.58)))
  ww=r.randrange(5,12) if not level else r.randrange(12,26)
  y=min(top,118)
  roof=0
  face=q(['7e4893','8a5398','a2589f','90579e'])if not level else q(['353079','413786','35296d','4c3993','503882'])
  side=q(['884b96','994d88','95418a'])if not level else q(['713986','492c72','633884'])
  hi=q(['ff8a9b','ebaf9b','e46b96']) if not level else q(['ff9390','f2839a','8295f5','6beaff'])
  if level and r.random()<.24:
   y-=r.randint(2,15)
   roof=1
  b(d,x,y,ww,start-y,face);b(d,x+ww*2//3,y,ww//3,start-y,side)
  if level:
   b(d,x,y,ww,1,hi)
   b(d,x,y,1,start-y,hi)
   if roof:
    b(d,x+1,y-3,ww-4,3,face)
    b(d,x+3,y-12,1,12,face)
    b(d,x+3,y-12,1,1,'ff7461')
    b(d,x+6,y-6,4,4,side)
    b(d,x+3,y-3,ww-7,1,hi)
  for i in range(x+2,x+ww-2,3):
   for j in range(y+2,start-1,3):
    if r.random()<.41:b(d,i,j,r.randint(1,2),1,hi if r.random()<.43 else q(['ffaf87','7b7fd2','aa64b8']))
 if level:
  # Slender offset apartment stack and a lantern-shaped commercial district.
  for i in range(12):
   y=48+i*6;xx=274+int(cos(i*.3)*4)
   b(d,xx,y,13+i,6,'342b73')
   b(d,xx+4,y,5,6,'7d56bb')
   b(d,xx+6,y,1,6,'67f8ff')
   b(d,xx,y,13+i,1,'9e71d5')
 return a
def sakura(r,sz):
 wide=47*sz;hh=50*sz
 a=Image.new('RGBA',(wide+2,hh))
 d=g(a);x=wide//2
 for i in range(6):
  branch=r.randint(-17,17)*sz
  poly(d,[(x-sz,hh),(x-2*sz,hh-16*sz),(x+branch,hh-23*sz),(x+branch+sz,hh-18*sz),(x+2*sz,hh-14*sz),(x+2*sz,hh)],'1c143e')
 for j in range(36):
  xx=r.randint(-17,17)
  yy=23+r.randint(-6,6)+abs(xx)*.42
  radius=r.randint(3,6)*sz
  col1=r.choice(['662366','812b79','88297b'])
  for shade,t in [('29184b',1),(col1,.9),('ce347f',.75),('f75e97',.54),('ff9aa9',.3)]:
   rr=int(radius*t)
   cx=int(x+xx*sz);cy=int(yy*sz+rr-radius)
   d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr*.72),col(shade))
  for i in range(8):
   dot(d,cx+r.randint(-radius,radius),cy+r.randint(-radius,radius),r.choice(['ffdbb4','ff98ac','f872a5','701c72']))
 return a
def scene(short):
 r=random.Random(412 if short else 312)
 cloud=clouds(r,short);m1=mountain(r,0);m2=mountain(r,1)
 t1=towers(r,0,short); t2=towers(r,1,short)
 if short:
  up=[(0,'141955'),(18,'32358c'),(41,'7042aa'),(57,'db59a5'),(92,'ff8e96'),(121,'ffd88c'),(170,'ffb866')]
 else:
  up=[(0,'102968'),(18,'33489c'),(40,'7053b8'),(58,'ed74a2'),(85,'ffb977'),(112,'ffe79a'),(170,'ee8082')]
 c0=stepgradient(y,up,4)
 sun=np.hypot(x-70,y-65)
 radiance=1/(1+(sun/42)**3.2)
 c0+=radiance[:,:,None]*rgb('ca6122')
 c0=np.round(c0/6)*6
 inside=(sun<29)
 inside &= ~(((Y%6)<np.maximum(0,(Y-62)//7))&(Y>64))
 c0=np.where(inside[:,:,None],stepgradient(y,[(35,'fffddd'),(60,'fffcbc'),(87,'ffc473')],2),c0)
 sky=Image.fromarray(byte(c0))
 trees=[sakura(r,1) for i in range(4)]
 return sky,cloud,m1,m2,t1,t2,trees


def road(img,i,mono,short):
 # True sight-line reconstruction to the outside and inner running surfaces.
 d=g(img)
 v=80/3.6 if short else 70/3.6
 z=i/60*v
 if short and i>72:z+=(i-72)/60*10/3.6
 yaw=atan2(8.9,11.7)-atan2(335,2500)
 sn,cs=sin(yaw),cos(yaw)
 def proj(X,Y,Z):
  U=(X-8.9)*cs-(Z-11.7)*sn;V=(Y-1.6);D=-(X-8.9)*sn-(Z-11.7)*cs
  return round(192+500*U/D),round(119.4-500*V/D)
 def ray(xpos,ypos):
  def q(xx):
   dx=cs*((xx-192)/500)-sn
   return round(119.4+500*(1.6-ypos)*dx/(xpos-8.9))
  return [(0,q(0)),(384,q(384))]
 def stripe(x1,y1,x2,y2,c):
  poly(d,ray(x1,y1)+ray(x2,y2)[::-1],c)
 def rat(x1,y1,c):d.line(ray(x1,y1),col(c))
 if not mono:
  stripe(-2.33,.026,2.28,.026,'31235e')
  stripe(2.28,.026,2.28,-2.86,'181538')
  for k in range(-110,90):
   zz=k*.76-z
   if zz>7:continue
   c='51316c' if k%4 else '6d4289'
   poly(d,[proj(-1.6,.06,zz),proj(-1.6,.06,zz+.21),proj(2.18,.06,zz+.21),proj(2.18,.06,zz)],c)
  for xx in [-.75,.75]:
   stripe(xx-.1,.16,xx+.08,.16,'e85d93')
   stripe(xx+.08,.16,xx+.08,.0,'141736')
   rat(xx,.16,'ffd999')
  stripe(1.76,.09,2.20,.09,'532364')
  rat(2.00,.09,'b54595')
  rat(2.18,.09,'e66583')
  stripe(2.28,-.12,2.28,-.27,'522969')
  rat(2.28,-.14,'8752a5')
  rat(2.28,-.29,'ffb785')
  rat(2.28,-.65,'432469')
  rat(2.28,-.72,'1e345e')
  for k in range(-18,16):
   zz=k*5.5-z
   if zz>5:continue
   x0,y0=proj(2.28,-.4,zz)
   x1,y1=proj(2.28,-.4,zz+.46)
   x2,y2=proj(2.28,-.4,zz+2.23)
   line(d,x0,y0,x1,y1,'84fcff');line(d,x0,y0+2,x2,y2+2,'684edf')
 else:
  stripe(-.44,.32,.5,.32,'7e4785')
  rat(.44,.32,'ffa970')
  stripe(.5,.32,.5,-1.4,'1c1a4b')
  stripe(.50,-.19,.50,-.71,'39376a')
  rat(.50,.06,'fd6567')
  rat(.50,-.3,'7c65b9')
  rat(.50,-.81,'76fbff')
  for k in range(-9,6):
   zz=k*10-z
   if zz>6:continue
   a1=proj(0,-1.4,zz);a2=proj(0,-1.4,zz+1.3)
   poly(d,[a1,a2,(a2[0],216),(a1[0],216)],'222154')
@lru_cache(4)
def sprite(k):
 t=np.memmap(cars/(k+'.buf'),dtype=np.uint8,mode='r',shape=(2,1080,1920,4))
 def down(a):
  return np.array(Image.fromarray(a,'RGBA').resize((w,h),Image.Resampling.BOX),dtype='f')
 c=down(t[0]);surf=down(t[1])
 a=c[:,:,3]>91
 lum=c[:,:,:3].mean(axis=-1)
 z=surf[:,:,0]*48/255
 refl=surf[:,:,1];gloss=surf[:,:,2]/255
 # Restrained palette ramp, cooled shadows and white paint.
 v=sat((lum-27)/214)
 lo=stepgradient(v*100,[(0,'121330'),(12,'212054'),(26,'3c4078'),(47,'7976a6'),(65,'a5b3db'),(87,'d5eff9'),(100,'fffcea')],7)
 rgb1=lo+(c[:,:,:3]-lum[:,:,None])*1.45
 # Gradients quantised to a limited set of local swatches.
 dark=np.roll(lum,1,axis=1)-lum
 dark=np.maximum(dark,np.roll(lum,1,axis=0)-lum)
 rgb1[(dark>36)&(lum<186)]*=.5
 # Deliberate one-pixel ink line. Rim light where upper edges face the sun.
 ink=Image.fromarray((255*a).astype('u1'))
 ou=np.asarray(ink.filter(ImageFilter.MaxFilter(3)))>0
 ou&=~a
 lit=a & ~(np.roll(a,1,axis=0)&np.roll(a,1,axis=1))
 lit[:,-1]=False
 glass=(gloss>.45)&(lum<154)&a
 lamps=(gloss>.89)&a&(lum>155)
 body=Image.fromarray(a.astype('u1')*255)
 return rgb1,glass,z,refl,lit,lamps,ou,body,a
def drawTrain(img,k,i,short):
 body,glass,z,refl,lit,lamps,ou,alpha,a=sprite(k)
 sn=np.mod(.088*(z+.037*refl)-.033*i,1)
 q=body.copy()
 q[glass]+=rgb('0c1630')+sat(1.-sn[glass,None]*2)*rgb('29335c')
 q[(sn<.072)&glass]+=rgb('523c33')
 q[(sn>.104)&(sn<.133)&glass]+=rgb('163c50')
 q[a]+=sat(.54-y*.002-.00079*x)[a,None]*rgb('872103')
 q[lit]=q[lit]*.6+rgb('ffbd72')*.68
 q[q[:,:,2]>218]*=.984
 q[lamps]=rgb('fffbd4')
 q=np.clip((np.round(q/15+.38*dither[:,:,None])*15),0,255)
 q[ou]=rgb('17163c')
 img.paste(Image.fromarray(byte(q)),mask=Image.fromarray(byte((a|ou)*255)))
 # Fixed glints on lamp geometry.
 d=g(img)
 for yy,xx in np.argwhere(lamps&(X<190))[::10][:4]:
  if (i+xx)%14<5:glint(d,int(xx),int(yy),1+(i+xx)%4,'ffffff','e5fbff')


def skylineRail(d,i):
 # Layered metal footpath, neon rail and grid of deep windows.
 b(d,0,147,384,10,'151344')
 b(d,0,145,384,3,'513682')
 b(d,0,146,384,1,'ffa16e')
 for j in range(-1,24):
  xx=j*24+int(i*2.15)%24
  b(d,xx,149,22,4,'352763')
  b(d,xx+1,150,14,1,'396797')
  b(d,xx,149,4,1,'6df4ff')
  b(d,xx,152,3,29,'131440')
  b(d,xx,153,1,21,'5a2a7f')
def sparkle(d,x,y,s):
 x,y,s=round(x),round(y),round(s)
 if not s:return
 poly(d,[(x-s,y),(x-1,y-1),(x,y-s),(x+1,y-1),(x+s,y),(x+1,y+1),(x,y+s),(x-1,y+1)],'ffe280')
 glint(d,x,y,max(1,s//2),'fffffd','fffdeb')

def energy(img,i):
 d=g(img)
 # A spun crystal is caught by the lead train on each accented kick.
 t=i%24
 pal=[('2167c1','14afde','40fffc','b0fffb'),('aa2b6c','ff733e','ffdd27','ffff91'),('59286f','b83cbc','ff75cd','ffcefc'),('007766','09ceb0','40ffc1','c7ffe9')]
 q=pal[(i//24+1)%4]
 u=t/24
 xx=round(-32+127*u);yy=round(122-9*sin(pi*u))
 if i<72:
  a=round(6*abs(cos(2*pi*u)))+2
  for r in range(6,-1,-1):
   dot(d,xx-9-r*4,yy+int(sin(r*4+i)*3),q[3-r%3])
  poly(d,[(xx,yy-11),(xx+a+1,yy),(xx,yy+11),(xx-a-1,yy)],'281339')
  poly(d,[(xx,yy-10),(xx+a,yy),(xx,yy+10),(xx-a,yy)],q[0])
  poly(d,[(xx,yy-10),(xx+a,yy),(xx-a,yy)],q[2])
  poly(d,[(xx,yy-8),(xx+max(1,a-2),yy),(xx,yy+7),(xx-max(1,a-2),yy)],q[1])
  poly(d,[(xx,yy-9),(xx,yy+5),(xx-max(1,a-2),yy)],q[3])
  line(d,xx,yy-8,xx+a-1,yy,'fffbee')
  glint(d,xx-a+2,yy-4,abs(3-int(6*(u%1))),'fffef3','f4fff7')
 q=pal[(i//24)%4]
 if t<=12:
  for j in range(12):
   th=j*pi/6-.08*t;r=3+(17+.6*(j%3))*log(1+.38*t)
   a=round(96+r*cos(th));yy=round(118+1.14*r*sin(th))
   if j%3==0:sparkle(d,a,yy,max(0,4-t*.32))
   elif a<123:
    l=(12-t)*.8
    line(d,a,yy,a-l*cos(th),yy-l*sin(th),q[j%3+1])
    b(d,a-1,yy-1,2,2,q[3])
  if t<=4:glint(d,95,118,10-t*2,'fff8c2',q[2])
 # Low streaks, embers and clusters of drifting petals.
 r=random.Random(79)
 for j in range(65):
  qx=round((r.uniform(-280,360)+i*r.uniform(3,9))%615-100);qy=round(r.uniform(16,214)+7*sin(i*.15+j))
  width=r.randrange(7,27);bright=r.choice(["ffbf72","68dfff","fa6ba8"])
  if 84<qx<190 and 53<qy<156:continue
  if j%4:
   dot(d,qx,qy,'ffd7bb'if j%2 else 'fe719e')
   if j%3==0:
    line(d,qx+1,qy,qx+2,qy-1,'fa92ab')
    dot(d,qx+1,qy-1,'ffb5b5')
  else:
   b(d,qx,qy,width,1,bright)
 for j in range(8):
  u=(i+13*j)%16;xx=135+15*u;yy=162-u*2+int(sin(j*2+u*.11)*4)
  if yy>162-u*2:line(d,xx,yy,xx+8,yy-1,'ef69bc')
  if u<6:sparkle(d,xx,yy,max(1,3-.5*u))
 # The camera clears a very close flowering tree at entry and exits behind another.
 for j in (0,1):
  if (j==0 and i<9)or (j==1 and i>86):
   xx=round((i-2)*65)if not j else round((i-93)*65)
   frame=nearTree
   img.paste(frame,(xx,131),frame)
 # A final burst of velocity rides into the optical match cut.
 if i<8 or i>=78:
  gain=(8-i)/8 if i<8 else (i-78)/18
  r=random.Random(59)
  for k in range(49):
   xx=round((r.randrange(660)+i*r.randrange(13,27))%750)-235
   yy=round(r.uniform(0,55) if k%2 else r.uniform(164,216))
   ql=r.uniform(12,100)
   x2=xx+int(gain*ql)
   y2=yy+round((121-yy)*.0011*(x2-xx))
   c=r.choice(['a38bd7','feebad','80f6ff','f677bf'])
   if x2>xx:line(d,xx,yy,x2,y2,c)

nearTree=sakura(random.Random(744),4)

# Cinematic silhouettes, not claims about actual lines of sight on any route.
@lru_cache(8)
def palette(k):
 sc={'cd3':(1.06,.99,1.01),'sh2':(.99,1.,1.09),'wu2':(1.08,.93,.83),'gz5':(1.06,.84,1.04),
     'bjy':(1.13,.85,.81),'sjt':(1.08,.95,.92),'gzh':(1,.91,1.08),'szlh':(.77,1.13,1.16)}
 return [min(255,int(i*gain))for gain in sc[k] for i in range(256)]
@lru_cache(8)
def places(k):
 rear=Image.new('RGBA',(408,h));front=rear.copy()
 d=g(rear);r=random.Random(1445)
 night='211945';steel='44276a';gold='ffb460';hot='fffbca';orange='ff7643';frost='afffff';lilac='ab77ca'
 def block(x,y,ww,ht,face,light):
  b(d,x,y,ww,ht,face)
  b(d,x+ww-4,y,4,ht,night)
  line(d,x,y,x+ww-1,y,light)
  line(d,x,y,x,y+ht-1,light)
  for j in range(y+2,y+ht,3):
   for m in range(x+2,x+ww-2,4):
    if r.random()<.64:b(d,m,j,2,1,r.choice([light,lilac,'8ad1ec',orange]))
 def roof(x,y,w,rise,base='352363',ed='ffb062'):
  for i in range(2):
   v=y+2-i*2
   poly(d,[(x-w,v-3),(x-w+7,v-1),(x-w//2,v-4),(x,v-rise),(x+w//2,v-4),(x+w-7,v-1),(x+w,v-3),(x+w-4,v+2),(x,v+4),(x-w+4,v+2)],night if not i else base)
  for sign in (-1,1):
   d.line([(x,y-rise),(x+w//2*sign,y-4),(x+(w-7)*sign,y-1),(x+w*sign,y-3)],fill=col(ed))
   line(d,x,y+3,x+(w-4)*sign,y+1,'d76256')
   for i in range(3,w-4,4):
    line(d,x+sign*i,y-int((rise-1)*(1-i/w)**1.7),x+sign*(i+1),y+1,'64447d')
  line(d,x-w+7,y,x+w-7,y,ed)
 def lantern(x,y):
  line(d,x,y-5,x,y+5,orange)
  circ(d,x,y,3,'aa224c');circ(d,x-1,y,2,orange);b(d,x-2,y-1,2,3,hot)
 def colonnade(x,y,w,h):
  b(d,x-w,y,w*2,h,night)
  for j in range(x-w+1,x+w-2,5):
   b(d,j,y,3,h-3,'ac294d');b(d,j,y+3,2,h-7,gold)
   b(d,j,y,1,h-3,orange);dot(d,j+1,y+3,hot)
 def pearl(x,y):
  b(d,x-3,y+11,6,85,night)
  for a in (-3,1):b(d,x+a,y+16,2,67,'b482df')
  line(d,x,y,x,y+48,night);line(d,x+1,y+2,x+1,y+40,'cc285e')
  for s in (-1,1):
   for j in range(4):
    line(d,x+s*j,y+71,x+s*(j+17),121,'432467');line(d,x+s*j,y+72,x+s*(j+17),121,'85367d'if j else gold)
  for pos,rad in [(18,4),(34,10),(69,15)]:
   cy=y+pos
   circ(d,x,cy,rad+1,night)
   circ(d,x,cy,rad,'ec397b')
   for dy in range(-rad+1,rad):
    dx=round((rad*rad-dy*dy)**.5)
    line(d,x-dx,cy+dy,x+dx-1,cy+dy,'ff8490' if dy%2 else 'a83475')
    line(d,x+dx//2,cy+dy,x+dx-1,cy+dy,'783079')
    dot(d,x-dx,cy+dy,hot)
   b(d,x-rad-2,cy,2*rad+4,2,night);b(d,x-rad,cy,rad*2,1,gold)
  b(d,x-1,116,3,7,steel);glint(d,x,y,3)
 def waist(x,y):
  # A pair of swept parabolas, open diagonal lattice and revolving crown.
  b(d,x-1,y,3,26,steel);b(d,x,y,1,19,gold);glint(d,x,y,3)
  def width(j):return int(5.3+9*((j-28)/38)**2)
  for j in range(80):
   z=y+17+j;w=width(j)
   line(d,x-w,z,x+w,z,night)
   shade=['fb50a2','b848c8','784be5','4899ff','4af6fc','ffe863','ff574a'][min(6,j//11)]
   line(d,x-w+1,z,x+w-1,z,shade if j%3 else '623582')
   for m in range(-8,9):
    for s in [-1,1]:
     xx=m*6+s*j*.5
     if abs(xx)<w-.5:dot(d,x+xx,z,hot if s==1 else '4b2a83')
   dot(d,x-w,z,frost);dot(d,x+w,z,orange)
  for t,v in enumerate((night,hot,orange,night)):
   b(d,x-12,y+16+t,25,1,v)
 def crystal(x,y):
  for dy in range(y,123):
   span=dy-y;w=min(14,1+span//3)
   line(d,x-w,dy,x+w,dy,'393273')
   line(d,x-w,dy,x-1,dy,'6c64b0'if dy%3 else '85dbff')
   dot(d,x-w,dy,hot);dot(d,x+w,dy,frost)
   dot(d,x,dy,'fffbb6')
   for s in (-1,1):
    dot(d,x+s*round(w*max(.1,1-span/72)),dy,'e683ca')
    if span>30 and span%3:
     for xx in (2,6,10):dot(d,x+s*xx,dy,'81c6ef')
  glint(d,x,y,3)
 def hill(x,y,w):
  edge=[(x-w,y+43),(x-19,y+13),(x-14,y+18),(x,y),(x+8,y+8),(x+11,y+6),(x+w,y+43)]
  poly(d,edge,'8057b4')
  poly(d,[*edge,(x+18,y+23),(x+12,y+15),(x+14,y+20),(x+5,y+11),(x+2,y+17),(x-1,y+7),(x-10,y+21),(x-10,y+15),(x-17,y+24),(x-19,y+21)],'ffdfdf')
 if k=='cd3':
  for x,y in [(221,34),(285,21),(329,35),(362,41)]:hill(x,y,49)
  # Panda installation above illuminated riverside pavilion.
  d=g(front);x=56;y=58
  for s in (-1,1):
   circ(d,x+s*17,y-13,9,night);circ(d,x+s*17,y-14,5,'51316f')
  d.ellipse((x-24,y-19,x+24,y+19),fill=col('ffd9c5'),outline=col(night),width=2)
  d.ellipse((x-21,y-18,x+21,y+12),fill=col('fffbe4'))
  for s in (-1,1):
   xx=x+10*s
   d.ellipse((xx-6,y-7,xx+6,y+6),fill=col(night))
   circ(d,xx+s*3,y+3,4,night)
   circ(d,xx-1,y-3,2,hot);dot(d,xx+1,y,frost)
   b(d,xx+s*8-2,y+6,5,2,'f09689')
  b(d,x-3,y+4,7,2,night);b(d,x-1,y+6,3,2,night)
  line(d,x-4,y+8,x,y+10,night);line(d,x,y+10,x+4,y+8,night)
  b(d,-10,108,210,7,steel)
  for xx in [-4,24,55,86,110]:
   colonnade(xx,96,16,15);roof(xx,96,21,8)
   for s in (-1,1):lantern(xx+11*s,103)
   circ(d,xx,132,17,steel);circ(d,xx,132,14,gold);circ(d,xx,132,13,night)
  colonnade(x,82,17,14);roof(x,84,27,10);roof(x,95,29,8)
  for s in (-1,1):circ(d,x+16*s,76,5,night)
 if k=='sh2':
  for dy in range(24,123):
   u=(dy-24)/99
   radius=round(11+10*u)
   mid=315-round(sin(u*5)*3)
   line(d,mid-radius,dy,mid+radius,dy,'463277')
   line(d,mid-radius+1,dy,mid+round(cos(4*u)*radius*.8),dy,'6776be'if dy%3 else '60cded')
   dot(d,mid+round(cos(4*u)*radius*.8),dy,hot)
   dot(d,mid-radius,dy,frost)
  line(d,301,24,327,24,hot)
  for i in range(13):
   zz=39+i*7;xx=266+round(4*cos(i*.36))
   block(xx,zz,19+i,7,'593c8c',frost)
  block(22,71,17,52,'4f4284',gold)
  d=g(front);pearl(58,26)
  for x in [91,109,120]:block(x,69+x%25,11,40,steel,'61edfa')
 if k=='wu2':
  # Dissimilar cable towers and a two-level truss deck.
  d=g(front)
  for xx,yy in [(49,33),(302,46)]:
   for s in (-1,1):
    for j in range(9):
     xb=xx+s*(22+10*j)
     line(d,xx+s*2,yy+3*j,xb,95,night)
     line(d,xx+s*2,yy+1+3*j,xb,96,hot)
     b(d,xb,94,2,3,gold)
    poly(d,[(xx-4,yy),(xx+4,yy),(xx+s*16+4,96),(xx+s*16-4,96)],steel)
    line(d,xx+s*3,yy,xx+s*20,96,gold)
    line(d,xx+s,yy,xx+s*13,96,orange)
   b(d,xx-9,65,19,4,night);b(d,xx-10,66,21,1,orange)
   glint(d,xx,yy-1,3)
   poly(d,[(xx-19,104),(xx+19,104),(xx+9,123),(xx-9,123)],night)
  b(d,0,95,394,13,night)
  for j in range(0,404,12):
   line(d,j,105,j+6,97,orange);line(d,j+6,97,j+12,105,orange)
   b(d,j,95,9,1,hot)
  b(d,0,107,398,1,gold)
  for x in (86,201,314,329):
   yy=42+x%12
   d.line([(x-4,yy-2),(x-1,yy-1),(x,yy+1),(x+3,yy-3),(x+6,yy-4)],fill=col(night))
 if k in ('gz5','gzh'):
  crystal(268,30);block(325,40,24,78,'522d88',frost)
  d=g(front);waist(56,25)
  for xx in (-4,118):
   line(d,xx,98,xx,121,steel);line(d,xx,99,xx+78,120,gold)
  for i in range(120):
   yy=round(104+.004*(i-59)**2)
   b(d,i,yy,1,3,steel);dot(d,i,yy,hot)
   if i%7==0:line(d,i,yy+2,i,120,'bd4b7d')
  b(d,0,119,122,3,gold)
 if k=='bjy':
  for yy in range(31,112):
   u=(yy-56)/42;rise=round(10+u**2*5);xx=283
   b(d,xx-rise,yy,2*rise,1,'612c6a');b(d,xx-rise,yy,rise,1,'ff7e67' if yy%3 else gold);dot(d,xx+rise,yy,hot)
  d=g(front)
  for j in range(5):b(d,3+j*4,122-j*4,108-j*8,4,hot if j%2 else steel)
  for j in range(2,-1,-1):
   xx=55;yy=59+17*j;half=26+8*j
   colonnade(xx,yy,half-8,17)
   for dx in range(-half,half+1):
    u=abs(dx/half)
    p=yy-round((15 if j==0 else 12)*((1-u)**1.4))
    q=yy+round(3*(1-u*u))
    line(d,xx+dx,p,xx+dx,q,'124f86'if dx%4 else '2561a6')
    dot(d,xx+dx,p,'79b5cc');dot(d,xx+dx,q-2,gold);dot(d,xx+dx,q-1,night)
    dot(d,xx+dx,q,orange)
    if dx%3==0:dot(d,xx+dx,q+1,hot)
  b(d,54,36,3,9,orange);circ(d,55,39,3,hot);glint(d,55,35,3)
 if k=='sjt':
  # Sheshan hill and the observatory.
  for i in range(88,398):
   yy=round(77-30*exp(-((i-285)/65)**2)+1.8*sin(i*.34))
   line(d,i,yy,i,96,'473474')
   dot(d,i,yy,'a37cb1')
  circ(d,284,39,9,'f7cfba')
  circ(d,287,39,6,'8d689c')
  b(d,270,38,28,14,'bd78a6')
  b(d,270,38,28,2,night)
  b(d,267,45,34,2,gold)
  for m in range(6):b(d,273+m*4,41,2,3,night)
  d=g(front);x=55
  for m in range(8,-1,-1):
   y=43+9*m;w=10+m
   colonnade(x,y,w-3,13);roof(x,y,w+4,7,'514277')
  b(d,x-1,24,2,14,night);glint(d,x,25,2)
  for xx in (-4,88,124):colonnade(xx,103,16,24);roof(xx,103,26,10)
 if k=='szlh':
  block(260,34,29,89,'392973','78eeef');block(308,40,12,75,steel,gold)
  block(24,62,18,61,'42468c',frost);block(77,72,21,51,'3e5390',frost)
  d=g(front);crystal(57,25)
  for i in range(116):
   yy=round(100+3*cos(i*.062))
   b(d,i,yy,1,123-yy,'383679');b(d,i,yy,1,5,'6c79ac');dot(d,i,yy,frost)
   if i%4==0:b(d,i,yy+5,1,122-yy-4,gold)
   if i%18==0:b(d,i,yy+2,4,122-yy-2,night)
 return rear,front

def render(back,ver,i):
 short=ver=='short'
 k=keys[ver][i//24]
 sky,cloud,m1,m2,t1,t2,trees=back
 frame=sky.copy()
 d=g(frame)
 r=random.Random(225)
 def layer(elem,delta):
  off=round(i*delta)
  frame.paste(elem,(off,0),elem)
 def streak(x,y,l,c):
  for m in range(l):dot(d,x+m,y-m//4,c)
 for j in range(99):
  px=(r.randrange(384)+i//18)%384;py=r.randrange(45)
  dot(d,px,py,r.choice(['86acf6','ffffdf','a681e4']))
  ph=(i+j*16)%71
  if ph<8:glint(d,px,py,2-abs(ph-4)//3,'ffe5c2','db77c9')
 for j in range(2):
  xx=316-3*i+j*69;yy=-8+j*21+round(.64*i)
  line(d,xx,yy,xx+61,yy-13,'a692fe')
  line(d,xx,yy,xx+26,yy-6,'ffc79e')
  line(d,xx,yy,xx+10,yy-2,'fffacb')
  glint(d,xx,yy,2,'fffeef','ffc99f')
 layer(cloud,.14);layer(m1,.24);layer(m2,.41)
 layer(t1,.56)
 # Different skyscapes in each 24-frame movement.
 off=-175+round(i*.88)
 frame.paste(t2,(off,24),t2)
 layer0,layer1=places(k)
 frame.paste(layer0,(round((i%24-12)*.23),0),layer0)
 frame.paste(layer1,(round((i%24-12)*.54),0),layer1)
 if k=='cd3' and 12<=i<=15:
  cx=66+round((i%24-12)*.54)
  circ(d,cx,56,3,'211945');line(d,cx-3,56,cx,54,'fffbca');line(d,cx,54,cx+3,56,'fffbca')
 frame=frame.point(palette(k))
 # Animated river reflections and quayside lights.
 r=random.Random(937)
 top=123
 a=np.asarray(frame)
 dy=np.arange(1,94)[:,None]
 row=(123-dy+np.sin(dy*2+i*.21)*6).astype('i').clip(0,121)
 dx=(x-i*.07+(np.sin(dy*.45+x*.142+i*.157)*7)).astype('i')%384
 wet=a[row,dx,:]*(.68-dy[:,:,None]*.004)+rgb('0a0c36')
 frame.paste(Image.fromarray(byte(wet)),(0,top))
 d=g(frame)
 for j in range(124):
  xx=(r.randrange(412)+i*r.random()*.57)%404-12;yy=r.randrange(123,176)
  z1=r.choice(['e47390','ffb37a','f68c8f','ffb68f']);z2=r.choice(['703d9e','7a4793','9568c4','6f84ba','f26098'])
  if abs(xx-69)<32 and j%3:
   c=z1
  else:c=z2
  line(d,xx,yy,xx+r.randrange(3,11),yy,c)
 # Lamps and flowering trees on an intervening footbridge.
 skylineRail(d,i)
 for j in range(-1,4):
  xx=(j*173+round(i*1.86))%692-177
  yy=147
  frame.paste(trees[j%4],(xx+49,yy-49),trees[j%4])
 for j in range(-1,5):
  xx=j*115+round(i*2.15)%115-35
  line(d,xx,96,xx,148,'1f214e')
  line(d,xx+1,96,xx+1,148,'473988')
  b(d,xx-5,95,11,3,'2b2351')
  b(d,xx-4,97,9,2,'ff986c')
  b(d,xx-2,97,5,1,'fff7cd')
  glint(d,xx,98,2,'fff6cb','ff986c')
 road(frame,i,k=='wu2',short)
 drawTrain(frame,k,i,short)
 energy(frame,i)
 # Move to a deliberately overscanned artboard on the last three eighth notes.
 zoom=round(12*(sin(pi*i/95)**2)+20*max(0.,(i-77)/18)**2)
 if zoom:
  frame=frame.crop((zoom,zoom//2,w-zoom,h-zoom//2)).resize((w,h),Image.Resampling.NEAREST)
 return frame

def main(ver,test):
 back=scene(ver=='short')
 if test:
  grid=Image.new('RGB',(w*2,h*2))
  for j,i in enumerate([12,36,60,84]):
   f=render(back,ver,i);grid.paste(f,(w*(j%2),h*(j//2)))
  grid.resize((w*4,h*4),Image.Resampling.NEAREST).save(target/f'{ver}.png')
 else:
  cmd=f'ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size {w}x{h} -framerate 60 -i pipe:0 -an -filter_threads 1 -vf scale=1920:1080:flags=neighbor:out_color_matrix=bt709,format=yuv420p -c:v libx264 -threads 1 -crf 12 -preset veryfast -colorspace bt709 -color_trc bt709 -color_primaries bt709'.split()
  pipe=sp.Popen(cmd+[str(target/f'{ver}.mp4')],stdin=sp.PIPE)
  for i in range(96):
   f=render(back,ver,i)
   pipe.stdin.write(f.tobytes())
  pipe.stdin.close()
  assert pipe.wait()==0
if __name__=='__main__':
 for v in sys.argv[1:]:
  if v in keys:main(v,'test' in sys.argv)
