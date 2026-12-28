"""Travelling camera, atmospheric layers, optical transitions and the passing 25G window."""
from timeline import *
mount=np.array(Image.open(D/'mount.png').convert('RGB'))
lens=ct.CDLL(str(D/'lens.so'))
lens.frame.argtypes=lib.frame.argtypes+[ct.c_int,ct.c_float]
lens.frame.restype=None
def gradient(x,y,x2,y2,colors,positions=None,blend=sk.BlendMode.kSrcOver):
 return sk.Paint(Shader=sk.GradientShader.MakeLinear([(x,y),(x2,y2)],[ccol(c,a) for c,a in colors],positions),BlendMode=blend)
def glow2(x,y,w,h,c,a=1):
 cv.save();cv.translate(x,y);cv.scale(w,h)
 sh=sk.GradientShader.MakeRadial((0,0),1,[ccol(c,a*k)for k in (1,.47,.14,.04,0)],[0,.13,.39,.66,1.])
 cv.drawCircle(0,0,1,sk.Paint(Shader=sh,BlendMode=sk.BlendMode.kPlus));cv.restore()
sample=sk.SamplingOptions(sk.FilterMode.kLinear)
def frame(k,d,rush,pulse,t,mode,u,tunnel):
 c=catalog[k]
 lens.frame(pix,car(k),mount if mode in(2,4) else sky,bytype[c['kind']],d,c['speed'],pulse,rush,t,int(k in ('hkt','hkt2')),int(os.getenv("THREADS","4")),tunnel,max(0,min(1,(c["speed"]-100)/300)),mode,u)
def optic(z,theta=0,dx=0,dy=0,ax=846,ay=518):
 if z==1 and theta==0 and dx==0 and dy==0:return
 image=surf.makeImageSnapshot()
 cv.save();cv.translate(ax+dx,ay+dy);cv.scale(z,z);cv.rotate(theta);cv.translate(-ax,-ay)
 cv.drawImage(image,0,0,sample);cv.restore()
def rr(x,y,w,h,r,c,a=1):
 cv.drawRoundRect(sk.Rect.MakeXYWH(x,y,w,h),r,r,paint(c,a))
def window(q,t):
 z=1.-smooth(q/.225)+smooth((q-.747)/.253)
 w=1530+1430*z
 h=787+693*z
 x=916-w/2+130*cos(pi*q);y=503-h/2+38*sin(q*pi)
 cv.save()
 cv.rotate(-2.7+q*5.,960,540)
 for m,corner,c in ((2,74,'#090F17'),(14,86,'#535868'),(19,92,'#9E866A'),(26,100,'#522D19'),(34,104,'#CB8752'),(43,119,'#402823')):
  r=sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x-m,y-m,w+2*m,h+2*m),corner,corner)
  cv.clipRRect(r,sk.ClipOp.kDifference,True)
  box(-140,-120,2200,1400,c)
 cv.drawRect(sk.Rect.MakeXYWH(-150,-95,2210,1350),gradient(0,-30,0,1100,[('#594039',1),('#BE7542',1),('#895834',1),('#473127',1),('#12131C',1)]))
 for xx in (x-134,x+w+134):
  box(xx,-100,2,1340,'#270D0D',.5)
  box(xx+2,-100,1,1340,'#FFCB83',.36)
  for yy in range(230,1070,238):
   cv.drawCircle(xx+24,yy,8,paint('#2B1A15'))
   cv.drawCircle(xx+24,yy-2,6,paint('#957555'))
 rr(x-65,y+h+53,w+130,24,11,'#AD7544')
 rr(x-68,y+h+69,w+136,23,8,'#2E181B')
 cv.restore()
 alpha=1-z
 shade(0,y+4,W,138,'#210C05',.66*alpha,0)
 glow2(x+w*.8,y+50,525,156,'#FFA957',.34*alpha)
 glow2(280+920*q,y+52,385,9,'#FFB249',.67*alpha)
 cv.save();cv.rotate(-9,960,540)
 for j in range(3):
  shade(x+w*.25,y+66+j*19,w*.59,12,'#FFD690',.25*alpha,0)
 cv.restore()
 # A platform pillar connects the carriages across the cut.
 for a in [.25,.75]:
  wipe((q-a)*4,.62)
def wipe(q,amp=1.):
 if abs(q)>.207:return
 x=960+q*6700
 cv.save();cv.translate(x,0)
 cv.drawRect(sk.Rect.MakeXYWH(-266,-10,532,1100),gradient(-266,0,266,0,[(black,0),(black,.76*amp),('#071322',amp),('#73efff',.72*amp),(black,.97*amp),(black,.28*amp),(black,0)],[0,.18,.39,.49,.57,.85,1]))
 glow2(0,404,340,910,'#90E6FF',amp*.21);cv.restore()
r=np.random.default_rng(222)
particles=r.uniform(0,1,(4,1560))
def weather(time,rain,amount):
 if amount<.03:return
 for j,(speed,count) in enumerate(((.4,910),(.85,465),(1.37,176))):
  x,y,_,l=particles[:,sum([910,465][:j]):sum([910,465][:j+1])]
  if rain:
   m=(x*2240-2340*speed*time)%2240 - 130
   n=(y*1320+1110*speed*time)%1320 - 85
   s=13.6*speed*(.67+l)
   path=sk.Path()
   for a,b,c in zip(m,n,s):
    path.moveTo(a,b);path.lineTo(a-c,b+.44*c)
   cv.drawPath(path,sk.Paint(Style=sk.Paint.kStroke_Style,StrokeWidth=1.18+j*.56,AntiAlias=True,Color=ccol('#ACDDFF',amount*(.215-j*.017))))
  else:
   m=(x*2160-1340*speed*time+34*np.sin(x*43+time*.3))%2160-63
   n=(y*1170+194*speed*time+12*np.sin(time*1.2+y*82))%1170-74
   path=sk.Path()
   for a,b,c in zip(m[:count//2],n[:count//2],l[:count//2]):
    path.moveTo(a,b);path.lineTo(a-(2+8*c)*speed,b+2*speed)
   cv.drawPath(path,sk.Paint(Style=sk.Paint.kStroke_Style,StrokeCap=sk.Paint.kRound_Cap,StrokeWidth=1.7+j*1.64,AntiAlias=True,Color=ccol('#FFF7EA',amount*(.57-j*.08))))
def local(ver,n):
 b,name,start,end=shot(ver,n)
 u=(n-start)/(end-start);t=n/60
 k,d,p,ph=detail(ver,n)
 pulse=(1-clamp(ph/.46))**2
 mode={'river':0,'window':0,'alps':2,'span':4,'tunnel':3,'trace':6,'storm':1,'night':5}[name]
 tunnel=1 if name=='tunnel' else 0
 if name=='river':tunnel=1-smooth(u*5.3)
 if name=='night':tunnel=smooth((u-.86)/.15)
 if name=='trace':tunnel=.79
 if name=='storm':d+=1633
 if mode==2:d=d-(241 if ver=='short' else 56)
 if mode==4:d+=188
 frame(k,d,p/len(sheets[ver]),pulse,t,mode,u,tunnel)
 if name=='river':
  optic(1.024+.33*(1-smooth(u*8))+.13*smooth((u-.32)*2),-.51-1.00*cos(u*2*pi),ax=843)
  glow2(500+1040*u,238,436,540,'#FE7E54',.32*sin(u*pi))
  if n<106:
   glow2(1720-(n-96)*163,540,780,1200,'#FF894B',.76*(1-smooth((n-96)/10)))
 elif name=='window':
  optic(1.015+.199*sin(u*pi)**4)
  window(u,t)
 elif name=='alps':
  optic(1.26-.226*smooth(u),-1.58+u*2,ax=725,ay=516)
  weather(t,False,.9*sin(u*pi)**.4)
 elif name=='span':
  optic(1.04+.29*smooth(u),-1.+3.28*smooth(u),ax=786,ay=503)
  glow2(1720-1420*u,310-140*u,430,130,'#FFAC53',.25)
 elif name=='tunnel':
  optic(1.062+.38*smooth(u),-1.53+7.2*u,ax=791,ay=474)
  if end-start>70:
   wipe((u-.47)*5)
 elif name=='storm':
  optic(1.15-.1*sin(u*pi),2.81*sin(u*pi*2))
  weather(t,True,.96)
  for flash in (.22,.72):shade(0,0,W,H,'#A9DAFF',.37*exp(-abs(u-flash)*48),0)
 elif name=='night':
  optic(1.079+.23*sin(u*pi),3.2-6.4*u,ax=854)
 elif name=='trace':optic(1.12+.05*sin(u*2*pi),-1.34*cos(u*pi))
 # discrete cutting beam catching edge of a body
 if pulse>.04:shade(0,0,W,240,'#ABF9FF',.077*pulse,0)
 if name in ('trace','storm','span','window','river','night','alps','tunnel'):
  wipe((n-end-1)/29,.97)
 if ver=='all' and b==61:glass(n-start)
 if ver=='all' and b==29:
  box(0,0,W,H,'#0247A1',.165)
  glow2(W,0,1580,920,'#2287FE',.30)
 if ver=='all' and b==25:box(0,0,W,H,'#156A75',.129)
@functools.lru_cache(4)
def plate(name):
 return sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(base/'Fine/Metro/gallery'/name)))
def glass(idx):
 w=smooth((idx-8)/22)*(1-smooth((idx-151)/27))
 if w<.0001:return
 x=2020-797*w
 slant=185
 cv.save()
 trail=sk.Path();trail.moveTo(x+slant,0);trail.lineTo(x,H);trail.lineTo(W,H);trail.lineTo(W,0);trail.close()
 cv.clipPath(trail,True)
 if idx<88:
  name='doors/cd3_%02d.jpg'%int(24*smooth((idx-23)/60))
  tag='成都 3 号线    /    车门联动'
  z=1+.21*smooth((idx-49)/42)
 else:
  name='inside_cd3.jpg';tag='成都 3 号线    /    客室'
  z=1.02+.48*smooth((idx-88)/99)
 im=plate(name)
 a=H/im.height()*z
 cv.drawImageRect(im,sk.Rect.MakeXYWH(1590-im.width()*a*.5,540-H*z*.50,im.width()*a,H*z),sample)
 shade(x,0,990,313,black,.71,0)
 shade(x,726,990,360,black,0,.54)
 txt(tag,1832,173,33,F,1,0,-.09,1,490,True)
 cv.restore()
 quad(x,0,11,H,slant,black)
 quad(x+11,0,6,H,slant,'#5DEFFF')
def plates(ver):
 start=time.time()
 for b,name,i,j in shots(ver):
  if name not in external and name!='launch':
   path=D/f'clip-{ver}-{b}.raw'
   if path.exists() and path.stat().st_size==(j-i)*W*H*4:continue
   with path.open('wb') as fp:
    for n in range(i,j):
     local(ver,n)
     if (n-i)%48==10:save(D/f'ck{ver}{n:04}.jpg',620)
     fp.write(memoryview(pix))
   print(ver,name,i,j,'elapsed',round(time.time()-start,2),flush=True)
if __name__=='__main__':
 for v in sys.argv[1:]:plates(v)
