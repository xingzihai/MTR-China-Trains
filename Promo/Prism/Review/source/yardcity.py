"""Sixteen individually drawn skyline shows above the rolling shed. One city per beat.
Run from MTR with PYTHONPATH pointing at Prism, Velocity and Shift source."""
from prism import *
from pathlib import Path
import os,sys
from PIL import Image,ImageFilter
y=Path(os.getenv("YARDCITY_TMP","/tmp/prism-firstwatch/yardcity"))
y.mkdir(parents=True,exist_ok=True)
# Get the original lens and world-space grid without making any 3D allocations.
src=Path(__file__).resolve().parents[3]/'Shift/source/depot.py'
code=src.read_text()
m=dict(globals())
exec(code[code.index('roster='):code.index('ctx=gl.')],m)
rig=m['rig']
roster=m['roster']
cities="青岛 长沙 郑州 武汉 芜湖 贵阳 深圳 合肥 北京 广州 无锡 太原 大连 上海 杭州 香港".split()
labels2='QINGDAO CHANGSHA ZHENGZHOU WUHAN WUHU GUIYANG SHENZHEN HEFEI BEIJING GUANGZHOU WUXI TAIYUAN DALIAN SHANGHAI HANGZHOU HONG_KONG'.split()
assert all(detail('all',1176+i*24)[0]==k for i,k in enumerate(roster))
orange='#FF743A';aqua='#50F9FF';warm='#FFD47A';night='#061831';roof='#091826';cream='#FFF3D7';scarlet='#FF4A2D'
def poly(coords,col,alpha=1):
 path=sk.Path();path.moveTo(*coords[0])
 for v in coords[1:]:path.lineTo(*v)
 path.close()
 cv.drawPath(path,paint(col,alpha))
def disk(x,z,r,c,a=1):cv.drawCircle(x,z,r,paint(c,a))
def truss(x0,x1,y0,y1,c,w=3):stroke(x0,y0,x1,y1,c,w)
def pagoda(x,levels,h,w,c=warm,base=0,cone=0):
 step=(h-18)/levels
 for j in range(levels):
  yy=base-step*(j+1)
  sx=.5*w*(1-j*.39/levels)
  box(x-sx*.67,yy,sx*1.34,step+1,'#592038')
  for k in range(-3,4):
   box(x+sx*.176*k-sx*.055,yy+step*.21,sx*.105,step*.60,c,.91)
  box(x-sx*.75,yy+step*.86,1.50*sx,step*.1,c)
  peak=0 if j+1<levels else 16.
  t=min(9,sx*.15)
  if cone:
   cv.drawOval(sk.Rect.MakeXYWH(x-sx,yy-5,2*sx,12),paint(c))
   poly([(x-sx,yy),(x+sx,yy),(x,yy-peak-6)],'#0C4876')
   stroke(x,yy-peak-6,x-sx,yy,aqua,1.7)
  else:
   poly([(x-sx,yy-t),(x-.6*sx,yy-3),(x-.4*sx,yy-6),(x,yy-7-peak),(x+.4*sx,yy-6),(x+.6*sx,yy-3),(x+sx,yy-t),(x+sx*.8,yy+3),(x-sx*.8,yy+3)],roof)
   for k in (-1,1):
    stroke(x,yy+2,x+.76*sx*k,yy+1,c,2)
    stroke(x+.76*sx*k,yy+1,x+sx*k,yy-t,c,2)
 stroke(x,base-h+3,x,base-h-7,c,2)
 disk(x,base-h-7,2.2,cream)
def tower(x,w,h,c):
 poly([(x-w/2,0),(x-w*.4,-h*.67),(x,-h),(x+w*.4,-h*.67),(x+w/2,0)],night)
 for j in (-1,1):
  stroke(x+w/2*j,0,x+w*.39*j,-h*.73,c,3)
  stroke(x+w*.39*j,-h*.73,x,-h,c,3)
 for i in range(3,round(h*.78),6):stroke(x-w*.34,-i,x+w*.34,-i,c,1,.81)
 stroke(x,0,x,-h+8,cream,1.8)
def bridge(lenx,h,gold=False):
 col=warm if gold else aqua
 for sign in (-1,1):
  x=sign*lenx*.5
  for d in [-1,1]:
   stroke(x+d*h*.12,0,x,-h,col,6)
   for i in range(1,12):
    stroke(x,-h+2*i,x+d*.045*lenx*i,-23,col,1.3,.78)
  disk(x,-h,3,scarlet)
 box(-lenx,-23,2*lenx,7,roof)
 box(-lenx,-20,2*lenx,2.6,cream)
def icon(i):
 if i==0: # May wind
  for a in range(13):
   t=a/12.;w=68+52*sin(t*pi)
   cv.save();cv.translate(22*cos(t*7),-5-a*10.7);cv.rotate(-13+28*t)
   cv.drawOval(sk.Rect.MakeXYWH(-w/2,-11,w,20),paint('#B61A49'))
   cv.drawOval(sk.Rect.MakeXYWH(-w/2,-10,w,14),paint(scarlet))
   cv.drawOval(sk.Rect.MakeXYWH(-w/2,-9,w,5),paint('#FF9C47'));cv.restore()
  for s in [-185,168]:poly([(s,0),(s+25,-77),(s+29,-4)],cream)
 if i==1: # riverside pavilion
  box(-103,-22,206,23,roof)
  pagoda(0,3,82,163,warm,-20)
  pagoda(-134,2,66,59);pagoda(134,2,66,59)
  box(-170,-9,340,3,cream)
 if i==2:
  for x in (-23,23):
   pagoda(x,12,149,58)
   disk(x,-128,11,roof);disk(x,-128,9,cream)
   stroke(x,-128,x+6,-124,night,2);stroke(x,-128,x,-136,night,2)
   stroke(x,-142,x,-173,orange,2)
 if i==3:
  pagoda(0,5,155,172)
  pagoda(-127,1,56,79);pagoda(127,1,56,79)
  box(-174,-8,348,3,warm)
 if i==4:bridge(260,140)
 if i==5:
  for x in range(-140,160,40):
   box(x-20,-24,40,30,'#384160')
   disk(x,-4,16,night)
   disk(x,-4,13,'#833F42')
  box(-164,-30,328,7,warm)
  pagoda(0,3,116,127,warm,-27)
 if i==6:
  tower(0,76,180,aqua);tower(-81,44,95,orange);tower(71,41,62,ICE)
 if i==7:pagoda(0,5,144,106,warm);box(-78,-6,156,4,cream)
 if i==8:
  for j in range(3):box(-123+18*j,-8-10*j,246-36*j,9,cream)
  pagoda(0,3,111,170,warm,-28,1)
  disk(0,-147,5,warm)
 if i==9: # twisted lattice
  for k in range(18):
   a=k*pi/9
   stroke(43*cos(a),0,30*cos(a+2.33),-139,[orange,aqua,cream][k%3],1.6)
  for j in range(19):
   f=j/18;w=hypot(43*(1-f)+30*f*cos(2.33),30*f*sin(2.33))
   stroke(-w,-139*f,w,-139*f,'#FF6FCD',1.4)
  box(-30,-142,60,5,cream);stroke(0,-144,0,-183,cream,3)
  stroke(0,-153,0,-176,orange,5);disk(0,-183,2,scarlet)
 if i==10: # white lighthouse and sails
  poly([(-24,0),(-16,-99),(16,-99),(24,0)],cream)
  box(-23,-104,46,10,scarlet);box(-18,-129,36,25,roof)
  box(-15,-124,30,17,warm)
  poly([(-23,-129),(0,-145),(23,-129)],scarlet)
  for x in (-103,110):
   poly([(x-36,-3),(x+4,-70),(x,-4)],aqua)
   poly([(x+5,-58),(x+6,-4),(x+31,-4)],cream)
 if i==11:
  for x in (-59,59):pagoda(x,13,159,58)
 if i==12:
  for x in (-120,120):
   box(x-5,-135,11,140,warm)
   for z in (-111,-28):box(x-12,z,24,4,cream)
  for j in range(-264,265,6):
   h=min(124,42+83*(j/120)**2) if abs(j)<120 else max(12,125-(abs(j)-120)*.77)
   disk(j,-h,3.1,aqua);stroke(j,-h,j,-19,aqua,1)
  box(-288,-20,576,5,cream)
 if i==13:
  tower(78,46,143,aqua)
  for j in [-1,1]:stroke(-44+30*j,0,-44,-72,cream,5)
  box(-48,-157,8,157,cream)
  for yy,r in [(-55,24),(-122,17),(-149,7)]:
   disk(-44,yy,r,'#F966B8');disk(-44,yy-3,r*.72,'#D82465');stroke(-44-r,yy,-44+r,yy,cream,2)
  stroke(-44,-143,-44,-181,cream,2)
  poly([(12,0),(17,-116),(54,-116),(55,0)],aqua)
  poly([(22,-111),(48,-111),(43,-94),(26,-94)],roof)
 if i==14:
  pagoda(0,5,149,105)
  for x in (91,113,135):stroke(x,0,x-2,-47,cream,4);disk(x-2,-47,5,cream)
 if i==15:
  poly([(-30,0),(-30,-90),(-2,-158),(36,-103),(36,0)],night)
  for j in range(3):
   stroke(-30,-j*44,35,-(j+1)*44,aqua,3);stroke(-30,-(j+1)*44,35,-j*44,cream,2)
  stroke(-30,-92,-2,-158,cream,3);stroke(-2,-158,36,-104,cream,3)
  for x in (-1,7):stroke(x,-131,x,-181,aqua,2)
  box(89,-108,42,110,night)
  for j in range(9):box(88+j*5,-101-13*sin(pi*j/8),2,113,aqua)
  for j in (-148,-107):
   box(j,-80,27,81,'#0A2440')
   for k in range(6):box(j,-75+12*k,27,2,warm)
def skyline(i):
 rng=random.Random(i+318)
 pair=['#FF6579','#FF805C','#AE75E7','#EF5B91','#5DA8FB','#DE736B','#8E8AFF','#BB77FA'][i%8]
 box(0,0,W,316,night)
 shade(0,0,W,240,pair,.12,1)
 glow2(1099,145,560,160,pair,.43)
 for b in range(2):
  x=0
  while x<W:
   w=rng.randint(20,63)
   h=rng.randint(25,139)*(1-.72*exp(-((x-1050)/296)**2))*(1-.31*b)
   h*=smooth(abs(760-x)/200)*.89+.11
   box(x,225-h,w,h,('#19264A','#09182F')[b],.73+.27*b)
   l=rng.choice([aqua,warm,'#66A5FF','#D9A1FF'])
   box(x,225-h,w,2,l,.4)
   for k in range(6,int(h-5),8):
    for j in range(3,w-3,8):
     if rng.random()>.53:box(x+j,225-h+k,4,3,l,rng.uniform(.28,.95))
   x+=w+1
 disk(1146,119,65,'#FFD5AC',.7)
 cv.save();cv.translate(1050,219);icon(i);cv.restore()
 # City identification in the display, separate from the original HUD.
 txt(cities[i],825,154,81,cream,1,0,-.09,.5,226,True)
 txt(labels2[i].replace('_',' '),817,196,25,aqua,1,1,-.057,.5,217,True)
 box(0,220,W,80,night)
 for j in range(0,1920,5):
  box(j,222,4,rng.uniform(2,20),rng.choice([aqua,orange,warm]),rng.uniform(.08,.55))
 for z in range(0,248,4):box(0,z,W,1,night,.27)
 box(0,239,W,3,'#A0FAFC')
 box(0,243,W,15,'#071221');box(0,251,W,3,orange)
 for x in range(72,1910,285):
  if abs(x-945)<300:continue
  box(x,0,13,244,night)
  box(x+13,0,2,244,ICE,.62)
  box(x-7,235,27,14,night)
 return np.minimum(255,pix[:258].astype("u2")*6//5).astype("u1")
def project(i):
 eye,v=rig(i)
 def xy(x,z):
  a=v@np.array([x,.07,z,1])
  return 960*(1+a[0]/a[3]),540*(1-a[1]/a[3])
 return xy
def process(i,a):
 p=i/384
 up=smooth((i-57)/94)*(1-smooth((i-270)/91))
 offset=35+round(59*up+51*smooth((i-290)/40))
 # Soft buoyancy in the wall and passing light, synchronized to camera crane.
 u=round(19*sin(i*.031)+7*cos(i*.019))
 pix[offset:]=a[:-offset]
 pix[:258]=np.roll(bgs[i//24],u,axis=1)
 glow2(2720*(i%24)/24-270,238,428,27,ICE,.46)
 fade=1-smooth((i-357)/21)
 q=project(i)
 if i>=41:
  alpha=smooth((i-41)/32)*fade
  v=i%24/24
  for d in (-1,1):
   x=d*2.45
   h,j=q(x,.5);l,b=q(x,3.74)
   for width,color,amount in [(42,orange,.24),(21,orange,.78),(9,warm,.98),(4,cream,1.)]:
    stroke(h,j+offset,l,b+offset,color,width,alpha*amount)
   for k in range(3):
    e=(v+k)*2.65+.55
    X,Y=q(x,e);X2,Y2=q(x,e+.58)
    stroke(X,Y+offset,X2,Y2,cream,8,alpha*(1-.24*k))
   x1,y1=q(x,1.3+v*2.24)
   glow2(x1,y1+offset,57,138,orange,alpha*.92)
 if i>=369:travel.wipe((i-386)/58,.94)
 stamp('all','depot',1176+i,1176,1560,True)
if __name__=='__main__':
 start=time.time()
 bgs=[skyline(i) for i in range(16)]
 board=Image.new('RGB',(1600,900))
 if 'test' in sys.argv:
  for j,i in enumerate(range(10,384,24)):
   pic=Image.open(D/f'depot/qa{i:03}.jpg').resize((1920,1080))
   a=np.array(pic.convert('RGBA'))[:,:,[2,1,0,3]]
   process(i,a)
   board.paste(Image.fromarray(pix[:,:,2::-1]).resize((400,225)),(400*(j%4),225*(j//4)))
  board.save(y/'test.jpg',quality=94)
 else:
  reader=sp.Popen('ffmpeg -nostdin -loglevel error -threads 1 -i'.split()+[str(D/'depot/all.mp4')]+'-filter_threads 1 -f rawvideo -pix_fmt bgra -'.split(),stdout=sp.PIPE)
  cmd='ffmpeg -nostdin -loglevel error -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 60 -i - -an -filter_threads 1 -vf scale=out_color_matrix=bt709:flags=bicubic,format=yuv420p -c:v libx264 -threads 2 -preset veryfast -crf 13 -g 96 -keyint_min 12 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 60000'.split()
  write=sp.Popen(cmd+[str(y/'yardcity.mp4')],stdin=sp.PIPE)
  a=np.empty_like(pix)
  gold={}
  for i in range(384):
   assert reader.stdout.readinto(a)==a.nbytes
   process(i,a)
   if i%24 in (0,11,23):gold[str(i+1176)]=pix[::9,::9,2::-1].copy()
   if i%24==10:
    print(i,cities[i//24],time.time()-start,flush=True)
    j=i//24
    board.paste(Image.fromarray(pix[:,:,2::-1]).resize((400,225)),(400*(j%4),225*(j//4)))
   write.stdin.write(memoryview(pix))
  write.stdin.close();assert write.wait()==reader.wait()==0
  board.save(y/'final.jpg',quality=94)
  np.savez(y/'yardcity.npz',**gold)
